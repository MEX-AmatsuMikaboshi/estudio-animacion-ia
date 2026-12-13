"""Librero chico de pino: dos costados, cuatro entrepaños, zoclo y respaldo. mm, Y arriba,
frente hacia -Z, centro en x=0, z=0.

Encima, un bote de lata con colores. Adentro, libros de alturas
distintas: unos parados, uno recargado porque falta el de al lado (el de texto, que está en
el escritorio), dos acostados, y una caja de cartón con crayolas sin tapa.
"""
from tinta import Dibujo, curva, aro, np, pi
from blandos import gauss
from piezas import poner, rx, ry, rz, veta, nudo

W,H,D=720,880,300
T=20                        # grueso de las tablas
NIVELES=(70,330,600,H-T/2)  # centros de los entrepaños (el último es la tapa)

def armazon(o):
    # (Pasada 2: los costados llegaban hasta arriba y atravesaban la tapa: salían dos barras
    # negras. Ahora la tapa se apoya encima de ellos.)
    for s in (-1,1):
        o.caja((s*(W/2-T/2),(H-T)/2,0),(T,H-T,D),3,2.6,1.25,vertical=False)
    veta(o,(-W/2-.3,H*.55,-60),(0,1,0),(0,0,1),260,1.2,1.05)
    nudo(o,(W/2+.3,H*.3,40),(0,1,0),(0,0,1),200,.9,1.0)
    for k,y in enumerate(NIVELES):
        ancho=W-2*T if k<3 else W+16
        fondo=D-14 if k<3 else D+14
        o.caja((0,y,-4 if k==3 else 3),(ancho,T,fondo),3,2.5,1.15 if k==3 else 1.05,
               vertical=False,bisel=3 if k==3 else None)
    o.caja((0,30,-D/2+30),(W-2*T,60,T),3,2.45,1.1,vertical=False)   # zoclo
    o.caja((0,H/2,D/2-5),(W-2*T,H-40,8),2,2.0,0)                    # respaldo
    veta(o,(-200,NIVELES[3]+T/2+.3,-60),(1,0,0),(0,0,1),240,1.2,1.05)
    # Tornillos de los entrepaños, con su tapón, por fuera de los costados.
    for s in (-1,1):
        for y in NIVELES[1:3]:
            for z in (-D/2+40,D/2-40):
                o.trazo(aro((s*(W/2+.4),y,z),5,'x',20),1.1,0)

def libro(o,x,y,z,ancho,alto,fondo,ang=0,acostado=False,marca=0):
    """Libro: pastas, lomo redondeado y el bloque de hojas un poco metido."""
    a=Dibujo()
    a.caja((0,alto/2,0),(ancho-3,alto-4,fondo-6),1.5,1.9,0,bisel=1)       # hojas
    for s in (-1,1):
        a.caja((s*(ancho/2-1.2),alto/2,0),(2.4,alto,fondo),1,2.2,0,bisel=.8)  # pastas
    a.caja((0,alto/2,-fondo/2+2),(ancho+2,alto,5),2.5,2.3,0,bisel=2)     # lomo
    # Dos rayas en el lomo (franjas impresas, sin letras).
    for k,h in enumerate((.18+.05*marca,.8-.04*marca)):
        a.trazo([(-ancho/2-.5,alto*h,-fondo/2-.8),(ancho/2+.5,alto*h,-fondo/2-.8)],.9,0)
    R=rz(ang) if not acostado else rz(90)
    poner(o,a,ry(0)@R,(x,y,z))

def libros(o):
    y1=NIVELES[0]+T/2
    y2=NIVELES[1]+T/2
    y3=NIVELES[2]+T/2
    # Abajo: libros grandes parados y dos acostados.
    x=-W/2+T+4
    for k,(an,al) in enumerate(((28,240),(22,232),(34,250),(26,226),(30,238))):
        libro(o,x+an/2,y1,-4,an,al,210,marca=k%3)
        x+=an+1
    for k,(an,al,fo) in enumerate(((34,246,190),(28,236,180))):
        a=Dibujo()
        libro(a,0,0,0,an,al,fo,marca=k)
        poner(o,a,rz(90)@rx(0),(W/2-T-al/2-6,y1+an/2+k*an,-10+k*6))
    # En medio: libros chicos; uno recargado porque falta el de al lado.
    x=-W/2+T+4
    for k,(an,al) in enumerate(((18,190),(22,205),(16,180),(20,196))):
        libro(o,x+an/2,y2,0,an,al,160,marca=k)
        x+=an+1
    libro(o,x+40,y2,0,20,200,160,ang=-22,marca=2)
    # Caja de crayolas sin tapa: cartón y las puntas.
    xc=W/2-T-80
    o.material="papel"
    o.caja((xc,y2+22,-20),(110,44,80),2,2.1,1.0,bisel=1)
    o.material="madera"
    for k in range(6):
        xx=xc-42+k*16.5
        o.torno(xx,-20,[(y2+44,5),(y2+58,5),(y2+64,2.5),(y2+66,0)],1.7,n=48)
    # Arriba (entrepaño de en medio de arriba): libros de cuentos, acostados en pila.
    for k,(an,al,fo,dx) in enumerate(((16,250,200,0),(12,236,190,-8),(18,228,186,6))):
        a=Dibujo()
        libro(a,0,0,0,an,al,fo,marca=k)
        poner(o,a,rz(90),(-70+dx,y3+an/2+sum((16,12,18)[:k]),-5))

def bote(o,x,z,y):
    """Bote de lata con colores."""
    o.material="metal"
    o.torno(x,z,[(y,34),(y+3,36),(y+96,36),(y+100,34),(y+100,0)],2.3,n=96)
    o.material="madera"
    o.trazo(aro((x,y+10,z),36.6,'y',96),1.0,0)
    o.trazo(aro((x,y+88,z),36.6,'y',96),1.0,0)
    for k,(dx,dz,ax,az,l) in enumerate(((-12,-6,-.15,.1,150),(8,-10,.18,-.05,140),(0,10,.05,.2,160),(14,8,.25,.15,135))):
        base=np.array([x+dx,y+20,z+dz])
        tip=base+np.array([ax*l,l,az*l])
        o.tubo(np.linspace(base,tip,10),3.6,1.7,6,eje=(1,0,0))
        o.torno(0,0,[(0,3.6),(10,1.2),(12,0)],1.6,n=24,
                transformar=lambda m,tip=tip,d=(tip-base)/np.linalg.norm(tip-base): tip+m[...,1,None]*d+m[...,0,None]*np.array([1,0,0])+m[...,2,None]*np.cross(d,[1,0,0]))

def repisa(v=3):
    o=Dibujo()
    armazon(o)
    if v>1:
        libros(o)
        bote(o,W/2-110,20,H)
        # (Revisión final: el trompo estaba aquí arriba y en el cuarto era una manchita que no
        # se entendía; ahora está en el piso, en cuarto_hijo.py.)
    return o
