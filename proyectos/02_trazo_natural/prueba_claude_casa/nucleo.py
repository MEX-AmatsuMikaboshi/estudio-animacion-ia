"""Fija este proceso a un solo procesador lógico (el que se pida), sin tocar el equipo.
La máquina tiene 4; el encargo permite usar hasta la mitad."""
import os

def fijar(cual=0):
    if os.name=='nt':
        import ctypes as ct
        lib=ct.WinDLL('kernel32',use_last_error=True)
        lib.GetCurrentProcess.restype=ct.c_void_p
        proc=ct.c_void_p(lib.GetCurrentProcess())
        disp,total=ct.c_size_t(),ct.c_size_t()
        if not lib.GetProcessAffinityMask(proc,ct.byref(disp),ct.byref(total)):
            raise ct.WinError(ct.get_last_error())
        bits=[i for i in range(64) if disp.value>>i&1]
        mascara=1<<bits[cual%len(bits)]
        if not lib.SetProcessAffinityMask(proc,ct.c_size_t(mascara)):
            raise ct.WinError(ct.get_last_error())
    elif hasattr(os,'sched_setaffinity'):
        cpus=sorted(os.sched_getaffinity(0))
        os.sched_setaffinity(0,{cpus[cual%len(cpus)]})
