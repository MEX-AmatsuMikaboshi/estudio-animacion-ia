"""Intento 4: hoja a ciegas de VALIDACIÓN (no del examen): 12 trazos de personas y 12 de la mano v4, mezclados.
Sirve para que el ojo (Claude o el usuario) diga si ya no se distinguen ANTES de abrir el examen.
Comando: python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento4/hoja_validacion.py
Salida: hoja_validacion_a_ciegas.png, hoja_validacion_rotulada.png y hoja_validacion_clave.json (no mirar antes).
"""
import sys
from pathlib import Path

import numpy as np
import torch

CARPETA = Path(__file__).resolve().parent
EX2 = CARPETA.parent / "examen_intento2"
sys.path.insert(0, str(CARPETA))
import examen as ex  # noqa: E402
import trazo_mano_v4 as mano4  # noqa: E402


def main():
    with np.load(EX2 / "pares.npz") as z:
        val = np.flatnonzero(z["grupo"] == "validacion")
        P, G = ex.por_trazo(z, "persona"), ex.por_trazo(z, "guia")
        cat, esc = z["categoria"], z["escala"]
    rng = np.random.default_rng(9501)
    sel = np.concatenate([rng.choice(val[cat[val] == c], 6, replace=False) for c in ex.mano.CATS])
    m = mano4.ManoV4(dev=torch.device("cpu"))
    gen = m.dibujar([G[i].astype(float) for i in sel], semilla=9502)
    celdas = []
    for n, i in enumerate(sel):
        if n % 6 < 3:
            celdas.append((P[i].astype(float), "persona", str(cat[i])))
        else:
            celdas.append((ex.mano.a_pixeles(gen[n], esc[i], rng), "mano_v4", str(cat[i])))
    orden = rng.permutation(len(celdas))
    celdas = [celdas[k] for k in orden]
    pares = [(None, a) for a, _, _ in celdas]
    ex.mano.hoja_guias(pares, CARPETA / "hoja_validacion_a_ciegas.png", 6,
                       titulo="Validación, a ciegas: 12 de personas y 12 de la mano v4. ¿Cuáles son de la mano?",
                       rotulos=[str(n + 1) for n in range(len(celdas))])
    ex.mano.hoja_guias(pares, CARPETA / "hoja_validacion_rotulada.png", 6, titulo="Validación, con rótulos",
                       rotulos=[f"{n + 1} {o}" for n, (_, o, _) in enumerate(celdas)])
    ex.escribir("hoja_validacion_clave.json", {n + 1: dict(origen=o, categoria=c) for n, (_, o, c) in enumerate(celdas)})
    print("listo")


if __name__ == "__main__":
    main()
