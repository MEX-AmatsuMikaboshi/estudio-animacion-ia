"""Lavabo de pedestal, accesorios que descansan en la repisa y luna de pared."""
from oficio import Dibujo, np, pi, giro, curva, pieza, cruceta, moldura, aro, cerrado

MESA=836
LUNA=-26
ALTURA=1530

def espejo(o):
    o.material='madera'
    def vuelta(r,z,a=0,b=360):
        return aro((0,ALTURA,z),(r,r+99),'z',221,a,b)
    marco=[vuelta(r,z) for r,z in [(240,0),(265,0),(275,-6),(276,-23),(273,-31),
                        (268,-36),(250,-36),(245,-32),(240,-29),(240,0)]]
    o.superficie(marco,2.98)
    for i,w in [(5,1.38),(6,1.73)]:
        o.trazo(marco[i],w,0)
    for a,b in ((8,64),(104,133),(190,263),(278,314)):
        o.trazo(vuelta(258,-36.25,a,b),1.15,.29)
    o.material='espejo'
    o.superficie([vuelta(241,LUNA),vuelta(0,LUNA)],1.65)
    o.material='vidrio'
    for x,h,l in [(-165,55,121),(-138,65,70),(95,-135,86),(120,-132,42)]:
        o.trazo([(x,ALTURA+h,LUNA-.4),(x+.69*l,ALTURA+h+l,LUNA-.4)],1.91,.29)

def mezcladora(o):
    o.material='metal'
    o.caja((0,843,-77),(228,14,63),27,2.12,0,bisel=2,vertical=False)
    o.trazo([(-88,838,-108.55),(88,838,-108.55)],1.93,.015)
    for k in [-1,1]:
        cruceta(o,(k*81,850,-77),(0,1,0),24 if k<0 else 8,.86)
    o.torno(0,-77,[(850,23),(854,25),(859,23),(863,17),(889,16),(893,14),(896,13)],
            2.15,[(2,1.25),(4,1.34)])
    ruta=curva([(0,890,-77),(0,945,-77),(0,990,-92),(0,1007,-129),
                (0,996,-174),(0,973,-197),(0,949,-202)],100)
    # El cuello ha girado un poco en su casquillo hacia el lado del vaso.
    arco=Dibujo()
    arco.material='metal'
    ruta[:,2]+=77
    arco.tubo(ruta,10.6,2.39,n=36)
    arco.trazo(ruta[11:39]+[7.9,0,-7.2],1.2,.18)
    arco.torno(0,-125,[(937,10),(939,13),(951,13),(954,11)],2.23,[(2,1.35)])
    o.juntar(arco,(0,0,-77),14)

def cuenco(o):
    o.material='cuenco'
    m=moldura(o,[(633,180,-318,-97,2,3),(642,254,-362,-73,2,3),
        (678,404,-425,-25,2.1,4),(725,514,-464,-7,2.1,5),
        (770,579,-487,-2,2.13,6),(790,602,-493,0,2.18,7),
        (816,614,-496,0,2.2,8),(829,610,-493,0,2.2,8),
        (836,594,-485,-4,2.2,8),(836,517,-463,-123,2.1,2.05),
        (832,484,-454,-133,2.08),(816,467,-446,-139,2.06),
        (750,402,-414,-146),(703,314,-372,-158),(682,185,-304,-178),
        (678,70,-261,-191)],3.15,anillos=[(8,1.67),(9,1.75)])
    o.trazo(m[5,95:147],1.31,.34)
    o.trazo(m[11,12:55],1.12,.32)
    o.material='metal'
    o.torno(0,-226,[(678,31),(680,32),(683,23),(684,19)],1.96,[(3,1.16)])
    o.trazo(aro((0,794,-144),(14,7),'z'),1.87,0)
    o.trazo(aro((0,794,-144.6),(10,4),'z',a=15,b=167),1.27,.08)

def pie(o):
    o.material='loza'
    a=moldura(o,[(0,231,-346,-64,2.45),(14,232,-346,-64,2.45),
        (23,221,-340,-70,2.36),(30,207,-334,-77,2.4),
        (76,181,-319,-85,2.28),(274,148,-303,-97,2.22),
        (458,150,-304,-92,2.2),(571,170,-314,-83,2.3),
        (610,197,-326,-75,2.42),(630,229,-337,-68,2.4),
        (647,252,-349,-70,2.25),(657,254,-348,-78,2.25)],2.9,
        anillos=[(2,1.6)])
    o.trazo(cerrado(a[0]),2.24,0)
    o.trazo(a[9][82:157],1.41,.33)
    o.gesto([(-67,62,-294),(-57,117,-303),(-51,234,-295)],1.27,.39)

def vaso():
    o=Dibujo()
    o.material='loza'
    o.torno(0,0,[(0,28),(5,30),(90,39),(100,39),(102,37),(101,34),(9,25)],
            2.34,[(4,1.3)])
    for k,L in ((-1,190),(1,168)):
        b=Dibujo()
        b.torno(0,0,[(0,3),(6,7),(64,8),(98,6),(L-39,4),(L-28,4)],1.96,suave=True)
        b.caja((0,L-17,1),(12,32,8),4,1.8,0)
        for j in range(3):
            b.caja((0,L-27+j*10,-8),(11,9,14+j%2*2),2,1.52,0)
        t=np.radians(-14 if k<0 else 7)
        r=np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]])
        r=giro(-68 if k<0 else 42)@r
        for v,_,_ in b.formas:
            v[:]=v@r
        o.juntar(b,(8*k,10,4*k))
    return o

def jabonera():
    o=Dibujo()
    o.material='loza'
    moldura(o,[(0,102,-34,34,2.6),(6,122,-39,39,2.65),
               (16,132,-43,43,2.8),(19,129,-41,41,2.8),(17,118,-37,37,2.8),
               (7,99,-31,31,2.7)],2.15,anillos=[(4,1.23)])
    b=Dibujo()
    moldura(b,[(0,54,-19,21,3.6),(6,80,-21,22,3.6),(14,78,-21,22,3.6),
                (18,68,-16,20,3.6),(22,50,-13,16)],1.93)
    o.juntar(b,(-1,7,0),13)
    return o

def lavabo(completo=True):
    o=Dibujo()
    cuenco(o)
    mezcladora(o)
    if completo:
        pie(o)
        espejo(o)
        o.juntar(vaso(),(-207,MESA,-80))
        o.juntar(jabonera(),(204,MESA,-74),-6)
    return o
