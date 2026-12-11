"""Corre otro script de esta carpeta SOLO en el procesador (esconde la gráfica a PyTorch), para no calentar la GPU.
Uso (desde la raíz): python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py <script.py> [args]
"""
import os
import runpy
import sys

os.environ["CUDA_VISIBLE_DEVICES"] = ""
script = os.path.abspath(sys.argv[1])
sys.argv = [script] + sys.argv[2:]
sys.path.insert(0, os.path.dirname(script))
import torch  # noqa: E402

torch.set_num_threads(6)
runpy.run_path(script, run_name="__main__")
