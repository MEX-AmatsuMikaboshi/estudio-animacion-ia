"""Mismo papel y pluma. Leer únicamente las medidas del catálogo."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops,ImageFont
from taller import *
from tinta import dibujar
import puerta

CAT=Path(__file__).resolve().parent.parent/'catalogo_objetos'
ORIGEN=[CAT/n/'guion.json' for n in ('puerta','mesa_terraza','bote_basura')]

def anterior():
    # Geometría según construir_puerta en catalogo_objetos/ensambles.py.
    p=json.loads(ORIGEN[0].read_text(encoding='utf8'))['parametros']
    w,h,g,b,d,t,s,y,a,r,ang=(p[n] for n in
        'ancho_hoja alto_hoja grosor_hoja ancho_marco fondo_marco holgura holgura_piso altura_pomo entrada_pomo radio_pomo apertura_grados'.split())
    o=Dibujo()
    hoja=Dibujo()
    for i in (-1,1):
        o.caja((i*(w/2+t+b/2),(h+s+t)/2,0),(b,h+s+t,d),.3)
    o.caja((0,h+s+t+b/2,0),(w+2*t+2*b,b,d),.3)
    hoja.caja((w/2,s+h/2,-g/2),(w,h,g),.3)
    for signo in [-1,1]:
        perfil=[(0,-.05),(.93,-.05),(.93,.16),(.42,.16),(.42,.65),(.82,.78),(1,1.13),(.84,1.55),(.46,1.76),(0,1.82)]
        pieza(hoja,(w-a,y,0 if signo==1 else -g),Z*signo,[(r*u,r*v) for v,u in perfil],2.36,n=24)
    o.juntar(hoja,(-w/2,0,g/2),-ang)
    return o

def comparar():
    hoja=Image.new('L',(2200,1580),255)
    p=ImageDraw.Draw(hoja)
    def texto(x,y,t,n,f='segoeui',ancla='lm'):
        p.text((x,y),t,0,font=ImageFont.truetype(f+'.ttf',n),anchor=ancla)
    texto(68,75,'La puerta de la casa',60,'georgia')
    texto(2132,83,'ENTRADA     /     Giro de 7° y elevación de 7°',30,ancla='rm')
    p.line((68,137,2132,137),0,3)
    texto(68,191,'ANTES     /     Interior, catálogo',34,'segoeuib')
    texto(1150,191,'DESPUÉS     /     Exterior, patio',34,'segoeuib')
    for x,obj in [(550,anterior()),(1650,puerta.modelo())]:
        im=dibujar(obj,puerta.VISTAS[0],**puerta.PAPEL)[0]
        l,t,r,b=ImageChops.invert(im).point(lambda x:255 if x>40 else 0).getbbox()
        im=im.crop((l-5,t-5,r+5,b+5))
        w=round(1190*im.width/im.height)
        hoja.paste(im.resize((w,1190),Image.Resampling.LANCZOS),(x-w//2,248))
    p.line((68,1480,2132,1480),0,2)
    texto(68,1526,'Ambos modelos dibujados con la misma pluma y ajustados a la misma altura en el papel.',30)
    return hoja
