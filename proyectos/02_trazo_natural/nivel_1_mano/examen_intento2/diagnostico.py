"""Intento 2: ¿qué delata todavía a la mano v2? Pruebas de intercambio en VALIDACIÓN (480 pares), con el juez
de este intento (juez_t06.pt de esta carpeta). Cada prueba cambia UNA cosa de los trazos de la mano usando
datos de la persona del mismo dibujo (que la mano real no tiene: es solo para saber dónde está la pista).

  A) tiempos: los intervalos de la persona, alineados por el inicio y por el final (posiciones de la mano).
  B) velocidad: estirar el tiempo de la mano para que dure lo mismo que la persona (mismo ritmo relativo).
  C) A y B no se pueden juntar del todo; C = la mitad final de los intervalos de la persona (solo la salida).
  D) ritmo general: multiplicar todos los tiempos de la mano por 1,17 (cociente de las medianas de duración
     del examen: 1 081,5 / 983 ms [MEDIDO en medicion.json, ver stats]) -- esto SÍ lo podría hacer la mano.

Comando: python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/diagnostico.py  (CPU)
Salida: diagnostico.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import examen as ex  # noqa: E402


def retiempo(m, dts):
    b = m.copy()
    b[1:, 2] = m[0, 2] + np.cumsum(dts)
    return b


def alinear(dh, n):
    """n intervalos tomados de dh: la mitad del principio y la mitad del final."""
    if len(dh) >= n:
        k = n // 2
        return np.concatenate([dh[:k], dh[len(dh) - (n - k):]])
    medio = dh[1:-1] if len(dh) > 2 else dh
    relleno = np.tile(medio, n // len(medio) + 1)[:n - len(dh)]
    k = len(dh) // 2
    return np.concatenate([dh[:k], relleno, dh[k:]])


def main():
    torch.set_num_threads(4)
    dev = torch.device("cpu")
    red = ex.juez.crear_red()
    red.load_state_dict(torch.load(ex.CARPETA / "juez_t06.pt", map_location=dev)["red"])
    red.eval()
    with np.load(ex.CARPETA / "pares.npz") as z:
        val = np.flatnonzero(z["grupo"] == "validacion")
        P, M = ex.por_trazo(z, "persona"), ex.por_trazo(z, "mano")
    pruebas = {"original": [], "A_tiempos_persona": [], "B_misma_duracion": [], "C_salida_persona": [], "D_todo_x1.17": []}
    humanos = []
    for i in val:
        h, m = P[i].astype(float), M[i].astype(float)
        humanos.append(h)
        dh, dm = np.diff(h[:, 2]), np.diff(m[:, 2])
        pruebas["original"].append(m)
        pruebas["A_tiempos_persona"].append(retiempo(m, alinear(dh, len(dm))))
        pruebas["B_misma_duracion"].append(retiempo(m, dm * (dh.sum() / max(dm.sum(), 1.0))))
        c = dm.copy()
        k = min(len(dh), len(dm)) // 2
        if k:
            c[len(dm) - k:] = dh[len(dh) - k:]
        pruebas["C_salida_persona"].append(retiempo(m, c))
        pruebas["D_todo_x1.17"].append(retiempo(m, np.maximum(np.round(dm * 1.17), 1.0)))

    def humanas(trazos):
        return int((ex.juez.predecir(red, [ex.juez.rasgos_entrada(a) for a in trazos], dev, tam=64) > .5).sum())

    res = {"n": len(val), "personas_llamadas_humanas": humanas(humanos),
           "mano_llamada_humana": {k: humanas(v) for k, v in pruebas.items()}}
    ex.escribir("diagnostico.json", res)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
