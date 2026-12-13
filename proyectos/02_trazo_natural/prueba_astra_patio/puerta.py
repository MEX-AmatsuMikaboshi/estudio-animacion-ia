"""Carpintería de la entrada. Todo el herraje móvil comparte el eje de la hoja."""
from taller import *
ESCALON=145
ALTO=2130
ANCHO=900
EJE=(-452,ESCALON+12,164)
APERTURA=56
VISTAS=((7,7),(-126,11),(18,38))
PAPEL=dict(tam=(1760,2000),lado=1810,grosor=1.12)
def herraje(h):
    h.material="metal"
    for signo in [-1,1]:
        f=signo
        z=-28+f*22
        # Escudo de cantos suaves. Boca y manija comparten el eje.
        h.caja((830,1000,z+f*3),(57,216,7),3,2,1.15)
        for y in (912,1088):
            pieza(h,(830,y,z+6*f),Z*f,[(0,3),(1,3.4),(2,2)],1.2)
        pieza(h,(830,962,z+f*6),f*Z,[(0,18),(5,18),(8,15),(9,14)],1.88,[(2,1.1)])
        if f==-1:
            h.caja((830,962,z-16),(3,16,2),.8,1.5,0)
        else:
            h.caja((830,962,z+22),(9,32,17),4,1.65,0)
        pieza(h,(830,1043,z+6*f),f*Z,[(0,22),(5,22),(8,18),(10,13),(22,12),(28,14),(48,13)],2,[(2,1)])
        pieza(h,(841,1043,z+f*54),-X,[(0,5),(4,11),(12,13),(36,12),(73,10),(112,13),(124,12),(130,9),(133,4),(134,1)],2.1)
        h.gesto([(818,1050,z+f*63),(787,1049,z+f*62),(733,1051,z+f*64)],Fino(1.32),.35,Z*f)
    h.caja((902,1003,-28),(4,170,29),1.6,1.9,1.05)
    h.caja((908,1043,-28),(10,24,15),3,1.9,1)
    for y in (931,1074):
        pieza(h,(903,y,-28),X,[(0,3),(2,3)],1.2)
    h.material='madera'

def panel(h,y0,y1,arco):
    def borde(d,z):
        # Encuentros curvos de la moldura, con la cabeza rebajada.
        p=anillo(636-2*d,y1-y0-2*d,9,8,36)
        x=p[:,0]
        y=p[:,1]+(y1+y0)/2
        y+=arco*np.maximum(0,1-(x/318)**2)*np.clip((y-y0)/(y1-y0),0,1)**3
        return np.c_[x+452,y,z+x*0]
    for s in [-1,1]:
        p=np.array([borde(d,-28+s*z) for d,z in [(0,22),(4,26),(13,29),(19,28),(24,22.5),(34,22.5),(53,24),(58,25)]])
        h.superficie(p,2.12,True)
        for i,w in [(0,1.72),(3,Fino(1.4,1.04)),(5,1.98),(7,1.48)]:
            h.trazo(cerrado(p[i])+1.2*s*Z,w,0,s*Z)
        for j in (4,48,92,136):
            h.trazo(p[1:5,j],Fino(1.2),.1,s*Z)
        h.superficie([p[-1],p[-1]*[1,1,0]-28*Z],1.1,True,True)
    for s in (-1,1):
        for i in (-1,1):
            h.trazo([(452+92*i,y0+58,-28+25*s),(452+92*i,y1-58+arco*.91,-28+25*s)],Fino(1.12,.79),.095,s*Z)

def hoja():
    h=Dibujo()
    h.caja((452,ALTO/2,-28),(ANCHO,ALTO,44),4,2.85,1.65)
    for s in [-1,1]:
        for x in [114,787]:
            for y in [176,860,1120,1996]:
                h.trazo([(x,y,-28+s*22),(2 if x<400 else 902,y,-28+s*22)],1.38,0,s*Z)
            h.trazo([(x,176,-28+s*22),(x,1996,-28+s*22)],1.2,.02,s*Z)
    panel(h,202,836,0)
    panel(h,1144,1900,82)
    for pts in [[(65,1424),(69,1610),(61,1790),(64,1937)],[(70,1690),(75,1615),(75,1586)],
                [(329,1010),(497,1006),(582,1013),(733,1007)],[(732,997),(626,1005),(529,993)],
                [(257,1800),(251,1756),(254,1644),(248,1382)],[(469,505),(457,562),(461,687)],
                [(711,96),(605,87),(399,93),(306,87)],[(864,198),(858,369),(863,479)],
                [(820,1450),(827,1630),(825,1692)]]:
        h.gesto([(x,y,-54 if 180<x<730 and (202<y<836 or y>1144) else -51) for x,y in pts],Fino(1.53,.97),.33,-Z)
    for y in (240,1055,1910):
        h.caja((22,y,-4),(39,108,5),1.6,1.77,1.3)
        for k in [-32,30]:
            pieza(h,(28,y+k,-2),Z,[(0,4),(1.8,3)],1.4)
    herraje(h)
    return h

def modelo():
    o=Dibujo()
    o.material='madera'
    o.caja((0,61,-276),(1350,122,588),12,3.12,1.7)
    def mellar(p):
        x,y,z=np.moveaxis(p,-1,0)
        a=np.interp(x,[-373,-344,-320,-308,-281,-265,-251],[0,2,10,7,6,2,0])
        b=a*np.clip((y+2)/17,0,1)*np.clip((-z-266)/29,0,1)
        p[...,1]-=.64*b
        p[...,2]+=b
        return p
    o.caja((0,128,-278),(1370,34,608),11,3.22,1.8,deformar=mellar,div=87)
    o.gesto([(-355,142,-579),(-335,136,-577),(-325,134,-576),(-299,138,-578),(-273,139,-581)],1.38,.2)
    o.material='madera'
    d=ALTO+16
    for s in (-1,1):
        o.caja((s*483,ESCALON+d/2,80),(58,d,160),3.8,2.6,1.48)
        o.caja((s*505,ESCALON+d/2,-10),(92,d,22),3,2.48,1.56)
        o.caja((s*540,ESCALON+d/2,-23),(24,d,12),3,2.2,1.15)
        o.caja((s*447,ESCALON+d/2,99),(15,d,23),2,1.97,1.24)
    o.caja((0,ESCALON+d+31,80),(1024,62,160),3.5,2.61,1.45)
    o.caja((0,ESCALON+d+43,-12),(1104,86,26),4,2.5,1.7)
    o.caja((0,ESCALON+d+83,-20),(1150,27,54),4,2.4,1.55)
    o.caja((0,ESCALON-2,86),(910,16,166),3,2.14,1.35)
    for y in (240,1055,1910):
        o.material='metal'
        c=np.array(EJE)+y*Y
        for i in range(5):
            pieza(o,c+(i*22-55)*Y,Y,[(0,7),(22,7)],1.88)
        for s in [-1,1]:
            pieza(o,c+s*55*Y,Y*s,[(0,8),(5,8),(7,6)],1.56)
        o.caja(c-20*X-4*Z,(35,108,4),1.6,1.58,0)
    for y in [962,1043]:
        o.caja((453,157+y,134),(3,64,40),1.2,1.66,.9)
        o.caja((451,157+y,134),(2,29,16),.7,1.52,0)
    o.juntar(hoja(),EJE,-APERTURA)
    return o
