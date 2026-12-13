"""Una sola disposición en mm. Las dos cámaras miran hacia lados opuestos."""
from taller import *
from tinta import dibujar
import puerta,macetas,manguera,mesa,silla,tapete,bote,patio,familia,barrio
from patio import ENTRADA,M
MODULOS=(puerta,macetas,manguera,mesa,silla,tapete,bote)
POSICIONES={
    'puerta':((ENTRADA,0,0),0),
    'hule':((-1565,0,-490),-8),
    'cinta':((-1630,0,-1120),33),
    'nopal':((485,0,-759),9),
    'manguera':((-M,0,-2800),-90),
    'mesa':((939,0,-2930),9),
    'silla':((1787,0,-2795),118),
    'bote':((1456,0,-6620),-17),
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
    pos,ang=POSICIONES['mesa']
    o.juntar(familia.tarea(),np.array(pos)+mesa.H*Y,ang)
    o.juntar(familia.patin(),(-1350,0,-5510),-26)
    o.juntar(familia.avion(74),(-189,0,-4200),62)
    o.juntar(patio.modelo())
    o.juntar(barrio.modelo())
    return o

def camara(ojo,giro_h,caida,dist,foco,vertical=0):
    a,b=np.radians([giro_h,caida])
    c=np.array(ojo)+dist*np.array([-np.sin(a)*np.cos(b),-np.sin(b),np.cos(a)*np.cos(b)])
    return dict(ang=(giro_h,caida),centro=tuple(c),dist=dist,foco=foco,despl=(0,vertical),grosor=.96)
CAMARAS=[
    camara((-865,1200,-7040),-5.9,3.3,5600,1660,-12),
    camara((-218,1386,-12),184.1,9,4410,1120,-30)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
