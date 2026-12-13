"""Esquina alicatada. Las coordenadas nacen en el rincón trasero izquierdo."""
from oficio import Dibujo, np, pi, aro, curva, cruceta, pieza, ejes, tubo, cerrado
from scipy.interpolate import PchipInterpolator
ANCHO=1110
FONDO=1120
BARRA=2130
CAIDA=-914
X=407
ANILLAS=np.array([773,815,852,891,915,951,981,1008,1034,1059,1082])
centros=PchipInterpolator(np.arange(len(ANILLAS)),ANILLAS)

def grifos(o):
    o.material='metal'
    pieza(o,(X,2015,0),(0,0,-1),[(0,52),(6,53),(15,45),(20,26),(25,23)],
          2.4,[(2,1.43),(4,1.46)])
    arco=curva([(X,2015,-20),(X,2015,-193),(X,2011,-242),
                (X,1990,-273),(X,1954,-298)])
    o.tubo(arco,13,2.57,n=32)
    o.trazo(arco[3:43]+[0,13,0],1.21,.23)
    p=arco[-1]
    perfil=[(-8,17),(1,20),(17,20),(21,17),(28,21),(38,21),(43,25),
            (51,41),(65,70),(72,76),(81,77),(85,75),(86,64)]
    m=pieza(o,p,[0,-.83,-.56],perfil,2.65,[(1,1.59),(5,1.44),(9,1.88),(12,1.43)],96)
    for n,r in [(6,25),(13,51)]:
        for t in np.linspace(0,2*pi,n,endpoint=False):
            o.trazo(aro((r*np.cos(t),86.3,r*np.sin(t)),3.7,n=18)@m+p,1.25,0)
    o.trazo(aro((0,86.3,0),10)@m+p,1.55,0)
    for k in (-1,1):
        x=X+k*122
        pieza(o,(x,1045,0),(0,0,-1),[(0,56),(6,56),(14,49),(20,34),(27,26)],
              2.47,[(2,1.35)])
        cruceta(o,(x,1045,-23),(0,0,-1),12 if k<0 else 47,1.24)

def repisa(o):
    # Repisa de azulejo y dos envases, uno boca abajo.
    o.material='loza'
    o.caja((492,1342,-69),(343,33,138),12,2.3,1.23)
    for x in (384,601):
        o.caja((x,1307,-35),(37,52,70),7,1.88,0)
    o.material='madera'
    o.torno(415,-79,[(1358.5,32),(1364,36),(1494,36),(1526,30),(1536,18),
                    (1540,17),(1541,21),(1564,21),(1568,18)],2.27,[(6,1.71)],suave=True)
    o.trazo(aro((415,1490,-79),36.2,a=188,b=343),1.35,.12)
    o.torno(526,-75,[(1358.5,29),(1383,29),(1390,32),(1437,36),(1492,39),(1496,38)],
        2.14,[(1,1.55),(4,1.34)])
    o.trazo(aro((526,1424,-75),35.6,a=197,b=354),1.37,.16)

def riel(o):
    o.material='metal'
    p=[(102,BARRA,0),(102,BARRA,CAIDA+103)]
    for a in np.linspace(pi,pi*1.5,33)[1:]:
        p.append((205+103*np.cos(a),BARRA,CAIDA+103+103*np.sin(a)))
    p.append((ANCHO,BARRA,CAIDA))
    o.tubo(p,11.5,2.41,n=32,eje=(0,1,0))
    for a,b in [(p[0],(0,0,-1)),(p[-1],(-1,0,0))]:
        pieza(o,a,b,[(0,34),(6,34),(9,27),(13,20),(25,18)],2.37,[(2,1.27)])
    for x in ANILLAS:
        circ=aro((x,BARRA-21,CAIDA),(24,36),'x')
        o.tubo(circ,3.25,1.59,n=12)
        o.trazo(aro((x,BARRA-55,CAIDA-5),5,'z'),1.16,.02)

def caida(u,t):
    u,t=np.broadcast_arrays(u,t)
    s=np.sin(pi*u)
    a=u/10
    x=centros(u)-t*(1-a)*(18+18*np.sin(u*.75)+9*t)
    x+=34*np.sin(t*5.6)*t*(1-a)+6*t*np.sin(u*1.9)+13*np.sin(t*pi)*np.sin(.72*u)
    y=BARRA-32-9*s*s-t*(2018-13*np.sin(u*1.6+t)-32*np.exp(-.56*(u-.9)**2))
    z=CAIDA+s*(95+4*np.cos(u*2.1)+t*(-1+6*np.cos(u*1.72)))
    z+=t*(10*np.sin(u*1.56+2*t)+8*np.sin(t*5+u*.81)+17*t**6)
    return np.stack([x,y,z],axis=-1)

def cortina(o):
    o.material='tela'
    u=np.linspace(-.16,10.22,401)
    t=np.linspace(0,1,136)
    o.superficie(caida(u,t[:,None]),2.77)
    def marca(v,h,w,inicio=.23):
        o.trazo(caida(v,h)+[0,0,-.38],w,inicio)
    for h,w in [(0.021,1.44),(.914,1.56),(.937,1.58),(.989,1.7)]:
        marca(u,h,w,.016)
    marca(-.117,t,1.43,.07)
    for i,a,b in [(0,.016,.61),(1,.114,.81),(2,.026,.45),(2,.63,.93),(3,.074,.89),
                  (4,.035,.74),(5,.45,.953),(6,.018,.52),(6,.68,.989),(7,.05,.59),
                  (8,.23,.92),(9,.033,.72),(10,.08,.94)]:
        v=np.linspace(a,b,119)
        marca(i+(.22 if i%2 else -.12)+.034*np.sin(5*v+.67*i),v,1.68,(.09,.41))
    for i in (0,1,3,4,6,8,9):
        h=np.linspace(.018,.064+.078*(.5+.5*np.sin(i*4)),70)
        marca(i+(-1)**i*.43*np.sin(9*(h-.018)),h,1.54)
    for i in [0,2,4,7,9]:
        h=np.linspace(.775+.055*np.sin(7*i),.969,56)
        marca(i+.56-1.8*(h-.775),h,1.69,.31)

def plato(o):
    o.material='loza'
    o.caja((590,8,-525),(1040,16,1050),3,1.97,0)
    for i,z in enumerate([-153,-377,-601,-828,-1045]):
        o.trazo([(57,16.6,z),(1107,16.6,z-1.3+i*.6)],1.05,(.035,.08))
    for i,x in enumerate([264,488,710,936]):
        o.trazo([(x,16.6,0),(x+2,16.6,-1090)],1.11,.09)
    o.caja((36,55,-523),(72,110,1046),6,2.41,1.48)
    o.caja((555,55,-1083),(1110,110,74),6,2.41,1.54)
    for x in [72,308,543,776,1013]:
        o.trazo([(x,7,-1120.6),(x,104,-1120.6),(x,110.5,-1115),(x,110.5,-1049)],1.11,.06)
    for z in [-204,-417,-628,-839]:
        o.trazo([(0,10,z),(0,106,z),(4,110.4,z),(70,110.4,z)],1.11,.07)
    o.material='metal'
    o.caja((381,17,-497),(139,3,139),6,2.05,0)
    o.trazo(aro((381,19,-497),56),1.73,0)
    for u in range(-2,3):
        l=np.sqrt(46**2-(u*17)**2)
        o.trazo([(381-l,19,-497+17*u),(381+l,19,-497+17*u)],1.75,.18)

def regadera():
    o=Dibujo()
    from casa import azulejos_regadera
    azulejos_regadera(o)
    plato(o)
    grifos(o)
    estante=Dibujo()
    repisa(estante)
    o.juntar(estante,(-270,35,0))
    riel(o)
    cortina(o)
    return o
