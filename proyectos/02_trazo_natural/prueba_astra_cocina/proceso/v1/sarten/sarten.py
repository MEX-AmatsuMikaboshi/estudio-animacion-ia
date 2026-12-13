"""Sartén baja de aluminio, empuñadura calada y fondo usado."""
from utiles import *
VISTAS=((-19,32),(55,16),(153,54))
PAPEL=dict(tam=(1920,1660),lado=1740,grosor=1.32)
FONDO=6.
def empunadura():
    p=Dibujo()
    p.material='metal'
    # Placa alzada, dos cabezas en cruz sobre el cuello.
    p.caja((16,0,0),(40,13,29),6,2.51,1.38,bisel=3,vertical=False)
    pieza(p,[33,0,0],X,[(-2,14),(9,15.4),(14,15.4),(16,13.4)],2.32,[(2,1.24)],86)
    for s in (-1,1):
        tornillo(p,[17,6.3,7.4*s],Y,5.2)
        tornillo(p,[17,-6.3,7.4*s],-Y,4.8,False)
    p.material='madera'
    a,b=[],[]
    for h,d in [(-10,6),(-9,3),(-6,1),(-2,0),(3,0),(7,1),(10,4),(11,7)]:
        q=anillo(154-2*d,38-2*d,18-d,20,32)+[116,0]
        x=q[:,0]
        q[:,1]*=.94-.17*np.exp(-((x-84)/35)**2)+.08*np.exp(-((x-169)/22)**2)
        a.append(contorno(h,q))
        b.append(contorno(h,anillo(28+.5*d,12+.5*d,5.9+.25*d,20,32)+[165,0]))
    marco(p,a,b,2.7,[(6,1.15,Y),(8,1.41,Y),(15,1.38,-Y)])
    for s in (-1,1):
        p.gesto([(64,11,s*5),(93,11,s*6),(126,11,s*7),(141,11,s*7)],1.21,.36,Y)
    return mover(p,rot(Z,13),[112,32,0])

def modelo():
    o=Dibujo()
    o.material='metal'
    o.torno(0,0,[(0,79),(1,86),(4,90),(6,90)],2.65,[(1,1.38)],168)
    for r in [61,69,74]:
        o.trazo(aro([0,0,0],r,n=180),1.51,0,-Y)
    o.torno(0,0,[(3,88),(4,93),(8,101),(16,107),(33,114),(45,119),(49,121),
        (50.5,121),(51,119),(50,117.5),(47,116),(33,110.3),(17,103),(10,96),(6.3,87),(6,81)],
        2.95,[(7,1.56),(9,1.59)],196,suave=True)
    for a,b in [(9,90),(117,239),(272,345)]:
        o.trazo(aro([0,6.4,0],87,n=123,a=a,b=b),1.33,.29,Y)
    for r,a,b in [(66,176,274),(59,180,228),(43,37,108),(38,55,91)]:
        o.trazo(aro([7,6.13,-2],r,n=100,a=a,b=b),1.34,.33,Y)
    for a,b in [(32,71),(181,239),(277,332)]:
        o.trazo(aro([0,17,0],107.8,n=96,a=a,b=b),1.21,.31)
    for s in [-1,1]:
        d=unit(-X+.41*Y-.105*s*Z)
        tornillo(o,[108.8,32,s*12],d,5.4,False)
    o.juntar(empunadura())
    return o
