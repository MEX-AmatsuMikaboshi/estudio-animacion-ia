"""Trastero de dos cuerpos con cajones y hojas batientes."""
from taller import *
from loza import plato,taza,sopera,tazon
VISTAS=[(-6,10),(-36,12),(32,24)]
PAPEL=dict(tam=(1800,2120),lado=1940,grosor=1.07)
BALDAS=[866,1142,1440]

def perilla(o,x,y,z):
    o.material='metal'
    pieza(o,[x,y,z],-Z,[(0,16),(5,16),(10,9),(22,9),(29,18),(37,18),(43,10),(44,2)],2.15)
    o.material='madera'

def puerta(o,s):
    q=Dibujo()
    # El origen está en la línea de la bisagra.
    for x in [32,484]:
        q.caja((-s*x,1324,0),(64,1004,39),5,2.23,1.05,vertical=False)
    for y in [847,1788]:
        q.caja((-s*258,y,0),(388,50 if y<900 else 76,39),4,2.14,1.02,vertical=False)
    q.material='paño'
    q.caja((-s*258,1311,-4),(394,892,6),2,1.5,0)
    q.material='madera'
    for x in [72,444]:
        q.trazo([(-s*x,884,-8),(-s*x,1741,-8)],1.1,.02,-Z)
    for y in [884,1741]:
        q.trazo([(-s*72,y,-8),(-s*444,y,-8)],1.1,0,-Z)
    # Reflejo incompleto del marco de la ventana. Reservar el centro para las piezas.
    if s>0:
        q.trazo([(-408,1534,-10),(-408,1698,-10),(-314,1698,-10)],1.28,(.35,.28),-Z)
        q.trazo([(-392,1641,-10),(-392,1684,-10),(-323,1684,-10)],1.02,.3,-Z)
    else:
        q.trazo([(129,1320,-10),(129,1411,-10),(227,1411,-10)],1.21,.28,-Z)
    for y in (990,1650):
        q.material='metal'
        pieza(q,[0,y,-16],Y,[(-43,8),(-36,11),(-30,8),(30,8),(35,11),(43,8)],2.04,[(3,1.15)])
        q.caja((-s*14,y,-21),(27,49,5),2,1.61,0)
    perilla(q,-s*487,1191+4*s,-19)
    # Una veta cruza la tabla superior, la otra gira al llegar a un nudo.
    if s<0:
        q.gesto([(92,1806,-20),(232,1803,-20),(339,1807,-20),(411,1806,-20)],1.1,.42,-Z)
    else:
        q.gesto([(-30,1722,-20),(-24,1513,-20),(-37,1390,-20),(-27,1197,-20)],1.15,.4,-Z)
    o.juntar(q,(s*522,0,-158),-s*(16 if s<0 else 0))

def bajo(o):
    for s in [-1,1]:
        for z in [-194,155]:
            o.torno(s*478,z,[(0,32),(7,34),(22,27),(46,40),(65,39),(79,32),(88,41)],2.52,[(1,1.14)],48,suave=True)
    for y,h,w,d,z in [(102,47,1115,481,-19),(776,50,1158,507,-24),(810,20,1119,427,0)]:
        o.caja((0,y,z),(w,h,d),10,2.46,1.27,vertical=False)
    o.caja((0,433,-9),(1074,642,448),6,2.41,1.16)
    for s in [-1,1]:
        x=s*255
        o.caja((x,365,-245),(496,449,29),7,2.14,1.16,vertical=False)
        o.caja((x,365,-266),(360,325,20),9,1.81,1.08,vertical=False)
        perilla(o,s*39,528-s*2,-258)
        z=-260 if s==-1 else -282
        o.caja((x,675,z+21),(495,127,45),6,2.1,1.26,vertical=False)
        o.caja((x,674,z-4),(433,83,11),5,1.73,0)
        o.material='metal'
        for i in [-1,1]:
            pieza(o,[x+i*68,682,z-8],-Z,[(0,15),(6,15),(12,8),(28,8)],1.9)
        o.tubo(curva([(x+u,682+v,z-32) for u,v in [(-68,0),(-59,-26),(0,-31),(58,-26),(68,0)]]),6,1.86,eje=Z)
        o.material='madera'
        n=84*s if s==1 else -32
        o.gesto([(x-n,241+58*s,-277),(x-n*.91,332,-277),(x-n*1.15,428+s*41,-277),(x-n,492,-277)],1.12,.41,-Z)

def surtir(o):
    o.apoyos=[]
    def guardar(n,nivel,x,z,q,ang=0):
        p=nube(q)
        v=BALDAS[nivel]-p[:,1].min()
        ini=len(o.formas)
        o.juntar(q,(x,v,z),ang)
        o.apoyos.append((n,nivel,ini,len(o.formas)))
    guardar('sopera',0,-217,6,sopera(),3)
    q=Dibujo()
    for k in range(4):
        q.juntar(plato([120,119,117,113][k]),([0,-4,6,1][k],k*14,k-2))
    q.juntar(tazon(0),(1,57,-4))
    guardar('llanos',0,224,4,q)
    for i,x in enumerate([-372,-215,-76,119]):
        guardar('taza'+str(i),1,x,-57+i*11,taza(i),[18,-144,69,-12][i])
    q=Dibujo()
    for k in range(3):
        q.juntar(tazon(k),(k-3,27*k,2*k))
    guardar('tazones',1,333,10,q)
    for s in [-1,1]:
        q=plato(134 if s==-1 else 122,int(s==1),True)
        mover(q,rot(X,-77))
        guardar('fuente'+str(s),2,s*249,90,q,3*s)
        o.caja((s*249,1461,37),(188,22,24),6,1.68,0)

def modelo():
    o=Dibujo()
    bajo(o)
    o.caja((0,1325,182),(1040,1024,21),4,2.14,0)
    for s in [-1,1]:
        o.caja((s*502,1325,23),(42,1024,319),5,2.4,1.22)
    o.caja((0,841,21),(966,50,311),5,2.04,0)
    for y in BALDAS[1:]:
        o.caja((0,y-12,31),(963,24,295),3,1.9,1,vertical=False)
    for y,h,w,d in [(1846,29,1074,390),(1873,27,1108,417),(1903,41,1157,454)]:
        o.caja((0,y,0),(w,h,d),7,2.39,1.18,vertical=False)
    surtir(o)
    for s in [-1,1]: puerta(o,s)
    return o
