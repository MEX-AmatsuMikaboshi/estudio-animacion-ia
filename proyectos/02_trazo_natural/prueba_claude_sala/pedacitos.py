"""Herramienta de revisión: encierra en un círculo cada pedacito de tinta suelto (3 a 60 px).
python -I pedacitos.py imagen.png salida.png"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
im=Image.open(sys.argv[1]).convert('L')
a=np.asarray(im)<230
et,n=ndimage.label(a,np.ones((3,3)))
areas=np.bincount(et.ravel())
sal=im.convert('RGB')
d=ImageDraw.Draw(sal)
objs=ndimage.find_objects(et)
k=0
for i,sl in enumerate(objs,1):
    if 3<=areas[i]<=60:
        y=(sl[0].start+sl[0].stop)/2
        x=(sl[1].start+sl[1].stop)/2
        d.ellipse((x-14,y-14,x+14,y+14),outline=(255,0,0),width=3)
        k+=1
sal.save(sys.argv[2])
print(k)
