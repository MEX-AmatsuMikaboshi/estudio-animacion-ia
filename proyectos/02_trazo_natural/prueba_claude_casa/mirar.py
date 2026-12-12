"""Recorte ampliado para revisar a mano.

  python -I proyectos/02_trazo_natural/prueba_claude_casa/mirar.py ENTRADA SALIDA x0 y0 x1 y1 [escala]
"""
import sys
from PIL import Image

if __name__=='__main__':
    ent,sal=sys.argv[1],sys.argv[2]
    x0,y0,x1,y1=map(int,sys.argv[3:7])
    e=float(sys.argv[7]) if len(sys.argv)>7 else 2
    with Image.open(ent) as im:
        r=im.crop((x0,y0,x1,y1))
        r=r.resize((int(r.width*e),int(r.height*e)),Image.Resampling.LANCZOS)
        r.save(sal)
