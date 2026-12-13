"""Ayudas para armar piezas giradas en cualquier eje y telas que cuelgan. mm, Y arriba."""
from tinta import Dibujo, curva, np, pi
from blandos import gauss

def rx(a):
    t=np.radians(a)
    c,s=np.cos(t),np.sin(t)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])

def ry(a):
    t=np.radians(a)
    c,s=np.cos(t),np.sin(t)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])

def rz(a):
    t=np.radians(a)
    c,s=np.cos(t),np.sin(t)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])

def poner(o,sub,R=np.eye(3),pos=(0,0,0)):
    """Junta `sub` en `o` con la rotación R (matriz, columnas = vectores) y la posición."""
    R=np.asarray(R,float)
    pos=np.asarray(pos,float)
    o.materiales.extend(sub.materiales)   # 38
    for v,f,w in sub.formas:
        o.formas.append((v@R.T+pos,f,w))
    for v,w,p,n in sub.lineas:
        o.lineas.append((v@R.T+pos,w,p,None if n is None else n@R.T))

def rectangulo_redondo(w,h,r,n=8):
    """Contorno cerrado en el plano (x, y) con esquinas redondas."""
    pts=[]
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        a=(i+np.arange(n+1)/n)*pi*.5
        pts.append(np.c_[sx*(w/2-r)+r*np.cos(a),sy*(h/2-r)+r*np.sin(a)])
    p=np.vstack(pts)
    return np.vstack([p,p[:1]])

def reflejo(o,a,b,w=1.0,puntas=.3,pares=2,sep=(0,0,0)):
    """Reflejo recto y corto (metal, vidrio): una o dos rayas paralelas que no se tocan."""
    a,b,sep=np.asarray(a,float),np.asarray(b,float),np.asarray(sep,float)
    for k in range(pares):
        f=.62 if k else 1.
        m=(a+b)/2+sep*k
        d=(b-a)/2*f
        o.trazo(np.linspace(m-d,m+d,12),w*(.85 if k else 1),puntas)

def tela_colgada(o,camino,ancho,grueso,pliegues,amp,eje_ancho,peso=2.5,
                 hem=None,lineas=(),off=4.):
    """Tela que pasa sobre un apoyo y cuelga. `camino` (N,3) va de una orilla libre a la otra
    pasando por el apoyo; `caida(s)` 0..1 dice cuánto cuelga en cada tramo.
    `pliegues(w)` da la forma de los pliegues a lo ancho (w de -1 a 1)."""
    c=curva(camino,110)
    t=np.gradient(c,axis=0)
    t/=np.linalg.norm(t,axis=1,keepdims=True)
    e=np.asarray(eje_ancho,float)
    e/=np.linalg.norm(e)
    nor=np.cross(t,e)
    nor/=np.linalg.norm(nor,axis=1,keepdims=True)
    n=len(c)
    s=np.linspace(0,1,n)
    # Cuánto cuelga: lejos del apoyo (los dos extremos del camino).
    alto=c[:,1]
    caida=np.clip((alto.max()-alto)/max(1.,alto.max()-alto.min()),0,1)
    def punto(i,w,h,extra=0.):
        w=np.asarray(w,float)
        ci=caida[i]
        d=h*(grueso/2+extra)+amp*pliegues(w,s[i])*ci**1.1
        p=c[i]+nor[i]*d[...,None]+e*(w*ancho/2)[...,None]
        if hem is not None:
            p=p+np.array([0,1.,0])*hem(w,s[i])[...,None]*ci**3
        return p
    k=np.linspace(0,2*pi,48,endpoint=False)
    w=np.clip(np.cos(k)*1.06,-1,1)
    h=np.sin(k)
    pts=np.array([punto(i,w,h) for i in range(n)])
    o.superficie(pts,peso,True,False)
    for (w0,s0,s1,lado,peso_l,puntas) in lineas:
        i0,i1=int(s0*(n-1)),int(s1*(n-1))
        idx=np.arange(min(i0,i1),max(i0,i1)+1)
        q=np.array([punto(i,w0,lado,off) for i in idx])
        if i0>i1:
            q=q[::-1]
        o.trazo(q,peso_l,puntas)
    return punto,caida


# --- Encargo 38: veta y nudo, como los de Astra (prueba_astra_recamara/recamara.py y
# carpinteria.py). Una o dos marcas cortas por tabla, nunca iguales en dos tablas.

def veta(o,origen,eje,lateral,largo,alto=1.,peso=1.15):
    def hacer(pts,w):
        v=curva(pts)
        o.trazo(np.asarray(origen)+v[:,0,None]*largo*np.array(eje)+v[:,1,None]*alto*np.array(lateral),w,.38)
    hacer([(0,0),(.34,1),(.59,4),(.75,3.1),(1,2.7)],peso)
    hacer([(.19,-2),(.31,-2.1),(.59,.3),(.75,.4)],peso*.91)

def nudo(o,centro,eje,lateral,largo,ancho=1.,peso=1.2):
    """Nudo de la madera: la fibra se desvía alrededor de un ojo chico."""
    c,e,l=np.asarray(centro,float),np.asarray(eje,float),np.asarray(lateral,float)
    for a,b,dd,w in [(-.48,.43,10,1.),(-.22,.35,-10,.86),(-.34,.16,17,.74)]:
        q=largo*np.linspace(a,b,60)
        r=ancho*(2.6*np.sin(q/51)+dd*(.43+.84*gauss(q/(largo*.107))))
        o.trazo(c+q[:,None]*e+r[:,None]*l,w*peso,.33)
    for ini,fin,r in [(-.8,4.7,1),(2,6,.54)]:
        t=np.linspace(ini,fin,50)
        o.trazo(c+(largo*.061*np.cos(t)*r)[:,None]*e+(ancho*r*(6*np.sin(t)+2.1*np.cos(t)))[:,None]*l,1.05*peso,.23)

def puerta_tablero(p,ancho,alto,grueso=18,marco=58,semilla=0):
    """Puerta de marco y tablero, centrada en (0, 0), cara de enfrente en z = -grueso/2.
    Largueros a todo lo alto; peinazos entre ellos; el tablero queda 7 mm hundido."""
    g=grueso
    for s in (-1,1):
        p.caja((s*(ancho/2-marco/2),0,0),(marco,alto,g),3,2.5,0,bisel=2.5)
    for s in (-1,1):
        p.caja((0,s*(alto/2-marco/2),0),(ancho-2*marco,marco,g),3,2.35,0,bisel=2.5)
    # Tablero: un poco más chico que el hueco, 7 mm atrás de la cara del marco.
    tw,th=ancho-2*marco+2,alto-2*marco+2
    p.caja((0,0,3),(tw,th,g-6),4,2.0,0,bisel=3)
    # Canto rebajado del tablero: una línea fina por dentro, que no cierra en una esquina.
    q=rectangulo_redondo(tw-34,th-34,10,6)
    k=len(q)
    corte=(semilla*7)%4
    q=np.roll(q[:-1],-corte*(k//4),axis=0)[: k-1-3]
    p.trazo(np.c_[q[:,0],q[:,1],np.full(len(q),-6.4)],1.0,(.08,.08))
    # Veta: una en el tablero (alterna de lado) y otra en un larguero; un nudo sólo en una.
    lado=1 if semilla%2 else -1
    veta(p,(lado*tw*.18-tw*.2,th*(.12 if semilla%3 else -.2),-6.3),(1,0,0),(0,1,0),tw*.42,1.2,1.1)
    veta(p,(-lado*(ancho/2-marco/2)+4,-alto*.36,-g/2-.3),(0,1,0),(1,0,0),alto*.24,1.,1.05)
    if semilla==2:
        nudo(p,(tw*.12,-th*.22,-6.3),(0,1,0),(1,0,0),th*.4,.8,1.0)
