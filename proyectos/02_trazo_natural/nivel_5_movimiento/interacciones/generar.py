"""Genera y examina en CPU la toma fija del cepillo dibujada en dos."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

os.environ["CUDA_VISIBLE_DEVICES"] = ""
AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
NIVEL_4 = PROYECTO / "nivel_4_3d"
sys.path[:0] = [str(p) for p in (AQUI, AQUI.parent / "taza_cae", NIVEL_4 / "escena_permanencia",
                                NIVEL_4 / "objetos_reales", NIVEL_4 / "elipse_caja",
                                PROYECTO.parents[1] / "herramientas", PROYECTO / "catalogo_objetos")]

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import torch

import cepillo as c
import comun as cm
from cubiertos import cadenas
from profundidad import Guia, profundidad_de_guia
import trazo_director_v6 as director
from visibilidad import ExamenVisibilidad, Triangulos
import vuelta as v


ANCHO, ALTO, DOBLE = 960, 540, 2
RECORTE = (0, (ANCHO - ALTO) // 2, ANCHO, (ANCHO + ALTO) // 2)
PAPEL = (248, 246, 237)
TINTA = (39, 62, 64)
PISO_TINTA = (149, 134, 110)
TAM_PISO = (-15.5, 10., -3.0, 3.0)
CUADROS = np.arange(51) / 12
MOMENTOS = ((.08, "En el aire"), (.66, "Primer apoyo"), (1.42, "Arrastre de ida"),
            (1.92, "Cambio de sentido"), (2.17, "Cambio de flexión"), (2.58, "Arrastre de vuelta"),
            (3.25, "Despegue"), (3.83, "Cerdas rectas"))
td = director.td


class VistaFija(v.Vista):
    def __init__(self, camara):
        self.ojo = np.array(camara["ojo"], dtype=float)
        self.pivote = np.array(camara["mira"], dtype=float)
        rumbo = self.pivote - self.ojo
        distancia = np.linalg.norm(rumbo)
        delante = rumbo / distancia
        derecha = np.cross([0, 1, 0], delante)
        derecha /= np.linalg.norm(derecha)
        self.giro = np.stack((derecha, np.cross(delante, derecha), delante))
        self.cam = td.e3.Camara(distancia=distancia)
        self.escala = v.LADO / (2 * np.tan(np.radians(camara["campo_horizontal_grados"] / 2)))


def pieza(nombre, sub="cilindro"):
    return td.Pieza(nombre, sub, 1., 1., 1.)


def piso():
    x0, x1, z0, z1 = TAM_PISO
    esquinas = np.array([[x0, 0., z0], [x1, 0., z0], [x1, 0., z1], [x0, 0., z1]])
    frente = np.vstack((esquinas[:2], esquinas[1::-1] - [0., .28, 0.]))
    caras = (esquinas, frente)
    return caras, np.concatenate([p[[[0, 1, 2], [0, 2, 3]]] for p in caras])


def guias_cuerpo(modelo, pose, vista):
    desplazamiento = [pose.x, pose.altura, 0.]
    vertices = modelo.vertices + desplazamiento
    malla = vertices[modelo.caras]
    frente = np.einsum("ij,ij->i", modelo.normales, vista.ojo - malla[:, 0]) > 1e-12
    borde = frente[modelo.pares[:, 0]] != frente[modelo.pares[:, 1]]
    guias = [Guia(vertices[camino], "silueta", f"cuerpo/{i}", camino[0] == camino[-1])
             for i, camino in enumerate(cadenas(modelo.aristas[borde]))]
    return vertices, malla, frente, guias


def guias_cerdas(pose):
    for i, curva in enumerate(pose.cerdas):
        nombre = f"cerda_{i:02d}"
        yield pieza(nombre), [Guia(curva, "silueta", nombre)]


def recortar(examen, pares, cerdas_continuas=False):
    grupos = []
    for p, guias in pares:
        lineas, _ = examen.recortar(p, guias)
        visibles = [l for l in lineas if td.e3._largo(l.P) >= 4.]
        if cerdas_continuas and p.nombre.startswith("cerda_") and visibles:
            visibles = [max(visibles, key=lambda linea: td.e3._largo(linea.P))]
        grupos.append((p, visibles))
    return grupos


def un_trazo_por_cerda(plan):
    """Conserva un gesto completo por cerda aunque el planeador proponga partirla."""
    trazos, indices, vistas = [], {}, set()
    for i, trazo in enumerate(plan):
        if trazo.pieza.startswith("cerda_"):
            if trazo.pieza in vistas or hasattr(trazo, "repaso_de"):
                continue
            vistas.add(trazo.pieza)
            guia = trazo.linea.P
            distancias = np.linalg.norm(guia[[0, -1]] - trazo.guia[0], axis=1)
            trazo.guia = guia if distancias[0] <= distancias[1] else guia[::-1]
        elif hasattr(trazo, "repaso_de"):
            trazo.repaso_de = indices[trazo.repaso_de]
        indices[i] = len(trazos)
        trazos.append(trazo)
    return trazos


def ajustar_punta(trazo, datos):
    """Reduce ganchos cerca de la punta manteniendo el movimiento de la mano."""
    guia = trazo.linea.P
    punta = guia[-1]
    eje = punta - guia[max(0, len(guia) - 5)]
    eje /= np.linalg.norm(eje)
    puntos = datos["xy_t"][:, :2]
    if np.linalg.norm(trazo.guia[0] - punta) < np.linalg.norm(trazo.guia[-1] - punta):
        puntos = puntos[::-1]
    inicio = max(0, (len(puntos) * 2) // 3)
    cola = puntos[inicio:]
    avance = (cola - punta) @ eje
    cerca = avance > -9.
    if not cerca.any():
        return 0
    retroceso = np.maximum.accumulate(avance) - avance
    falta = np.maximum(0., retroceso - .75)
    extra = np.maximum(0., avance + falta - .65)
    ajuste = np.where(cerca, falta - extra + np.tanh(extra), 0.)
    cola += ajuste[:, None] * eje
    return int(np.count_nonzero(np.abs(ajuste) > .1))


def pintar_trazo(imagen, trazo, d, examen):
    linea = trazo.linea
    xy = d["xy_t"][:, :2]
    lo = np.maximum(0, np.floor((xy.min(0) - 5) * DOBLE)).astype(int)
    hi = np.minimum(v.LADO * DOBLE, np.ceil((xy.max(0) + 5) * DOBLE)).astype(int)
    if np.any(hi <= lo):
        return 0
    cerda, suelo = trazo.pieza.startswith("cerda_"), trazo.pieza == "piso"
    grosor = 2.55 if cerda else 2.9 if suelo else 3.4
    color = (43, 94, 92) if cerda else PISO_TINTA if suelo else TINTA
    capa = Image.new("L", tuple(hi - lo))
    td.e3.pintar(ImageDraw.Draw(capa), [d], desp=-lo / DOBLE, zoom=DOBLE, grosor=grosor,
                 colores={"contorno": 255})
    alpha = np.array(capa)
    y, x = np.nonzero(alpha)
    centros = (np.column_stack((x, y)) + lo + .5) / DOBLE
    if len(centros):
        puntos = profundidad_de_guia(centros, linea, examen.vista)
        visible = examen.libres(puntos, trazo.pieza, "tinta", (trazo.pieza,))
        for punto, direccion in linea.extra.get("cortes", []):
            delta = centros - punto
            visible &= ~((delta @ direccion > 0) & (np.sum(delta * delta, axis=1) < 12 ** 2))
        alpha[y[~visible], x[~visible]] = 0
    imagen.paste(color, tuple(lo), Image.fromarray(alpha))
    return int(np.count_nonzero(alpha))


class Dibujo:
    def __init__(self, modelo, semilla, taller=None, pincel=None):
        self.modelo, self.semilla = modelo, semilla
        self.taller, self.pincel = taller or director.Taller(), pincel or director.Pincel()

    def escena(self, pose, vista, apoyo=False, prefacio=False):
        vertices, malla, frente, silueta = guias_cuerpo(self.modelo, pose, vista)
        solidos = {"cuerpo": Triangulos(malla, vista)}
        imagen = Image.new("RGB", (v.LADO * DOBLE,) * 2, PAPEL)
        relleno = ImageDraw.Draw(imagen)

        def poligono(puntos, color):
            relleno.polygon(list(map(tuple, vista.proyectar(puntos) * DOBLE)), fill=color)

        piezas = [(pieza("cuerpo"), silueta), *guias_cerdas(pose)]
        if apoyo:
            caras, malla_piso = piso()
            solidos["piso"] = Triangulos(malla_piso, vista)
            for cara, color in zip(caras, ((236, 226, 204), (222, 207, 181)), strict=True):
                poligono(cara, color)
            # La sombra reúne las cerdas a ras del plano. Se dispersa al levantarlas.
            puntas = pose.cerdas[:, -1].copy()
            distancia = float(np.maximum(0., puntas[:, 1] - self.modelo.radio).mean())
            puntas[:, 1] = 0.
            pantalla = vista.proyectar(puntas) * DOBLE
            centro = pantalla.mean(0)
            semi = np.ptp(pantalla, axis=0) / 2 + np.array([20., 9.]) * DOBLE * (1 + .45 * distancia)
            sombra = Image.new("L", imagen.size)
            ImageDraw.Draw(sombra).ellipse(tuple(np.r_[centro - semi, centro + semi]),
                                           fill=round(170 / (1 + 1.8 * distancia)))
            imagen.paste((202, 185, 161), mask=sombra.filter(ImageFilter.GaussianBlur(6 * DOBLE)))
            esquinas = caras[0]
            guias_piso = [Guia(esquinas[[i, (i + 1) % 4]], "arista", f"piso/{i}") for i in range(4)]
            for i, (a, b) in enumerate(zip(caras[1][[0, 1, 2]], caras[1][[3, 2, 3]], strict=True), 4):
                guias_piso.append(Guia(np.array([a, b]), "arista", f"piso/{i}"))
            piezas.insert(0, (pieza("piso", "caja"), guias_piso))

        examen = ExamenVisibilidad(vista, solidos)
        grupos = recortar(examen, piezas, cerdas_continuas=apoyo)
        capas = (grupos[:1], grupos[1:]) if apoyo else (grupos,)
        plan, tinta, cuentas = [], [], []
        puntos_corregidos = 0
        for capa in capas:
            trazos, lado = self.pincel.planear_escena(self.taller, capa, self.semilla)
            if apoyo:
                trazos = un_trazo_por_cerda(trazos)
            pinceladas, cuenta = self.taller.dibujar(trazos, lado, self.semilla + 5000)
            self.pincel.ajustar_dibujo(pinceladas, trazos, lado)
            if apoyo:
                for trazo, datos in zip(trazos, pinceladas, strict=True):
                    if trazo.pieza.startswith("cerda_"):
                        puntos_corregidos += ajustar_punta(trazo, datos)
            plan.extend(trazos)
            tinta.extend(pinceladas)
            cuentas.append(cuenta)
        cuenta = cuentas[-1]

        # El relleno se proyecta desde la malla. Las líneas las dibuja la mano.
        XY = vista.proyectar(vertices)
        sombreados = vista.a_camara(malla[frente].mean(1))[:, 2]
        orden = np.flatnonzero(frente)[np.argsort(-sombreados)]
        tonos = (103, 160, 149), (154, 199, 180)
        colores = self.modelo.normales[:, 1] > .12 * np.linalg.norm(self.modelo.normales, axis=1)
        for j in orden:
            relleno.polygon(list(map(tuple, XY[self.modelo.caras[j]] * DOBLE)), fill=tonos[int(colores[j])])

        muestras = {"cepillo": [], "cerdas": []}
        origen = {parte: {"mano": 0, "motor": 0} for parte in ("cuerpo", "cerdas", "piso")}
        errores = {"cepillo": [], "cerdas": []}
        cerdas_pintadas = set()
        entrada = []
        fotogramas_de_entrada = set(np.linspace(1, len(tinta), min(30, len(tinta)), dtype=int)) if prefacio else set()
        for i, (trazo, datos) in enumerate(zip(plan, tinta, strict=True), 1):
            parte = "cerdas" if trazo.pieza.startswith("cerda_") else trazo.pieza
            origen[parte]["mano" if datos["por_la_mano"] else "motor"] += 1
            pixeles = pintar_trazo(imagen, trazo, datos, examen)
            if i in fotogramas_de_entrada:
                entrada.append(imagen.resize((v.LADO, v.LADO), Image.Resampling.LANCZOS))
            if not pixeles or trazo.pieza == "piso":
                continue
            p = datos["xy_t"]
            guia = trazo.linea.P
            distancia = td._dist2d(p[:, :2], guia[:-1], guia[1:])
            errores["cepillo"].append(distancia)
            muestras["cepillo"].append(p)
            if trazo.pieza.startswith("cerda_"):
                cerdas_pintadas.add(trazo.pieza)
                errores["cerdas"].append(distancia)
                if td.e3._largo(p[:, :2]) >= 12.:
                    muestras["cerdas"].append(p)

        escala = float(np.ptp(XY, axis=0).max())
        imagen = imagen.resize((v.LADO, v.LADO), Image.Resampling.LANCZOS)
        forma = {nombre: dict(media_pct=100 * float(np.concatenate(e).mean()) / escala,
                              p95_px=float(np.percentile(np.concatenate(e), 95)))
                 for nombre, e in errores.items() if e}
        datos = dict(tinta=cuenta, origen_tinta=origen, ajustes_en_puntas=puntos_corregidos,
                     forma=forma, cerdas_pintadas=len(cerdas_pintadas),
                     visibilidad=examen.muestras, desacuerdos=examen.desacuerdos,
                     empates=examen.empates, ocultas=examen.tapados,
                     lado_proyectado_px=escala)
        return imagen, datos, muestras, entrada, tinta


def medir_fisica(modelo, tiempos, dibujos):
    tiempos = np.unique(np.r_[np.linspace(0, c.FINAL, 1001), tiempos, dibujos, c.IDA, c.GIRO, c.VUELTA, c.REPOSO])
    u = (np.arange(c.PASOS) + .5) / c.PASOS
    peor_hueco, peor_angulo, peor_largo = 0., 0., 0.
    penetraciones, pruebas_contacto, violaciones_contacto, violaciones_libres = 0, 0, 0, 0
    mayor_angulo, margen_borde = 0., float("inf")
    contactos = []
    for t in tiempos:
        pose = modelo.pose(t)
        delta = np.diff(pose.cerdas, axis=1)
        arcos = np.linalg.norm(delta, axis=2).sum(1)
        angulos = np.arctan2(np.hypot(delta[..., 0], delta[..., 2]), -delta[..., 1])
        peor_angulo = max(peor_angulo, float(np.max(np.abs(angulos - pose.angulo[:, None] * (2 * u - u**2)))))
        peor_largo = max(peor_largo, float(np.max(np.abs(arcos / modelo.largos - 1))))
        mayor_angulo = max(mayor_angulo, float(pose.angulo.max()))
        holgura = np.minimum(pose.cerdas[:, :-1, 1], pose.cerdas[:, 1:, 1]) - modelo.radio
        penetraciones += int(np.count_nonzero(holgura < -1e-4))
        margen_x0, margen_x1, margen_z0, margen_z1 = TAM_PISO
        puntos_x, puntos_z = pose.cerdas[..., 0], pose.cerdas[..., 2]
        margen_borde = min(margen_borde, float(min(np.min(puntos_x - margen_x0), np.min(margen_x1 - puntos_x),
                                                 np.min(puntos_z - margen_z0), np.min(margen_z1 - puntos_z))) - modelo.radio)
        hueco = pose.cerdas[:, -1, 1] - modelo.radio
        esperado = np.full(len(hueco), c.IDA <= t <= c.VUELTA)
        if t < c.IDA:
            esperado = pose.altura < modelo.largos + modelo.radio - 1e-4
        pruebas_contacto += int(esperado.sum())
        if esperado.any():
            peor_hueco = max(peor_hueco, float(np.abs(hueco[esperado]).max()))
            violaciones_contacto += int(np.count_nonzero(np.abs(hueco[esperado]) > 1e-4))
        if t <= c.BAJA or t >= c.SUBE:
            violaciones_libres += int(np.count_nonzero(hueco <= 1e-4))
        contactos.append(int(np.count_nonzero(np.abs(hueco) <= 1e-4)))
    arrastres = []
    for a, b, direccion in [(c.IDA, c.GIRO, 1), (c.GIRO, c.VUELTA, -1)]:
        pose = modelo.pose((a + b) / 2)
        retraso = direccion * (pose.cerdas[:, 0, 0] - pose.cerdas[:, -1, 0]) / modelo.largos
        arrastres.append(float(retraso.min()))
    residuales = []
    for i, t in enumerate(dibujos):
        pose = modelo.pose(t)
        if t > c.VUELTA and np.min(pose.cerdas[:, -1, 1]) > modelo.radio + 1e-4:
            if np.degrees(pose.angulo.max()) > .5:
                residuales.append(dict(cuadro=2 * i, tiempo_s=float(t), angulo_grados=float(np.degrees(pose.angulo.max()))))
    final = modelo.pose(c.REPOSO)
    max_final = float(np.degrees(final.angulo.max()))
    desvio = float(np.ptp(final.cerdas[..., [0, 2]], axis=1).max())
    estados = dict(contacto=penetraciones == violaciones_contacto == violaciones_libres == 0 and margen_borde > 0,
                   curvatura=np.degrees(peor_angulo) <= 2. and peor_largo <= .002 and min(arrastres) >= .2,
                   recuperacion=max_final <= .5 and desvio <= 1e-4 and bool(residuales))
    return dict(instantes=len(tiempos), comparaciones_segmentos=len(tiempos) * len(modelo.largos) * c.PASOS,
                penetraciones=penetraciones, comprobaciones_contacto=pruebas_contacto, hueco_maximo_cm=peor_hueco,
                fallos_contacto=violaciones_contacto, fallos_en_aire=violaciones_libres,
                primer_contacto_s=float(tiempos[np.flatnonzero(contactos)[0]]),
                ultimo_contacto_s=float(tiempos[np.flatnonzero(contactos)[-1]]),
                margen_borde_cm=margen_borde, error_angular_grados=float(np.degrees(peor_angulo)),
                error_largo_pct=100 * peor_largo, angulo_maximo_grados=float(np.degrees(mayor_angulo)),
                retraso_minimo_pct=[100 * a for a in arrastres], dibujos_con_flexion_en_aire=residuales,
                angulo_final_grados=max_final, desvio_final_cm=desvio, estados=estados)


def naturalidad(muestras):
    grupos = []
    for personas in (cm.REFERENCIA, cm.CONTROL):
        bocetos = cm.cargar_opensketch(personas, con_etiquetas=True)
        grupos.append([[t for t, e in zip(b["trazos"], b["etiquetas"], strict=True)
                        if e in cm.GRUPO_CONTORNO] for b in bocetos])
    ref, control = cm.RefOS(grupos[0]), grupos[1]
    informes = {"control": cm.tn.calificar(control, ref, "Contornos humanos de OpenSketch")}
    for nombre in ("cepillo", "cerdas"):
        dibujos = []
        for trazos, lado in muestras:
            datos = []
            for p in trazos[nombre]:
                d = p.copy()
                d[:, :2] /= lado
                datos.append(d)
            if datos:
                dibujos.append(datos)
        # La animación permite estudiar velocidad y forma de cada línea. Las pausas
        # entre trazos sí se usan en el control de dibujos continuos de OpenSketch.
        informe = cm.tn.calificar([[p] for dibujo in dibujos for p in dibujo], ref, nombre)
        informe["n_dibujos"] = len(dibujos)
        informes[nombre] = informe
    informes["control_sin_pausas"] = cm.tn.calificar([[p] for d in control for p in d], ref, "Contornos humanos sin pausas")
    return informes


def codificar(destino, imagenes):
    temporal = destino.with_suffix(".tmp.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ANCHO}x{ALTO}",
           "-framerate", "24", "-i", "pipe:0", "-an", "-c:v", "libx264", "-threads", "3", "-qp", "16",
           "-g", "1", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temporal)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as salida:
        for imagen in imagenes:
            salida.stdin.write(imagen.tobytes() * 2)
        salida.stdin.close()
        if salida.wait():
            raise RuntimeError("FFmpeg no pudo codificar la toma del cepillo.")
    md5 = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(temporal), "-f", "framemd5", "-"], text=True)
    filas = [linea.split(",") for linea in md5.splitlines() if linea and not linea.startswith("#")]
    hashes = [fila[-1].strip() for fila in filas]
    pares = sum(a == b for a, b in zip(hashes[::2], hashes[1::2], strict=True))
    if (len(filas) != 2 * len(imagenes) or pares != len(imagenes)
            or [int(f[2]) for f in filas] != list(range(len(filas))) or not all(int(f[3]) == 1 for f in filas)):
        raise RuntimeError("El video decodificado no conserva la exposición en dos.")
    temporal.replace(destino)
    return dict(cuadros=len(filas), pares_identicos=pares, fps=24, dibujos_distintos=len(set(hashes)))


def tira(destino, fotos, filas):
    ancho, alto = 320, 247
    hoja = Image.new("RGB", (4 * ancho, 2 * alto), PAPEL)
    dr = ImageDraw.Draw(hoja)
    for i, ((_, titulo), im, fila) in enumerate(zip(MOMENTOS, fotos, filas, strict=True)):
        x, y = (i % 4) * ancho, (i // 4) * alto
        escena = im.crop((0, 123, ANCHO, 424))
        hoja.paste(escena.resize((ancho, 100), Image.Resampling.LANCZOS), (x, y + 8))
        cx, cy = fila["centro_de_cerdas_px"]
        recorte = im.crop((cx - 106, cy - 51, cx + 106, cy + 44)).resize((212, 95), Image.Resampling.LANCZOS)
        hoja.paste(recorte, (x + 54, y + 109))
        dr.rectangle((x + 53, y + 108, x + 266, y + 204), outline=(176, 166, 146))
        dr.text((x + 10, y + 212), titulo, font=td._fuente(17), fill=TINTA)
        dr.text((x + 10, y + 231), f'{fila["tiempo_s"]:.2f} s', font=td._fuente(12), fill=TINTA)
    hoja.save(destino)


def decodificar(destino, indices):
    filtro = "+".join(f"eq(n\\,{2 * i})" for i in indices)
    crudo = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(destino), "-vf", f"select={filtro}",
                                     "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    tam = ANCHO * ALTO * 3
    if len(crudo) != len(indices) * tam:
        raise RuntimeError("La tira no recuperó todos los cuadros del MP4.")
    return [Image.frombytes("RGB", (ANCHO, ALTO), crudo[i:i + tam]) for i in range(0, len(crudo), tam)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--piloto", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(3)
    v.LADO = ANCHO
    guion = json.loads((AQUI / "guion.json").read_text(encoding="utf-8"))
    modelo = c.Cepillo(guion)
    vista = VistaFija(guion["camara"])
    seleccion = [int(np.argmin(np.abs(CUADROS - t))) for t, _ in MOMENTOS]
    indices = seleccion if args.piloto else list(range(len(CUADROS)))
    fisica = medir_fisica(modelo, CUADROS[seleccion], CUADROS)
    dibujo = Dibujo(modelo, guion["semilla"])
    fotos, filas, muestras = [], [], []
    for i in indices:
        tiempo = float(CUADROS[i])
        pose = modelo.pose(tiempo)
        imagen, datos, trazos, _, _ = dibujo.escena(pose, vista, apoyo=True)
        centro = (vista.proyectar(pose.cerdas.reshape(-1, 3)).mean(0) - RECORTE[:2]).round().astype(int)
        fotos.append(imagen.crop(RECORTE))
        filas.append(dict(cuadro=2 * i, tiempo_s=tiempo, fase=pose.fase, centro_de_cerdas_px=centro.tolist(), **datos))
        muestras.append((trazos, datos["lado_proyectado_px"]))
        if args.piloto or i % 10 == 0:
            print(f'Dibujo {i:02d} de {len(CUADROS) - 1}: {pose.fase}', flush=True)
    examen = dict(fisica=fisica, dibujos=filas)
    if args.piloto:
        tira(AQUI / "piloto.png", fotos, filas)
    else:
        destino = AQUI / "cepillo_fijo.mp4"
        examen["video"] = codificar(destino, fotos)
        tira(AQUI / "tira.png", decodificar(destino, seleccion), [filas[i] for i in seleccion])
        examen["naturalidad"] = naturalidad(muestras)
        estados = dict(fisica["estados"], forma=max(d["forma"]["cepillo"]["media_pct"] for d in filas) <= 2,
                       visibilidad=all(sum(d["desacuerdos"].values()) == 0 for d in filas),
                       un_trazo_por_cerda=all(d["cerdas_pintadas"] == sum(d["origen_tinta"]["cerdas"].values())
                                             == len(modelo.largos) for d in filas),
                       video_en_dos=examen["video"]["pares_identicos"] == len(CUADROS),
                       naturalidad_medida=all(examen["naturalidad"][n]["total"] is not None for n in ("cepillo", "cerdas")))
        examen["pruebas"] = {nombre: "APROBADA" if pasa else "FALLIDA" for nombre, pasa in estados.items()}
    v.guardar(AQUI / ("piloto.json" if args.piloto else "examen.json"), examen)
    print(json.dumps(fisica, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
