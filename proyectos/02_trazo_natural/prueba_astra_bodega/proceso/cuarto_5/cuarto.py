"""El muro del fondo está en Z=0 y la puerta en el frente abierto."""
from taller import *
import familia
M=1880
FONDO=2230
H=2910

def cemento(o):
    o.material='muro'
    o.superficie([[(-M,0,0),(M,0,0)],[(-M,0,-3400),(M,0,-3400)]],1.55)
    def linea(p,w=1.16):
        o.trazo([(x,.6,z) for x,z in p],w,(.02,.17))
    # Encuentros con los muros y una grieta ramificada desde el umbral.
    linea([(-304,-2690),(-392,-2550),(-404,-2515),(-475,-2453),(-530,-2230),(-546,-2141),(-617,-2085),(-627,-2033),(-669,-2002),
           (-660,-1943),(-707,-1820),(-693,-1782),(-756,-1570),(-739,-1544),(-763,-1466)],1.52)
    linea([(-660,-1943),(-572,-1865),(-506,-1851),(-477,-1825),(-318,-1793),(-291,-1756),(-204,-1729)])
    linea([(-693,-1782),(-731,-1750),(-805,-1744),(-842,-1706)])
    linea([(M,-1397),(1780,-1358),(1724,-1367),(1688,-1328),(1575,-1319),(1546,-1263),
           (1510,-1271),(1366,-1158),(1310,-1180),(1199,-1081),(1092,-1097),(1018,-1047)],1.27)
    linea([(1575,-1319),(1546,-1362),(1428,-1376),(1386,-1419)])
    # Saltado en la base de la jamba y pocos áridos, de tamaños distintos.
    for x,z,m in [(-777,-1600,1),(1554,-1296,-1),(1312,-1162,1),(-605,-2023,-1),
                  (1671,-1318,-1),(-795,-1617,-1),(-776,-1583,1)]:
        linea([(x,z),(x+m*7,z+13),(x+m*21,z+9),(x+m*17,z+2),(x,z)],1.13)
    for x,z,r,a,b in [(1152,-891,176,12,129),(1152,-891,158,60,169),
                      (-1605,-863,162,72,160),(-1605,-863,155,98,140)]:
        v=aro([x,.7,z],r,'y',65,a,b)
        v[:,2]+=3*np.sin(v[:,0]/17)
        o.trazo(v,1.03,.24)

def obra(o):
    o.material="muro"
    def pared(a,b,y=0,u=H):
        o.superficie([[[x,v,z] for x,z in (a,b)] for v in (y,u)],1.7)
    inicio=len(o.formas)
    pared((-M,0),(-M,-FONDO))
    pared((M,0),(M,-FONDO))
    pared((-M,0),(-1290,0))
    pared((-410,0),(M,0))
    pared((-1290,0),(-410,0),0,1390)
    pared((-1290,0),(-410,0),1930,H)
    unir(o,inicio,1.95)
    for k in (-1,1):
        o.trazo([(k*M,0,0),(k*M,H,0)],1.48,0)
        o.caja((k*(M-7),38,-FONDO/2),(14,76,FONDO),4,1.83,0)
        o.caja((k*(M-39),H/2,-FONDO+45),(78,H,90),6,2.38,1.32)
    o.caja((0,24,-7),(2*M,48,14),3,1.27,0)
    for x,y,j in [(-1800,48,1)]:
        s=1 if y==76 else 1.7
        o.trazo([(x+u*j*s,y+v*s,-1) for u,v in [(0,0),(21,13),(39,9),(46,21),
                    (75,15),(91,29),(119,24),(139,17),(133,9),(168,0)]],1.24,.04,-Z)

def ventana(o):
    q=Dibujo()
    q.material='metal'
    for x in (-454,454):
        q.caja((x,1560,0),(32,540,74),3,2.1,1.23)
    for y in (1306,1814):
        q.caja((0,y,0),(880,32,74),3,2.02,1.23)
    for x,z in [(-213,-18),(213,17)]:
        for s in (-1,1):
            q.caja((x+212*s,1560,z),(25,476,24),3,1.85,0)
            q.caja((x,1560+226*s,z),(403,24,24),2,1.83,0)
        for u,l in [(80,117),(136,64)]:
            q.trazo([(x-u,1484,z-17),(x-u+l,1484+l*1.27,z-17)],1.19,.34)
    q.caja((-10,1522,-41),(31,95,31),5,2.04,0)
    q.caja((0,1278,-73),(1034,39,236),5,2.12,1.33)
    mover(q,np.diag([880/940,1.,1.]))
    o.juntar(q,(-850,100,0))
    p=familia.maceta()
    mover(p,.73*np.eye(3))
    o.juntar(p,(-593,1397.5,-114),-13)

def modelo():
    o=Dibujo()
    cemento(o)
    obra(o)
    ventana(o)
    # Apagador de baquelita junto al vano y llaves colgadas en una alcayata.
    q=Dibujo()
    q.material='metal'
    q.caja((0,1260,-7),(91,143,14),6,2.17,1.15)
    for y in (1206,1314):
        pieza(q,[0,y,-12],-Z,[(0,4),(5,4)],1.53)
    q.caja((0,1260,-19),(43,56,16),4,2.08,1.2)
    q.caja((0,1260,-30),(29,36,8),4,1.81,0)
    pieza(q,[184,1332,0],-Z,[(0,6),(32,6),(37,10),(44,9)],1.92)
    banda(q,[184,1298,-25],'z',29,3,1.82)
    for x,a,z in [(180,27,-24),(193,-8,-33),(185,-36,-45)]:
        m=rot(Z,a)
        c=np.array([x,1253,z])
        pieza(q,c,Z,[(-4,19),(4,19)],1.9)
        q.trazo(aro(c+7*Y-5*Z,6,'z',26),1.28,0,-Z)
        pts=np.array([[-7,-13],[-7,-81],[2,-89],[10,-78],[5,-72],[12,-66],
                [5,-58],[9,-51],[6,-45],[6,-13]]) @ m[:2,:2]
        perfil(q,c,'z',pts,5,1.93)
    o.juntar(q,(-M,0,-1850),-90)
    o.juntar(familia.papalote(),(6,1676,0))
    o.juntar(familia.sombrero(),(-1070,970,0))
    o.juntar(familia.manguera(),(M,1293,-1476),90)
    return o
