"""T08, intento 3, paso 2 (diagnóstico en CPU; no cuenta como examen).
Hipótesis [MEDIDO en diagnostico.py]: en Quick, Draw! casi no hay pasos de menos de ~5 px entre puntos (la grabación
parece saltarse los puntos muy juntos), y la mano sí hace pasos cortos. Si el juez se apoya en eso, está reconociendo
el APARATO que grabó, no la naturalidad del trazo.
Experimento: a los trazos de la mano (grupo "examen") se les quitan los puntos que quedan a menos de d píxeles del
último punto que se guardó (el primero y el último se quedan; el tiempo de cada punto que queda no cambia).
Se califica con el juez de cada examen (intento 2 sin suavizar e intento 3 suavizado). También se cuenta,
en las personas, cuántos pasos hay de cada largo (0–10 px) para ver si de verdad hay un piso.
Comando (desde la raíz; CPU):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento3/distancia_minima.py
Salida: distancia_minima.json
"""
import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import torch

CARPETA = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("examen_n3", CARPETA.parent / "examen.py")
e3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e3)


def piso(a, escala, d):
    if d <= 0 or len(a) < 3:
        return a
    p = a[:, :2] * escala
    keep, ult = [0], p[0]
    for i in range(1, len(a) - 1):
        if np.hypot(*(p[i] - ult)) >= d - 1e-6:
            keep.append(i)
            ult = p[i]
    keep.append(len(a) - 1)
    return a[keep]


def main():
    torch.set_num_threads(6)
    res = {}
    for nombre, carpeta in [("intento2", CARPETA.parent / "examen_intento2"), ("intento3", CARPETA)]:
        e3.RUTA = carpeta / "dibujos.npz"
        meta, dib = e3.leer()
        red = e3.juez.crear_red()
        red.load_state_dict(torch.load(carpeta / "juez_t08.pt", map_location="cpu")["red"])
        ex = [m for m in meta["dibujos"] if m["grupo"] == "examen"]
        P = [a for m in ex if m["origen"] == "persona" for a in dib[m["clave"]] if len(a) >= 3]
        M0 = [(a, m["escala"]) for m in ex if m["origen"] == "mano" for a in dib[m["clave"]] if len(a) >= 3]
        if nombre == "intento2":
            esc_p = [m["escala"] for m in ex if m["origen"] == "persona" for a in dib[m["clave"]] if len(a) >= 3]
            L = np.concatenate([np.hypot(*np.diff(a[:, :2] * s, axis=0).T) for a, s in zip(P, esc_p)])
            Lm = np.concatenate([np.hypot(*np.diff(a[:, :2] * s, axis=0).T) for a, s in M0])
            res["pasos_por_largo_px"] = {f"{k}-{k + 1}": [round(float(((L >= k) & (L < k + 1)).mean()), 4),
                                                          round(float(((Lm >= k) & (Lm < k + 1)).mean()), 4)]
                                         for k in range(0, 10)}
            res["pasos_por_largo_px_nota"] = "[fracción de pasos de personas, fracción de pasos de la mano]"
        for d in [0, 3, 4, 5]:
            M = [piso(a, s, d) for a, s in M0]
            f = [e3.juez.rasgos_entrada(a) for a in P + M]
            y = np.r_[np.ones(len(P)), np.zeros(len(M))]
            p = e3.juez.predecir(red, f, torch.device("cpu"), tam=64)
            r = dict(exactitud_balanceada=round(float(e3.balanceada(p, y)), 4),
                     mano_reconocida_como_mano=round(float((p[len(P):] <= 0.5).mean()), 4),
                     personas_reconocidas=round(float((p[:len(P)] > 0.5).mean()), 4))
            res[f"{nombre}_piso_{d}px"] = r
            print(nombre, d, r, flush=True)
    print(json.dumps(res.get("pasos_por_largo_px"), indent=0), flush=True)
    (CARPETA / "distancia_minima.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
