"""Silla de Astra 6.3, copiada TAL CUAL de prueba_astra_objetos/comedor.py (asiento y silla,
líneas 5 a 121) y, de prueba_astra_objetos/recamara.py, las funciones gauss y veta que usa.
Lo copió copiar_refri.py; generar.py comprueba que la geometría sea idéntica.
"""
from tinta import Dibujo, anillo, aro, curva, np, pi

def gauss(t):
    return np.exp(-t*t)

def veta(o,origen,eje,lateral,largo,alto=1.,peso=1.15):
    def hacer(pts,w):
        v=curva(pts)
        o.trazo(origen+v[:,0,None]*largo*np.array(eje)+v[:,1,None]*alto*np.array(lateral),w,.38)
    hacer([(0,0),(.34,1),(.59,4),(.75,3.1),(1,2.7)],peso)
    hacer([(.19,-2),(.31,-2.1),(.59,.3),(.75,.4)],peso*.91)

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

