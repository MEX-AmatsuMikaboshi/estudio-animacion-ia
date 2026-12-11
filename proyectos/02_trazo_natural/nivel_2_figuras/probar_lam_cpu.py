"""T07 · prueba rápida en CPU (sin la mano): ¿el planeador con lam=1 funciona y cuánto tarda?
Comando: python -I proyectos/02_trazo_natural/nivel_2_figuras/probar_lam_cpu.py
"""
import sys
import time
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[2] / "herramientas"))
import trazo_figuras as tf  # noqa: E402

t0 = time.time()
pl = tf.Planeador(lam=1.0)
print(f"planes cargados en {time.time() - t0:.1f} s", flush=True)
for cat in ["circle", "square", "triangle", "hexagon", "star"]:
    rng = np.random.default_rng(1)
    t1 = time.time()
    movs = []
    for _ in range(10):
        plan, guias, P = pl.planear(cat, rng)
        P0 = tf.figura_ideal(cat, plan, np.random.default_rng(0))
        n = min(len(P0), len(P))
        movs.append(float(np.median(np.hypot(*(P[:n] - P0[:n]).T))))
    print(f"{cat}: 10 planes en {time.time() - t1:.1f} s; cuánto se movió la forma (mediana, lado=1): "
          f"{np.median(movs):.3f} (mín {min(movs):.3f}, máx {max(movs):.3f})", flush=True)
print(f"total {time.time() - t0:.1f} s")
