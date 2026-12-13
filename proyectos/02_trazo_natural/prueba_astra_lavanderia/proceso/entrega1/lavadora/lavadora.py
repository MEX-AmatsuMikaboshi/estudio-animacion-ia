"""Carga frontal. Z=0 pared, 146 mm reservados a mangueras."""
from oficio import Dibujo,unir,pieza,tubo,curva,np,aro,pi,cerrado
from tinta import anillo
VISTAS=[(7,9),(-29,15),(25,34)]
Z=-711
Y=387

def rueda(r,z,a=0,b=360):
    return aro((0,Y,Z+z),r,'z',201,a,b)

def placa(x,y,w,h,r,z=0):
    a=anillo(w,h,r,12)
    return cerrado(np.c_[x+a[:,0],y+a[:,1],0*a[:,0]+Z+z])

def casco(o):
    o.material='metal'
    for x in (-246,246):
        for z in (-655,-202):
            o.torno(x,z,[(0,24),(5,26),(16,26),(19,20),(20,14),(45,14)],2.86,[(3,1.51)])
    o.caja((0,46,-422),(570,38,534),9,2.6,1.57)
    # Laterales y fondo. La chapa delantera vuelve hacia dentro de la boca.
    p=anillo(594,635,13,14,36)
    a=np.c_[p[:,0],p[:,1]+368,0*p[:,0]]
    t=np.arctan2(a[:,1]-Y,a[:,0])
    def an(r,v):
        return np.c_[r*np.cos(t),Y+r*np.sin(t),Z+v+0*t]
    def rect(v,b=0):
        return (a-[0,368,0])*[1-2*b/594,1-2*b/635,1]+[0,368,Z+v]
    o.superficie([rect(561,11),rect(556,2),rect(548),rect(13),rect(4,3),rect(1,9),
             an(241,1),an(221,4),an(208,16),an(205,84),an(195,247),an(181,265)],2.85,True,True)
    o.trazo(cerrado(rect(5,2)),1.84,.006,(0,0,-1))
    for k in [-1,1]:
        for z in [-657,-179]:
            o.trazo([(k*297,54,z),(k*297,683,z)],1.51,.02,(k,0,0))
        def nervio(h,d,y,r,w):
            a=anillo(h,d,r,16)
            q=np.c_[a[:,0]*0+298*k,a[:,0]+y,a[:,1]-421]
            o.trazo(cerrado(q),w,0,(k,0,0))
        nervio(505,390,363,49,1.74)
        for y in [221,364,507]:
            nervio(52,284,y,25,1.62)
            o.gesto([(298*k,y+14,-544),(298*k,y+17,-477),(298*k,y+16,-337)],1.27,.28,(k,0,0))
    # Acceso al filtro, con una media luna para la uña.
    o.trazo(placa(-206,102,111,63,13,-.1),1.92,0,(0,0,-1))
    o.gesto([(-226,133,Z-.4),(-215,126,Z-.4),(-196,126,Z-.4),(-185,133,Z-.4)],1.52,.07,(0,0,-1))
    o.caja((0,750,-426),(594,133,562),15,2.8,1.67,vertical=True,bisel=4)
    o.caja((0,832,-428.5),(600,36,565),12,2.84,1.87,vertical=False,bisel=5)
    # Dos cantos bajo la tapa plegada.
    o.trazo([(-282,822,Z-.6),(282,822,Z-.6)],1.38,.02)
    o.material='madera'
    o.caja((178,757,Z+2),(193,94,19),7,2.23,0)
    o.trazo(placa(178,740,154,26,11,-8),1.92,.0)
    o.gesto([(103,739,Z-8),(110,745,Z-8),(148,746,Z-8),(216,746,Z-8),(249,743,Z-8)],1.4,.16)
    o.trazo(placa(178,757,193,94,6,-8),1.64,0)
    o.material='vidrio'
    o.caja((-176,760,Z+1),(185,72,13),7,2.36,0)
    o.trazo(placa(-176,760,185,72,6,-6.4),1.67,0)
    o.trazo(placa(-176,760,171,59,6,-6.4),1.42,.01)
    for a,h in [(-228,39),(-210,24)]:
        o.trazo([(a,736,Z-7),(a+h*.76,736+h,Z-7)],1.59,.3)
    for i in range(4):
        o.caja((-237+i*35,706,Z+1),(24,11,12),4,1.86,0)
    pieza(o,(-98,707,Z+4),(0,0,-1),[(0,10),(9,10),(11,9)],2.12)
    o.material='metal'
    pieza(o,(0,749,Z+4),(0,0,-1),[(0,48),(8,48),(12,44),(13,39),(26,39),(31,36)],2.66,[(1,1.68),(4,1.73)],100)
    for i,a in enumerate(np.linspace(-.53,pi+.53,11)):
        q=np.array([np.cos(a),np.sin(a),0])
        o.trazo([np.array([0,749,Z])+q*r for r in [54,61 if i%3==0 else 59]],1.55,.09)
    o.trazo([(8,771,Z-28),(12,782,Z-28)],2.85,.07)

def puerta(o):
    o.material='metal'
    # Junta de goma y aro esmaltado, cada uno con su espesor.
    def aro_cuerpo(perf,w,aros):
        pts=np.array([rueda(r,h)[:-1] for r,h in perf])
        o.superficie(pts,w,True)
        for i,g in aros:
            o.trazo(cerrado(pts[i]),g,.002)
    aro_cuerpo([(222,16),(226,0),(205,-2),(190,7),(184,33),(170,56),(176,74),(206,85)],
               2.46,[(4,1.74),(6,1.54)])
    aro_cuerpo([(230,4),(242,-4),(244,-17),(242,-40),(236,-52),(227,-55),(197,-55),
                (191,-51),(185,-37),(183,-25),(186,-8),(196,2),(230,4)],2.91,[(4,1.94),(7,1.98),(10,1.6)])
    o.trazo(rueda(218,-56,129,229),1.55,.26)
    o.trazo(rueda(220,-56,254,326),1.61,.27)
    # Agarre en media luna con el labio por delante.
    a=np.linspace(-.298,.298,108)
    def luna(r,h):
        return np.c_[r*np.cos(a),Y+r*np.sin(a),Z+h+0*a]
    borde=229-23*np.cos(a/.298*pi/2)**.65
    o.trazo(luna(borde,-56),2.38,.017)
    o.trazo(luna(229,-56),1.73,.06)
    o.trazo(luna(borde+7,-56)[14:-12],1.48,.18)
    o.caja((-236,Y,Z-10),(22,101,30),8,2.34,0)
    o.material='vidrio'
    # Tras el vidrio se ve el repliegue de abajo y el comienzo del tambor.
    o.trazo(rueda(99,263,146,318),1.31,.27)
    o.trazo(rueda(151,114,198,330),1.96,.16)
    o.trazo(rueda(142,124,226,308),1.47,.21)
    for x,y,q in [(-112,410,102),(-90,398,77),(69,343,43)]:
        o.gesto([(x,y,Z-29),(x+.5*q,y+.61*q,Z-42),(x+q,y+q,Z-33)],1.95,.29)
    o.trazo(rueda(166,-31,23,81),1.48,.3)

AGUA=[(142,745,-148),(142,745,-85),(116,791,-67),(75,870,-69),(52,975,-87),(40,1016,-110)]
DRENAJE=[(-199,141,-148),(-199,141,-82),(-236,204,-56),(-240,605,-57),(-243,865,-59),
          (-221,961,-74),(-164,967,-84),(-135,914,-83),(-135,824,-83)]
def conexion(o):
    o.material='metal'
    pieza(o,(40,1024,0),(0,0,-1),[(0,38),(7,38),(16,21),(91,17),(112,19),(118,11)],2.57,[(1,1.48)])
    pieza(o,(40,1024,-81),(0,1,0),[(0,14),(21,14),(30,9),(39,9)],2.16,[(1,1.3)])
    tubo(o,(1,1067,-81),(79,1067,-81),8.5,2.52)
    pieza(o,(40,1024,-108),(0,-1,0),[(0,13),(16,13),(18,20),(39,20),(42,12)],2.08,[(2,1.32)])
    for x,y in [(142,745),(-199,141)]:
        pieza(o,(x,y,-155),(0,0,1),[(0,28),(13,28),(17,20),(30,20)],2.12,[(1,1.41),(3,1.3)])
    o.tubo(curva(AGUA),10,2.19)
    o.tubo(curva(DRENAJE,230),14,2.08,n=32,eje=(1,0,1),aros=[(-j,1.27) for j in (24,27,30,33)])
    pieza(o,(-135,632,0),(0,0,-1),[(0,47),(9,47),(14,33),(91,26)],2.33,[(1,1.58)])
    pieza(o,(-135,632,-83),(0,1,0),[(-24,21),(0,25),(228,25),(230,31),(268,31),(268,21),(175,21)],2.25,[(3,1.27),(5,1.73)])

def modelo(conectada=True):
    o=Dibujo()
    casco(o)
    puerta(o)
    if conectada:
        conexion(o)
    return o
