"""El cuarto del hijo: un solo modelo del cuarto y dos cámaras. mm, Y arriba.

Pared del fondo (z = Z1) con la ventana, la cortina y el librero chico abajo; pared izquierda
(x = X0) con la cama; pared derecha (x = X1) con el escritorio, el horario, el dibujo del niño
y la puerta. El frente queda abierto: ahí están las cámaras. Los muebles vienen de sus propios
archivos (cama.py, escritorio.py, mochila.py, repisa.py, juguetes.py); aquí sólo se acomodan.
"""
from tinta import Dibujo, curva, aro, camara, dibujar, np, pi
from blandos import gauss
from piezas import poner, rx, ry, rz, veta, nudo, rectangulo_redondo

X0,X1=-1500,1500
Z0,Z1=-2700,1600
ALTO=2400

CAMA=(-971,0,562)
REPISA=(250,0,Z1-150-6)
ESCRITORIO=(X1-275-12,0,560)
SILLA=((860,0,380),-52)       # jalada y girada hacia la puerta
MOCHILA=((1130,0,-20),-14)
BALON=(-1388,0,-560)
CARRITO=((-330,0,980),28)
TROMPO=(260,0,-260)
VENTANA=(250,950,1950)        # centro x, alféizar, dintel
PUERTA=(-1900,-1000)          # z de las jambas en la pared derecha

def paredes(o):
    o.trazo([(X0,0,Z1),(X0,ALTO,Z1)],1.9,0)
    o.trazo([(X1,0,Z1),(X1,ALTO,Z1)],1.9,0)
    for x in (X0,X1):
        o.trazo([(x,ALTO,Z0),(x,ALTO,Z1)],1.7,0)
    o.trazo([(X0,ALTO,Z1),(X1,ALTO,Z1)],1.7,0)
    # Zoclo de madera: listón de 8 cm, por donde no hay muebles pegados.
    o.caja(((X0+X1)/2,40,Z1-8),(X1-X0,80,16),3,2.0,1.1,vertical=False)
    o.caja((X0+8,40,(Z0+Z1)/2),(16,80,Z1-Z0),3,2.0,1.1,vertical=False)
    for a,b in ((Z0,PUERTA[0]-60),(PUERTA[1]+60,Z1)):
        o.caja((X1-8,40,(a+b)/2),(16,80,b-a),3,2.0,1.1,vertical=False)

def piso(o):
    """Duela de 14 cm a lo ancho del cuarto. No se dibuja cada junta completa: tramos, con
    menos tinta en el paso de la puerta a la cama. Cada hilera corta en otro lugar."""
    rng=np.random.default_rng(38)
    zs=np.arange(Z1-140,Z0,-140)
    for j,z in enumerate(zs):
        paso=(-1500<z<-300)
        x=X0
        corte=X0+200+(j*733)%1100
        while x<X1:
            fin=min(corte,X1)
            if fin-x>80:
                a=x+(40 if paso else 0)
                b=fin-(160 if paso and (j%2) else 0)
                if b-a>60:
                    xs=np.linspace(a,b,max(8,int((b-a)/120)))
                    o.trazo(np.c_[xs,np.full(len(xs),.6),z+1.2*np.sin(xs/400+j)],1.0,(.12,.18))
            if fin<X1 and not paso:
                o.trazo([(fin,.6,z),(fin,.6,z+140)],1.0,(.1,.1))
            x=fin
            corte+=1100+(j*311)%500
    # Nudos de la madera: pocos, cada uno distinto.
    for k,(x,z,l) in enumerate(((-260,-640,90),(640,-1400,70),(1050,-380,80),(-600,-1900,60))):
        t=np.linspace(0,2*pi,30)
        o.trazo(np.c_[x+l*.18*np.cos(t),np.full(30,.7),z+l*.06*np.sin(t)],.9,0)
        o.gesto([(x-l*.6,.7,z+12),(x,.7,z+16),(x+l*.7,.7,z+10)],.85,.4)

def ventana(o):
    """Ventana de aluminio de dos hojas corredizas en la pared del fondo, con su repisón."""
    xc,y0,y1=VENTANA
    w=1200
    z=Z1
    o.caja((xc,y0-15,z-40),(w+80,30,90),4,2.4,1.2,vertical=False)       # repisón
    for x in (xc-w/2,xc+w/2):
        o.caja((x,(y0+y1)/2,z-22),(44,y1-y0,44),3,2.3,1.1,vertical=False)
    for y in (y0+18,y1-18):
        o.caja((xc,y,z-22),(w-44,36,44),3,2.3,1.1,vertical=False)
    # Dos hojas, la de la derecha un poco corrida.
    for k,(x,dz) in enumerate(((xc-w/4+12,-14),(xc+w/4-40,-30))):
        hw=w/2+30
        for xx in (x-hw/2+16,x+hw/2-16):
            o.caja((xx,(y0+y1)/2,z-22+dz),(24,y1-y0-60,20),2,2.0,1.0,vertical=False)
        for yy in (y0+44,y1-44):
            o.caja((x,yy,z-22+dz),(hw-32,22,20),2,2.0,1.0,vertical=False)
        # Reflejo corto en cada vidrio.
        for dd in (0,22):
            o.trazo([(x-hw*.2+dd,y0+700+dd,z-22+dz),(x-hw*.05+dd,y0+880+dd,z-22+dz)],.95,.3)
    # Jaladera de la hoja corrida.
    o.caja((xc+w/4-40-hw/2+30,(y0+y1)/2,z-22-30-14),(12,90,8),3,1.9,0)

def cortina(o,x0,ancho_colgado,pliegues,lado,largo=1450):
    """Cortina de tela con pliegues verticales que cuelga de la barra; recogida hacia `lado`.
    Los pliegues se abren hacia abajo y el bajo ondula con ellos."""
    o.material="tela"
    ytop=2040
    u=np.linspace(0,1,181)
    v=np.linspace(0,1,90)
    U,V=np.meshgrid(u,v)
    def pos(U,V,extra=0.):
        # (Pasada 2: con muchos pliegues iguales parecía persiana y el bajo salía en
        # zigzag. Ahora son pocos, de ancho distinto, y el bajo apenas ondula.)
        fase=2*pi*pliegues*(U+.06*np.sin(3*U*pi+lado))
        amp=(34+16*V)*(.75+.25*np.sin(2.3*U+1))
        abre=1+.3*V*(1-U if lado>0 else U)
        x=x0+lado*U*ancho_colgado*abre
        # (Pasada 3: a 95 mm de la pared los pliegues atravesaban el repisón y asomaban
        # cuadritos. Ahora cuelga a 160 mm y termina abajo del repisón, arriba del librero.)
        z=Z1-160-amp*np.sin(fase)
        y=ytop-V*largo-6*V**4*np.cos(fase)
        return np.stack([x,y,z-extra],axis=-1)
    o.superficie(pos(U,V),2.5)
    # Líneas de los pliegues: sobre las crestas que dan al cuarto, de distinto largo.
    for k in range(pliegues):
        if k%2:
            continue
        uu=(k+.75)/pliegues
        vv=np.linspace(.02,.35+.45*((k*7)%4)/4,40)
        q=pos(np.full(40,uu)+.01*np.sin(vv*4),vv,4.)
        o.trazo(q,1.15+.2*((k//2)%2),(.1,.55))
    # Dobladillo del bajo.
    o.trazo(pos(u,np.full(181,.985),3.),1.0,(.03,.03))
    o.material="madera"

def barra(o):
    xc=VENTANA[0]
    yb=2060
    o.tubo(np.linspace((xc-820,yb,Z1-160),(xc+820,yb,Z1-160),20),12,2.2,16,eje=(0,1,0))
    for x in (xc-820,xc+820):
        o.torno(0,0,[(0,14),(10,20),(22,22),(30,14),(34,0)],2.2,suave=True,n=96,
                transformar=lambda m,x=x: np.stack([x+np.sign(x-xc)*m[...,1],yb+m[...,0],Z1-160+m[...,2]],axis=-1))
    for x in (xc-760,xc+760):
        o.caja((x,yb,Z1-80),(16,40,160),3,1.9,0)

def puerta(o):
    """Marco de la puerta en la pared derecha y la hoja abierta hacia el pasillo (no se ve
    más allá: el hueco queda en blanco). Apagador junto al marco."""
    za,zb=PUERTA
    h=2100
    x=X1
    for z in (za,zb):
        o.caja((x-10,h/2,z),(36,h,70),3,2.4,1.2,vertical=False)
    o.caja((x-10,h+35,(za+zb)/2),(36,70,zb-za+70),3,2.4,1.2,vertical=False)
    # La hoja, abierta hacia afuera del cuarto: sólo su canto asoma en el hueco.
    o.caja((x+25,h/2,za+40),(40,h-10,36),3,2.3,1.1,vertical=False)
    # Apagador.
    o.caja((x-4,1200,zb+170),(8,118,74),5,1.9,1.0,vertical=False)
    o.caja((x-10,1200,zb+170),(6,34,20),3,1.8,0,bisel=2)

def horario(o):
    """Horario de clases pegado con cinta sobre el escritorio: cuadrícula de 5 días por 6
    horas, la primera columna más ancha. Sin letras: rayitas cortas en algunas casillas."""
    x=X1-1.2
    zc,yc=420,1480
    w,h=420,300
    o.material="papel"
    o.caja((x-.6,yc,zc),(1.2,h,w),1,1.9,0)
    o.material="madera"
    zs=[zc-w/2+18+0]+list(zc-w/2+18+90+np.arange(6)*(w-36-90)/5)
    ys=list(yc+h/2-18-np.arange(8)*(h-36)/7)
    for z in zs:
        o.trazo([(x-2,ys[0],z),(x-2,ys[-1],z)],.8,0)
    o.trazo([(x-2,ys[0],zc+w/2-18),(x-2,ys[-1],zc+w/2-18)],.8,0)
    for y in ys:
        o.trazo([(x-2,y,zs[0]),(x-2,y,zc+w/2-18)],.8,0)
    for i in range(6):
        for j in range(1,7):
            if (i*3+j*5)%4==0:
                continue
            z0=zs[0]+90+i*(w-36-90)/5+10 if i<5 else None
            if z0 is None:
                continue
            y=ys[j]+(ys[j-1]-ys[j])*.5
            o.trazo([(x-2.2,y,z0),(x-2.2,y,z0+22+8*((i+j)%3))],.8,.2)
    # Cinta en las cuatro esquinas.
    for sz in (-1,1):
        for sy in (-1,1):
            c=np.array([x-2.4,yc+sy*(h/2-4),zc+sz*(w/2-4)])
            q=rectangulo_redondo(44,18,3,3)
            ang=np.radians(35*sy*sz)
            qq=np.c_[q[:,0]*np.cos(ang)-q[:,1]*np.sin(ang),q[:,0]*np.sin(ang)+q[:,1]*np.cos(ang)]
            o.trazo(np.c_[np.full(len(qq),x-2.6),c[1]+qq[:,1],c[2]+qq[:,0]],.9,0)

def dibujo_nino(o):
    """Dibujo del niño pegado chueco con cinta: una casa con techo de dos aguas, una puerta,
    una ventana, un árbol y un sol con rayos. Trazo tembloroso a propósito (es de niño)."""
    x=X1-1.2
    zc,yc=870,1520
    w,h=300,230
    ang=np.radians(-6)
    def en(a,b,dx=-2.2):
        return np.c_[np.full(len(a),x+dx),yc+(b*np.cos(ang)+a*np.sin(ang)),zc+(a*np.cos(ang)-b*np.sin(ang))]
    o.material="papel"
    esq=np.array([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)])
    P=en(esq[:,0],esq[:,1],-.6)
    o.forma_libre(P,np.array([[0,1,2],[0,2,3]],np.int32),1.9)
    o.material="madera"
    rng=np.random.default_rng(7)
    def mano(pts,w_=1.0):
        c=curva(pts,max(12,len(pts)*8))
        c=c+np.cumsum(rng.normal(0,.35,c.shape),axis=0)*.4
        o.trazo(en(c[:,0],c[:,1]),w_,(.05,.1))
    mano([(-110,-90),(-20,-92),(-22,-10),(-108,-12),(-110,-90)])          # casa
    mano([(-118,-12),(-66,36),(-14,-10)])                                  # techo
    mano([(-75,-91),(-76,-52),(-58,-52),(-57,-91)])                        # puerta
    mano([(-46,-40),(-28,-40),(-28,-24),(-46,-24),(-46,-40)])              # ventana
    mano([(30,-92),(32,-30)]);mano([(44,-92),(46,-30)])                    # tronco
    mano([(14,-30),(0,0),(18,36),(56,40),(76,10),(64,-28),(14,-30)])       # copa
    t=np.linspace(0,2*pi,20)
    mano(list(zip(100+18*np.cos(t),70+18*np.sin(t))))                      # sol
    for k in range(7):
        a=k*2*pi/7+.3
        mano([(100+24*np.cos(a),70+24*np.sin(a)),(100+38*np.cos(a),70+38*np.sin(a))],.9)
    mano([(-140,-92),(140,-94)],.9)                                        # pasto
    for sz,sy in ((-1,1),(1,1)):
        q=rectangulo_redondo(48,18,3,3)
        a2=np.radians(-40*sz)
        qq=np.c_[q[:,0]*np.cos(a2)-q[:,1]*np.sin(a2),q[:,0]*np.sin(a2)+q[:,1]*np.cos(a2)]
        o.trazo(en(sz*(w/2-6)+qq[:,0],sy*(h/2-4)+qq[:,1],-2.6),.9,0)

def banderin(o):
    """Banderín de fieltro de su equipo de futbol de la escuela (sin escudo ni letras: dos
    franjas), clavado chueco arriba de la cama. Cuelga de un cordón entre dos tachuelas."""
    x=X0+2
    o.material="tela"
    zc,yc=420,1720
    L,Hb=520,200
    u=np.linspace(0,1,40)
    v=np.linspace(-1,1,20)
    U,V=np.meshgrid(u,v)
    def pos(U,V,extra=0.):
        y=yc-16*U+V*Hb/2*(1-U)+(-30*U**2)
        z=zc-L/2+U*L
        xx=x+2+4*np.sin(U*pi)+extra
        return np.stack([xx+0*y,y,z],axis=-1)
    o.superficie(pos(U,V),2.3)
    for f in (.28,.42):
        vv=np.linspace(-1,1,20)
        o.trazo(pos(np.full(20,f),vv,1.5),1.0,0)
    # Cordón y tachuelas.
    a=pos(np.array([0.]),np.array([1.]))[0]
    b=pos(np.array([0.]),np.array([-1.]))[0]
    for p_ in (a,b):
        o.trazo(aro(p_+[2,8,6],4,'x',16),1.3,0)
    o.material="madera"

def repisita(o):
    """Repisa de pared con el trofeo del equipo de futbol de la escuela (copa con asas sobre
    su base, sin letras). Liga el balón y el banderín."""
    x=X1
    zc,y=-430,1480
    o.caja((x-110,y,zc),(220,22,520),3,2.4,1.15,vertical=False)
    veta(o,(x-200,y+11.3,zc-180),(1,0,0),(0,0,1),140,1.,1.0)
    for z in (zc-200,zc+200):
        o.caja((x-8,y-60,z),(16,120,20),2,2.0,0,vertical=False)
        o.tubo(curva([(x-16,y-110,z),(x-60,y-60,z),(x-150,y-14,z)],16),5,1.9,8,eje=(0,0,1))
    # Trofeo.
    tx,tz=x-110,zc-90
    yb=y+11
    o.material="metal"
    o.caja((tx,yb+20,tz),(70,40,70),4,2.3,1.1,bisel=3)
    o.torno(tx,tz,[(yb+40,14),(yb+46,9),(yb+80,6),(yb+86,10),(yb+92,8)],2.2,suave=True,n=96)
    o.torno(tx,tz,[(yb+92,10),(yb+100,24),(yb+120,36),(yb+146,42),(yb+150,43)],2.3,suave=True,n=96)
    o.trazo(aro((tx,yb+148,tz),40,'y',96),1.0,0)
    for s_ in (-1,1):
        o.tubo(curva([(tx+s_*38,yb+140,tz),(tx+s_*64,yb+136,tz),(tx+s_*62,yb+112,tz),(tx+s_*30,yb+104,tz)],20),
               4,1.9,8,eje=(0,0,1))
    # (Pasada 3: la alcancía redonda se confundía con otro balón; se quitó.)
    o.material="madera"

def perchero(o):
    """Perchero de tres ganchos en la pared izquierda, cerca de la puerta: la gorra colgada
    de la correa de atrás (la visera hacia abajo) y la cuerda de saltar doblada sobre otro
    gancho, con las dos agarraderas colgando. El tercer gancho, vacío. (Revisión final: la
    pared izquierda era un muro vacío.)"""
    x=X0
    zc,y=-560,1480
    o.caja((x+9,y,zc),(18,80,520),3,2.3,1.1,vertical=False)
    veta(o,(x+18.3,y+10,zc-200),(0,0,1),(0,1,0),160,1.,1.0)
    ganchos=(zc-170,zc,zc+170)
    for z in ganchos:
        o.torno(0,0,[(0,9),(40,8),(52,10),(60,12),(68,11),(72,0)],2.2,suave=True,n=96,
                transformar=lambda m,z=z: np.stack([x+18+m[...,1],y+m[...,0],z+m[...,2]],axis=-1))
    # Gorra: copa de seis gajos con su botón, y la visera.
    g=Dibujo()
    g.material="tela"
    prof=[(0,92),(20,90),(45,80),(70,60),(88,34),(96,10),(97,0)]
    g.torno(0,0,prof,2.4,suave=True,n=120)
    for k in range(6):
        a=k*pi/3+.2
        hh=np.linspace(4,95,24)
        rr=np.interp(hh,*np.array(prof).T)+1.2
        g.trazo(np.c_[rr*np.cos(a),hh,rr*np.sin(a)],.9,(.0,.25))
    g.torno(0,0,[(95,7),(99,8),(102,5),(103,0)],1.9,n=48)
    t=np.linspace(-1,1,40)
    rr=np.linspace(0,1,10)
    T_,R_=np.meshgrid(t,rr)
    ang=T_*1.05
    rad=92+R_*70*np.cos(T_*1.2)**.6
    visera=np.stack([rad*np.sin(ang),2+6*R_-10*R_**2,-rad*np.cos(ang)],axis=-1)
    g.superficie(visera,2.4)
    g.material="madera"
    R=np.c_[[0,0,1.],[1,0,0.],[0,1,0.]]
    poner(o,g,R@ry(10),(x+60,y-80,ganchos[0]))
    # Cuerda de saltar: doblada en el gancho, dos tramos que cuelgan y las agarraderas.
    z=ganchos[2]
    for s_,(dz,largo) in enumerate(((-26,520),(30,470))):
        cam=curva([(x+70,y+6,z),(x+72,y-60,z+dz*.6),(x+76,y-largo*.6,z+dz*1.4),(x+80,y-largo,z+dz)],40)
        o.tubo(cam,4,1.9,10,eje=(1,0,0))
        b=cam[-1]
        o.torno(0,0,[(0,9),(6,13),(110,12),(116,9),(120,0)],2.3,suave=True,n=96,
                transformar=lambda m,b=b: np.stack([b[0]+m[...,0],b[1]-m[...,1],b[2]+m[...,2]],axis=-1))
        o.trazo(aro((b[0],b[1]-60,b[2]),12.8,'y',48),1.0,0)

def contacto(o):
    x,y,z=X0+4,300,-1000
    o.caja((x,y,z),(8,72,118),4,1.9,1.1,vertical=False)
    for dz in (-25,25):
        for s in (-1,1):
            o.trazo([(x+4.4,y+s*8-6,z+dz),(x+4.4,y+s*8+6,z+dz)],1.5,0)

def cuarto_hijo(v=3):
    from cama import cama
    from escritorio import escritorio, silla
    from mochila import mochila
    from repisa import repisa
    from juguetes import balon, camioneta
    o=Dibujo()
    paredes(o)
    piso(o)
    o.juntar(cama(v),CAMA)
    o.juntar(repisa(v),REPISA)
    o.juntar(escritorio(v),ESCRITORIO,90)
    pos,ang=SILLA
    o.juntar(silla(v),pos,ang)
    pos,ang=MOCHILA
    m=Dibujo()
    poner(m,mochila(v),rx(-7),(0,0,0))
    o.juntar(m,pos,ang)
    o.juntar(balon(v),BALON)
    pos,ang=CARRITO
    o.juntar(camioneta(v),pos,ang)
    # El trompo, tirado de lado en el piso con el cordón suelto: lo estuvo bailando entre la
    # cama y el escritorio. (Revisión final: arriba del librero no se entendía.)
    from juguetes import trompo
    t=trompo(v)
    # Acostado de lado y atravesado respecto de las dos cámaras (unos 52° y 74° de su eje):
    # de perfil se lee como trompo; visto de punta parecía yoyo en la cámara 2 y ratón de
    # computadora en la cámara 1.
    R=ry(20)@rz(76)
    vmin=min((vv@R.T)[:,1].min() for vv,_,_ in t.formas)
    poner(o,t,R,(TROMPO[0],-vmin+.5,TROMPO[2]))
    ventana(o)
    barra(o)
    xc=VENTANA[0]
    cortina(o,xc-800,330,5,1,1090)
    cortina(o,xc+800,300,4,-1,1090)
    banderin(o)
    repisita(o)
    perchero(o)
    puerta(o)
    horario(o)
    dibujo_nino(o)
    contacto(o)
    return o

MODELO='cuarto_hijo'

# Ojo de pie (1.45 m) en las dos tomas: en la puerta mirando a la cama, y en la esquina de
# la cama mirando al escritorio. La cámara no se abre de más (regla 12).
CAMARAS={'cuarto_1':dict(ojo=(1050,1450,-2450),mira=(-380,700,700),foco=1480),
         'cuarto_2':dict(ojo=(-1250,1450,-2350),mira=(820,760,700),foco=1480)}

def toma(o,nombre):
    c=CAMARAS[nombre]
    ang,centro,dist=camara(c['ojo'],c['mira'])
    return dibujar(o,ang,(1920,1080),centro=centro,dist=dist,foco=c['foco'],grosor=.88)
