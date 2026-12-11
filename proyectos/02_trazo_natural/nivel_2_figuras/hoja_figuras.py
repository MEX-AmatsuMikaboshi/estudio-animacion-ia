"""T07 · primera hoja del nivel 2: 10 figuras de cada tipo hechas por el planeador + la mano v4,
y al lado 10 figuras humanas de la reserva (nunca usadas para sacar planes).

Comando (desde la raíz; usa la GPU para la mano, así que va con el vigilante):
  python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_2_figuras/gpu_hoja.csv
         -- python -I proyectos/02_trazo_natural/nivel_2_figuras/hoja_figuras.py
Opción: --lam 1 (la forma se mueve hacia la de la persona del plan; salidas con sufijo _lam1).
Salidas: hoja_mano.png (guía en gris), hoja_humanos.png, hoja_a_ciegas.png + clave_hoja.json, dibujos_hoja.npz
"""
import json
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[2] / "herramientas"))
import trazo_figuras as tf  # noqa: E402
import trazo_hoja as th  # noqa: E402
import trazo_medidas as tm  # noqa: E402

CATS = ["circle", "square", "triangle", "hexagon", "star"]


def a_pixeles(trazos, escala, rng):
    """Como trazo_mano.a_pixeles pero con la misma cuadrícula para todos los trazos del dibujo."""
    off = rng.uniform(0, 1, 2)
    out = []
    for a in trazos:
        b = a.copy()
        b[:, :2] = (np.round(b[:, :2] * escala + off) - off) / escala
        keep = np.concatenate([[True], np.any(np.diff(b[:, :2], axis=0) != 0, 1)])
        keep[-1] = True
        out.append(b[keep])
    return out


def hoja(celdas, ruta, columnas=10, tam=150, rotulos=None, titulo=None):
    """celdas: lista de (guías o None, trazos). Guía gris, trazo coloreado por velocidad, punto verde = inicio
    de cada trazo y número del orden."""
    from PIL import Image, ImageDraw
    SS = 3
    filas = (len(celdas) + columnas - 1) // columnas
    arriba = 40 if titulo else 0
    W, H = columnas * tam, filas * tam + arriba
    img = Image.new("RGB", (W * SS, H * SS), (252, 251, 247))
    dr = ImageDraw.Draw(img)
    f = th._fuente(11 * SS)
    if titulo:
        dr.text((10 * SS, 10 * SS), titulo, fill=(40, 40, 40), font=th._fuente(15 * SS))
    for i, (G, trazos) in enumerate(celdas):
        x0, y0 = (i % columnas) * tam * SS, (i // columnas) * tam * SS + arriba * SS
        dr.rectangle([x0, y0, x0 + tam * SS - 1, y0 + tam * SS - 1], outline=(225, 222, 215), width=SS)
        todo = np.vstack([a[:, :2] for a in trazos] + (list(G) if G else []))
        mn, mx = todo.min(0), todo.max(0)
        lado = max((mx - mn).max(), 1e-6)
        c = (mn + mx) / 2
        esc = tam * SS * 0.78 / lado

        def P(p):
            return (x0 + tam * SS / 2 + (p[0] - c[0]) * esc, y0 + tam * SS / 2 + (p[1] - c[1]) * esc)
        for g in (G or []):
            dr.line([P(p) for p in g], fill=(205, 205, 205), width=6 * SS, joint="curve")
        vs = np.concatenate([np.hypot(*np.diff(a[:, :2], axis=0).T) / np.maximum(np.diff(a[:, 2]), 1.0) for a in trazos])
        ref = max(np.percentile(vs, 95), 1e-9)
        for a in trazos:
            pts = [P(p) for p in a]
            v = np.hypot(*np.diff(a[:, :2], axis=0).T) / np.maximum(np.diff(a[:, 2]), 1.0) / ref
            for k in range(len(pts) - 1):
                dr.line([pts[k], pts[k + 1]], fill=th._color_vel(v[k]), width=2 * SS)
        for k, a in enumerate(trazos):
            q = P(a[0])
            dr.ellipse([q[0] - 3 * SS, q[1] - 3 * SS, q[0] + 3 * SS, q[1] + 3 * SS], fill=(0, 150, 70))
            if len(trazos) > 1:
                dr.text((q[0] + 4 * SS, q[1] - 6 * SS), str(k + 1), fill=(0, 120, 60), font=f)
        if rotulos:
            dr.text((x0 + 5 * SS, y0 + 4 * SS), str(rotulos[i]), fill=(110, 110, 110), font=f)
    img.resize((W, H), Image.LANCZOS).save(ruta)


def humanos(cat, n, rng):
    c, _, reserva = tf.particion(cat)
    out = []
    for d in rng.permutation(reserva):
        p, _ = tf.plan_de(c.dibujo(d), cat)        # mismo filtro que los planes (figura que da la vuelta)
        if p is None:
            continue
        tr = [tm.limpiar(a) for a in c.dibujo(d)]
        out.append(([a for a in tr if len(a) >= 3], str(c.ids[d])))
        if len(out) == n:
            return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--lam", type=float, default=0.0, help="0 = figura ideal; 1 = forma de la persona del plan")
    ap.add_argument("--cpu", action="store_true", help="la mano corre en el procesador (sin GPU, sin vigilante)")
    ap.add_argument("--mano", choices=["v4", "v5"], default="v4", help="v5 = la mano que practicó con figuras")
    ap.add_argument("--semilla", type=int, default=0, help="otra semilla = otros planes y otras personas")
    args = ap.parse_args()
    lam = args.lam
    suf = ("" if lam == 0 else f"_lam{lam:g}") + ("" if args.mano == "v4" else "_v5") + (f"_s{args.semilla}" if args.semilla else "")
    rng = np.random.default_rng(7070 + int(round(lam * 1000)) + 13 * args.semilla)   # otras personas y otro orden para cada lam
    mano = None
    import torch
    dev = torch.device("cpu") if args.cpu else None
    if args.mano == "v5":
        import trazo_mano_v5 as m5
        mano = m5.ManoV5(dev=dev)
    elif args.cpu:
        import trazo_mano_v4 as m4
        mano = m4.ManoV4(dev=dev)
    pl = tf.Planeador(mano=mano, lam=lam)
    celdas_m, celdas_h, mezcla, guardar = [], [], [], {}
    for ci, cat in enumerate(CATS):
        dib = pl.dibujar(cat, n=10, semilla=7100 + 100 * ci + int(round(lam * 1000)) + 7919 * args.semilla)
        hum = humanos(cat, 10, rng)
        for j, d in enumerate(dib):
            px = a_pixeles(d["trazos"], d["plan"]["escala"], rng)
            celdas_m.append((d["guias"], px))
            guardar[f"{cat}_{j}"] = np.concatenate([np.c_[a, np.full(len(a), k)] for k, a in enumerate(px)])
            if j < 3:
                mezcla.append((px, "mano", cat, d["plan"]["id"]))
        for j, (tr, kid) in enumerate(hum):
            celdas_h.append((None, tr))
            if j < 3:
                mezcla.append((tr, "persona", cat, kid))
    hoja(celdas_m, CARPETA / f"hoja_mano{suf}.png", titulo=f"Planeador (lambda={lam:g}) + mano {args.mano} (guía en gris; color = velocidad; números = orden de los trazos)")
    if not suf:
        hoja(celdas_h, CARPETA / "hoja_humanos.png", titulo="Personas (Quick, Draw!, reserva)")
    orden = rng.permutation(len(mezcla))
    hoja([(None, mezcla[i][0]) for i in orden], CARPETA / f"hoja_a_ciegas{suf}.png", columnas=6, rotulos=[str(k + 1) for k in range(len(orden))])
    clave = {k + 1: dict(origen=mezcla[i][1], categoria=mezcla[i][2], plan_o_dibujo=mezcla[i][3]) for k, i in enumerate(orden)}
    (CARPETA / f"clave_hoja{suf}.json").write_text(json.dumps(clave, ensure_ascii=False, indent=1), encoding="utf8")
    np.savez_compressed(CARPETA / f"dibujos_hoja{suf}.npz", **guardar)
    print("listo: hoja_mano.png, hoja_humanos.png, hoja_a_ciegas.png (clave en clave_hoja.json)", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    import os
    os._exit(0)
