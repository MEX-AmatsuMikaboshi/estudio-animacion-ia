"""Una sola colocación para las dos cámaras y las pruebas de paso."""
from taller import *
from tinta import dibujar
import mesa,silla,vitrina,jarra,frutero,servicio,cuarto
MODULOS=(mesa,silla,vitrina,jarra,frutero,servicio)
def muebles():
    return {m.__name__:m.modelo() for m in MODULOS}|{'silla'+str(i):silla.modelo(i) for i in [1,2,3]}

POSICIONES=dict(
    mesa=((-154,0,-1920),0),
    silla=((-296,0,-1360),-6),
    silla1=((264,0,-1286),4),
    silla2=((-1214,0,-1762),-82),
    silla3=((1074,0,-2079),62),
    vitrina=((1336,0,-276),0),
    jarra=((-718,mesa.H,-2107),152),
    frutero=((-223,mesa.H,-2214),-40),
    servicio=((174,mesa.H,-2250),-8))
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
    dict(ang=(-10,13),centro=(-78,760,-1530),dist=6320,foco=2640,despl=(10,30),grosor=.87),
    dict(ang=(9,26),centro=(-104,650,-1550),dist=6360,foco=2345,despl=(-35,72),grosor=.87)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
