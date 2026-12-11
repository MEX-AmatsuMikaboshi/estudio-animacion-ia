"""Dibuja T30 con el director v6 en CPU y examina el video en dos."""
import argparse
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
AQUI = Path(__file__).resolve().parent
ESCENA_T24 = AQUI.parents[1] / "nivel_4_3d" / "escena_permanencia"
sys.path[:0] = [str(AQUI), str(ESCENA_T24), str(AQUI.parents[3] / "herramientas")]

import numpy as np
import torch
from PIL import Image, ImageDraw
from scipy.spatial.distance import pdist

import trazo_director_v6 as director
from fija import TRIANGULOS, a_escena, figura, v
from poses import MALLAS, NIVEL_4, Pose, VERTICES, escena, guardar, leer, taza
from profundidad import Guia, finamente, guias_solido, profundidad_de_guia, vertices_caja
from visibilidad import MARGEN, ExamenVisibilidad, Triangulos

LADO, SS = 720, 3
PAPEL = (250, 248, 243)
TINTA = (45, 42, 39)
CUP = ("taza_cuerpo", "taza_asa")
v.LADO = LADO
td = director.td
modulo = importlib.util.spec_from_file_location("guias_t22", NIVEL_4 / "objetos_reales" / "taza" / "dibujar.py")
referencia = importlib.util.module_from_spec(modulo)
modulo.loader.exec_module(referencia)


def pose(fila):
    return Pose(np.array(fila["centro"]), np.array(fila["giro"]), fila["fase"], fila["vuelco_rad"], fila["rollo_rad"])


class Toma:
    def __init__(self, modo, filas):
        self.modo = modo
        limpio, self.cajas, _, _ = director.leer_guion(escena())
        self.semilla = limpio["semilla"]
        self.marcas = limpio["calcomanias"]
        self.vertices = [vertices_caja(p) for p in self.cajas]
        self.mesa = {p.nombre: x[TRIANGULOS] for p, x in zip(self.cajas, self.vertices, strict=True)}
        self.taza = [td.Pieza(nombre, "cilindro", 1., 1., 1.) for nombre in CUP]
        self.piso = td.Pieza("piso", "caja", 1., 1., 1.)
        self.encuadre = np.vstack([*self.vertices, *(pose(f).transformar(VERTICES[0])[::12] for f in filas)])

    def vista(self, t):
        if self.modo == "fija":
            return v.Vista(self.encuadre, 17., 18.)
        u = np.clip((t - .89) / (3.2 - .89), 0., 1.)
        eased = u * u * (3 - 2 * u)
        return v.Vista(self.encuadre, -63. + 141. * eased, 18. + 9. * np.sin(np.pi * u))

    def fondo(self, vista, examen):
        grupos = []
        for pieza in self.cajas:
            guias = list(guias_solido(pieza, vista))
            fig = figura(pieza, vista)
            for marca in self.marcas:
                if marca["pieza"] != pieza.nombre:
                    continue
                cara = td.cara_caja(fig, marca["cara"])
                if np.dot(cara.normal, vista.cam.posicion - cara.origen) <= 0:
                    continue
                for j, trazo in enumerate(marca["trazos"]):
                    uv = marca["centro"] + np.asarray(trazo) * marca["tam"]
                    nombre = f"marca/{pieza.nombre}/{marca['cara']}/{j}"
                    guias.append(Guia(a_escena(cara.puntos(uv), vista), "arista", nombre))
            lineas, _ = examen.recortar(pieza, guias, (pieza.nombre,))
            grupos.append((pieza, lineas))
        # Tres marcas breves sobre el suelo, a la altura del contacto de la taza.
        suelo = [Guia(np.array([[a, 0., z], [b, 0., z]]), "arista", f"piso/{i}")
                 for i, (a, b, z) in enumerate([(-1.66, -1.12, .86), (.70, 1.26, .90), (2.03, 2.50, .75)])]
        lineas, _ = examen.recortar(self.piso, suelo)
        grupos.append((self.piso, lineas))
        return grupos

    def frente(self, vista, examen, postura):
        curvas = referencia.guias(postura.hacia_taza(vista.ojo))
        nombres_cuerpo = ("base", "labio", "borde_interior", "fondo_interior")
        grupos, detalle = [], {}
        for pieza, lineas_locales in zip(self.taza, curvas, strict=True):
            grupo = []
            for j, (p, sub, cerrada) in enumerate(lineas_locales):
                if pieza.nombre == CUP[1]:
                    nombre = f"asa/{j}"
                elif sub == "elipse":
                    nombre = nombres_cuerpo[j]
                else:
                    nombre = f"pared/{j}"
                grupo.append(Guia(postura.desde_taza(p), sub, nombre, cerrada))
            lineas, detalle[pieza.nombre] = examen.recortar(pieza, grupo)
            # Los fragmentos subpíxel se cuentan en la prueba y se omiten al pintar.
            grupos.append((pieza, [l for l in lineas if td.e3._largo(l.P) >= 1.2]))
        return grupos, detalle


def dibujar(taller, pincel, grupos, semilla):
    plan, lado = pincel.planear_escena(taller, grupos, semilla)
    dibujo, cuenta = taller.dibujar(plan, lado, semilla + 5000)
    pincel.ajustar_dibujo(dibujo, plan, lado)
    return list(zip(plan, dibujo, strict=True)), cuenta


def visibilidad_tinta(xy, origen, linea, examen):
    puntos = profundidad_de_guia(xy, linea, examen.vista)
    libres = examen.libres(puntos, origen, "tinta", (origen,))
    for punto, direccion in linea.extra["cortes"]:
        delta = xy - punto
        libres &= ~((delta @ direccion > 0) & (np.sum(delta ** 2, axis=1) < 12 ** 2))
    return libres


def pintar(imagen, lista, examen):
    tinta_centro, pixeles = [], {}
    for trazo, d in lista:
        xy = d["xy_t"][:, :2]
        origen = trazo.pieza
        linea = trazo.linea
        lo = np.maximum(0, np.floor(xy.min(0) - 7)).astype(int)
        hi = np.minimum(LADO, np.ceil(xy.max(0) + 7)).astype(int)
        tam = tuple(hi - lo)
        es_marca = linea.extra["nombre"].startswith("marca/")
        if origen == "piso":
            grosor, color = 1.85, (198, 191, 179)
        elif es_marca:
            grosor, color = 1.85, (111, 101, 88)
        else:
            grosor, color = (2.2, TINTA) if origen in CUP else (2.55, TINTA)
        capa = Image.new("L", tuple(n * SS for n in tam))
        td.e3.pintar(ImageDraw.Draw(capa), [d], desp=-lo, zoom=SS, grosor=grosor, colores={"contorno": 255})
        alpha = np.array(capa.resize(tam, Image.Resampling.LANCZOS))
        y, x = np.nonzero(alpha)
        centros = np.column_stack((x, y)) + lo + .5
        visibles = visibilidad_tinta(centros, origen, linea, examen)
        alpha[y[~visibles], x[~visibles]] = 0
        nombre = linea.extra["nombre"] if origen in CUP else origen
        pixeles[nombre] = pixeles.get(nombre, 0) + int(np.count_nonzero(alpha >= 45))
        imagen.paste(color, tuple(lo), Image.fromarray(alpha))
        if origen in CUP:
            visibles = visibilidad_tinta(xy, origen, linea, examen)
            tinta_centro.append(xy[visibles])
    return tinta_centro, pixeles


def medir_forma(tinta, grupos, postura, vista):
    exactas = [l.P for _, group in grupos for l in group]
    if not exactas:
        return {}
    muestras = np.concatenate(tinta)
    assert len(muestras), "La taza tiene guías visibles pero todas las líneas de tinta quedaron recortadas."
    inicio = np.concatenate([p[:-1] for p in exactas])
    fin = np.concatenate([p[1:] for p in exactas])
    distancias = td._dist2d(muestras, inicio, fin)
    aros = taza.anillos_cuerpo()[[0, 1]]
    diametro = max(float(pdist(vista.proyectar(postura.desde_taza(aro))).max()) for aro in aros)
    return dict(media_px=float(distancias.mean()), media_pct=100 * float(distancias.mean()) / diametro,
                p95_pct=100 * float(np.percentile(distancias, 95)) / diametro, diametro_px=diametro,
                puntos_tinta=len(distancias))


def video(nombre, imagenes):
    temporal, destino = AQUI / f"{nombre}.tmp.mp4", AQUI / f"{nombre}.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LADO}x{LADO}",
           "-framerate", "24", "-i", "pipe:0", "-an", "-c:v", "libx264", "-threads", "3", "-qp", "16",
           "-g", "1", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temporal)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as salida:
        for imagen in imagenes:
            datos = imagen.tobytes()
            salida.stdin.write(datos)
            salida.stdin.write(datos)
        salida.stdin.close()
        if salida.wait():
            raise RuntimeError(f"FFmpeg no pudo codificar {nombre}")
    metadatos = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
         "stream=nb_read_frames,r_frame_rate,avg_frame_rate,width,height", "-of", "json", str(temporal)]))["streams"][0]
    md5 = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(temporal), "-f", "framemd5", "-"], text=True)
    filas = [line.split(",") for line in md5.splitlines() if line and not line.startswith("#")]
    hashes = [fila[-1].strip() for fila in filas]
    pares = sum(a == b for a, b in zip(hashes[::2], hashes[1::2], strict=True))
    n = 2 * len(imagenes)
    assert metadatos["avg_frame_rate"] == metadatos["r_frame_rate"] == "24/1"
    assert len(filas) == int(metadatos["nb_read_frames"]) == n and pares == len(imagenes)
    assert [int(fila[2]) for fila in filas] == list(range(n)) and all(int(fila[3]) == 1 for fila in filas)
    temporal.replace(destino)
    return dict(**metadatos, pares_identicos=pares, dibujos_distintos=len(set(hashes)), md5_decodificado=hashes)


def tira(nombre, imagenes, filas, eventos):
    momentos = [("Deslizamiento", .72), ("Último apoyo", eventos["suelta_s"]),
                ("Caída", (eventos["suelta_s"] + eventos["primer_golpe_s"]) / 2),
                ("Primer golpe", eventos["primer_golpe_s"]), ("Punto alto del rebote", eventos["cima_rebote_s"]),
                ("Apoyo de lado", eventos["lado_s"]), ("Rodada", (eventos["lado_s"] + eventos["reposo_s"]) / 2),
                ("Reposo", 3.)]
    seleccion, detalle = [], []
    for titulo, t in momentos:
        i = min(range(len(filas)), key=lambda i: abs(filas[i]["tiempo_pose_s"] - t))
        n, ts = filas[i]["cuadro"], filas[i]["tiempo_video_s"]
        seleccion.append(i)
        detalle.append(dict(titulo=titulo, cuadro=n, tiempo_video_s=ts))
    ancho, alto = 320, 352
    hoja = Image.new("RGB", (4 * ancho, 2 * alto), PAPEL)
    texto = ImageDraw.Draw(hoja)
    for k, (i, etiqueta) in enumerate(zip(seleccion, detalle, strict=True)):
        izq, arriba = (k % 4) * ancho, (k // 4) * alto
        im = imagenes[i]
        hoja.paste(im.resize((ancho, ancho), Image.Resampling.LANCZOS), (izq, arriba))
        x, y = [round(v) for v in filas[i]["centro_px"]]
        recorte = im.crop((x - 39, y - 39, x + 39, y + 39)).resize((86, 86), Image.Resampling.LANCZOS)
        hoja.paste(recorte, (izq + 7, arriba + 7))
        texto.rectangle((izq + 6, arriba + 6, izq + 93, arriba + 93), outline=(170, 163, 151))
        titulo = f'{etiqueta["titulo"]} · {etiqueta["cuadro"]} · {etiqueta["tiempo_video_s"]:.2f} s'
        texto.text((izq + 8, arriba + ancho + 2), titulo, font=td._fuente(17), fill=TINTA)
    hoja.save(AQUI / f"tira_{nombre}.png")
    return detalle


def camara(nombre, filas, eventos, sondeo=False):
    toma = Toma(nombre, filas)
    imagenes, mediciones = [], []
    fondo_fijo = None
    if not sondeo:
        taller, pincel = director.Taller(), director.Pincel()
    for f in filas:
        postura = pose(f)
        n = f["cuadro"]
        vista = toma.vista(f["tiempo_video_s"])
        piezas = {k: Triangulos(m, vista) for k, m in toma.mesa.items()}
        for k, m, ve in zip(CUP, MALLAS, VERTICES, strict=True):
            piezas[k] = Triangulos(postura.transformar(ve)[m.caras], vista)
        examen = ExamenVisibilidad(vista, piezas)
        frente, detalle = toma.frente(vista, examen, postura)
        asa = sum(g["visibles"] for g in detalle[CUP[1]].values())
        cuerpo = sum(g["visibles"] for g in detalle[CUP[0]].values())
        interior = sum(g["visibles"] for k, g in detalle[CUP[0]].items() if "interior" in k)
        if sondeo:
            print(n, postura.fase, cuerpo, asa, interior)
            continue
        if fondo_fijo is None or nombre == "orbita":
            examen_fondo = ExamenVisibilidad(vista, {k: m for k, m in piezas.items() if k not in CUP})
            grupos = toma.fondo(vista, examen_fondo)
            fondo_fijo, cuenta_fondo = dibujar(taller, pincel, grupos, toma.semilla)
            # Las guías tras la taza se auditan también, aunque el fondo fijo conserve los trazos.
        for trazo, _ in fondo_fijo:
            puntos = finamente(trazo.linea.P3, vista)
            examen.libres(puntos, trazo.pieza, "guias", (trazo.pieza,))
        imagen = Image.new("RGB", (LADO, LADO), PAPEL)
        _, pixeles = pintar(imagen, fondo_fijo, examen)
        taza_dibujada, cuenta_taza = dibujar(taller, pincel, frente, toma.semilla + 1)
        tinta, pixeles_taza = pintar(imagen, taza_dibujada, examen)
        forma = medir_forma(tinta, frente, postura, vista)
        centro = vista.proyectar(postura.centro[None])[0]
        mediciones.append(dict(**f, centro_px=centro.tolist(), asa=asa, interior=interior,
                               forma=forma, detalle=detalle, pixeles=dict(pixeles, **pixeles_taza),
                               muestras=examen.muestras, empates=examen.empates, desacuerdos=examen.desacuerdos,
                               tapados=examen.tapados, mano_taza=cuenta_taza, mano_fondo=cuenta_fondo))
        imagenes.append(imagen)
        if n % 10 == 0:
            print(nombre, n, f'forma {forma.get("media_pct", 0.):.3f} % · asa {asa} · interior {interior}', flush=True)
    if sondeo:
        return
    peores = [r["forma"]["media_pct"] for r in mediciones if r["forma"]]
    estados = dict(forma="APROBADA" if max(peores) <= 2. else "FALLIDA",
                   visibilidad="APROBADA", exposicion="APROBADA")
    resumen = dict(estados=estados, peor_forma_media_pct=max(peores), mediana_forma_media_pct=float(np.median(peores)),
                   video=video(nombre, imagenes), tira=tira(nombre, imagenes, mediciones, eventos),
                   margen_profundidad_u=MARGEN)
    for clave in ("muestras", "empates", "desacuerdos"):
        resumen[clave] = {k: sum(f[clave][k] for f in mediciones) for k in ("guias", "tinta")}
    guardar(AQUI / f"examen_{nombre}.json", dict(resumen=resumen, poses=mediciones))
    print(json.dumps(resumen["estados"], ensure_ascii=False), f"peor forma: {max(peores):.3f} %", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("camara", choices=("fija", "orbita"))
    ap.add_argument("--sondeo", action="store_true", help="Mide guías del asa e interior sin cargar la mano.")
    args = ap.parse_args()
    torch.set_num_threads(4)
    datos = leer(AQUI / "poses.json")
    camara(args.camara, datos["poses"], datos["eventos"], args.sondeo)


if __name__ == "__main__":
    main()
