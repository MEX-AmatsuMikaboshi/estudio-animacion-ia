"""Una tarde entre el riego y los aviones de papel."""
from taller import *
def avion(ala):
    o=Dibujo()
    o.material='madera'
    # La quilla y el extremo descansan. Las alas quedan levantadas.
    for s in [-1,1]:
        p=np.array([(0,0,-138),(s*6,55,132),(s*ala,72,119)])
        o.superficie([[(0,0,-138),(s*6,55,132)],[(0,0,-138),(s*1,0,137)]],2.3)
        o.superficie([p[:2],p[[0,2]]],2.18)
        o.trazo([p[0],p[1]],1.69,.04)
        o.trazo([p[0],p[2]*.49+p[1]*.51+Y],1.32,(.12,.23),Y)
    return o

def taza():
    # Loza de la misma casa, basada en la taza del comedor.
    o=Dibujo()
    o.material='cuenco'
    o.torno(0,0,[(0,30),(6,32),(17,39),(37,45),(77,50),(92,51),(96,49),
            (95,45),(73,45),(36,41),(12,29),(11,1)],2.27,[(5,1.37),(7,1.61)],82,suave=True)
    o.tubo(curva([(46,80,0),(69,83,0),(83,68,0),(76,41,0),(41,20,0)]),6.4,2.01,eje=Z)
    o.trazo(aro([0,70,0],50.2),1.28,0)
    return o

def tarea():
    o=Dibujo()
    o.juntar(taza(),(-191,0,221),172)
    cuaderno=Dibujo()
    cuaderno.caja((0,1.5,0),(341,3,235),4,2.31,0)
    for s in (-1,1):
        def curvar(p):
            x=p[...,0]
            p[...,1]+=8*(1-(x/84)**2)+1.5*s*x/84
            return p
        cuaderno.caja((s*83,9,0),(166,10,228),4,1.94,1.47,deformar=curvar,div=20)
        for i in range(3):
            q=np.array([(x,6+2*i,-114.4) for x in np.linspace(-80,80,40)])
            if i==1:
                cuaderno.trazo(curvar(q)+s*83*X,1.36,.17,-Z)
    for j in [-94,-73,-52,-31,32,53,74,95]:
        cuaderno.tubo(aro((0,19,j),10,'z',30,1,179),1.26,1.37,eje=Z)
    o.juntar(cuaderno,(-53,0,-128),-9)
    # Lápiz con goma, apoyado al lado del cuaderno.
    pieza(o,(-274,5,-158),[.15,0,1],[(0,.2),(6,1.3),(17,5),(166,5),(169,5),(176,5),(178,4),(187,4),(188,3)],1.67,[(2,1.2),(3,1.3),(5,1.25)],n=12)
    o.juntar(avion(91),(160,0,116),-37)
    return o

def rueda():
    o=Dibujo()
    o.material='metal'
    banda(o,[0,73,0],'z',61,12,2.62)
    banda(o,[0,73,0],'z',46,4.5,2.2)
    pieza(o,(0,73,-16),Z,[(0,15),(32,15)],2.08)
    for i in range(5):
        d=X@rot(Z,72*i+9)
        barra(o,73*Y+13*d,73*Y+44*d,11,12,3,1.65)
    return o

def patin():
    o=Dibujo()
    o.material='metal'
    o.juntar(rueda(),(351,0,0))
    o.caja((27,69,0),(491,32,112),11,2.62,1.59)
    o.caja((36,87,0),(437,5,89),12,1.9,0)
    for s in (-1,1):
        barra(o,[252,69,42*s],[366,73,28*s],26,12,4,2.01,1.21)
        pieza(o,[351,73,26*s],s*Z,[(0,11),(14,11),(16,9)],1.94,[(1,1.21)])
    # Guardabarros trasero y cuello articulado.
    a=aro((351,73,0),85,'z',67,53,180)
    o.superficie([a-31*Z,a+31*Z],2.16)
    for s in (-1,1):
        o.trazo(a+s*31*Z,1.93,0)
    barra(o,(-168,69,0),(-289,231,0),55,67,7,2.35,1.42)
    pieza(o,(-194,105,-41),Z,[(0,20),(5,26),(77,26),(82,20)],2.18)
    pieza(o,(-194,105,-47),Z,[(0,11),(89,11)],1.9,n=6)
    # La dirección y la rueda giran juntas.
    q=Dibujo()
    q.material='metal'
    q.juntar(rueda())
    for s in [-1,1]:
        barra(q,(0,64,s*23),(15,167,s*23),30,13,4,2.22,1.22)
        pieza(q,(0,73,19*s),s*Z,[(0,11),(15,12),(17,9)],2.02)
    q.caja((15,162,0),(39,25,62),7,2.24,1.28)
    v=unit(np.array([.182,1,0]))
    a=np.array([16,168,0])
    pieza(q,a,v,[(0,22),(15,22),(18,29),(142,29),(149,24),(159,23),
                  (167,18),(555,18),(558,24),(591,24),(595,14),(778,14)],2.52,[(1,1.5),(3,1.6),(7,1.5),(10,1.5)])
    q.caja(a+575*v+X*24,(39,23,30),6,2,1.5)
    c=a+771*v
    tubo(q,c-Z*204,c+Z*204,14,2.41)
    for s in [-1,1]:
        pieza(q,c+98*s*Z,s*Z,[(0,21),(7,24),(12,20),(109,20),(112,23),(123,22),(127,18)],2.52,[(2,1.59),(4,1.49)])
    o.juntar(q,(-348,0,0),-16)
    # Pata de cabra con apoyo a ras del piso.
    o.tubo(curva([(189,71,-40),(150,48,-73),(91,10,-117),(62,9,-125)]),5.9,2.07,eje=Y)
    o.caja((69,5,-123),(44,10,19),4,1.9,0)
    return o
