"""Una sola distribución en mm. La cámara 1 conserva exactamente la del encargo 32."""
from tinta import Dibujo, dibujar, np
from comoda import comoda, VIDRIO
from ropero import ropero
from recamara import cama, buro
from rincon import cuarto

POS_R=(2450,0,465)
POS_C=(2483,0,-908)
CAMARAS=[
    dict(ang=(28,13.5),centro=(216,473,0),dist=4700,foco=2660,grosor=.87),
    dict(ang=(-63.5,14.6),centro=(1540,975,-440),dist=4140,foco=2040,grosor=.83)
]


def mobiliario():
    return dict(cama=cama(),buro=buro(),ropero=ropero(),comoda=comoda())


def virtual(o,plano):
    # Simetría respecto del cristal de la cómoda (plano X constante).
    a=Dibujo()
    signo=np.array([-1,1,1])
    offset=[plano*2,0,0]
    a.formas=[(p*signo+offset,f,w) for p,f,w in o.formas]
    a.lineas=[(p*signo+offset,w,t,None if n is None else n*signo) for p,w,t,n in o.lineas]
    a.materiales=o.materiales.copy()
    return a


def montar(m):
    o=cuarto(m['cama'],m['buro'])
    o.trazo([(2800,0,1107),(2800,2850,1107)],1.78,0)
    o.caja((2791,40,-783),(18,80,3780),3,1.93,1.16)
    fondo=virtual(o,POS_C[0]+VIDRIO)
    o.juntar(m['ropero'],POS_R,90)
    o.juntar(m['comoda'],POS_C,90)
    return o,fondo


def toma(modelos,i):
    return dibujar(modelos[0],tam=(1920,1080),reflejo=modelos[1],**CAMARAS[i])
