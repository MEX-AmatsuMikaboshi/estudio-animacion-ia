"""Sólo las dos muestras de la izquierda se calculan con el catálogo original."""
import importlib.util
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops,ImageFont
BASE=Path(__file__).resolve().parent
CAT=BASE.parent/'catalogo_objetos'
ORIGEN=[CAT/i/'guion.json' for i in ['anaquel_metal','caja_carton']]
ANGULOS=[(25,17),(30,24)]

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

if __name__=='__main__':
    import cpu
    from pruebas import guardar
    for ruta,im in zip(ORIGEN,antes()):
        guardar(im,BASE/'proceso'/'catalogo'/(ruta.parent.name+'.png'))

TAM=(2200,1580)
def comparar():
    from tinta import dibujar
    import anaquel,carton
    hoja=Image.new("L",TAM,255)
    p=ImageDraw.Draw(hoja)
    def letra(x,y,t,n,f='segoeui',ancla='lm'):
        p.text((x,y),t,0,font=ImageFont.truetype(f+'.ttf',n),anchor=ancla)
    letra(65,78,'Anaquel y cartón',62,'georgia')
    letra(2135,83,'La bodega     /     Mismo giro y misma escala aparente en cada par',32,ancla='rm')
    p.line((64,145,2136,145),0,3)
    for x,n in [(64,'ANTES    /    Catálogo'),(1128,'DESPUÉS    /    Bodega')]:
        letra(x,205,n,32,'segoeuib')
    for j,imagenes in enumerate((list(antes()),[dibujar(obj,a,grosor=1.36)[0]
            for obj,a in zip([anaquel.estructura(),carton.modelo()],ANGULOS)])):
        for k,im in enumerate(imagenes):
            l,t,r,b=ImageChops.invert(im).point(lambda x:255 if x>40 else 0).getbbox()
            im=im.crop((l-6,t-6,r+6,b+6))
            alto=735 if not k else round(502*im.height/im.width)
            w=round(im.width*alto/im.height)
            centro=563+1065*j
            hoja.paste(im.resize((w,alto),Image.Resampling.LANCZOS),
                       (centro-w//2,(640 if not k else 1250)-alto//2))
    p.line((64,1484,2136,1484),0,2)
    letra(65,1530,'Giros de 25° y 30°',28)
    letra(2136,1530,'Mira los cuatro apoyos, el canto de las repisas y la esquina vencida.',28,ancla='rm')
    return hoja
