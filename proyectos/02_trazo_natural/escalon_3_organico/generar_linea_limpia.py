"""Genera en CPU la hoja, el giro a 1080p y las medidas de una figura orgánica."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
import torch
from PIL import Image, ImageChops, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from entintar_linea_limpia import ALTO, ANCHO, Dibujante, Vista, contrastes
from formas_linea_limpia import arbol, flor

FPS = 12
GIROS = np.linspace(0, 360, 49)
BASE_FFMPEG = ["ffmpeg", "-hide_banner", "-v", "error"]
VISTAS = {
    "arbol": [(a, h) for h in (11, 31) for a in (30, 120, 210, 300)],
    "flor": [(a, h) for h in (48, -36) for a in (30, 120, 210, 300)],
}
ADICIONALES = [(43, 17), (166, -12), (277, 39)]


def hoja(ruta, cuadros):
    lado, pie, margen = 306, 28, 10
    salida = Image.new("RGB", (4 * lado + 5 * margen, 2 * (lado + pie) + 3 * margen), "#f0ece2")
    rotulo = ImageDraw.Draw(salida)
    font = ImageFont.truetype(str(Path(os.environ["WINDIR"]) / "Fonts" / "segoeui.ttf"), 15)
    for i, (imagen, giro, altura) in enumerate(cuadros):
        x, y = margen + (i % 4) * (lado + margen), margen + (i // 4) * (lado + pie + margen)
        salida.paste(imagen, (x, y))
        rotulo.text((x + 7, y + lado + 4), f"Giro {giro % 360:g}° · altura {altura:.0f}°", font=font, fill="#47544e")
    salida.save(ruta)


def miniatura(imagen):
    margen = (ANCHO - ALTO) // 2
    return imagen.crop((margen, 0, margen + ALTO, ALTO)).resize((306, 306), Image.Resampling.LANCZOS)


def altura_giro(arbol_activo, giro):
    return 11. if arbol_activo else float(4 + 51 * np.sin(np.radians(giro % 360)))


def grabar(ruta, artista):
    receta = BASE_FFMPEG + ["-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ANCHO}x{ALTO}",
                            "-framerate", str(FPS), "-i", "pipe:0", "-an", "-vf", f"fps={FPS * 2}",
                            "-threads", "3", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
                            "-movflags", "+faststart", str(ruta)]
    datos, detalles = [], []
    with subprocess.Popen(receta, stdin=subprocess.PIPE) as ffmpeg:
        try:
            for i, giro in enumerate(GIROS):
                altura = altura_giro(artista.arbol, giro)
                imagen, fila, muestra = artista.cuadro(float(giro), altura)
                ffmpeg.stdin.write(imagen.tobytes())
                datos.append(fila)
                detalles.append(muestra)
                if i == 0:
                    primera = imagen
                if i % 12 == 0:
                    print(f"Giro {giro:g}°", flush=True)
        finally:
            ffmpeg.stdin.close()
        if ffmpeg.wait():
            raise RuntimeError("FFmpeg no pudo guardar el giro.")
    vista_inicial = Vista(artista.figura, GIROS[0], altura_giro(artista.arbol, GIROS[0]))
    vista_final = Vista(artista.figura, GIROS[-1], altura_giro(artista.arbol, GIROS[-1]))
    puntos = artista.figura.anclajes
    distancia = np.linalg.norm(vista_inicial.proyectar(puntos) - vista_final.proyectar(puntos), axis=1)
    retorno = dict(imagen_identica=ImageChops.difference(primera, imagen).getbbox() is None,
                   error_anclajes_px=float(distancia.max()))
    return datos, detalles, retorno


def revisar_video(ruta, datos, muestras):
    reporte = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                       "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate,codec_name",
                                       "-of", "json", str(ruta)])
    formato, = json.loads(reporte)["streams"]
    esperados = len(datos) * 2
    ffprobe = (int(formato["nb_read_frames"]), formato["width"], formato["height"], formato["r_frame_rate"])
    if ffprobe != (esperados, ANCHO, ALTO, f"{FPS*2}/1"):
        raise ValueError(f"Formato inesperado del video: {formato}")
    tira, medidas = [], []
    receta = BASE_FFMPEG + ["-threads", "2", "-i", str(ruta), "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]
    with subprocess.Popen(receta, stdout=subprocess.PIPE) as ffmpeg:
        for i in range(esperados):
            bloque = ffmpeg.stdout.read(ANCHO * ALTO * 3)
            imagen = Image.frombytes("RGB", (ANCHO, ALTO), bloque)
            fila = datos[i // 2]
            if i % 12 == 0 and i < esperados - 2:
                tira.append((miniatura(imagen), fila["giro"], fila["altura"]))
            gris = np.asarray(imagen.convert("L"), dtype=np.float32)
            medidas.append(contrastes(gris, muestras[i // 2]))
        if ffmpeg.stdout.read(1) or ffmpeg.wait():
            raise RuntimeError("El video decodificado tiene cuadros inesperados.")
    return formato, tira, medidas


def toda_legibilidad(vistas):
    legibilidad = {}
    for fila in vistas:
        for grosor, (total, legibles) in fila.items():
            med = legibilidad.setdefault(grosor, dict(muestras=0, legibles=0, cuadros=0))
            med["muestras"] += total
            med["legibles"] += legibles
            med["cuadros"] += int(legibles > 0)
    return legibilidad


def examen(artista, retorno, datos, medidas_video):
    geom = artista.figura.geometria
    filas = datos["hoja"] + datos["vistas_reservadas"] + datos["giro"]
    pruebas = dict(visibilidad=sum(f["desacuerdos"] for f in filas) == 0,
                   retorno=retorno["imagen_identica"] and retorno["error_anclajes_px"] <= 1e-8,
                   gesto_aprendido=all(f["mano"]["por_la_mano"] > 0 for f in filas))
    resumen = dict(retorno=retorno, muestras_visibilidad=sum(f["muestras"] for f in filas),
                   desacuerdos=sum(f["desacuerdos"] for f in filas),
                   trazos=sum(f["mano"]["trazos"] for f in filas),
                   trazos_de_la_mano=sum(f["mano"]["por_la_mano"] for f in filas),
                   detalle_png=toda_legibilidad(f["detalle"] for f in filas),
                   detalle_video=toda_legibilidad(medidas_video))
    if artista.arbol:
        resumen["mayor_corte_px"] = max((u["hueco_max_px"] for f in filas for u in f["uniones"].values()))
        resumen["muestras_uniones"] = sum(u["muestras"] for f in filas for u in f["uniones"].values())
        uniones = {u["rama"] for u in geom["ramas_y_raices"]}
        resumen["uniones_observadas"] = sorted({n for f in filas for n, u in f["uniones"].items() if u["madera"]})
        solapes = {s["masa"]: 0 for s in geom["masas"]}
        for f in filas:
            for nombre, (propios, tapados) in f["solapes"].items():
                solapes[nombre] += int(0 < tapados < propios)
        resumen["vistas_con_solape_parcial"] = solapes
        pruebas["construccion"] = (all(u["margen"] > 0 for u in geom["ramas_y_raices"])
                                   and all(m["margen_radial"] > 0 for m in geom["masas"]))
        pruebas["uniones"] = set(resumen["uniones_observadas"]) == uniones and resumen["mayor_corte_px"] <= 2
        pruebas["solapes"] = all(solapes.values())
        pruebas["detalle"] = any(m["legibles"] for m in resumen["detalle_png"].values())
    else:
        nombres = datos["giro"][0]["petalos"]
        caras = {n: [sum(f["petalos"][n][i] >= 256 for f in datos["giro"]) for i in (0, 1)] for n in nombres}
        resumen["cuadros_por_petalo_cara_y_reverso"] = caras
        pruebas["anclajes"] = geom["radio_base_max"] < 1 and geom["desvio_angular_grados"] < 1e-8 and geom["mismo_orden"]
        pruebas["cara_y_reverso"] = all(min(vistas) > 0 for vistas in caras.values())
    estados = {nombre: "APROBADA" if resultado else "FALLIDA" for nombre, resultado in pruebas.items()}
    estados.update(video="APROBADA", naturalidad_de_nivel="NO EJECUTADA")
    return resumen, estados


def generar(destino, artista, clave):
    vistas, datos = [], dict(hoja=[], vistas_reservadas=[])
    for i, (giro, altura) in enumerate(VISTAS[clave]):
        imagen, fila, _ = artista.cuadro(giro, altura, medir_solapes=artista.arbol)
        vistas.append((miniatura(imagen), giro, altura))
        datos["hoja"].append(fila)
        if i == 0:
            imagen.save(destino / "muestra.png")
        if not artista.arbol and (giro, altura) == (30, -36):
            imagen.save(destino / "reverso.png")
    hoja(destino / "hoja_vistas.png", vistas)
    print("Hoja lista", flush=True)
    for giro, altura in ADICIONALES:
        _, fila, _ = artista.cuadro(giro, altura, medir_solapes=artista.arbol)
        datos["vistas_reservadas"].append(fila)
    ruta = destino / "giro_1080p.mp4"
    datos["giro"], muestras, retorno = grabar(ruta, artista)
    formato, tira, medidas_video = revisar_video(ruta, datos["giro"], muestras)
    hoja(destino / "tira_video.png", tira)
    resumen, pruebas = examen(artista, retorno, datos, medidas_video)
    informe = dict(geometria=artista.figura.geometria, formato=formato, pruebas=pruebas, resumen=resumen,
                   medidas_detalle_video=medidas_video, **datos)
    (destino / "medidas.json").write_text(json.dumps(informe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(dict(formato=formato, pruebas=pruebas, resumen=resumen), ensure_ascii=False), flush=True)
    return "FALLIDA" not in pruebas.values()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figura", choices=("arbol", "flor"))
    parser.add_argument("--previa", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(3)
    es_arbol = args.figura == "arbol"
    destino = AQUI / ("arbol_linea_limpia" if es_arbol else "flor_radial")
    figura = arbol() if es_arbol else flor()
    artista = Dibujante(figura, es_arbol)
    if args.previa:
        giro, altura = VISTAS[args.figura][0]
        imagen, fila, _ = artista.cuadro(giro, altura, medir_solapes=es_arbol)
        imagen.save(destino / "previa.png")
        print(json.dumps(dict(geometria=figura.geometria, cuadro=fila), ensure_ascii=False), flush=True)
        return
    with TemporaryDirectory(prefix=".render_", dir=destino) as carpeta:
        temporal = Path(carpeta)
        pasa = generar(temporal, artista, args.figura)
        for archivo in temporal.iterdir():
            archivo.replace(destino / archivo.name)
    if not pasa:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
