"""Genera la figura de ritmo a partir de las mediciones de T02."""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


CARPETA = Path(__file__).resolve().parent


def fuente(tamano, negrita=False):
    nombre = "arialbd.ttf" if negrita else "arial.ttf"
    try:
        return ImageFont.truetype(nombre, tamano)
    except OSError:
        return ImageFont.load_default(size=tamano)


def main():
    archivo = CARPETA.parent / "nivel_0_datos" / "medidas_humanas.json"
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    perfil = datos["todas_mezcladas_600_por_categoria"]["R1_perfil_velocidad_10_tramos"]

    papel = "#faf8f3"
    tinta = "#24313b"
    gris = "#52616b"
    azul = "#155c76"
    franja = "#c9e3eb"
    imagen = Image.new("RGB", (1120, 580), papel)
    dibujo = ImageDraw.Draw(imagen)
    rotulo = fuente(20)

    dibujo.text((66, 36), "Cómo cambia la velocidad durante un trazo", font=fuente(39, True), fill=tinta)
    cantidad = f"{perfil['n']:,}".replace(",", " ")
    dibujo.text(
        (68, 91), f"Quick, Draw! · {cantidad} trazos de la muestra mezclada de T02",
        font=fuente(23), fill=gris,
    )

    izquierda, arriba, ancho, alto = 125, 172, 914, 274
    abajo = arriba + alto

    def punto(tiempo, velocidad):
        return izquierda + ancho * tiempo, abajo - alto * velocidad / 1.6

    def curva(valores):
        return [punto((i + 0.5) / len(valores), valor) for i, valor in enumerate(valores)]

    dibujo.text((68, 137), "Velocidad relativa", font=rotulo, fill=tinta)
    for valor in (0, 0.4, 0.8, 1.2, 1.6):
        _, y = punto(0, valor)
        dibujo.line((izquierda, y, izquierda + ancho, y), fill="#e1e3e0", width=1)
        dibujo.text((izquierda - 13, y), f"{valor:.1f}".replace(".", ","), font=rotulo, fill=gris, anchor="rm")

    dibujo.polygon(curva(perfil["p25"]) + curva(perfil["p75"])[::-1], fill=franja)
    _, y_media = punto(0, 1)
    for x in range(izquierda, izquierda + ancho, 14):
        dibujo.line((x, y_media, min(x + 7, izquierda + ancho), y_media), fill="#87949c", width=2)

    media = curva(perfil["media"])
    dibujo.line(media, fill=azul, width=5, joint="curve")
    for x, y in media:
        dibujo.ellipse((x - 5, y - 5, x + 5, y + 5), fill=azul)

    for tiempo in (0, 0.25, 0.5, 0.75, 1):
        x, _ = punto(tiempo, 0)
        dibujo.text((x, abajo + 15), f"{tiempo:.0%}", font=rotulo, fill=gris, anchor="mt")
    dibujo.text((izquierda + ancho / 2, abajo + 44), "Tiempo transcurrido del trazo", font=rotulo, fill=tinta, anchor="mt")

    dibujo.line((68, 544, 99, 544), fill=azul, width=5)
    dibujo.text((110, 544), "Media de cada tramo", font=rotulo, fill=tinta, anchor="lm")
    dibujo.rectangle((340, 536, 370, 552), fill=franja)
    dibujo.text((382, 544), "Mitad central de los trazos", font=rotulo, fill=tinta, anchor="lm")
    dibujo.line((682, 544, 695, 544), fill="#87949c", width=2)
    dibujo.line((700, 544, 713, 544), fill="#87949c", width=2)
    dibujo.text((724, 544), "1 = velocidad media de cada trazo", font=rotulo, fill=tinta, anchor="lm")

    imagen.save(CARPETA / "ritmo_quickdraw.png")


if __name__ == "__main__":
    main()
