"""Albañilería y objetos pequeños del baño. Todos los trazos están en el cuarto."""
from oficio import Dibujo, aro, pi, giro, curva, np, pieza, tubo

def flor(o,x,y,j):
    a=np.linspace(0,2*pi,91)
    r=19+7*np.cos(5*a+.2*j)+1.7*np.sin(3*a+j)
    o.trazo(np.c_[x+r*np.cos(a),y+r*np.sin(a),-.8+0*a],1.33,0)
    o.trazo(aro((x,y,-.8),6,'z'),1.16,0)
    for k in (-1,1):
        o.gesto([(x+32*k,y,-.8),(x+55*k,y+8*k,-.8),(x+79*k,y-1,-.8)],1.34,.24)
        o.gesto([(x+43*k,y+5*k,-.8),(x+56*k,y+17*k,-.8),(x+70*k,y+5*k,-.8)],1.14,.26)

def pared(ancho,alto=2800,mojada=False,semilla=0):
    o=Dibujo()
    o.material='muro'
    o.superficie([[(0,0,0),(ancho,0,0)],[(0,alto,0),(ancho,alto,0)]],1.79)
    techo=2280 if mojada else 1105
    rng=np.random.default_rng(semilla)
    def junta(a,h,b,g,w=1.04,p=(.18,.19)):
        o.trazo([(a,h,-.6),((a+b)/2,(h+g)/2+rng.uniform(-1.1,1.1),-.6),(b,g,-.6)],w,p)
    # Un mismo hilo de nivel entre los rincones. Las juntas no se entintan completas.
    for i,y in enumerate([183,414,644,874,1105,1339,1574,1810,2046,2280]):
        if y>techo: break
        if y==874 and not mojada and ancho==1890:
            junta(0,y,153,y,p=(.02,.41))
            junta(936,y,ancho,y,p=(.26,.04))
        elif y==techo:
            junta(0,y,ancho,y,1.81,0)
            junta(0,y+13,ancho,y+13,1.38,.015)
        elif mojada and y in (414,1105,1810):
            junta(0,y,ancho*.26,y+.5,p=(.04,.32))
            junta(ancho*.55,y+1.,ancho,y,p=(.38,.01))
        elif i%3==0:
            junta(0,y,ancho*.41,y+1,p=(0,.3))
            junta(ancho*.63,y-.6,ancho,y,p=(.34,0))
        else:
            junta(0,y,ancho,y+rng.uniform(-2,2),.98,(.01,.04))
    if not mojada:
        junta(0,1025,ancho,1025,1.36,.02)
    for j,x in enumerate(np.arange(205,ancho-50,232)):
        x=x+rng.uniform(-2,2)
        top=techo if mojada else 1025
        if not mojada and ancho==1890 and j in [1,2]:
            junta(x,0,x+2,675)
        elif mojada and j==1:
            junta(x,0,x+1,715)
            junta(x,1146,x-1,1630,p=(.25,.35))
        elif j%3==1:
            junta(x,0,x+1,top*.44)
            junta(x,top*.64,x-1,top)
        else:
            junta(x,0 if j%3==0 else 230,x+1.8,top,.97,(.02,.09))
        if not mojada and j%2==0:
            flor(o,x,1066,j)
    return o

def azulejos_regadera(o):
    o.juntar(pared(1110,2300,True,41))
    o.juntar(pared(1120,2300,True,42),(1110,0,0),90)

def suelo(o):
    o.material='muro'
    o.superficie([[(-1500,0,0),(1500,0,0)],[(-1500,0,-1950),(1500,0,-1950)]],1.67)
    for i,x in enumerate([-1346,-958,-572,-178,213,602,989,1378]):
        z=[-1950,-1326,-1180,-1950,-795,-1950,-1950,-1950][i]
        o.trazo([(x,.5,0),(x+2,.5,z*.52),(x+1+i%4,.5,z)],1.16,(.08,.23))
        if i==4:
            o.trazo([(x+3,.5,-1135),(x+5,.5,-1948)],1.17,(.37,.02))
    for z,fin,ini in [(-287,164,350),(-676,-486,190),(-1068,-320,123),(-1461,-710,240),(-1851,-280,-60)]:
        for a,b,j in [(-1500,fin,0),(ini,1500,1)]:
            o.trazo([(a,.5,z+j),(b,.5,z-1.9)],1.15,(.02,.3) if not j else (.33,0))

def tapete():
    o=Dibujo()
    o.material='tela'
    def lienzo(x,z):
        x,z=np.broadcast_arrays(x,z)
        q=np.exp(-((x-310)/70)**2-((z+185)/80)**2)
        return np.stack([x+2.7*np.sin(z/59)+2*np.cos(x/90)-21*q,
                         9+.88*np.cos(x/60)+19*q,z+4*np.cos(x/85)+17*q],axis=-1)
    m=lienzo(np.linspace(-334,334,112),np.linspace(-195,195,69)[:,None])
    o.superficie(m,2.72)
    for p in (m[0],m[-1],m[:,0],m[:,-1]):
        base=p.copy()
        base[:,1]=0
        o.superficie([p,base],1.8)
        o.trazo(base,1.83,.012)
    for k in [-1,1]:
        for z in [134,172]:
            o.trazo(lienzo(np.linspace(-330,330,123),z*k)+[0,1,0],1.46,.023)
        for x in np.arange(-279,286,70):
            o.trazo(lienzo(x+np.array([-25,0,25,0,-25]),k*np.array([153,141,153,165,153]))+[0,1,0],1.12,0)
    return o

def papel():
    o=Dibujo()
    o.material='metal'
    for k in [-1,1]:
        pieza(o,(k*77,0,0),(0,0,-1),[(0,25),(6,25),(11,17),(67,10),(84,13),(93,5)],2.26,[(2,1.21)])
    tubo(o,(-78,0,-79),(78,0,-79),9)
    o.material='hoja'
    pieza(o,(-56,0,-79),(1,0,0),[(0,18),(0,55),(111,55),(111,18)],2.5,[(0,1.56),(3,1.65)],80)
    u=np.linspace(-56,55,46)
    v=np.linspace(0,1,50)[:,None]
    x,t=np.broadcast_arrays(u,v)
    p=np.stack([x,t*(-108+9*np.sin(x/29)+3*np.sin(x/3)),-134-19*t**2-4*np.sin(5*t)*t+3*t*np.sin(x/21)],axis=-1)
    o.superficie(p,2.37)
    o.trazo(p[-1],1.72,.05)
    o.trazo(p[0],1.36,.11)
    return o

def maceta():
    # Un esqueje en una maceta de barro, como la del otro cuarto.
    o=Dibujo()
    o.material='barro'
    o.torno(0,0,[(0,39),(7,42),(83,58),(85,64),(103,64),(106,61),(106,53),(89,51)],2.38,[(3,1.59),(6,1.3)])
    o.trazo(aro((0,44,0),50),1.23,0)
    o.material='hoja'
    for i,(x,y,z) in enumerate([(-163,96,-37),(40,254,14),(113,177,-19),(-97,221,13),(143,54,-59),(-32,119,-104),(85,113,-100)]):
        t=np.linspace(0,1,52)[:,None]
        eje=(.04+.96*t**1.5)*[x,0,z]+(93+t*(y-93)+np.sin(t*pi)*(112-y*.24))*[0,1,0]
        r=np.sin(pi*t)**.9*(18+4*(i%3))
        ancho=[.74 if abs(x)<65 else .18,.55 if abs(x)>65 else .2,.62]
        o.superficie([eje-r*ancho,eje+r*[0,.15,-.18],eje+r*ancho],2.42)
        if i in (0,2,4,5):
            o.trazo((eje+r*[0,.15,-.18])[6:43]+[0,1,-1],1.25,.34)
    return o

def ventana(o):
    o.material='madera'
    o.caja((-93,1421,-82),(816,36,164),5,2.77,1.32)
    o.material='metal'
    for x in (-463,277):
        o.caja((x,1725,-20),(34,572,40),3,2.52,1.34)
    for y in (1457,1994):
        o.caja((-93,y,-20),(708,34,40),3,2.37,1.26)
    for i,x in enumerate((-269,83)):
        z=-43+17*i
        for xx in (x-168,x+168):
            o.caja((xx,1725,z),(20,501,18),2,2.14,0)
        for y in (1485,1966):
            o.caja((x,y,z),(320,20,18),2,1.99,0)
        for j in [0,37]:
            o.trazo([(x-102+j,1711,-4),(x-29+j*.4,1828-41*j/37,-4)],1.41,.33)
    o.caja((-100,1690,-64),(20,111,24),6,2.22,0)
    o.juntar(maceta(),(-311,1439,-96),-8)
