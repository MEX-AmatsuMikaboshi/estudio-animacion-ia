"""Una sola colocación para las dos cámaras y las pruebas de paso."""
from taller import *
from tinta import dibujar
import mesa,silla,vitrina,jarra,frutero,servicio,cuarto
MODULOS=(mesa,silla,vitrina,jarra,frutero,servicio)
def muebles():
    return {m.__name__:m.modelo() for m in MODULOS}|{'silla'+str(i):silla.modelo(i) for i in [1,2,3]}

POSICIONES=dict(
    mesa=((-154,0,-1920),0),
    silla=((-509,0,-1340),-10),
    silla1=((217,0,-1277),7),
    silla2=((-1260,0,-2038),-61),
    silla3=((1060,0,-1960),100),
    vitrina=((1336,0,-276),0),
    jarra=((-602,mesa.H,-2124),-4),
    frutero=((-120,mesa.H,-1914),8),
    servicio=((382,mesa.H,-2068),-28))
def montar(m):
    o=Dibujo()
    for n,(p,a) in POSICIONES.items():
        q=Dibujo()
        q.juntar(m[n],p,a)
        fac={'mesa':1.27,'jarra':1.07,'frutero':1.1,'vitrina':.93,'servicio':.89}.get(n,.99)
        q.formas=[(v,f,w*fac) for v,f,w in q.formas]
        o.juntar(q)
    o.juntar(cuarto.modelo())
    return o
CAMARAS=[
    dict(ang=(-6,11),centro=(-80,780,-1530),dist=6450,foco=2700,despl=(0,5),grosor=.87),
    dict(ang=(19,21),centro=(72,787,-1550),dist=6430,foco=2390,despl=(-5,29),grosor=.87)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
