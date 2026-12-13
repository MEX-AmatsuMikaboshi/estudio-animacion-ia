"""Una sola colocación para las dos cámaras y las pruebas de paso."""
from taller import *
from tinta import dibujar
import mesa,silla,vitrina,jarra,frutero,servicio,cuarto
MODULOS=(mesa,silla,vitrina,jarra,frutero,servicio)
def muebles():
    return {m.__name__:m.modelo() for m in MODULOS}|{'silla'+str(i):silla.modelo(i) for i in [1,2,3]}

POSICIONES=dict(
    mesa=((-154,0,-1920),0),
    silla=((-413,0,-1340),-10),
    silla1=((304,0,-1307),5),
    silla2=((-1352,0,-1853),-73),
    silla3=((1066,0,-2006),63),
    vitrina=((1336,0,-276),0),
    jarra=((-711,mesa.H,-1979),-11),
    frutero=((-72,mesa.H,-1900),-12),
    servicio=((371,mesa.H,-2192),-2))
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
    dict(ang=(-15,10),centro=(-63,751,-1530),dist=6270,foco=2620,despl=(8,9),grosor=.87),
    dict(ang=(4,24),centro=(-104,681,-1550),dist=6360,foco=2280,despl=(0,32),grosor=.87)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
