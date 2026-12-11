"""Dibuja y colorea el plano del baño con la cámara, a escala, en CPU."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
spec = importlib.util.spec_from_file_location("prueba_t36", PROYECTO / "nivel_8_linea_limpia/lavabo/generar.py")
t36 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t36)
sys.path[:0] = [str(AQUI), str(PROYECTO / "nivel_6_color")]
import pintar_color as color
from escena import Bano, triangulos
from ensambles import Caja
from profundidad import Auditoria, profundidad_de_guia
from trazo_linea_limpia import Estilo, pintar_tinta
from trazo_linea_limpia_v2 import pintar_tinta as tinta_pulida

v, LADO = t36.v, 1080

BASE = {
    "cubierta": (246, 241, 229), "taza": (244, 242, 235), "cano": (120, 150, 147),
    "base_grifo": (122, 150, 147), "rejilla": (124, 147, 144),
    "vaso": (145, 183, 167), "tubo": (223, 131, 92), "tapa": (244, 226, 197),
    "cepillo": (63, 127, 125), "marco_espejo": (114, 139, 127), "espejo": (205, 224, 220),
    "pie_mueble": (128, 96, 76), "tirador": (99, 85, 62), "puerta": (201, 156, 114),
}


class Vista(v.Vista):
    def __init__(self, plano, avance, escala):
        u = avance**2 * (3 - 2 * avance)
        inicio, fin = np.asarray(plano["ojo_inicio"]), np.asarray(plano["ojo_fin"])
        self.ojo = (inicio + u * (fin - inicio)) / escala
        self.pivote = np.asarray(plano["mira"]) / escala
        direccion = self.pivote - self.ojo
        frente = color.unitarios(direccion)
        derecha = color.unitarios(np.cross([0, 1, 0], frente))
        arriba = np.cross(frente, derecha)
        self.giro = np.stack((derecha, arriba, frente))
        self.cam = v.td.e3.Camara(distancia=np.linalg.norm(direccion))
        self.escala = v.LADO / (2 * np.tan(np.radians(plano["campo_horizontal_grados"] / 2)))


def estilo(pieza, linea):
    detalle = linea.extra["nombre"]
    if pieza.startswith(("costado", "puerta", "travesano", "pie_mueble", "trasera", "tirador")):
        return Estilo(1.7, (75, 59, 49), curva=False)
    if pieza in ("espejo", "marco_espejo"):
        return Estilo(1.55, (71, 100, 91), curva=False)
    if pieza in ("vaso", "tapa", "tubo", "cepillo"):
        if detalle.startswith("cerda_"):
            return Estilo(1.15, (87, 104, 89), afinar=True)
        return Estilo(1.80, (45, 67, 65))
    modelo = t36.estilo(pieza, linea)
    return Estilo(modelo.grosor_px * .82, modelo.color, modelo.curva, modelo.afinar)


def contacto_sombra(x, z, x0, z0, rx, rz, amplitud):
    radio = np.hypot((x - x0) / rx, (z - z0) / rz)
    return amplitud * np.exp(-2.4 * radio**2)


def el_cuarto(vista, escena, n, ancho):
    horizontal = (np.arange(ancho, dtype=np.float32) + .5 - ancho / 2) / color.MUESTRAS
    vertical = (np.arange(n, dtype=np.float32) + .5 - n / 2) / color.MUESTRAS
    giro = vista.giro.astype(np.float32)
    rayos = (giro[2] + horizontal[None, :, None] / vista.escala * giro[0] -
             vertical[:, None, None] / vista.escala * giro[1])
    ojo = vista.ojo.astype(np.float32)
    pared = np.full((n, ancho), np.inf, dtype=np.float32)
    piso = pared.copy()
    np.divide(escena.pared - ojo[2], rayos[..., 2], where=rayos[..., 2] > 1e-6, out=pared)
    np.divide(escena.piso - ojo[1], rayos[..., 1], where=rayos[..., 1] < -1e-6, out=piso)
    es_piso = piso < pared
    distancia = np.minimum(pared, piso)
    if not np.isfinite(distancia).all():
        raise ValueError("La cámara sale del fondo construido.")
    x, y, z = (ojo + distancia[..., None] * rayos).transpose(2, 0, 1) * escena.escala
    luz = 5 * np.tanh(-x / 550) + 3 * np.tanh((y + 200) / 430)
    fondo = np.where(es_piso[..., None], [220., 207., 189.], [221., 230., 216.]) + luz[..., None]

    paso_x, paso_y = 178., 138.
    paredes_azulejo = (y <= 390) & ~es_piso
    ladrillo = np.floor((y + 24) / paso_y)
    junta = np.minimum(np.abs((y + 24 + paso_y / 2) % paso_y - paso_y / 2),
                       np.abs((x + ladrillo % 2 * paso_x/2 + paso_x/2) % paso_x - paso_x/2))
    fondo -= np.where(paredes_azulejo, 17 * np.clip((2.2-junta)/1.6, 0., 1.), 0.)[..., None]
    fondo += np.where((~es_piso & ~paredes_azulejo)[..., None], [10., 4., 8.], [0., 0., 0.])
    juntas_piso = np.minimum(np.abs((x + 140) % 280 - 140), np.abs((z + 128) % 256 - 128))
    fondo -= (es_piso * 20 * np.clip((2.8-juntas_piso)/2.0, 0., 1.))[..., None]
    # Oscurece el pie del mueble en el piso, directamente desde su huella en planta.
    distancia_pie = np.hypot(np.maximum(np.abs(x) - 289, 0), np.maximum(np.abs(z - 24) - 223, 0))
    baja = 29 * np.exp(-distancia_pie / 38) * es_piso
    union = 10 * np.exp(-np.abs(y - escena.plano["piso_y"]) / 24) * ~es_piso
    fondo -= (baja + union)[..., None]
    return np.clip(fondo, 0, 255).astype(np.uint8)


def sombras_de_huella(mm, escena):
    """Sombra corta en la cubierta, medida desde los apoyos y el cuerpo del cepillo."""
    x, z = mm[:, 0], mm[:, 2]
    huellas = escena.contactos["objetos"]
    sombras = {}
    for nombre, intensidad in (("vaso", 31), ("pasta", 34)):
        vertices = np.asarray(huellas[nombre]["huella_mm"])
        bajo, alto = vertices.min(0), vertices.max(0)
        cx, cz = (bajo + alto) / 2 + [5, 5]
        rx, rz = (alto - bajo) / 2
        afuera = np.maximum(0., np.hypot((x - cx) / rx, (z - cz) / rz) - .75)
        sombras[nombre] = intensidad * np.exp(-(afuera / .47)**2)
    cx, cz = huellas["cepillo"]["huella_mm"][0]
    apoyo = contacto_sombra(x, z, cx + 3, cz + 2, 17, 22, 29)
    cuerpo = escena.cepillo.vertices[:, [0, 2]] * escena.escala
    inicio, fin = cuerpo[np.argmin(cuerpo[:, 1])], cuerpo[np.argmax(cuerpo[:, 1])]
    eje = fin - inicio
    puntos = mm[:, [0, 2]] - [4, 5]
    u = np.clip(((puntos - inicio) @ eje) / (eje @ eje), 0, 1)
    distancia = np.linalg.norm(puntos - inicio - u[:, None] * eje, axis=1)
    sombras["cepillo"] = np.maximum(apoyo, 20 * np.exp(-(distancia / 12)**2))
    return sombras


def capa_color(vista, escena, mallas, regiones, paleta, ancho):
    n = v.LADO * color.MUESTRAS
    ancho_muestras = n * ancho // LADO
    fondo = el_cuarto(vista, escena, n, ancho_muestras)
    inv, ids, piezas = color.rasterizar(vista, mallas, regiones, v.LADO)
    y, x = np.nonzero(ids >= 0)
    visible = piezas[y, x]
    mm = color.posiciones(vista, (x + .5) / color.MUESTRAS, (y + .5) / color.MUESTRAS,
                          1 / inv[y, x], v.LADO) * escena.escala
    rgb = paleta[visible].copy()
    tono = 5 * np.tanh(-mm[:, 0] / 400)
    nombres = {p.pieza.nombre: i for i, p in enumerate(escena.piezas)}
    cubierta = visible == nombres["cubierta"]
    taza = visible == nombres["taza"]
    tono -= 19 * (cubierta & (mm[:, 1] < -.8))
    tono -= taza * np.clip(-mm[:, 1] / 4.1, 0, 29)
    if ancho == LADO:
        sombras = {}
        for obj, rx, rz, amplitud in (("vaso", 58, 50, 38), ("pasta", 24, 23, 30), ("cepillo", 19, 74, 22)):
            cx, cz = escena.plano[f"{obj}_xz"]
            if obj == "cepillo":
                cz = float(escena.cepillo.vertices[:, 2].mean() * escena.escala)
            sombras[obj] = contacto_sombra(mm[:, 0], mm[:, 2], cx + 5, cz + 8, rx, rz, amplitud)
    else:
        sombras = sombras_de_huella(mm, escena)
    apoyo_visible = {k: dict(max_niveles=round(float(s[cubierta].max()), 2),
                             muestras_con_3_niveles=int(np.count_nonzero(cubierta & (s >= 3))))
                     for k, s in sombras.items()}
    tono -= sum(sombras.values()) * cubierta
    brillo_espejo = np.clip((mm[:, 0] + .54 * (mm[:, 1] - 590) + 40) / 115, 0, 1)
    tono += 12 * brillo_espejo * (visible == nombres["espejo"])
    fondo[y, x + (ancho_muestras - n) // 2] = np.clip(rgb + tono[:, None], 0, 255)
    return Image.fromarray(fondo).resize((ancho, LADO), Image.Resampling.BOX), apoyo_visible


class Dibujante:
    def __init__(self, plano):
        self.escena = Bano(plano, t36.CATALOGO)
        self.plano = plano
        self.ancho = plano["cuadro"][0]
        self.taller, self.pincel = t36.director.Taller(), t36.director.Pincel()
        mallas, regiones, paleta = [], [], []
        for i, pieza in enumerate(self.escena.piezas):
            nombre = pieza.pieza.nombre
            tr = triangulos(pieza)
            mallas.extend((tr, tr[:, ::-1, :]))
            regiones.extend([i] * (2 * len(tr)))
            clave = nombre.split("_", 1)[0]
            paleta.append(BASE.get(nombre, BASE.get(clave, (171, 129, 94))))
        self.mallas = np.concatenate(mallas)
        self.regiones = np.array(regiones)
        self.paleta = np.array(paleta, dtype=float)

    def cuadro(self, avance):
        e = self.escena
        vista = Vista(self.plano, avance, e.escala)
        solidos = {p.pieza.nombre: p.solido(vista) for p in e.piezas}
        auditoria = Auditoria(vista, solidos)
        grupos, omisiones = [], {}
        for p in e.piezas:
            nombre = p.pieza.nombre
            if nombre == "cano":
                guias = t36.recortar_caño(p, vista, auditoria)
            else:
                guias, _ = auditoria.recortar(p.pieza, p.guias(vista), (nombre,) if isinstance(p, Caja) else ())
            grupos.append((p.pieza, guias))
            omisiones[nombre] = (nombre,)
        plan, lado = self.pincel.planear_escena(self.taller, grupos, e.semilla)
        dibujo, _ = self.taller.dibujar(plan, lado, e.semilla + 5000)
        self.pincel.ajustar_dibujo(dibujo, plan, lado)
        entintar = tinta_pulida if self.ancho != LADO else pintar_tinta
        tinta, _ = entintar(grupos, plan, dibujo, auditoria, omisiones, estilo, v.LADO, LADO,
                            profundidad_de_guia)
        base, sombras = capa_color(vista, e, self.mallas, self.regiones, self.paleta, self.ancho)
        if self.ancho != LADO:
            x = vista.proyectar(self.mallas.reshape(-1, 3))[:, 0]
            if min(x.min(), v.LADO - x.max()) < 3:
                raise ValueError("Una pieza sale de la ventana de cálculo de la tinta.")
            amplia = Image.new("RGB", base.size, "white")
            amplia.paste(tinta, ((self.ancho - LADO) // 2, 0))
            tinta = amplia
        imagen = color.componer(base, tinta, tinta=(37, 43, 43))
        visibles = {p.nombre: len(g) for p, g in grupos if p.nombre in ("vaso", "cepillo", "cano", "tubo", "tapa")}
        datos = dict(comparaciones=auditoria.muestras, desacuerdos=auditoria.desacuerdos,
                     guias_visibles=visibles, sombras_contacto=sombras, ojo_mm=(vista.ojo*e.escala).tolist())
        return imagen, datos


def resumir(datos):
    contactos = datos["contactos"]
    cuadros = datos.get("cuadros", [datos.get("foto")])
    resumen = dict(dibujos=len(cuadros),
                   comparaciones={k: sum(c["comparaciones"][k] for c in cuadros) for k in ("guias", "tinta")},
                   desacuerdos=sum(sum(c["desacuerdos"].values()) for c in cuadros))
    resumen["dibujos_con_todos_los_objetos"] = sum(all(v > 0 for v in c["guias_visibles"].values()) for c in cuadros)
    resumen["mayor_error_de_apoyo_mm"] = round(max(
        *contactos["apoyo_mueble_mm"].values(),
        *(d["error_apoyo_mm"] for d in contactos["objetos"].values())), 9)
    resumen["menor_distancia_al_borde_mm"] = round(min(d["margen_borde_mm"]
                                                        for d in contactos["objetos"].values()), 4)
    resumen["menor_holgura_taza_mueble_mm"] = round(min(
        val for k, val in contactos["holguras_mm"].items() if k.startswith("taza/")), 4)
    if all("sombras_contacto" in c for c in cuadros):
        resumen["sombras_contacto"] = {p: min(c["sombras_contacto"][p]["max_niveles"] for c in cuadros)
                                       for p in contactos["objetos"]}
    return resumen


def tira_panoramica(ruta, cuadros):
    ancho, alto, pie = 320, 180, 26
    hoja = Image.new("RGB", (4 * ancho, 2 * (alto + pie)), "white")
    texto = ImageDraw.Draw(hoja)
    for i, (foto, titulo) in enumerate(cuadros):
        x, y = (i % 4) * ancho, (i // 4) * (alto + pie)
        hoja.paste(foto.resize((ancho, alto), Image.Resampling.LANCZOS), (x, y))
        texto.text((x + 7, y + alto + 4), titulo, font=v.td._fuente(15), fill=(67, 66, 60))
    hoja.save(ruta)


def generar(salida, solo_foto, panoramico):
    plano = json.loads((AQUI / "plano.json").read_text(encoding="utf-8"))
    ancho = 1920 if panoramico else LADO
    plano["cuadro"] = [ancho, LADO]
    dibujante = Dibujante(plano)
    campo = np.radians(plano["campo_horizontal_grados"] / 2)
    datos = dict(contactos=dibujante.escena.contactos, cuadro=plano["cuadro"],
                 campo_horizontal_grados=round(float(np.degrees(2 * np.arctan(ancho / LADO * np.tan(campo)))), 3),
                 modo="línea limpia a color")
    if solo_foto:
        foto, datos["foto"] = dibujante.cuadro(.5)
        foto.save(salida / "bano.png")
    else:
        ruta = salida / "bano.mp4"
        n, fps = plano["dibujos"], plano["dibujos_por_segundo"]
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{ancho}x{LADO}", "-framerate", str(fps), "-i", "pipe:0", "-an", "-vf", f"fps={2*fps}",
               "-c:v", "libx264", "-threads", "3", "-pix_fmt", "yuv420p", "-crf", "17", "-movflags", "+faststart",
               str(ruta)]
        cuadros, tira = [], []
        seleccion = set(np.linspace(0, n-1, 8).round().astype(int))
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as video:
            for i in range(n):
                foto, medicion = dibujante.cuadro(i / (n-1))
                cuadros.append(medicion)
                if i in seleccion:
                    tira.append((foto, f"Dibujo {i + 1}"))
                if i == n//2:
                    foto.save(salida / "bano.png")
                if i % 8 == 0:
                    print(f"Dibujo {i + 1} de {n}", flush=True)
                video.stdin.write(foto.tobytes())
            video.stdin.close()
            if video.wait():
                raise RuntimeError("FFmpeg no pudo codificar el plano.")
        video = json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
             "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate", "-of", "json", str(ruta)]))["streams"][0]
        if (int(video["nb_read_frames"]), video["width"], video["height"], video["r_frame_rate"]) != (
                2*n, ancho, LADO, f"{2*fps}/1"):
            raise RuntimeError(f"El video no cumple el formato del plano: {video}")
        if panoramico:
            tira_panoramica(salida / "tira.png", tira)
        else:
            v.hoja(salida / "tira.png", [f for f, _ in tira], [t for _, t in tira], 4, 245)
        datos.update(cuadros=cuadros, video=video)
    datos["resumen"] = resumir(datos)
    v.guardar(salida / "medidas.json", datos)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--solo-foto", action="store_true")
    modo.add_argument("--resumir", action="store_true")
    ap.add_argument("--panoramico", action="store_true")
    ap.add_argument("--salida", type=Path)
    args = ap.parse_args()
    carpeta = AQUI / "panoramico" if args.panoramico else AQUI
    args.salida = args.salida or (carpeta / "previa" if args.solo_foto else carpeta)
    if args.resumir:
        ruta = args.salida / "medidas.json"
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        datos["resumen"] = resumir(datos)
        v.guardar(ruta, datos)
        print(json.dumps(datos["resumen"], indent=2, ensure_ascii=True))
        return
    t36.torch.set_num_threads(3)
    args.salida.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.salida, prefix=".bano_") as carpeta:
        generar(Path(carpeta), args.solo_foto, args.panoramico)
        for archivo in Path(carpeta).iterdir():
            shutil.move(archivo, args.salida / archivo.name)


if __name__ == "__main__":
    main()
