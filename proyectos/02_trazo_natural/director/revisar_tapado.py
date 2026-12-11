"""Comprueba "qué tapa a qué" del director con un método INDEPENDIENTE (sin la mano, en segundos).

El director decide si un punto del contorno queda tapado con rayos contra cada sólido (intervalos). Aquí se revisa
de otra forma: se camina por el rayo de la cámara al punto en 2 000 pasitos y en cada uno se pregunta "¿este
pasito está DENTRO de otra pieza?" con la fórmula de adentro/afuera de cada sólido (escrita aparte). Se compara
qué tanto del camino va por dentro según cada método: es desacuerdo si difieren en más de 2 pasitos (0,05 %).
También se cuenta cuántas veces uno dice "tapado" y el otro "no" (casi siempre son roces de la orilla).
También pinta las líneas exactas de 8 vistas (contorno negro, construcción azul) para mirarlas.

Comando (desde la raíz del estudio): python -I proyectos/02_trazo_natural/director/revisar_tapado.py
Salida: director/prueba2/revisar_tapado.json y revisar_tapado.png
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "..", "herramientas"))
import trazo_director as td  # noqa: E402
import trazo_espacio3d as e3  # noqa: E402


def adentro(fig, X):
    """True si cada punto X (N,3) está dentro del sólido (fórmulas de adentro/afuera, aparte de td.intervalo)."""
    q = (X - fig.c) @ fig.R
    x, y, z = q.T
    if fig.tipo == "caja":
        a, b, d = np.asarray(fig.tam) / 2
        return (np.abs(x) < a) & (np.abs(y) < b) & (np.abs(z) < d)
    if fig.tipo == "pelota":
        return (q * q).sum(1) < (fig.tam[0] / 2) ** 2
    if fig.tipo == "cilindro":
        r, hh = fig.tam[0] / 2, fig.tam[1] / 2
        return (x * x + z * z < r * r) & (np.abs(y) < hh)
    if fig.tipo == "cono":
        r, h = fig.tam[0] / 2, fig.tam[1]
        hh = h / 2
        return (y > -hh) & (y < hh) & (np.sqrt(x * x + z * z) < r * (hh - y) / h)
    a, b, d = np.asarray(fig.tam) / 2          # pirámide: el corte a la altura y es un rectángulo que se achica
    f = (b - y) / (2 * b)
    return (y > -b) & (y < b) & (np.abs(x) < a * f) & (np.abs(z) < d * f)


N_PASOS = 4000


def main():
    guiones = {
        "casita": json.load(open(os.path.join(AQUI, "prueba1", "casita_3d.json"), encoding="utf-8")),
        "torre": {"modo": "3d", "piezas": [
            {"nombre": "caja", "figura": "caja"},
            {"nombre": "torre", "figura": "cilindro", "diametro": 0.6, "alto": 1.4, "a_la_derecha_de": "caja",
             "separacion": 0.05},
            {"nombre": "punta", "figura": "cono", "alto": 0.6, "sobre": "torre"},
            {"nombre": "bola", "figura": "pelota", "diametro": 0.5, "delante_de": "caja", "separacion": 0.0}]},
    }
    vistas = [(v, h) for v in range(0, 360, 30) for h in (-20, 0, 12, 35, 55, 80)]
    res = {}
    rng = np.random.default_rng(0)
    for nombre, g in guiones.items():
        _, piezas, _ = td.leer_guion(g)
        total = desac = cerca = 0
        for v, h in vistas:
            vista = td.mirar(piezas, dict(td.CAMARA_DEF, vuelta=v, altura=h), 720)
            cam = vista.cam
            for i, f in enumerate(vista.figs):
                otras = [o for j, o in enumerate(vista.figs) if j != i]
                for L in e3.lineas_de(f, cam):
                    if L.tipo != "contorno":
                        continue
                    P3 = td._denso3(L, 40)
                    a = td.cuanto_adentro(P3, cam, otras)
                    O = cam.posicion
                    s = (np.arange(N_PASOS) + 0.5) / N_PASOS
                    for k in rng.choice(len(P3), min(len(P3), 12), replace=False):
                        X = O + s[:, None] * (P3[k] - O)
                        # fracción del camino por dentro de cada pieza, contada a pasitos (la mayor, como td)
                        b = max(float(adentro(o, X).mean()) for o in otras)
                        total += 1
                        if abs(a[k] - b) > 2.0 / N_PASOS:
                            desac += 1
                        if (a[k] > td.ROCE) != (b > 0):
                            cerca += 1                  # uno dice tapado y el otro no (aunque sea por un pelo)
        res[nombre] = dict(vistas=len(vistas), puntos_revisados=total, desacuerdos=desac,
                           distinto_si_o_no=cerca)
        print(nombre, res[nombre], flush=True)
    # 8 vistas de la casita, solo líneas exactas
    from PIL import Image, ImageDraw
    _, piezas, _ = td.leer_guion(guiones["casita"])
    hoja = Image.new("RGB", (4 * 300, 2 * 300), (255, 255, 255))
    for j, (v, h) in enumerate([(0, 12), (35, 12), (90, 12), (150, 12), (35, -15), (35, 35), (200, 55), (35, 89)]):
        vista = td.mirar(piezas, dict(td.CAMARA_DEF, vuelta=v, altura=h), 300)
        im = Image.new("RGB", (300, 300), (255, 255, 255))
        dr = ImageDraw.Draw(im)
        for _, Ls in td.lineas_escena(piezas, vista):
            for L in Ls:
                if L.tipo == "oculta":
                    continue
                col = (25, 25, 30) if L.tipo == "contorno" else (150, 170, 210)
                dr.line([tuple(p) for p in L.P], fill=col, width=2 if L.tipo == "contorno" else 1)
        dr.text((6, 284), f"vuelta {v}  altura {h}", fill=(120, 120, 120))
        hoja.paste(im, ((j % 4) * 300, (j // 4) * 300))
    os.makedirs(os.path.join(AQUI, "prueba2"), exist_ok=True)
    hoja.save(os.path.join(AQUI, "prueba2", "revisar_tapado.png"))
    with open(os.path.join(AQUI, "prueba2", "revisar_tapado.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(_como="python -I proyectos/02_trazo_natural/director/revisar_tapado.py", **res), fh,
                  ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
