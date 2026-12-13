import os
import sys
from pathlib import Path
import argparse
from datetime import datetime
import json

os.environ['CUDA_VISIBLE_DEVICES']='-1'
for nombre in ('OMP','MKL','OPENBLAS','NUMEXPR','NUMBA','BLIS'):
    os.environ[nombre+'_NUM_THREADS']='1'
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))

def un_procesador():
    """Limitar este proceso, sin cambiar la configuración del equipo."""
    if os.name=='nt':
        import ctypes as ct
        lib=ct.WinDLL('kernel32',use_last_error=True)
        lib.GetCurrentProcess.restype=ct.c_void_p
        proc=ct.c_void_p(lib.GetCurrentProcess())
        disponibles,total=ct.c_size_t(),ct.c_size_t()
        if not lib.GetProcessAffinityMask(proc,ct.byref(disponibles),ct.byref(total)):
            raise ct.WinError(ct.get_last_error())
        mascara=disponibles.value & -disponibles.value
        if not lib.SetProcessAffinityMask(proc,ct.c_size_t(mascara)):
            raise ct.WinError(ct.get_last_error())
        if not lib.GetProcessAffinityMask(proc,ct.byref(disponibles),ct.byref(total)) or disponibles.value!=mascara:
            raise RuntimeError('No se pudo limitar el proceso a un procesador lógico.')
    elif hasattr(os,'sched_setaffinity'):
        os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})

un_procesador()
