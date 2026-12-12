"""La sala completa: un solo modelo del cuarto y dos cámaras. mm, Y arriba.

Pared del fondo (z=+1750) con el sofá y el calendario; pared izquierda (x=-2100) con
la ventana y la cortina; pared de enfrente (z=-1900) con el mueble de la tele.
El lado derecho queda abierto: ahí está la entrada.
"""
from tinta import Dibujo, curva, aro, camara, dibujar, np, pi
from blandos import gauss

X0,X1=-2100,2100     # paredes izquierda y derecha
Z0,Z1=-1900,1750     # pared de enfrente y del fondo
ALTO=2600

SOFA=(-250,0,1262)
MESA=(-190,0,95)
TELE=(-250,0,-1612)
PLANTA=(-1600,0,1270)

def paredes(o):
    # Esquinas y junta con el techo, sólo donde hay pared.
    o.trazo([(X0,0,Z1),(X0,ALTO,Z1)],1.9,0)
    o.trazo([(X0,0,Z0),(X0,ALTO,Z0)],1.9,0)
    o.trazo([(X0,ALTO,Z0),(X0,ALTO,Z1)],1.7,0)
    o.trazo([(X0,ALTO,Z1),(X1,ALTO,Z1)],1.7,0)
    o.trazo([(X0,ALTO,Z0),(X1,ALTO,Z0)],1.7,0)
    # Zoclo de madera en las tres paredes; se interrumpe en la ventana no, en la puerta sí.
    o.caja(((X0+X1)/2,45,Z1-8),(X1-X0,90,16),3,2.2,1.2,vertical=False)
    o.caja((X0+8,45,(Z0+Z1)/2),(16,90,Z1-Z0),3,2.2,1.2,vertical=False)
    o.caja(((X0+X1)/2,45,Z0+8),(X1-X0,90,16),3,2.2,1.2,vertical=False)

def piso(o):
    """Duela: tablas de 185 mm a lo largo de la pared del fondo, con las juntas cortas corridas.
    Donde entra la luz de la ventana las juntas se pierden."""
    ancho=185
    zs=np.arange(Z0+16+ancho,Z1-16,ancho)
    for k,z in enumerate(zs):
        # Dónde se apaga la junta: cerca de la ventana, la luz se la come.
        en_luz=-650<z<820
        xa=X1-10
        xb=(X0+330+((k*271)%380)) if en_luz else X0+20
        if en_luz:
            xb+=230*np.sin(k*1.7)+260
        n=max(2,int((xa-xb)/40))
        x=np.linspace(xa,xb,n)
        o.trazo(np.c_[x,np.full(n,.5),np.full(n,z+3*np.sin(x/900+k))],1.15,(.0,.32 if en_luz else .03))
        # Juntas cortas: cada hilera empieza en otro lugar.
        largo=1220
        x0=X1-((k*397)%largo)
        while x0>xb+180:
            o.trazo([(x0,.5,z),(x0+4,.5,z+ancho)],1.05,.12)
            x0-=largo
    # La tabla que pisa la pared de la izquierda.
    o.trazo([(X0+16,.5,Z0+16),(X0+16,.5,Z1-16)],1.0,.05)

def tapete(o,v):
    """Tejido bajo de 9 mm. Entre la mesa y la tele se pasa todos los días: ahí el tapete
    se corrió y quedó una arruga suave que se pierde hacia las orillas."""
    def doblar(p):
        x,y,z=p[...,0],p[...,1],p[...,2]
        if v>1:
            zr=-470+40*np.sin(x/420)
            alto=16*gauss((z-zr)/55)*np.clip(1-(x/900)**2,0,1)**1.5*(1+.3*np.sin(x/250))
            y=y+alto
            z=z+.25*alto
        return np.stack([x,y,z],axis=-1)
    o.caja((0,4.5,0),(1900,9,1300),14,2.3,0,deformar=doblar,div=30,bisel=3)
    if v>1:
        # Cenefa tejida: dos rayas que corren alrededor, a 70 y 95 mm de la orilla.
        for d,w in ((70,1.2),(95,1.0)):
            W,D=1900/2-d,1300/2-d
            lados=[np.linspace((-W,9.6,-D),(W,9.6,-D),80),np.linspace((W,9.6,-D),(W,9.6,D),60),
                   np.linspace((W,9.6,D),(-W,9.6,D),80),np.linspace((-W,9.6,D),(-W,9.6,-D),60)]
            p=np.vstack(lados)
            o.trazo(doblar(p+[0,.5,0]),w,0)
        # Fleco en los dos lados cortos.
        for s in (-1,1):
            for i in range(46):
                z=-620+i*27.5
                x=s*950
                largo=28+5*np.sin(i*1.3)
                q=np.array([(x,3,z),(x+s*largo*.6,1.5,z+2*np.sin(i)),(x+s*largo,1,z+4*np.sin(i*.7))])
                o.trazo(doblar(q),1.0,(0,.4))

def ventana(o):
    """Cancel de aluminio de dos hojas corredizas en la pared izquierda. Detrás, sólo cielo."""
    za,zb=-480,720
    ya,yb=980,2160
    x=X0
    # Repisa de la ventana y marco.
    # La repisa no pasa más allá del marco: la cortina cuelga libre a los lados.
    o.caja((x+40,ya-22,(za+zb)/2),(84,44,zb-za+70),4,2.4,1.4,vertical=False)
    for z in (za+20,zb-20):
        o.caja((x+30,(ya+yb)/2,z),(60,yb-ya,40),3,2.25,1.2,vertical=False)
    # El cabezal un poco más delgado que los lados, para que sus caras no coincidan.
    o.caja((x+28,yb-20,(za+zb)/2),(54,40,zb-za-42),3,2.25,1.2,vertical=False)
    # Dos hojas: la de atrás y la de adelante se enciman en el centro.
    for k,(z1,z2,dx) in enumerate(((za+40,(za+zb)/2+30,22),((za+zb)/2-30,zb-40,44))):
        zc=(z1+z2)/2
        for z in (z1+14,z2-14):
            o.caja((x+dx,(ya+yb)/2,z),(16,yb-ya-60,28),2,2.0,1.0,vertical=False)
        for y in (ya+16,yb-56):
            o.caja((x+dx,y,zc),(16,28,z2-z1-56),2,2.0,1.0,vertical=False)
        # Jaladera de la hoja que se abre.
        if k==1:
            o.caja((x+dx+10,(ya+yb)/2,z1+15),(6,120,8),2,1.6,0)
    # Un reflejo corto en el vidrio de la izquierda.
    for d in (0,30):
        o.trazo([(x+24,1520+d,za+150+d*.4),(x+24,1700+d,za+290+d*.4)],1.0,.3)

def cortina(o,v):
    """Cortina recorrida hacia el fondo, colgada de argollas. Cae suelta, sin amarre."""
    x=X0+150
    riel_y=2290
    # Riel y soportes.
    o.tubo(np.linspace((x,riel_y,-760),(x,riel_y,980),30),13,2.2,14,eje=(0,1,0))
    for z in (-700,920):
        o.caja((X0+75,riel_y,z),(150,20,20),3,1.9,0)
    # Dos paños recorridos a los lados. Pocos pliegues anchos, no acordeón.
    paños=((540,990,4,1.0,0.),(-780,-540,2,-1.0,1.3))
    for z0,z1,pl,lado,fase in paños:
        def pos(u,y):
            u,y=np.broadcast_arrays(u,y)
            caida=np.clip((riel_y-30-y)/(riel_y-30),0,1)
            # Arriba los pliegues van juntos en las argollas; abajo se abren con el peso.
            ancho=(z1-z0)*(1+.34*caida**1.5)
            zc=(z0+z1)/2+lado*.1*(z1-z0)*caida**2
            z=zc+(u-.5)*ancho
            # Pliegues hondos arriba, más abiertos abajo: así la orilla ondula sin escalones.
            amp=36-8*caida
            onda=np.sin(u*pi*pl*2+fase)
            xx=x+amp*onda+20*caida**2
            return np.stack([xx,y,z],axis=-1)
        def normal(u,y):
            e=1e-3
            du=pos(u+e,y)-pos(u-e,y)
            dy=pos(u,y+1)-pos(u,y-1)
            n=np.cross(dy,du)
            n*=np.sign(n[...,0:1]+1e-9)
            return n/np.linalg.norm(n,axis=-1,keepdims=True)
        u=np.linspace(0,1,40*pl)
        y=np.linspace(riel_y-30,26,70)
        U,Y=np.meshgrid(u,y)
        o.superficie(pos(U,Y),2.35)
        # Una línea por cresta, que no llega abajo igual en todas.
        for i in range(pl):
            uc=(i+.25-fase/(2*pi))/pl%1
            ys=np.linspace(riel_y-80,60+140*((i*3)%4),50)
            uu=np.full(len(ys),uc)
            p=pos(uu,ys)+4*normal(uu,ys)
            o.trazo(p,1.35,(.12,.3))
        # Sin línea de bastilla: de lado se escondería a pedazos entre los pliegues.
        for i in range(pl*2+1):
            zc=pos(np.array([i/(pl*2)]),np.array([riel_y-30.]))[0]
            o.trazo(aro((x,riel_y,zc[2]),(19,19),'z',40),1.4,0)

def calendario(o,v):
    """Calendario regalado, colgado de un clavo. La orilla de abajo se despega de la pared."""
    xc,yc,z=760,1450,Z1-3
    W,H=330,500
    def hoja(u,t):
        # u: -1..1 a lo ancho; t: 0 arriba, 1 abajo.
        u,t=np.broadcast_arrays(u,t)
        curva_=28*np.clip((t-.55)/.45,0,1)**2*(1+.25*u)
        return np.stack([xc+u*W/2,yc+H/2-t*H,z-1-curva_-2*np.sin(u*2+t)],axis=-1)
    U,T=np.meshgrid(np.linspace(-1,1,30),np.linspace(0,1,40))
    o.superficie(hoja(U,T),2.0)
    # Clavo y cordón.
    o.tubo(curva([(xc,yc+H/2+60,Z1-1),(xc-20,yc+H/2+30,Z1-2),(xc-70,yc+H/2+2,Z1-3)],20),1.5,1.3,8,eje=(0,0,1))
    o.tubo(curva([(xc,yc+H/2+60,Z1-1),(xc+20,yc+H/2+30,Z1-2),(xc+70,yc+H/2+2,Z1-3)],20),1.5,1.3,8,eje=(0,0,1))
    o.caja((xc,yc+H/2+60,Z1-7),(9,9,14),2,1.6,0)
    if v>1:
        def linea(u,t,w=1.0,p=.05):
            # Separada 3 mm de la hoja por su normal, también donde la hoja se curva.
            u,t=np.broadcast_arrays(np.asarray(u,float),np.asarray(t,float))
            du=hoja(u+1e-3,t)-hoja(u-1e-3,t)
            dt=hoja(u,t+1e-3)-hoja(u,t-1e-3)
            n=np.cross(du,dt)
            n*=-np.sign(n[...,2:3]+1e-12)
            n/=np.linalg.norm(n,axis=-1,keepdims=True)
            o.trazo(hoja(u,t)+3*n,w,p)
        # Marco de la estampa, renglón del mes y la cuadrícula de los días.
        uu=np.linspace(-.86,.86,40)
        for t in (.05,.43):
            linea(uu,np.full(40,t),1.15)
        for u in (-.86,.86):
            linea(np.full(30,u),np.linspace(.05,.43,30),1.15)
        linea(np.linspace(-.3,.25,20),np.full(20,.5),1.8,.2)
        for i in range(6):
            t=.56+i*.077
            linea(uu,np.full(40,t),.85)
        for j in range(8):
            u=-.86+j*1.72/7
            linea(np.full(30,u),np.linspace(.56,.94,30),.85)
        # Un día marcado con un círculo: el pago de la luz.
        a=np.linspace(0,2*pi,40)
        u0,t0=-.86+4.5*1.72/7,.56+2.5*.077
        linea(u0+.1*np.cos(a)+.01*np.sin(3*a),t0+.034*np.sin(a),1.2,0)
        # La estampa: un cerro y el sol, en tres líneas.
        linea(np.linspace(-.86,.86,40),.36-.12*np.exp(-((np.linspace(-.86,.86,40)-.1)/.35)**2),1.05)
        linea(.45+.09*np.cos(a),.17+.04*np.sin(a),1.0,0)

def reconocimiento(o):
    """El diploma escolar del niño, enmarcado. Quedó chueco de tanto sacudirlo."""
    a=Dibujo()
    W,H=330,250
    a.caja((0,0,0),(W,H,22),3,2.3,1.2,bisel=3)
    a.caja((0,0,-11.5),(W-56,H-56,2),1,1.5,0,bisel=.5)
    zf=-13.2
    # Encabezado, renglones, sello y firma: líneas, no letras.
    a.trazo([(-60,72,zf),(60,72,zf)],2.0,.15)
    for k,(x0,x1,y) in enumerate(((-100,100,44),(-110,90,26),(-96,104,8),(-70,60,-10))):
        xs=np.linspace(x0,x1,30)
        a.trazo(np.c_[xs,y+1.2*np.sin(xs/9+k),np.full(30,zf)],1.0,.15)
    t=np.linspace(0,2*pi,40)
    a.trazo(np.c_[-80+17*np.cos(t),-58+17*np.sin(t),np.full(40,zf)],1.2,0)
    xs=np.linspace(30,110,20)
    a.trazo(np.c_[xs,-62+4*np.sin(xs/7),np.full(20,zf)],1.3,.2)
    a.trazo([(30,-72,zf),(110,-72,zf)],.9,.1)
    c=np.radians(2.5)
    R=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]])
    pos=np.array([-560,1520,Z1-12])
    for v,f,w in a.formas:
        o.formas.append((v@R.T+pos,f,w))
    for v,w,p,n in a.lineas:
        o.lineas.append((v@R.T+pos,w,p,None if n is None else n@R.T))

def contacto(o):
    """Contacto doble en la pared de enfrente, con la clavija de la tele."""
    x,y=-720,300
    o.caja((x,y,Z0+4),(72,118,8),4,1.9,1.1)
    for dy in (-25,25):
        for s in (-1,1):
            o.trazo([(x+s*8,y+dy+6,Z0+8.4),(x+s*8,y+dy-6,Z0+8.4)],1.6,0)
    o.caja((x,y-25,Z0+20),(40,34,26),6,1.9,1.0)
    o.tubo(curva([(x,y-25,Z0+33),(x+12,y-80,Z0+40),(x+30,90,Z0+30),(x+60,8,Z0+22),(-650,5,Z0+20)],40),
           3.2,1.5,10,eje=(1,0,0))

def sala(v=3):
    from sofa import sofa
    from mesa import mesa_centro
    from mueble_tv import mueble_tv
    from planta import planta
    o=Dibujo()
    paredes(o)
    piso(o)
    t=Dibujo()
    tapete(t,v)
    o.juntar(t,(-210,0,210),2)
    o.juntar(sofa(v),SOFA)
    o.juntar(mesa_centro(v),MESA,-2.5)
    o.juntar(mueble_tv(v),TELE,180)
    # Girada entre la ventana y el cuarto: así la dejaron al voltearla para regarla.
    o.juntar(planta(v),PLANTA,-18)
    ventana(o)
    cortina(o,v)
    calendario(o,v)
    if v>1:
        reconocimiento(o)
    contacto(o)
    return o

# Ojo de pie (1.45 m) en las dos tomas.
# Encargo 36: la cámara 2 se aleja y cierra el encuadre (antes foco 1330 desde x=2750:
# la tele de la orilla se estiraba). Regla 12.
CAMARAS={'sala_1':dict(ojo=(1350,1450,-1650),mira=(-760,560,980),foco=1500),
         'sala_2':dict(ojo=(3700,1450,-260),mira=(-1300,620,-130),foco=1720)}

def toma(o,nombre):
    c=CAMARAS[nombre]
    ang,centro,dist=camara(c['ojo'],c['mira'])
    return dibujar(o,ang,(1920,1080),centro=centro,dist=dist,foco=c['foco'],grosor=.88)
