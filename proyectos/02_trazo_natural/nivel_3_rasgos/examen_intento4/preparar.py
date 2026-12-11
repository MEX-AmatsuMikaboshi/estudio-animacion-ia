"""T08, intento 4: el MISMO examen del intento 2 (mano v8 c3 SIN suavizar, mismas personas, modelos, semillas y guías),
con UN solo cambio: los puntos de la mano se "graban" como parece hacerlo Quick, Draw!: un punto nuevo solo cuando la
punta ya avanzó al menos 5 px (del dibujo original) desde el último punto grabado; el primero y el último siempre se
guardan y el tiempo de cada punto guardado no cambia.
Por qué [MEDIDO en ../examen_intento3/distancia_minima.py]: en las personas, los pasos de 1 a 4 px son el 1,0 % de
todos (de 0 a 1 px: 0,9 %, casi todos el punto quieto del final); en la mano, el 30 %. Es una huella del aparato que
grabó, no de la mano: se copia el aparato [DECISIÓN DE DISEÑO]. Sin reentrenar, el juez del examen 2 ya baja de 74 % a
66 % con este cambio; aquí se reentrena desde cero, que es lo que cuenta.
Comando (desde la raíz; en el procesador):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento4/preparar.py
Salida: dibujos.npz, hoja_mano.png, hoja_humanos.png en esta carpeta.
"""
import importlib.util
import os
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("preparar_n3_i2", CARPETA.parent / "examen_intento2" / "preparar.py")
p2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p2)
p2.CARPETA = CARPETA
PISO_PX = 5.0


def grabar(a, escala, d=PISO_PX):
    a = np.asarray(a, float)
    if len(a) < 3:
        return a
    p = a[:, :2] * escala
    keep, ult = [0], p[0]
    for i in range(1, len(a) - 1):
        if np.hypot(*(p[i] - ult)) >= d:
            keep.append(i)
            ult = p[i]
    keep.append(len(a) - 1)
    return a[keep]


_original = p2.hf.a_pixeles


def a_pixeles_grabado(trazos, escala, rng):
    return _original([grabar(a, escala) for a in trazos], escala, rng)


p2.hf.a_pixeles = a_pixeles_grabado

if __name__ == "__main__":
    p2.main()
    sys.stdout.flush()
    os._exit(0)
