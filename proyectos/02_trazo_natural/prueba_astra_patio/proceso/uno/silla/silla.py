"""Silla de patio abierta. Dos bastidores que pasan uno dentro del otro."""
from taller import *
VISTAS=((32,12),(-64,16),(153,43))
ASIENTO=425
def modelo():
    o=Dibujo()
    o.material='metal'
    for lado in [-1,1]:
        x=lado*188
        # La pata delantera sube hasta el respaldo.
        p=curva([(x,8,-212),(x,197,-17),(x,396,181),(x,473,205),(x,625,226),(x,818,259)],88)
        o.tubo(p,12.5,2.5,n=32)
        o.tubo([(lado*160,9,212),(lado*160,402,-181)],12,2.4,n=32)
        for u,z in [(188,-212),(160,212)]:
            o.caja((u*lado,10,z),(32,20,41),8,2.38,1.5)
        pieza(o,(lado*145,213,0),lado*X,[(0,8),(56,8),(56,13),(60,13),(64,8),(65,4)],2.15,[(3,1.34)])
        pieza(o,(lado*172,395,171),lado*X,[(0,8),(26,8),(27,11),(31,10),(32,6)],2.22)
        o.caja((lado*158,391,0),(31,28,390),5,2.31,1.21)
        barra(o,(lado*177,392,171),(lado*177,265,109),21,6,2,1.98,eje=X)
    for y,z,w in [(104,-112,188),(135,86,160),(395,-177,160)]:
        tubo(o,(-w,y,z),(w,y,z),9.8,2.3)
    o.material="madera"
    for i in range(5):
        z=80*(i-2)
        o.caja((0,415,z),(425,20,73),7,2.42,1.4)
        for a in [-158,158]:
            pieza(o,(a,425,z),Y,[(0,4),(1,4),(1.7,2)],1.48)
    for z,x,d in [(-168,-132,195),(-152,43,121),(-71,-44,148),(68,-176,159),(165,34,135)]:
        o.gesto([(x+d*t,426,z+3*np.sin(6*t+x)) for t in [0,.3,.78,1]],Fino(1.19,.79),.36,Y)
    for j in range(2):
        y=645+j*123
        z=211+j*21
        def combar(p):
            p[...,2]+=p[...,1]*.17-24*(p[...,0]/219)**2
            return p
        o.caja((0,y,z+14),(444,101,22),9,2.56,1.56,deformar=combar,div=18)
        for a in [-188,188]:
            pieza(o,(a,y,z+14-31),Z-.17*Y,[(0,6),(2,6),(4,4),(48,4),(49,7),(53,6)],1.76)
        for u in ([(-94,36),(-53,32),(28,31),(145,35)], [(-161,-26),(-60,-20),(54,-11),(75,-14)]):
            if u[0][0]==(-94 if j else -161):
                o.trazo(combar(curva([(a,b,-12) for a,b in u]))+[0,y,z+14],1.34,.34,-Z)
    return o
