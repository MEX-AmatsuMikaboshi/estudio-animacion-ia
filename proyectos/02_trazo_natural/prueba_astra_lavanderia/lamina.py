"""Ayuda para comparar los giros. Lee vistas ya dibujadas y conserva las láminas previas."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from generar import BASE, NOMBRES, MODULOS, guardar
from PIL import Image, ImageDraw, ImageFont

def lamina(fuente):
    hoja=Image.new('L',(1890,2540),255)
    d=ImageDraw.Draw(hoja)
    def letra(x,y,s,n,f='segoeui',ancla='lm'):
        d.text((x,y),s,0,font=ImageFont.truetype(f+'.ttf',n),anchor=ancla)
    letra(60,73,'Lavandería',65,'georgia')
    letra(1830,79,'Seis piezas    /    Tres ángulos',33,ancla='rm')
    d.line((60,137,1830,137),0,3)
    for fila,mod in enumerate(MODULOS):
        y=155+fila*396
        letra(60,y+178,mod.__name__.capitalize(),37,'georgia')
        for j,n in enumerate(NOMBRES):
            with Image.open(fuente/mod.__name__/n) as im:
                im.thumbnail((505,377),Image.Resampling.LANCZOS)
                hoja.paste(im,(305+510*j+(505-im.width)//2,y+(377-im.height)//2))
        if fila<5:
            d.line((60,y+383,1830,y+383),0,1)
    return hoja
if __name__=='__main__':
    from datetime import datetime
    nombre='angulos_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.png'
    guardar(lamina(BASE),BASE/'proceso'/nombre)
