"""Sólo las muestras de la izquierda se calculan con el catálogo original."""
import importlib.util
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops,ImageFont
BASE=Path(__file__).resolve().parent
CAT=BASE.parent/'catalogo_objetos'
ORIGEN=[CAT/i/'guion.json' for i in ['silla_barrotes']]
ANGULOS=[(31,13)]

def antes():
    spec=importlib.util.spec_from_file_location('historico',CAT/'generar.py')
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.torch.set_num_threads(1)
    m.torch.set_num_interop_threads(1)
    m.v.LADO=1550
    for ruta,a in zip(ORIGEN,ANGULOS):
        v=m.Vistas(json.loads(ruta.read_text(encoding='utf8')))
        yield v.tomar(*a)[0].convert('L')


def comparar():
    from tinta import dibujar
    import silla
    hoja=Image.new("L",(2200,1580),255)
    p=ImageDraw.Draw(hoja)
    def texto(x,y,t,n,f='segoeui',ancla='lm'):
        p.text((x,y),t,0,font=ImageFont.truetype(f+'.ttf',n),anchor=ancla)
    texto(68,75,'La silla de tres barrotes',60,'georgia')
    texto(2132,83,'COMEDOR     /     Misma altura en el papel',30,ancla='rm')
    p.line((68,137,2132,137),0,3)
    for x,t in [(68,'ANTES     /     Catálogo'),(1150,'DESPUÉS     /     Comedor')]:
        texto(x,187,t,33,'segoeuib')
    for x,im in zip([550,1650],[next(antes()),dibujar(silla.modelo(),ANGULOS[0],grosor=1.22)[0]]):
        l,t,r,b=ImageChops.invert(im).point(lambda x:255 if x>40 else 0).getbbox()
        im=im.crop((l-5,t-5,r+5,b+5))
        w=round(1190*im.width/im.height)
        hoja.paste(im.resize((w,1190),Image.Resampling.LANCZOS),(x-w//2,248))
    p.line((68,1480,2132,1480),0,2)
    texto(68,1527,'Giro de 31° y elevación de 13°',28)
    texto(2132,1527,'Fíjate en el arco del respaldo, el asiento y la unión de las patas.',28,ancla='rm')
    return hoja
