"""Un único montaje. El frente se abre para las dos tomas."""
import tendedero,lavadero,lavadora,cubeta,escoba,canasta,cuarto
from tinta import Dibujo,dibujar,np,giro
MODULOS=(tendedero,lavadero,lavadora,cubeta,escoba,canasta)
def muebles():
    return {k.__name__:k.modelo() for k in MODULOS}

def posiciones(m):
    # El aro del mango es el último punto que toca el muro derecho.
    g=-11
    pared=max(np.max((p@giro(g))[:,0]) for p,_,_ in m['escoba'].formas)
    return dict(tendedero=((0,0,-461),0),lavadero=((348,0,0),0),lavadora=((1202,0,0),0),
            cubeta=((-661,0,-391),-34),escoba=((float(1780-pared),0,-1180),g),
            canasta=((-1219,0,-1040),-17))

def montar(m):
    o=cuarto.modelo()
    for n,pos in posiciones(m).items():
        o.juntar(m[n],*pos)
    return o

CAMARAS=[
    dict(ang=(11,6),centro=(-21,1035,-680),dist=4050,foco=1605,despl=(-15,-13),grosor=.94),
    dict(ang=(-13,22),centro=(-15,1013,-805),dist=4340,foco=1600,despl=(12,-9),grosor=.94)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
