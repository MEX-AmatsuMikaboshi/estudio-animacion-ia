"""Dibuja la escena de T29 con el director v6 y exporta el video en dos."""
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent / "pelota_rebota"), str(AQUI.parents[3] / "herramientas")]

import numpy as np
import torch
from PIL import Image, ImageDraw

import trazo_director_v6 as director
from animar import dibujar_contorno
from comprobar import guardar, medir_poses, verificar_video
from hojas import hojas, tira_contactos
from trazo_uniones import pintar

ANCHO, ALTO, SS = 960, 540, 3
ESCALA, PISO = 202., 430.
X_PAPEL = ANCHO / 2
CARRILES = dict(pesada=-1.47, media=0., ligera=1.47)
PAPEL, TINTA = (250, 248, 242), (42, 41, 38)
SEMILLA = 29127
ELEVACION = np.deg2rad(9.)
ARRIBA = np.array([0., np.cos(ELEVACION), np.sin(ELEVACION)])
HACIA_OJO = np.array([0., np.sin(ELEVACION), -np.cos(ELEVACION)])
EJE_X = np.array([1., 0., 0.])
ANGULOS = np.linspace(0, 2 * np.pi, 361)
e3 = director.td.e3


def proyectar(puntos):
    return np.column_stack((X_PAPEL + ESCALA * puntos[:, 0], PISO - ESCALA * (puntos @ ARRIBA)))


@dataclass
class Contorno:
    radios: np.ndarray

    def __post_init__(self):
        arriba = ARRIBA * self.radios
        self.radio_proyectado = np.linalg.norm(arriba)
        self.arriba = arriba / self.radio_proyectado
        self.frente = HACIA_OJO / self.radios
        self.frente /= np.linalg.norm(self.frente)
        self.unidad = np.cos(ANGULOS)[:, None] * self.arriba + np.sin(ANGULOS)[:, None] * EJE_X
        mundo = self.unidad * self.radios
        self.linea = e3.Linea("contorno", "silueta", proyectar(mundo), mundo, cerrada=True)

    def ver_superficie(self, unidad):
        # En cámara ortográfica el signo de la normal decide la cara visible.
        return unidad @ self.frente >= -1e-10

    def tapa_piso(self, puntos, centro):
        diferencia = puntos - centro
        x = diferencia[:, 0] / self.radios[0]
        y = (diferencia @ ARRIBA) / self.radio_proyectado
        return x * x + y * y < 1 - 1e-10


def profundidad_rayada(puntos, centro, radios):
    # Recta que parte de cada punto hacia la cámara, en la métrica del elipsoide.
    v = HACIA_OJO / radios
    o = (puntos - centro) / radios
    a = v @ v
    b = o @ v
    c = np.einsum("ij,ij->i", o, o) - 1
    d = b * b - a * c
    # Los puntos tangentes pueden dar un discriminante negativo de redondeo.
    d = np.where(np.abs(d) < 1e-12, 0., d)
    return np.where(d < 0, -np.inf, (-b + np.sqrt(np.maximum(d, 0.))) / a)


def medir_visibilidad(contorno, centro):
    # Contorno, dos bandas a sus lados sobre la pelota y una cuadrícula de suelo.
    unidad = np.concatenate([contorno.unidad * np.cos(a) + contorno.frente * np.sin(a)
                             for a in (0., -.04, .04)])
    superficie = centro + unidad * contorno.radios
    entrada = profundidad_rayada(superficie, centro, contorno.radios)
    previstos = contorno.ver_superficie(unidad)
    reales = entrada <= 1e-8
    x, z = np.meshgrid(centro[0] + np.linspace(-.62, .62, 40), np.linspace(-.95, .95, 31))
    suelo = np.column_stack((x.ravel(), np.zeros(x.size), z.ravel()))
    tapa = contorno.tapa_piso(suelo, centro)
    tapado = profundidad_rayada(suelo, centro, contorno.radios) > 1e-8
    return dict(muestras_superficie=len(superficie), muestras_piso=len(suelo),
                superficie_oculta=int((~reales).sum()), piso_tapado=int(tapado.sum()),
                desacuerdos_superficie=int((previstos != reales).sum()), desacuerdos_piso=int((tapa != tapado).sum()))


def trazos_de_piso(taller):
    guias = [e3.Trazo(100 * np.array([[a, z], [(a + b) / 2, z], [b, z]]), "contorno", "silueta", .44, 165.)
             for a, b, z in [(-2.18, -.78, .40), (-.69, .68, .40), (.76, 2.17, .40),
                             (-.34, .34, -.028), (-.24, .26, .025), (-.16, .17, .075)]]
    dibujo, cuenta = taller.dibujar(guias, 170., SEMILLA + 20)
    return dibujo[:3], dibujo[3:], cuenta


def pintar_piso(lienzo, trazos, x, ancho, color, grosor):
    proyeccion = []
    for trazo in trazos:
        p = trazo["xy_t"]
        mundo = np.column_stack((x + ancho * p[:, 0] / 100, np.zeros(len(p)), p[:, 1] / 100))
        proyeccion.append(dict(trazo, xy_t=np.column_stack((proyectar(mundo), p[:, 2]))))
    pintar(ImageDraw.Draw(lienzo), proyeccion, zoom=SS, grosor=grosor, colores={"contorno": color})


def fotograma(piso, sombra, pelotas):
    im = piso.copy()
    for x, centro, contorno, _, _ in pelotas:
        y = centro[1] - contorno.radios[1]
        gris = round(127 + 109 * min(1, y / .68))
        pintar_piso(im, sombra, x, 1 + .24 * y, (gris + 1, gris, gris - 5), 2.1)
    dr = ImageDraw.Draw(im)
    for _, centro, contorno, dibujo, _ in pelotas:
        reposicion = proyectar(centro[None])[0] - [X_PAPEL, PISO]
        dr.polygon(list(map(tuple, (contorno.linea.P + reposicion) * SS)), fill=PAPEL)
        pintar(dr, dibujo, desp=reposicion, zoom=SS, grosor=2.7, colores={"contorno": TINTA})
    return im.resize((ANCHO, ALTO), Image.Resampling.LANCZOS)


def exportar(imagenes):
    temporal, destino = AQUI / "tres_pelotas.tmp.mp4", AQUI / "tres_pelotas.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ANCHO}x{ALTO}",
           "-framerate", "24", "-i", "pipe:0", "-an", "-c:v", "libx264", "-threads", "3", "-qp", "16",
           "-g", "1", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temporal)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as video:
        for im in imagenes:
            datos = im.tobytes()
            video.stdin.write(datos)
            video.stdin.write(datos)
        video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg no pudo codificar las tres pelotas")
    formato = verificar_video(temporal)
    temporal.replace(destino)
    return formato


def main():
    archivo = json.loads((AQUI / "trayectorias.json").read_text(encoding="utf-8"))
    filas = archivo["poses"]
    fisica = medir_poses(filas)
    torch.set_num_threads(4)
    taller, pincel = director.Taller(), director.Pincel()
    originales, sombra, cuenta_piso = trazos_de_piso(taller)
    piso = Image.new("RGB", (ANCHO * SS, ALTO * SS), PAPEL)
    pintar_piso(piso, originales, 0., 1., (174, 170, 155), 2.)
    plantillas, imagenes, mediciones = {}, [], []
    for grupo in zip(*filas.values(), strict=True):
        n = grupo[0]["cuadro"]
        pelotas = []
        for (nombre, x), pose in zip(CARRILES.items(), grupo, strict=True):
            assert pose["cuadro"] == n
            radios = tuple(pose["radios_D"])
            centro = np.array([x, pose["centro_y_D"], 0.])
            if radios not in plantillas:
                contorno = Contorno(np.array(radios))
                pieza = director.td.Pieza("pelota", "pelota", *(2 * contorno.radios))
                dibujo, cuenta, lado = dibujar_contorno(taller, pincel, pieza, contorno.linea, SEMILLA)
                forma = director.td.medir_forma(dibujo, [contorno.linea], ESCALA)
                plantillas[radios] = contorno, dibujo, dict(**forma, trazos=cuenta["trazos"], mano=cuenta["por_la_mano"])
            contorno, dibujo, forma = plantillas[radios]
            visibilidad = medir_visibilidad(contorno, centro)
            assert visibilidad["desacuerdos_superficie"] == visibilidad["desacuerdos_piso"] == 0, (nombre, n, visibilidad)
            caja = contorno.linea.P + proyectar(centro[None])[0] - [X_PAPEL, PISO]
            assert np.all(caja.min(0) > 10) and np.all(caja.max(0) < [ANCHO - 10, ALTO - 10])
            mediciones.append(dict(nombre=nombre, **pose, centro_px=proyectar(centro[None])[0].tolist(), **forma, **visibilidad))
            pelotas.append((x, centro, contorno, dibujo, forma))
        imagenes.append(fotograma(piso, sombra, pelotas))
    video = exportar(imagenes)
    hojas(AQUI, filas, director.td._fuente)
    tira_contactos(AQUI, imagenes, director.td._fuente)
    guardar(AQUI / "examen.json", dict(fisica=fisica, video=video, director="v6", mano=taller.mano,
            cuenta_piso=cuenta_piso, semilla=SEMILLA, dibujos=mediciones))
    print(f"{len(imagenes)} pares, {len(plantillas)} contornos reutilizados y {len(mediciones)} poses verificadas.")


if __name__ == "__main__":
    main()
