"""Guarda dibujos y ampliaciones en pasadas nuevas. Ejecutar con python -B pruebas.py estudio mesa silla"""
import cpu
from pathlib import Path
import sys, importlib,shutil
from PIL import Image,ImageChops
from tinta import dibujar

def guardar(im,p):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:
        im.save(f,format='PNG')

def detalle(ruta,n,caja,factor=2):
    with Image.open(ruta) as im:
        det=im.crop(caja)
        guardar(det.resize((det.width*factor,det.height*factor),Image.Resampling.LANCZOS),ruta.parent/(n+'.png'))

if __name__=='__main__':
    base=Path(__file__).resolve().parent
    d=base/'proceso'/sys.argv[1]
    assert d.resolve().is_relative_to(base)
    for nombre in sys.argv[2:]:
        mod=importlib.import_module(nombre)
        dd=d/nombre
        dd.mkdir(parents=True,exist_ok=False)
        shutil.copyfile(mod.__file__,dd/(nombre+'.py'))
        obj=mod.modelo()
        for i,a in enumerate(mod.VISTAS):
            im,_=dibujar(obj,a,**getattr(mod,'PAPEL',{}))
            guardar(im,dd/f'{i+1}.png')
            print(nombre,i+1,flush=True)
