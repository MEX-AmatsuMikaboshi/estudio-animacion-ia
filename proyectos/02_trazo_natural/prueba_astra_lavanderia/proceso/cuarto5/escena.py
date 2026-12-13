"""Un único montaje. El frente se abre para las dos tomas."""
import tendedero,lavadero,lavadora,cubeta,escoba,canasta,cuarto
from tinta import Dibujo,dibujar,np,giro
MODULOS=(tendedero,lavadero,lavadora,cubeta,escoba,canasta)
def muebles():
    return {k.__name__:k.modelo() for k in MODULOS}

def posiciones(m):
    # El aro del mango es el último punto que toca el muro derecho.
    g=-23
    pared=max(np.max((p@giro(g))[:,0]) for p,_,_ in m['escoba'].formas)
    return dict(tendedero=((0,0,-461),0),lavadero=((348,0,0),0),lavadora=((1202,0,0),0),
            cubeta=((-668,0,-518),-34),escoba=((float(1780-pared),0,-1055),g),
            canasta=((-1195,0,-1130),-26))

def montar(m):
    o=cuarto.modelo()
    for n,pos in posiciones(m).items():
        o.juntar(m[n],*pos)
    return o

CAMARAS=[
    dict(ang=(4,7),centro=(0,1049,-739),dist=4340,foco=1685,despl=(-4,-10),grosor=.94),
    dict(ang=(-15,19),centro=(-15,1013,-805),dist=4440,foco=1660,despl=(18,-4),grosor=.94)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
