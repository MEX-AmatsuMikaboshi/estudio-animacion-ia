"""Una sola disposición en mm. Las dos cámaras miran hacia lados opuestos."""
from taller import *
from tinta import dibujar
import puerta,macetas,manguera,mesa,silla,tapete,bote,patio,familia,barrio
from patio import ENTRADA,M
MODULOS=(puerta,macetas,manguera,mesa,silla,tapete,bote)
POSICIONES={
    'puerta':((ENTRADA,0,0),0),
    'hule':((-1590,0,-397),-15),
    'cinta':((-1573,0,-1140),-9),
    'nopal':((479,0,-809),22),
    'manguera':((-M,0,-2920),-90),
    'mesa':((824,0,-2790),-4),
    'silla':((1683,0,-2790),93),
    'bote':((-737,0,-6610),-17),
    'patin':((-1425,0,-6085),-23),
    'avion':((-499,0,-3400),51),
    'tapete':((ENTRADA+36,145,-271),-4),
}
def muebles():
    return {'patin':familia.patin(),'avion':familia.avion(74)}|{m.__name__:m.modelo() for m in MODULOS}|{n:getattr(macetas,n)() for n in ('hule','cinta','nopal')}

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

    o.juntar(patio.modelo())
    o.juntar(barrio.modelo())
    return o

def camara(ojo,giro_h,caida,dist,foco,vertical=0):
    a,b=np.radians([giro_h,caida])
    c=np.array(ojo)+dist*np.array([-np.sin(a)*np.cos(b),-np.sin(b),np.cos(a)*np.cos(b)])
    return dict(ang=(giro_h,caida),centro=tuple(c),dist=dist,foco=foco,despl=(0,vertical),grosor=.96)
CAMARAS=[
    camara((-760,1300,-7040),-5.7,4.9,5600,1670,-3),
    camara((-215,1490,-12),184.1,9.6,4410,1125,-44)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
