"""Obra del patio. El frente de la casa está en Z=0."""
from taller import *
M=2310
L=7170
ENTRADA=-497
REJA=484

def plano(o,a,b,y,u,w=1.78):
    o.superficie([[[x,v,z] for x,z in (a,b)] for v in (y,u)],w)

def piso(o):
    o.material='muro'
    o.superficie([[(-M,0,z),(M,0,z)] for z in [0,-L]],2.12)
    # Paños grandes de colado. La junta se pierde en la zona de paso.
    for v,c,s,w in [(-1280,1,1460,1.39),(-1280,-1,870,1.22),(-5040,1,840,1.48),(-5040,-1,2570,1.51)]:
        x=c*(M-np.linspace(0,s,88))
        o.trazo(np.c_[x,.7+x*0,v+2*np.sin(x*.005)+np.sin(x*.024)+x*.018],w,(0,.4),Y)
    for x,z,ang in [(1342,-129,22)]:
        p=aro((x,1,z),156,'y',90,ang,ang+110)
        p[:,2]+=np.sin(p[:,0]/11)*2
        o.trazo(p,1.18,.32,Y)
    # Coladera con placa al ras.
    q=Dibujo()
    q.material='metal'
    q.torno(0,0,[(0,102),(3,102),(3,88)],2.11,[(2,1.41)],96)
    for i in range(-2,3):
        l=np.sqrt(81**2-(i*36)**2)
        q.trazo([(-l,3,i*36),(l,3,i*36)],1.58,.05,Y)
    o.juntar(q,(-1840,0,-1665),76)

def ventana(o):
    q=Dibujo()
    q.material='muro'
    q.caja((0,1630,112),(1350,1130,38),4,1.68,0)
    for i in [-1,1]:
        plano(q,(i*675,0),(i*675,124),1060,2200,1.87)
        q.caja((i*704,1630,-9),(74,1140,32),6,2.16,1.36)
    q.caja((0,2216,-9),(1484,86,32),6,2.16,1.38)
    q.caja((0,1064,-63),(1570,79,266),8,2.45,1.71)
    q.caja((0,999,-32),(1480,56,147),4,1.82,1.12)
    q.material='metal'
    for x in [-635,635,0]:
        q.caja((x,1630,69),(49,1080,38),3,1.67,1.07)
    for y in (1104,1808,2159):
        q.caja((0,y,69),(1318,47,37),3,1.8,1.2)
    for x,y,l in [(-384,1392,169),(-326,1384,95),(131,1507,125),(283,1945,78)]:
        q.trazo([(x,y,87),(x+l,y+l*1.31,87)],1.18,.31,-Z)
    for i in [-1,1]:
        q.caja((680*i,1633,-67),(27,1053,34),4,2.13,1.13)
    for y in (1123,1845,2151):
        q.caja((0,y,-67),(1357,22,29),3,2.15,1.14)
    for x in [-448,-222,0,222,448]:
        tubo(q,(x,1123,-67),(x,2151,-67),8.2,1.9)
        pieza(q,(x,1322,-67),Y,[(0,10),(5,14),(11,12),(31,20),(49,12),(55,14),(60,10)],1.89)
    for x in (-560,-335,-111,111,335,560):
        # Arcos en el fijo superior.
        p=aro([x,1912,-68],(110,169),'z',72,0,180)
        p=np.vstack([p[0]-69*Y,p,p[-1]-69*Y])
        q.tubo(p,6.1,1.86,eje=Z)
    o.juntar(q,(1128,0,0))

def alero(o):
    q=Dibujo()
    q.caja((0,2548,-229),(1660,68,519),6,2.64,1.5,deformar=lambda p:p+np.expand_dims(p[...,2]*.22,-1)*Y)
    for s in (-1,1):
        x=s*727
        q.caja((x,2371,-38),(76,415,76),6,2.35,1.5)
        barra(q,(x,2217,-42),(x,2487,-399),63,65,5,2.27,1.25,eje=X)
        pieza(q,(x,2189,-75),-Z,[(0,8),(6,8),(9,5)],1.65)
    q.material='barro'
    a=np.linspace(0,pi,36)
    for i in range(-5,6):
        x=i*150
        for j in [0,1]:
            z=-534+j*265+6*np.cos(i*5)
            h=2583+.22*(z+229)
            p=np.c_[x+75*np.cos(a),h+59*np.sin(a),z+0*a]
            q.superficie([p-[0,9,0],p,p+[0,70,308]],2.17)
            q.trazo(p,1.41,0,-Z)
    o.juntar(q,(ENTRADA,0,0))

def luz(o):
    o.material='metal'
    c=np.array([ENTRADA-970,1914,0])
    pieza(o,c,-Z,[(0,68),(9,70),(15,68),(22,55),(27,32)],2.28,[(2,1.39)])
    p=curva([c-25*Z,c-70*Z+43*Y,c-169*Z+50*Y,c-204*Z+18*Y,c-204*Z-48*Y])
    o.tubo(p,11,2.25)
    o.torno(c[0],-204,[(1836,39),(1866,39),(1877,32),(1894,21)],2.42,[(1,1.3)])
    o.torno(c[0],-204,[(1764,124),(1768,132),(1778,128),(1811,69),(1854,41),(1858,36)],2.54,[(1,1.65),(4,1.46)],suave=True)
    o.material='cuenco'
    o.torno(c[0],-204,[(1679,2),(1690,35),(1724,52),(1756,42),(1775,28)],2.13,suave=True)

def casa(o):
    o.material='muro'
    e=ENTRADA
    a=len(o.formas)
    for x,b,y,h in [(-M,e-512,0,2990),(e-512,e+512,2353,2990),(e+512,453,0,2990),
                    (453,1803,0,1060),(453,1803,2200,2990),(1803,M,0,2990)]:
        plano(o,(x,0),(b,0),y,h)
    unir(o,a,2)
    for x,b in [(-M,e-512),(e+512,M)]:
        o.caja(((x+b)/2,73,-10),(b-x,146,22),3,1.88,1.17)
    o.caja((0,2983,-43),(M*2,110,182),7,2.2,1.42)
    o.caja((0,2897,-21),(M*2,62,91),4,2,1.15)
    # Pasillo con duela y una segunda entrada al fondo.
    plano(o,(-2110,2520),(2260,2520),145,3010,1.45)
    o.caja((0,55,1492),(4240,180,2660),1,1.6,0)
    for x in range(-1400,1410,210):
        o.trazo([(x,146,163),(x,146,2510)],1.04,(.05,.4),Y)
    o.caja((0,212,2497),(5810,134,46),3,1.5,0)
    for x in (-985,69):
        o.caja((x,1256,2339),(95,2215,306),5,1.75,1.14)
    o.caja((-456,2316,2339),(1029,93,306),4,1.7,1.17)
    # Aplanado desprendido en contacto con el zoclo.
    for x,y,esc in [(-2180,147,1),(1930,146,.81)]:
        pts=[(0,0),(28,13),(52,9),(103,35),(99,49),(127,74),(180,69),(191,43),
             (241,46),(257,24),(275,29),(324,5),(369,0)]
        if esc<1:
            pts=[(0,0),(26,15),(57,11),(69,31),(128,39),(160,25),(184,7),(221,0)]
        o.trazo([(x+u*esc,y+v*esc,-1) for u,v in pts],1.4,.02,-Z)
    # El desprendimiento continúa desde el zoclo al lado del escalón.
    o.trazo([(x,y,-2) for x,y in [(132,146),(159,158),(207,157),(234,176),(248,172),
            (257,201),(281,217),(296,210),(303,227),(330,229),(348,212),(361,179),
            (375,171),(394,181),(425,164),(434,151),(459,146)]],1.52,.04,-Z)
    o.trazo([(x,y,-2) for x,y in [(234,176),(260,173),(270,199),(287,210)]],1.25,.13,-Z)
    ventana(o)
    alero(o)
    luz(o)

def puerta_calle(o):
    q=Dibujo()
    q.material='metal'
    def arco(x):
        return 1830+175*(1-(x/597)**2)
    for s in [-1,1]:
        q.caja((s*576,915,0),(41,1810,46),4,2.35,1.4)
    u=np.linspace(-597,597,90)
    for h,r in [(0,18),(-214,11)]:
        q.tubo(np.c_[u,arco(u)+h,u*0],r,2.3,eje=Z)
    for h in (59,873):
        q.caja((0,h,0),(1120,58,40),3,2.21,1.32)
    q.caja((0,466,0),(1115,758,17),3,1.58,0)
    for i in range(-4,5):
        x=i*124
        if i<4:
            q.trazo([(x+62,87,-9),(x+62,845,-9)],1.24,0,-Z)
        tubo(q,(x,875,0),(x,arco(x),0),9,1.71)
    q.caja((494,1000,1),(133,145,35),6,2.18,1.22)
    pieza(q,(501,986,-15),-Z,[(0,17),(42,16),(55,24),(70,15)],1.93)
    q.caja((467,1012,-67),(152,21,24),8,1.97,0)
    for i in range(-4,4):
        x=124*i+62
        t=np.linspace(0,2*pi,76)
        p=np.c_[x+52*np.cos(t),arco(x)-106+79*np.sin(t)-.000982*x*52*np.cos(t),t*0]
        q.tubo(p,5.5,1.42,eje=Z)
    for x in [-685,685]:
        q.material='muro'
        q.caja((x,1039,0),(177,2078,238),7,2.38,1.47)
        q.caja((x,2070,0),(219,69,279),7,2.27,1.39)
        q.caja((x,2121,0),(185,41,243),5,1.91,1.22)
    o.juntar(q,(REJA,0,-L),180)

def bardas(o):
    o.material='muro'
    for s in [-1,1]:
        x=M*s
        plano(o,(x,-L),(x,0),0,1730,2.03)
        o.caja((x+s*36,1731,-L/2),(167,83,L),6,2.12,1.38)
        o.caja((x-s*6,52,-L/2),(12,104,L),2,1.68,1)
        for z in [-5710,-1760]:
            o.caja((x-s*21,885,z),(48,1770,196),3,1.9,1.14)
            o.caja((x,1776,z),(182,64,226),5,1.93,1.22)
        a=REJA+s*760
        plano(o,(a,-L),(x,-L),0,1520,2.04)
        o.caja(((a+x)/2,1522,-L),(abs(a-x),70,182),6,2,1.24)
        o.caja(((a+x)/2,64,-L+4),(abs(a-x),128,23),3,1.78,1)
    # Un borde perdido y vuelto a resanar al pie de la barda mojada.
    for p in [[(-4160,104),(-4124,117),(-4083,113),(-4042,128),(-4020,151),
                (-4005,149),(-3977,178),(-3930,175),(-3924,187),(-3900,165),(-3872,168),
                (-3853,150),(-3810,142),(-3780,125),(-3717,132),(-3685,104)],
              [(-3930,175),(-3908,152),(-3877,154),(-3853,150)]]:
        o.trazo([(-M+2,y,z) for z,y in p],1.48,.06,X)
    puerta_calle(o)

def modelo():
    o=Dibujo()
    piso(o)
    casa(o)
    bardas(o)
    return o
