"""Recorte ampliado para revisar contactos y telas (herramienta de trabajo).
python -I recorte.py imagen.png x0 y0 x1 y1 salida.png [escala]"""
import sys
from PIL import Image
im=Image.open(sys.argv[1])
x0,y0,x1,y1=map(int,sys.argv[2:6])
esc=float(sys.argv[7]) if len(sys.argv)>7 else 2.
r=im.crop((x0,y0,x1,y1))
r=r.resize((int(r.width*esc),int(r.height*esc)),Image.Resampling.LANCZOS)
r.save(sys.argv[6])
