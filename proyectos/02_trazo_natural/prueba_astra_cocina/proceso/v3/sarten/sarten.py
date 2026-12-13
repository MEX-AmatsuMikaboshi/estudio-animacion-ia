"""Sartén baja de aluminio, empuñadura calada y fondo usado."""
from utiles import *
VISTAS=((-9,38),(55,16),(153,54))
PAPEL=dict(tam=(1920,1660),lado=1740,grosor=1.32)
FONDO=6.
def empunadura():
    p=Dibujo()
    p.material='metal'
    # Placa alzada, dos cabezas en cruz sobre el cuello.
    p.caja((20,0,0),(40,13,29),6,2.51,1.38,bisel=3,vertical=False)
    for v in [p.formas[-1][0],*[l[0] for l in p.lineas]]:
        v[:,0]+=np.clip(1-v[:,0]/14,0,1)*(1.1+.62*v[:,1]-.004*v[:,2]**2)
    p.caja((43,0,0),(17,25,36),5,2.48,1.25,bisel=4,vertical=False)
    for s in (-1,1):
        tornillo(p,[23,6.3,7.4*s],Y,5.2)
        tornillo(p,[23,-6.3,7.4*s],-Y,4.8,False)
    p.material='madera'
    a,b=[],[]
    for h,d in [(-10,6),(-9,3),(-6,1),(-2,0),(3,0),(7,1),(10,4),(11,7)]:
        q=anillo(154-2*d,38-2*d,18-d,20,32)+[116,0]
        x=q[:,0]
        q[:,1]*=.89-.17*np.exp(-((x-84)/35)**2)+.08*np.exp(-((x-169)/22)**2)
        a.append(contorno(h,q))
        b.append(contorno(h,anillo(28+.5*d,12+.5*d,5.9+.25*d,20,32)+[165,0]))
    marco(p,a,b,2.7,[(6,1.15,Y),(8,1.73,Y),(15,1.38,-Y)])
    for s in (-1,1):
        p.gesto([(64,11,s*5),(93,11,s*6),(126,11,s*7),(141,11,s*7)],1.21,.36,Y)
    return mover(p,rot(Z,13),[112,32,0])

def modelo():
    o=Dibujo()
    o.material='metal'
    o.torno(0,0,[(0,79),(1,86),(3,90),(4,90)],2.65,[(1,1.38)],168)
    for r in [61,69,74]:
        o.trazo(aro([0,0,0],r,n=180),1.51,0,-Y)
    o.torno(0,0,[(3,88),(4,93),(8,101),(16,107),(33,114),(45,119),(49,121),
        (50.5,121),(51,119),(50,117.5),(47,116),(33,110.3),(17,103),(10,96),(6.3,87),(6,81)],
        2.95,[(7,1.56),(9,1.59)],196,suave=True)
    for a,b in [(9,90),(117,239),(272,345)]:
        o.trazo(aro([0,6.4,0],87,n=123,a=a,b=b),1.33,.29,Y)
    for r,a,b in [(66,176,242),(47,12,58)]:
        o.trazo(aro([7,6.13,-2],r,n=100,a=a,b=b),1.34,.33,Y)
    for pts in [[(-50,23),(-28,39),(-3,45),(18,43)],
                [(-43,31),(-26,42),(-13,45)], [(-14,-43),(9,-41),(45,-21)],
                [(16,-39),(34,-31),(51,-16)],[(29,-28),(41,-20)]]:
        o.gesto([(x,FONDO+.1,z) for x,z in pts],1.32,.32,Y)
    for a,b in [(32,71),(181,239),(277,332)]:
        o.trazo(aro([0,17,0],107.8,n=96,a=a,b=b),1.21,.31)
    for s in [-1,1]:
        d=unit(-X+.41*Y-.105*s*Z)
        tornillo(o,[108.95,32,s*12],d,4.9,False)
        v=o.formas[-1][0]
        v[:]+=np.maximum(0,(v-[108.95,32,s*12])@(-d)-1.)[:,None]*d
    o.juntar(empunadura())
    return o
