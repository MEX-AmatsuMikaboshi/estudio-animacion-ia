"""Una sola colocación para las dos cámaras y las pruebas de paso."""
from taller import *
from tinta import dibujar
import mesa,silla,vitrina,jarra,frutero,servicio,cuarto
MODULOS=(mesa,silla,vitrina,jarra,frutero,servicio)
def muebles():
    return {m.__name__:m.modelo() for m in MODULOS}|{'silla'+str(i):silla.modelo(i) for i in [1,2,3]}

POSICIONES=dict(
    mesa=((-154,0,-1920),0),
    silla=((-530,0,-1378),6),
    silla1=((171,0,-1327),-8),
    silla2=((-1230,0,-1868),-102),
    silla3=((1002,0,-2070),76),
    vitrina=((1336,0,-276),0),
    jarra=((-497,mesa.H,-2024),-6),
    frutero=((-65,mesa.H,-1870),-7),
    servicio=((-510,mesa.H,-1742),9))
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
    dict(ang=(9,8),centro=(-80,863,-1530),dist=6150,foco=2830,despl=(-8,8),grosor=.87),
    dict(ang=(-19,23),centro=(0,729,-1550),dist=5930,foco=2620,despl=(12,34),grosor=.87)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
