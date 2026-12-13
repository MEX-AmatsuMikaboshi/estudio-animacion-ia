"""Mueble de cocina con tarja de acero, llave, escurridor con trastes, y la alacena de arriba.
mm, Y arriba, frente hacia -Z, centro del mueble en x=0, pegado a la pared en z=+D/2.

La historia: alguien lavó (platos, un vaso y una olla chica en el escurridor; la esponja
en la ceja de la tarja) y quedó a medias: una taza con su cuchara dentro de la tarja.
Una puerta de abajo se venció de la bisagra y ya no cierra pareja.
"""
from tinta import Dibujo, curva, aro, anillo, malla, np, pi
from blandos import gauss
from piezas import rx, ry, rz, poner, rectangulo_redondo, reflejo, puerta_tablero, veta

W,D=1200,600
YC=905               # cara de arriba de la cubierta
GR=28                # grueso de la cubierta
XT,ZT=230,-10        # centro de la tina
TW,TD,TH=480,380,175 # tina por dentro
FW,FD=560,460        # ceja de la tarja

def gabinete(o):
    yb=YC-GR
    # Costados hasta el piso; el zoclo va metido entre ellos para no patearlo.
    for s in (-1,1):
        o.caja((s*(W/2-9),yb/2,-6),(18,yb,D-24),3,2.6,1.25,vertical=False)
    o.caja((0,50,40),(W-36,100,D-150),3,2.3,0,vertical=False)
    o.caja((0,yb/2,D/2-20),(W-36,yb,10),2,2.0,0)
    o.caja((0,109,-6),(W-36,18,D-30),3,2.2,0,vertical=False)
    # Divisor entre la columna del cajón y la de la tarja.
    o.caja((-W/2+18+400+9,yb/2+50,-6),(18,yb-100,D-30),3,2.3,1.1,vertical=False)
    # Travesaño de arriba (frente falso de la tarja).
    zf=-D/2+3
    o.caja((XT-10,yb-48,zf+9),(W-36-418-8,86,18),3,2.4,1.25,bisel=3)

def frentes(o):
    """Cajón y puertas de aglomerado con canto de PVC: luz de 3 mm entre piezas.
    La puerta izquierda de la tarja se venció: baja 4 mm y queda abierta unos grados."""
    yb=YC-GR
    zf=-D/2-6
    x0=-W/2+18
    # Columna izquierda: cajón arriba, puerta abajo.
    ancho=400-4
    xc=x0+200
    o.caja((xc,yb-80,zf),(ancho,150,18),3,2.55,1.3,bisel=3)
    # (38: puertas de marco y tablero; antes eran tablas lisas.)
    alto_iz=yb-160-118-4
    q=Dibujo()
    puerta_tablero(q,ancho,alto_iz,18,56,semilla=1)
    poner(o,q,np.eye(3),(xc,(118+yb-160)/2,zf))
    veta(o,(xc-150,yb-95,zf-9.3),(1,0,0),(0,1,0),150,1.,1.0)
    jaladera(o,xc,yb-62,zf-9,horizontal=True)
    jaladera(o,xc+150,yb-230,zf-9)
    # Dos puertas bajo la tarja.
    xa=x0+418+3
    xb=W/2-18-3
    ancho=(xb-xa-3)/2
    alto=yb-96-118-6
    ym=118+3+alto/2
    for k in range(2):
        cx=xa+ancho/2+k*(ancho+3)
        p=Dibujo()
        puerta_tablero(p,ancho,alto,18,56,semilla=2+k)
        lado=1 if k==0 else -1
        jaladera(p,lado*(ancho/2-48),alto/2-120,-9)
        if k==0:
            # Bisagra de arriba floja: la puerta gira sobre su esquina de abajo, la orilla
            # libre baja, la luz de arriba queda más ancha a la izquierda y no cierra.
            # (Pasada 3: girando desde arriba su esquina de abajo se metía en el divisor.)
            # (38: casi no se notaba; ahora abre 8° y la orilla libre baja 6 mm.)
            q=Dibujo()
            poner(q,p,np.eye(3),(ancho/2,alto/2,0))
            poner(o,q,ry(8)@rz(-.9),(cx-ancho/2+1,ym-alto/2+1,zf))
        else:
            poner(o,p,np.eye(3),(cx,ym,zf))

def jaladera(o,x,y,z,horizontal=False):
    """Jaladera de barra de metal sobre dos patitas."""
    L=96
    if horizontal:
        a,b=np.array([x-L/2,y,z]),np.array([x+L/2,y,z])
    else:
        a,b=np.array([x,y-L/2,z]),np.array([x,y+L/2,z])
    d=(b-a)/L
    p=curva([a,a+[0,0,-20]+d*2,a+[0,0,-28]+d*14,b+[0,0,-28]-d*14,b+[0,0,-20]-d*2,b],40)
    o.tubo(p,5,2.2,12,eje=(0,0,1) if not horizontal else (0,1,0))
    reflejo(o,a+[0,0,-33.5]+d*22,b+[0,0,-33.5]-d*22,.8,.35,1)

def cubierta(o):
    """Cubierta postformada: el canto de enfrente da la vuelta redondo. Tiene un hueco para
    la tina (cuatro piezas alrededor; la ceja de la tarja tapa las uniones)."""
    y=YC-GR/2
    x0,x1=-W/2-6,W/2+6
    z0,z1=-D/2-22,D/2
    hx0,hx1=XT-TW/2-18,XT+TW/2+18
    hz0,hz1=ZT-TD/2-18,ZT+TD/2+18
    # (Pasada 2: las uniones de las cuatro piezas se veían como rayas en la cubierta. Ahora
    # las tiras de enfrente y de atrás van completas y la cara de arriba es una sola pieza
    # con el hueco, encima de todo: las uniones quedan debajo de ella.)
    piezas=[((x0,x1),(z0,hz0)),((x0,x1),(hz1,z1)),((x0,hx0),(hz0,hz1)),((hx1,x1),(hz0,hz1))]
    for (a,b),(c,d) in piezas:
        enfrente=(c==z0)
        o.caja(((a+b)/2,y-.6,(c+d)/2),(b-a,GR-1.2,d-c),2,2.7 if enfrente else 2.65,0,
               bisel=12 if enfrente else 2,vertical=False)
    xs=np.array([x0+3,hx0,hx1,x1-3])
    zs=np.array([z0+11,hz0,hz1,z1])
    X,Z=np.meshgrid(xs,zs)
    v=np.c_[X.ravel(),np.full(16,YC),Z.ravel()]
    f=malla(4,4,False)
    centro=np.array([5,6,10,9])
    f=f[~np.isin(f,centro).all(1)]
    o.superficie_caras(v,f,2.7)
    # (Pasada 3: en los costados se veían las uniones de las tiras.) Tapas de los extremos,
    # como las de PVC de una cubierta postformada real.
    for s,x in ((-1,x0),(1,x1)):
        o.caja((x+s*1.5,y,(z0+z1)/2),(3,GR+.4,z1-z0+.4),2,2.6,0,bisel=1.2,vertical=False)
    # Las piezas se juntan sin línea: la arista de enfrente se dibuja una sola vez.
    xs=np.linspace(x0+8,x1-8,60)
    o.trazo(np.c_[xs,np.full(60,YC-3),np.full(60,z0-.6)],1.3,(.02,.02))
    # Copete contra la pared.
    o.caja((0,YC+48,D/2-8),(W+12,96,16),3,2.4,1.2,bisel=4)

def tina(o):
    """Tarja de sobreponer de acero: la ceja se apoya en la cubierta y dobla hacia la tina
    con radio grande. La tina, aparte: así el borde entre las dos se dibuja solo."""
    n=10
    def fila(w,d,r,y):
        a=anillo(w,d,r,n,2)
        return np.c_[XT+a[:,0],np.full(len(a),y),ZT+a[:,1]]
    ceja=[fila(FW+6,FD+6,46,YC+.6),fila(FW+2,FD+2,44,YC+4.5),fila(FW-10,FD-10,40,YC+7),
          fila(TW+30,TD+30,34,YC+6.5),fila(TW+8,TD+8,28,YC+3),fila(TW+1,TD+1,25,YC-6)]
    o.superficie(np.array(ceja),2.5,True)
    paredes=[fila(TW,TD,25,YC-5),fila(TW-2,TD-2,25,YC-60),fila(TW-6,TD-6,25,YC-TH+18),
             fila(TW-30,TD-30,18,YC-TH+1),fila(TW-60,TD-60,14,YC-TH)]
    for k in np.linspace(.85,.05,5):
        paredes.append(fila((TW-60)*k,(TD-60)*k,14*k+1,YC-TH))
    o.superficie(np.array(paredes),2.3,True)
    # Doblez de la ceja: una línea fina donde la lámina empieza a bajar a la tina.
    r=fila(TW+30,TD+30,34,YC+8.6)
    o.trazo(np.vstack([r,r[:1]]),1.0,0)
    # El fondo de la tina, separado 3 mm hacia arriba: se ve sólo donde no lo tapa la pared.
    f=fila(TW-26,TD-26,18,YC-TH+5)
    o.trazo(np.vstack([f,f[:1]]),1.1,0)
    # Coladera.
    xc,zc=XT+60,ZT+40
    o.torno(xc,zc,[(YC-TH-1,52),(YC-TH+2,50),(YC-TH+3,40),(YC-TH+1,30),(YC-TH+1,0)],2.0,n=48)
    o.trazo(aro((xc,YC-TH+3.5,zc),18,'y',30),1.0,0)
    # Reflejos del acero: pares rectos en la pared de enfrente de la tina, cortados.
    reflejo(o,(XT-150,YC-40,ZT-TD/2+2.5),(XT-120,YC-120,ZT-TD/2+3.5),1.0,.3,2,(22,0,0))

def llave(o):
    """Llave mezcladora de cuello alto, detrás de la tina. Acero con dos reflejos largos."""
    x,z=XT,ZT+TD/2+70
    o.torno(x,z,[(YC+7,32),(YC+10,33),(YC+16,30),(YC+60,24),(YC+64,22),(YC+64,0)],2.5,[(1,1.0)],n=48)
    p=curva([(x,YC+60,z),(x,YC+230,z),(x,YC+300,z-30),(x,YC+318,z-110),(x,YC+290,z-190),
             (x,YC+235,z-205)],80)
    o.tubo(p,13,2.55,20,eje=(1,0,0))
    o.torno(x,z-205,[(YC+212,15),(YC+218,16.5),(YC+238,16.5),(YC+240,13)],2.3,n=32)
    o.trazo(aro((x,YC+211.5,z-205),9,'y',24),1.0,0)
    # Palanca a un lado del cuerpo, levantada (quedó a medio abrir: no gotea).
    o.tubo(curva([(x+20,YC+48,z),(x+60,YC+60,z-8),(x+110,YC+66,z-14)],20),np.linspace(8,6,20),
           2.3,12,eje=(0,1,0))
    q=p[10:46].copy()
    q[:,0]-=10
    q[:,2]-=8
    o.trazo(q,.95,(.3,.3))

def plato(o,c,normal,arriba,r=118):
    """Plato de loza: canto grueso redondo, ala y fondo. Parado o acostado."""
    a=Dibujo()
    a.torno(0,0,[(0,r*.52),(2,r*.55),(5,r*.6),(9,r*.66),(14,r*.95),(17,r),(20,r*.99),
                 (19,r*.93),(13,r*.64),(9,r*.58),(8,0)],2.35,n=72)
    a.trazo(aro((0,14.2,0),r*.66,'y',60),.9,(.0,.0))
    n=np.asarray(normal,float)
    n/=np.linalg.norm(n)
    u=np.asarray(arriba,float)
    u=u-n*np.dot(u,n)
    u/=np.linalg.norm(u)
    x=np.cross(u,n)
    # Columnas: el eje del plato (Y local) va a la normal.
    R=np.c_[x,n,np.cross(x,n)]
    poner(o,a,R,c)

def escurridor(o):
    """Escurridor de alambre sobre su charola. Alambre fino: no se junta el negro.
    Dos platos parados, un vaso boca abajo y una olla chica boca abajo."""
    x0,z0=-310,-30
    L,P,A=430,300,110
    yb=YC+16
    # Charola de plástico con su pico hacia la tarja.
    o.caja((x0,YC+8,z0),(L+40,16,P+40),18,2.3,1.0,bisel=6)
    o.caja((x0+L/2+28,YC+5,z0-40),(40,8,60),6,2.0,0,bisel=3)
    r=2.6
    peso=1.25
    # Marco de abajo, aro de arriba y cuatro postes.
    for y,(l,p) in ((yb+6,(L,P)),(yb+A,(L+16,P+16))):
        m=rectangulo_redondo(l,p,22,6)
        o.tubo(np.c_[x0+m[:,0],np.full(len(m),y),z0+m[:,1]],r,peso,8,eje=(0,1,0))
    for sx in (-1,1):
        for sz in (-1,1):
            o.tubo(curva([(x0+sx*(L/2-12),yb,z0+sz*(P/2-12)),(x0+sx*(L/2-6),yb+A*.5,z0+sz*(P/2-6)),
                          (x0+sx*(L/2+2),yb+A,z0+sz*(P/2+2))],12),r,peso,8,eje=(1,0,0))
    # Tres varillas a lo largo en el fondo.
    for z in (-70,0,70):
        o.tubo(np.linspace((x0-L/2+6,yb+6,z0+z),(x0+L/2-6,yb+6,z0+z),12),r*.9,peso,8,eje=(0,1,0))
    # Dientes para los platos: cinco arcos en la mitad de atrás.
    for i in range(5):
        x=x0-L/2+60+i*48
        q=curva([(x,yb+6,z0+20),(x,yb+70,z0+40),(x,yb+80,z0+90),(x,yb+70,z0+140),(x,yb+6,z0+150)],24)
        o.tubo(q,r*.9,peso*.95,8,eje=(1,0,0))
    # Dos platos parados entre los dientes, uno más inclinado que el otro.
    plato(o,(x0-L/2+84,yb+122,z0+86),(1,.12,0),(0,1,0))
    plato(o,(x0-L/2+180,yb+118,z0+82),(1,.3,.02),(0,1,0),112)
    # Vaso de vidrio boca abajo: línea fina, doble en el borde, un reflejo.
    # Boca abajo: la boca (ancha) queda abajo y el fondo arriba.
    xv,zv=x0-L/2+70,z0-95
    o.torno(xv,zv,[(yb+8,40),(yb+10,40.5),(yb+118,34),(yb+124,33),(yb+124,0)],1.55,n=48)
    o.trazo(aro((xv,yb+13,zv),(38,38),'y',48),.8,0)
    o.trazo(np.linspace((xv-26,yb+34,zv-30),(xv-23,yb+100,zv-26),10),.9,.3)
    # Olla chica boca abajo en la parte de enfrente, el mango hacia afuera.
    xo,zo=x0+80,z0-92
    o.torno(xo,zo,[(yb+8,68),(yb+10,70),(yb+12,72),(yb+14,68),(yb+80,66),(yb+90,58),(yb+94,0)],
            2.45,[(3,1.0)],n=64)
    o.tubo(curva([(xo,yb+64,zo-66),(xo,yb+58,zo-120),(xo,yb+54,zo-170)],16),7,2.2,12,eje=(1,0,0))

def taza_tarja(o):
    """Taza de loza parada en la tina con la cuchara adentro: quedó para después."""
    x,z=XT-110,ZT-30
    y=YC-TH+3
    o.torno(x,z,[(y,32),(y+2,36),(y+6,38),(y+86,40),(y+90,39.6),(y+92,38),(y+88,36),(y+50,35),
                 (y+50,0)],2.25,n=64)
    asa=curva([(38,74),(54,76),(60,60),(58,40),(48,26),(36,22)],30)
    o.tubo(np.c_[x+asa[:,0]*np.cos(.6),y+asa[:,1],z-asa[:,0]*np.sin(.6)],np.linspace(5.5,4.5,30),
           2.1,10,eje=(0,1,0))
    # Cuchara: el mango sale por el borde.
    o.tubo(np.linspace((x+8,y+40,z+6),(x-30,y+150,z+40),16),np.linspace(3,4.5,16),1.9,8,eje=(1,0,0))

def esponja(o):
    """Esponja de dos capas en la esquina de la ceja: la espuma con sus poros y, encima, la
    fibra verde más delgada. Al lado, la botella del jabón de trastes.
    (38: antes era un bloque y no se reconocía.)"""
    x,z=XT+FW/2-58,ZT-FD/2+44
    y=YC+8
    o.material="plastico"
    def hundir(p):
        # Se quedó húmeda y hundida en medio, donde se aprieta.
        p[...,1]-=2.5*gauss(p[...,0]/28)*gauss(p[...,2]/22)*(p[...,1]>0)
        return p
    o.caja((x,y+11,z),(96,22,64),7,2.2,0,bisel=5,deformar=hundir,div=6)
    o.caja((x,y+22+3.5,z),(92,7,60),3,2.15,0,bisel=2.5)
    # Poros en el canto de enfrente de la espuma (pocos, de distinto tamaño).
    for k,(dx,dy,r) in enumerate(((-30,8,2.6),(-12,13,1.8),(6,6,2.2),(22,12,1.6),(36,7,2.4),(-40,15,1.5))):
        o.trazo(aro((x+dx,y+dy,z-32.6),(r,r*.8),'z',16),.9,0)
    # Fibra: rayitas cortas cruzadas en la cara de arriba, sólo en una parte.
    for k in range(5):
        a=np.array([x-34+k*15,y+29.2,z-20+(k%2)*8])
        o.trazo([a,a+(10,0,14)],.85,.3)
    # Botella del jabón: cuerpo ovalado, hombro redondo y tapa de pico.
    bx,bz=XT+FW/2+52,ZT+120
    def ovalar(m):
        m[...,0]=bx+(m[...,0]-bx)*1.35
        return m
    o.torno(bx,bz,[(YC,22),(YC+4,26),(YC+120,27),(YC+150,24),(YC+168,16),(YC+176,12),(YC+178,12)],
            2.3,suave=True,n=96,transformar=ovalar)
    o.torno(bx,bz,[(YC+177,13),(YC+180,14),(YC+196,13),(YC+198,9),(YC+212,5),(YC+214,0)],2.2,n=96)
    o.trazo(aro((bx,YC+182,bz),(14.2*1.0,14.2),'y',60),1.0,0)
    o.material="madera"

def mueble_tarja(v=3):
    o=Dibujo()
    gabinete(o)
    frentes(o)
    cubierta(o)
    tina(o)
    llave(o)
    if v>1:
        escurridor(o)
        taza_tarja(o)
        esponja(o)
    return o

# La alacena, colgada arriba del mueble: a 60 cm de la cubierta.
AY=YC+600
AW,AH,AD=1000,640,330

def alacena(v=3):  # noqa
    o=Dibujo()
    z=-AD/2
    # Caja: costados, techo, piso, fondo. La cara de abajo se ve desde los ojos.
    for s in (-1,1):
        o.caja((s*(AW/2-9),AY+AH/2,0),(18,AH,AD),3,2.6,1.25,vertical=False)
    o.caja((0,AY+9,0),(AW-36,18,AD),3,2.5,1.2,vertical=False)
    o.caja((0,AY+AH-9,0),(AW-36,18,AD),3,2.5,1.2,vertical=False)
    o.caja((0,AY+AH/2,AD/2-5),(AW-36,AH-36,10),2,2.0,0)
    # (38: entrepaño y lo que se guarda: se ve por la puerta abierta.)
    o.caja((0,AY+AH/2-10,8),(AW-40,18,AD-30),3,2.3,1.0,vertical=False)
    if v>1:
        interior(o)
    # Dos puertas de marco y tablero con luz de 3 mm. La izquierda quedó abierta: alguien
    # sacó el frasco del arroz y no la cerró (40°). Gira sobre su orilla izquierda.
    ancho=(AW-9)/2
    for k in range(2):
        p=Dibujo()
        puerta_tablero(p,ancho,AH-4,18,60,semilla=k)
        lado=1 if k==0 else -1
        jaladera(p,lado*(ancho/2-45),-(AH-4)/2+110,-9)
        if k==1:
            poner(o,p,np.eye(3),(ancho/2+1.5,AY+AH/2,z-9))
        else:
            q=Dibujo()
            poner(q,p,np.eye(3),(ancho/2,0,0))
            poner(o,q,ry(40),(-AW/2,AY+AH/2,z-9))
    return o

def interior(o):
    """Lo que se ve por la puerta abierta: tres frascos de vidrio abajo (uno con menos) y
    dos tazas boca abajo y un plato hondo arriba."""
    y0=AY+18
    for k,(x,zz,h,lleno) in enumerate(((-370,-40,150,.6),(-265,-30,130,.35),(-160,-50,160,.8))):
        o.material="vidrio"
        o.torno(x,zz,[(y0,38),(y0+3,41),(y0+h-22,42),(y0+h-12,36),(y0+h-10,34)],1.6,suave=True,n=96)
        o.material="metal"
        o.torno(x,zz,[(y0+h-11,35.5),(y0+h,35.5),(y0+h+1,30),(y0+h+1,0)],2.1,n=96)
        o.trazo(aro((x,y0+h*lleno,zz),42.6,'y',60,150,390),.85,.2)
        o.material="madera"
    y1=AY+AH/2-1
    for k,x in enumerate((-380,-285)):
        o.torno(x,-20,[(y1,40),(y1+3,41),(y1+80,36),(y1+84,30),(y1+84,0)],2.1,n=96)
    o.torno(-160,-30,[(y1,30),(y1+4,40),(y1+40,78),(y1+44,80),(y1+44,0)],2.1,suave=True,n=96)
