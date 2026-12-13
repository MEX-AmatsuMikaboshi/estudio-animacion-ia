"""Cama individual de pino, destendida. mm, Y arriba, cabecera hacia +Z, centro en x=0, z=0.
La salida (por donde se levanta el niño) es el lado +X.

La historia: se levantó tarde. Pateó la cobija hacia los pies: quedó hecha una S de dos
dobleces, más cargada hacia la salida, y lo que sobra cae por ese lado hasta el piso. La
almohada quedó aplastada y chueca contra los barrotes. Una esquina de la sábana bajera se
zafó del lado de los pies y se ve el colchón. En la sábana queda el hueco del cuerpo y las
arrugas que jala la esquina suelta.

Telas: todas se calculan desde el paño extendido (como la cobija de Astra en
prueba_astra_recamara/recamara.py), y las líneas de los pliegues van sobre la tela, 3 mm
hacia afuera. Donde la tela se tapa a sí misma, la línea sale sola (tinta.py, «38»).
"""
from tinta import Dibujo, curva, aro, anillo, np, pi
from blandos import gauss
from piezas import veta, nudo, poner, ry, rx, rz

MW,MD=900,1900       # colchón individual [SIN VERIFICAR: medida de uso común]
TOP=545              # cara de arriba del colchón
BOT=345              # cara de abajo (sobre las tablas)
RC=36                # radio del canto del colchón
PX=478               # centro de los postes en X
ZH,ZF=992,-992       # centro de los postes de cabecera y de piecera

def exceso(t,r):
    return np.where(t>r,t,np.maximum(t+r,0)**2/(4*r))

def suave_max(a,b,k):
    return .5*(a+b+np.sqrt((a-b)**2+k*k))

# --- Madera -------------------------------------------------------------------------

def poste(o,x,z,alto,semilla):
    """Poste de 62 mm con remate redondeado; se afina un poco abajo."""
    def afinar(p):
        f=np.clip((-p[...,1]-alto/2+120)/120,0,1)
        p[...,0]*=1-.12*f
        p[...,2]*=1-.12*f
        return p
    o.caja((x,alto/2,z),(62,alto,62),6,2.85,1.35,deformar=afinar,div=8,bisel=4)
    # Remate: una perilla torneada.
    o.torno(x,z,[(alto,24),(alto+6,30),(alto+16,31),(alto+30,24),(alto+38,12),(alto+41,0)],
            2.4,suave=True,n=96)
    o.trazo(aro((x,alto+1,z),31.5,'y',96),1.1,0)
    lado=np.sign(x)
    if semilla%2:
        veta(o,(x+lado*31.4,alto*.35,z-14),(0,1,0),(0,0,1),alto*.3,1.,1.0)
    else:
        veta(o,(x+8,alto*.52,z-31.4),(0,1,0),(1,0,0),alto*.22,.9,.95)

def bastidor(o,v):
    # Postes.
    for k,(x,z,alto) in enumerate(((-PX,ZH,960),(PX,ZH,960),(-PX,ZF,600),(PX,ZF,600))):
        poste(o,x,z,alto,k)
    # Largueros: tabla de canto atornillada a los postes; tapones de las pijas.
    for s in (-1,1):
        o.caja((s*PX,300,0),(26,170,ZH-ZF-62),3,2.6,1.25,vertical=False)
        for z in (ZH-58,ZF+58):
            for y in (250,350):
                o.trazo(aro((s*(PX+13.4),y,z),6,'x',20),1.2,0)
        veta(o,(s*(PX+13.4),318,-560+s*160),(0,0,1),(0,1,0),520,1.1,1.05)
    # Tablas que cargan el colchón (casi no se ven).
    for z in np.linspace(ZF+140,ZH-140,9):
        o.caja((0,BOT-12,z),(2*PX-40,20,90),2,1.6,0,vertical=False)
    # Cabecera: travesaño de abajo, travesaño de arriba con el canto en arco suave, siete
    # barrotes de 36 x 22 que no son clones (cada uno con su veta o su nudo, o liso).
    zc=ZH
    o.caja((0,520,zc),(2*PX-62,90,28),4,2.5,1.2,vertical=False)
    def arco(p):
        p[...,1]+=24*np.cos(p[...,0]/(2*PX)*pi)*(p[...,1]>0)
        return p
    o.caja((0,850,zc),(2*PX-62,110,32),6,2.7,1.4,deformar=arco,div=30,bisel=5)
    xs=np.linspace(-PX+31+62,PX-31-62,7)
    for k,x in enumerate(xs):
        o.caja((x,682,zc),(36,250,22),3,2.3,1.1)
        if k in (1,4):
            veta(o,(x-6,600,zc-11.3),(0,1,0),(1,0,0),150,.8,.95)
        elif k==5:
            nudo(o,(x+3,700,zc-11.3),(0,1,0),(1,0,0),170,.5,.9)
    veta(o,(-300,870,zc-16.3),(1,0,0),(0,1,0),330,1.4,1.1)
    # Piecera: tablero entre los postes y un remate encima.
    zf=ZF
    o.caja((0,400,zf),(2*PX-62,220,24),3,2.6,1.2,vertical=False)
    o.caja((0,528,zf),(2*PX-40,36,44),6,2.7,1.35,bisel=5)
    nudo(o,(-190,420,zf-12.3),(1,0,0),(0,1,0),300,.9,1.05)
    veta(o,(120,350,zf-12.3),(1,0,0),(0,1,0),260,1.2,1.0)
    if v>1:
        # Rayones de zapato abajo de la piecera: se sube a la cama por los pies.
        for k,(x,y,l,a) in enumerate(((60,318,46,.12),(92,326,30,.05),(-40,306,38,-.08),(140,312,22,.2))):
            o.trazo([(x,y,zf-12.4),(x+l,y+l*a,zf-12.4)],.9,.3)

# --- Colchón y sábana ---------------------------------------------------------------

def cubrir(x,z,h=0.,R=RC,flare=.06,cabecera=True,piso_y=4.,libre=0.,ondas=None):
    """Pone sobre el colchón un punto de una tela extendida.
    (x, z): posición en el plano de arriba del colchón, desdoblada (puede pasar de la orilla).
    h: altura sobre la cara (capas). Lo que pasa de la orilla da la vuelta con radio R y cae;
    si llega al piso, se tiende sobre él."""
    x,z,h=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float),np.asarray(h,float))
    # La parte plana llega hasta MW/2 - R: el canto redondo termina justo en MW/2.
    dx=exceso(np.abs(x)-(MW/2-R),10.)
    zz=np.where(z>0,z if cabecera else np.minimum(z,MD/2-R),z)
    dz=exceso(np.abs(zz)-(MD/2-R),10.)
    d=np.hypot(dx,dz)
    co,si=dx/(d+1e-7),dz/(d+1e-7)
    a=np.minimum(d/R,pi/2)
    L=np.maximum(d-R*pi/2,0)
    alto=TOP-R-piso_y          # lo que puede caer antes de tocar el piso
    m=np.maximum(L-alto,0)     # lo que se tiende en el piso
    # `libre`: al caer por un lado, la tela se separa para librar el larguero de la cama.
    lib=libre*np.clip(L/70,0,1)**.7*co**2
    fuera=R*np.sin(a)+np.minimum(L,alto)*flare+m*.92+lib
    if ondas is not None:
        # Pliegues de lo que cuelga: entran y salen a lo largo de la orilla.
        fuera=fuera+ondas(np.where(dx>=dz,zz,x),L,m)
    y=TOP-R*(1-np.cos(a))-np.minimum(L,alto)
    # Transición redonda al tocar el piso.
    a_=y-piso_y
    y=piso_y+.5*(a_+np.sqrt(a_*a_+20.*20.))
    enpiso=np.clip(m/40,0,1)
    nx=np.sin(a)*(1-enpiso)
    ny=np.cos(a)*(1-enpiso)+enpiso
    px=np.sign(x)*(np.abs(x)-dx+(fuera+h*nx)*co)
    pz=np.sign(zz)*(np.abs(zz)-dz+(fuera+h*nx)*si)
    return np.stack([px,y+h*ny,pz],axis=-1)

def hueco(x,z):
    """El hueco del cuerpo en el colchón (y en la sábana): de la almohada a media cama,
    corrido hacia la salida."""
    return -(14*gauss((x-60)/170)*gauss((z-250)/420)+6*gauss((x-40)/120)*gauss((z-700)/130))

def colchon(o):
    o.material="tela"
    ov=RC*pi/2+(TOP-RC-BOT)
    a=np.sin(np.linspace(-pi/2,pi/2,121))
    b=np.sin(np.linspace(-pi/2,pi/2,181))
    U,T=np.meshgrid(a,b)
    X=U*(MW/2-RC+ov)
    Z=T*(MD/2-RC+ov)
    P=cubrir(X,Z,-3.+hueco(X,Z),flare=0,piso_y=-900)
    o.superficie(P,2.5)
    # Ribete del canto de arriba (sólo se ve donde se zafó la sábana).
    xx=np.r_[np.linspace(-MW/2-40,MW/2+40,60)]
    for s in (-1,1):
        o.trazo(cubrir(xx,np.full(60,s*(MD/2-RC+RC*pi/2*.9)),1.2,flare=0,piso_y=-900),1.4,(.02,.02))
    zz=np.linspace(-MD/2-40,MD/2+40,120)
    for s in (-1,1):
        o.trazo(cubrir(np.full(120,s*(MW/2-RC+RC*pi/2*.9)),zz,1.2,flare=0,piso_y=-900),1.4,(.02,.02))
    o.material="madera"

# La esquina que se zafó: cabecera, del lado de la salida. (Pasada 2: del lado de la pared y
# a los pies la tapaba la piecera desde cualquier ángulo.)
ESQ=np.array([MW/2,MD/2])

# Crestas que jala la esquina suelta: salen de ella hacia los pies y la pared, de distinto
# largo. (x0, z0, x1, z1, alto, ancho)
ARRUGAS=((330,880,-150,160,7,24),(400,760,40,-60,6,22),(240,900,-300,520,5,20))

def relieve(X,Z):
    """Altura de la sábana sobre la cara del colchón: el hueco y las crestas. La cobija se
    apoya encima de esto. (Pasada 4: sin esto una cresta atravesaba la cobija como un óvalo.)"""
    h=hueco(X,Z)
    for (x0,z0,x1,z1,alto,ancho) in ARRUGAS:
        dxs,dzs=x1-x0,z1-z0
        l=np.hypot(dxs,dzs)
        s=np.clip(((X-x0)*dxs+(Z-z0)*dzs)/l**2,0,1)
        dist=np.hypot(X-(x0+s*dxs),Z-(z0+s*dzs))
        h=h+alto*gauss(dist/ancho)*np.sin(pi*s)**.7
    return h

def sabana(o):
    """Sábana bajera: cubre la cara de arriba y baja por los lados hasta abajo del colchón.
    Cerca de la esquina zafada la orilla sube y el elástico la frunce."""
    o.material="tela"
    ov=RC*pi/2+(TOP-RC-BOT)+18
    a=np.sin(np.linspace(-pi/2,pi/2,161))
    b=np.sin(np.linspace(-pi/2,pi/2,241))
    U,T=np.meshgrid(a,b)
    def lugar(U,T,extra=0.):
        # Qué tanto se zafó en cada punto de la orilla: 1 en la esquina, 0 lejos.
        cx=np.clip((U*(MW/2)-ESQ[0]+380)/380,0,1)
        cz=np.clip(((T*(MD/2))-ESQ[1]+520)/520,0,1)
        zafe=(cx*cz)**1.3
        ovx=ov-195*zafe
        ovz=ov-200*zafe
        X=U*(MW/2-RC+ovx)
        Z=T*(MD/2-RC+ovz)
        # Arrugas: tres crestas que jala la esquina suelta, y el hueco del cuerpo.
        h=relieve(X,Z)
        # El elástico frunce la orilla que se zafó.
        borde=np.clip((np.maximum(np.abs(U),np.abs(T))-.9)/.1,0,1)
        h=h+zafe*borde*8*np.sin(np.arctan2(T,U)*60)
        return cubrir(X,Z,h+extra,flare=0,piso_y=-900),zafe,X,Z
    P,_,_,_=lugar(U,T)
    o.superficie(P,2.5)
    # Las crestas, dibujadas encima.
    for k,(x0,z0,x1,z1,alto,ancho) in enumerate(ARRUGAS):
        s=np.linspace(.1,.8-.1*k,40)
        X=x0+s*(x1-x0)
        Z=z0+s*(z1-z0)
        h=hueco(X,Z)+alto*.9*np.sin(pi*s)**.7
        o.trazo(cubrir(X,Z,h+3,flare=0),1.45-.15*k,(.15,.6))
    # Arrugas cortas alrededor del hueco (donde se volteó dormido).
    for (pts,w) in ((((-230,420),(-170,330),(-190,230)),1.2),(((210,300),(250,200),(300,140)),1.15),
                    (((-120,80),(-40,40),(60,50)),1.1)):
        c=curva(pts,30)
        o.trazo(cubrir(c[:,0],c[:,1],hueco(c[:,0],c[:,1])+3.5,flare=0),w,(.3,.5))
    o.material="madera"

# --- Cobija -------------------------------------------------------------------------

TH=np.radians(12)                       # inclinación de los dobleces
NV=np.array([np.sin(TH),np.cos(TH)])    # hacia la cabecera
TV=np.array([np.cos(TH),-np.sin(TH)])   # a lo largo del doblez
ANCHO=1560
W0,W1=-610,880                          # la cobija quedó jalada hacia la salida
LB,L1,L2=860,520,470                    # capa de abajo, capa de en medio, capa de arriba
ORIGEN=np.array([270.,-760.])           # orilla de los pies de la cobija, al centro

def adelgazar(w):
    """Cerca de las orillas y en la parte que cuelga, el doblez se aplana: la tela ya no
    tiene de dónde abultarse. (Pasada 2: con el rollo parejo hasta la orilla, su punta se
    veía como medio círculo de papel.)"""
    w=np.asarray(w,float)
    orilla=np.clip(np.minimum(w-W0,W1-w)/260,0,1)
    cuelga=np.clip((MW/2-ORIGEN[0]+60-w)/260,0,1)
    return .12+.88*np.minimum(orilla,cuelga)**.8
# (Pasada 3: los radios ya no cambian a lo ancho. Si cambian, cada renglón gasta distinta tela
# en el doblez, la malla se estira de un renglón al otro y salen aletas como medios círculos.
# Ahora el doblez gasta lo mismo en todo lo ancho y sólo se aplasta: `adelgazar` escala la
# altura, no el largo.)
def rhoA(w):
    return 34+0*np.asarray(w,float)
def rhoB(w):
    return 24+0*np.asarray(w,float)
def lipA(w):
    return LB+40*np.sin(w/420+.8)

def doblar(w,s):
    """Paño extendido (w a lo ancho, s a lo largo desde los pies) -> (posición a lo largo,
    altura). Una S: capa de abajo hasta el doblez A, vuelta y regreso hacia los pies hasta el
    doblez B, vuelta y otra vez hacia la cabecera."""
    w,s=np.broadcast_arrays(np.asarray(w,float),np.asarray(s,float))
    ra,rb=rhoA(w),rhoB(w)
    A=lipA(w)
    sA=A+pi*ra
    l1=L1+30*np.sin(w/250)
    sB=sA+l1
    sB2=sB+pi*rb
    pos=np.where(s<=A,s,0.)
    alt=np.zeros_like(s)
    # Vuelta A.
    m=(s>A)&(s<=sA)
    f=(s-A)/ra
    pos=np.where(m,A+ra*np.sin(f),pos)
    alt=np.where(m,ra*(1-np.cos(f)),alt)
    # Capa de en medio, de regreso; se asienta sobre la de abajo lejos del doblez.
    m=(s>sA)&(s<=sB)
    u=s-sA
    hb=2*ra-(2*ra-9)*(1-np.exp(-u/150))
    pos=np.where(m,A-u,pos)
    alt=np.where(m,hb,alt)
    hB=2*ra-(2*ra-9)*(1-np.exp(-l1/150))
    PB=A-l1
    # Vuelta B (abre hacia los pies).
    m=(s>sB)&(s<=sB2)
    f=(s-sB)/rb
    pos=np.where(m,PB-rb*np.sin(f),pos)
    alt=np.where(m,hB+rb*(1-np.cos(f)),alt)
    # Capa de arriba, hacia la cabecera; bolsas de aire.
    m=s>sB2
    u=s-sB2
    h2=hB+2*rb-(2*rb-8)*(1-np.exp(-u/120))+14*gauss((u-230)/90)*gauss((w-150)/260)
    pos=np.where(m,PB+u,pos)
    alt=np.where(m,h2,alt)
    return pos,alt

LARGO=LB+L1+L2+pi*60+pi*30

def paso(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def cobija_punto(w,s,extra=0.):
    w,s=np.broadcast_arrays(np.asarray(w,float),np.asarray(s,float))
    pos,alt=doblar(w,s)
    capa=np.select([s<=lipA(w),s<=lipA(w)+pi*34+L1],[0,1],2)
    k=adelgazar(w)
    alt=alt*k+capa*3*(1-k)
    # (Pasada 5, vista desde la pared: las tres capas tenían las orillas alineadas y parecía
    # toalla doblada. Cada capa queda corrida de lado respecto de la de abajo: la cobija se
    # aventó en diagonal. El corrimiento depende sólo de s, así la malla no se rompe.)
    sA=lipA(w)
    sB=sA+pi*34+L1+30*np.sin(w/250)
    u1=paso((s-sA)/(pi*34))
    u2=paso((s-sB)/(pi*24))
    corre=-55*u1+70*u2
    # Bolsas de aire y bultos en las capas de arriba; la orilla de los pies se levanta.
    alt=alt+u1*(18*gauss((w-60)/170)*gauss((s-sA-pi*34-230)/140)
                +12*gauss((w+330)/140)*gauss((s-sA-pi*34-420)/110))
    alt=alt+u2*(16*gauss((w-180)/150)*gauss((s-sB-pi*24-160)/120)
                +10*gauss((w+250)/130)*gauss((s-sB-pi*24-330)/100))
    alt=alt+10*np.exp(-s/45)*(.5+.5*np.sin(w/75+1.))*(1-u1)
    xz=ORIGEN[None]+np.stack([w+corre,pos],axis=-1)@np.array([TV,NV])
    x,z=xz[...,0],xz[...,1]
    # Bolsas y arrugas anchas en la capa de abajo, donde quedaron las piernas.
    alt=alt+7*gauss((x+40)/120)*gauss((z+500)/250)+5*np.sin(x/90+z/140)*gauss((z+300)/400)
    alt=alt+np.maximum(relieve(x,z),0)+1.5
    return cubrir(x,z,alt+2.5+extra,libre=52.,ondas=pliegues_caida)

def pliegues_caida(t,L,m):
    """Lo que cuelga por el lado de la salida: pliegues anchos que crecen al bajar y se
    abren más donde la tela se junta en el piso."""
    crece=np.clip(L/160,0,1)**1.2
    f=(16*np.sin(t/62+.3)+7*np.sin(t/31+1.7)+2.5*np.sin(t/17+.4))*crece
    return f+np.minimum(m,120)*.12*np.sin(t/70+2.)

def normal_cobija(w,s):
    e=1.5
    pu=cobija_punto(w+e,s)-cobija_punto(w-e,s)
    pv=cobija_punto(w,s+e)-cobija_punto(w,s-e)
    n=np.cross(pv,pu)
    n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    p=cobija_punto(w,s)
    ref=np.stack([np.clip(p[...,0]/MW*2,-1,1)*.9,np.ones_like(p[...,0]),np.zeros_like(p[...,0])],axis=-1)
    sig=np.sign((n*ref).sum(-1,keepdims=True)+1e-9)
    return n*sig

def cobija_linea(w,s,off=3.2):
    return cobija_punto(w,s)+off*normal_cobija(w,s)

def cobija(o):
    o.material="tela"
    w=np.linspace(W0,W1,181)
    s=np.r_[np.linspace(0,LB-60,50),np.linspace(LB-60,LARGO,380)[1:]]
    W,S=np.meshgrid(w,s)
    o.superficie(cobija_punto(W,S),2.6)
    # Dobladillo: 20 mm adentro de las cuatro orillas.
    ww=np.linspace(W0+20,W1-20,160)
    for s0 in (20,LARGO-20):
        o.trazo(cobija_linea(ww,np.full(160,s0)),1.2,(.02,.02))
    ss=np.linspace(20,LARGO-20,420)
    for w0 in (W0+20,W1-20):
        o.trazo(cobija_linea(np.full(420,w0),ss),1.2,(.02,.02))
    # Franjas del tejido cerca de los dos extremos: siguen la tela en los dobleces.
    for s0,peso in ((LARGO-140,1.0),(LARGO-110,1.35)):
        o.trazo(cobija_linea(ww,np.full(160,s0)),peso,(.01,.01))
    # Los dos dobleces de la S, completos de orilla a orilla sobre el colchón (pasada 3: sólo
    # salía un pedazo del doblez de los pies, donde el rollo era más alto, y parecía un medio
    # círculo suelto). Van por la parte más saliente de cada rollo.
    wd=np.linspace(W0+30,MW/2-ORIGEN[0]+40,120)
    sa=lipA(wd)+pi*rhoA(wd)*.5
    hacia=np.array([NV[0],0,NV[1]])
    o.trazo(cobija_punto(wd,sa)+4*hacia,1.7,(.06,.35))
    sb=lipA(wd)+pi*rhoA(wd)+L1+30*np.sin(wd/250)+pi*rhoB(wd)*.5
    o.trazo(cobija_punto(wd,sb)-4*hacia,1.55,(.08,.4))
    # Pliegues: en la capa de arriba, salen del doblez B y se abren; en la caída del lado de
    # la salida, verticales; cada uno de distinto largo.
    sB2=LB+pi*60+L1+pi*30
    for k,(w0,w1,s0,s1,p) in enumerate(((-420,-330,sB2+40,sB2+260,1.5),(-80,-20,sB2+30,sB2+200,1.35),
                                         (260,330,sB2+60,sB2+300,1.45),(-250,-300,60,420,1.3),
                                         (40,120,120,520,1.2),(-560,-520,300,620,1.25))):
        t=np.linspace(0,1,40)
        ww_=w0+(w1-w0)*t+18*np.sin(t*pi)
        o.trazo(cobija_linea(ww_,s0+(s1-s0)*t),p,(.3,.5))
    # Arrugas que salen de las bolsas de aire y del doblez de la cabecera (pasada 5).
    sA0=LB+pi*34
    for (w0,w1,s0,s1,p_) in ((20,150,sA0+90,sA0+330,1.35),(-200,-90,sA0+60,sA0+250,1.25),
                             (-420,-330,sA0+120,sA0+380,1.2),(110,240,sA0+380,sA0+500,1.15),
                             (-60,60,30,160,1.2),(-380,-300,40,200,1.15),(200,300,20,140,1.1)):
        t=np.linspace(0,1,40)
        ww_=w0+(w1-w0)*t+14*np.sin(t*pi*1.3)
        o.trazo(cobija_linea(ww_,s0+(s1-s0)*t),p_,(.3,.5))
    for k,s0 in enumerate((80,260,430,600,820,1010,1230,1500,1700)):
        # Sólo la parte que cuelga (w grande): de la orilla del colchón hacia abajo.
        w0=MW/2-ORIGEN[0]+60+25*(k%3)
        ww_=np.linspace(w0,W1-40-30*(k%2),40)
        o.trazo(cobija_linea(ww_,np.full(40,s0)+12*np.sin(ww_/80)),1.2+.2*(k%2),(.35,.3))
    o.material="madera"

# --- Almohada -----------------------------------------------------------------------

def almohada(o):
    """Almohada de 62 x 40 cm aplastada donde estuvo la cabeza, chueca (9°) y con la punta
    izquierda subida a los barrotes."""
    o.material="tela"
    L,P,T=620,400,118
    def punto(u,t,cara,extra=0.):
        u,t=np.broadcast_arrays(np.asarray(u,float),np.asarray(t,float))
        # Las orillas se jalan hacia adentro en medio: las puntas quedan como orejas.
        x=L/2*u*(1-.15*(1-t*t))
        z=P/2*t*(1-.17*(1-u*u))
        marg=np.sqrt(np.clip((1-u*u)*(1-t*t),0,1))
        if cara>0:
            y=T*marg**.58-50*gauss((u-.18)/.34)*gauss((t+.05)/.46)*marg+6*np.sin(5*u+1)*marg*(t>.3)
        else:
            y=-12*marg**.9
        p=np.stack([x,y+extra*cara,z],axis=-1)
        # Punta izquierda subida a los barrotes.
        sube=np.clip(-u-.35,0,1)**1.6*np.clip(t+.2,0,1.2)
        p[...,1]+=70*sube
        p[...,2]+=-10*sube
        R=ry(9)@rx(-6)
        q=p@R.T+np.array([-40,TOP+16,690])
        q[...,1]+=hueco(q[...,0],q[...,2])
        return q
    a=np.sin(np.linspace(-pi/2,pi/2,91))
    U,Tt=np.meshgrid(a,a)
    for cara in (1,-1):
        o.superficie(punto(U,Tt,cara),2.65)
    # Pellizcos en las orejas y una arruga larga desde el hueco.
    for (pts,w) in ((((-.95,-.9),(-.8,-.82),(-.62,-.66)),1.5),(((.93,.9),(.8,.76),(.66,.7)),1.4),
                    (((.9,-.88),(.74,-.75),(.58,-.72)),1.35),(((-.2,.62),(.05,.4),(.2,.38)),1.25),
                    (((.55,.35),(.62,.1),(.7,-.15)),1.2),
                    (((-.12,-.42),(.1,-.52),(.36,-.46),(.5,-.25)),1.3)):
        c=curva(pts,30)
        o.trazo(punto(c[:,0],c[:,1],1,3.),w,(.3,.45))
    o.material="madera"

def cama(v=3):
    o=Dibujo()
    bastidor(o,v)
    colchon(o)
    sabana(o)
    if v>1:
        cobija(o)
        almohada(o)
    return o
