"""Palo inclinado, cerdas recogidas en una sola raíz y desiguales en el suelo."""
from oficio import Dibujo,curva,np,pi,pieza,tubo,aro,unir
from tinta import anillo
VISTAS=[(12,4),(-56,10),(39,36)]
PAPEL=dict(tam=(1640,1920),lado=1740,grosor=1.18)

def falda(u,v):
    # Al recargarse, las cerdas cortas flexionan y la esquina que barre se abre.
    dx=102+(45-12*u)*v**1.67
    punta=np.interp(u,[-1,-.94,-.78,-.63,-.6,-.49,-.46,-.26,-.18,-.02,.03,.08,.22,.27,.34,.55,.61,.67,.89,1],
                    [9,5,4,1,2,1,5,1,3,0,6,0,2,1,3,2,7,3,5,11])
    punta=punta+1.8*np.sin(72*u+2*v)**2+2.5*np.sin(31*u)**2
    y=(141-21*u)*(1-v)+v**9*punta
    x=dx*u-19*v**2+v**3*(1.4*np.sin(46*u)+3*np.cos(17*u))
    z=-(20+16*v+4*v**2*np.sin(27*u)+3*v**3*np.sin(66*u))*np.sqrt(1-.8*u**8)
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)

def modelo():
    o=Dibujo()
    o.material='hoja'
    u=np.linspace(-1,1,365)
    v=np.linspace(0,1,63)[:,None]
    a=falda(u,v)
    a[-1,:,1]-=a[-1,:,1].min()
    m=np.concatenate([a,a[:,::-1]*[1,1,-1]],axis=1)
    o.superficie(m,3.24,True,True)
    for i,x in enumerate([-.956,-.895,-.84,-.72,-.624,-.56,-.5,-.389,-.354,-.26,-.14,-.02,.111,.198,.27,.412,.51,.56,.61,.78,.853,.913]):
        t=np.linspace([.015,.49,.64,.2,.56][i%5],1 if i%3 else .92,67)
        g=x-.026*np.sin(t*pi)+.018*np.sin(4*t+x*3)
        o.trazo(falda(g,t)+[0,0,-1.2],1.65 if i%3 else 1.31,(.26,.04))
    for k in (-1,1):
        for i in range(2 if k<0 else 1):
            t=np.linspace(.67+.059*i,1,51)
            q=falda(k*np.ones_like(t),t)
            q[:,0]+=k*np.linspace(-6,8+6*i,51)
            q[:,1]+=i*2-5*(t-.8)
            o.trazo(q,1.64,(.06,.24))
    o.material='madera'
    def tapa(p):
        p[...,1]-=.19*p[...,0]
        return p
    o.caja((0,151,0),(218,39,59),20,2.79,1.45,vertical=False,deformar=tapa,div=16)
    p=np.linspace(0,1,16)[:,None]
    m=[]
    for t in p[:,0]:
        w=208-166*t**.75
        a=anillo(w,52-12*t,19,8,16)
        m.append(np.c_[a[:,0],169+52*t-.19*a[:,0],a[:,1]])
    inicio=len(o.formas)
    o.superficie(m,2.61,True,True)
    d=np.array([.178,1.,0])
    base=np.array([0,199,0])
    pieza(o,base,d,[(0,23),(23,23),(39,19),(63,17),(66,14)],2.76,[(2,1.59),(3,1.47)])
    unir(o,inicio,2.72)
    o.gesto([(-74,190,-25),(-44,194,-25),(-21,203,-23),(-15,213,-21)],1.6,.31)
    pieza(o,base,d,[(55,12),(1197,12)],2.52)
    pieza(o,base,d,[(1159,14),(1165,15),(1208,15),(1214,11)],2.72,[(1,1.42)])
    centro=base+1226*d/np.linalg.norm(d)
    o.tubo(aro(centro,14,'z'),4.5,2.38,24,eje=(0,0,1))
    unir(o,len(o.formas)-2,2.59)
    return o
