"""Dos cámaras, una sola barra. Posiciones en mm, Y=0 en la superficie."""
from utiles import *
from fichas import MODULOS
import desayuno as d
from tinta import dibujar

def barra_cocina():
    o=Dibujo()
    o.caja([0,-23,24],[3000,46,828],15,2.83,1.38,bisel=14)
    for x in [-950,-476,0,476,950]:
        o.caja([x,-149,-340],[470,196,35],8,2.16,1.22)
        o.tubo(cordon([(x-81,-118,-354),(x-74,-118,-386),(x,-118,-391),
                     (x+74,-118,-386),(x+81,-118,-354)],96),7,1.9,eje=Y)
    for x,z in [(-1010,19),(-503,14),(-258,-356),(329,-305),(609,69)]:
        o.gesto([(x+u,.1,z+v) for u,v in [(0,0),(47,2),(105,-2),(149,-1),(190,2)]],1.14,.33,Y)
    o.material='muro'
    o.caja([0,375,461],[3200,900,42],4,1.74,0)
    o.caja([0,20,427],[2900,40,26],8,1.89,1.32)
    for x in range(-1330,1400,172):
        o.trazo([[x,39,439.7],[x,790,439.7]],1.05,0,-Z)
    for y in [206,378,550]:
        o.trazo([[-1440,y,439.7],[1440,y,439.7]],1.11,0,-Z)
    # Cuatro pétalos que comparten la junta, como en un azulejo pintado.
    for x in range(-1158,1360,344):
        for y in [206,550]:
            for i in [-1,1]:
                for j in [-1,1]:
                    u=np.linspace(0,1,72)
                    w=10*np.sin(u*pi)**.8
                    a=9+34*u
                    q=np.c_[x+i*(a+w),y+j*(a-w),0*u+439.7]
                    t=np.c_[x+i*(a-w),y+j*(a+w),0*u+439.7]
                    o.trazo(np.vstack([q,t[::-1]]),1.28,.05,-Z)
    return o

POSICIONES={
    'licuadora':((157,0,205),-12),
    'tabla':((-55,0,-200),-7),
    'sarten':((316,0,-133),24),
    'olla':((461,0,151),-22),
    'microondas':((-355,0,210),7),
    'taza':((-603,0,-116),151),
    'servilleta':((-384,0,-262),0),
    'tortillas':((-383,4,-266),0),
    'tomate0':((-49,0,29),0),'tomate1':((27,0,18),0),'tomate2':((-2,0,91),0),
    'chile0':((118,0,-25),-20),'chile1':((118,0,15),-23),
    'cascara1':((261,0,-285),0),'cascara2':((316,0,-307),0),
    'huevos':((316,6,-133),24)}
def piezas():
    p={m.__name__:m.modelo() for m in MODULOS[:5]}
    for n in ['taza','servilleta','tortillas','huevos']:
        p[n]=getattr(d,n)()
    for n,i in [('chile',0),('tomate',0),('tomate',1),('tomate',2),('chile',1),('cascara',1),('cascara',2)]:
        p[n+str(i)]=getattr(d,n)(i)
    return p

def montar(p=None):
    o=Dibujo()
    if p is None:
        p=piezas()
    for n,(pos,ang) in POSICIONES.items():
        o.juntar(p[n],pos,ang)
    o.juntar(barra_cocina())
    return o

CAMARAS=[
    dict(ang=(7,24),centro=(0,105,0),dist=3650,foco=4920,despl=(0,6),grosor=.94),
    dict(ang=(-21,36),centro=(0,97,0),dist=3970,foco=4930,despl=(0,12),grosor=.98)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
