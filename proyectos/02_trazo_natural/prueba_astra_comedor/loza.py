"""Loza para servir, guardar y dejar sobre el mantel. Y=0 en la base."""
from taller import *

def plato(r=119,sem=0,decorado=False):
    o=Dibujo()
    o.material='cuenco'
    o.torno(0,0,[(0,56),(3,59),(6,61),(9,75),(19,95),(24,116),(26,120),
        (29,118),(28,107),(24,94),(13,73),(12,60),(12,1)],1.77,[(6,1.32)],100,suave=True)
    o.trazo(aro([0,13.9,0],73,n=160),Fino(1.04,.7),0,Y)
    if decorado:
        o.trazo(aro([0,29.5,0],109,n=127),1.27,0,Y)
        for k in range(5+sem):
            a=(k/(5+sem)+.052*sem)*2*pi
            def marca(x,z):
                return [x*np.cos(a)+z*np.sin(a),12.7,z*np.cos(a)-x*np.sin(a)]
            o.gesto([marca(x,z) for x,z in [(8,0),(24,-10),(47+2*np.cos(k),0),(30,10),(8,0)]],1.26,.05,Y)
        o.trazo(aro([0,13,0],8),1.22,0,Y)
    return mover(o,np.eye(3)*r/120)

def taza(k):
    o=Dibujo()
    o.material='cuenco'
    o.torno(0,0,[(0,25),(5,27),(11,34),(24,40),(54,45),(73,47),(76,45),
            (75,42),(52,41),(24,36),(12,25),(11,2)],1.9,[(5,1.17),(6,Fino(1.41))],66,suave=True)
    o.tubo(curva([(43,62,0),(66,66-k*2,0),(73,51,0),(62,33,0),(38,21,0)]),5.7,1.68,eje=Z)
    if k!=2:
        o.trazo(aro([0,56,0],45.6),1.1,0)
    return o

def tazon(k):
    o=Dibujo()
    o.material='cuenco'
    o.torno(0,0,[(0,38),(7,40),(18,54),(42,70),(69,79),(74,80),(76,77),
                  (69,74),(43,65),(16,43),(13,1)],1.72,[(5,1.08)],60,suave=True)
    return mover(o,np.diag([1+.015*k,1,1+.015*k]))

def sopera():
    o=Dibujo()
    o.material='cuenco'
    o.torno(0,0,[(0,71),(7,74),(14,68),(32,93),(65,119),(95,124),
              (119,114),(127,110),(132,114),(136,111)],1.99,[(1,1.05),(8,1.18)],82,suave=True)
    for s in [-1,1]:
        o.tubo(curva([(s*x,y,0) for x,y in [(112,115),(145,125),(160,118),(153,97),(122,82)]]),8,1.69,eje=Z)
    o.torno(0,0,[(136,110),(141,115),(146,111),(151,99),(176,55),(181,24),
                   (186,17),(202,28),(211,23),(216,1)],1.94,[(2,1.25),(5,1.29)],88,suave=True)
    o.trazo(aro([0,100,0],123.5,n=100),1.06,0)
    return o
