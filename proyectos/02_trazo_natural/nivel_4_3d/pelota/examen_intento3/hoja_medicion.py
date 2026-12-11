"""Desde pelota: python -I examen_intento3/hoja_medicion.py"""
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


AQUI = Path(__file__).resolve().parent
FUENTES = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"


def letra(tamano, negrita=False):
    nombre = "arialbd.ttf" if negrita else "arial.ttf"
    return ImageFont.truetype(str(FUENTES / nombre), tamano)


def decimal(x):
    return f"{x:.3f}".replace(".", ",")


def main():
    datos = json.loads((AQUI / "medicion_eliptica.json").read_text(encoding="utf-8"))
    ref = datos["referencia"]
    filas = [
        ("Pelotas de la mano", datos["intento2"], "#263F68"),
        ("Diseñadores · tolerancia 3 %", ref["0.55"]["0.03"], "#987023"),
        ("Diseñadores · tolerancia 5 %", ref["0.55"]["0.05"], "#35726D"),
        ("Diseñadores · tolerancia 7 %", ref["0.55"]["0.07"], "#35726D"),
        ("Bordes más circulares · tolerancia 5 %", ref["0.75"]["0.05"], "#987023"),
    ]
    fondo = Image.new("RGB", (1240, 606), "#FAF9F4")
    d = ImageDraw.Draw(fondo)
    tinta, tenue = "#1F2937", "#4D5867"
    cuerpo, datos_fuente = letra(22), letra(19)
    d.text((52, 39), "Cuánto avanza el lápiz antes de levantarse", font=letra(40, True), fill=tinta)
    d.text((53, 100), "Mediana por dibujo, en fracciones del diámetro del borde.", font=cuerpo, fill=tenue)
    d.text((53, 130), "Para cambiar el plan se requerían al menos 8 dibujos por comparación.", font=cuerpo, fill=tenue)
    x0, x1 = 458, 996
    tope = .35
    for i in range(8):
        valor = i * .05
        x = round(x0 + (x1 - x0) * valor / tope)
        d.line((x, 179, x, 474), fill="#DADDD8", width=1)
        d.text((x, 479), f"{valor:.2f}".replace(".", ","), font=datos_fuente, fill=tenue, anchor="mt")
    for i, (etiqueta, grupo, color) in enumerate(filas):
        y = 208 + i * 57
        valor = grupo["largo_mediana_por_dibujo"]
        x = round(x0 + (x1 - x0) * valor / tope)
        d.text((53, y), etiqueta, font=cuerpo, fill=tinta, anchor="lm")
        d.line((x0, y, x, y), fill=color, width=5)
        d.ellipse((x-7, y-7, x+7, y+7), fill=color)
        d.text((x+16, y), decimal(valor), font=letra(20, True), fill=color, anchor="lm")
        n = grupo["dibujos"]
        cuenta = "1 dibujo" if n == 1 else f"{n} dibujos"
        d.text((1055, y), cuenta, font=cuerpo, fill=color, anchor="lm")
    d.line((53, 528, 1187, 528), fill="#DADDD8", width=1)
    d.text((53, 551), "La muestra quedó corta con el filtro más estricto y en los bordes más parecidos a la pelota.",
           font=cuerpo, fill=tinta)
    fondo.save(AQUI / "longitud_del_borde.png")


if __name__ == "__main__":
    main()
