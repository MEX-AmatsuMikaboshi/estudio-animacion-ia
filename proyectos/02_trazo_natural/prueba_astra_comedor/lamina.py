"""Hojas de revisión. python -B lamina.py nombre (dentro de proceso)."""
import cpu,sys
from PIL import Image,ImageChops
from generar import BASE,MODULOS,NOMBRES,SALAS
from pruebas import guardar

def revisar(nombre):
    d=BASE/'proceso'/nombre
    if not d.resolve().is_relative_to(BASE/'proceso'):
        raise ValueError(nombre)
    d.mkdir(exist_ok=False,parents=True)
    res=Image.Resampling.LANCZOS
    hoja=Image.new('L',(480,560),255)
    for i,f in enumerate(SALAS):
        with Image.open(BASE/f) as im:
            hoja.paste(im.resize((480,270),res),(0,290*i))
    guardar(hoja,d/'lectura.png')
    for j,mod in enumerate(MODULOS):
        hoja=Image.new('L',(1440,480),255)
        for i,archivo in enumerate(NOMBRES):
            with Image.open(BASE/mod.__name__/archivo) as im:
                im.thumbnail((480,480),res)
                hoja.paste(im,(480*i+(480-im.width)//2,(480-im.height)//2))
        guardar(hoja,d/(mod.__name__+'.png'))
    for f,n,caja,esc in [
        ('mesa/01_frente','punta',(1260,395,1860,1030),1.5),
        ('silla/03_arriba','ensamble',(445,65,1388,945),1),
        ('vitrina/01_frente','loza',(338,250,1446,1235),1),
        ('jarra/03_arriba','pico',(225,70,1590,847),1),
        ('frutero/01_frente','fruta',(295,112,1540,1060),1),
        ('servicio/01_frente','cucharita',(332,267,1530,1384),1),
        ('comedor_1','sobremesa',(578,446,1276,685),2),
        ('comedor_1','cristales',(1173,62,1608,480),2),
        ('comedor_2','ruedo',(469,595,1230,938),1.6)]:
        with Image.open(BASE/(f+'.png')) as im:
            a=im.crop(caja)
            guardar(a.resize((round(esc*a.width),round(esc*a.height)),res),d/(n+'.png'))

if __name__=='__main__':
    revisar(sys.argv[1])
