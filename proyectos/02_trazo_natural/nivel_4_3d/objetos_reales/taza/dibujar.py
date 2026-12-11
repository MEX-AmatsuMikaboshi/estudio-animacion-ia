"""Vistas de desarrollo de la taza. Calcula sus guías y usa el director para dibujarlas en CPU."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[4] / "herramientas")]
import geometria as g
import trazo_director_v2 as td

LADO = 480
SEMILLA = 2222
VISTAS = ((5, 4), (32, 34), (-82, 19), (24, 76))


def camara(piezas, vuelta, altura):
    total = np.vstack([m.vertices for m in piezas])
    pivote = (total.min(0) + total.max(0)) / 2
    radio = float(np.linalg.norm(total - pivote, axis=1).max())
    distancia = 4.4 * radio
    giro = td.e3._rot(0, -altura, 0) @ td.e3._rot(vuelta, 0, 0)
    cam = td.e3.Camara(distancia=distancia)
    escala = .42 * LADO * np.sqrt(distancia ** 2 - radio ** 2) / radio
    return cam, giro, pivote, escala


def guias(ojo):
    base, exterior, interior, fondo = g.anillos_cuerpo(144)
    cuerpo = [(np.vstack([p, p[:1]]), "elipse", True) for p in (base, exterior, interior)]
    if ojo[1] > g.ALTURA:
        cuerpo.append((np.vstack([fondo, fondo[:1]]), "elipse", True))
    horizontal = ojo[[0, 2]]
    distancia = np.linalg.norm(horizontal)
    if distancia > g.RADIO_EXTERIOR:
        angulo = np.arctan2(horizontal[1], horizontal[0])
        apertura = np.arccos(g.RADIO_EXTERIOR / distancia)
        for t in (angulo + apertura, angulo - apertura):
            x, z = g.RADIO_EXTERIOR * np.array([np.cos(t), np.sin(t)])
            cuerpo.append((np.array([[x, 0, z], [x, g.ALTURA, z]]), "silueta", False))
    t = np.linspace(-np.pi / 2, np.pi / 2, 145)
    centros, normales = g.eje_y_normal_asa(t)
    hacia_ojo = ojo - centros
    normal = np.einsum("ij,ij->i", hacia_ojo, normales)
    altura = hacia_ojo[:, 2]
    fase = np.arctan2(altura, normal)
    largo = np.hypot(normal, altura)
    apertura = np.arccos(g.RADIO_ASA / np.maximum(largo, g.RADIO_ASA))
    asa = []
    # La normal al tubo de la silueta tiene producto punto n·(ojo - centro) = radio.
    for q in (fase + apertura, fase - apertura):
        p = centros + g.RADIO_ASA * (np.cos(q)[:, None] * normales + np.sin(q)[:, None] * [0, 0, 1])
        asa.extend((p[a:b + 1], "silueta", False) for a, b in td._corridas(largo > g.RADIO_ASA) if b > a)
    return cuerpo, asa


def densificar(p, proyectar):
    xy = proyectar(p)
    pasos = np.maximum(1, np.ceil(np.linalg.norm(np.diff(xy, axis=0), axis=1) / .75)).astype(int)
    if pasos.sum() > 16 * LADO:
        raise ValueError("Guía demasiado larga para el lienzo de desarrollo.")
    tramos = [a + np.arange(n)[:, None] / n * (b - a) for a, b, n in zip(p[:-1], p[1:], pasos)]
    return np.vstack([*tramos, p[-1:]])


def recortar(guia, ojo, triangulos, proyectar):
    p, sub, cerrada = guia
    p = densificar(p, proyectar)
    libre = np.array([g.primer_cruce(ojo, q, triangulos) >= .9985 for q in p])
    if libre.all():
        return [td.e3.Linea("contorno", sub, proyectar(p), p, cerrada=cerrada)]
    if cerrada:
        # Empieza en un punto oculto para conservar unido el arco que cruce el inicio.
        oculto = int(np.flatnonzero(~libre)[0])
        p = np.roll(p[:-1], -oculto, axis=0)
        libre = np.roll(libre[:-1], -oculto)
    return [td.e3.Linea("contorno", sub, proyectar(p[a:b + 1]), p[a:b + 1]) for a, b in td._corridas(libre) if b > a]


def dibujar(piezas, vuelta, altura, taller):
    cam, giro, pivote, escala = camara(piezas, vuelta, altura)
    ojo = pivote + giro.T @ cam.posicion

    def proyectar(p):
        return cam.proyectar((p - pivote) @ giro.T) * escala + LADO / 2

    triangulos = np.concatenate([m.triangulos for m in piezas])
    por_pieza = []
    for nombre, curvas in zip(("cuerpo", "asa"), guias(ojo)):
        # El orden de líneas curvas y siluetas ya existe en el planeador del cilindro.
        p = td.Pieza(nombre, "cilindro", 1, 1, 1)
        lineas = [l for guia in curvas for l in recortar(guia, ojo, triangulos, proyectar)]
        por_pieza.append((p, lineas))
    plan, lado = td.planear_escena(por_pieza, SEMILLA)
    dibujo, cuenta = taller.dibujar(plan, lado, SEMILLA + 5000)
    lineas = [l for _, grupo in por_pieza for l in grupo]
    im = td.pintar_cuadro(dict(dibujo=dibujo, lineas=lineas), LADO, ss=3, grosor=2.4)
    medidas = dict(vuelta=vuelta, altura=altura, guias_de_cuerpo=len(por_pieza[0][1]),
                   guias_de_asa=len(por_pieza[1][1]), **cuenta, **td.medir_forma(dibujo, lineas, lado))
    return im, medidas


def main():
    import torch
    torch.set_num_threads(5)
    taller = td.Taller("3d")
    piezas = g.geometria()
    tam = 360
    alto = 385
    hoja = Image.new("RGB", (tam * 2, alto * 2), "white")
    dr = ImageDraw.Draw(hoja)
    filas = []
    for i, (v, h) in enumerate(VISTAS):
        im, med = dibujar(piezas, v, h, taller)
        x, y = (i % 2) * tam, (i // 2) * alto
        hoja.paste(im.resize((tam, tam), Image.Resampling.LANCZOS), (x, y))
        dr.text((x + 14, y + tam), f"Giro {v}°  ·  Altura {h}°", fill=(62, 66, 72), font=td._fuente(16))
        filas.append(med)
        print(json.dumps(med, ensure_ascii=False), flush=True)
    hoja.save(AQUI / "hoja_desarrollo.png")
    datos = dict(semilla=SEMILLA, mano=taller.mano, vistas=filas)
    (AQUI / "desarrollo.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
