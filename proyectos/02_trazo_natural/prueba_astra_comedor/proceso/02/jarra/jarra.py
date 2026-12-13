"""Vidrio soplado. Litros y espesores son decisiones del dibujo."""
from taller import *
VISTAS=[(17,11),(-47,4),(148,36)]
PAPEL=dict(grosor=1.42)
NIVEL=104
def boquilla(p):
    x,y,z=np.moveaxis(p,-1,0)
    a=np.arctan2(z,-x)
    f=np.exp(-(a/.31)**2)*np.clip((y-169)/58,0,1)**2.4
    x-=32*f
    y+=8.2*f
    return p

def modelo():
    o=Dibujo()
    o.material='botella'
    o.torno(0,0,[(0,54),(3,61),(9,62),(16,60),(33,72),(68,85),(94,87),
        (125,81),(153,67),(180,55),(198,55),(217,62),(227,67)],3.17,[],152,boquilla,True)
    o.material='agua'
    o.torno(0,0,[(12,51),(21,59),(36,69),(70,81),(94,83),(NIVEL,82)],1.04,[],118,None,True)
    o.material='vidrio'
    for y,r,w in [(NIVEL,82,2.12),(11,53,1.44),(5,61,1.5)]:
        o.trazo(aro([0,y,0],r,n=241),w,0)
    o.trazo(aro([0,102,0],80,n=86,a=195,b=289),Fino(1.15),.22)
    o.trazo(aro([0,14,0],48,n=102,a=218,b=331),Fino(1.06),.31)
    # Labio enrollado. El asa se ensancha en los puntos de soldadura.
    labio=boquilla(aro([0,227,0],65,n=250))
    o.tubo(labio,2.9,2.07,22,Y)
    asa=curva([(53,197,0),(69,201,0),(95,213,0),(117,207,0),(127,183,0),
              (123,144,0),(111,115,0),(95,97,0),(84,82,0)],130)
    t=np.linspace(0,1,len(asa))
    r=8.5+6*np.exp(-(t/.108)**2)+6*np.exp(-((t-1)/.078)**2)
    o.tubo(asa,r,2.22,26,Z)
    for s in [1,-1]:
        o.trazo((asa+r[:,None]*[0,0,s])[23:98],Fino(1.14),.4,s*Z)
    for a,b in [(233,278),(20,72)]:
        o.trazo(boquilla(aro([0,221,0],63,n=87,a=a,b=b)),Fino(1.14),.3)
    # Reflejos curvos en la panza y al pie.
    for lado in [-1,1]:
        o.gesto([(-48,168,lado*37),(-62,138,lado*40),(-68,118,lado*44)],1.25,.43,lado*Z)
        o.gesto([(63,53,40*lado),(55,38,39*lado),(44,27,37*lado)],Fino(1.18),.4,lado*Z)
    class Remate(Fino):
        superficial=True
    o.lineas=[(p,Remate(w,getattr(w,'lejano',float(w))),t,n) for p,w,t,n in o.lineas]
    return o
