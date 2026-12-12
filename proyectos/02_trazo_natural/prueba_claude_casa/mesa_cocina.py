"""Mesa chica de cocina con mantel de hule, el tortillero y el salero. mm, Y arriba,
centro en x=0, z=0.

El hule es más tieso que la tela: no se pliega en muchos pliegues, cae en curvas anchas y en
cada esquina sobra material que se junta en un solo doblez en diagonal, más largo.
El tortillero espera las tortillas que se están calentando en el comal.
"""
from tinta import Dibujo, curva, aro, np, pi
from blandos import gauss

W,D,H=800,600,760     # cubierta
CAIDA=150             # cuánto cuelga el hule en los lados

def mesa(o):
    # Cubierta de pino con canto suavizado; faldón metido; patas que se afinan.
    o.caja((0,H-13,0),(W,26,D),6,2.7,1.4,bisel=5)
    for z in (-D/2+40,D/2-40):
        o.caja((0,H-26-38,z),(W-110,76,20),3,2.3,0,vertical=False)
    for x in (-W/2+40,W/2-40):
        o.caja((x,H-26-38,0),(20,76,D-110),3,2.3,0,vertical=False)
    for sx in (-1,1):
        for sz in (-1,1):
            def afinar(p):
                f=np.clip((-p[...,1]+(H-26)/2-60)/(H-140),0,1)
                p[...,0]*=1-.25*f
                p[...,2]*=1-.25*f
                return p
            o.caja((sx*(W/2-45),(H-26)/2,sz*(D/2-45)),(42,H-26,42),4,2.6,1.4,deformar=afinar,div=6)

def mantel(o):
    """Hule sobre la mesa: arriba plano, en los lados cae casi derecho y en las esquinas el
    sobrante se junta en un doblez que sale en diagonal y cuelga más."""
    yt=H+1.2
    n=90
    a=np.linspace(-1,1,n)
    U,V=np.meshgrid(a,a)
    o.superficie(hule(U*(W/2+CAIDA),V*(D/2+CAIDA)),2.45)
    # Un doblez por esquina: sigue la diagonal del sobrante, 3 mm por fuera del hule.
    for sx in (-1,1):
        for sz in (-1,1):
            d=np.linspace(18,CAIDA,24)
            p=hule(sx*(W/2+d),sz*(D/2+d))
            fuera=np.array([sx,0,sz])/np.sqrt(2)
            o.trazo(p+3*fuera,1.25,(.15,.5))
    # (Pasada 2: sin esta línea el hule de arriba y el que cuelga eran una sola hoja plana.)
    # El canto de la mesa marcado en el hule: cuatro tramos que no llegan a las esquinas,
    # donde el hule se redondea.
    for sx,sz,ax in ((0,-1,'x'),(0,1,'x'),(-1,0,'z'),(1,0,'z')):
        t=np.linspace(-1,1,40)*((W/2-50) if ax=='x' else (D/2-50))
        if ax=='x':
            p=hule(t,np.full(40,sz*(D/2+3)))+np.array([0,1.5,sz*2.5])
        else:
            p=hule(np.full(40,sx*(W/2+3)),t)+np.array([sx*2.5,1.5,0])
        o.trazo(p,1.3,(.12,.12))
    # Las marcas del doblez de cuando venía empacado: dos rayas finas que cruzan el hule.
    xs=np.linspace(-W/2+30,W/2-30,40)
    o.trazo(np.c_[xs,np.full(40,yt+1.4),np.full(40,6.)+2*np.sin(xs/90)],.8,(.2,.2))
    zs=np.linspace(-D/2+30,D/2-30,30)
    o.trazo(np.c_[np.full(30,-4.)+2*np.sin(zs/80),np.full(30,yt+1.4),zs],.8,(.2,.2))

def hule(X,Z):
    """Dónde queda cada punto del hule extendido (X, Z) ya puesto sobre la mesa."""
    yt=H+1.2
    X,Z=np.broadcast_arrays(np.asarray(X,float),np.asarray(Z,float))
    dx=np.clip(np.abs(X)-W/2,0,None)
    dz=np.clip(np.abs(Z)-D/2,0,None)
    # Lados: lo que pasa de la orilla baja; queda a 4 mm del canto (el hule se separa).
    sep=4+6*np.clip(np.maximum(dx,dz)/CAIDA,0,1)**2
    xx=np.where(dx>0,np.sign(X)*(W/2+sep),X)
    zz=np.where(dz>0,np.sign(Z)*(D/2+sep),Z)
    # Esquina: el material de las dos direcciones se junta y sale en diagonal.
    esquina=np.sqrt(dx*dz)/CAIDA
    xx=xx+np.sign(X)*22*esquina**1.1
    zz=zz+np.sign(Z)*22*esquina**1.1
    caida=np.hypot(dx,dz)
    # La caída se curva al principio (el hule no dobla en ángulo recto) y el sobrante de la
    # esquina hace que esa punta baje más.
    yy=yt-np.where(caida>0,caida-6*(1-np.exp(-caida/14)),0)
    # Ondas anchas y pocas en los lados largos, distintas de un lado al otro.
    onda=(9*np.sin(X/150+.7)*(Z<0)+7*np.sin(X/190+2.1)*(Z>0))*np.clip(dz/CAIDA,0,1)**1.5
    zz=zz+np.sign(Z)*onda
    return np.stack([xx,yy,zz],axis=-1)

def tortillero(o):
    """Tortillero de plástico con tapa, esperando las tortillas."""
    x,z,y=-150,40,H+2
    o.torno(x,z,[(y,96),(y+2,102),(y+52,108),(y+56,111),(y+58,108)],2.4,[(3,1.0)],n=72)
    o.torno(x,z,[(y+56,113),(y+60,114),(y+64,110),(y+82,84),(y+90,40),(y+92,0)],2.35,n=72)
    o.torno(x,z,[(y+90,22),(y+96,24),(y+104,20),(y+106,0)],2.1,n=32)
    # Un reflejo curvo en la tapa (plástico).
    o.trazo(aro((x,y+80,z),(92,92),'y',30,200,250),.9,.4)

def salero(o):
    """Salero de vidrio con tapa de lámina: línea fina, borde doble y la sal adentro."""
    x,z,y=150,-70,H+2
    o.torno(x,z,[(y,26),(y+3,28),(y+66,30),(y+68,29),(y+68,0)],1.5,n=48)
    o.torno(x,z,[(y+66,30.5),(y+86,30.5),(y+90,26),(y+90,0)],2.2,[(1,1.0)],n=48)
    # La sal, vista a través del vidrio: su raya y un reflejo vertical.
    o.trazo(aro((x,y+30,z),(29.4,29.4),'y',40,150,390),.8,.2)
    o.trazo(np.linspace((x-22,y+12,z-20),(x-24,y+56,z-20),8),.85,.3)

def mesa_cocina(v=3):
    o=Dibujo()
    mesa(o)
    mantel(o)
    if v>1:
        tortillero(o)
        salero(o)
    return o
