"""T08, intento 4: el MISMO examen de ../examen.py (juez desde cero, misma receta y semilla, mismas medidas y metas),
con los dibujos de esta carpeta (preparar.py: mano v8 c3 grabada con piso de 5 px, mismas personas que el intento 2).
Comandos (desde la raíz):
  python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento4/gpu_juez.csv
         -- python -I proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento4/examen.py entrenar [--continuar]
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento4/examen.py evaluar
"""
import argparse
import importlib.util
import os
import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("examen_n3", CARPETA.parent / "examen.py")
e3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e3)
e3.CARPETA = CARPETA
e3.RUTA = CARPETA / "dibujos.npz"

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["entrenar", "evaluar", "hojas"])
    ap.add_argument("--continuar", action="store_true")
    ap.add_argument("--minutos", type=float, default=4.3)
    a = ap.parse_args()
    if a.accion == "entrenar":
        e3.entrenar(a.continuar, a.minutos)
    else:
        e3.evaluar(solo_hojas=a.accion == "hojas")
    sys.stdout.flush()
    os._exit(0)
