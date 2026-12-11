"""T16 · GIF de la pelota volteando: yaw de −60° a 60° y de regreso, pitch 15°, dibujada por la mano v15 c3 en CADA
cuadro (cada cuadro es un dibujo nuevo hecho desde la construcción girada; no se reusa ningún trazo).
Semillas de la mano desde 7000 (criterio.md). Todo en el procesador.

Comando (desde proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/):
  python -I ../../nivel_2_figuras/cpu.py ../pelota/gif.py
Salida en pelota/: pelota_volteando.gif, tira_pelota.png (los 9 cuadros de ida, con la guía gris debajo en la fila 2)
y gif.json (ángulos y forma medida de cada cuadro).
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pelota_comun as pc  # noqa: E402
from pelota_comun import cm, e3  # noqa: E402

YAWS_IDA = [-60, -45, -30, -15, 0, 15, 30, 45, 60]
PITCH = 15.0


def celda(r, guia=False, texto=""):
    c = Image.new("RGB", (cm.CELDA, cm.CELDA + 18), (255, 255, 255))
    d = ImageDraw.Draw(c)
    if guia:
        e3.pintar_guia(d, r["lineas"])
    e3.pintar(d, r["dibujo"])
    try:
        f = ImageFont.truetype("arial.ttf", 12)
    except OSError:
        f = ImageFont.load_default()
    d.text((4, cm.CELDA + 2), texto, fill=(90, 90, 90), font=f)
    return c


def main(salida=pc.AQUI, dib=None, comando="python -I ../../nivel_2_figuras/cpu.py ../pelota/gif.py (desde elipse_caja/)"):
    ref_b = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    _, _, md = pc.preparar(ref_b)
    yaws = YAWS_IDA + YAWS_IDA[-2:0:-1]
    escenas = [dict(tipo="pelota", direccion="gif", camara=dict(distancia=5.0, altura=0.0), centro=[0.0, 0.0, 0.0],
                    diametro=1.1, giro=[float(-y), PITCH, 0.0]) for y in yaws]   # −yaw: de izquierda a derecha en pantalla
    hechos, _ = pc.dibujar_lista(escenas, 7000, md, dib)
    filas, cuadros = [], []
    for y, esc, r in zip(yaws, escenas, hechos):
        f = dict(yaw_mostrado=y, giro=esc["giro"], **cm.medir_forma(r), cruz=pc.medir_cruz(r))
        filas.append(f)
        cuadros.append(celda(r, texto=f"yaw {y:+d}°  pitch {PITCH:.0f}°"))
        print(y, round(f["dist_media_frac"] * 100, 2), "%", flush=True)
    cuadros[0].save(salida / "pelota_volteando.gif", save_all=True, append_images=cuadros[1:], duration=350, loop=0)
    n = len(YAWS_IDA)
    tira = Image.new("RGB", (cm.CELDA * n, (cm.CELDA + 18) * 2), (255, 255, 255))
    for i in range(n):
        tira.paste(cuadros[i], (i * cm.CELDA, 0))
        tira.paste(celda(hechos[i], guia=True, texto="con la guía (gris)"), (i * cm.CELDA, cm.CELDA + 18))
    tira.save(salida / "tira_pelota.png")
    (salida / "gif.json").write_text(json.dumps(dict(
        _como=comando, pitch=PITCH,
        semilla_mano=7000, cuadros=filas), ensure_ascii=False, indent=1, default=float), encoding="utf-8")


if __name__ == "__main__":
    main()
