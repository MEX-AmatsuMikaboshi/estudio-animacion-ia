"""Una sola disposición en mm. Las dos cámaras miran hacia lados opuestos."""
from taller import *
from tinta import dibujar
import puerta,macetas,manguera,mesa,silla,tapete,bote,patio
from patio import ENTRADA,M
MODULOS=(puerta,macetas,manguera,mesa,silla,tapete,bote)
POSICIONES={
    'puerta':((ENTRADA,0,0),0),
    'hule':((-1565,0,-490),-8),
    'cinta':((-1751,0,-1000),8),
    'nopal':((532,0,-421),9),
    'manguera':((-M,0,-3210),-90),
    'mesa':((1450,0,-2780),12),
    'silla':((784,0,-2733),-72),
    'bote':((1875,0,-538),-17),
    'tapete':((ENTRADA+36,145,-271),-4),
}
def muebles():
    return {m.__name__:m.modelo() for m in MODULOS}|{n:getattr(macetas,n)() for n in ('hule','cinta','nopal')}

def montar(m):
    o=Dibujo()
    for n,(p,a) in POSICIONES.items():
        parte=Dibujo()
        parte.juntar(m[n],p,a)
        factor={'puerta':1.05,'manguera':1.15,'cinta':.95,'silla':1.15}.get(n,1.)
        parte.formas=[(v,f,w*factor) for v,f,w in parte.formas]
        o.juntar(parte)
    o.juntar(patio.modelo())
    return o

def camara(ojo,giro_h,caida,dist,foco,vertical=0):
    a,b=np.radians([giro_h,caida])
    c=np.array(ojo)+dist*np.array([-np.sin(a)*np.cos(b),-np.sin(b),np.cos(a)*np.cos(b)])
    return dict(ang=(giro_h,caida),centro=tuple(c),dist=dist,foco=foco,despl=(0,vertical),grosor=.96)
CAMARAS=[
    camara((365,988,-6890),3.4,1,5650,1920,-27),
    camara((-436,1430,-70),188,8,4410,1380,-48)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
