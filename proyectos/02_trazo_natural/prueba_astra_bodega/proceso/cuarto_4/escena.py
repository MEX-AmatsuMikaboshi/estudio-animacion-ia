"""Todo el atrezo se monta una vez. Las cámaras comparten la malla y los trazos."""
from taller import *
from tinta import dibujar
import bicicleta,escalera,herramientas,anaquel,carton,cuarto,familia
MODULOS=(bicicleta,escalera,herramientas,anaquel,carton)
def muebles():
    return {mod.__name__:mod.modelo() for mod in MODULOS}|{'balon':familia.balon(),'botas':familia.botas(),'macetas':familia.macetones()}
POSICIONES=dict(
    bicicleta=((-283,0,0),0),escalera=((-1516,0,-964),-10),
    herramientas=((792,0,-1626),-16),anaquel=((1225,0,-254),0),
    balon=((-481,0,-1540),18),botas=((-1188,0,-1670),-40),macetas=((1684,0,-1060),-5))
def montar(m):
    o=Dibujo()
    for n,(p,a) in POSICIONES.items():
        parte=Dibujo()
        parte.juntar(m[n],p,a)
        factor={'bicicleta':1.33,'anaquel':.94,'herramientas':.86,'escalera':.89}.get(n,1.)
        parte.formas=[(v,f,w*factor) for v,f,w in parte.formas]
        o.juntar(parte)
    o.juntar(cuarto.modelo())
    return o
CAMARAS=[
    dict(ang=(-5,7),centro=(-34,816,-695),dist=6060,foco=2460,despl=(-10,-25),grosor=.89),
    dict(ang=(10,25),centro=(-5,766,-801),dist=5610,foco=2110,despl=(7,5),grosor=.88)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
