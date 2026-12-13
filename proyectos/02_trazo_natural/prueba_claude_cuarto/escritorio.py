"""Escritorio infantil de pino con la tarea a medias, y su silla. mm, Y arriba, frente hacia -Z
(donde se sienta el niño), centro en x=0, z=0.

La tarea: el cuaderno (el mismo modelo que el de la sala, mesa.py) con la página de la
izquierda llena y la de la derecha a medias; el lápiz encima, la goma, el sacapuntas con sus
virutas, el libro de texto abierto en la lección, el estuche abierto y la lámpara de brazo.
"""
from tinta import Dibujo, curva, aro, anillo, np, pi
from blandos import gauss
from piezas import veta, nudo, poner, ry, rx, rz, rectangulo_redondo
from mesa import cuaderno, lapiz

W,D,H=1000,550,720       # escritorio infantil [SIN VERIFICAR: medida de uso común]

def pata(o,x,z,alto,ancho=48,semilla=0):
    def afinar(p):
        f=np.clip((-p[...,1]+alto/2-80)/(alto-160),0,1)
        p[...,0]*=1-.22*f
        p[...,2]*=1-.22*f
        return p
    o.caja((x,alto/2,z),(ancho,alto,ancho),5,2.7,1.35,deformar=afinar,div=6,bisel=3.5)

def mueble(o,v):
    yt=H-22
    # Cubierta: tabla de 22 mm con el canto redondeado; vuela 20 mm.
    o.caja((0,H-11,0),(W,22,D),7,2.75,1.35,bisel=6)
    veta(o,(-380,H+.3,-150),(1,0,0),(0,0,1),300,1.5,1.15)
    nudo(o,(260,H+.3,170),(1,0,0),(0,0,1),240,1.,1.0)
    # Patas.
    for k,(sx,sz) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):
        pata(o,sx*(W/2-44),sz*(D/2-44),yt,semilla=k)
    veta(o,(-W/2+44-24.3,300,-D/2+44-10),(0,1,0),(0,0,1),180,.9,.95)
    # Faldón: atrás y a los lados; adelante sólo a la izquierda, a la derecha va el cajón.
    o.caja((0,yt-50,D/2-44),(W-136,100,20),3,2.3,0,vertical=False)
    for s in (-1,1):
        o.caja((s*(W/2-44),yt-50,0),(20,100,D-136),3,2.3,0,vertical=False)
    # (Pasada 2: entre este faldón y el cajón quedaba un hueco y se veía el de atrás.)
    o.caja((-178,yt-50,-D/2+44),(508,100,20),3,2.35,1.1,vertical=False)
    # Cajón: frente de tabla con su luz, y una jaladera de botón torneado.
    o.caja((80,yt-50,-D/2+44),(16,100,20),2,2.0,0,vertical=False)   # divisor
    fw,fh=356,88
    xd=90+fw/2
    o.caja((xd,yt-52,-D/2+44-14),(fw,fh,20),4,2.55,1.25,bisel=3)
    bx,by,bz=xd,yt-50,-D/2+44-24
    # (Pasada 2: con dos bultos del mismo tamaño se veía como un 8.)
    # (Pasada 3: de lado parecía cerradura. Ahora es un hongo: tallo corto y cabeza ancha.)
    o.torno(0,0,[(0,6),(5,6),(8,9),(11,14),(15,15),(18,13),(20,0)],2.3,suave=True,n=96,
            transformar=lambda m: np.stack([bx+m[...,0],by+m[...,2],bz-m[...,1]],axis=-1))
    veta(o,(xd-150,yt-30,-D/2+44-24.3),(1,0,0),(0,1,0),170,1.,1.0)
    # Travesaño de abajo (para poner los pies) entre las patas de los lados: gastado.
    o.caja((0,140,D/2-44),(W-136,40,22),3,2.2,1.0,vertical=False)
    if v>1:
        for k,(x,l) in enumerate(((-160,40),(-130,26),(-90,34),(40,22))):
            o.trazo([(x,152,D/2-44-11.4),(x+l,150,D/2-44-11.4)],.9,.3)

def escribir(a,pagina,renglones,ancho_pag=205):
    """Letra de niño en una página del cuaderno: palabras de largo distinto, renglones que
    se van chuecos. `pagina` es -1 (izquierda) o 1 (derecha). Lo mismo que en mesa.py,
    con otros renglones."""
    W_=ancho_pag
    for k,(z,largo,x0) in enumerate(renglones):
        x=x0
        j=0
        while x<x0+largo:
            L=(22,14,30,11,26,18,35)[(k*5+j)%7]
            L=min(L,x0+largo-x)
            if L>6:
                xs=np.linspace(x,x+L,max(8,int(L/1.6)))
                f=(.9+.35*np.sin(k*2.1+j))
                zz=z+(x-x0)*.02*(k%3-1)+f*(1.4*np.sin(xs*1.7+j)+.8*np.sin(xs*.9+k))
                y=2+(7 if pagina<0 else 5)*(1-np.exp(-np.abs(xs)/22))+(4 if pagina<0 else 6)*(np.abs(xs)/W_)**5+.7
                a.trazo(np.c_[pagina*xs,y,zz],.8,.18)
            x+=L+6
            j+=1

def tarea(o):
    yt=H
    # Cuaderno del mismo modelo que el de la sala, sin la letra de aquel.
    c=cuaderno(o,1)
    # Ejercicios numerados: la izquierda llena, la derecha hasta la mitad.
    izq=[(-110,140,24),(-88,120,40),(-66,152,24),(-44,96,40),(-22,150,24),(0,130,40),
         (22,146,24),(44,88,40),(66,150,24),(88,110,40)]
    der=[(-110,150,22),(-88,120,38),(-66,140,22),(-44,62,38)]
    escribir(c,-1,izq)
    escribir(c,1,der)
    # Números de los ejercicios en el margen: rayitas cortas con un punto.
    for k,(z,_,x0) in enumerate(izq+der):
        if x0<30:
            lado=-1 if k<len(izq) else 1
            c.trazo([(lado*(x0-12),9,z-3),(lado*(x0-12),9,z+4)],.9,.1)
    o.juntar(c,(160,yt,-50),-8)
    # Lápiz encima de la página derecha, la punta hacia donde se quedó.
    l=lapiz(o)
    o.juntar(l,(290,yt+11,-20),-28)
    # Goma: bloque con esquinas gastadas (sólo de un lado: la usa así).
    g=Dibujo()
    def gastar(p):
        p[...,1]-=4*gauss((p[...,0]-20)/12)*np.clip(p[...,1]/6,0,1)
        return p
    g.caja((0,6.5,0),(42,13,20),4,2.2,1.0,bisel=3,deformar=gastar,div=6)
    o.juntar(g,(440,yt,-200),20)
    # Sacapuntas de metal y virutas: tres rizos y migajas.
    s=Dibujo()
    s.caja((0,8,0),(26,16,18),2.5,2.2,1.0,bisel=1.5)
    s.trazo(aro((-13.2,8,0),4.2,'x',20),1.1,0)
    o.juntar(s,(445,yt,120),-12)
    for k,(x,z,r,a0) in enumerate(((420,80,9,.3),(468,150,7,2.),(405,160,6,4.))):
        t=np.linspace(0,3.4*pi,50)
        rr=r*(1-t/(4.4*pi))
        o.trazo(np.c_[x+rr*np.cos(t+a0),yt+1+.4*t,z+rr*np.sin(t+a0)*.8],1.05,(.1,.2))
    for (x,z) in ((430,60),(470,95),(395,130)):
        o.trazo([(x,yt+.8,z),(x+3,yt+.8,z+1)],1.6,0)
    # Libro de texto abierto en la lección: pastas gruesas, un recuadro con dibujo y renglones
    # de imprenta (parejos, a diferencia de la letra del niño).
    b=Dibujo()
    BW,BD=200,265
    for sd in (-1,1):
        b.caja((sd*(BW/2+2),2,0),(BW+4,4,BD+8),2,2.2,0,bisel=1.2)
        xs=np.r_[np.linspace(0,BW,40)]
        z=np.linspace(-BD/2,BD/2,30)
        X,Z=np.meshgrid(xs,z)
        Y=4+10*(1-np.exp(-X/26))+3*(X/BW)**4
        b.superficie(np.stack([sd*X,Y,Z],axis=-1),1.9)
        for f in (.4,.75):
            zz=np.linspace(-BD/2+12,BD/2-14,30)
            b.trazo(np.c_[np.full(30,sd*(BW+1.5)),np.full(30,4+f*12),zz],.85,.15)
    def en(x,z,sd):
        return (sd*x,4+10*(1-np.exp(-x/26))+3*(x/BW)**4+.8,z)
    # Página izquierda: recuadro de ilustración (un cerro y un árbol) y renglones.
    q=[en(x,z,-1) for x,z in ((30,20),(170,20),(170,110),(30,110),(30,20))]
    b.trazo(np.array(q),1.0,0)
    cer=[en(30+140*u,60+25*np.exp(-((u-.35)/.2)**2)+10*np.exp(-((u-.75)/.15)**2),-1) for u in np.linspace(0,1,30)]
    b.trazo(np.array(cer),.9,0)
    for z in np.arange(-110,0,14):
        b.trazo(np.array([en(x,z,-1) for x in np.linspace(30,170,20)]),.7,0)
    for z in np.arange(-110,110,14):
        if abs(z+12)<3:
            continue
        b.trazo(np.array([en(x,z,1) for x in np.linspace(28,172 if z<80 else 110,20)]),.7,0)
    o.juntar(b,(-255,yt+2,-5),10)
    # Estuche de tela abierto con dos colores y un lápiz adentro.
    e=Dibujo()
    e.material="tela"
    def bolsa(p):
        p[...,1]-=8*gauss(p[...,0]/60)*np.clip(p[...,1]/40,0,1)
        return p
    e.caja((0,22,0),(200,44,70),20,2.3,0,bisel=16,deformar=bolsa,div=10)
    e.material="madera"
    for k,(dz,ang) in enumerate(((-14,4),(6,-3),(20,8))):
        e.tubo(np.linspace((-60,40,dz),(70,62+ang,dz+ang),12),3.6,1.7,6,eje=(0,0,1))
    # El cierre abierto: dos rayas que se separan.
    for s_ in (-1,1):
        e.trazo([(-95,44.5,s_*2),(0,44.5,s_*10),(95,44.5,s_*3)],.9,.1)
    o.juntar(e,(120,yt,190),-8)
    # Lámpara de brazo, atrás a la izquierda.
    lx,lz=-425,205
    o.torno(lx,lz,[(yt,62),(yt+4,64),(yt+14,60),(yt+18,52),(yt+20,0)],2.4,suave=False,n=96)
    p1=np.array([lx,yt+20,lz])
    p2=p1+np.array([50,290,-30])
    p3=p2+np.array([150,30,-90])
    o.tubo(np.linspace(p1,p2,16),7,2.2,10,eje=(1,0,0))
    o.tubo(np.linspace(p2,p3,16),6,2.2,10,eje=(0,1,0))
    o.torno(0,0,[(-12,10),(12,10)],2.0,n=96,transformar=lambda m: np.stack([p2[0]+m[...,0],p2[1]+m[...,2],p2[2]+m[...,1]],axis=-1))
    # Resorte del brazo: espiral fina junto al tubo de abajo.
    t=np.linspace(0,14*pi,220)
    ej=np.linspace(p1+[0,40,0],p2-[0,40,0],220)
    o.trazo(ej+np.c_[6*np.cos(t),np.zeros(220),6*np.sin(t)]+[13,0,0],.7,0)
    # Pantalla de lámina en campana, mirando al cuaderno; el foco se asoma.
    # (Pasada 2: el cono grande, visto por la boca, parecía un globo.)
    eje=np.array([.25,-.62,-.74])
    eje/=np.linalg.norm(eje)
    u=np.cross(eje,[0,0,1.])
    u/=np.linalg.norm(u)
    vv=np.cross(eje,u)
    perfil=[(0,16),(8,26),(22,38),(40,48),(62,56),(80,60),(83,61)]
    pant=[]
    for h_,r_ in perfil:
        t=np.linspace(0,2*pi,97)[:-1]
        pant.append(p3+eje*h_+r_*(np.outer(np.cos(t),u)+np.outer(np.sin(t),vv)))
    o.superficie(np.array(pant),2.4,True,False)
    # Ceja de la boca y el foco.
    t=np.linspace(0,2*pi,97)
    o.trazo(p3+eje*79+57*(np.outer(np.cos(t),u)+np.outer(np.sin(t),vv)),1.0,0)
    o.torno(0,0,[(0,14),(10,18),(26,22),(36,16),(40,0)],1.8,suave=True,n=96,
            transformar=lambda m: p3+eje*(40)+m[...,1,None]*eje+m[...,0,None]*u+m[...,2,None]*vv)

def escritorio(v=3):
    o=Dibujo()
    mueble(o,v)
    if v>1:
        tarea(o)
    return o

# --- Silla del mismo juego ----------------------------------------------------------

SH=400       # alto del asiento (infantil)

def silla(v=3):
    """Silla de pino del mismo juego: patas traseras que suben al respaldo, dos travesaños
    curvos en el respaldo y asiento de tabla con el frente redondeado. mm, frente hacia -Z."""
    o=Dibujo()
    aw,ad=380,360
    # Patas de adelante.
    for s in (-1,1):
        pata(o,s*(aw/2-22),-ad/2+22,SH-20,40)
    # Patas de atrás: suben hasta el respaldo, un poco inclinadas.
    for s in (-1,1):
        o.caja((s*(aw/2-22),SH/2-10,ad/2-26),(40,SH-20,40),5,2.7,1.3,bisel=3.5)
        def inclinar(q,s=s):
            q[...,2]+=(q[...,1]+180)*.11
            return q
        o.caja((s*(aw/2-22),SH+180,ad/2-22),(38,360,36),5,2.65,1.3,deformar=inclinar,div=6,bisel=3.5)
    # Asiento.
    def redondo(q):
        q[...,2]-=6*np.clip((-q[...,2]-ad/2+60)/60,0,1)**2*(q[...,1]>0)
        return q
    o.caja((0,SH-10,0),(aw+16,22,ad+10),8,2.75,1.35,bisel=6,deformar=redondo,div=4)
    veta(o,(-120,SH+1.3,-60),(1,0,0),(0,0,1),200,1.,1.05)
    # Faldón del asiento.
    for z in (-ad/2+22,ad/2-26):
        o.caja((0,SH-60,z),(aw-80,70,18),3,2.2,0,vertical=False)
    for s in (-1,1):
        o.caja((s*(aw/2-22),SH-60,0),(18,70,ad-90),3,2.2,0,vertical=False)
    # Respaldo: dos travesaños curvos.
    for k,(y,alto) in enumerate(((SH+200,46),(SH+320,70))):
        def curvar(q,y=y):
            q[...,2]+=18*(1-(q[...,0]/(aw/2))**2)+(y+q[...,1]-SH+180)*.11-20
            return q
        o.caja((0,y,ad/2-14),(aw-50,alto,20),4,2.5,1.2,deformar=curvar,div=20,bisel=3)
    # Travesaño de abajo, entre las patas de adelante: gastado por los zapatos.
    o.caja((0,120,-ad/2+22),(aw-60,30,18),3,2.2,1.0,vertical=False)
    if v>1:
        for k,(x,l) in enumerate(((-50,30),(-20,22),(30,26))):
            o.trazo([(x,126,-ad/2+22-9.4),(x+l,125,-ad/2+22-9.4)],.9,.3)
    return o
