"""trazo_mano_v14.py — LA MANO v14 "al ritmo de la tableta" (T15, intento 3).

Por qué, en sencillo:
  - En el intento 2 de T15 el juez distinguía a la mano v13 en el 85 % de los trazos. Una pista grande
    (diagnostico_tableta.json, [MEDIDO]): la tableta de los diseñadores guarda una mediana de 42 puntos por trazo,
    con pasos de ~0,4 % del trazo y el 44 % de los puntos con la hora repetida; la mano v13 da 16 puntos con pasos de
    3,4 %. "Grabar" la mano como tableta rellenando en línea recta lo empeoró (69 % de pasos sin giro contra 25 % del
    diseñador): el temblor fino entre puntos tiene que salir de la mano misma.
  - Causa en los datos: la v13 aprendió de trazos pasados por trazo_medidas.limpiar(), que BORRA los puntos con la
    hora repetida (casi la mitad). Así la mano nunca vio los pasitos de la tableta.
  - La v14 es la MISMA red y sigue aprendiendo desde nivel_4_3d/elipse_caja/mano_v13_c2.pt (no lo toca), con los
    MISMOS trazos de la referencia (Professional1–3, student1–5) pero SIN borrar los puntos de hora repetida: solo se
    quitan los que van hacia atrás en el tiempo y los repetidos en el mismo lugar y la misma hora.
    El intervalo de esos puntos queda en 1 ms (la red ya pone 1 ms como mínimo; el juez también). [DECISIÓN DE DISEÑO]
  - Las personas del control (Professional4–6, student6–9) NUNCA se usan para entrenar.

Comandos (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py herramientas/trazo_mano_v14.py preparar
  python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/cpu_entreno_v14.csv
         -- python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py herramientas/trazo_mano_v14.py entrenar --minutos 4.3
Archivos: proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/datos_mano_v14.npz y mano_v14.pt.
Uso: from trazo_mano_v14 import ManoV14; mano = ManoV14(ruta=...); trazos = mano.dibujar(guias, semilla=0)

Datos: Gryaditskaya et al., "OpenSketch", ACM ToG (SIGGRAPH Asia) 2019, https://repo-sam.inria.fr/d3/OpenSketch/ .
Licencia [SIN VERIFICAR]: solo medir y entrenar dentro del estudio.
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import trazo_mano_v13 as m13  # noqa: E402
import trazo_mano_v8 as m8  # noqa: E402
import trazo_medidas as tm  # noqa: E402

DATOS14 = os.path.join(m13.DIR13, "datos_mano_v14.npz")
PT14 = os.path.join(m13.DIR13, "mano_v14.pt")
PT13_BUENA = os.path.join(m13.DIR13, "mano_v13_c2.pt")


def limpiar_tableta(a):
    """Como trazo_medidas.limpiar, pero CONSERVA los puntos de hora repetida si se movieron."""
    a = np.asarray(a, float)
    keep = [0]
    for i in range(1, len(a)):
        b = a[keep[-1]]
        if a[i, 2] < b[2]:
            continue
        if a[i, 2] == b[2] and a[i, 0] == b[0] and a[i, 1] == b[1]:
            continue
        keep.append(i)
    return a[keep]


def _poner_rutas():
    m13.DATOS13 = DATOS14
    m13.PT13 = PT14


def preparar():
    _poner_rutas()
    original = tm.limpiar
    tm.limpiar = limpiar_tableta
    try:
        m13.preparar()
    finally:
        tm.limpiar = original


def entrenar(minutos=4.3):
    _poner_rutas()
    if not os.path.exists(PT14):
        import torch
        shutil.copyfile(PT13_BUENA, PT14)
        ck = torch.load(PT14, map_location="cpu")
        ck["inicio_v14"] = ck["paso"]
        torch.save(ck, PT14)
        print(f"mano_v14.pt creada desde mano_v13_c2.pt (paso {ck['paso']}); trazos al ritmo de la tableta", flush=True)
    m13.entrenar(minutos, continuar=True)


class ManoV14(m13.ManoV13):
    def __init__(self, ruta=PT14, **kw):
        viejo = m8.DATOS8
        m8.DATOS8 = DATOS14
        try:
            m13._mano_v12().__init__(self, ruta=ruta, **kw)
        finally:
            m8.DATOS8 = viejo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["preparar", "entrenar"])
    ap.add_argument("--minutos", type=float, default=4.3)
    a = ap.parse_args()
    if a.accion == "preparar":
        preparar()
    else:
        entrenar(a.minutos)
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
