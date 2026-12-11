"""trazo_hoja.py — dibuja hojas PNG de trazos (x, y, t) para mirarlos.

Funciones reutilizables (para las hojas a ciegas de los exámenes):
  hoja(celdas, ruta, columnas=8, rotulos=None, color_por_velocidad=False)
      celdas = lista de dibujos; cada dibujo = lista de trazos (n, 3) con x, y en unidades (lado mayor = 1).
  tira(dibujo, ruta, cuadros=10)
      muestra un dibujo haciéndose en el tiempo (cuadros a tiempos parejos; punto rojo = la punta del lápiz).

Comando (regenera las hojas de T02):
  python -I herramientas/trazo_hoja.py
  -> nivel_0_datos/hoja_40_trazos_humanos.png, hoja_40_trazos_humanos_velocidad.png, tira_dibujandose.png (+ .json con qué es cada celda)
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_datos  # noqa: E402

RAIZ = trazo_datos.RAIZ
DIR_N0 = os.path.join(RAIZ, "proyectos", "02_trazo_natural", "nivel_0_datos")
SS = 3  # supermuestreo para suavizar los bordes


def _fuente(tam):
    for f in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, tam)
        except OSError:
            pass
    return ImageFont.load_default()


def _color_vel(v):
    """v en [0, 1]: azul (lento) -> rojo (rápido)."""
    v = float(np.clip(v, 0, 1))
    return (int(40 + 200 * v), int(60 + 60 * (1 - abs(2 * v - 1))), int(220 - 190 * v))


def _dibujar_celda(dr, trazos, x0, y0, tam, grosor, color_por_velocidad=False, punto_inicio=True, t_max=None):
    todo = np.concatenate([a[:, :2] for a in trazos], 0)
    mn, mx = todo.min(0), todo.max(0)
    lado = max((mx - mn).max(), 1e-6)
    c = (mn + mx) / 2
    margen = 0.1 * tam
    esc = (tam - 2 * margen) / lado

    def P(p):
        return (x0 + tam / 2 + (p[0] - c[0]) * esc, y0 + tam / 2 + (p[1] - c[1]) * esc)

    punta = None
    for a in trazos:
        a = np.asarray(a, float)
        if t_max is not None:
            if a[0, 2] > t_max:
                continue
            k = int(np.searchsorted(a[:, 2], t_max, side="right"))
            a = a[:max(k, 1)]
            punta = a[-1]
        pts = [P(p) for p in a]
        if color_por_velocidad and len(a) > 2:
            dt = np.maximum(np.diff(a[:, 2]), 1.0)
            v = np.hypot(np.diff(a[:, 0]), np.diff(a[:, 1])) / dt
            vn = v / max(np.percentile(v, 95), 1e-9)
            for i in range(len(pts) - 1):
                dr.line([pts[i], pts[i + 1]], fill=_color_vel(vn[i]), width=grosor)
        elif len(pts) > 1:
            dr.line(pts, fill=(25, 25, 30), width=grosor, joint="curve")
        if punto_inicio and t_max is None:
            q = pts[0]
            r = grosor * 1.2
            dr.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=(0, 150, 70))
    if punta is not None:
        q = P(punta)
        r = grosor * 1.6
        dr.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=(220, 30, 30))


def hoja(celdas, ruta, columnas=8, rotulos=None, color_por_velocidad=False, tam=180, titulo=None, punto_inicio=True):
    filas = (len(celdas) + columnas - 1) // columnas
    arriba = 40 if titulo else 0
    W, H = columnas * tam, filas * tam + arriba
    img = Image.new("RGB", (W * SS, H * SS), (252, 251, 247))
    dr = ImageDraw.Draw(img)
    f = _fuente(13 * SS)
    if titulo:
        dr.text((10 * SS, 10 * SS), titulo, fill=(40, 40, 40), font=_fuente(18 * SS))
    for i, tr in enumerate(celdas):
        x0, y0 = (i % columnas) * tam * SS, (i // columnas) * tam * SS + arriba * SS
        dr.rectangle([x0, y0, x0 + tam * SS - 1, y0 + tam * SS - 1], outline=(225, 222, 215), width=SS)
        _dibujar_celda(dr, tr, x0, y0, tam * SS, 2 * SS, color_por_velocidad, punto_inicio)
        if rotulos:
            dr.text((x0 + 5 * SS, y0 + 4 * SS), str(rotulos[i]), fill=(120, 120, 120), font=f)
    img = img.resize((W, H), Image.LANCZOS)
    img.save(ruta)
    return ruta


def tira(dibujo, ruta, cuadros=10, tam=200, titulo=None):
    t_fin = max(a[-1, 2] for a in dibujo)
    arriba = 40 if titulo else 0
    W, H = cuadros * tam, tam + 22 + arriba
    img = Image.new("RGB", (W * SS, H * SS), (252, 251, 247))
    dr = ImageDraw.Draw(img)
    f = _fuente(13 * SS)
    if titulo:
        dr.text((10 * SS, 10 * SS), titulo, fill=(40, 40, 40), font=_fuente(18 * SS))
    for i in range(cuadros):
        tm = t_fin * (i + 1) / cuadros
        x0, y0 = i * tam * SS, arriba * SS
        dr.rectangle([x0, y0, x0 + tam * SS - 1, y0 + tam * SS - 1], outline=(225, 222, 215), width=SS)
        _dibujar_celda(dr, dibujo, x0, y0, tam * SS, 2 * SS, t_max=tm)
        dr.text((x0 + 6 * SS, y0 + (tam + 3) * SS), f"{tm / 1000:.2f} s", fill=(90, 90, 90), font=f)
    img = img.resize((W, H), Image.LANCZOS)
    img.save(ruta)
    return ruta


def main():
    rng = np.random.default_rng(1)
    cats = trazo_datos.categorias_disponibles()
    celdas, info = [], []
    # 40 trazos sueltos: de cada categoría al azar, trazos de largo razonable
    orden = list(cats) * 3
    rng.shuffle(orden)
    for cat in orden:
        if len(celdas) >= 40:
            break
        c = trazo_datos.Conjunto(cat)
        for _ in range(50):
            k = int(rng.integers(c.n_trazos))
            a = c.trazo(k)
            L = np.sum(np.hypot(np.diff(a[:, 0]), np.diff(a[:, 1])))
            if L > 0.6 and len(a) > 8:
                break
        celdas.append([a])
        info.append({"celda": len(celdas), "categoria": cat, "trazo": k, "dibujo": int(c.trazo_dibujo[k]),
                     "duracion_ms": float(a[-1, 2] - a[0, 2]), "puntos": int(len(a))})
    rot = [f"{d['celda']} {d['categoria']}" for d in info]
    os.makedirs(DIR_N0, exist_ok=True)
    hoja(celdas, os.path.join(DIR_N0, "hoja_40_trazos_humanos.png"), 8, rot,
         titulo="40 trazos humanos de Quick, Draw! (punto verde = donde empieza)")
    hoja(celdas, os.path.join(DIR_N0, "hoja_40_trazos_humanos_velocidad.png"), 8, rot, color_por_velocidad=True,
         titulo="Los mismos 40 trazos, color = velocidad (azul lento, rojo rápido)")
    with open(os.path.join(DIR_N0, "hoja_40_trazos_humanos.json"), "w", encoding="utf8") as fh:
        json.dump(info, fh, ensure_ascii=False, indent=1)
    # tira: una cara sonriente de varios trazos dibujándose
    c = trazo_datos.Conjunto("smiley_face")
    for _ in range(200):
        d = int(rng.integers(c.n_dibujos))
        dib = c.dibujo(d)
        if 4 <= len(dib) <= 6:
            break
    tira(dib, os.path.join(DIR_N0, "tira_dibujandose.png"), 10,
         titulo=f"Una cara sonriente humana dibujándose (smiley_face, dibujo {d}; {len(dib)} trazos; punto rojo = el lápiz)")
    print("listo:", d, len(dib))


if __name__ == "__main__":
    main()
