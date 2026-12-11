"""Intento 2 -> 3: ¿cuánto ruido de sorteo conviene? (validación del intento 2, CPU)

Dibuja las 480 guías de validación con la mano v2 a varias temperaturas (1 = como siempre; menos = la mano
sortea más cerca de lo más probable, con menos temblor de dirección) y mide:
  - el giro mediano entre pasos seguidos y la fracción de pasos cortos (rasgos del camino; ver donde_mira.py),
  - la naturalidad (trazo_naturalidad.py), el error de forma,
  - cuántos llama humanos el juez del intento 2 (ojo: ese juez solo vio la temperatura 1).
Comando: python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/temperatura.py
Salida: temperatura.json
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
import trazo_mano_v2 as mano2  # noqa: E402


def main():
    torch.set_num_threads(4)
    dev = torch.device("cpu")
    red = ex.juez.crear_red()
    red.load_state_dict(torch.load(CARPETA / "juez_t06.pt", map_location=dev)["red"])
    red.eval()
    ref = ex.naturalidad.Referencia(por_categoria=300, categorias=ex.mano.CATS)
    with np.load(CARPETA / "pares.npz") as z:
        val = np.flatnonzero(z["grupo"] == "validacion")
        P, G = ex.por_trazo(z, "persona"), ex.por_trazo(z, "guia")
        esc = z["escala"]
    P = [P[i].astype(float) for i in val]
    G = [G[i].astype(float) for i in val]
    m = mano2.ManoV2(dev=dev)

    def medir(trazos):
        p = ex.juez.predecir(red, [ex.juez.rasgos_entrada(a) for a in trazos], dev, tam=64)
        nat = ex.naturalidad.calificar([[a] for a in trazos], ref, "x")
        return dict(llamados_humanos=int((p > .5).sum()), naturalidad=nat["total"],
                    error_forma=round(float(np.mean([ex.error_forma(a, g) for a, g in zip(trazos, G)])), 4),
                    **dm.camino(trazos))

    res = {"n": len(val), "persona": medir(P)}
    for T in [1.0, 0.8, 0.65, 0.5]:
        gen = []
        for b in range(0, len(G), 120):
            gen += m.dibujar(G[b:b + 120], semilla=7300 + b, temperatura=T)
        rng = np.random.default_rng(7400)
        px = [ex.mano.a_pixeles(a, esc[i], rng) for a, i in zip(gen, val)]
        res[f"mano_v2_T{T}"] = medir(px)
        print(T, res[f"mano_v2_T{T}"], flush=True)
    ex.escribir("temperatura.json", res)
    print(json.dumps(res["persona"], ensure_ascii=False))


if __name__ == "__main__":
    main()
