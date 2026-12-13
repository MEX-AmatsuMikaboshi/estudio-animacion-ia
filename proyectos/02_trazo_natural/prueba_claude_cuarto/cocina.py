"""La cocina: un solo modelo del cuarto y dos cámaras. mm, Y arriba.

Pared del fondo (z = Z1) con el refri, el mueble con tarja y la alacena, la estufa con su
azulejo y, en la esquina, el garrafón. Pared derecha con una ventana chica. El frente queda
abierto (ahí están las cámaras). Los muebles vienen de sus propios archivos; aquí sólo se
acomodan.
"""
from tinta import Dibujo, curva, aro, camara, dibujar, np, pi
from piezas import poner, ry, rectangulo_redondo

X0,X1=-1650,1650
Z0,Z1=-3700,1250     # (pasadas 3 y 5: la cocina sigue hacia el comedor, para alejar la cámara 1)
ALTO=2400

REFRI=(-1270,0,Z1-346-40)
TARJA=(-300,0,Z1-300-5)
ALACENA=(-350,0,Z1-165-3)
ESTUFA=(712,0,Z1-310-28)
# (Pasada 2: detrás de la estufa no se veía. Ahora bajo la ventana, con la boca hacia el
# cuarto, donde se sirve el agua.)
GARRAFON=(1430,0,330)
# Mesa chica a la izquierda, un poco chueca; dos sillas de Astra. La de atrás quedó jalada
# hacia afuera y girada hacia la estufa: alguien se paró a voltear las tortillas.
# (Pasada 4: antes estaba a la derecha de la mesa y en la cámara 2 tapaba el garrafón.)
MESA=(-760,0,-560)
# (Revisión final: la silla izquierda, a x=-1300, rozaba con su asiento la pata de atrás de
# la mesa; se recorrió 6 cm hacia la pared.)
SILLAS=[((-1360,0,-540),-84),((-640,0,-90),-22)]

def paredes(o):
    # Esquinas y junta con el techo, sólo donde hay pared.
    o.trazo([(X0,0,Z1),(X0,ALTO,Z1)],1.9,0)
    o.trazo([(X1,0,Z1),(X1,ALTO,Z1)],1.9,0)
    o.trazo([(X0,ALTO,Z0),(X0,ALTO,Z1)],1.7,0)
    o.trazo([(X1,ALTO,Z0),(X1,ALTO,Z1)],1.7,0)
    o.trazo([(X0,ALTO,Z1),(X1,ALTO,Z1)],1.7,0)
    o.trazo([(X0,0,Z0),(X0,0,Z1)],1.6,0)
    o.trazo([(X1,0,Z0),(X1,0,Z1)],1.6,0)
    o.trazo([(X0,0,Z1),(X1,0,Z1)],1.6,0)
    # Zoclo de loseta: una sola línea arriba (10 cm), cortada donde hay muebles.
    for a,b in (((X0,Z0),(X0,Z1)),((X1,Z0),(X1,Z1))):
        o.trazo(np.linspace((a[0]+1,100,a[1]),(b[0]+1 if a[0]<0 else b[0]-1,100,b[1]),20),1.0,(.03,.03))

def piso(o):
    """Loseta de 40 cm. Las juntas no son reglas: cada hilera va un poco corrida y se pierden
    donde entra la luz de la ventana. Una loseta se despostilló y otra se cuarteó junto al
    garrafón (se cayó al cambiarlo)."""
    L=400
    rng=np.random.default_rng(36)
    xs=np.arange(X0+L,X1,L)
    zs=np.arange(Z1-L,Z0,-L)
    for k,x in enumerate(xs):
        z=np.linspace(Z0,Z1,40)
        xx=x+2.5*np.sin(z/700+k)+rng.normal(0,.6,40).cumsum()*.15
        luz=(x>700)
        o.trazo(np.c_[xx,np.full(40,.5),z],1.05,(.0,.25 if luz else .02))
    for k,z in enumerate(zs):
        x=np.linspace(X0,X1,50)
        zz=z+2*np.sin(x/650+k*1.3)
        o.trazo(np.c_[x,np.full(50,.5),zz],1.05,(.02,.3 if k<3 else .02))
    # Despostillada: a una loseta frente al fregadero le falta la esquina. El hueco se cierra
    # con tres tramos de orilla a orilla (38: antes quedaba abierto).
    x,z=xs[2],zs[3]
    o.trazo([(x-44,.6,z),(x-36,.6,z-12),(x-17,.6,z-19),(x-8,.6,z-30),(x,.6,z-41)],1.15,(0,0))
    # Cuarteada: se cayó el garrafón al cambiarlo. (38: antes parecía garabato.) Una grieta
    # limpia cruza la loseta de una junta a la otra, en tramos casi rectos, con una sola rama.
    x0,x1=750,1150
    z0,z1=50,450
    g=np.array([(x0,.7,z0+262),(x0+70,.7,z0+236),(x0+128,.7,z0+240),(x0+190,.7,z0+176),
                (x0+246,.7,z0+150),(x0+282,.7,z0+80),(x0+300,.7,z0)])
    o.trazo(np.vstack([np.linspace(g[i],g[i+1],8)[:-1] for i in range(len(g)-1)]+[g[-1:]]),1.05,(.0,.0))
    rama=np.array([g[3],(x0+236,.7,z0+214),(x0+268,.7,z0+226)])
    o.trazo(np.vstack([np.linspace(rama[i],rama[i+1],6) for i in range(2)]),.9,(0,.5))

def azulejo(o):
    """Azulejo de 15 cm detrás de la estufa: seis piezas enteras de ancho por cuatro de alto,
    desde el final del copete de la tarja. (38: antes las piezas de la derecha quedaban a
    medias y sin orilla.) Un remate de canto redondo cierra los cuatro lados; las juntas
    van de remate a remate. Una pieza tiene la esquina despostillada (le pegó la olla)."""
    # (Revisión final: con el azulejo desde x=306 la orilla del vidrio quedaba a 3 cm del
    # remate y casi encima de una junta: rayas paralelas sin explicación. Ahora arranca en
    # x=114, siete piezas, y las dos orillas del vidrio (x=339 y x=1085) caen a media pieza.)
    x0,x1=114,114+7*150
    y0,y1=905,905+4*150
    z=Z1-1.5
    for y in np.arange(y0+150,y1,150):
        x=np.linspace(x0+8,x1-8,40)
        o.trazo(np.c_[x,y+1.0*np.sin(x/170+y),np.full(40,z)],.85,(.0,.0))
    for x in np.arange(x0+150,x1,150):
        y=np.linspace(y0+8,y1-8,30)
        o.trazo(np.c_[x+1.2*np.sin(y/130+x),y,np.full(30,z)],.85,(.0,.0))
    # Remate: cuatro listones de cerámica de 16 mm que salen 6 mm de la pared.
    o.caja(((x0+x1)/2,y1,Z1-3),(x1-x0+16,16,6),3,1.9,0,bisel=2.5)
    o.caja(((x0+x1)/2,y0,Z1-3),(x1-x0+16,16,6),3,1.9,0,bisel=2.5)
    for x in (x0,x1):
        o.caja((x,(y0+y1)/2,Z1-3),(16,y1-y0-16,6),3,1.9,0,bisel=2.5)
    # Despostillada: un piquete en la esquina de una pieza, a la altura de la olla.
    xc,yc=x0+5*150,y0+2*150
    o.trazo([(xc-14,yc,z-.5),(xc-9,yc+6,z-.5),(xc-2,yc+5,z-.5),(xc,yc+13,z-.5)],1.0,(0,0))

def colgador(o):
    """Listón de madera con tres ganchos a la derecha del azulejo: la espumadera, el
    cucharón y la pala de madera. Llenan la pared sin otra explicación."""
    x0,y=1290,1420
    o.caja((x0+150,y,Z1-12),(330,44,22),5,2.3,1.1,bisel=3)
    from piezas import veta
    veta(o,(x0+40,y+6,Z1-23.3),(1,0,0),(0,1,0),120,.9,1.0)
    for x in (x0+30,x0+300):
        o.trazo(aro((x,y,Z1-23.4),4.5,'z',24),1.2,0)
    for k,x in enumerate((x0+70,x0+150,x0+235)):
        # Gancho de alambre.
        o.tubo(curva([(x,y-10,Z1-23),(x,y-16,Z1-40),(x,y-34,Z1-44),(x,y-38,Z1-34)],20),3,1.7,8,eje=(1,0,0))
    # Espumadera: mango plano y disco con agujeros.
    x=x0+70
    mango=np.linspace((x,y-34,Z1-40),(x+4,y-300,Z1-30),20)
    o.tubo(mango,np.linspace(6,8,20),2.1,10,eje=(0,0,1))
    o.trazo(aro((x,y-46,Z1-41),5,'z',20),1.1,0)
    o.torno(0,0,[(0,0),(1,58),(4,62),(8,60),(6,56),(3,0)],2.2,n=96,
            transformar=lambda m: np.stack([x+4+m[...,0],y-360+m[...,2]*.98,Z1-30+m[...,1]*.4-m[...,2]*.02],axis=-1))
    for dx,dy in ((0,0),(-22,10),(22,10),(-22,-12),(22,-12),(0,24),(0,-26),(-36,-1),(36,-1)):
        o.trazo(aro((x+4+dx,y-360+dy,Z1-33.5),4.2,'z',16),1.0,0)
    # Cucharón: mango largo con el cuenco hacia la pared.
    x=x0+150
    o.tubo(curva([(x,y-34,Z1-40),(x+2,y-200,Z1-36),(x+3,y-330,Z1-40),(x+3,y-352,Z1-56)],24),
           np.linspace(5,6.5,24),2.1,10,eje=(1,0,0))
    o.torno(0,0,[(0,0),(4,30),(14,44),(30,48),(42,46),(44,44)],2.3,suave=True,n=96,
            transformar=lambda m: np.stack([x+3+m[...,0],y-400+m[...,2],Z1-14-m[...,1]],axis=-1))
    # Pala de madera para la olla.
    x=x0+235
    o.tubo(np.linspace((x,y-34,Z1-40),(x,y-230,Z1-32),16),np.linspace(7,9,16),2.2,10,eje=(1,0,0))
    pala=Dibujo()
    pala.caja((0,0,0),(64,120,10),22,2.3,1.0,bisel=4)
    poner(o,pala,np.eye(3),(x,y-290,Z1-30))
    veta(o,(x-10,y-320,Z1-35.3),(0,1,0),(1,0,0),70,.8,.95)

def calendario(o):
    """Calendario de pared de la tortillería (sin letras ni marca): hoja de arriba con un
    paisaje de cerros y sol, y la cuadrícula del mes; cuelga de un clavo en la pared derecha,
    junto a la ventana. Una hoja del mes pasado se quedó doblada atrás."""
    x=X1-1.5
    zc,yc=-700,1500
    w,h=330,480
    # Cartón: un poco curvado por el clavo (más separado abajo).
    def carton(u,v,sep=0.):
        return np.stack([x-2-3*(1-v)-sep+0*u,yc+v*h/2,zc+u*w/2],axis=-1)
    a=np.linspace(-1,1,20)
    U,V=np.meshgrid(a,a)
    o.material="papel"
    o.superficie(carton(U,V),2.1)
    o.trazo(aro((x-8,yc+h/2+14,zc),3.5,'x',16),1.6,0)
    o.trazo([(x-4,yc+h/2-4,zc-30),(x-8,yc+h/2+12,zc),(x-4,yc+h/2-4,zc+30)],1.0,(.1,.1))
    # Paisaje: dos cerros, un sol y la línea del campo.
    def en(u,v):
        return carton(np.asarray(u),np.asarray(v),1.2)
    t=np.linspace(-.85,.85,40)
    o.trazo(en(t,.32+.18*np.exp(-((t+.35)/.3)**2)+.1*np.exp(-((t-.4)/.25)**2)),1.15,(.05,.05))
    o.trazo(en(np.linspace(-.85,.85,20),np.full(20,.24)),.9,(.1,.1))
    s=np.linspace(0,2*pi,40)
    o.trazo(en(.45+.09*np.cos(s),.72+.06*np.sin(s)),1.0,0)
    o.trazo(en(np.r_[-.88,.88,.88,-.88,-.88],np.r_[.94,.94,.15,.15,.94]),1.05,0)
    # Cuadrícula del mes: 7 por 5, líneas finas; dos días tachados.
    u0,u1,v0,v1=-.86,.86,-.9,.02
    for i in range(8):
        u=u0+(u1-u0)*i/7
        o.trazo(en(np.full(12,u),np.linspace(v0,v1,12)),.75,(0,0))
    for j in range(6):
        v=v0+(v1-v0)*j/5
        o.trazo(en(np.linspace(u0,u1,14),np.full(14,v)),.75,(0,0))
    for i,j in ((2,3),(3,3)):
        ua,ub=u0+(u1-u0)*i/7,u0+(u1-u0)*(i+1)/7
        va,vb=v0+(v1-v0)*j/5,v0+(v1-v0)*(j+1)/5
        o.trazo(en(np.linspace(ua+.03,ub-.03,6),np.linspace(va+.03,vb-.03,6)),1.0,.1)
    o.material="madera"

def reloj(o):
    """Reloj de pared redondo sobre el colgador: aro de plástico, doce marcas y dos
    manecillas (las siete y diez: ya es hora de ir a la escuela)."""
    x,y,z=1440,1930,Z1-30
    o.material="plastico"
    o.torno(0,0,[(0,150),(6,154),(24,156),(30,150),(32,140),(32,0)],2.4,suave=False,n=128,
            transformar=lambda m: np.stack([x+m[...,0],y+m[...,2],Z1-m[...,1]],axis=-1))
    o.material="madera"
    zc=Z1-32.6
    for k in range(12):
        a=k*pi/6
        r0,r1=(112,132) if k%3==0 else (122,132)
        o.trazo([(x+r0*np.sin(a),y+r0*np.cos(a),zc),(x+r1*np.sin(a),y+r1*np.cos(a),zc)],
                1.5 if k%3==0 else 1.0,0)
    for ang,largo,w in ((pi/6*7.17,70,2.2),(pi/6*2,105,1.6)):
        o.trazo([(x,y,zc-.5),(x+largo*np.sin(ang),y+largo*np.cos(ang),zc-.5)],w,(0,.3))
    o.trazo(aro((x,y,zc-.6),7,'z',24),1.4,0)

def apagador(o):
    """Apagador junto al marco de la puerta, en la pared derecha."""
    x=X1-4
    o.caja((x,1200,-2050),(8,118,74),5,1.9,1.0,vertical=False)
    o.caja((x-6,1200,-2050),(6,34,20),3,1.8,0,bisel=2)

def ventana(o):
    """Ventana chica en la pared derecha, sobre el garrafón: cancel de aluminio, dos hojas.
    Detrás, sólo cielo."""
    x=X1
    za,zb=180,940
    ya,yb=1150,1950
    o.caja((x-38,ya-20,(za+zb)/2),(76,40,zb-za+60),4,2.4,1.3,vertical=False)
    for z in (za+18,zb-18):
        o.caja((x-28,(ya+yb)/2,z),(56,yb-ya,36),3,2.2,1.15,vertical=False)
    o.caja((x-26,yb-18,(za+zb)/2),(52,36,zb-za-36),3,2.2,1.15,vertical=False)
    for k,(z1,z2,dx) in enumerate(((za+36,(za+zb)/2+24,20),((za+zb)/2-24,zb-36,40))):
        zc=(z1+z2)/2
        for z in (z1+12,z2-12):
            o.caja((x-dx,(ya+yb)/2,z),(14,yb-ya-52,24),2,2.0,1.0,vertical=False)
        for y in (ya+14,yb-48):
            o.caja((x-dx,y,zc),(14,24,z2-z1-48),2,2.0,1.0,vertical=False)
    # Un reflejo corto en el vidrio.
    for d in (0,26):
        o.trazo([(x-22,1550+d,za+120+d*.4),(x-22,1700+d,za+230+d*.4)],1.0,.3)

def contacto(o):
    """Contacto sobre la cubierta, entre la tarja y la estufa; nada conectado."""
    x,y=200,1130
    o.caja((x,y,Z1-4),(118,72,8),4,1.9,1.1)
    for dx in (-25,25):
        for s in (-1,1):
            o.trazo([(x+dx-6,y+s*8,Z1-8.4),(x+dx+6,y+s*8,Z1-8.4)],1.5,0)

def cocina(v=3):
    from estufa import estufa
    from tarja import mueble_tarja, alacena
    from garrafon import garrafon
    from refri_astra import refrigerador
    o=Dibujo()
    paredes(o)
    piso(o)
    o.juntar(refrigerador(1),REFRI)
    o.juntar(mueble_tarja(v),TARJA)
    o.juntar(alacena(v),ALACENA)
    o.juntar(estufa(v),ESTUFA)
    # La base del garrafón quedó un poco chueca: la arrastran para trapear.
    o.juntar(garrafon(v),GARRAFON,84)
    from mesa_cocina import mesa_cocina
    from silla_astra import silla
    o.juntar(mesa_cocina(v),MESA,3)
    for pos,ang in SILLAS:
        o.juntar(silla(1),pos,ang)
    azulejo(o)
    ventana(o)
    contacto(o)
    colgador(o)
    calendario(o)
    apagador(o)
    reloj(o)
    return o

MODELO='cocina'

# Ojo de pie (1.45 m) en las dos tomas. La cámara no se abre de más (regla 12).
CAMARAS={'cocina_1':dict(ojo=(820,1450,-3250),mira=(0,930,900),foco=1640),
         'cocina_2':dict(ojo=(-1350,1450,-2750),mira=(760,900,700),foco=1560)}

def toma(o,nombre):
    c=CAMARAS[nombre]
    ang,centro,dist=camara(c['ojo'],c['mira'])
    return dibujar(o,ang,(1920,1080),centro=centro,dist=dist,foco=c['foco'],grosor=.88)
