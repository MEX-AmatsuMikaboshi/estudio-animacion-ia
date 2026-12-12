"""Mueble bajo de madera con la tele encima. mm, Y arriba, frente hacia -Z.

Dos puertas a los lados, un hueco al centro con el decodificador, un portarretratos
y los cables que bajan juntos por detrás.
"""
from tinta import Dibujo, curva, aro, np, pi
from blandos import gauss
from mesa import veta

W,D,H=1400,420,520

def mueble(o,v):
    # Zoclo metido para que no lo pateen.
    o.caja((0,30,8),(W-60,60,D-60),4,2.4,0,vertical=False)
    # Costados, fondo y entrepaños: la cubierta se apoya en los costados.
    for s in (-1,1):
        o.caja((s*(W/2-10),60+(H-60-26)/2,0),(20,H-60-26,D),3,2.55,1.3,vertical=False)
    o.caja((0,(H-26)/2+30,D/2-5),(W-40,H-86,10),2,2.0,0)
    o.caja((0,69,0),(W-40,18,D-12),3,2.3,0)
    # Dos tableros verticales que cierran el hueco del centro.
    for s in (-1,1):
        o.caja((s*262,60+(H-60-26)/2,6),(18,H-60-26,D-20),3,2.3,1.2,vertical=False)
    o.caja((0,282,6),(506,18,D-20),3,2.3,1.25,vertical=False)
    # Cubierta un poco volada al frente y a los lados.
    o.caja((0,H-13,-6),(W+16,26,D+14),6,2.75,1.6,bisel=5)
    # Puertas con su luz de 3 mm y una jaladera de barra.
    for s in (-1,1):
        cx=s*(271+(W/2-20-271)/2+2)
        ancho=W/2-20-271-6
        o.caja((cx,60+(H-60-26)/2+1,-D/2-9),(ancho,H-60-26-8,18),3,2.5,1.35,vertical=True)
        xj=s*(271+12+16)
        camino=curva([(xj,300,-D/2-18),(xj,300,-D/2-36),(xj,312,-D/2-40),(xj,388,-D/2-40),
                      (xj,400,-D/2-36),(xj,400,-D/2-18)],60)
        o.tubo(camino,5.2,2.2,14,eje=(1,0,0))
    # Sin vetas ni rayas de desgaste en las puertas: a este tamaño se leen como rayones.

def decodificador(o):
    o.caja((0,22.5,0),(250,45,175),6,2.3,1.35)
    o.trazo(aro((88,25,-88),2.6,'z'),1.2,0)
    for x in (-95,-60):
        o.trazo([(x,33,-88.2),(x+22,33,-88.2)],1.0,.2)

def tele(o,v):
    a=Dibujo()
    Wt,Ht=968,560
    y0=86
    # Marco delgado y pantalla un poco hundida: el borde entre los dos es el bisel.
    a.caja((0,y0+Ht/2,0),(Wt,Ht,22),5,2.7,0,bisel=4)
    pant=Dibujo()
    pant.caja((0,0,0),(Wt-20,Ht-20,4),2,2.1,0,bisel=1)
    a.juntar(pant,(0,y0+Ht/2+3,-10.5))
    # Lomo de atrás donde va la electrónica.
    a.caja((0,y0+Ht*.42,32),(620,330,46),30,2.3,0,bisel=16)
    # Dos patas de lámina en V cerca de las orillas, rectas, con su taconcito de hule.
    for s in (-1,1):
        x=s*370
        for zf in (-96,104):
            p0=np.array([x,y0+6,4.])
            p1=np.array([x+s*8,9,zf])
            a.tubo(np.linspace(p0,p1,16),np.linspace(8,6.5,16),2.4,12,eje=(1,0,0))
            a.caja(tuple(p1+[0,-4.5,0]),(22,9,22),3,2.0,0,bisel=2)
    if v>1:
        # Un rayo de luz de la ventana sobre la pantalla apagada, cortado antes de la orilla.
        for d,(a0,b0) in ((0,(.18,.36)),(26,(.2,.31))):
            p0=np.array([-Wt/2+90+d,y0+Ht-70,-13.2])
            p1=np.array([-Wt/2+90+d+Ht*.55,y0+70,-13.2])
            t=np.linspace(a0,b0,20)[:,None]
            a.trazo(p0+(p1-p0)*t*2.2,1.1,.3)
        # El botón de encendido, abajo al centro.
        a.trazo(aro((0,y0+4,-11.5),3.5,'z',30),1.1,0)
    return a

def portarretratos(o):
    a=Dibujo()
    a.caja((0,0,0),(176,228,14),4,2.3,1.2,bisel=2)
    a.caja((0,0,-7.5),(130,182,2),1,1.4,0,bisel=.5)
    # Pata de cartón atrás.
    a.caja((0,-40,40),(40,150,3),2,1.6,0,bisel=1)
    # Encargo 36: la foto. Paspartú y, adentro, dos siluetas (una persona grande y una
    # chica) frente al horizonte del mar: se lee "foto de familia" sin dibujar caras.
    zf=-9.6
    def poli(pts,w=.9,p=.1):
        q=np.asarray(pts,float)
        a.trazo(np.c_[q[:,0],q[:,1],np.full(len(q),zf)],w,p)
    poli([(-50,-74),(50,-74),(50,74),(-50,74),(-50,-74)],.85,0)
    xs=np.linspace(-50,50,30)
    poli(np.c_[xs,-18+1.5*np.sin(xs/13)],.8,.15)
    t=np.linspace(0,2*pi,30)
    poli(np.c_[-14+12*np.cos(t),24+13*np.sin(t)],.95,0)
    poli([(-42,-74),(-40,-14),(-30,4),(-14,8),(2,4),(12,-14),(14,-74)],.95,.05)
    poli(np.c_[22+8.5*np.cos(t),-2+9*np.sin(t)],.95,0)
    poli([(12,-74),(13,-34),(18,-20),(26,-20),(32,-30),(34,-74)],.95,.05)
    # Recargado hacia atrás 12 grados.
    c=np.radians(12)
    R=np.array([[1,0,0],[0,np.cos(c),-np.sin(c)],[0,np.sin(c),np.cos(c)]])
    b=Dibujo()
    for v,f,w in a.formas:
        b.formas.append((v@R.T+[0,113,0],f,w))
    for v,w,p,n in a.lineas:
        b.lineas.append((v@R.T+[0,113,0],w,p,None if n is None else n@R.T))
    return b

def cables(o):
    # Salen de la tele, bajan juntos por detrás del mueble y llegan al piso.
    for k,dx in ((0,0),(1,16)):
        camino=curva([(120+dx,H+200,D/2-150),(130+dx,H+90,D/2-150),(150+dx,H+22,D/2+20),
                       (165+dx*.6,H-60,D/2+34),(180+dx*.4,260,D/2+40),(200+dx*.3,40,D/2+46),
                       (260+dx*.2,6,D/2+60),(420,4+k*4,D/2+70)],90)
        o.tubo(camino,3.2,1.6,10,eje=(1,0,0))
    # Un amarre de alambre forrado los junta a media bajada.
    o.tubo(curva([(171,300,D/2+48),(186,302,D/2+32),(199,301,D/2+42),(186,299,D/2+52),(171,300,D/2+48)],30),
           1.6,1.4,8,eje=(0,1,0))

def mueble_tv(v=3):
    o=Dibujo()
    mueble(o,v)
    t=tele(o,v)
    o.juntar(t,(0,H,30))
    if v>1:
        d=Dibujo()
        decodificador(d)
        o.juntar(d,(-20,78,-10),4)
        p=portarretratos(o)
        # Volteado hacia el sofá y la ventana, no de frente a la tele.
        o.juntar(p,(560,H,-60),42)
        cables(o)
    return o
