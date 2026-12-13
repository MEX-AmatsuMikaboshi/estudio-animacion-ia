"""Mesa de terraza del catálogo. Medidas leídas del guion, carpintería del patio."""
from taller import *
import json
from pathlib import Path
P=json.loads((Path(__file__).resolve().parent.parent/'catalogo_objetos/mesa_terraza/guion.json').read_text(encoding='utf8'))['parametros']
VISTAS=((23,19),(-54,21),(138,41))
W,D,H,t,v,a,s,f,r,b=[P[k] for k in 'ancho_tablero fondo_tablero alto grueso_tablero vuelo_tablero pata adelgaza_pata alto_faldon remetido_faldon grueso_faldon'.split()]
BAJO=H-t
PATA=W/2-v-a/2
def modelo():
    o=Dibujo()
    for x,z in [(-1,-1),(1,-1),(-1,1),(1,1)]:
        def estrechar(p):
            p[...,[0,2]]*=np.expand_dims(s+(1-s)*(.5+p[...,1]/BAJO),-1)
            return p
        o.caja((PATA*x,BAJO/2,PATA*z),(a,BAJO,a),4,2.64,1.59,deformar=estrechar)
        for m in [Y*0+Z*z,X*x]:
            for y in [BAJO-34,BAJO-88]:
                pos=np.array([x*PATA,y,z*PATA])+m*a*.49
                pieza(o,pos,m,[(0,5),(1,5),(1.3,4)],1.46)
        k=130+53*x-25*z
        if x!=z:
            o.gesto([(x*PATA+j,y,z*(PATA+a/2*(s+(1-s)*y/BAJO)+.7)) for j,y in
                     [(6*x,k-55),(9,k+84),(4*x,k+152),(3*x,k+255)]],1.28,.36,z*Z)
        else:
            o.gesto([(x*(PATA+a/2*(s+(1-s)*y/BAJO)+.7),y,z*PATA+j) for j,y in
                     [(-10,k+101),(-7,k+193),(-8,k+241)]],1.39,.33,x*X)
    for i in range(4):
        l=Dibujo()
        z=-(PATA+a/2-r-b/2)
        l.caja((0,BAJO-f/2,z),(2*PATA-a+2,f,b),2,2.42,1.55)
        for puntos in [
            [(-162,641),(-94,645),(-40,634),(51,639),(94,635)],
            [(-78,632),(-27,626),(5,631)],
            [(-62,596),(-16,594),(50,600),(151,598)],
            [(-174,607),(-109,603),(-18,604),(81,594)]]:
            if (i==0 and puntos[0][0]==-78) or puntos[0][0]==[-162,-78,-62,-174][i]:
                l.gesto([(x,y,z-b/2-.63) for x,y in puntos],1.37,.33,-Z)
        o.juntar(l,angulo=i*90)
    for i in range(4):
        z=(i-1.5)*D/4
        def canto(p):
            if i==0:
                h=np.interp(p[...,0],[-160,-151,-140,-111,-97,-88,-75],[0,2,3,1,4,3,0])
                p[...,1]-=h*np.clip((-p[...,2]-54)/23,0,1)*np.clip((p[...,1]-7)/14,0,1)
            return p
        o.caja((0,H-t/2,z),(W,t,D/4-2),10,2.44,1.66,deformar=canto,div=26)
    for pts in [
        [(-262,-270),(-154,-262),(-109,-265),(-26,-258),(121,-265)],
        [(-211,-246),(-116,-238),(-52,-244),(33,-242)],
        [(-28,-219),(85,-224),(123,-216),(142,-214),(191,-220),(213,-222)],
        [(37,-113),(156,-109),(215,-117),(271,-120)],
        [(-257,-49),(-118,-60),(-62,-51),(-24,-52)],
        [(-216,47),(-137,61),(-84,64),(75,57)],
        [(167,88),(217,91),(251,87)],[(16,202),(58,204),(110,197),(221,204)],
        [(-271,277),(-152,271),(-109,280),(39,285)]]:
        o.gesto([(x,H+.65,z) for x,z in pts],Fino(1.31,.87),.38,Y)
    o.gesto([(103,721,-241),(141,721,-234),(158,721,-237),(139,721,-245),(107,721,-241)],1.33,.2,Y)
    for x in [-PATA,PATA]:
        for z in [-PATA,-76,76,PATA]:
            o.trazo(aro((x,H+.3,z),4.9),1.54,0,Y)
    for ini,fin in [(124,226),(243,311)]:
        o.trazo(aro([103,H+.5,82],42,'y',68,ini,fin),Fino(1.41,.82),.36,Y)
    return o
