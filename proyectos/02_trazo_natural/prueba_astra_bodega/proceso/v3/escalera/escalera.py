"""Tijera abierta. Los dos bastidores cargan sobre sus propios zapatos."""
from taller import *
VISTAS=[(21,8),(-60,15),(33,34)]
H=1400
def eje(y,k,s):
    u=y/H
    return np.array([k*(246-87*u),y,s*(401-359*u)])
def remache(o,p,n,r=7):
    pieza(o,p,n,[(0,r),(3,r),(5,r*.64),(5.5,r*.26)],1.59,n=20)
def modelo():
    o=Dibujo()
    o.material='metal'
    for s in [-1,1]:
        d=68 if s<0 else 47
        for k in [-1,1]:
            p=lambda y:eje(y,k,s)
            a=p(20)
            b=p(H)
            def inclinar(g):
                y=g[...,1]
                g[...,0]-=k*87*y/H
                g[...,2]-=s*359*y/H
                return g
            o.caja((a+b)/2,(29,H-20,d),3,2.45,0,deformar=inclinar)
            for j in [-1]:
                o.trazo([p(y)+[15.6*k,0,j*(d/2-6)] for y in (45,1305)],1.13,.05,k*X)
            for sign in (-1,1):
                o.trazo([p(y)+[sign*13.5,0,s*(d/2+.75)] for y in (52,1304)],1.35,.007,s*Z+sign*X)
            o.material='madera'
            o.caja(p(24),(41,48,d+15),5,2.51,1.3,deformar=inclinar)
            o.caja(p(5),(45,10,d+22),4,2.27,0)
            o.material='metal'
            for y in ([230,466,702,938,1174] if s<0 else [213,626,1180]):
                for j in ([-1,1] if s<0 else [0]):
                    remache(o,p(y)+[14*k,0,j*14],k*X)
    for i,y in enumerate([230,466,702,938,1174]):
        x,y,z=eje(y,1,-1)
        ancho=2*x-26
        o.caja((0,y+11,z),(ancho,9,84),3,2.1,1.04)
        for j in [-1,1]:
            o.caja((0,y-3,z+j*39),(ancho,25,5),2,2.21,0)
        for j in [-27,-7,13,29]:
            o.trazo([(-x+15,y+16,z+j),(x-15,y+16,z+j)],Fino(1.06,.78 if j==-7 else 0),.06)
        if i==0:
            o.trazo([(-139,y-15,z-42),(-127,y-9,z-42),(-126,y-11,z-42),(-117,y-10,z-42),
                     (-94,y-15,z-42)],1.43,.05,-Z)
        if i==1:
            for x,l in [(35,44),(24,28),(40,22)]:
                o.trazo([(x,y+16,z-33),(x+l,y+16,z-14)],Fino(1.16),.33)
        if i<2:
            for k in [-1,1]:
                a=eje(y-97,k,-1)-21*Z-k*X*15
                b=eje(y-6,k,-1)-k*X*91-24*Z
                barra(o,a,b,21,7,1.4,1.91)
                remache(o,a+k*29*X,k*X)
    for y in (213,626,1180):
        x,y,z=eje(y,1,1)
        o.caja((0,y,z),(x*2-27,31,14),2,2.05,1.2)
    for k in [-1,1]:
        a=eje(213,k,1)-(10+2.5*k)*Z-k*14*X
        b=eje(626,-k,1)-(10+2.5*k)*Z+k*14*X
        barra(o,a,b,16,4,2,1.88)
        if k==1:
            remache(o,(a+b)/2-2*Z,-Z,9)
        # Brazo de dos hojas con solape y pasador central.
        a=eje(808,k,-1)+18*k*X
        b=eje(808,k,1)+23*k*X
        c=(a+b)/2-8*Y
        for p,j in [(a,1),(b,-1)]:
            barra(o,p-j*Z*14,c+j*Z*20+(p[0]-c[0])*X,26,6,3,2.08,1.06,X)
            remache(o,p+2*k*X,k*X,8)
        remache(o,c+k*10*X,k*X,10.5)
        o.caja(c+17*Z+3*Y,(18,35,14),3,2.08,0)
        # Placa y eje bajo la bandeja.
        perfil(o,[180*k,1353,0],'x',[(-102,-26),(-77,-47),(72,-47),(89,-22),(60,52),(-68,52)],8,2.12,1.15)
        for j in (-1,1):
            remache(o,[k*184,1354,j*49],k*X,11)
    o.caja((0,1406,0),(380,38,182),14,2.5,0)
    o.caja((0,1430,0),(393,15,197),15,2.45,1.26,vertical=False)
    q=anillo(334,133,19)
    o.trazo(cerrado(np.c_[q[:,0],1438+0*q[:,0],q[:,1]]),1.58,0,Y)
    o.gesto([(x,y,-92) for x,y in [(132,1423),(122,1419),(120,1413),(117,1401),(112,1402),(112,1413),(106,1418),(97,1424)]],1.45,.04,-Z)
    for x,y,r in [(93,1415,3.1),(-41,1399,5)]:
        v=aro((x,y,-92),[r,r*.71],'z')
        v[:,1]+=r*.14*np.cos(np.arange(len(v))/3.1)
        o.trazo(v,1.18,.05,-Z)
    return o
