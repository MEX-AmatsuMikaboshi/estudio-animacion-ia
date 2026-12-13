"""Un único montaje. El frente se abre para las dos tomas."""
import tendedero,lavadero,lavadora,cubeta,escoba,canasta,cuarto
from tinta import Dibujo,dibujar,np,giro
MODULOS=(tendedero,lavadero,lavadora,cubeta,escoba,canasta)
def muebles():
    return {k.__name__:k.modelo() for k in MODULOS}

def posiciones(m):
    # El aro del mango es el último punto que toca el muro derecho.
    g=-22
    pared=max(np.max((p@giro(g))[:,0]) for p,_,_ in m['escoba'].formas)
    return dict(tendedero=((0,0,-527),0),lavadero=((216,0,0),0),lavadora=((1110,0,0),0),
            cubeta=((-718,0,-472),-29),escoba=((float(1780-pared),0,-1090),g),
            canasta=((-1144,0,-1297),-21))

def montar(m):
    o=cuarto.modelo()
    for n,pos in posiciones(m).items():
        o.juntar(m[n],*pos)
    return o

CAMARAS=[
    dict(ang=(14,6),centro=(0,1070,-719),dist=4090,foco=1555,despl=(0,0),grosor=.94),
    dict(ang=(-16,18),centro=(0,1050,-680),dist=4110,foco=1520,despl=(0,-8),grosor=.94)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
