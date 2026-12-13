"""Juguetes del cuarto del hijo: balón de futbol, camioneta de lámina y trompo. mm, Y arriba.
Sin personajes ni marcas.

- Balón número 4, de unos 20 cm [SIN VERIFICAR: medida de uso común]: sus costuras siguen el
  icosaedro truncado (12 pentágonos y 20 hexágonos), calculado aquí. Sin rellenos ni sombras.
- Camioneta de lámina pintada, de 18 cm: cofre, cabina con ventanas, caja atrás y cuatro
  ruedas con tapón. Una rueda chueca de tanto rodar.
- Trompo de madera con punta de metal y su cordón enrollado a medias.
"""
from itertools import combinations
from tinta import Dibujo, curva, aro, np, pi
from blandos import gauss
from piezas import poner, rx, ry, rz, veta

# --- Balón ---------------------------------------------------------------------------

def icosaedro():
    f=(1+5**.5)/2
    v=[]
    for a in (-1,1):
        for b in (-f,f):
            v+= [(0,a,b),(a,b,0),(b,0,a)]
    v=np.array(v,float)
    v/=np.linalg.norm(v,axis=1,keepdims=True)
    d=np.linalg.norm(v[:,None]-v[None],axis=-1)
    m=d[d>1e-6].min()
    aristas=[(i,j) for i,j in combinations(range(12),2) if abs(d[i,j]-m)<1e-6]
    return v,aristas

def costuras():
    """Aristas del icosaedro truncado sobre la esfera unitaria: 90 arcos."""
    v,ar=icosaedro()
    vec={i:[] for i in range(12)}
    for i,j in ar:
        vec[i].append(j)
        vec[j].append(i)
    def punto(i,j):
        p=v[i]*2/3+v[j]/3
        return p/np.linalg.norm(p)
    arcos=[]
    # Pentágonos: alrededor de cada vértice, unir vecinos que también son vecinos entre sí.
    for i in range(12):
        for a,b in combinations(vec[i],2):
            if b in vec[a]:
                arcos.append((punto(i,a),punto(i,b)))
    # Hexágono con hexágono: sobre cada arista del icosaedro.
    for i,j in ar:
        arcos.append((punto(i,j),punto(j,i)))
    return arcos

def balon(v=3,r=102):
    o=Dibujo()
    o.material="plastico"
    o.torno(0,0,[(r-r*np.cos(t),r*np.sin(t)) for t in np.linspace(0,pi,61)],2.5,n=120)
    o.material="madera"
    R=rz(17)@rx(31)@ry(9)
    for a,b in costuras():
        t=np.linspace(0,1,14)[:,None]
        q=a*(1-t)+b*t
        q/=np.linalg.norm(q,axis=1,keepdims=True)
        q=q@R.T*(r+.7)+[0,r,0]
        o.trazo(q,1.15,(.02,.02))
    return o

# --- Camioneta -----------------------------------------------------------------------

def camioneta(v=3):
    """Camioneta de lámina de 18 cm, frente hacia -X."""
    o=Dibujo()
    o.material="metal"
    yb=22
    # Chasis y caja de atrás (con sus paredes).
    o.caja((10,yb+14,0),(176,20,78),4,2.4,1.1,bisel=2.5)
    # (Pasada 2: las paredes de la caja empezaban junto al cofre y tapaban la cabina.)
    for z in (-36,36):
        o.caja((57,yb+36,z),(80,26,4),1.5,2.2,0,bisel=1)
    o.caja((97,yb+36,0),(4,26,76),1.5,2.2,0,bisel=1)
    # Cofre y cabina con techo redondeado.
    o.caja((-58,yb+34,0),(52,20,74),8,2.4,1.1,bisel=6)
    o.caja((-10,yb+52,0),(50,56,74),9,2.5,1.2,bisel=7)
    # Ventanas: contornos redondeados en las puertas y el parabrisas.
    for z in (-37.6,37.6):
        s=np.sign(z)
        q=np.array([(-30,yb+46,z),(-30,yb+72,z),(8,yb+72,z),(14,yb+60,z),(14,yb+46,z),(-30,yb+46,z)])
        o.trazo(curva(q,40),1.1,0)
    q=np.array([(-35.6,yb+48,-26),(-35.6,yb+72,-26),(-35.6,yb+72,26),(-35.6,yb+48,26),(-35.6,yb+48,-26)])
    o.trazo(q,1.1,0)
    # Faros y defensa.
    for z in (-24,24):
        o.trazo(aro((-84.6,yb+36,z),5,'x',20),1.1,0)
    o.caja((-86,yb+18,0),(6,8,80),2,2.2,0,bisel=1.5)
    # Ruedas: dona de hule y tapón; la de atrás a la derecha, chueca.
    for k,(x,z) in enumerate(((-52,-42),(-52,42),(62,-42),(62,42))):
        w=Dibujo()
        w.torno(0,0,[(-9,14),(-8,19),(-4,22),(4,22),(8,19),(9,14),(9,0)],2.3,n=96)
        w.torno(0,0,[(9,9),(11,8),(12,0)],1.8,n=48)
        R=rx(90*np.sign(z))@(rz(7) if k==3 else np.eye(3))
        poner(o,w,R,(x,yb,z))
    o.material="madera"
    return o

# --- Trompo --------------------------------------------------------------------------

def trompo(v=3,acostado=True):
    """Trompo de madera de 10 cm con punta de metal y el cordón suelto.
    (Revisión final: en el cuarto, con el cordón enrollado en cinco vueltas, era una manchita;
    ahora lleva una sola vuelta y la cola suelta, y es un trompo grande.)"""
    o=Dibujo()
    k=1.28
    perfil=[(y*k,r*k) for y,r in ((0,0),(4,2.2),(10,2.4),(14,7),(24,17),(36,26),(48,31),(56,32),(62,29),(66,18),(68,8),(72,6),(76,5),(78,0))]
    o.torno(0,0,perfil[2:],2.4,suave=True,n=120)
    o.material="metal"
    o.torno(0,0,[(0,0),(1.3,2),(7.7,2.8),(12.8,3.1),(18.6,3.1)],1.9,n=48)
    o.material="madera"
    # Rayas pintadas (dos anillos) y el cordón: unas vueltas en espiral y una cola suelta.
    for y in (46*k,54*k):
        r=np.interp(y,*np.array(perfil).T)+.6
        o.trazo(aro((0,y,0),r,'y',96),1.1,0)
    t=np.linspace(0,1.8*pi,90)
    y=30*k+t*4/pi
    r=np.interp(y,*np.array(perfil).T)+2.4
    esp=np.c_[r*np.cos(t),y,r*np.sin(t)]
    o.tubo(esp,2,1.7,8,eje=(0,1,0))
    cola=curva([esp[-1],esp[-1]+[20,6,-14],esp[-1]+[60,4,-40],esp[-1]+[110,-14,-36],esp[-1]+[150,-28,-4]],60)
    o.tubo(cola,2,1.7,8,eje=(0,1,0))
    return o
