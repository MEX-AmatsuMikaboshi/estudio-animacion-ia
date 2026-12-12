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
    # Despostillada: la esquina de una loseta frente al fregadero (le falta un pedazo).
    x,z=xs[2],zs[3]
    o.trazo([(x-36,.6,z),(x-30,.6,z-14),(x-12,.6,z-20),(x,.6,z-34)],1.1,.1)
    # Cuarteada junto a la base del garrafón.
    gx,gz=GARRAFON[0],GARRAFON[2]
    q=np.array([(gx-200,.6,gz-330),(gx-150,.6,gz-305),(gx-140,.6,gz-262),(gx-96,.6,gz-240),
                (gx-60,.6,gz-180)])
    o.trazo(q,.95,(.05,.4))

def azulejo(o):
    """Azulejo de 15 cm detrás de la estufa, de la cubierta a 1.50 m. Las juntas son finas
    y se cortan donde las tapa la tapa de vidrio (se ven a través)."""
    # (Pasada 2: más ancho y más bajo que la tapa de vidrio; con orillas casi encimadas a
    # las del vidrio se leían dos rayas paralelas sin explicación.)
    x0,x1=ESTUFA[0]-530,ESTUFA[0]+530
    y0,y1=920,1445
    z=Z1-1.5
    for y in np.arange(y0+150,y1,150):
        x=np.linspace(x0,x1,30)
        o.trazo(np.c_[x,y+1.2*np.sin(x/170+y),np.full(30,z)],.9,(.03,.03))
    for x in np.arange(x0+110,x1,150):
        y=np.linspace(y0,y1,24)
        o.trazo(np.c_[x+1.4*np.sin(y/130+x),y,np.full(24,z)],.9,(.03,.03))
    # Orilla del azulejo: el remate de arriba y los lados.
    o.trazo([(x0,y1,z),(x1,y1,z)],1.3,0)
    o.trazo([(x0,y0,z),(x0,y1,z)],1.2,0)
    o.trazo([(x1,y0,z),(x1,y1,z)],1.2,0)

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
    return o

# Ojo de pie (1.45 m) en las dos tomas. La cámara no se abre de más (regla 12).
CAMARAS={'cocina_1':dict(ojo=(820,1450,-3250),mira=(0,930,900),foco=1640),
         'cocina_2':dict(ojo=(-1350,1450,-2750),mira=(760,900,700),foco=1560)}

def toma(o,nombre):
    c=CAMARAS[nombre]
    ang,centro,dist=camara(c['ojo'],c['mira'])
    return dibujar(o,ang,(1920,1080),centro=centro,dist=dist,foco=c['foco'],grosor=.88)
