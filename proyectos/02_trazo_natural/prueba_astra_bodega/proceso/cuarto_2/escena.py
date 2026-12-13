"""Todo el atrezo se monta una vez. Las cámaras comparten la malla y los trazos."""
from taller import *
from tinta import dibujar
import bicicleta,escalera,herramientas,anaquel,carton,cuarto,familia
MODULOS=(bicicleta,escalera,herramientas,anaquel,carton)
def muebles():
    return {mod.__name__:mod.modelo() for mod in MODULOS}|{'balon':familia.balon(),'botas':familia.botas(),'macetas':familia.macetones()}
POSICIONES=dict(
    bicicleta=((-283,0,0),0),escalera=((-1468,0,-1080),-15),
    herramientas=((765,0,-1474),-9),anaquel=((1225,0,-254),0),
    balon=((-845,0,-1150),18),botas=((-1250,0,-1684),-15),macetas=((1652,0,-872),-5))
def montar(m):
    o=cuarto.modelo()
    for n,(p,a) in POSICIONES.items():
        parte=Dibujo()
        parte.juntar(m[n],p,a)
        factor={'bicicleta':1.43,'anaquel':.94,'herramientas':.86,'escalera':.89}.get(n,1.)
        parte.formas=[(v,f,w*factor) for v,f,w in parte.formas]
        o.juntar(parte)
    return o
CAMARAS=[
    dict(ang=(-12,9),centro=(-6,821,-696),dist=4820,foco=2020,despl=(-20,-8),grosor=.89),
    dict(ang=(14,24),centro=(-3,770,-783),dist=5500,foco=2100,despl=(20,-6),grosor=.88)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
