"""T08, intento 3: el MISMO examen del intento 2 (mano v8 c3, mismas personas, modelos, semillas y guías), con UN solo
cambio: antes de pasar cada trazo de la mano a la cuadrícula de píxeles se le suaviza la posición con el filtro
[1,2,1]/4 aplicado 2 veces (en píxeles; el primer y el último punto no se mueven; los tiempos no cambian).
Por qué [MEDIDO en giro.py]: la mano cambia de dirección entre pasos mucho más que la persona (giro 0,169 contra 0,123
rad), porque cada paso sale con su propio azar; al suavizar, el juez del examen 2 baja de 74 % a ~60 %.
El filtro es una regla [DECISIÓN DE DISEÑO], no algo aprendido: si funciona, la mano v9 debe aprenderlo.
Comando (desde la raíz; en el procesador):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento3/preparar.py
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
K_SUAVE = 2


def suavizar(a, escala, k=K_SUAVE):
    a = np.asarray(a, float).copy()
    if len(a) < 3:
        return a
    p = a[:, :2] * escala
    for _ in range(k):
        q = p.copy()
        q[1:-1] = 0.25 * p[:-2] + 0.5 * p[1:-1] + 0.25 * p[2:]
        p = q
    a[:, :2] = p / escala
    return a


_original = p2.hf.a_pixeles


def a_pixeles_suave(trazos, escala, rng):
    return _original([suavizar(a, escala) for a in trazos], escala, rng)


p2.hf.a_pixeles = a_pixeles_suave

if __name__ == "__main__":
    p2.main()
    sys.stdout.flush()
    os._exit(0)
