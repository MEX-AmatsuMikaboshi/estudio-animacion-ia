"""T09 · El puente, paso 1: la MANO v8 c3 dibujando UN OJO DE LOS NUESTROS (sin cambiarle la forma).

En sencillo:
  - El ojo sale de nuestros rasgos redibujados del frente de U01 (pruebas/frente_U01/redibujo/rasgos_frente_sin_pecas.json,
    los que se le pusieron al frente de la autora en cambio_rasgos). Se toman los trazos con al menos el 80 % de sus
    puntos dentro de la zona "ojo_izq" de cambio_rasgos/registro.json (106, 198, 202, 260) [DECISIÓN DE DISEÑO: la
    misma regla que usó cambiar_rasgos.py para quitar los rasgos de la autora].
  - El ojo entero se lleva a tamaño 1 (como un dibujo de Quick, Draw!, que es lo que conoce la mano) y cada trazo se
    vuelve la GUÍA tal cual, solo remuestreada cada 0,01 (NO se "perfecciona": nuestros trazos ya son la forma que
    queremos) [DECISIÓN DE DISEÑO].
  - Trazos muy cortos (menos de MIN_GUIA del tamaño del ojo, como brillos y puntitos) no pasan por la mano: se dejan
    igual y se dibujan de un toque [DECISIÓN DE DISEÑO: la mano aprendió trazos, no puntos].
  - "Cuánto humanizar" (lambda, de 0 a 1): cada punto de la mano se acerca a su punto más cercano de la guía:
        punto = guía + lambda * (mano - guía)
    Con lambda = 0 la forma es exactamente la nuestra pero con el TIEMPO de la mano (frena, acelera, tiembla en el
    tiempo); con lambda = 1 es la mano tal cual. [DECISIÓN DE DISEÑO]
  - El grosor es el nuestro (anchos_px del punto de guía más cercano): aquí todavía no se toca.
  - Cinco repeticiones (semillas distintas) para ver que cada vez sale un poco distinto.
Comando (desde la raíz; en el procesador, sin GPU):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/ojo.py
Salida (en esta carpeta): ojo_hoja.png (filas = repeticiones; columnas = nuestro trazo y lambda 1 / 0,5 / 0,25 / 0),
  ojo_guia_contra_mano.png (guía gris y mano encima, color = velocidad), ojo_medidas.json, ojo_dibujos.npz.
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
sys.path.insert(0, str(RAIZ / "herramientas"))
import trazo_mano as m1  # noqa: E402
import trazo_mano_v8 as m8  # noqa: E402

NUESTROS = RAIZ / "pruebas/frente_U01/redibujo/rasgos_frente_sin_pecas.json"
REGISTRO = RAIZ / "pruebas/frente_U01/cambio_rasgos/registro.json"
PT = RAIZ / "proyectos/02_trazo_natural/nivel_3_rasgos/mano_v8_c3.pt"
ZONA = "ojo_izq"
DENTRO = 0.8
MIN_GUIA = 0.03          # trazos más cortos que el 3 % del ojo no pasan por la mano
LAMBDAS = [1.0, 0.5, 0.25, 0.0]
REPETICIONES = 5
SEMILLA = 9100


def cargar_ojo():
    d = json.loads(NUESTROS.read_text(encoding="utf-8"))
    x0, y0, x1, y1 = json.loads(REGISTRO.read_text(encoding="utf-8"))["zonas"][ZONA]
    sel = []
    for t in d["trazos"]:
        P = np.asarray(t["puntos_px"], float)
        dentro = (P[:, 0] >= x0) & (P[:, 0] <= x1) & (P[:, 1] >= y0) & (P[:, 1] <= y1)
        if dentro.mean() >= DENTRO:
            sel.append(dict(id=t["id"], P=P, W=np.asarray(t["anchos_px"], float), tinta=t.get("tinta", 0)))
    return sel


def proyectar(G, Q):
    """Para cada punto de Q, el índice del punto más cercano de G (G y Q son N x 2)."""
    d = np.hypot(Q[:, None, 0] - G[None, :, 0], Q[:, None, 1] - G[None, :, 1])
    return np.argmin(d, 1), d.min(1)


def humanizar(G, H, lam):
    """G guía (M x 2), H trazo de la mano (N x 3: x, y, t). Devuelve (N x 3) con lambda y los índices de guía."""
    idx, _ = proyectar(G, H[:, :2])
    out = H.copy()
    out[:, :2] = G[idx] + lam * (H[:, :2] - G[idx])
    return out, idx


def a_px(Q, centro, escala):
    return Q * escala + centro


def pintar(trazos, tam, centro, escala, zoom, fondo=255, colorear=None, guias=None):
    """trazos: lista de (xy en px del lienzo original, anchos por punto). Dibuja en una celda de tam x tam."""
    im = Image.new("RGB", (tam, tam), (fondo,) * 3)
    dr = ImageDraw.Draw(im)
    org = centro - (tam / zoom) / 2

    def tr(p):
        return ((p[0] - org[0]) * zoom, (p[1] - org[1]) * zoom)

    if guias is not None:
        for g in guias:
            dr.line([tr(p) for p in g], fill=(200, 200, 200), width=max(1, int(zoom * 1.2)))
    for k, (P, W) in enumerate(trazos):
        if len(P) == 1:
            r = max(W[0] * zoom / 2, 1)
            x, y = tr(P[0])
            dr.ellipse([x - r, y - r, x + r, y + r], fill=(20, 20, 20))
            continue
        for i in range(len(P) - 1):
            w = max(1, int(round((W[i] + W[i + 1]) / 2 * zoom)))
            col = (20, 20, 20) if colorear is None else colorear[k][i]
            dr.line([tr(P[i]), tr(P[i + 1])], fill=col, width=w)
            r = w / 2
            x, y = tr(P[i + 1])
            if w > 2:
                dr.ellipse([x - r, y - r, x + r, y + r], fill=col)
    return im


def color_vel(H):
    v = np.hypot(*np.diff(H[:, :2], axis=0).T) / np.maximum(np.diff(H[:, 2]), 1.0)
    v = v / max(np.percentile(v, 95), 1e-9)
    return [(int(255 * min(a, 1)), int(60 * (1 - min(a, 1))), int(255 * (1 - min(a, 1)))) for a in v]


def main():
    t0 = time.time()
    ojo = cargar_ojo()
    todo = np.concatenate([o["P"] for o in ojo])
    lo, hi = todo.min(0), todo.max(0)
    centro = (lo + hi) / 2
    escala = float(max(hi - lo))
    largos = [float(np.sum(np.hypot(*np.diff(o["P"], axis=0).T))) / escala if len(o["P"]) > 1 else 0.0 for o in ojo]
    mano_idx = [k for k, L in enumerate(largos) if L >= MIN_GUIA]
    guias = {k: m1.remuestrear((ojo[k]["P"] - centro) / escala) for k in mano_idx}
    print(f"ojo: {len(ojo)} trazos ({len(mano_idx)} pasan por la mano); caja {escala:.1f} px", flush=True)

    mano = m8.ManoV8(ruta=str(PT))
    reps = []
    for r in range(REPETICIONES):
        hechos = mano.dibujar([guias[k] for k in mano_idx], semilla=SEMILLA + r)
        reps.append(dict(zip(mano_idx, hechos)))
    print(f"mano lista ({time.time() - t0:.0f} s)", flush=True)

    # medidas de forma: distancia media de cada punto a la guía, en % del tamaño del ojo (y en px del lienzo de 440)
    medidas = dict(ojo_trazos=len(ojo), por_la_mano=len(mano_idx), caja_px=escala, zona=ZONA,
                   lambdas={}, nota="error = distancia media de cada punto dibujado a su punto de guía más cercano")
    guardar = {}
    for lam in LAMBDAS:
        errs, durs, llega = [], [], []
        for r, rep in enumerate(reps):
            for k in mano_idx:
                Q, idx = humanizar(guias[k], rep[k], lam)
                _, dmin = proyectar(guias[k], Q[:, :2])
                errs.append(dmin.mean())
                durs.append(Q[-1, 2])
                llega.append(idx.max() / (len(guias[k]) - 1))
                guardar[f"l{lam:g}_r{r}_t{k}"] = Q.astype(np.float32)
        medidas["lambdas"][f"{lam:g}"] = dict(error_pct=round(100 * float(np.mean(errs)), 3),
                                             error_px=round(float(np.mean(errs)) * escala, 3),
                                             error_max_pct=round(100 * float(np.max(errs)), 3),
                                             cubre_guia_pct=round(100 * float(np.mean(llega)), 1),
                                             duracion_media_ms=round(float(np.mean(durs)), 1))
    for k in mano_idx:
        guardar[f"guia_t{k}"] = guias[k].astype(np.float32)
    np.savez_compressed(CARPETA / "ojo_dibujos.npz", **guardar)

    # hoja: filas = repeticiones (3), columnas = nuestro, lambda 1, 0.5, 0.25, 0
    zoom, tam, cab = 3.0, 330, 26
    cols = ["nuestro (velocidad pareja)"] + [f"mano, lambda {lam:g}" for lam in LAMBDAS]
    filas = 3
    hoja = Image.new("RGB", (tam * len(cols), cab + tam * filas), (255, 255, 255))
    d = ImageDraw.Draw(hoja)
    try:
        fuente = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        fuente = ImageFont.load_default()
    for c, nombre in enumerate(cols):
        d.text((c * tam + 8, 5), nombre, fill=(0, 0, 0), font=fuente)

    def celda(r, lam):
        trazos = []
        for k, o in enumerate(ojo):
            if lam is None or k not in reps[r]:
                trazos.append((o["P"], o["W"]))
                continue
            Q, idx = humanizar(guias[k], reps[r][k], lam)
            ancho_g = np.interp(np.linspace(0, 1, len(guias[k])), np.linspace(0, 1, len(o["W"])), o["W"])
            trazos.append((a_px(Q[:, :2], centro, escala), ancho_g[idx]))
        return trazos

    for r in range(filas):
        for c, lam in enumerate([None] + LAMBDAS):
            hoja.paste(pintar(celda(r, lam), tam, centro, escala, zoom), (c * tam, cab + r * tam))
    hoja.save(CARPETA / "ojo_hoja.png")

    # guía gris contra mano (lambda 1), color = velocidad (azul lento, rojo rápido), 5 repeticiones
    tam2, zoom2 = 360, 3.3
    h2 = Image.new("RGB", (tam2 * REPETICIONES, tam2 + cab), (255, 255, 255))
    d2 = ImageDraw.Draw(h2)
    d2.text((8, 5), "Guía (gris) y mano v8 c3 con lambda 1; color = velocidad (azul lento, rojo rápido). "
                    "Cada columna, otra repetición.", fill=(0, 0, 0), font=fuente)
    for r in range(REPETICIONES):
        trazos, cols_v = [], []
        for k in mano_idx:
            H = reps[r][k]
            trazos.append((a_px(H[:, :2], centro, escala), np.full(len(H), 0.8)))
            cols_v.append(color_vel(H))
        g_px = [a_px(guias[k], centro, escala) for k in mano_idx]
        h2.paste(pintar(trazos, tam2, centro, escala, zoom2, colorear=cols_v, guias=g_px), (r * tam2, cab))
    h2.save(CARPETA / "ojo_guia_contra_mano.png")

    (CARPETA / "ojo_medidas.json").write_text(json.dumps(medidas, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(medidas, ensure_ascii=False, indent=1), flush=True)
    print(f"listo en {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
