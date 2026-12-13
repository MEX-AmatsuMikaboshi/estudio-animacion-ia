"""Copias de trabajo para juzgar tamaños y contactos. No retoca la entrega."""
from generar import Image, Path
from sys import argv
def guardar(im,p):
    with p.open('xb') as f:
        im.save(f,'PNG')
def lamina(d,nombres,salida):
    ancho=510
    h=Image.new('L',(ancho*3,ancho*len(nombres)),255)
    for j,n in enumerate(nombres):
        for i,p in enumerate(sorted((d/n).glob('*.png'))[:3]):
            im=Image.open(p)
            h.paste(im.resize((ancho,ancho),Image.Resampling.LANCZOS),(ancho*i,j*ancho))
    guardar(h,salida)
def recortes(d,nombres,salida):
    h=Image.new('L',(1440,480*((len(nombres)+1)//2)),255)
    for j,n in enumerate(nombres):
        nombre,x,y=n.split(',')
        x,y=int(x),int(y)
        im=Image.open(d/(nombre+'.png'))
        h.paste(im.crop((x,y,x+480,y+320)).resize((720,480),Image.Resampling.LANCZOS),(j%2*720,j//2*480))
    guardar(h,salida)
if __name__=='__main__':
    d=Path(argv[1])
    {'lamina':lamina,'recortes':recortes}[argv[2]](d,argv[4:],d/(argv[3]+'.png'))
