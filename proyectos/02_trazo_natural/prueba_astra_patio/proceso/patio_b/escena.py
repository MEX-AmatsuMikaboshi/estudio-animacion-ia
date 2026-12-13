"""Una sola disposición en mm. Las dos cámaras miran hacia lados opuestos."""
from taller import *
from tinta import dibujar
import puerta,macetas,manguera,mesa,silla,tapete,bote,patio
from patio import ENTRADA,M
MODULOS=(puerta,macetas,manguera,mesa,silla,tapete,bote)
POSICIONES={
    'puerta':((ENTRADA,0,0),0),
    'hule':((-1565,0,-490),-8),
    'cinta':((-1715,0,-1060),17),
    'nopal':((339,0,-648),9),
    'manguera':((-M,0,-2960),-90),
    'mesa':((1110,0,-2890),-12),
    'silla':((1812,0,-2840),71),
    'bote':((1742,0,-6338),-17),
    'tapete':((ENTRADA+36,145,-271),-4),
}
def muebles():
    return {m.__name__:m.modelo() for m in MODULOS}|{n:getattr(macetas,n)() for n in ('hule','cinta','nopal')}

def montar(m):
    o=Dibujo()
    for n,(p,a) in POSICIONES.items():
        parte=Dibujo()
        parte.juntar(m[n],p,a)
        factor={'puerta':1.05,'manguera':1.15,'tapete':.57,'cinta':.95,'silla':1.15}.get(n,1.)
        parte.formas=[(v,f,w*factor) for v,f,w in parte.formas]
        if n=='tapete':
            parte.lineas=[(v,w*.66,t,g) for v,w,t,g in parte.lineas if w>1.7]
        o.juntar(parte)
    o.juntar(patio.modelo())
    return o

def camara(ojo,giro_h,caida,dist,foco,vertical=0):
    a,b=np.radians([giro_h,caida])
    c=np.array(ojo)+dist*np.array([-np.sin(a)*np.cos(b),-np.sin(b),np.cos(a)*np.cos(b)])
    return dict(ang=(giro_h,caida),centro=tuple(c),dist=dist,foco=foco,despl=(0,vertical),grosor=.96)
CAMARAS=[
    camara((-336,1270,-7020),-2,4,5600,1710,-11),
    camara((-263,1315,-21),184.7,9,4410,1195,-44)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
