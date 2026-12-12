"""Mesa de centro de madera con entrepaño. mm, Y arriba; el lado del sofá es +Z.

Encima, la tarea del niño: un cuaderno cosido abierto y un lápiz. Abajo, revistas viejas.
"""
from tinta import Dibujo, curva, aro, np, pi
from blandos import gauss

ALTO=432

def veta(o,origen,eje,lateral,largo,peso=1.05):
    # Dos rayas cortas que se abren alrededor de un nudo imaginario; no se repiten.
    def hacer(pts,w):
        v=curva(pts)
        o.trazo(np.asarray(origen)+v[:,0,None]*largo*np.asarray(eje)+v[:,1,None]*np.asarray(lateral),w,.38)
    hacer([(0,0),(.3,1.5),(.55,4.5),(.78,3.4),(1,2.9)],peso)
    hacer([(.18,-2.4),(.36,-2.2),(.6,.2),(.74,.5)],peso*.88)

def armazon(o,v):
    # Cubierta con canto suavizado, un poco volada sobre el faldón.
    o.caja((0,ALTO-14,0),(1050,28,560),10,2.75,1.6,bisel=7)
    # Faldón en los cuatro lados, metido 28 mm.
    for z in (-238,238):
        o.caja((0,ALTO-28-36,z),(900,72,22),3,2.3,1.25,vertical=False)
    for x in (-463,463):
        o.caja((x,ALTO-28-36,0),(22,72,410),3,2.3,1.25,vertical=False)
    # Patas que se afinan hacia el piso; las cuatro pisan el mismo plano.
    for sx in (-1,1):
        for sz in (-1,1):
            def afinar(p):
                f=np.clip((-p[...,1]+(ALTO-28)/2-40)/(ALTO-110),0,1)
                p[...,0]*=1-.32*f
                p[...,2]*=1-.32*f
                return p
            o.caja((sx*478,(ALTO-28)/2,sz*240),(44,ALTO-28,44),5,2.7,1.55,deformar=afinar,div=6)
    # Entrepaño sobre dos travesaños.
    for x in (-478,478):
        o.caja((x,96,0),(26,34,436),3,2.2,1.2,vertical=False)
    o.caja((0,122,0),(930,18,452),4,2.45,1.35,vertical=False)
    if v>1:
        # Sin vetas: en el cuarto se leían como rayones. La madera la dicen el canto y las patas.
        # Roce de zapatos en el travesaño del lado del sofá.
        for i,dx in enumerate((0,9,21)):
            o.trazo([(-478+13.6,90+i*3,60+dx),(-478+13.6,99+i*2,96+dx*1.3)],1.1,.25)

def cuaderno(o,v):
    """Cuaderno cosido abierto: el lomo se hunde y las hojas suben antes de aplanarse."""
    a=Dibujo()
    W,D=205,272
    a.caja((0,1,0),(2*W+8,2,D+6),3,2.0,0,bisel=1)
    for s,(alto,cola) in ((-1,(7.,4.)),(1,(5.,6.))):
        xs=np.r_[np.linspace(0,W,46),W+.8,W+1.6]
        z=np.linspace(-D/2,D/2,40)
        X,Z=np.meshgrid(xs,z)
        def y_hoja(x,z):
            y=2+alto*(1-np.exp(-x/22))+cola*(x/W)**5
            # La esquina de abajo se levanta: la hoja ya se usó.
            y=y+7*np.clip((x-W*.8)/(W*.2),0,1)**2*np.clip((-z-D*.25)/(D*.25),0,1)**2*(s>0)
            return y
        Y=y_hoja(np.minimum(X,W),Z)
        Y=np.where(X>W+1,2.,Y)
        P=np.stack([s*X,Y,Z],axis=-1)
        a.superficie(P,1.9)
        # Canto de las hojas: dos rayas que no llegan a las esquinas.
        for f in (.35,.7):
            zz=np.linspace(-D/2+14,D/2-18,30)
            yy=2+f*(y_hoja(W,zz)-2)
            a.trazo(np.c_[np.full(30,s*(W+1.9)),yy,zz],.9,.15)
    if v>1:
        # Letra de niño: palabras de largo distinto, renglones que se van chuecos.
        def renglon(x0,z,largo,lado,k):
            x=x0
            j=0
            while x<x0+largo:
                L=(18,31,12,24,40,15,27)[(k*3+j)%7]
                L=min(L,x0+largo-x)
                if L>6:
                    xs=np.linspace(x,x+L,max(8,int(L/1.6)))
                    f=(.9+.35*np.sin(k*1.7+j))
                    zz=z+(x-x0)*.025*(k%3-1)+f*(1.4*np.sin(xs*1.9+j)+.8*np.sin(xs*.83+k))
                    y=2+(7 if lado<0 else 5)*(1-np.exp(-np.abs(xs)/22))+(4 if lado<0 else 6)*(np.abs(xs)/W)**5+.7
                    a.trazo(np.c_[lado*xs,y,zz],.8,.18)
                x+=L+6
                j+=1
        for k,(z,largo) in enumerate(((-96,150),(-74,162),(-51,128),(-29,155),(-6,96),(17,140),(40,70))):
            renglon(28,z,largo,-1,k)
        for k,(z,largo) in enumerate(((-96,140),(-74,88))):
            renglon(24,z,largo,1,k+7)
    return a

def lapiz(o):
    a=Dibujo()
    L=150
    # Cuerpo de seis caras, punta afilada y goma con su casquillo.
    a.tubo(np.linspace((-L/2,0,0),(L/2,0,0),12),3.7,1.7,6,eje=(0,1,0))
    a.trazo([(-L/2+4,3.2,1.85),(L/2-4,3.2,1.85)],.85,.1)
    a.torno(0,0,[(0,3.7),(10,2.6),(19,.9),(21,.2)],1.6,[(1,.8)],n=24,
            transformar=lambda p: np.stack([L/2+p[...,1],p[...,0]*0+p[...,2]*0+p[...,0],p[...,2]],axis=-1))
    a.torno(0,0,[(0,3.9),(9,3.9),(10,3.6),(17,3.4),(19,2.4)],1.6,[(0,1.),(1,1.)],n=24,
            transformar=lambda p: np.stack([-L/2-p[...,1],p[...,0],p[...,2]],axis=-1))
    return a

def revistas(o):
    for i,(ang,dx,dz) in enumerate(((3,0,0),(-8,14,-10),(5,-8,6))):
        a=Dibujo()
        a.caja((0,0,0),(214,5,280),2,1.8,0,bisel=1)
        a.trazo([(-104,2.7,-136),(-104,2.7,136)],1.,.15)
        o.juntar(a,(160+dx,131+3+i*5.4,-20+dz),ang)

def taza(o):
    """Encargo 36. Taza de loza con café a la mitad: borde redondo, asa que sale y regresa."""
    a=Dibujo()
    # Por fuera sube casi recta, da la vuelta al labio y baja por dentro hasta el café.
    a.torno(0,0,[(0,33),(2,37.5),(6,39.5),(88,41),(92,40.6),(94,38.8),(91,37),(60,36),(60,0)],
            2.25,n=72)
    asa=curva([(38,80),(54,82),(62,66),(60,44),(50,30),(38,26)],40)
    a.tubo(np.c_[asa[:,0],asa[:,1],np.zeros(len(asa))],np.linspace(6,5,40),2.1,12,eje=(0,0,1))
    return a

def control(o):
    """Encargo 36. El control de la tele: lo dejan donde se sientan."""
    a=Dibujo()
    a.caja((0,9,0),(48,18,172),11,2.15,0,bisel=7)
    y=18.6
    a.trazo(aro((0,y,-66),5.5,'y',28),1.0,0)
    a.trazo(aro((0,y,-22),14,'y',40),1.05,0)
    for k in range(3):
        for j in (-1,0,1):
            z=16+k*17
            a.trazo([(j*13-4,y,z),(j*13+4,y,z)],1.0,.2)
    return a

def mesa_centro(v=3):
    o=Dibujo()
    armazon(o,v)
    if v>1:
        c=cuaderno(o,v)
        o.juntar(c,(170,ALTO,90),-7)
        l=lapiz(o)
        o.juntar(l,(250,ALTO+13,40),-38)
        revistas(o)
        # Encargo 36: la taza de quien ayuda con la tarea y el control, del lado del sofá.
        # El asa hacia la izquierda: se ve de perfil desde las dos cámaras.
        o.juntar(taza(o),(-190,ALTO,-40),128)
        o.juntar(control(o),(-390,ALTO,170),28)
    return o
