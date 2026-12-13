"""Patio de servicio. Muros, vano lateral, piso y coladera en milímetros."""
from oficio import Dibujo,pieza,tubo,aro,curva,pi,np
from tinta import anillo
ANCHO=3560
FONDO=2220
M=ANCHO//2
ALTO=3020
REJILLA=(-365,-1042)

def piso(o):
    o.material='muro'
    o.superficie([[(-M,0,0),(M,0,0)],[(-M,0,-FONDO),(M,0,-FONDO)]],1.88)
    # Losas con cortes en las paredes. Perder algunas juntas hacia el paso.
    X=[-M,-1483,-1039,-597,-155,291,737,1184,1626,M]
    Z=[0,-354,-803,-1270,-1732,-2177,-FONDO]
    def junta(i,j):
        return (X[i]+(0 if i in (0,9) else 2.5*np.sin(i*28+j*4)),.5,
                Z[j]+(0 if j in (0,6) else 1.9*np.sin(i*3+j*12)))
    for j in range(1,6):
        for i in range(9):
            if j==4 and i in (4,5): continue
            if j==3 and i in (5,6): continue
            o.trazo([junta(i,j),junta(i+1,j)],1.15 if j!=5 else 1.43,.002)
    for i in range(1,9):
        for j in range(6):
            if j in [3,4] and i==5: continue
            if j in [2,3] and i==6: continue
            o.trazo([junta(i,j),junta(i,j+1)],1.1,.006)
    # Dos esquinas saltadas allí donde ya hay una junta.
    for i,j,dx,dz in [(3,3,35,27),(7,4,-39,-34)]:
        x,y,z=junta(i,j)
        o.trazo([(x,y,z+dz),(x+dx*.35,y,z+dz*.75),(x+dx*.61,y,z+dz*.29),(x+dx,y,z)],1.32,.04)
    o.material="metal"
    x,z=REJILLA
    o.caja((x,1,z),(151,2,151),8,2.31,0)
    o.trazo(aro((x,2.7,z),60),1.86,.0)
    for j in [-34,-1,32]:
        ancho=np.sqrt(52**2-j*j)
        tr=anillo(2*ancho,12,4.85,6)
        o.trazo(np.c_[x+tr[:,0],2.8+tr[:,0]*0,z+j+tr[:,1]],1.48,0)

def muro(o):
    o.material='muro'
    def paño(a,b,y=0,h=ALTO):
        o.superficie([[(a[0],y,a[1]),(b[0],y,b[1])],[(a[0],h,a[1]),(b[0],h,b[1])]],1.8)
    paño((-M,0),(M,0))
    paño((M,0),(M,-FONDO))
    paño((-M,0),(-M,-859))
    paño((-M,-1936),(-M,-FONDO))
    paño((-M,-859),(-M,-1936),0,1160)
    paño((-M,-859),(-M,-1936),2205,ALTO)
    # La esquina de obra y el hueco son continuos. Sólo se entinta la esquina.
    from oficio import unir
    unir(o,1,1.8)
    for k in [-1,1]:
        o.trazo([(k*M,0,0),(k*M,ALTO,0)],1.62,0)
    # Rodapié sólo donde el muro no tiene recubrimiento.
    for k in (-1,1):
        o.caja((k*(M-6),51,-FONDO/2),(12,102,FONDO),3,1.88,0)
        o.trazo([(k*(M-13),89,0),(k*(M-13),89,-FONDO)],1.37,.012)
    o.caja((-990,51,-6),(1580,102,12),3,2.18,0)
    o.caja((1330,51,-6),(900,102,12),3,2.18,0)
    # Sólo la zona de agua se reviste. Todas las juntas terminan en un encuentro.
    izq,der=-200,880
    o.trazo([(izq,0,-.6),(izq,1297,-.6),(der,1297,-.6),(der,0,-.6)],1.72,.004)
    for h in [165,392,613,801,991,1284]:
        o.trazo([(izq,h,-.6),(-6,h+.71,-.6),(718,h-1,-.6),(der,h,-.6)],1.44 if h>1200 else 1.02,.008)
    for j,x in enumerate([13,229,445,715]):
        o.trazo([(x,0,-.75),(x+np.cos(j)*1.1,635,-.75),(x,1284,-.75)],1.03,.012)
    # Dos losetas perdieron una esquina al ras del encuentro.
    o.trazo([(446,1011,-1),(454,1004,-1),(458,995,-1),(467,991,-1)],1.19,.06)
    o.trazo([(8,1284,-1),(11,1277,-1),(21,1273,-1),(34,1284,-1)],1.22,.04)
    # El frente abierto deja visibles los dos cantos de la entrada.
    for k in (-1,1):
        o.caja(((M+502)*k,ALTO/2,-FONDO+65),(1030,ALTO,123),3,1.9,0)
        o.caja(((M-43)*k,ALTO/2,-FONDO+46),(86,ALTO,92),6,2.69,1.55)
        o.caja(((M-89)*k,ALTO/2,-FONDO+20),(24,ALTO,40),4,2.37,1.36)

def maceta():
    o=Dibujo()
    o.material="barro"
    o.torno(0,0,[(0,63),(9,65),(107,86),(113,94),(136,94),(141,89),(141,79),(121,76)],
            2.66,[(1,1.55),(3,1.78),(6,1.38)])
    o.trazo(aro((0,89,0),83),1.45,0)
    o.material="hoja"
    # Hojas carnosas, unas erguidas y las más viejas caídas hacia la ventana.
    ramas=[(-90,356,20,61),(-185,196,2,85),(71,323,25,42),(157,177,40,83),
           (-95,89,-102,123),(-22,245,-75,72),(138,92,-98,133),(38,155,-113,101),(109,237,-44,84)]
    for i,(x,y,z,h) in enumerate(ramas):
        t=np.linspace(0,1,75)[:,None]
        v=np.array([z,0.,-x])
        v/=np.linalg.norm(v)
        a=np.array([x,0,z])*(.08+.92*t**1.35)+(122+np.sin(pi*t)*h+t*(y-122))*[0,1,0]
        ancho=(23+4*(i%3))*np.sin(t**1.22*pi)**.86
        ancho2=ancho*([0,.61,0]+v)
        o.superficie([a-ancho2,a+ancho*[0,.26,-.35],a+ancho2],2.14)
        if i in (2,4,6,7):
            o.trazo((a+ancho*[0,.30,-.37])[14:56],1.27,.36)
    return o

def ventana(o):
    p=Dibujo()
    p.material='metal'
    for x in (-518,518):
        p.caja((x,1682,0),(41,1045,81),4,2.46,1.38)
    for y in (1182,2183):
        p.caja((0,y,0),(1005,44,81),4,2.46,1.36)
    for i,x in enumerate([-247,233]):
        z=-23+42*i
        for xx in (x-238,x+238):
            p.caja((xx,1682,z),(30,961,25),2,2.12,0)
        for y in (1221,2143):
            p.caja((x,y,z),(456,34,25),3,2.02,0)
    for x,y,l,z in [(-411,1535,181,-38),(-310,1574,95,-38),(176,1920,76,6)]:
        p.trazo([(x,y,z-1),(x+l*.84,y+l,z-1)],1.46,.32)
    p.caja((-10,1651,-46),(34,150,37),7,2.39,0)
    p.material='madera'
    p.caja((0,1150,-63),(1168,45,243),6,2.64,1.57)
    p.juntar(maceta(),(154,1172.5,-94),7)
    o.juntar(p,(-M,0,-1397.5),-90)

def modelo():
    o=Dibujo()
    piso(o)
    muro(o)
    ventana(o)
    return o
