"""Silla de comedor con respaldo curvo y tapizado fijo. Refrigerador de dos puertas."""
from tinta import Dibujo, anillo, aro, curva, np, pi
from recamara import veta, gauss

def asiento(o):
    # Secciones del tapizado. Menos ancho atrás para librar los postes.
    def funda(x,z,y):
        x,z,y=np.broadcast_arrays(x,z,y)
        pinch=gauss((abs(x)-194)/23)*gauss((z+182)/56)
        h=y-.012*(z+195)-4.1*pinch*gauss((y-453)/15)
        h-=7*gauss((x-24)/116)*gauss((z-11)/124)*gauss((y-471)/16)
        x=x*(1-.00029*(z+200))
        return np.stack([x,h,z-19+2.1*pinch],axis=-1)
    def forma(p):
        p[...,0]*=1-.00029*(p[...,2]+200)
        p[...,1]-=.012*(p[...,2]+195)
        return p
    o.caja((0,408,-19),(445,19,403),34,2.5,1.65,deformar=forma,div=16,bisel=5)
    secciones=[]
    for y,d in [(416,16),(418,7),(422,2.6),(428,1),(435,0),(439,2),(443,1.6),
                (448,4),(453,9),(458,19),(463,34),(467,55),(470,89),(471,122),(471,161),(470,195)]:
        x,z=anillo(448-2*d,403-2*d,max(3,41-.47*d),16,34).T
        secciones.append(funda(x,z,y))
    o.superficie(secciones,2.93,True,True)
    for i,w in [(5,1.93),(6,1.03)]:
        o.trazo(np.vstack([secciones[i],secciones[i][0]]),w,0)
    # Tensión en las curvas del vivo y marcas cortas donde se comprime el asiento.
    for k in (-1,1):
        for j in (0,6,9,17):
            q=np.linspace(0,1,28)
            t=.4+.022*j+.14*q
            x=k*(183+(40-10*q)*np.cos(t))
            z=-160-(40-10*q)*np.sin(t)
            o.trazo(funda(x,z,442+12*q),1.52,.23)
    for a,b in ((-175,-103),(48,104),(-86,-44)):
        q=np.linspace(0,1,35)
        o.trazo(funda(a+(b-a)*q,-195-2*np.sin(q*pi),453-1.3*np.sin(q*pi)),1.35,.4)
    for k in (-1,1):
        for j in ([8,19,49] if k>0 else [4,20]):
            q=np.linspace(0,1,44)
            x=k*(175-j-q*(28+.3*j))
            z=-193+q*(32 if j<18 else 18)+8*q*q
            y=455+14*np.sqrt(q)
            o.trazo(funda(x,z,y+1.4),1.68,.37)
    for k,h in [(1,81),(-1,61)]:
        o.trazo(funda(219*k,np.linspace(-113,h,40),449),1.37,.38)

def silla(v=1):
    o=Dibujo()
    # Las traseras cambian de inclinación cerca de la caja bajo el asiento.
    def zpost(y):
        return 190+.00023*(y-370)**2+.039*(y-395)
    for s in (-1,1):
        def tras(p):
            y=p[...,1]+417
            p[...,2]*=1-.25*np.clip((331-y)/320,0,1)
            p[...,2]+=zpost(y)
            p[...,0]*=1-.25*np.clip((328-y)/328,0,1)
            p[...,0]+=s*(166+.041*np.abs(y-401))
            return p
        o.caja((0,417,0),(37,834,43),7,2.74,1.62,deformar=tras,div=35)
        def delantera(p):
            d=np.clip((141-p[...,1])/342,0,1)
            p[...,0]=p[...,0]*(1-.36*d)+s*15*d
            p[...,2]=p[...,2]*(1-.29*d)-15*d
            return p
        o.caja((s*188,201,-184),(42,402,43),6,2.8,1.79,deformar=delantera,div=11)
        def costado(p):
            p[...,0]-=s*p[...,2]*.055
            return p
        o.caja((s*178,367,-1),(22,67,363),4,2.4,1.47,deformar=costado,div=5)
        # Unión en H. Los extremos se pierden dentro de la pata.
        p=np.linspace((s*196,163,-187),(s*174,163,193),27)
        o.tubo(p,np.interp(np.linspace(0,1,27),[0,.06,.5,.94,1],[11.2,12.3,11,12.3,11.2]),
               2.47,28,eje=(0,1,0),aros=[(2,1.31),(-3,1.31)])
        o.trazo(aro((s*188,362,-205.55),4.5,'z'),1.42,0)
        y=np.linspace(484,719,76)
        o.trazo(np.c_[s*(166+.041*(y-401)+7),y,zpost(y)-21.5],1.24,.31)
    o.tubo(np.linspace((-184,163,-35),(184,163,-35),20),10.8,2.38,eje=(0,1,0))
    for j in (0,2.8,4.1):
        o.gesto([(-81+j,169-j,-45+j*.8),(-51+j,170-j,-44-j*.7),(-35+j*4,170-j,-44-j*.65)],1.31,.26)
    o.caja((0,364,-183),(343,75,25),4,2.6,1.52,div=14,
           deformar=lambda p: p+np.stack([p[...,0]*0,
                     12*gauss(p[...,0]/124)*(.5-p[...,1]/75),p[...,0]*0],axis=-1))
    veta(o,(-154,368,-195.5),(1,0,0),(0,1,0),117,1.41,1.2)
    o.caja((0,362,183),(320,62,23),4,2.4,1.44)
    asiento(o)
    # El respaldo se abre al subir. Las paletas se curvan hacia la espalda.
    def respaldo(p):
        x,y,z=p[...,0],p[...,1],p[...,2]
        z+=zpost(y)+31*(1-(x/191)**2)
        return p
    def traviesa(p):
        q=p.copy()
        q[...,1]+=543+9*(1-(p[...,0]/165)**2)
        return respaldo(q)
    o.caja((0,0,0),(323,34,27),5,2.45,1.51,deformar=traviesa,div=25)
    for s in (-1,0,1):
        def paleta(p):
            y=p[...,1]+668
            p[...,0]=p[...,0]*(.84+.22*((y-640)/108)**2)+s*(81+.066*(y-650))
            p[...,2]-=9*gauss((y-647)/63)
            p[...,1]=y
            return respaldo(p)
        o.caja((0,0,0),(52 if s else 67,226,18),6,2.48,1.31,deformar=paleta,div=31)
        if s!=1:
            p=curva([(7,-71,-9.05),(9,-20,-9.05),(8,43,-9.05),(11,91,-9.05)])
            o.trazo(paleta(p),1.3,.25)
    def cresta(p):
        q=p.copy()
        q[...,1]+=803+26*np.cos(q[...,0]*pi/445)+.06*p[...,1]*np.cos(q[...,0]*pi/445)
        q[...,2]-=8
        return respaldo(q)
    o.caja((0,0,0),(419,94,49),16,2.96,1.77,bisel=10,deformar=cresta,div=39)
    for lo,hi,h in [(-187,-99,29),(-89,152,28),(-137,-50,-22),(83,172,-22)]:
        x=np.linspace(lo,hi,60)
        o.trazo(cresta(np.c_[x,h+1.72*np.sin(x/40),x*0-24.6]),1.54,.29)
    for x in [-182,182]:
        o.trazo(cresta(aro((x,0,-24.55),5.1,'z')),1.65,0)
    return o

def frente(x):
    return -392+17*(x/339)**2

def iman(o,x,y,r):
    def plano(p):
        return np.stack([x+p[...,0],y+p[...,2],frente(x)-p[...,1]],axis=-1)
    o.torno(0,0,[(-1,r*.83),(4,r),(11,r),(15,r*.89),(17,r*.67)],2.3,
            [(3,1.52)],transformar=plano)
    o.trazo(plano(aro((0,17.3,0),r*.56,'y',25,48,131)),1.48,.32)

def recado(o):
    # Papel desprendido abajo a la derecha. Las letras se escriben en este mismo plano.
    def papel(u,v):
        u,v=np.broadcast_arrays(u,v)
        x=84+u-v*.116
        y=1518+u*.116+v
        z=frente(x)-2-25*(np.clip((-v-44)/59,0,1)**2)*((u+124)/200)**2
        return np.stack([x,y,z],axis=-1)
    o.superficie(papel(*np.meshgrid(np.linspace(-75,75,32),np.linspace(-103,92,36))),2.24)
    iman(o,92,1591,21)
    for v in [-74,-43,-12,19]:
        o.trazo(papel(np.linspace(-71,68,25),v),.91,.1)
    letras={
    'p':[[(1,-5),(2,5),(2,11)],[(2,5),(5,11),(10,10),(10,5),(6,1),(1,2)]],
    'a':[[(9,8),(6,11),(1,8),(0,3),(3,1),(9,9),(9,2),(12,2)]],
    'n':[[(0,11),(0,1),(4,9),(9,10),(10,2),(12,1)]],
    'l':[[(4,2),(2,8),(4,18),(7,17),(4,8),(2,2),(7,1)]],
    'e':[[(0,4),(9,8),(6,11),(1,8),(1,2),(5,0),(10,3)]],
    'c':[[(8,9),(5,11),(0,7),(1,1),(7,1),(9,3)]],
    'h':[[(1,18),(0,0),(3,8),(8,10),(9,1),(12,3)]],
    's':[[(8,10),(5,11),(1,8),(7,4),(7,1),(1,1)]],
    'u':[[(1,10),(1,1),(5,1),(9,10),(9,1),(12,0)]]
    }
    for i,palabra in enumerate(('pan','leche','sal')):
        y=22-i*31
        o.trazo(papel(np.array([-58,-49]),y+6),1.94,.12)
        for j,c in enumerate(palabra):
            for trazo in letras[c]:
                u,v=curva(trazo,29).T
                o.trazo(papel(-36+j*14+u+.12*v,y+v+.76*np.sin(j*2)),2.23,.11)
    o.trazo(papel(np.array([-41,22]),np.array([23,30])),1.83,.15)
    o.trazo(papel(np.array([24,54]),np.array([-92,-80])),1.26,.34)

def nopal(o):
    # Recuerdo de cerámica esmaltada sujeto con imán.
    def penca(x,y,an,al,angulo,z):
        t=np.linspace(-pi/2,pi/2,26)
        a=np.arange(30)*pi/15
        t,a=np.meshgrid(t,a,indexing='ij')
        u=an*np.cos(t)*np.cos(a)*(1+.19*np.sin(t))
        v=al*np.sin(t)
        c,s=np.cos(angulo),np.sin(angulo)
        o.superficie(np.stack([x+u*c-v*s,y+u*s+v*c,z+8*np.cos(t)*np.sin(a)],axis=-1),2.24,True)
        for dx,dy in [(-.22,-.25),(.27,-.02),(-.16,.36)]:
            xx=x+an*dx*c-al*dy*s
            yy=y+an*dx*s+al*dy*c
            o.trazo([(xx,yy-2,z-8),(xx+1,yy+2,z-8)],1.69,.17)
    penca(201,936,25,44,.09,-397)
    penca(174,965,13,22,.69,-394)
    penca(222,976,17,28,-.52,-395)
    penca(229,1005,7,8,-.45,-395)
    o.caja((202,885,-394),(67,41,19),4,2.35,1.15,
           deformar=lambda p: p*np.stack([1+.008*p[...,1],p[...,0]*0+1,p[...,0]*0+1],axis=-1),div=4)
    o.caja((202,904,-396),(80,13,24),4,2.17,1.34)
    o.trazo([(175+9*j,883+(-1)**j*5,-403.6) for j in range(7)],1.58,.11)

def refrigerador(v=1):
    o=Dibujo()
    # Caja cerrada. El plano frontal en Z=-306 se separa de las dos puertas por el empaque.
    o.caja((0,864,20),(678,1602,652),20,2.78,1.71,bisel=11)
    def bombear(p):
        p[...,2]+=17*(p[...,0]/339)**2*np.clip((35-p[...,2])/70,0,1)
        return p
    for y,h in [(621,1100),(1431,489)]:
        o.caja((0,y,-314),(646,h-27,20),8,2.21,1.22)
        o.caja((0,y,-356),(682,h,72),26,2.96,1.61,bisel=19,deformar=bombear,div=31)
        for k in (-1,1):
            for dy,d in [(-h*.44,h*.17),(h*.11,h*.26)]:
                q=np.linspace(dy,dy+d,41)+y
                x=307*k+np.sin(q/138)*1.7
                o.trazo(np.c_[x,q,frente(x)-.29],1.39,.4)
        # Corte de luz junto al canto superior. El centro se deja blanco.
        for a,b in [(-296,-132),(171,306)]:
            x=np.linspace(a,b,57)
            o.trazo(np.c_[x,x*0+y+h/2-23,frente(x)-.4],1.47,.35)
    # Bisagras a la derecha, al lado contrario de la mano.
    o.caja((277,1671,-285),(79,25,109),15,2.5,1.44,bisel=9)
    o.torno(279,-316,[(1680,15),(1687,15),(1690,12)],1.95,[(1,1.3)])
    o.caja((276,1178,-317),(73,18,65),7,2.13,1.24)
    for y0,y1 in ((563,1095),(1257,1579)):
        x=-262
        z=frente(x)
        for y in (y0,y1):
            o.caja((x,y,z-6),(47,59,21),10,2.24,1.63,bisel=8)
        p=curva([(x,y0,z-11),(x,y0+9,z-35),(x,y0+38,z-52),
                 (x+4,y0+90,z-56),(x+8,(y0+y1)/2,z-59),
                 (x+4,y1-91,z-56),(x,y1-37,z-51),(x,y1-8,z-34),(x,y1,z-12)],124)
        r=np.interp(np.arange(124),[0,14,36,62,88,110,123],[19,18,15,16,15,18,19])
        o.tubo(p,r,2.68,36,eje=(1,0,0),aros=[(9,1.46),(-10,1.46)])
        for a,b in [(22,55),(70,102)]:
            q=p[a:b].copy()
            q[:,0]-=7
            q[:,2]-=r[a:b]*.945
            o.trazo(q,1.72,.27)
    for s in (-1,1):
        for k in (-1,1):
            o.torno(s*268,k*256,[(0,27),(7,30),(16,29),(20,21),(57,21)],2.55,[(2,1.45)])
    o.caja((0,51,0),(632,55,597),9,2.43,1.27)
    o.caja((0,51,-309),(627,52,49),10,2.43,1.41)
    for i in range(-2,3):
        for y in (40,53,66):
            a=aro((i*111,y,-334.1),(48,3.6),'z',90)
            a[:,0]=i*111+(a[:,0]-i*111)*.1+np.clip((a[:,0]-i*111)*5,-43,43)
            o.trazo(a,1.49,0)
    # Rejillas del compartimento inferior en los costados.
    for k in (-1,1):
        for i in range(5):
            y=116+18*i
            q=curva([(k*339.2,y,133),(k*339.2,y+3,146),(k*339.2,y+3,232),(k*339.2,y,248)])
            o.trazo(q,1.77,.14)
            o.trazo(q+[0,-5,0],1.10,.3)
    recado(o)
    nopal(o)
    iman(o,-84,1402,18)
    for j in range(3):
        x=np.linspace(154+j*19,219+7*j,28)
        o.trazo(np.c_[x,291-22*j+1.29*(x-155),frente(x)-.15],1.5,.28)
    return o
