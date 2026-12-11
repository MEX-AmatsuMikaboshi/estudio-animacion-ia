"""Genera las vistas, el giro a 1080p y sus comprobaciones en CPU."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from dibujo import ANCHO, LADO, MARGEN, SEMILLA, Dibujante, Vista, medir_detalle


PASO = 5
FPS = 12
GRADOS = list(range(0, 361, PASO))
VISTAS = [(0, 19), (45, 19), (90, 19), (135, 19), (180, 19), (225, 19), (270, 19), (315, 43)]
FFMPEG = ["ffmpeg", "-hide_banner", "-loglevel", "error"]


def guardar(destino, datos):
    destino.write_text(json.dumps(datos, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def miniatura(imagen, ancho):
    cuadro = imagen.crop((MARGEN, 0, MARGEN + LADO, LADO))
    return cuadro.resize((ancho, ancho), Image.Resampling.LANCZOS)


def hoja(destino, vistas):
    ancho, pie, espacio = 330, 28, 12
    fondo = Image.new("RGB", (4 * ancho + 5 * espacio, 2 * (ancho + pie) + 3 * espacio), "#f7f3ea")
    rotulos = ImageDraw.Draw(fondo)
    fuente = ImageFont.truetype(str(Path(os.environ["WINDIR"]) / "Fonts/segoeui.ttf"), 14)
    for i, (vista, titulo) in enumerate(vistas):
        x = espacio + i % 4 * (ancho + espacio)
        y = espacio + i // 4 * (ancho + pie + espacio)
        fondo.paste(vista, (x, y))
        rotulos.text((x + 8, y + ancho + 4), titulo, font=fuente, fill="#445344")
    fondo.save(destino)


def codificar(ruta, artista):
    comando = FFMPEG + ["-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ANCHO}x{LADO}", "-framerate",
                        str(FPS), "-i", "pipe:0", "-an", "-vf", f"fps={2 * FPS}", "-threads", "3", "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-crf", "17", "-movflags", "+faststart", str(ruta)]
    pinturas, miniaturas, datos = [], {}, []
    with subprocess.Popen(comando, stdin=subprocess.PIPE) as video:
        try:
            for giro in GRADOS:
                imagen, fila, nervios = artista.cuadro(Vista.orbital(giro, 19))
                video.stdin.write(imagen.tobytes())
                datos.append(dict(giro=giro, altura=19, **fila))
                pinturas.append(nervios)
                if giro in {a for a, h in VISTAS if h == 19}:
                    miniaturas[giro, 19] = miniatura(imagen, 330)
                if giro == 45:
                    imagen.save(ruta.with_name("planta.png"))
                if giro % 45 == 0:
                    print(f"Giro {giro}°", flush=True)
        finally:
            video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg no pudo codificar el giro.")
    return pinturas, miniaturas, datos


def decodificar(ruta, muestras):
    info = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                    "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate,codec_name",
                                    "-of", "json", str(ruta)])
    formato, = json.loads(info)["streams"]
    esperado = len(muestras) * 2, ANCHO, LADO, f"{2 * FPS}/1"
    obtenido = int(formato["nb_read_frames"]), formato["width"], formato["height"], formato["r_frame_rate"]
    if obtenido != esperado:
        raise ValueError(f"Formato inesperado del giro: {formato}")
    prueba, tira = [], []
    comando = FFMPEG + ["-threads", "3", "-i", str(ruta), "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]
    with subprocess.Popen(comando, stdout=subprocess.PIPE) as video:
        for i in range(esperado[0]):
            bloque = video.stdout.read(ANCHO * LADO * 3)
            if len(bloque) != ANCHO * LADO * 3:
                raise ValueError(f"Cuadro incompleto al decodificar el giro: {i}")
            imagen = Image.frombytes("RGB", (ANCHO, LADO), bloque)
            gris = np.asarray(imagen.convert("L"), dtype=np.float32)
            giro = GRADOS[i // 2]
            if i % 2 == 0 and giro in range(0, 360, 45):
                tira.append((miniatura(imagen, 330), f"{giro}°"))
            prueba.append(dict(cuadro=i + 1, giro=giro, detalle={k: medir_detalle(gris, m) for k, m in muestras[i // 2].items()}))
        if video.stdout.read(1) or video.wait():
            raise RuntimeError("La decodificación del video entregó cuadros inesperados.")
    return formato, prueba, tira


def resumir(artista, cerca, originales, video):
    nombres = {t.nombre: t.ancho for t in artista.trazos if t.prueba}
    tabla = {}
    for nombre, ancho in nombres.items():
        orig = [f["detalle"].get(nombre, {"sin_tapado": 0., "legible": False}) for f in originales]
        mp4 = [f["detalle"].get(nombre, {"sin_tapado": 0., "legible": False}) for f in video]
        aparente = [f["ancho_aparente_px"] for f in mp4 if f["legible"] and f["ancho_aparente_px"] is not None]
        estados = [f["sin_tapado"] for f in orig[:-1]]
        reapariciones = [GRADOS[i] for i, f in enumerate(estados) if f > 0 and estados[i - 1] == 0]
        tabla[nombre] = dict(grosor_nominal_px=ancho, cerca=cerca["detalle"][nombre],
                             dibujos_legibles=sum(f["legible"] for f in orig),
                             cuadros_mp4_legibles=sum(f["legible"] for f in mp4),
                             ancho_mp4_aparente_mediano_px=round(float(np.median(aparente)), 3) if aparente else None,
                             angulos_tapados=[GRADOS[i] for i, f in enumerate(estados) if f == 0],
                             angulos_reaparicion=reapariciones)
    anclajes = [Vista.orbital(a, 19).proyectar(artista.anclajes) for a in (0, 360)]
    comp = [cerca, *originales]
    huecos = [h for m in comp for v in m["bordes_con_cortes"].values() for h in v]
    uniones = [h for m in comp for _, h in m["uniones"]["huecos"]]
    return dict(retorno_anclajes_px=float(np.linalg.norm(anclajes[0] - anclajes[1], axis=1).max()),
                cortes_bordes=len(huecos), max_corte_borde_px=max(huecos, default=0),
                cortes_uniones=len(uniones), max_corte_union_px=max(uniones, default=0),
                muestras_uniones=sum(m["uniones"]["muestras"] for m in comp),
                muestras_uniones_tapadas=sum(m["uniones"]["ocultas"] for m in comp),
                trazos_mano={k: sum(m["mano"][k] for m in comp) for k in cerca["mano"]},
                detalle=tabla)


def generar(destino, previa):
    artista = Dibujante()
    imagen, cerca, _ = artista.cuadro(Vista.acercamiento(artista.cerca), cerca=True)
    imagen.save(destino / "detalle_1080p.png")
    if previa:
        imagen, datos, _ = artista.cuadro(Vista.orbital(45, 19))
        imagen.save(destino / "planta.png")
        guardar(destino / "medidas.json", dict(geometria=artista.geometria(), cerca=cerca, vista=datos))
        return
    ruta = destino / "giro_1080p.mp4"
    muestras, minis, dibujos = codificar(ruta, artista)
    formato, cuadros, tira = decodificar(ruta, muestras)
    a, h = VISTAS[-1]
    elevada, datos_elevada, _ = artista.cuadro(Vista.orbital(a, h))
    minis[a, h] = miniatura(elevada, 330)
    hoja(destino / "hoja_vistas.png", [(minis[a, h], f"Giro {a}° · Cámara a {h}°") for a, h in VISTAS])
    hoja(destino / "tira_mp4.png", tira)
    resumen = resumir(artista, cerca, dibujos, cuadros)
    resumen["vista_elevada"] = datos_elevada
    guardar(destino / "medidas.json", dict(semilla=SEMILLA, resumen=resumen, geometria=artista.geometria(),
                                           formato=formato, detalle_cerca=cerca, dibujos=dibujos, cuadros_mp4=cuadros))
    print(json.dumps({k: v for k, v in resumen.items() if k not in ("detalle", "vista_elevada")}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previa", action="store_true")
    parser.add_argument("--salida", type=Path)
    args = parser.parse_args()
    salida = args.salida or (AQUI / "previa" if args.previa else AQUI)
    salida.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".t38_", dir=salida) as temporal:
        generar(Path(temporal), args.previa)
        for listo in Path(temporal).iterdir():
            listo.replace(salida / listo.name)


if __name__ == "__main__":
    main()
