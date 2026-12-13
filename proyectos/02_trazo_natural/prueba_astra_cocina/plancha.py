"""Burro abierto, camiseta de niño a medio planchar y plancha sobre el talón."""
from utiles import *
VISTAS=((-16,26),(38,14),(161,39))
PAPEL=dict(grosor=1.12)
ALT=860.
def patas(o):
    o.material='metal'
    for s in [-1,1]:
        x=382*s
        tubo(o,[x,18,-204],[x,18,204],14,2.63)
        for j in (-1,1):
            pieza(o,[x,18,j*182],j*Z,[(0,15),(4,18),(32,18),(36,16)],2.6,[(1,1.4),(3,1.45)])
        # Cada pata es un tubo en T. La otra T cruza por el costado.
        z=s*17
        tubo(o,[x,18,z],[-x*.79,806,z],15,2.88)
        tubo(o,[-x*.79,806,-129],[-x*.79,806,129],12,2.41)
        for j in (-1,1):
            o.caja([-x*.79,812,j*105],[39,36,18],6,2.2,0)
            tornillo(o,[-x*.79,806,j*114],Z*j,8)
        o.caja([11,826,s*105],[746,17,26],4,2.08,1.37)
    y=18+788/1.79
    pieza(o,[0,y,-37],Z,[(0,14),(5,14),(6,10),(69,10),(69,14),(74,14)],2.32,[(1,1.21)])
    for s in [-1,1]:
        tornillo(o,[0,y,37*s],Z*s,9)
    for a in range(5):
        o.trazo([[210+a*21,818,-118],[216+a*21,827,-118]],1.45,.09,-Z)
    o.tubo(cordon([(233,817,-108),(233,803,-153),(215,796,-174),(175,796,-174)],60),5,2.1,eje=Y)

def funda(o):
    o.material='madera'
    def nivel(h,d):
        p=anillo(1150-2*d,376-2*d,97-d,20,58)
        x=p[:,0]
        s=np.clip((-x-255)/335,0,1)
        p[:,1]*=1-.46*s**2*(3-2*s)
        return contorno(ALT+h,p)
    sec=[nivel(h,d) for h,d in [(-29,25),(-25,12),(-16,3),(-11,0),(-4,3),(0,14)]]
    o.superficie(sec,2.76,True,True)
    o.trazo(cerrado(sec[2]),1.66,0)
    o.trazo(cerrado(sec[5]),1.22,0,Y)
    o.material='metal'
    o.superficie([nivel(-35,37),nivel(-27,37)],2.1,True,True)

def tela(x,z):
    # Desenrollar la tela siguiendo la longitud del cuarto de circunferencia.
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float))
    s=np.maximum(0,-z-174)
    t=np.minimum(s/24,pi*.5)
    l=np.maximum(s-12*pi,0)
    f=(1-np.exp(-l/91))
    pliegue=(10*np.sin(x/29+l/115)+5.6*np.cos(x/15+l/190)+7*np.sin(x/58-.5))
    v=z+s-24*np.sin(t)-f*(18+pliegue)
    h=ALT+4-24*(1-np.cos(t))-l+f*pliegue*.52
    arruga=np.exp(-((x+256+.37*z)/59)**2)
    h+=arruga*(4+4*np.sin((x-z*.34)*.13))*np.exp(-((z+40)/125)**2)
    return np.stack([x+f*(12*np.sin(x/69)+8)+.046*z,h,v],axis=-1)

def camiseta(o):
    o.material='madera'
    # El cuello, las costuras y el bajo se miden sobre la misma prenda.
    cx=-100.
    x=np.linspace(-183,183,158)
    alto=131-19*(x/183)**2-11*np.exp(-(x/68)**2)
    bajo=-418+.104*x+7*np.sin(.032*x)+3*np.sin(.061*x)
    z=np.linspace(0,1,145)[:,None]*(alto-bajo)+bajo
    pa=tela(cx+x,z)
    o.superficie(pa,2.67)
    o.trazo(tela(cx+x,bajo+16)-Z,1.54,.06,-Z)
    o.trazo(tela(cx+x,bajo+21)-Z,1.06,.06,-Z)
    for s in (-1,1):
        # Manga corta con costura independiente y boca inclinada.
        q=np.array([[168,113],[211,101],[299,38],[249,-52],[185,-24],[167,-14]])
        if s<0:
            q[2:5]=[[279,57],[230,-39],[187,-31]]
        f=np.linspace(0,1,47)[:,None]
        a=curva(q[:3],66)
        b=curva(q[:2:-1],66)
        xx,zz=np.moveaxis(a[None]*(1-f[:,:,None])+b[None]*f[:,:,None],2,0)
        manga=tela(cx+s*xx,zz)
        manga[:,:,1]+=2.2+4*np.sin((f+.1)*pi)+3*np.exp(-((xx-217)/30)**2)
        if s<0:
            manga[:,:,1]+=12*np.exp(-((xx-236+f*40)/13)**2)
        o.superficie(manga,2.45)
        o.trazo(manga[:,-8],1.52,.05,Y)
        o.trazo(manga[:,0],1.49,.1,Y)
        o.trazo(manga[13,1:38],1.31,.27,Y)
    for r,w in [(1,2.21),(.82,1.48)]:
        a=np.linspace(0,2*pi,112)
        o.trazo(tela(cx+69*r*np.cos(a),65+36*r*np.sin(a))+Y,w,0,Y)
    # Bolsita de pecho.
    bx=cx+91
    for d,w in [(0,1.82),(5,1.08)]:
        p=np.array([(-38+d,18),(38-d,18),(36-d,-57+d),(2,-74+d),(-37+d,-57+d),(-38+d,18)])
        o.trazo(tela(bx+p[:,0],p[:,1])+Y,w,.05,Y)
    o.trazo(tela(np.linspace(bx-38,bx+38),8)+Y,1.49,.03,Y)
    for x,z,h in [(-213,-405,152),(-53,-379,112),(40,-183,-189),(-270,-173,-94),(-132,-212,-95)]:
        t=np.linspace(0,1,80)
        o.trazo(tela(x+12*np.sin(t*2.7)+7*t,z+h*t)-Z*1.1,1.66,.34,-Z)
    for pts in [[(-273,-20),(-250,-48),(-235,-109)],[(-281,-41),(-253,-78),(-248,-111)],
                [(-265,36),(-236,12),(-213,-1)],[(83,-64),(64,-68),(44,-86)]]:
        q=curva(pts)
        o.trazo(tela(*q.T)+Y,1.49,.3,Y)

def hierro():
    p=Dibujo()
    def suela(h,rx,rz,x):
        t=np.linspace(0,pi,96)
        mitad=np.c_[x-rx*np.cos(t),rz*np.sin(t)*(.91-.44*np.cos(t))]
        return contorno(h,np.vstack((mitad,mitad[-2:0:-1]*[1,-1])))
    p.material='metal'
    base=[suela(*v) for v in [(0,126,58,-4),(6,128,60,-4),(11,125,58,-4)]]
    p.superficie(base,2.8,True,True)
    p.trazo(cerrado(base[0]),1.45,0,-Y)
    for q in suela(0,100,45,-6)[4::10]:
        p.trazo(aro(q,(4.5,2.8),n=18),1.53,0,-Y)
    p.material='madera'
    y=[(10,121,58,-3),(18,124,62,-2),(28,118,59,6),(46,104,52,19),(58,87,46,32),(62,76,40,41)]
    cuerpo=np.array([suela(*v) for v in PchipInterpolator(np.arange(len(y)),y)(np.linspace(0,5,51))])
    p.superficie(cuerpo,2.72,True,True)
    p.trazo(cerrado(cuerpo[14]),1.63,0)
    p.trazo(cerrado(cuerpo[-1]),1.34,0,Y)
    for s in [-1,1]:
        p.gesto([(-92,26,s*25),(-60,29,s*45),(12,36,s*58),(67,41,s*53),(98,48,s*39)],1.61,.19,Z*s)
    # Talón ancho y arco de agarre. Se sostiene en el plano x=128.
    p.caja([105,73,0],[46,126,85],14,2.64,1.52)
    mango=cordon([(-69,19,0),(-64,55,0),(-42,107,0),(-10,124,0),(66,125,0),(105,109,0)],127)
    t=np.linspace(0,1,len(mango))
    p.tubo(mango,17+16*np.exp(-(t/.28)**2)+6*t**5,2.74,34,Z)
    for s in (-1,1):
        p.trazo(mango[59:107]+Z*16.7*s,1.42,.29,s*Z)
    p.torno(25,0,[(60,20),(65,24),(76,24),(79,21)],2.3,[(1,1.58),(3,1.43)])
    for s in [-1,1]:
        pieza(p,[-44,117,s*10],Y-.39*X,[(-5,8),(11,8),(15,6)],2.)
    pieza(p,[-74,62,0],-X+.49*Y,[(0,8),(16,8),(19,6)],2.08,[(2,1.42)])
    return mover(p,rot(Z,-90),[0,128,0])

def cable():
    p=cordon([(425,893,25),(468,932,21),(508,945,-5),(565,913,-27),(601,837,-48),
        (615,645,-64),(609,366,-69),(617,120,-71),(642,36,-89),(712,4,-122),
        (778,4,-90),(802,4,-38),(771,4,3),(707,4,7),(642,6,52),(608,9,86)],548)
    p[:,1]=np.maximum(4,p[:,1])
    return p

def modelo():
    o=Dibujo()
    patas(o)
    funda(o)
    camiseta(o)
    o.juntar(hierro(),[300,ALT,56],-14)
    p=cable()
    pieza(o,p[0],p[1]-p[0],[(-7,11),(5,11),(12,9),(32,6)],2.31,[(1,1.39)])
    flexible(o,p,4,2.36)
    clavija(o,p[-1],(p[-1]-p[-2])*[1,0,1],1.125)
    return o
