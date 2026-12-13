"""Caja de lámina. La charola sale completa, los broches ya están sueltos."""
from taller import *
VISTAS=[(10,29),(-44,24),(19,61)]
PAPEL=dict(tam=(1960,1760),lado=1720,grosor=1.14)
def casco(o,w,h,d,ancho,radio):
    # Cubeta abierta, no hay una cara tapando la boca.
    def cara(y,a):
        q=anillo(w-a*2,d-a*2,max(2,radio-a),12,3)
        return np.c_[q[:,0],y+q[:,0]*0,q[:,1]]
    gr=np.array([cara(y,a) for y,a in [(0,6),(1,2),(4,0),(h-4,0),(h-3,-1),
                                       (h,-1),(h+1,1),(h+1,ancho),(h-2,ancho),(ancho,ancho)]])
    o.superficie(gr,2.72,True,True)
    for i,t in [(3,1.36),(7,1.79),(9,1.53)]:
        o.trazo(cerrado(gr[i]),t,0)

def llave():
    o=Dibujo()
    o.material='metal'
    contorno=[(-127,-16),(-118,-21),(-106,-21),(-103,-17),(-94,-10),(-78,-8),
              (63,-8),(79,-13),(87,-21),(100,-26),(117,-25),(126,-19),
              (108,-16),(104,-3),(110,9),(130,7),(119,20),(110,23),(95,22),(80,14),
              (63,9),(-72,8),(-89,13),(-103,20),(-117,18),(-126,10),(-107,9),(-102,0),(-107,-9),(-129,-9)]
    p=np.array(contorno,dtype=float)
    # Matar la punta solo junto al cambio de dirección, conservando las caras planas.
    contorno=np.stack([p+.12*(np.roll(p,1,0)-p),p,p+.12*(np.roll(p,-1,0)-p)],axis=1)
    contorno[:,1]=(contorno[:,0]+2*contorno[:,1]+contorno[:,2])/4
    contorno=contorno.reshape(-1,2)
    perfil(o,(0,5,0),'y',contorno,10,2.47,1.33)
    for y in (-.5,10.5):
        q=anillo(144,8,3.8)
        o.trazo(cerrado(np.c_[q[:,0],q[:,0]*0+y,q[:,1]]),1.37,0,Y*np.sign(y))
    return o

def desarmador():
    o=Dibujo()
    o.material='metal'
    pieza(o,(0,14,0),X,[(-116,3.4),(-13,3.4),(-7,5)],2.17)
    perfil(o,(0,14,0),'y',[(-132,-4),(-124,-4),(-115,-2.5),(-115,2.5),(-124,4),(-132,4)],2.4,1.88,0)
    o.material='madera'
    pieza(o,(0,14,0),X,[(-12,7),(-10,12),(-7,14),(-3,14),(3,10),(13,10),(28,14),
                    (72,14),(84,13),(90,9),(91,4)],2.43,[(2,1.4),(4,1.21),(8,1.4)])
    for t in (0,.84,1.57,2.38,3.14):
        n=np.cos(t)*Z+np.sin(t)*Y
        o.gesto([(x,14,0)+n*r for x,r in [(19,12.5),(36,14.7),(61,14.7),(80,14)]],1.45,.2,n)
    return o

def pinzas():
    o=Dibujo()
    o.material='metal'
    for k in [-1,1]:
        # Una mandíbula se vuelve al mango opuesto a través del eje.
        p=np.array([(-61,2),(-60,10),(-35,14),(-12,16),(2,15),(40,-10),(38,-23),
                    (0,-14),(-17,0),(-24,6),(-31,5),(-35,1)])*[1,k]
        perfil(o,(0,12+3.5*k,0),'y',p,7,2.36,1.38)
        o.material='madera'
        o.tubo(curva([[31,12,-13*k],[40,12,-19*k],[70,12,-26*k],[109,12,-29*k],[137,12,-35*k]]),
              np.interp(np.linspace(0,1,72),[0,.04,.12,.25,.8,.97,1],[9,13,12,10,11,9,5]),
              2.45,28,Y,[(8,1.42)])
        o.material='metal'
        for j in (-49,-44,-39):
            o.trazo([(j,15.9+3.5*k,k*3),(j+1,15.9+3.5*k,k*7.3)],1.06,.18,Y)
    pieza(o,(0,0,0),Y,[(4,10),(20,10),(21,8)],2.14,[(1,1.32)])
    return o

def modelo():
    o=Dibujo()
    o.material='metal'
    casco(o,485,115,236,4,12)
    for k in (-1,1):
        o.trazo([(234*k,6,-115.5),(234*k,111,-115.5)],1.53,.09,k*X-Z)
    # Bandeja encajada en la boca.
    t=Dibujo()
    t.material="metal"
    casco(t,469,18,218,3,9)
    o.juntar(t,(0,95,0))
    o.juntar(llave(),(-71,98,56),1)
    o.juntar(pinzas(),(-154,99,-49),-4)
    o.juntar(desarmador(),(126,98,-49),10)
    # Una cinta de aislar empezada, con la punta levantada.
    c=np.array([152,98,45])
    o.material='madera'
    theta=np.linspace(0,2*pi,124)
    def radio(r,y):
        return c+np.c_[r*np.cos(theta),y+0*theta,r*np.sin(theta)]
    o.superficie([radio(r,y) for r,y in [(17,0),(35,0),(35,21),(17,21),(17,0)]],2.47)
    for r in [17,21,35]:
        o.trazo(radio(r,21.25),1.51,0,Y)
    p=curva([[152,98,10],[168,98,8],[182,98,3],[195,98,4]])
    o.superficie([p,p+Y*21],2.11)
    o.trazo([p[0]-.5*Z,p[0]+21*Y-.5*Z],1.48,0)
    o.material='metal'
    # Dos bisagras con su pasador longitudinal.
    for x in [-147,147]:
        pieza(o,(x,117,119),X,[(-49,5),(49,5)],2.11,[(0,1.24)])
        for k in [-1,1]:
            o.trazo(aro((x+18*k,117,119),5.55,'x'),1.37,0)
    tapa=Dibujo()
    tapa.material='metal'
    casco(tapa,485,49,236,4,12)
    for x in (-101,101):
        q=anillo(173,144,13,10)
        tapa.trazo(cerrado(np.c_[q[:,0]+x,5+q[:,0]*0,q[:,1]]),1.66,0,Y)
    # Asa al reverso, con sus dos anclajes.
    for x in [-68,68]:
        tapa.caja((x,-4,0),(30,10,29),5,2.37,0)
        for k in (-1,1):
            pieza(tapa,(x+k*9,4,0),Y,[(0,3),(2,3)],1.78)
    asa=curva([[-68,1,0],[-68,-29,0],[-60,-47,0],[-41,-49,0],[41,-49,0],[60,-47,0],[68,-29,0],[68,1,0]])
    tapa.tubo(asa,7,2.51,20,Z)
    pieza(tapa,[0,-50,0],X,[(-48,8),(-45,11),(45,11),(48,8)],2.21)
    for x in [-152,152]:
        tapa.caja((x,37,120),(45,17,6),2,2.1,1.15)
        tapa.caja((x,31,124),(47,6,7),2,2,0)
    m=rot(X,-70)
    o.juntar(mover(tapa,m,np.array([0,117,119])-[0,50,-118]@m))
    for x in [-152,152]:
        o.caja((x,86,-120),(40,51,6),3,2.4,1.36)
        for k in (-1,1):
            pieza(o,(x+12*k,101,-123),-Z,[(0,3),(2,3)],1.5)
        pieza(o,(x,85,-127),X,[(-24,5),(24,5)],2.04)
        o.caja((x,62,-130),(30,44,6),4,2.19,1.26,deformar=lambda p:p+p[...,1,None]*Z*.21)
        u=curva([[-20,77,-128],[-21,53,-135],[-18,33,-140],[-9,31,-141],
                [9,31,-141],[18,33,-140],[21,53,-135],[20,77,-128]])
        o.tubo(u+[x,0,0],2.3,1.98,14,Z)
    for a,b,c in [(-208,32,28),(83,12,26),(86,8,16)]:
        o.gesto([(a,9 if a>0 else b,-119),(a+c*.4,b+1,-119),(a+c,b+3,-119)],1.67,.4,-Z)
    return o
