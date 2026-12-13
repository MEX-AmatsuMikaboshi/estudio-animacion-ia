"""Mochila corregida (encargo 45). Copia de `prueba_claude_cuarto/mochila.py` (encargo 38);
lo que cambia está marcado con «45». Medidas, cuerpo, bolsas, cierre y etiqueta, iguales.

Fallas que se arreglan (revisión del director y PRUEBA_VUELTA.md):
1. Los tres pliegues de arriba hacían una carita (dos cejas y una boca). Ahora nacen de una
   causa: el cuaderno sostiene la tapa del lado derecho y el lado izquierdo, vacío, se cae.
   Dos pliegues salen de la esquina del cuaderno y bajan hacia la izquierda, de distinto largo,
   con su cresta en el modelo (se ven también en la silueta). Nada a la derecha que haga par.
2. De lado, el asa flotaba atrás del cuerpo. Ahora sus dos puntas van cosidas sobre la tapa,
   pegadas a la tela, con su costura, y el arco se recarga un poco hacia atrás.
3. El cuaderno de canto parecía tabla. Ahora son dos pastas delgadas y el bloque de hojas,
   más chico; la pasta de enfrente se abre arriba, en la esquina, donde la empujó el cierre.
4. Los tirantes ganaban y perdían líneas al girar: la línea por salto de profundidad de la
   tela salía y se iba. El cuerpo, las bolsas y los tirantes son `tela_lisa` (no se doblan
   sobre sí mismos) y las costuras llevan normal, para adelgazarse antes de quedar de canto
   (regla 24). La punta de arriba de cada tirante sale de la costura de la espalda, no
   flota.
"""
import base45
base45.preparar('tinta_claude38.py', 'prueba_claude_cuarto')
from tinta import Dibujo, curva, aro, np, pi
from blandos import gauss
from piezas import poner, rx, ry, rz

A,B,C=170,62,200
E1,E2=.4,.42
Y0=C

# 45: los pliegues de la tapa caída, en coordenadas del frente (x, y desde el centro):
# punto de apoyo (esquina del cuaderno), control y punta; alto y ancho de la cresta en mm.
PLIEGUES=(((-46,174),(-98,150),(-152,108),3.6,14.),
          ((-54,160),(-78,124),(-112,84),2.6,12.))
# (Pasada 2: con crestas de 6 mm la silueta salía con chipotes al verla de lado.)

def _bezier(p0,p1,p2,t):
    t=np.asarray(t,float)[...,None]
    return (1-t)**2*np.asarray(p0)+2*(1-t)*t*np.asarray(p1)+t*t*np.asarray(p2)

def _cresta(x,y):
    """45: cuánto sale la tela en (x, y) por los pliegues de la tapa caída."""
    h=0.
    t=np.linspace(0,1,24)
    for p0,p1,p2,alto,ancho in PLIEGUES:
        c=_bezier(p0,p1,p2,t)
        d=np.hypot(x[...,None]-c[:,0],y[...,None]-c[:,1])
        k=d.argmin(-1)
        s=t[k]
        fuerza=np.clip(s/.08,0,1)*(1-s)**.8
        h=h+alto*gauss(d.min(-1)/ancho)*fuerza
    return h

def forma(d):
    d=np.asarray(d,float)
    x,y,z=d[...,0],d[...,1],d[...,2]
    F=(np.abs(x/A)**(2/E2)+np.abs(z/B)**(2/E2))**(E2/E1)+np.abs(y/C)**(2/E1)
    return d*F[...,None]**(-E1/2)

def peso(p):
    x,y,z=p[...,0],p[...,1],p[...,2]
    u=np.clip((y+C)/(2*C),0,1)
    z=z*(1-.3*u**2.2)
    z=z-28*gauss((u-.88)/.13)*gauss(x/120)*(z<0)
    # 45: el lado izquierdo, sin el cuaderno que lo sostenga, se cae un poco más; y las
    # crestas de los dos pliegues.
    z=z-9*gauss((u-.87)/.1)*gauss((x+100)/55)*(z<0)
    z=z-_cresta(x,y)*(z<0)
    z=z-10*gauss((u-.28)/.2)*gauss(x/150)*(z<0)
    b_=y-(-C+10)
    y=(-C+10)+.5*(b_+np.sqrt(b_*b_+14.**2))-7-14*gauss((u-.97)/.06)*gauss(x/80)
    x=x*(1-.34*u**3.2)
    return np.stack([x,y+Y0,z],axis=-1)

def frente(x,y,sale=1.5):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    R=np.clip(1-np.abs(y/C)**(2/E1),0,1)**(E1/E2)-np.abs(x/A)**(2/E2)
    z=-B*np.clip(R,0,1)**(E2/2)-sale
    return peso(np.stack([x,y,z],axis=-1))

def espalda(x,y,sale=1.5):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    R=np.clip(1-np.abs(y/C)**(2/E1),0,1)**(E1/E2)-np.abs(x/A)**(2/E2)
    z=B*np.clip(R,0,1)**(E2/2)+sale
    return peso(np.stack([x,y,z],axis=-1))

def normal_frente(x,y):
    """45: normal de la cara de enfrente en (x, y), hacia afuera."""
    e=1.
    du=frente(x+e,y,0.)-frente(x-e,y,0.)
    dv=frente(x,y+e,0.)-frente(x,y-e,0.)
    n=np.cross(du,dv)
    n=n*np.sign(-n[...,2:3]+1e-9)
    return n/np.linalg.norm(n,axis=-1,keepdims=True)

def cuerpo(dirs):
    return peso(forma(dirs))

def tapa(x,z):
    """45: punto de la tapa (la parte de arriba del cuerpo) sobre (x, z)."""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float))
    d=np.stack([x/A,np.ones_like(x),z/B],axis=-1)
    for _ in range(30):
        p=cuerpo(d)
        d[...,0]+=(x-p[...,0])/A*.8
        d[...,2]+=(z-p[...,2])/B*.8
    return cuerpo(d)

def en_altura(y,th):
    K=np.clip(1-np.abs(y/C)**(2/E1),1e-6,1)
    den=np.abs(np.cos(th)/A)**(2/E2)+np.abs(np.sin(th)/B)**(2/E2)
    r=(K**(E1/E2)/den)**(E2/2)
    return np.stack([r*np.cos(th),y+0*th,r*np.sin(th)],axis=-1)

def cinta(o,camino,ancho,grueso,lateral,peso_l=2.2):
    c=np.asarray(camino,float)
    t=np.gradient(c,axis=0)
    t/=np.linalg.norm(t,axis=1,keepdims=True)
    l=np.asarray(lateral,float)
    l=l-t*(t*l).sum(1)[:,None]
    l/=np.linalg.norm(l,axis=1,keepdims=True)
    n=np.cross(t,l)
    k=np.linspace(0,2*pi,28,endpoint=False)
    cx=np.clip(np.cos(k)*1.25,-1,1)*ancho/2
    cy=np.clip(np.sin(k)*1.6,-1,1)*grueso/2
    pts=c[:,None,:]+cx[None,:,None]*l[:,None,:]+cy[None,:,None]*n[:,None,:]
    o.superficie(pts,peso_l,True,True)
    return l,n

def costura(o,q,normales,w,partes=4,puntas=(.15,.15)):
    """45: una costura larga sobre una pieza curva, en tramos seguidos, cada uno con su
    normal (regla 24: cada tramo se adelgaza al voltearse su cara)."""
    k=np.linspace(0,len(q)-1,partes+1).round().astype(int)
    for i in range(partes):
        a,b=k[i],k[i+1]
        pu=(puntas[0] if i==0 else 0,puntas[1] if i==partes-1 else 0)
        o.trazo(q[a:b+1],w,pu,normales[a:b+1].mean(0))

def cuaderno():
    """45: cuaderno de pasta delgada. Local: x ancho (lomo en -x), y alto, z grueso."""
    cu=Dibujo()
    cu.material="papel"
    # Pasta de atrás, bloque de hojas (más chico: la pasta sobresale 2.5 mm) y pasta de enfrente.
    cu.caja((0,0,3.7),(210,280,1.4),2.5,2.2,0,bisel=.6)
    cu.caja((1.5,-1.5,-.1),(204,272,6.2),1.5,1.55,0,bisel=.8)
    def abre(p):
        # La esquina de arriba del lado libre se abre hacia afuera: la empujó el cierre.
        f=np.clip((p[...,1]+10)/130,0,1)**2*np.clip((p[...,0]+30)/135,0,1)**1.5
        p[...,2]-=11*f
        p[...,1]+=1.5*f
        return p
    cu.caja((0,0,-3.9),(210,280,1.4),2.5,2.2,0,bisel=.6,deformar=abre,div=16)
    # Dobladura de la pasta junto al lomo.
    yy=np.linspace(-132,132,40)
    cu.trazo(np.c_[np.full(40,-94.),yy,np.full(40,-4.9)],.9,.1,(0,0,-1))
    # Hojas vistas por arriba: dos líneas finas sobre el canto del bloque.
    xx=np.linspace(-88,96,30)
    for z0,w in ((-1.3,.7),(1.2,.6)):
        cu.trazo(np.c_[xx,np.full(30,135.1),np.full(30,z0)],w,(.2,.3),(0,1,0))
    return cu

def mochila(v=3):
    o=Dibujo()
    o.material="tela"
    th=np.linspace(-pi,pi,121)
    ph=np.linspace(-pi/2,pi/2,91)
    T,P=np.meshgrid(th,ph)
    d=np.stack([np.cos(P)*np.cos(T),np.sin(P),np.cos(P)*np.sin(T)],axis=-1)
    o.superficie(cuerpo(d),2.6)
    th=np.linspace(-pi,pi,200)
    q=peso(en_altura(np.full(200,-C+45.),th)*np.array([1.012,1,1.03]))
    o.trazo(q,1.05,0)
    ang=np.linspace(0,2*pi,260)
    dd=np.stack([A*np.cos(ang),C*np.sin(ang),np.full_like(ang,-B*.62)],axis=-1)
    q=peso(forma(dd)*1.006)
    o.trazo(q,1.25,0)
    # 45: los pliegues de la tapa caída, sobre su cresta, de la esquina del cuaderno hacia
    # abajo a la izquierda. El primero más largo y marcado; se adelgazan al alejarse del apoyo.
    for k,(p0,p1,p2,alto,ancho) in enumerate(PLIEGUES):
        c=_bezier(p0,p1,p2,np.linspace(.02,.96,34))
        q=frente(c[:,0],c[:,1],2.6)
        n=normal_frente(c[:,0],c[:,1]).mean(0)
        o.trazo(q,1.3-.2*k,(.12,.55),n)
    bx=-A+2
    def lado(y,z,sale=0.):
        d=np.stack([np.full_like(y,-A),(y-Y0),z*B],axis=-1)
        p=peso(forma(d))
        p[...,0]-=sale
        return p
    yy=np.linspace(20,190,30)
    zz=np.linspace(-.8,.8,30)
    Yb,Zb=np.meshgrid(yy,zz)
    o.superficie(lado(Yb,Zb,14*np.sin(pi*(Zb+.8)/1.6)**.8*np.clip((Yb-20)/40,0,1)**.5),2.3)
    zz=np.linspace(-.78,.78,50)
    o.trazo(lado(np.full(50,190.)+2.5*np.sin(zz*13),zz,14*np.sin(pi*(zz+.8)/1.6)**.8+1.5),1.1,(.02,.02))
    for z0 in (-.3,.25):
        o.trazo(lado(np.linspace(185,60,12),np.full(12,z0),14*np.sin(pi*(z0+.8)/1.6)**.8+1.5),.9,(.2,.5),(-1,0,0))
    def por_arriba(s,sep=0.):
        ang=pi*(1-s)
        dd=np.stack([np.cos(ang)*1.0,np.sin(ang)*1.0,np.full_like(ang,-.06)],axis=-1)
        p=forma(dd)
        p=p*(1+.012)
        p[...,2]+=sep
        return peso(p)
    s=np.linspace(.03,.97,180)
    abierto=(s>.5)&(s<.7)
    for sep in (-4,4):
        ss=s[~abierto]
        partes=[ss[ss<.5],ss[ss>.7]]
        for pp in partes:
            if len(pp)>2:
                o.trazo(por_arriba(pp,sep),1.0 if sep<0 else .85,(.02,.02))
    sa=np.linspace(.5,.7,40)
    abre=np.sin(pi*(sa-.5)/.2)
    for lado_ in (-1,1):
        q=por_arriba(sa,lado_*(4+16*abre))
        o.trazo(q,1.3,(.0,.0))
    o.material="plastico"
    for s0,gir in ((.5,-20),(.7,25)):
        p=por_arriba(np.array([s0]),-6)[0]
        j=Dibujo()
        j.caja((0,-14,0),(12,30,4),3,1.9,0,bisel=1.5)
        j.trazo(aro((0,-24,-2.2),3,'z',16),1.0,0)
        poner(o,j,rz(gir),p+[0,-2,-3])
    o.material="tela"
    bo=Dibujo()
    bo.material="tela"
    def bolsa_p(d):
        d=np.asarray(d,float)
        a,b,c=100,26,70
        x,y,z=d[...,0],d[...,1],d[...,2]
        F=(np.abs(x/a)**(2/.4)+np.abs(z/b)**(2/.4))**(.4/.45)+np.abs(y/c)**(2/.45)
        p=d*F[...,None]**(-.45/2)
        p[...,2]-=6*gauss(p[...,0]/60)*gauss(p[...,1]/40)*(p[...,2]<0)
        return p
    th2=np.linspace(-pi,pi,81)
    ph2=np.linspace(-pi/2,pi/2,61)
    T2,P2=np.meshgrid(th2,ph2)
    d2=np.stack([np.cos(P2)*np.cos(T2),np.sin(P2),np.cos(P2)*np.sin(T2)],axis=-1)
    cb=np.array([0,112,-B+6.])
    bo.superficie(bolsa_p(d2)+cb,2.45)
    u=np.linspace(-.85,.85,80)
    dd=np.stack([u*100,(.42+.12*(1-u*u))*70,np.full(80,-26*1.5)],axis=-1)
    for sep in (-3,3):
        q=bolsa_p(dd)+cb+[0,sep,-2.]
        bo.trazo(q,.95,(.04,.04))
    jp=bolsa_p(dd[64:65])[0]+cb+[0,0,-2]
    j=Dibujo()
    j.caja((0,-14,0),(12,28,4),3,1.9,0,bisel=1.5)
    poner(bo,j,rz(8)@rx(-12),jp)
    o.juntar(bo)
    # 45: asa de cinta cosida en la tapa. Las dos puntas entran en la tela (antes quedaban
    # atrás del cuerpo, en el aire); el arco se recarga un poco hacia atrás. Una costura
    # corta atraviesa cada punta.
    # (Pasada 2: con las puntas tendidas 3 cm sobre el domo, de lado salía una escalera.)
    z0=12.
    pie=tapa(np.array([-44.,44.]),np.array([z0,z0]))
    alto=pie[:,1].max()
    asa=curva([pie[0]+[0,-7,0],pie[0]+[2,8,1],(-34,alto+24,z0+6),(-16,alto+38,z0+12),
               (0,alto+41,z0+14),(16,alto+38,z0+12),(34,alto+24,z0+6),pie[1]+[-2,8,1],
               pie[1]+[0,-7,0]],60)
    cinta(o,asa,24,6,np.tile([0,0,1.],(60,1)),2.1)
    for sx in (-1,1):
        p=tapa(np.array([sx*44.]),np.array([z0]))[0]
        o.trazo(np.linspace(p+[-sx*3.6,5,-10],p+[-sx*3.6,5,10],8),.8,.15,(-sx,0,0))
    # Tirantes.
    for sx in (-1,1):
        # 45: la punta de arriba entra en la costura de la espalda (antes quedaba al aire).
        p0=espalda(sx*46,C*.9,-14)
        pa=espalda(sx*50,C*.74,6.5)
        p1=espalda(sx*128,-C*.84,4)
        # 45 (regla 11): los dos tirantes no son clones. El izquierdo quedó más abierto y
        # colgado (la mochila se dejó caer de ese lado); el derecho, más pegado. Así, al girar,
        # no se enciman en el mismo cuadro (antes daban el peor parpadeo, a 255°).
        mid=(p0+p1)/2+(np.array([-24,-34,68]) if sx<0 else np.array([10,-8,48]))
        cam=curva([p0,pa,pa+[sx*6,-48,24],mid,p1+[sx*4,70,30],p1],60)
        # 45: el tirante acolchado se tuerce al bajar (sigue la forma del hombro) y vuelve a
        # quedar plano en la cinta de abajo. Si toda la cinta es plana, al verla de lado se
        # aplasta entera en un solo cuadro (pasada 2: 12 % de parpadeo a 255°).
        u=np.linspace(0,1,60)
        beta=np.radians(34 if sx<0 else 26)*np.sin(pi*np.clip(u*1.15,0,1))**1.3
        lat=np.c_[np.cos(beta),0*beta,sx*np.sin(beta)]
        cinta(o,cam,54,13,lat,2.4)
        n=np.gradient(cam,axis=0)
        fuera=np.cross(n,lat)
        fuera/=np.linalg.norm(fuera,axis=1,keepdims=True)
        fuera*=np.sign(fuera[:,2:3]+1e-9)
        costura(o,cam[10:-8]+fuera[10:-8]*7.8,fuera[10:-8],.85,4)
    ang=np.linspace(0,2*pi,80)
    for k,(rx_,ry_,w_) in enumerate(((46,21,1.2),(39,14,.8))):
        xs_=np.clip(np.cos(ang)*1.3,-1,1)*rx_-70
        ys_=np.clip(np.sin(ang)*1.3,-1,1)*ry_+C*.2
        o.trazo(frente(xs_,ys_,2.5),w_,0)
    if v>1:
        pt=por_arriba(np.array([.6]),0)[0]
        poner(o,cuaderno(),rz(-8)@rx(3),np.array([pt[0]-10,pt[1]-110,-14]))
    # 45: ninguna tela de la mochila se dobla sobre sí misma.
    o.materiales=['tela_lisa' if m=='tela' else m for m in o.materiales]
    o.material="madera"
    return o
