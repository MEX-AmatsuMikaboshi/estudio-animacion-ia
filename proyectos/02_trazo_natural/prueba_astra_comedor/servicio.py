"""Lo último por recoger. Una taza con cucharita sobre su plato."""
from taller import *
from loza import plato,taza
VISTAS=[(11,17),(-38,8),(142,50)]
PAPEL=dict(grosor=1.33)
def modelo():
    o=Dibujo()
    o.juntar(plato(86))
    o.trazo(aro([0,20.8,0],77,n=140),1.29,0,Y)
    o.juntar(taza(1),(3,8.6,-2),-8)
    q=Dibujo()
    q.material='metal'
    # El mango toca el labio en la parte opuesta al asa.
    a=np.linspace(-1,1,33)
    y=np.linspace(0,46,66)
    s=np.sqrt(np.maximum(0,1-(y/23-1)**2))
    x=s[:,None]*a*14
    z=-5*s[:,None]**2*(1-a**2)
    q.superficie(np.stack([x,y[:,None]+0*x,z],axis=2),2.24)
    perfil(q,[0,0,0],'z',[(-4,37),(-3.7,76),(-5,119),(-7,139),(-5,145),
                (0,147),(5,145),(7,139),(5,118),(3.6,77),(4,37)],2.6,2.15,0,r=5)
    unir(q,0,2.25)
    mover(q,rot(Z,29)@giro(12),[4,21.7,0])
    o.juntar(q)
    return o
