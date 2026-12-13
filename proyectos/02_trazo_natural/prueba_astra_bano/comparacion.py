"""Sólo para el antes se llama al código histórico del lavabo en memoria."""
import os
import json
import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops, ImageFont

AQUI=Path(__file__).resolve().parent
ORIGEN=AQUI.parent/'catalogo_objetos'
ANGULOS=[(8,13),(-34,10),(-4,53)]
def antes():
    spec=importlib.util.spec_from_file_location('modelo_anterior',ORIGEN/'generar.py')
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    os.environ['CUDA_VISIBLE_DEVICES']='-1'
    mod.torch.set_num_threads(1)
    mod.torch.set_num_interop_threads(1)
    mod.v.LADO=1950
    guion=json.loads((ORIGEN/'lavabo'/'guion.json').read_text(encoding='utf8'))
    v=mod.Vistas(guion)
    for a in ANGULOS:
        yield v.tomar(*a)[0].convert('L')

def tinta(im):
    return ImageChops.invert(im).point(lambda x:255 if x>36 else 0).getbbox()

def comparar(viejos,nuevos):
    hoja=Image.new('L',(2540,1780),255)
    lapiz=ImageDraw.Draw(hoja)
    def titulo(x,y,t,f='segoeui',s=30,anchor='lm'):
        lapiz.text((x,y),t,font=ImageFont.truetype(f+'.ttf',s),fill=0,anchor=anchor)
    titulo(63,76,'Lavabo','georgia',65)
    titulo(2476,84,'La taza y la llave    /    Mismo giro y ancho aparente por columna','segoeui',32,'rm')
    lapiz.line((65,149,2475,149),0,3)
    for j,(r,txt) in enumerate([(viejos,'ANTES    /    Catálogo'),(nuevos,'DESPUÉS    /    Baño')]):
        y=217+809*j
        titulo(65,y,txt,'segoeuib',32)
        for i,(im,(a,b)) in enumerate(zip(r,ANGULOS,strict=True)):
            x=453+i*817
            l,t,h,k=tinta(im)
            img=im.crop((l-6,t-6,h+6,k+6))
            alto=round(img.height*664/img.width)
            if alto>685:
                raise ValueError('El dibujo se sale de la hoja')
            hoja.paste(img.resize((664,alto),Image.Resampling.LANCZOS),(x-332,y+358-alto//2))
            if j==0:
                titulo(x,929,f'Giro {a}°    /    Elevación {b}°','segoeui',29,'mm')
    lapiz.line((65,971,2475,971),0,2)
    return hoja
