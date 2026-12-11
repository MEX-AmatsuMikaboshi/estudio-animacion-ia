"""Intento 2: ¿en qué parte del trazo y en qué dato se fija el juez? (validación, CPU)

Para cada trazo (persona y mano), calcula cuánto cambia la decisión del juez si se mueve un poquito cada dato
de entrada (gradiente × entrada, en valor absoluto). Lo suma por dato (dx, dy, dt, log velocidad) y por tramo
del trazo (10 tramos del inicio al final). Además mide rasgos del CAMINO que el juez podría estar leyendo.
Comando: python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/donde_mira.py
Salida: donde_mira.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import examen as ex  # noqa: E402


def atribucion(red, trazos):
    por_dato = np.zeros(4)
    por_tramo = np.zeros(10)
    red.train(False)
    for a in trazos:
        f = torch.from_numpy(ex.juez.rasgos_entrada(a))[None].requires_grad_(True)
        lon = torch.tensor([f.shape[1]])
        torch.backends.cudnn.enabled = False
        with torch.backends.cudnn.flags(enabled=False):
            red.gru.train()          # el GRU necesita modo entrenamiento para el gradiente en CPU? no: solo por seguridad
            red.gru.dropout = 0.0
            y = red(f, lon)
        y.sum().backward()
        g = (f.grad * f).abs()[0].detach().numpy()     # (n-1, 4)
        por_dato += g.sum(0) / max(g.sum(), 1e-9)
        tramo = np.minimum((np.arange(len(g)) / len(g) * 10).astype(int), 9)
        por_tramo += np.bincount(tramo, weights=g.sum(1), minlength=10) / max(g.sum(), 1e-9)
    n = len(trazos)
    return dict(por_dato={k: round(float(v / n), 3) for k, v in zip(["dx", "dy", "dt", "log_vel"], por_dato)},
                por_tramo=[round(float(v / n), 3) for v in por_tramo])


def camino(trazos):
    """Rasgos del camino: cambio de dirección entre pasos seguidos, paso a paso (sin tiempo)."""
    giro, ac, corto = [], [], []
    for a in trazos:
        d = np.diff(a[:, :2], axis=0)
        L = np.hypot(d[:, 0], d[:, 1])
        d = d[L > 0]
        L = L[L > 0]
        if len(d) < 4:
            continue
        ang = np.arctan2(d[:, 1], d[:, 0])
        da = np.angle(np.exp(1j * np.diff(ang)))
        giro.append(np.median(np.abs(da)))
        ac.append(np.corrcoef(L[:-1], L[1:])[0, 1])
        corto.append(np.mean(L < 0.5 * np.median(L)))
    q = lambda v: [round(float(x), 3) for x in np.nanquantile(v, [.25, .5, .75])]
    return dict(giro_mediano_rad=q(giro), autocorrelacion_paso=q(ac), fraccion_pasos_cortos=q(corto))


def main():
    torch.set_num_threads(4)
    dev = torch.device("cpu")
    red = ex.juez.crear_red()
    red.load_state_dict(torch.load(ex.CARPETA / "juez_t06.pt", map_location=dev)["red"])
    with np.load(ex.CARPETA / "pares.npz") as z:
        val = np.flatnonzero(z["grupo"] == "validacion")
        P, M = ex.por_trazo(z, "persona"), ex.por_trazo(z, "mano")
        sel = val[::2]
        res = {"n": len(sel),
               "persona": {**atribucion(red, [P[i] for i in sel]), **camino([P[i] for i in val])},
               "mano": {**atribucion(red, [M[i] for i in sel]), **camino([M[i] for i in val])}}
    ex.escribir("donde_mira.json", res)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
