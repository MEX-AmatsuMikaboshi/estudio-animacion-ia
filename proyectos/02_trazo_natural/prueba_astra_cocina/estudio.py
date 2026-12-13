"""Pruebas de taller. python -B estudio.py primera licuadora"""
import cpu
import importlib,sys,shutil
from pathlib import Path
from PIL import Image
from tinta import dibujar
BASE=Path(__file__).resolve().parent

def guardar(im,p):
    p.parent.mkdir(exist_ok=True,parents=True)
    with p.open("xb") as f:
        im.save(f,format='PNG')

def mosaico(ims,k,ancho=480):
    h=round(ims[0].height*ancho/ims[0].width)
    papel=Image.new('L',(k*ancho,h*((len(ims)+k-1)//k)),255)
    for i,im in enumerate(ims):
        papel.paste(im.resize((ancho,h),Image.Resampling.LANCZOS),(i%k*ancho,i//k*h))
    return papel

def prueba(ronda,nombre):
    d=BASE/'proceso'/ronda/nombre
    if not d.resolve().is_relative_to(BASE/'proceso'): raise ValueError(d)
    d.mkdir(parents=True,exist_ok=False)
    m=importlib.import_module(nombre)
    for a in (nombre,"tinta","utiles"):
        shutil.copyfile(BASE/(a+'.py'),d/(a+'.py'))
    if nombre=='escena':
        shutil.copyfile(BASE/"desayuno.py",d/"desayuno.py")
        o=m.montar()
        ims=[dibujar(o,tam=(1920,1080),**c)[0] for c in m.CAMARAS]
    else:
        o=m.modelo()
        ims=[dibujar(o,a,**m.PAPEL)[0] for a in m.VISTAS]
    for i,im in enumerate(ims,1):
        guardar(im,d/f'{i}.png')
    guardar(mosaico(ims,len(ims)),d/'chicos.png')
    print(d,flush=True)
if __name__=='__main__':
    for nombre in sys.argv[2:]:
        prueba(sys.argv[1],nombre)
