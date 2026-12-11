"""Hojas de espaciado y tira de contactos para T29."""
import random
from itertools import permutations

from PIL import Image, ImageDraw

from comprobar import guardar

PAPEL, PANELES = (248, 246, 239), (255, 253, 246)
TINTA, GRIS = (33, 43, 42), (89, 101, 96)
GUÍAS, ACENTO = (220, 221, 210), (29, 99, 96)
POSICIONES = ("Izquierda", "Centro", "Derecha")


def espaciado(orden, filas, fuente, ciega):
    im = Image.new("RGB", (1200, 522), PAPEL)
    d = ImageDraw.Draw(im)
    d.text((42, 28), "Tres pelotas en el tiempo", font=fuente(39), fill=TINTA)
    d.text((44, 81), "Altura del centro sobre el piso, en diámetros. Cada punto es un dibujo.",
           font=fuente(22), fill=GRIS)
    for carril, nombre in enumerate(orden):
        izq = 40 + 379 * carril
        x0, y0 = izq + 57, 390
        sx, sy = 51, 232
        d.rounded_rectangle((izq, 138, izq + 361, 451), radius=14, fill=PANELES, outline=GUÍAS)
        etiqueta = POSICIONES[carril] if ciega else nombre.capitalize()
        d.text((izq + 20, 154), etiqueta, font=fuente(24), fill=TINTA)
        for altura, texto in ((.5, "0,5"), (.75, "0,75"), (1., "1,0"), (1.25, "1,25")):
            y = y0 - sy * (altura - .40)
            d.line((x0, y, x0 + 5 * sx, y), fill=GUÍAS, width=1)
            d.text((x0 - 9, y), texto, font=fuente(14), fill=GRIS, anchor="rm")
        d.line((x0, y0, x0 + 5 * sx, y0), fill=GRIS, width=1)
        for s in range(6):
            x = x0 + s * sx
            d.line((x, y0, x, y0 + 5), fill=GRIS)
            d.text((x, y0 + 11), str(s), font=fuente(15), fill=GRIS, anchor="mt")
        d.text((x0 + 2.5 * sx, 434), "Tiempo (s)", font=fuente(15), fill=GRIS, anchor="mm")
        puntos = [(x0 + sx * r["cuadro"] / 24, y0 - sy * (r["centro_y_D"] - .40)) for r in filas[nombre]]
        d.line(puntos, fill=ACENTO, width=2)
        for x, y in puntos:
            d.ellipse((x - 2.2, y - 2.2, x + 2.2, y + 2.2), fill=ACENTO)
    d.text((44, 479), "Las tres pelotas tienen el mismo tamaño. Todas las gráficas usan la misma escala.",
           font=fuente(18), fill=GRIS)
    return im


def hojas(ruta, filas, fuente):
    pesos = tuple(filas)
    espaciado(pesos, filas, fuente, False).save(ruta / "hoja_espaciado.png")
    destino = ruta / "a_ciegas"
    destino.mkdir(exist_ok=True)
    ordenes = list(permutations(pesos))
    random.Random(2905).shuffle(ordenes)
    clave = {}
    for i, orden in enumerate(ordenes[:5], 1):
        nombre = f"hoja_{i:02}.png"
        espaciado(orden, filas, fuente, True).save(destino / nombre)
        clave[nombre] = dict(carriles=dict(zip(POSICIONES, orden, strict=True)),
                             correcta=[POSICIONES[orden.index(p)] for p in pesos])
    guardar(destino / "clave.json", clave)


def tira_contactos(ruta, imagenes, fuente):
    instantes = (0, 14, 18, 20, 38, 56, 70, 88, 116)
    im = Image.new("RGB", (1200, 822), PAPEL)
    d = ImageDraw.Draw(im)
    d.text((40, 24), "Los contactos, cuadro a cuadro", font=fuente(39), fill=TINTA)
    d.text((42, 74), "De izquierda a derecha, pesada, media y ligera. Numeración desde cero.",
           font=fuente(21), fill=GRIS)
    for i, n in enumerate(instantes):
        x, y = 38 + 378 * (i % 3), 122 + 227 * (i // 3)
        d.text((x, y), f"Cuadro {n:02}", font=fuente(18), fill=TINTA)
        miniatura = imagenes[n // 2].resize((366, 206), Image.Resampling.LANCZOS)
        im.paste(miniatura, (x, y + 24))
    im.save(ruta / "tira_contactos.png")
