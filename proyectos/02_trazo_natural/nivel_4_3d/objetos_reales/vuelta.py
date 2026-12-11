"""Hoja, animación y controles compartidos por los objetos de T22."""
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageSequence

import trazo_director_v2 as td

LADO = 480
FPS = 12
SS = 3
GROSOR = 2.4
GIRO_INICIAL = 24
ALTURAS = (-20, 0, 55)


def guardar(ruta, datos):
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


class Vista:
    def __init__(self, vertices, vuelta, altura):
        self.pivote = (vertices.min(0) + vertices.max(0)) / 2
        radio = float(np.linalg.norm(vertices - self.pivote, axis=1).max())
        distancia = 4.4 * radio
        self.giro = td.e3._rot(0, -altura, 0) @ td.e3._rot(vuelta, 0, 0)
        self.cam = td.e3.Camara(distancia=distancia)
        self.escala = .42 * LADO * np.sqrt(distancia ** 2 - radio ** 2) / radio
        self.ojo = self.pivote + self.giro.T @ self.cam.posicion

    def a_camara(self, puntos):
        return self.cam.a_camara((puntos - self.pivote) @ self.giro.T)

    def proyectar(self, puntos):
        q = self.a_camara(np.asarray(puntos, float))
        return q[:, :2] * [1, -1] / q[:, 2:3] * self.escala + LADO / 2


def planear(taller, grupos, semilla, prob_repaso):
    """Conserva la guía de origen de cada trazo para poder recortar su pincel."""
    metodo = td.e3.Planeador._piezas_a_trazos
    anterior = taller.cm.V2["prob_repaso"]

    def con_origen(self, forma, linea, vueltas, pluma, lado, lienzo, tipo):
        trazos = metodo(self, forma, linea, vueltas, pluma, lado, lienzo, tipo)
        for t in trazos:
            t.linea = linea
        return trazos

    td.e3.Planeador._piezas_a_trazos = con_origen
    taller.cm.V2["prob_repaso"] = prob_repaso
    try:
        return td.planear_escena(grupos, semilla)
    finally:
        td.e3.Planeador._piezas_a_trazos = metodo
        taller.cm.V2["prob_repaso"] = anterior


def fragmentos(puntos, libres, vista, sub, cerrada=False, nombre=""):
    """Entrega los arcos a la vista y conserva el sentido de cada extremo recortado."""
    if libres.all():
        return [td.e3.Linea("contorno", sub, vista.proyectar(puntos), puntos, cerrada=cerrada,
                            extra=dict(nombre=nombre, cortes=[]))]
    if cerrada:
        oculto = int(np.flatnonzero(~libres)[0])
        puntos = np.roll(puntos[:-1], -oculto, axis=0)
        libres = np.roll(libres[:-1], -oculto)
    xy = vista.proyectar(puntos)
    resultado = []
    for a, b in td._corridas(libres):
        if b <= a:
            continue
        cortes = []
        for extremo, vecino in ((int(a), int(a) - 1), (int(b), int(b) + 1)):
            if 0 <= vecino < len(xy) and not libres[vecino]:
                direccion = xy[vecino] - xy[extremo]
                largo = np.linalg.norm(direccion)
                if largo > 1e-6:
                    cortes.append(((xy[extremo] + xy[vecino]) / 2, direccion / largo))
        resultado.append(td.e3.Linea("contorno", sub, xy[a:b + 1], puntos[a:b + 1],
                                     extra=dict(nombre=nombre, cortes=cortes)))
    return resultado


def pintar(dibujo, lineas_origen, hasta_ms=None):
    """Pinta cada trazo con el pintor del director y recorta los extremos tapados."""
    im = Image.new("RGB", (LADO * SS, LADO * SS), "white")
    tiempo = 0.0
    pix_recortados = 0
    for d, linea in zip(dibujo, lineas_origen):
        if hasta_ms is not None and tiempo > hasta_ms:
            break
        cortes = linea.extra.get("cortes", [])
        limite = None if hasta_ms is None else hasta_ms - tiempo
        if not cortes:
            td.e3.pintar(ImageDraw.Draw(im), [d], zoom=SS, grosor=GROSOR, hasta_ms=limite)
        else:
            xy = d["xy_t"][:, :2]
            p0 = np.maximum(0, np.floor((xy.min(0) - 10) * SS).astype(int))
            p1 = np.minimum(LADO * SS, np.ceil((xy.max(0) + 10) * SS).astype(int))
            capa = Image.new("L", tuple(p1 - p0))
            td.e3.pintar(ImageDraw.Draw(capa), [d], desp=-p0 / SS, zoom=SS, grosor=GROSOR,
                         hasta_ms=limite, colores={"contorno": 255})
            alpha = np.array(capa)
            y, x = np.nonzero(alpha)
            centros = (np.column_stack((x, y)) + p0 + .5) / SS
            fuera = np.zeros(len(centros), bool)
            for punto, direccion in cortes:
                delta = centros - punto
                fuera |= (delta @ direccion > 0) & (np.sum(delta * delta, axis=1) < 12 ** 2)
            alpha[y[fuera], x[fuera]] = 0
            pix_recortados += int(fuera.sum())
            im.paste((25, 25, 30), tuple(p0), Image.fromarray(alpha))
        tiempo += d["pausa_ms"] + float(d["xy_t"][-1, 2])
    return im.resize((LADO, LADO), Image.Resampling.LANCZOS), pix_recortados


def camino(alto_alto=55):
    ruta = td.camino_vuelta(v0=GIRO_INICIAL, alto_bajo=0, alto_alto=alto_alto)
    subida = next(i for i, (fase, _, _) in enumerate(ruta) if fase == "subiendo")
    arriba = next(i for i, (fase, _, _) in enumerate(ruta) if fase == "vuelta desde arriba")
    final = next(i for i, (fase, _, _) in enumerate(ruta) if fase == "hasta arriba")
    _, giro, altura = ruta[arriba]
    ruta.insert(final, ("regreso desde arriba", giro + 360, altura))
    ruta.insert(subida, ("regreso a la altura", GIRO_INICIAL + 360, 0))
    return ruta


def hoja(ruta, imagenes, titulos, columnas, tam):
    alto = tam + 24
    filas = (len(imagenes) + columnas - 1) // columnas
    lienzo = Image.new("RGB", (tam * columnas, alto * filas), "white")
    dr = ImageDraw.Draw(lienzo)
    for i, (im, titulo) in enumerate(zip(imagenes, titulos)):
        x, y = (i % columnas) * tam, (i // columnas) * alto
        lienzo.paste(im.resize((tam, tam), Image.Resampling.LANCZOS), (x, y))
        dr.text((x + 7, y + tam + 2), titulo, fill=(62, 66, 72), font=td._fuente(15))
    lienzo.save(ruta)


def exportar(carpeta, imagenes):
    mp4, gif = (carpeta / f"vuelta.{ext}" for ext in ("mp4", "gif"))
    n = len(imagenes)
    ms = [10 * (round((i + 1) * 100 / FPS) - round(i * 100 / FPS)) for i in range(n)]
    comandos = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                "-s", f"{LADO}x{LADO}", "-framerate", str(FPS), "-i", "pipe:0", "-an", "-c:v", "libx264",
                "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(mp4)]
    with subprocess.Popen(comandos, stdin=subprocess.PIPE) as video:
        for im in imagenes:
            video.stdin.write(im.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg no pudo codificar el vídeo.")
    indexadas = [im.quantize(colors=128, dither=Image.Dither.NONE) for im in imagenes]
    indexadas[0].save(gif, save_all=True, append_images=indexadas[1:], duration=ms, loop=0, optimize=False)
    datos = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                      "-count_frames", "-show_entries", "stream=nb_read_frames,width,height", "-of", "json",
                      str(mp4)]))["streams"][0]
    with Image.open(gif) as im:
        duracion = sum(frame.info["duration"] for frame in ImageSequence.Iterator(im))
        if im.size != (LADO, LADO) or duracion != sum(ms):
            raise RuntimeError("El GIF no conserva el tamaño o la duración.")
        n_gif = im.n_frames
    if int(datos["nb_read_frames"]) != n or datos["width"] != LADO or datos["height"] != LADO:
        raise RuntimeError("El MP4 no conserva el número de cuadros o el tamaño.")
    return dict(mp4_cuadros=n, gif_cuadros=n_gif, gif_ms=duracion, dibujos_por_segundo=FPS, lado_px=LADO)


def resumen(filas):
    return dict(vistas=len(filas), peor_forma_media_pct=max(f["forma_media_pct"] for f in filas),
                por_la_mano=sum(f["por_la_mano"] for f in filas), trazos=sum(f["trazos"] for f in filas),
                muestras=sum(f["muestras"] for f in filas), desacuerdos=sum(f["desacuerdos"] for f in filas),
                cortes=sum(f["cortes"] for f in filas))
