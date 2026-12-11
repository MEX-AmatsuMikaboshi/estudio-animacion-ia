"""Dibuja la pelota de T27 cuadro por cuadro con el director v5 en CPU."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
from PIL import Image, ImageChops, ImageDraw

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[3] / "herramientas")]
import trazo_director_v5 as director
from trazo_director_contorno import _arco, _en_arco
from trazo_uniones import pintar as pintar_mano

td = director.td
e3 = td.e3
LADO, FOCAL, SS = 640, 1240., 3
FUENTE = np.arange(0, 72, 2)
CONTACTOS = (14, 38, 56, 70)
RADIO, AVANCE, GRAVEDAD = .5, 1.5, 4.
BLANCO = (252, 251, 248)
SEMILLA = 27138
PIVOTE = np.array([0., .61, 0.])
X0 = -AVANCE * FUENTE[-1] / 48


def guardar(nombre, datos):
    (AQUI / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


@dataclass
class Vista:
    vuelta: float

    def __post_init__(self):
        self.giro = e3._rot(self.vuelta, 0., 0.)
        a = np.deg2rad(12.)
        self.cam = e3.Camara(12 * np.cos(a), 12 * np.sin(a), -12.)
        assert np.allclose(self.cam.a_camara(np.zeros((1, 3))), [[0., 0., 12.]])
        self.ojo = self.cam.posicion @ self.giro + PIVOTE

    def a_camara(self, puntos):
        return self.cam.a_camara((puntos - PIVOTE) @ self.giro.T)

    def proyectar(self, puntos):
        return self.cam.proyectar((puntos - PIVOTE) @ self.giro.T) * FOCAL + LADO / 2


def pose(n, variante):
    t = n / 24
    if n < CONTACTOS[0]:
        h = GRAVEDAD / 2 * ((CONTACTOS[0] / 24) ** 2 - t ** 2)
    else:
        ini, fin = next((a, b) for a, b in zip(CONTACTOS, CONTACTOS[1:]) if a <= n <= b)
        tau, dur = (n - ini) / 24, (fin - ini) / 24
        h = GRAVEDAD / 2 * tau * (dur - tau)
    s = 1.
    if variante == "B":
        vecino = min(abs(n - golpe) for golpe in CONTACTOS)
        s = {0: .92, 2: 1.08}.get(vecino, 1.)
    rx, ry = RADIO / np.sqrt(s), RADIO * s
    pieza = td.Pieza("pelota", "pelota", 2 * rx, 2 * ry, 2 * rx,
                     base=np.array([X0 + AVANCE * t, h, 0.]))
    radios = np.array([pieza.ancho, pieza.alto, pieza.fondo]) / 2
    return pieza, radios, -AVANCE * t / RADIO


def silueta(centro, radios, vista):
    """Círculo de tangencia en coordenadas de la esfera unitaria."""
    ojo = (vista.ojo - centro) / radios
    distancia = np.linalg.norm(ojo)
    normal = ojo / distancia
    # Empieza cerca del punto de arriba en pantalla para mantener la fase de dibujo.
    arriba = (vista.cam.R[1] @ vista.giro) * radios
    arriba -= normal * (arriba @ normal)
    arriba /= np.linalg.norm(arriba)
    lado = np.cross(normal, arriba)
    t = np.linspace(0, 2 * np.pi, 361)
    puntos = normal / distancia + np.sqrt(1 - distancia ** -2) * (
        np.cos(t)[:, None] * arriba + np.sin(t)[:, None] * lado)
    mundo = centro + puntos * radios
    return e3.Linea("contorno", "silueta", vista.proyectar(mundo), mundo, cerrada=True)


def dibujar_contorno(taller, pincel, pieza, linea, semilla):
    plan, ancho = pincel.planear_escena(taller, [(pieza, [linea])], semilla)
    dibujo, info = taller.dibujar(plan, ancho, semilla + 5000)
    pincel.ajustar_dibujo(dibujo, plan, ancho)
    return dibujo, info, ancho


def dibujar_plantillas(taller):
    t = np.linspace(0., 1., 80)
    marca = [np.column_stack((-.70 + 1.28 * t, -.29 + .50 * t + .28 * np.sin(np.pi * t))),
             np.column_stack((.76 + .35 * t, -.02 - .24 * t + .05 * np.sin(np.pi * t)))]
    guias = [e3.Trazo(80 * p, "contorno", "silueta", presion, 115.)
             for p, presion in zip(marca, (.76, .58), strict=True)]
    dibujo, cuenta = taller.dibujar(guias, 105., SEMILLA + 332)
    plantillas = []
    for trazo in dibujo:
        xy = trazo["xy_t"][:, :2]
        arco = _arco(xy)
        plantillas.append((trazo, _en_arco(xy, arco, np.linspace(0, arco[-1], 1025)) / 80))
    return plantillas, cuenta


def marca_mundo(uv, centro, radios, giro):
    lon, lat = uv.T
    p = np.column_stack((np.sin(lon) * np.cos(lat), np.sin(lat), -np.cos(lon) * np.cos(lat)))
    unidad = p @ e3._rot(0., 0., np.rad2deg(giro)).T
    return centro + unidad * radios, unidad


def marca_visible(plantillas, centro, radios, giro, vista):
    ojo = (vista.ojo - centro) / radios
    fragmentos, muestras = [], []
    for trazo, uv in plantillas:
        puntos, unidad = marca_mundo(uv, centro, radios, giro)
        margen = unidad @ ojo - 1
        visible = (margen >= 0) & (puntos[:, 1] >= 0)
        cruces = np.flatnonzero(visible[:-1] != visible[1:])
        cortes = {}
        for i in cruces:
            a, b = 0., 1.
            for _ in range(28):
                m = (a + b) / 2
                punto, q = marca_mundo(uv[i:i+1] + m * (uv[i+1] - uv[i]), centro, radios, giro)
                if ((q[0] @ ojo >= 1) and (punto[0, 1] >= 0)) == visible[i]:
                    a = m
                else:
                    b = m
            cortes[i] = marca_mundo(uv[i:i+1] + (a + b) / 2 * (uv[i+1] - uv[i]), centro, radios, giro)[0]
        for a, ultimo in td._corridas(visible):
            p = puntos[a:ultimo + 1]
            if a:
                p = np.vstack((cortes[a - 1], p))
            if ultimo + 1 < len(puntos):
                p = np.vstack((p, cortes[ultimo]))
            xy = vista.proyectar(p)
            longitud = _arco(xy)
            if longitud[-1] > 1e-8:
                distancia = np.linspace(0, longitud[-1], max(2, int(np.ceil(longitud[-1] / 1.6))))
                xy = _en_arco(xy, longitud, distancia)
                fragmentos.append(dict(trazo, xy_t=np.column_stack((xy, distancia * 8))))
        muestras.append((puntos, visible, len(cruces)))
    return fragmentos, muestras


def preparar_piso(taller):
    guias = []
    for x, z, largo, dz in [(-2.68, -.73, .36, .06), (-1.60, .82, .39, -.05),
                            (.18, .93, .38, .02), (.72, -.81, .26, .03),
                            (1.78, .81, .43, -.06), (2.28, -.59, .32, .07)]:
        p = 100 * np.array([[x, z], [x + largo * .55, z + dz * .32], [x + largo, z + dz]])
        guias.append(e3.Trazo(p, "contorno", "silueta", .47, 165.))
    for z, largo in [(-.075, .56), (.005, .71), (.08, .46)]:
        p = 100 * np.array([[-largo / 2, z], [0., z + .005], [largo / 2, z + .018]])
        guias.append(e3.Trazo(p, "contorno", "silueta", .55, 165.))
    dibujo, cuenta = taller.dibujar(guias, 100., SEMILLA + 762)
    return dibujo[:-3], dibujo[-3:], cuenta


def piso_en_papel(trazos, vista, x=0., factor=1.):
    out = []
    for d in trazos:
        p = d["xy_t"]
        mundo = np.column_stack((x + factor * p[:, 0] / 100, np.zeros(len(p)), factor * p[:, 1] / 100))
        out.append(dict(d, xy_t=np.column_stack((vista.proyectar(mundo), p[:, 2]))))
    return out


def render(vista, linea, dibujo, marcas, piso, sombra, pieza):
    im = Image.new("RGB", (LADO * SS, LADO * SS), BLANCO)
    dr = ImageDraw.Draw(im)
    pintar_mano(dr, piso_en_papel(piso, vista), zoom=SS, grosor=2.2, colores={"contorno": (189, 184, 174)})
    altura = pieza.base[1]
    gris = int(147 + min(1, altura / .68) * 73)
    sombra = piso_en_papel(sombra, vista, pieza.base[0], 1 + .30 * altura)
    pintar_mano(dr, sombra, zoom=SS, grosor=1.9, colores={"contorno": (gris + 2, gris, gris - 5)})
    mascara = Image.new("L", im.size)
    ImageDraw.Draw(mascara).polygon(list(map(tuple, linea.P * SS)), fill=255)
    im.paste(BLANCO, mask=mascara)
    if marcas:
        tinta = Image.new("L", im.size)
        pintar_mano(ImageDraw.Draw(tinta), marcas, zoom=SS, grosor=3.5, colores={"contorno": 255})
        im.paste((38, 95, 100), mask=ImageChops.multiply(tinta, mascara))
    pintar_mano(dr, dibujo, zoom=SS, grosor=2.6, colores={"contorno": (38, 36, 36)})
    return im.resize((LADO, LADO), Image.Resampling.LANCZOS)


def exportar(nombre, imagenes):
    destino = AQUI / f"{nombre}.mp4"
    temporal = destino.with_suffix(".tmp.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LADO}x{LADO}",
           "-framerate", "24", "-i", "pipe:0", "-an", "-c:v", "libx264", "-threads", "3", "-qp", "16",
           "-g", "1", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temporal)]
    fuentes = []
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as video:
        for im in imagenes:
            crudo = im.tobytes()
            fuentes.append(hashlib.sha256(crudo).hexdigest())
            video.stdin.write(crudo)
            video.stdin.write(crudo)
        video.stdin.close()
        if video.wait():
            raise RuntimeError(f"FFmpeg no pudo codificar {nombre}")
    temporal.replace(destino)
    return fuentes


def guardar_trazos(nombre, tomas):
    datos = {}
    for clave, lista in tomas.items():
        datos[clave + "_p"] = np.concatenate(lista)
        datos[clave + "_i"] = np.cumsum([0] + [len(t) for t in lista])
    np.savez_compressed(AQUI / nombre, **datos)


def main():
    from examen import medir, hoja_espaciado, tira, verificar_video
    import torch

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("camara", choices=["fija", "orbita"])
    args = ap.parse_args()
    torch.set_num_threads(4)
    taller, pincel = director.Taller(), director.Pincel()
    plantillas, cuenta_marca = dibujar_plantillas(taller)
    piso, sombra, cuenta_piso = preparar_piso(taller)
    filas, hojas, trazos, movimientos = {}, {}, {}, {}
    for variante in "AB":
        datos, imagenes = [], []
        trazos[variante], movimientos[variante] = [], []
        for n in map(int, FUENTE):
            vista = Vista(360 * n / 70 if args.camara == "orbita" else 0.)
            pieza, radios, giro = pose(n, variante)
            linea = silueta(pieza.centro, radios, vista)
            dibujo, info, ancho = dibujar_contorno(taller, pincel, pieza, linea, SEMILLA)
            marcas, muestras = marca_visible(plantillas, pieza.centro, radios, giro, vista)
            im = render(vista, linea, dibujo, marcas, piso, sombra, pieza)
            imagenes.append(im)
            datos.append(medir(n, variante, pieza, radios, giro, vista, linea, dibujo, ancho, info, muestras, im))
            trazos[variante].extend(d["xy_t"] for d in dibujo if d["por_la_mano"])
            movimientos[variante].append(taller.cm.normalizar(taller.cm.a_tiempo(dibujo)))
        nombre = f"{args.camara}_{variante}"
        hashes = exportar(nombre, imagenes)
        filas[variante] = dict(dibujos=datos, video=verificar_video(nombre, hashes))
        hojas[variante] = imagenes
        print(f"{nombre}: {len(datos)} dibujos y {len(trazos[variante])} trazos de contorno de la mano", flush=True)
    if args.camara == "fija":
        hoja_espaciado(filas)
    tira(args.camara, hojas, filas)
    guardar_trazos(f"trazos_{args.camara}.npz", trazos)
    guardar_trazos(f"movimiento_{args.camara}.npz", {f"{v}{j}": t for v, ds in movimientos.items() for j, t in enumerate(ds)})
    guardar(f"mediciones_{args.camara}.json", dict(director="v5", mano=taller.mano, semilla=SEMILLA,
            marca=cuenta_marca, piso=cuenta_piso, variantes=filas))


if __name__ == "__main__":
    main()
