"""Intento 3, paso 1: la mano v3 contra la v2 en las 480 guías de VALIDACIÓN del intento 2 (no en el examen).

Mide con el juez del intento 2 (entrenado contra la v2) y con rasgos del camino que no dependen de ningún juez
(giro entre pasos, pasitos cortos; ver donde_mira.py), más naturalidad y error de forma. CPU.
Comando: python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento3/comparar_v2.py
Salida: comparar_v2.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

CARPETA = Path(__file__).resolve().parent
EX2 = CARPETA.parent / "examen_intento2"
sys.path.insert(0, str(CARPETA))
import examen as ex  # noqa: E402
import donde_mira as dm  # noqa: E402
import trazo_mano_v3 as mano3  # noqa: E402


def main():
    torch.set_num_threads(4)
    dev = torch.device("cpu")
    red = ex.juez.crear_red()
    red.load_state_dict(torch.load(EX2 / "juez_t06.pt", map_location=dev)["red"])
    red.eval()
    ref = ex.naturalidad.Referencia(por_categoria=300, categorias=ex.mano.CATS)
    with np.load(EX2 / "pares.npz") as z:
        val = np.flatnonzero(z["grupo"] == "validacion")
        P, G, M = ex.por_trazo(z, "persona"), ex.por_trazo(z, "guia"), ex.por_trazo(z, "mano")
        esc = z["escala"]
    P = [P[i].astype(float) for i in val]
    M = [M[i].astype(float) for i in val]
    G = [G[i].astype(float) for i in val]
    m = mano3.ManoV3(dev=dev)
    gen = []
    for b in range(0, len(G), 120):
        gen += m.dibujar(G[b:b + 120], semilla=8300 + b)
    rng = np.random.default_rng(8400)
    v3 = [ex.mano.a_pixeles(a, esc[i], rng) for a, i in zip(gen, val)]

    def medir(trazos):
        p = ex.juez.predecir(red, [ex.juez.rasgos_entrada(a) for a in trazos], dev, tam=64)
        nat = ex.naturalidad.calificar([[a] for a in trazos], ref, "x")
        return dict(llamados_humanos_juez_intento2=int((p > .5).sum()), naturalidad=nat["total"],
                    error_forma=round(float(np.mean([ex.error_forma(a, g) for a, g in zip(trazos, G)])), 4),
                    puntos_max=int(max(len(a) for a in trazos)), **dm.camino(trazos))

    res = {"_como": "python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento3/comparar_v2.py",
           "_mano_v3_paso": int(m.ck["paso"]), "n": len(val),
           "persona": medir(P), "mano_v2": medir(M), "mano_v3": medir(v3)}
    ex.escribir("comparar_v2.json", res)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
