"""Ropero independiente. El frente mira a -Z. Cada hoja gira con su herraje."""
from carpinteria import estructura, cajon, boton, grano
from recamara import veta, gauss
from tinta import Dibujo, np, curva, aro, anillo, pi


def tablero(o,cx,base,alto,arco):
    # Paño elevado. La curva superior es más ancha que el filete del borde.
    def vuelta(d,prof):
        x,y=anillo(338-2*d,alto-2*d,19-.4*d,12,45).T
        h=base+alto*.5+y+arco*np.cos(x*pi/338)*np.clip((y+alto*.5)/alto,0,1)**3
        return np.c_[cx+x,h,-prof+0*x]
    borde=[vuelta(d,b) for d,b in [(0,27),(1,31),(6,34),(16,36),(21,41),(25,42)]]
    o.superficie(borde,2.05,True,True)
    for i,w in [(2,1.19),(5,1.52)]:
        o.trazo(np.vstack([borde[i],borde[i][0]]),w,0)


def puerta(k):
    o=Dibujo()
    c=-k*229
    o.caja((c,1090, -14),(455,1400,28),7,2.71,1.62)
    tablero(o,c,459,307,0)
    tablero(o,c,864,813,52)
    if k>0:
        grano(o,c+65,1482,-42.2,359,.76,True)
    else:
        veta(o,(c-67,994,-42.3),(0,1,0),(1,0,0),478,2.31,1.27)
        o.gesto([(c-97,1248,-42.3),(c-103,1407,-42.3),(c-97,1499,-42.3),(c-92,1566,-42.3)],1.28,.31)
    for y in (817,1718):
        for s in (-1,1):
            o.trazo([(c+s*225,y,-28.2),(c+s*170,y,-28.2)],1.38,(.03,.29))
    veta(o,(c-108,587 if k<0 else 682,-42.2),(1,0,0),(0,1,0),196,1.82,1.31)
    veta(o,(c-k*198,1021+k*60,-28.3),(0,1,0),(1,0,0),351,1.65)
    # Roseta de la perilla, con ojo para la llave debajo.
    x=-k*421
    boton(o,x,1005,-28,18)
    if k>0:
        o.trazo(aro((x,942,-28.2),(11,18),'z'),1.6,0)
        o.gesto([(x-2,937,-28.5),(x,949,-28.5),(x+2,937,-28.5)],2.74,.19)
        for j in (0,6,12):
            o.gesto([(x+8+j*.37,969-j,-28.5),(x+17,978-j,-28.5),(x+22+j,980-j,-28.5)],1.29,.4)
    for y in (552,1591):
        o.caja((-k*29,y,-30),(55,48,6),3,1.87,1.11)
        o.trazo(aro((-k*37,y,-33.2),4,'z'),1.43,0)
    return o


def percha(o,x,y,angulo,con_prenda):
    # El gancho abraza la barra. El cuerpo gira por el cuello del gancho.
    q=curva([(x,y-108,0),(x,y-67,0),(x,y-36,-27),(x,y+4,-21),
             (x,y+17,1),(x,y+7,21),(x,y-13,26)],70)
    o.tubo(q,3.45,1.68,14)
    a=Dibujo()
    q=curva([(-183,-185,0),(-204,-175,0),(-189,-154,0),(-94,-127,0),
             (0,-101,0),(94,-127,0),(189,-154,0),(204,-175,0),(183,-185,0)],100)
    a.tubo(q,10+3*gauss(q[:,0]/56),2.18,18,eje=(0,0,1))
    a.tubo(np.linspace((-190,-185,0),(190,-185,0),21),7,1.92,eje=(0,1,0))
    if con_prenda:
        rebozo(a)
    o.juntar(a,(x,y,0),angulo)


def rebozo(o):
    # Dos caídas de un solo paño doblado sobre el palo inferior. Fleco anudado.
    o.material='tela'
    def tela(u,t,k):
        u,t=np.broadcast_arrays(u,t)
        ondas=np.sin(5.7*u+.63*t)+.23*np.cos(11*u-1.6*t)
        x=108*u+t*(12*np.sin(t*4)+6*u-7*k)+4*u*np.sin(t*10)
        y=-185-t*(716+50*k+24*u+12*np.sin(u*4.5+k))+7*t*ondas
        z=k*(12+13*t+9*np.sin(t*2.1))+ondas*(1+5.1*t)+6*t*u
        return np.stack([x,y,z],axis=-1)
    u=np.linspace(-1,1,101)
    t=np.linspace(0,1,120)
    for k in (1,-1):
        o.superficie(tela(*np.meshgrid(u,t),k),2.67)
        for v,h,j in [(-.78,.02,.97),(-.64,.37,.96),(-.27,.01,.57),(.35,.05,.95),(.69,.33,.92)]:
            q=np.linspace(h,j,87)
            o.trazo(tela(v+.066*np.sin(q*4+v*2),q,k)+[0,0,3.3*k],1.52,.31)
        for h in (.852,.889,.962):
            o.trazo(tela(u,h,k)+[0,0,2.4*k],1.61 if h==.882 else 1.24,.05)
        for i,v in enumerate(np.linspace(-.96,.96,12)):
            q=tela(v,1,k)
            for dx in (-3,3) if k<0 else (0,):
                o.gesto([q+[dx,0,0],q+[0,-13,2],q+[dx,-33,3*k],
                         q+[dx*1.6+5*np.sin(i),-57+7*np.cos(i*2+dx),6*k]],1.2,(.03,.34))
    t=np.linspace(-pi/2,pi/2,26)[:,None]
    base=tela(u,0,1)
    o.superficie(base+[0,0,-12]+12*np.cos(t)[...,None]*[0,1,0]+12*np.sin(t)[...,None]*[0,0,1],2.32)
    o.material='madera'


def ropero(aperturas=(42,3),vestido=True):
    o=Dibujo()
    estructura(o,1032,554,1822)
    o.caja((0,255,-202),(917,218,66),3,1.65,0)
    cajon(o,0,247,-296,901,186,semilla=2)
    o.caja((0,365,0),(921,40,550),5,2.39,1.47)
    o.caja((0,1642,0),(923,29,528),4,2.28,1.39)
    o.caja((0,1800,0),(930,34,545),4,2.18,1.18)
    barra=Dibujo()
    barra.tubo(np.linspace((-490,1556,0),(490,1556,0),40),14,2.08,eje=(0,1,0))
    for k in (-1,1):
        barra.torno(0,0,[(456,19),(461,22),(472,22),(476,32),(481,32)],1.97,
                [(2,1.33)],transformar=lambda p:np.stack([k*p[...,1],1556+p[...,0],p[...,2]],axis=-1))
    for x,angulo in [(228,71),(320,84)]:
        percha(barra,x,1556,angulo,False)
    if vestido:
        percha(barra,-300,1556,-52,True)
    o.juntar(barra,(0,0,-65))
    for k,angulo in zip((-1,1),aperturas):
        # La puerta nace a la altura del borde del poste.
        eje=(k*459,0,-281)
        o.juntar(puerta(k),eje,-k*angulo)
        for y in (552,1591):
            o.torno(k*460,-289,[(y-39,6),(y-35,10),(y-30,6),(y+30,6),(y+35,10),(y+39,6)],2,
                    [(2,1.33),(3,1.33)],32)
        veta(o,(k*490,693,-277.4),(0,1,0),(1,0,0),403,1.74)
    return o
