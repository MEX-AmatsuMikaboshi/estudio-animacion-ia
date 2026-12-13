"""Un único montaje. El frente se abre para las dos tomas."""
import tendedero,lavadero,lavadora,cubeta,escoba,canasta,cuarto
from tinta import Dibujo,dibujar,np,giro
MODULOS=(tendedero,lavadero,lavadora,cubeta,escoba,canasta)
def muebles():
    return {k.__name__:k.modelo() for k in MODULOS}

def posiciones(m):
    # El aro del mango es el último punto que toca el muro derecho.
    g=-35
    pared=max(np.max((p@giro(g))[:,0]) for p,_,_ in m['escoba'].formas)
    return dict(tendedero=((0,0,-461),0),lavadero=((348,0,0),0),lavadora=((1202,0,0),0),
            cubeta=((-775,0,-546),-16),escoba=((float(1780-pared),0,-1030),g),
            canasta=((-1126,0,-1110),-12))

def montar(m):
    o=cuarto.modelo()
    for n,pos in posiciones(m).items():
        o.juntar(m[n],*pos)
    return o

CAMARAS=[
    dict(ang=(18,11),centro=(12,1019,-812),dist=4430,foco=1656,despl=(0,-6),grosor=.94),
    dict(ang=(-17,19),centro=(-58,995,-907),dist=4400,foco=1613,despl=(0,3),grosor=.94)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
