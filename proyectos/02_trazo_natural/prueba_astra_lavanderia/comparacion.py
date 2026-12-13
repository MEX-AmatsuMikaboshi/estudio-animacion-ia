"""La imagen anterior es la vista publicada por el propio catálogo local."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops
from tinta import dibujar
from lavadora import modelo
ORIGEN=Path(__file__).resolve().parent.parent/'catalogo_objetos'/'lavadora_frontal'/'vista_previa.png'

def comparar():
    vieja=Image.open(ORIGEN).convert('L')
    nueva=dibujar(modelo(False),(24,18),grosor=1.76)[0]
    hoja=Image.new('L',(1860,1250),255)
    d=ImageDraw.Draw(hoja)
    def letra(x,y,s,n,f='segoeui',anchor='lm'):
        d.text((x,y),s,0,font=ImageFont.truetype(f+'.ttf',n),anchor=anchor)
    letra(65,80,'Lavadora de carga frontal',59,'georgia')
    letra(1792,86,'La misma casa    /    Lavandería',29,anchor='rm')
    d.line((65,152,1795,152),0,3)
    for i,(im,n,t) in enumerate([(vieja,'ANTES','Catálogo'),(nueva,'DESPUÉS','Modelo nuevo')]):
        x=69+i*910
        letra(x,216,n,30,'segoeuib')
        letra(x+805,216,t,30,anchor='rm')
        caja=ImageChops.invert(im).point(lambda v:255 if v>42 else 0).getbbox()
        rec=im.crop((caja[0]-3,caja[1]-3,caja[2]+3,caja[3]+3))
        ancho=round(rec.width*839/rec.height)
        assert ancho<825
        hoja.paste(rec.resize((ancho,839),Image.Resampling.LANCZOS),(x+402-ancho//2,279))
    d.line((65,1143,1795,1143),0,2)
    letra(65,1190,'Vista previa original ampliada',27)
    letra(1795,1190,'Mira el canto de la tapa, la perilla y el hueco de la puerta.',27,anchor='rm')
    return hoja
