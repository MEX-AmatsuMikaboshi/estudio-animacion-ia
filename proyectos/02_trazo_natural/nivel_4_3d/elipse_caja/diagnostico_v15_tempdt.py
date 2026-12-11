"""T15 intento 4 · DESARROLLO: el mismo diagnostico_v14.py, pero la mano sortea su reloj con otra temperatura
(temp_dt). Solo cambia el sorteo del INTERVALO de tiempo; la posición se sortea igual. [DECISIÓN DE DISEÑO]
Por qué: diagnostico_v15_tiempo_*.json muestra que el reloj está bien aprendido con los puntos verdaderos (mediana
5 ms), pero dibujando sola la mano se va a ~8 ms y pone la mitad de puntos.

Comando (desde esta carpeta):
  python -I ../../nivel_2_figuras/cpu.py diagnostico_v15_tempdt.py --mano mano_v15_c3.pt --temp-dt 0.7
Salida: diagnostico_v14_<mano>_tdt<temp>.json
"""
import argparse
import glob
import os
import runpy
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[3] / "herramientas"))
sys.path.insert(0, str(AQUI))
ap = argparse.ArgumentParser()
ap.add_argument("--mano", default="mano_v15_c3.pt")
ap.add_argument("--temp-dt", type=float, default=0.7)
A = ap.parse_args()

import trazo_mano_v12 as m12  # noqa: E402

_orig = m12.ManoV12.dibujar


def dibujar(self, guias, semilla=0, temperatura=1.0, max_factor=4.0, temp_dt=None):
    return _orig(self, guias, semilla, temperatura, max_factor, A.temp_dt if temp_dt is None else temp_dt)


m12.ManoV12.dibujar = dibujar
antes = {p: os.path.getmtime(p) for p in glob.glob(str(AQUI / "diagnostico_v14_*.json"))}
sys.argv = ["diagnostico_v14.py", "--mano", A.mano, "--clase", "v14"]
try:
    runpy.run_path(str(AQUI / "diagnostico_v14.py"), run_name="__main__")
except SystemExit:
    pass
finally:
    for p in glob.glob(str(AQUI / "diagnostico_v14_*.json")):
        if "_tdt" not in p and os.path.getmtime(p) != antes.get(p):
            os.replace(p, p[:-5] + f"_tdt{A.temp_dt}.json")
            print("guardado", os.path.basename(p)[:-5] + f"_tdt{A.temp_dt}.json", flush=True)
