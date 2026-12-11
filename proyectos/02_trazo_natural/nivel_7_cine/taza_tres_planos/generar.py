"""Dibuja T30 desde tres cámaras, aplica el color de T33 y verifica el montaje."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

os.environ["CUDA_VISIBLE_DEVICES"] = ""
AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
T30 = PROYECTO / "nivel_5_movimiento" / "taza_cae"
sys.path[:0] = [str(T30), str(PROYECTO / "nivel_6_color")]

import animar as t30
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pintar_color as color

GEOMETRIA = t30.taza
UMBRAL_BRILLO = .985
CERAMICA_T30 = SimpleNamespace(asa=SimpleNamespace(
    centro_x=GEOMETRIA.CENTRO_ASA[0], centro_y=GEOMETRIA.CENTRO_ASA[1],
    radio_horizontal=GEOMETRIA.RADIOS_CURVA[0], radio_vertical=GEOMETRIA.RADIOS_CURVA[1],
    eje_y_normal=GEOMETRIA.eje_y_normal_asa,
))


def unitario(x):
    return x / np.linalg.norm(x)


class Vista(t30.v.Vista):
    """Cámara fija con focal calculada desde el campo horizontal del plano."""

    def __init__(self, plano, ancho):
        self.ojo = np.array(plano["ojo"])
        self.pivote = np.array(plano["mira"])
        direccion = self.pivote - self.ojo
        frente = unitario(direccion)
        derecha = unitario(np.cross([0, 1, 0], frente))
        arriba = np.cross(frente, derecha)
        self.giro = np.stack((derecha, arriba, frente))
        self.cam = t30.td.e3.Camara(distancia=np.linalg.norm(direccion))
        self.escala = ancho / (2 * np.tan(np.radians(plano["campo_horizontal_grados"] / 2)))


def caja_visible(linea, marco):
    minimo, maximo = linea.P.min(0), linea.P.max(0)
    return np.all(maximo >= np.asarray(marco[:2]) - 8) and np.all(minimo <= np.asarray(marco[2:]) + 8)


def al_marco(grupos, marco):
    return [(pieza, [linea for linea in lineas if caja_visible(linea, marco)]) for pieza, lineas in grupos]


def tinta_en_lienzo(pares, ancho):
    resultado = []
    for trazo, dibujo in pares:
        xy = dibujo["xy_t"][:, :2]
        minimo = np.maximum(0, np.floor(xy.min(0) - 7))
        maximo = np.minimum(ancho, np.ceil(xy.max(0) + 7))
        if np.all(maximo > minimo):
            resultado.append((trazo, dibujo))
    return resultado


def colores_mesa(mallas):
    colores = []
    for nombre, malla in mallas.items():
        if nombre == "paginas":
            base, sombra = (220, 203, 167), (194, 174, 139)
        elif nombre.startswith("tapa") or nombre == "lomo":
            base, sombra = (170, 122, 104), (139, 93, 80)
        else:
            base, sombra = (198, 165, 131), (166, 131, 103)
        ab, ac = malla[:, 1] - malla[:, 0], malla[:, 2] - malla[:, 0]
        luz = color.unitarios(np.cross(ab, ac)) @ color.LUZ
        colores.extend(np.where(luz[:, None] > .25, base, sombra))
    return np.asarray(colores, dtype=np.uint8)


def sombra_taza(vista, malla, ancho, altura):
    """Silueta lanzada en la dirección de la luz sobre un apoyo horizontal."""
    mascara = Image.new("L", (ancho * color.MUESTRAS,) * 2)
    dibujo = ImageDraw.Draw(mascara)
    distancias = malla[..., 1] - altura
    arriba = distancias >= -1e-8
    direccion = color.LUZ / color.LUZ[1]
    completas = arriba.all(1)
    sombra = malla[completas] - distancias[completas, :, None] * direccion
    proyectada = vista.proyectar(sombra.reshape(-1, 3)).reshape(-1, 3, 2) * color.MUESTRAS
    for cara in proyectada:
        dibujo.polygon(list(map(tuple, cara)), fill=255)
    cortadas = arriba.any(1) & ~completas
    for cara, distancia, queda in zip(malla[cortadas], distancias[cortadas], arriba[cortadas], strict=True):
        poligono = []
        for j in range(3):
            i = (j - 1) % 3
            if queda[i] != queda[j]:
                u = distancia[i] / (distancia[i] - distancia[j])
                poligono.append(cara[i] + u * (cara[j] - cara[i]))
            if queda[j]:
                poligono.append(cara[j] - distancia[j] * direccion)
        xy = vista.proyectar(np.asarray(poligono)) * color.MUESTRAS
        dibujo.polygon(list(map(tuple, xy)), fill=255)
    return np.asarray(mascara) != 0


def pintar(vista, postura, mallas, regiones, colores_fondo, ancho):
    triangulos = np.concatenate(list(mallas.values()))
    inv, ids, region = color.rasterizar(vista, triangulos, regiones, ancho)
    capa = np.empty((*inv.shape, 3), dtype=np.uint8)
    capa[:] = color.FONDO
    estaticos = region >= len(color.CERAMICA)
    capa[estaticos] = colores_fondo[ids[estaticos]]
    malla_taza = np.concatenate([mallas[k] for k in t30.CUP])
    tablero = mallas["tablero"]
    altura_tablero = tablero[..., 1].max()
    caras_superiores = np.flatnonzero((tablero[..., 1] == altura_tablero).all(1))
    if malla_taza[..., 1].max() > altura_tablero:
        sobre_tablero = sombra_taza(vista, malla_taza, ancho, altura_tablero) & np.isin(ids, caras_superiores)
        capa[sobre_tablero] = (173, 143, 113)
    # La sombra en el piso entra cuando el centro de la taza baja del tablero.
    if postura.centro[1] < altura_tablero:
        sobre_piso = sombra_taza(vista, malla_taza, ancho, 0.) & (region < 0)
        capa[sobre_piso] = (224, 213, 192)
    y, x = np.nonzero((region >= 0) & ~estaticos)
    centros = (x + .5) / color.MUESTRAS, (y + .5) / color.MUESTRAS
    p = color.posiciones(vista, *centros, 1 / inv[y, x], ancho)
    p_local = postura.hacia_taza(p)
    regiones_taza = region[y, x]
    n = color.normales_taza(CERAMICA_T30, p_local, regiones_taza) @ postura.giro.T
    dentro = (regiones_taza == color.INTERIOR) | (regiones_taza == color.PISO)
    luz_local = color.LUZ @ postura.giro
    llega = ~dentro
    if luz_local[1] > 1e-10:
        boca = p_local[dentro] + (GEOMETRIA.ALTURA - p_local[dentro, 1:2]) * (luz_local / luz_local[1])
        llega[dentro] = np.hypot(boca[:, 0], boca[:, 2]) <= GEOMETRIA.RADIO_INTERIOR
    directa = (n @ color.LUZ >= color.UMBRAL_SOMBRA) & llega
    mitad = color.unitarios(color.unitarios(vista.ojo - p) + color.LUZ)
    brillo = np.einsum("ij,ij->i", n, mitad) >= UMBRAL_BRILLO
    tonos = np.where(directa, np.where(brillo, 2, 0), 1)
    capa[y, x] = color.CERAMICA[regiones_taza, tonos]
    return color.reducir(capa, ancho), region, np.bincount(tonos, minlength=3).tolist()


def comprobar_pintura(vista, region, piezas, ancho, marco):
    """Compara la pieza más cercana en centros de subpíxel por dos métodos."""
    x0, y0, x1, y1 = marco
    sub = color.MUESTRAS
    ys, xs = np.meshgrid(np.arange(y0 + 9, y1, 18) * sub + 1,
                         np.arange(x0 + 9, x1, 18) * sub + 1, indexing="ij")
    xs, ys = xs.ravel(), ys.ravel()
    xy = (np.column_stack((xs, ys)) + .5) / sub
    lejos = 5 * np.linalg.norm(vista.ojo - vista.pivote)
    p = color.posiciones(vista, *xy.T, lejos, ancho)
    grupos = list(piezas)
    distancias = np.full((len(p), len(grupos)), -np.inf)
    for j, malla in enumerate(piezas.values()):
        candidatos = ((xy >= malla.minimo) & (xy <= malla.maximo)).all(1)
        if candidatos.any():
            distancias[candidatos, j], _ = malla.profundidad(p[candidatos], xy[candidatos],
                                                            np.full(candidatos.sum(), lejos))
    orden = np.argsort(distancias, axis=1)
    filas = np.arange(len(xy))
    primera, segunda = orden[:, -1], orden[:, -2]
    cerca, siguiente = distancias[filas, primera], distancias[filas, segunda]
    region_rayo = np.where(np.isfinite(cerca), primera, -1)
    muestra = region[ys, xs]
    offset = len(color.CERAMICA)
    region_pintada = np.where(muestra >= offset, muestra - offset,
                              np.where(muestra >= 0, len(grupos) - 2 + (muestra == color.ASA), -1))
    empates = np.isfinite(siguiente) & (np.where(np.isfinite(cerca), cerca, 0.) - siguiente < t30.MARGEN)
    diferencias = (region_rayo != region_pintada) & ~empates
    return dict(muestras=int((~empates).sum()), empates=int(empates.sum()),
                desacuerdos=int(diferencias.sum()), sobre_objeto=int((region_pintada >= 0).sum()))


class Rodaje:
    def __init__(self, guion, poses):
        self.guion = guion
        self.ancho, self.alto = guion["formato_px"]
        faja = (self.ancho - self.alto) // 2
        self.marco = (0, faja, self.ancho, faja + self.alto)
        t30.LADO = t30.v.LADO = self.ancho
        self.escena = t30.Toma("fija", poses)
        self.taller, self.pincel = t30.director.Taller(), t30.director.Pincel()
        self.vistas = {p["id"]: Vista(p, self.ancho) for p in guion["planos"]}
        offset = len(color.CERAMICA)
        regiones_fijas = [np.full(len(m), offset + i) for i, m in enumerate(self.escena.mesa.values())]
        self.regiones = np.concatenate([*regiones_fijas, color.superficies_taza(*t30.MALLAS)])
        self.colores = colores_mesa(self.escena.mesa)
        self.tinta_fija = {}
        self.piezas_fijas = {}

    def dibujar(self, plano, fila):
        clave = plano["id"]
        vista = self.vistas[clave]
        if clave not in self.piezas_fijas:
            fijas = {k: t30.Triangulos(m, vista) for k, m in self.escena.mesa.items()}
            self.piezas_fijas[clave] = fijas
            examen = t30.ExamenVisibilidad(vista, fijas)
            grupos = al_marco(self.escena.fondo(vista, examen), self.marco)
            tinta, _ = t30.dibujar(self.taller, self.pincel, grupos, self.escena.semilla)
            self.tinta_fija[clave] = tinta_en_lienzo(tinta, self.ancho)
        postura = t30.pose(fila)
        mallas = dict(self.escena.mesa)
        piezas = dict(self.piezas_fijas[clave])
        for k, m, ve in zip(t30.CUP, t30.MALLAS, t30.VERTICES, strict=True):
            mallas[k] = postura.transformar(ve)[m.caras]
            piezas[k] = t30.Triangulos(mallas[k], vista)
        examen = t30.ExamenVisibilidad(vista, piezas)
        frente, detalle = self.escena.frente(vista, examen, postura)
        trazos_fondo = self.tinta_fija[clave]
        for trazo, _ in trazos_fondo:
            puntos = t30.finamente(trazo.linea.P3, vista)
            examen.libres(puntos, trazo.pieza, "guias", (trazo.pieza,))
        trazos_taza, cuenta = t30.dibujar(self.taller, self.pincel, frente, self.escena.semilla + 1)
        tinta = Image.new("RGB", (self.ancho, self.ancho), "white")
        t30.pintar(tinta, trazos_fondo, examen)
        centros_tinta, _ = t30.pintar(tinta, trazos_taza, examen)
        forma = t30.medir_forma(centros_tinta, frente, postura, vista)
        pintura, region, tonos = pintar(vista, postura, mallas, self.regiones, self.colores, self.ancho)
        foto = color.componer(pintura, tinta).crop(self.marco)
        auditoria_pintura = comprobar_pintura(vista, region, piezas, self.ancho, self.marco)
        vert = vista.proyectar(postura.transformar(t30.VERTICES[0]))
        vert_asa = vista.proyectar(postura.transformar(t30.VERTICES[1]))
        vert = np.vstack((vert, vert_asa)) - self.marco[:2]
        minimo, maximo = vert.min(0), vert.max(0)
        visible = sum(g["visibles"] for grupo in detalle.values() for g in grupo.values())
        medicion = dict(cuadro=fila["cuadro"], tiempo_s=fila["tiempo_video_s"], fase=fila["fase"], plano=clave,
                        centro_px=(vista.proyectar(postura.centro[None])[0] - self.marco[:2]).tolist(),
                        taza_caja_px=[minimo.tolist(), maximo.tolist()],
                        margen_marco_px=float(min(*minimo, self.ancho - maximo[0], self.alto - maximo[1])),
                        muestras=examen.muestras, empates=examen.empates, desacuerdos=examen.desacuerdos,
                        tinta=cuenta, forma=forma, guias_de_taza_visibles=visible, color=tonos,
                        mascara=auditoria_pintura)
        return foto, tinta.crop(self.marco), medicion


def fuente(tamano, negrita=False):
    nombre = "segoeuib.ttf" if negrita else "segoeui.ttf"
    try:
        return ImageFont.truetype(nombre, tamano)
    except OSError:
        return ImageFont.load_default(size=tamano)


def hoja(nombre, titulo, celdas, columnas):
    margen = 24
    ancho, alto = 384, 216
    cabecera, fila = 61, alto + 68
    filas = (len(celdas) + columnas - 1) // columnas
    lienzo = Image.new("RGB", (columnas * (ancho + margen) + margen, cabecera + fila * filas + 8),
                      (243, 237, 225))
    dibujo = ImageDraw.Draw(lienzo)
    dibujo.text((margen, 15), titulo, font=fuente(28, True), fill=(35, 47, 47))
    for i, (imagen, rotulo, accion) in enumerate(celdas):
        x = margen + (i % columnas) * (ancho + margen)
        y = cabecera + (i // columnas) * fila
        lienzo.paste(imagen.resize((ancho, alto), Image.Resampling.LANCZOS), (x, y))
        dibujo.rectangle((x, y, x + ancho, y + alto), outline=(171, 160, 140), width=1)
        dibujo.text((x, y + alto + 8), rotulo, font=fuente(17, True), fill=(35, 47, 47))
        dibujo.text((x, y + alto + 31), accion, font=fuente(16), fill=(58, 57, 48))
    lienzo.save(AQUI / nombre)


def rotulo(planos, medicion):
    plano = planos[medicion["plano"]]
    tiempo = f'{medicion["tiempo_s"]:.2f}'.replace(".", ",")
    return f'{plano["id"]} · {plano["escala"]} · cuadro {medicion["cuadro"]} · {tiempo} s'


def codificar(guion, fotos):
    temporal = AQUI / "taza_tres_planos.tmp.mp4"
    ancho, alto = guion["formato_px"]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
           "-video_size", f"{ancho}x{alto}", "-framerate", str(guion["fps"]), "-i", "pipe:0", "-an",
           "-c:v", "libx264", "-threads", "3", "-qp", "16", "-g", "1", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", str(temporal)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proceso:
        for foto in fotos:
            datos = foto.tobytes()
            for _ in range(guion["exposicion_cuadros"]):
                proceso.stdin.write(datos)
        proceso.stdin.close()
        if proceso.wait():
            raise RuntimeError("No se pudo exportar el montaje.")
    datos = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
         "stream=nb_read_frames,r_frame_rate,avg_frame_rate,width,height,duration", "-of", "json",
         str(temporal)]))["streams"][0]
    decodificado = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(temporal),
                                             "-f", "framemd5", "-"], text=True)
    filas = [fila.split(",") for fila in decodificado.splitlines() if fila and not fila.startswith("#")]
    hashes = [fila[-1].strip() for fila in filas]
    pares = sum(a == b for a, b in zip(hashes[::2], hashes[1::2], strict=True))
    n = len(fotos) * guion["exposicion_cuadros"]
    assert len(filas) == int(datos["nb_read_frames"]) == n == 82 and pares == 41
    assert datos["width"] == ancho and datos["height"] == alto
    assert datos["avg_frame_rate"] == datos["r_frame_rate"] == f'{guion["fps"]}/1'
    assert [int(fila[2]) for fila in filas] == list(range(n)) and all(int(fila[3]) == 1 for fila in filas)
    temporal.replace(AQUI / "taza_tres_planos.mp4")
    return dict(**datos, pares_identicos=pares, hashes_decodificados=hashes)


def verificar(guion, rodaje, filas, mediciones, video):
    planos = guion["planos"]
    origen = np.asarray(guion["eje_de_accion"]["origen"])
    normal = np.cross([0., 1., 0.], guion["eje_de_accion"]["direccion"])
    lados = {p["id"]: float((rodaje.vistas[p["id"]].ojo - origen) @ normal) for p in planos}
    sentido = {}
    for p, a, b in (("01", 14, 18), ("02", 36, 44)):
        mundo = np.array([f["centro"] for f in filas if f["cuadro"] in (a, b)])
        sentido[p] = float(np.diff(rodaje.vistas[p].proyectar(mundo)[:, 0])[0])
    en_cuadro = min(m["margen_marco_px"] for m in mediciones)
    forma = max(m["forma"]["media_pct"] for m in mediciones)
    desacuerdos = {k: sum(m["desacuerdos"][k] for m in mediciones) for k in ("guias", "tinta")}
    controles = {k: sum(m["muestras"][k] for m in mediciones) for k in desacuerdos}
    mascara = {k: sum(m["mascara"][k] for m in mediciones) for k in mediciones[0]["mascara"]}
    cortes = []
    medidas = {m["cuadro"]: m for m in mediciones}
    for p in planos[1:]:
        n = p["desde"]
        antes, despues = medidas[n - 2], medidas[n]
        delta = np.asarray(despues["centro_px"]) - antes["centro_px"]
        cortes.append(dict(cuadro=n, centros_px=[antes["centro_px"], despues["centro_px"]],
                           cambio_px=delta.tolist(), fase=despues["fase"]))
    estados = dict(montaje="APROBADA", exposicion="APROBADA",
                   sentido="APROBADA" if min(lados.values()) > 0 and min(sentido.values()) > 0 else "FALLIDA",
                   encuadre="APROBADA" if en_cuadro > 0 else "FALLIDA",
                   forma="APROBADA" if forma < 2 else "FALLIDA",
                   visibilidad="APROBADA" if not any(desacuerdos.values()) else "FALLIDA",
                   pintura="APROBADA" if mascara["desacuerdos"] == 0 else "FALLIDA")
    assert medidas[44]["fase"] == "primer golpe"
    assert all(m["guias_de_taza_visibles"] > 0 for m in mediciones)
    return dict(estados=estados, cortes=cortes, lados_eje=lados, avances_derecha_px=sentido,
                margen_minimo_marco_px=en_cuadro, peor_forma_media_pct=forma, muestras=controles,
                desacuerdos=desacuerdos, mascara=mascara, video=video, dibujos=mediciones)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--piloto", action="store_true")
    args = parser.parse_args()
    t30.torch.set_num_threads(4)
    guion = t30.leer(AQUI / "planos.json")
    filas = t30.leer(T30 / "poses.json")["poses"]
    planos = {p["id"]: p for p in guion["planos"]}
    cubiertos = [n for p in planos.values()
                 for n in range(p["desde"], p["hasta_sin_incluir"], guion["exposicion_cuadros"])]
    assert cubiertos == [f["cuadro"] for f in filas] and guion["fps"] == 24
    pasos = {16: "Antes del corte. La taza se mueve.", 18: "El canto entra en el centro de la acción.",
             36: "Último apoyo.", 42: "Último dibujo en el aire.", 44: "Primer golpe contra el piso.",
             46: "Punto alto del rebote.", 52: "La taza rueda de lado.", 80: "La taza queda quieta."}
    viñetas = [n for renglon in zip(*(p["viñetas"] for p in planos.values()), strict=True) for n in renglon]
    acciones = pasos.copy()
    acciones[0] = "La mesa, el libro y la taza."
    rodaje = Rodaje(guion, filas)
    fotos, tinta, medidas = {}, {}, {}
    for fila in filas:
        n = fila["cuadro"]
        if args.piloto and n not in pasos and n not in viñetas:
            continue
        plano = next(p for p in planos.values() if p["desde"] <= n < p["hasta_sin_incluir"])
        fotos[n], tinta[n], medidas[n] = rodaje.dibujar(plano, fila)
        if n in acciones:
            m = medidas[n]
            print(f'Plano {plano["id"]} · {n:02d} · {m["fase"]} · margen {m["margen_marco_px"]:.1f} px'
                  f' · máscara {m["mascara"]["desacuerdos"]} desacuerdos', flush=True)
    hoja("piloto.png" if args.piloto else "tira.png", "La taza que cae · cuadros del montaje",
         [(fotos[n], rotulo(planos, medidas[n]), pasos[n]) for n in pasos], 4)
    if args.piloto:
        t30.guardar(AQUI / "piloto.json", list(medidas.values()))
        return
    hoja("guion_grafico.png", "Guion gráfico · la taza que cae · lee por columnas",
         [(tinta[n], rotulo(planos, medidas[n]), acciones[n]) for n in viñetas], 3)
    video = codificar(guion, fotos.values())
    examen = verificar(guion, rodaje, filas, list(medidas.values()), video)
    t30.guardar(AQUI / "examen.json", examen)
    print(json.dumps(examen["estados"], ensure_ascii=False), flush=True)
    if "FALLIDA" in examen["estados"].values():
        raise SystemExit(1)


if __name__ == "__main__":
    main()
