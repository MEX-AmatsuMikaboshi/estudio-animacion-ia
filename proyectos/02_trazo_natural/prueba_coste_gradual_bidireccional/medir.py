"""Examina el mismo coste gradual con más posiciones sobre el recorrido original."""

import importlib.util
from functools import partial
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
CONTROL = CARPETA.parent / "prueba_coste_gradual"

spec = importlib.util.spec_from_file_location("coste_gradual", CONTROL / "medir.py")
gradual = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gradual)


def ampliar_candidatos(original, intervalos, escala, *, divisiones=8):
    if divisiones not in (8, 16, 32):
        raise ValueError("Las divisiones por lado deben ser 8, 16 o 32.")
    tiempos = original[:, 2]
    longitudes = np.linalg.norm(np.diff(original[:, :2], axis=0), axis=1) * escala
    recorrido = np.r_[0, np.cumsum(longitudes)]
    mezcla = intervalos[:, 1]
    centros = np.interp(mezcla, tiempos, recorrido)
    saltos = gradual.TOPE * np.r_[np.arange(-8, 0), np.arange(1, 9)] / 8
    # Las posiciones nuevas quedan entre las anteriores, que conservan sus índices.
    for malla in (16, 32):
        if malla > divisiones:
            break
        intermedios = gradual.TOPE * np.arange(1 - malla, malla, 2) / malla
        saltos = np.r_[saltos, intermedios]
    inicio, fin = centros[[0, -1]]
    objetivos = np.clip(centros[:, None] + saltos, inicio, fin)

    # Invierte la longitud usando solo los segmentos que realmente se mueven.
    segmentos = np.flatnonzero(longitudes > 0)
    indices = np.searchsorted(recorrido[segmentos + 1], objetivos, side="left")
    segmentos = segmentos[np.minimum(indices, len(segmentos) - 1)]
    fraccion = (objetivos - recorrido[segmentos]) / longitudes[segmentos]
    nuevos = tiempos[segmentos] + fraccion * (tiempos[segmentos + 1] - tiempos[segmentos])

    limite_inferior = intervalos.min(axis=1)[:, None]
    limite_superior = intervalos.max(axis=1)[:, None]
    fuera = (nuevos < limite_inferior) | (nuevos > limite_superior)
    nuevos = np.where(fuera, nuevos, mezcla[:, None])
    nuevos[[0, -1]] = mezcla[[0, -1], None]
    return nuevos


if __name__ == "__main__":
    gradual.main(
        carpeta=CARPETA,
        ajustar_trazo=partial(gradual.ajustar, ampliar_candidatos=ampliar_candidatos),
        rotulo="Opciones a los dos lados",
        semilla=75689,
        rutas_excluidas=(CONTROL / "clave.json",),
    )
