"""T08 · Nivel 3 (rasgos sueltos): prepara los dibujos de personas y de la mano, y las hojas para mirar.

En sencillo:
  - Categorías: ojo, nariz, oreja, boca, cara, hoja (de árbol), taza y luna (Quick, Draw!).
  - Cada categoría se parte al azar (semilla fija) en dos mitades de PERSONAS DISTINTAS:
      * mitad A = "modelos": de cada dibujo se toma la forma de cada trazo, se vuelve perfecta
        (trazo_juez.guia_perfecta: simplificada, pareja y suavizada) y la MANO v7 la vuelve a dibujar.
        Se respetan el orden de los trazos y las pausas de esa persona [DECISIÓN DE DISEÑO: aquí no hay un
        planeador aprendido; el orden y las pausas son los del modelo humano, igual que en el nivel 2 salían
        de planes humanos].
      * mitad B = "personas" del examen (nunca usadas como modelo).
    La mano v7 nunca vio estas categorías al entrenar (se entrenó con line, squiggle, zigzag, circle y figuras).
  - Filtro (los dos lados igual): de 1 a 12 trazos; cada trazo con al menos 3 puntos [DECISIÓN DE DISEÑO].
  - Grupos para el juez: entreno 300, validacion 60, examen 100 dibujos por categoría y por lado.
Comando (desde la raíz; en el procesador, sin GPU):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/preparar.py
Salida: dibujos.npz (cada dibujo: filas (x, y, t, número de trazo); las guías: (x, y, número de trazo)),
        hoja_mano.png (10 de cada rasgo, guía gris y trazo de la mano), hoja_humanos.png (10 de cada rasgo).
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[2] / "herramientas"))
sys.path.insert(0, str(CARPETA.parent / "nivel_2_figuras"))
import trazo_datos  # noqa: E402
import trazo_medidas as tm  # noqa: E402
import trazo_mano as m1  # noqa: E402
import hoja_figuras as hf  # noqa: E402

CATS = ["eye", "nose", "ear", "mouth", "face", "leaf", "cup", "moon"]
CUOTAS = [("entreno", 300), ("validacion", 60), ("examen", 100)]
MAX_TRAZOS = 12
MAX_REVISAR = 4000
SEMILLA = 8001


def mitades(c, rng):
    orden = rng.permutation(c.n_dibujos)
    return orden[: c.n_dibujos // 2], orden[c.n_dibujos // 2:]


def tomar(c, idx, n):
    out = []
    for d in idx[:MAX_REVISAR]:
        tr = [tm.limpiar(a) for a in c.dibujo(int(d))]
        tr = [a for a in tr if len(a) >= 3]
        if not 1 <= len(tr) <= MAX_TRAZOS:
            continue
        out.append((tr, str(c.ids[d]), float(c.escala[d])))
        if len(out) == n:
            return out
    raise ValueError(f"{c.categoria}: solo {len(out)}/{n} dibujos pasan el filtro")


def empacar(trazos, cols=3):
    return np.concatenate([np.c_[np.asarray(a, float)[:, :cols], np.full(len(a), k)] for k, a in enumerate(trazos)]).astype(np.float32)


def redibujar(mano, modelos, semilla):
    """modelos: lista de (trazos humanos, id, escala). Devuelve lista de (trazos de la mano con t del dibujo, guías)."""
    guias = [[m1.guia_de(a[:, :2]) for a in tr] for tr, _, _ in modelos]
    planas = [g for gs in guias for g in gs]
    hechos = mano.dibujar(planas, semilla=semilla)
    out, k = [], 0
    for (tr, _, _), gs in zip(modelos, guias):
        trazos, t = [], 0.0
        for j in range(len(gs)):
            a = hechos[k].copy()
            k += 1
            if j:
                t += max(float(tr[j][0, 2] - tr[j - 1][-1, 2]), 0.0)    # la pausa de la persona modelo
            a[:, 2] += t
            t = a[-1, 2]
            trazos.append(a)
        out.append((trazos, gs))
    return out


def main():
    import trazo_mano_v7 as m7
    t0 = time.time()
    mano = m7.ManoV7()
    rng = np.random.default_rng(SEMILLA)
    total = sum(c for _, c in CUOTAS)
    guardar, meta = {}, []
    celdas_mano, celdas_hum = [], []
    for ci, cat in enumerate(CATS):
        c = trazo_datos.Conjunto(cat)
        a_idx, b_idx = mitades(c, rng)
        modelos = tomar(c, a_idx, total)
        hum = tomar(c, b_idx, total)
        maq = []
        for b in range(0, total, 50):
            maq += redibujar(mano, modelos[b:b + 50], semilla=80000 + 1000 * ci + b)
        k = 0
        for grupo, cuota in CUOTAS:
            for _ in range(cuota):
                tr, kid, esc = hum[k]
                guardar[f"p{len(meta)}"] = empacar(tr)
                meta.append(dict(clave=f"p{len(meta)}", origen="persona", categoria=cat, grupo=grupo, id=kid, escala=esc))
                trazos, gs = maq[k]
                px = hf.a_pixeles(trazos, modelos[k][2], rng)
                guardar[f"m{len(meta)}"] = empacar(px)
                guardar[f"g{len(meta)}"] = empacar(gs, cols=2)
                meta.append(dict(clave=f"m{len(meta)}", origen="mano", categoria=cat, grupo=grupo, id=modelos[k][1],
                                 escala=modelos[k][2], guia=f"g{len(meta)}"))
                if grupo == "examen" and len(celdas_mano) < 10 * (ci + 1):
                    celdas_mano.append((gs, px))
                    celdas_hum.append((None, tr))
                k += 1
        print(f"{cat}: {total} personas y {total} de la mano ({time.time() - t0:.0f} s)", flush=True)
    guardar["meta"] = np.asarray(json.dumps(dict(mano="v7", paso_mano=int(mano.ck["paso"]), temperatura=1.0,
                                                 guia="dibujo humano de la otra mitad, vuelto perfecto", dibujos=meta),
                                            ensure_ascii=False))
    tmp = CARPETA / "dibujos_temporal.npz"
    np.savez_compressed(tmp, **guardar)
    tmp.replace(CARPETA / "dibujos.npz")
    rot = [f"{CATS[i // 10]}" for i in range(len(celdas_mano))]
    hf.hoja(celdas_mano, CARPETA / "hoja_mano.png", columnas=10, rotulos=rot,
            titulo="Mano v7: 10 de cada rasgo (gris = guía; color = velocidad, rojo rápido; verde = inicio)")
    hf.hoja(celdas_hum, CARPETA / "hoja_humanos.png", columnas=10, rotulos=rot,
            titulo="Personas (Quick, Draw!): 10 de cada rasgo")
    print(f"guardé dibujos.npz: {len(meta)} dibujos (mano v7, paso {mano.ck['paso']}); {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    import os
    os._exit(0)
