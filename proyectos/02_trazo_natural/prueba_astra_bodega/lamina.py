"""Hoja de lectura y recortes de las imágenes ya dibujadas. python -B lamina.py"""
import cpu
from pathlib import Path
from PIL import Image, ImageChops
from pruebas import guardar
from generar import MODULOS,NOMBRES,BASE
def estudiar(carpeta):
    d=BASE/'proceso'/carpeta
    if not d.resolve().is_relative_to(BASE/'proceso'):
        raise ValueError(carpeta)
    d.mkdir(exist_ok=False,parents=True)
    res=Image.Resampling.LANCZOS
    hoja=Image.new('L',(480,560),255)
    for i in range(2):
        with Image.open(BASE/f'bodega_{i+1}.png') as im:
            hoja.paste(im.resize((480,270),res),(0,i*290))
    guardar(hoja,d/'lectura.png')
    panel=Image.new('L',(1800,2360),255)
    for j,mod in enumerate(MODULOS):
        for i,f in enumerate(NOMBRES):
            with Image.open(BASE/mod.__name__/f) as im:
                x,y,r,b=ImageChops.invert(im).getbbox()
                p=im.crop((x-6,y-6,r+6,b+6))
                p.thumbnail((566,436),res)
                panel.paste(p,(300+600*i-p.width//2,236+472*j-p.height//2))
    guardar(panel,d/'angulos.png')
    for path,nota,caja,factor in [
        ('bicicleta/01_frente','cadena',(397,932,1188,1487),1.35),
        ('bicicleta/02_costado','freno',(1080,70,1910,935),1),
        ('herramientas/01_frente','charola',(148,777,1840,1384),1),
        ('anaquel/03_arriba','correas',(355,40,1420,870),1),
        ('carton/01_frente','esquina',(928,759,1545,1633),1),
        ('escalera/02_costado','bisagra',(479,61,1268,996),1),
        ('bodega_1','apoyos',(371,511,1185,1025),1.55),
        ('bodega_2','cajas',(1210,19,1720,752),1.55)]:
        with Image.open(BASE/(path+'.png')) as im:
            p=im.crop(caja)
            guardar(p.resize(tuple(round(a*factor) for a in p.size),res),d/(nota+'.png'))

if __name__=='__main__':
    estudiar('cierre')
