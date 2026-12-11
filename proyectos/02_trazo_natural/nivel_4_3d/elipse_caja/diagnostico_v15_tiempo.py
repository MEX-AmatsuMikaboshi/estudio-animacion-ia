"""T15 intento 4 · DIAGNÓSTICO del tiempo de la mano v15 (no es el examen). [MEDIDO con este script]

Pregunta: la mano dibujando sola pone ~18 puntos por trazo, y los trazos de entrenamiento del mismo largo tienen ~34.
¿La red aprendió mal el reloj, o lo aprendió bien y se desvía al dibujar sola (sus propios pasos la llevan a
situaciones que nunca vio)?
Prueba: en los trazos de VIGILAR (personas de la referencia que la red no vio al aprender), se le dan a la red los
puntos verdaderos y se sortea el intervalo de su "reloj" en cada paso (como al dibujar). Si el reparto sorteado se
parece al verdadero (mediana ~5 ms, ~23 % de 1 ms), el reloj está bien aprendido y el problema es dibujar sola.

Comando (desde esta carpeta):  python -I ../../nivel_2_figuras/cpu.py diagnostico_v15_tiempo.py --mano mano_v15_c3.pt
Salida: diagnostico_v15_tiempo_<mano>.json
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RAIZ / "herramientas"))
import torch  # noqa: E402
import trazo_mano as m1  # noqa: E402
import trazo_mano_v4 as m4  # noqa: E402
import trazo_mano_v7 as m7  # noqa: E402
import trazo_mano_v14 as m14  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--mano", default="mano_v15_c3.pt")
ap.add_argument("--max-trazos", type=int, default=800)
A = ap.parse_args()

m1.DATOS = m14.DATOS14
z, xs, ys = m7.cargar_sin_ruido_en_quietos()
val = np.flatnonzero(z["parte"] == "prueba")[:A.max_trazos]
red = m4.crear_red()
red.load_state_dict(torch.load(Path(__file__).parent / A.mano, map_location="cpu")["red"])
red.eval()
rng = np.random.default_rng(15)
real, sorteo = [], []
with torch.no_grad():
    for b in range(0, len(val), 64):
        X, Y, M = m1.lote(xs, ys, val[b:b + 64], rng, 10 ** 6)
        dt_ms = (X[..., m4.COL_DT] * 1000.0 / m1.ESC).clamp(1.0, 2999.0).numpy()
        X = X.clone()
        X[..., m4.COL_DT] = 0.0
        o, _ = red(X)
        q = torch.softmax(red.sal_dt(o), -1).numpy().astype(float)
        msk = M.numpy() > 0
        qq = q[msk]
        qq /= qq.sum(1, keepdims=True)
        cajas = np.asarray([rng.choice(m4.NB, p=f) for f in qq])
        sorteo.append(m4.sortear_dt(cajas, rng))
        real.append(np.round(dt_ms[msk]))
real, sorteo = np.concatenate(real), np.concatenate(sorteo)
pc = [10, 25, 50, 75, 90]
out = dict(_como=f"python -I ../../nivel_2_figuras/cpu.py diagnostico_v15_tiempo.py --mano {A.mano}",
           _fecha=time.strftime("%Y-%m-%d %H:%M"), mano=A.mano, trazos=int(len(val)), pasos=int(len(real)),
           real=dict(percentiles_ms=np.percentile(real, pc).tolist(), frac_1ms=float((real <= 1).mean()),
                     media_ms=float(real.mean())),
           sorteado_con_puntos_verdaderos=dict(percentiles_ms=np.percentile(sorteo, pc).tolist(),
                                               frac_1ms=float((sorteo <= 1).mean()), media_ms=float(sorteo.mean())))
Path(__file__).with_name(f"diagnostico_v15_tiempo_{Path(A.mano).stem}.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
sys.stdout.flush()
os._exit(0)
