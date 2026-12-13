"""Recorta y agranda una zona de una imagen para revisarla de cerca.
  python -I .../acercar.py entrada.png x0 y0 x1 y1 salida.png [escala]"""
import sys
from PIL import Image
a=sys.argv
im=Image.open(a[1]).convert('L')
x0,y0,x1,y1=map(int,a[2:6])
k=float(a[7]) if len(a)>7 else 2
c=im.crop((x0,y0,x1,y1))
c.resize((int(c.width*k),int(c.height*k)),Image.Resampling.LANCZOS).save(a[6])
