"""python -I -B ensayo.py rectas|amarradas NUM : dibuja las dos cámaras y un acercamiento."""
import sys, os
from pathlib import Path
A=Path(__file__).resolve().parent
sys.path[:0]=[str(A), str(A.parent/'prueba_astra_comedor')]
for k in ('OMP','MKL','OPENBLAS','NUMBA'): os.environ[k+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']='-1'
import casa, cortinas, escena, cuarto
import numpy as np
from tinta import giro
from PIL import Image
modo,num=sys.argv[1:3]
for s in (-1,1):
    _,_,med=cortinas.pano(s,modo); print(modo,s,'tela por renglón',med.min().round(1),med.max().round(1))
casa.cortina=lambda s: cortinas.cortina(s,modo)
def ojo(c):
    a,b=c['ang']; k,n=np.cos(np.radians(b)),np.sin(np.radians(b))
    return np.array(c['centro'])-c['dist']*(giro(a)@np.array([[1.,0,0],[0,-k,-n],[0,-n,k]]))[:,2]
muebles=escena.muebles(); ims=[]
for i,c in enumerate(escena.CAMARAS):
    cortinas.OJO=ojo(c)-[cuarto.VENTANA,0,0]
    im,info=escena.toma(escena.montar(muebles),i); ims.append(im)
    assert np.allclose(info['ojo_mm'],ojo(c),atol=.02)
d=A/'proceso'/f'{modo}_{num}'; d.mkdir(parents=True)
cs=[(150,0,760,400),(350,0,900,340)]
h=Image.new('L',(1840,1240),255)
for i,(im,c) in enumerate(zip(ims,cs)):
    im.save(d/f'comedor_{i+1}.png'); t=im.crop(c); t=t.resize((910,int(t.height*910/t.width)),Image.LANCZOS); h.paste(t,(i*930,0))
    h.paste(im.resize((910,512),Image.LANCZOS),(i*930,620))
h.save(d/'hoja.png')
import numpy as np
for i,im in enumerate(ims):
    a=np.array(im).astype(int); b=np.array(Image.open(A.parent/'prueba_astra_comedor'/f'comedor_{i+1}.png')).astype(int)
    y,x=np.nonzero(a!=b); print('cambia solo entre x',x.min(),x.max(),'y',y.min(),y.max())
