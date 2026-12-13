"""Cámara de radio constante. Para comparar, se puede repetir con la pluma inicial."""
import cpu
from estudio import *
import numpy as np
from taller import nube
from tinta import giro

def ajustes(o,elev=19,tam=640):
    v=nube(o)
    c,r=o.limites()
    dist=r*6.5
    dy=np.radians(elev)
    # Encajar la envolvente una vez para los 360 grados. El eje no se desplaza.
    rho=np.linalg.norm((v-c)[:,[0,2]],axis=1)
    h=(v-c)[:,1]
    maximo=0.
    for t in np.linspace(0,np.pi,49):
        z=rho*np.cos(t)
        s=dist+z*np.cos(dy)-h*np.sin(dy)
        maximo=max(maximo,(np.maximum(abs(rho*np.sin(t)),abs(h*np.cos(dy)+z*np.sin(dy)))/s).max())
    return dict(tam=(tam,tam),dist=dist,centro=c,foco=.455*tam/maximo,ss=2,grosor=.78*tam/640)

def secuencia(o,azimut,d,alto=19,gradual=True):
    d.mkdir(parents=True,exist_ok=False)
    conf=ajustes(o,alto)
    ims=[]
    for i in range(12):
        a=azimut+5*i
        im=dibujar(o,(a,alto),gradual=gradual,**conf)[0]
        ims.append(im)
        guardar(im,d/f'{i:02d}.png')
    guardar(mosaico(ims,4,320),d/'secuencia.png')
    tinta=(255.-np.asarray(ims)).sum(axis=(1,2))/255
    print(d.name,np.round(tinta).astype(int),np.round(100*np.diff(tinta)/tinta[:-1],1))
    return tinta

if __name__=='__main__':
    d=BASE/'proceso'/sys.argv[1]
    if not d.resolve().is_relative_to(BASE/'proceso'): raise ValueError(d)
    for nombre in sys.argv[2:]:
        secuencia(importlib.import_module(nombre).modelo(),45,d/nombre)
    shutil.copyfile(BASE/'tinta.py',d/'tinta.py')
