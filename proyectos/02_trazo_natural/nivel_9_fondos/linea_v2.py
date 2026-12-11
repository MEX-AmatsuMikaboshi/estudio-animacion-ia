"""Composición y verificación común de los fondos sin color."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parent
sys.path.insert(0, str(PROYECTO / "nivel_8_linea_limpia/volumen"))

from demostracion import Entintador, cocina, guardar, leer, plano_fijo
from video_linea import ver_video


def plano_en(plano, avance):
    u = avance**2 * (3 - 2*avance)
    inicio, fin = np.asarray([plano["ojo_inicio"], plano["ojo_fin"]], dtype=float)
    return dict(plano, ojo_inicio=(inicio + u*(fin - inicio)).tolist())


def codificar(ruta, cuadro, dibujos, fps, render):
    ancho, alto = cuadro
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
           "-video_size", f"{ancho}x{alto}", "-framerate", str(fps), "-i", "pipe:0", "-an",
           "-vf", f"fps={2*fps}", "-c:v", "libx264", "-threads", "3", "-pix_fmt", "yuv420p",
           "-qp", "17", "-g", "1", "-movflags", "+faststart", str(ruta)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as video:
        for indice in range(dibujos):
            foto = render(indice)
            if foto.size != (ancho, alto):
                raise ValueError(foto.size)
            video.stdin.write(foto.convert("RGB").tobytes())
            if indice % 8 == 0 or indice == dibujos-1:
                print(f"{ruta.stem}: dibujo {indice+1}/{dibujos}", flush=True)
        video.stdin.close()
        if video.wait():
            raise RuntimeError(f"FFmpeg no pudo escribir {ruta.name}.")


def extraer(ruta, indices, ancho=620, alto=349):
    filtro = "+".join(f"eq(n,{2*i})" for i in indices)
    datos = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(ruta), "-vf",
                                     f"select='{filtro}',scale={ancho}:{alto}:flags=lanczos",
                                     "-threads", "1", "-fps_mode", "passthrough", "-pix_fmt", "rgb24",
                                     "-f", "rawvideo", "-"])
    tamaño = ancho*alto*3
    if len(datos) != len(indices)*tamaño:
        raise ValueError(f"Faltan cuadros al leer {ruta.name}.")
    return [Image.frombytes("RGB", (ancho, alto), datos[i:i+tamaño])
            for i in range(0, len(datos), tamaño)]


def tira(ruta, filas, indices, fps):
    ancho, alto = filas[0][1][0].size
    cabecera, pie, espacio = 34, 25, 8
    hoja = Image.new("RGB", (len(indices)*(ancho+espacio)-espacio, len(filas)*(cabecera+alto+pie)), "white")
    texto = ImageDraw.Draw(hoja)
    for j, (nombre, fotos) in enumerate(filas):
        y = j*(cabecera+alto+pie)
        texto.text((8, y+4), nombre, fill="black", font=cocina.v.td._fuente(21))
        for i, (foto, cuadro) in enumerate(zip(fotos, indices, strict=True)):
            x = i*(ancho+espacio)
            hoja.paste(foto, (x, y+cabecera))
            texto.text((x+8, y+cabecera+alto+3), f"{cuadro/fps:.2f} s", fill="black",
                       font=cocina.v.td._fuente(15))
    hoja.save(ruta)


def tira_comparativa(ruta, anterior, nueva, indices, fps):
    anterior_gris = [imagen.convert("L").convert("RGB") for imagen in extraer(anterior, indices)]
    tira(ruta, [("Versión anterior en gris", anterior_gris), ("Línea v2", extraer(nueva, indices))], indices, fps)


def rodar(lugar, salida, plano, render, contactos, original=None, extra=None):
    n, fps = plano["dibujos"], plano["dibujos_por_segundo"]
    registros = []
    salida.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=salida, prefix=".render_") as temporal:
        carpeta = Path(temporal)

        def dibujar(i):
            fijo = plano_en(plano, i/(n-1))
            imagen, datos = render(fijo, i)
            datos["dibujo"] = i+1
            registros.append(datos)
            if i == n//2:
                imagen.save(carpeta / f"{lugar}.png")
            return imagen

        ruta = carpeta / f"{lugar}.mp4"
        codificar(ruta, plano["cuadro"], n, fps, dibujar)
        try:
            video = ver_video(ruta, *plano["cuadro"], 2*fps, n)
        except (ValueError, subprocess.CalledProcessError):
            ruta.replace(salida / f".{lugar}_pendiente.mp4")
            guardar(salida / ".medidas_pendientes.json", dict(plano=plano, contactos=contactos, cuadros=registros))
            raise
        indices = [0, n//2, n-1]
        if original is not None:
            tira_comparativa(carpeta / "antes_y_despues.png", original, ruta, indices, fps)
        else:
            tira(carpeta / "tira.png", [("Línea v2", extraer(ruta, indices))], indices, fps)
        desacuerdos = sum(c["desacuerdos"] for c in registros)
        if desacuerdos:
            raise ValueError(f"Los métodos de visibilidad discrepan en {desacuerdos} muestras.")
        resumen = dict(comparaciones=sum(c["comparaciones"] for c in registros), desacuerdos=desacuerdos)
        if extra is not None:
            resumen.update(extra(registros))
        guardar(carpeta / "medidas.json", dict(plano=plano, video=video, contactos=contactos,
                                               resumen=resumen, cuadros=registros))
        for archivo in carpeta.iterdir():
            archivo.replace(salida / archivo.name)
    print(resumen, flush=True)
