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
