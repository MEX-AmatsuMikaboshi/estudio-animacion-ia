"""Intento 2 -> 3: ¿la mano aprendió como "temblor" el ruido de medio píxel que se le puso a sus datos?

En trazo_mano.py (preparar), cada punto humano de entrenamiento se movió al azar ±0,5 píxel (para que la red
no viera escalones). Si eso le enseñó un temblor falso, entonces trazos HUMANOS con ese mismo ruido, pasados
otra vez a píxeles (como la salida de la mano), deberían parecerse a la mano en los rasgos del camino.
Comando: python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/hipotesis_ruido.py   (CPU)
Salida: hipotesis_ruido.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA))
import examen as ex  # noqa: E402
import donde_mira as dm  # noqa: E402


def main():
    torch.set_num_threads(4)
    dev = torch.device("cpu")
    red = ex.juez.crear_red()
    red.load_state_dict(torch.load(CARPETA / "juez_t06.pt", map_location=dev)["red"])
    red.eval()
    with np.load(CARPETA / "pares.npz") as z:
        val = np.flatnonzero(z["grupo"] == "validacion")
        P, M = ex.por_trazo(z, "persona"), ex.por_trazo(z, "mano")
        esc = z["escala"]
    rng = np.random.default_rng(7500)
    humanos = [P[i].astype(float) for i in val]
    ruidosos = []
    for a, i in zip(humanos, val):
        b = a.copy()
        b[1:, :2] += rng.uniform(-0.5, 0.5, (len(a) - 1, 2)) / esc[i]
        ruidosos.append(ex.mano.a_pixeles(b, esc[i], rng))

    def medir(trazos):
        p = ex.juez.predecir(red, [ex.juez.rasgos_entrada(a) for a in trazos], dev, tam=64)
        return dict(llamados_humanos=int((p > .5).sum()), **dm.camino(trazos))

    res = {"n": len(val), "persona": medir(humanos), "persona_con_ruido_medio_pixel_y_pixeles": medir(ruidosos),
           "mano_v2": medir([M[i] for i in val])}
    ex.escribir("hipotesis_ruido.json", res)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
