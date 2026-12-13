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
    for x,z in [(-1010,19),(-503,14),(-258,-356),(420,-310),(609,69)]:
        o.gesto([(x+u,.1,z+v) for u,v in [(0,0),(47,2),(105,-2),(149,-1),(190,2)]],1.14,.33,Y)
    o.material='muro'
    o.caja([0,375,461],[3200,900,42],4,1.74,0)
    o.caja([0,20,427],[2900,40,26],8,1.89,1.32)
    for x in range(-1247,1400,172):
        o.trazo([[x,39,439.7],[x,790,439.7]],1.05,0,-Z)
    for y in [206,378,550]:
        o.trazo([[-1440,y,439.7],[1440,y,439.7]],1.11,0,-Z)
    # Cuatro pétalos que comparten la junta, como en un azulejo pintado.
    for x in range(-1075,1360,344):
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
    'licuadora':((156,0,220),9),
    'tabla':((-52,0,-209),9),
    'sarten':((302,0,-104),38),
    'olla':((452,0,208),-11),
    'microondas':((-375,0,225),11),
    'taza':((-239,0,-13),205),
    'servilleta':((-384,0,-262),0),
    'tortillas':((-383,4,-266),0),
    'tomate0':((-106,0,30),0),'tomate1':((-28,0,2),0),'tomate2':((-36,0,85),0),
    'chile0':((106,0,4),-16),'chile1':((75,0,49),-9),
    'cascara1':((208,0,-281),0),'cascara2':((262,0,-301),0),
    'huevos':((302,6,-104),-9)}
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
    dict(ang=(2,32),centro=(-13,103,0),dist=4180,foco=5690,despl=(0,4),grosor=1.01),
    dict(ang=(-24,41),centro=(-25,74,0),dist=4290,foco=5160,despl=(0,3),grosor=1.02)]
def toma(o,i):
    return dibujar(o,tam=(1920,1080),**CAMARAS[i])
