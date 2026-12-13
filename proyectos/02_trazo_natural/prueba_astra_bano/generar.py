"""Desde la raíz del estudio en PowerShell

python -I -B proyectos/02_trazo_natural/prueba_astra_bano/generar.py

La repetición sale a una carpeta nueva. Con --comprobar se examina la entrega.
"""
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
from PIL import Image
from tinta import dibujar
from escena import VISTAS, muebles, montar, toma
from lavabo import lavabo
from comparacion import ORIGEN, ANGULOS, comparar, antes
from control import NOMBRES, PAR, TAM, exigir, firma, medir, sello, verificar

BASE=Path(__file__).resolve().parent

def guardar(im,p):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:
        im.save(f,format='PNG')

def producir(d):
    d=d.resolve()
    exigir(d.is_relative_to(BASE),'destino dentro de esta prueba')
    exigir(not any((d/f).exists() for f in [*TAM,'camaras.json']),'destino sin dibujos previos')
    m=muebles()
    esc=montar(m)
    reg=dict(cuarto=[],medidas=medir(m,esc),comparacion=ANGULOS,
             catalogo=sello(ORIGEN/'lavabo'/'guion.json'))
    for i in (0,1):
        im,info=toma(esc,i)
        reg['cuarto'].append(dict(info,montaje=[firma(o) for o in esc]))
        guardar(im,d/f'bano_{i+1}.png')
        print('Cuarto',i+1,flush=True)
    for n,angulos in VISTAS.items():
        reg[n]=[]
        for nombre,a in zip(NOMBRES,angulos,strict=True):
            im,info=dibujar(m[n],a)
            guardar(im,d/n/nombre)
            reg[n].append(dict(info,modelo=firma(m[n])))
        print('Tres vistas de',n,flush=True)
    parte=lavabo(completo=False)
    exigir(all((v==u).all() for (v,_,_),(u,_,_) in zip(parte.formas,m['lavabo'].formas)),
           'la taza y la mezcladora corresponden al lavabo del cuarto')
    nuevos=[dibujar(parte,a,grosor=1.25)[0] for a in ANGULOS]
    # El código antiguo sólo se carga para la fila del catálogo.
    guardar(comparar(list(antes()),nuevos),d/PAR)
    reg['sha256']={f:sello(d/f) for f in TAM}
    with (d/'camaras.json').open('x',encoding='utf8') as f:
        json.dump(reg,f,ensure_ascii=False,indent=2)
    verificar(d)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comprobar',action='store_true',help='Verifica los PNG entregados sin regenerar')
    if parser.parse_args().comprobar:
        verificar(BASE)
    else:
        destino=BASE/datetime.now().strftime('repeticion_%Y%m%d_%H%M%S_%f')
        destino.mkdir()
        print(destino.name,flush=True)
        producir(destino)
        if (BASE/'camaras.json').exists():
            cambios=[f for f in [*TAM,'camaras.json'] if sello(BASE/f)!=sello(destino/f)]
            exigir(not cambios,'diferencias con la entrega '+str(cambios))
            print('APROBADA · 15 de 15 PNG y camaras.json idénticos byte por byte.')
