"""Todo el atrezo se monta una vez. Las cámaras comparten la malla y los trazos."""
from taller import *
from tinta import dibujar
import bicicleta,escalera,herramientas,anaquel,carton,cuarto,familia
MODULOS=(bicicleta,escalera,herramientas,anaquel,carton)
def muebles():
    return {mod.__name__:mod.modelo() for mod in MODULOS}|{'balon':familia.balon()}
POSICIONES=dict(
    bicicleta=((-283,0,0),0),escalera=((-1460,0,-1038),-19),
    herramientas=((459,0,-1412),-16),anaquel=((1225,0,-254),0),
    balon=((-952,0,-1220),18))
def montar(m):
    o=cuarto.modelo()
    for n,(p,a) in POSICIONES.items():
        o.juntar(m[n],p,a)
    return o
CAMARAS=[
    dict(ang=(-6,8),centro=(-15,883,-667),dist=4690,foco=2180,despl=(0,0),grosor=.97),
    dict(ang=(17,21),centro=(5,762,-670),dist=5060,foco=2180,despl=(0,0),grosor=.96)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
