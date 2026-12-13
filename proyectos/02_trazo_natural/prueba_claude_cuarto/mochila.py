"""Mochila escolar de lona, medio vacía. mm, Y arriba, frente hacia -Z, base en y=0, centro
en x=0, z=0.

Encargo 38: rehace `catalogo_objetos/mochila_lona` (ese se queda como está). Medidas de la
ficha B1201 de Bokhari que usa el catálogo: 350 x 120 x 400 mm.
Lo que cambia: el cuerpo pesa abajo y se hunde arriba porque va medio vacío; la bolsa de
enfrente es una pieza aparte con su cierre; el cierre grande quedó abierto en un tramo y se
asoma el cuaderno; los tirantes son cintas acolchadas que se doblan por su peso; el asa de
arriba es de cinta. Sin puntadas en guiones: las costuras son una línea fina.
"""
from tinta import Dibujo, curva, aro, np, pi
from blandos import gauss
from piezas import poner, rx, ry, rz

A,B,C=170,62,200        # medio ancho, medio fondo, medio alto del cuerpo
E1,E2=.4,.42            # superelipse: qué tan cuadrado es de lado y de planta
# (Pasada 2: con E1=.42 y sin más era una caja y parecía hielera; con E1=.62 parecía un
# huevo. Pasada 3: abajo cuadrada por el peso; arriba se cierra en domo con `peso`.)
Y0=C                    # centro del cuerpo

def forma(d):
    """Punto del cuerpo en la dirección d (desde el centro), antes de la deformación."""
    d=np.asarray(d,float)
    x,y,z=d[...,0],d[...,1],d[...,2]
    F=(np.abs(x/A)**(2/E2)+np.abs(z/B)**(2/E2))**(E2/E1)+np.abs(y/C)**(2/E1)
    return d*F[...,None]**(-E1/2)

def peso(p):
    """Medio vacía: arriba se hunde hacia adelante y se adelgaza; abajo, el peso de los
    libros abomba el frente y aplana la base."""
    x,y,z=p[...,0],p[...,1],p[...,2]
    u=np.clip((y+C)/(2*C),0,1)                  # 0 abajo, 1 arriba
    z=z*(1-.3*u**2.2)
    z=z-28*gauss((u-.88)/.13)*gauss(x/120)*(z<0)       # se hunde arriba al frente
    z=z-10*gauss((u-.28)/.2)*gauss(x/150)*(z<0)        # panza abajo
    # Base aplanada por el peso, con transición suave (pasada 5: con un corte seco la orilla
    # de abajo salía dentada).
    b_=y-(-C+10)
    y=(-C+10)+.5*(b_+np.sqrt(b_*b_+14.**2))-7-14*gauss((u-.97)/.06)*gauss(x/80)
    x=x*(1-.34*u**3.2)
    return np.stack([x,y+Y0,z],axis=-1)

def frente(x,y,sale=1.5):
    """Punto de la cara de enfrente con esas (x, y) (relativas al centro), ya con el peso.
    (Pasada 5: apuntar con direcciones casi de frente encogía todo hacia el centro.)"""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    R=np.clip(1-np.abs(y/C)**(2/E1),0,1)**(E1/E2)-np.abs(x/A)**(2/E2)
    z=-B*np.clip(R,0,1)**(E2/2)-sale
    return peso(np.stack([x,y,z],axis=-1))

def espalda(x,y,sale=1.5):
    """Lo mismo que `frente`, en la cara de atrás (la que va contra la espalda)."""
    q=frente(x,y,0.)
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    R=np.clip(1-np.abs(y/C)**(2/E1),0,1)**(E1/E2)-np.abs(x/A)**(2/E2)
    z=B*np.clip(R,0,1)**(E2/2)+sale
    return peso(np.stack([x,y,z],axis=-1))

def cuerpo(dirs):
    return peso(forma(dirs))

def en_altura(y,th):
    """Punto del cuerpo a la altura y (relativa al centro) y ángulo de planta th."""
    K=np.clip(1-np.abs(y/C)**(2/E1),1e-6,1)
    den=np.abs(np.cos(th)/A)**(2/E2)+np.abs(np.sin(th)/B)**(2/E2)
    r=(K**(E1/E2)/den)**(E2/2)
    return np.stack([r*np.cos(th),y+0*th,r*np.sin(th)],axis=-1)

def cinta(o,camino,ancho,grueso,lateral,peso_l=2.2):
    """Cinta acolchada: sección de rectángulo redondo a lo largo de un camino."""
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

def mochila(v=3):
    o=Dibujo()
    o.material="tela"
    # Cuerpo.
    th=np.linspace(-pi,pi,121)
    ph=np.linspace(-pi/2,pi/2,91)
    T,P=np.meshgrid(th,ph)
    d=np.stack([np.cos(P)*np.cos(T),np.sin(P),np.cos(P)*np.sin(T)],axis=-1)
    o.superficie(cuerpo(d),2.6)
    # Costura del fondo reforzado, a 45 mm del piso, y la del canto de los lados.
    th=np.linspace(-pi,pi,200)
    q=peso(en_altura(np.full(200,-C+45.),th)*np.array([1.012,1,1.03]))
    o.trazo(q,1.05,0)
    # Costura del panel de enfrente: donde la cara de enfrente se junta con el costado.
    ang=np.linspace(0,2*pi,260)
    # (Pasada 3: las direcciones van escaladas a las medidas del cuerpo; sin eso la costura
    # salía como un óvalo en medio del frente.)
    dd=np.stack([A*np.cos(ang),C*np.sin(ang),np.full_like(ang,-B*.62)],axis=-1)
    q=peso(forma(dd)*1.006)
    o.trazo(q,1.25,0)
    # Pliegues de la tela floja (va medio vacía): tres curvas suaves bajo el hundimiento de
    # arriba, de distinto largo. (Pasada 4: unas rayitas verticales sueltas en medio del frente
    # se quitaron; pasada 5: éstas siguen la superficie con las direcciones escaladas.)
    for k,(x0,x1,y0,comba) in enumerate(((-118,-20,.7,12),(-40,60,.6,-9),(40,118,.74,10))):
        t=np.linspace(0,1,30)
        xs=x0+(x1-x0)*t
        ys=C*y0+comba*np.sin(t*pi)
        o.trazo(frente(xs,ys,3.),1.2-.1*k,(.3,.35))
    # Bolsa del costado izquierdo, de malla elástica: sólo su orilla fruncida y dos
    # pliegues; adentro, la botella de agua.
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
        o.trazo(lado(np.linspace(185,60,12),np.full(12,z0),14*np.sin(pi*(z0+.8)/1.6)**.8+1.5),.9,(.2,.5))
    # Cierre grande: va por los lados y por arriba, un poco adelante del canto.
    # Dientes: dos líneas finas; abierto en un tramo de arriba a la derecha.
    def por_arriba(s,sep=0.):
        # s de 0 (lado izquierdo, a media altura) a 1 (lado derecho).
        ang=pi*(1-s)
        # (Pasada 2: por la cara de enfrente cruzaba como signo de interrogación. Ahora va por
        # el costado, como en las mochilas de verdad.)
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
    # El tramo abierto: las dos orillas se separan y se ve el cuaderno.
    sa=np.linspace(.5,.7,40)
    abre=np.sin(pi*(sa-.5)/.2)
    for lado in (-1,1):
        q=por_arriba(sa,lado*(4+16*abre))
        o.trazo(q,1.3,(.0,.0))
    # Jaladores: uno en cada punta del tramo abierto, colgando.
    o.material="plastico"
    for s0,gir in ((.5,-20),(.7,25)):
        p=por_arriba(np.array([s0]),-6)[0]
        j=Dibujo()
        j.caja((0,-14,0),(12,30,4),3,1.9,0,bisel=1.5)
        j.trazo(aro((0,-24,-2.2),3,'z',16),1.0,0)
        poner(o,j,rz(gir),p+[0,-2,-3])
    o.material="tela"
    # Bolsa de enfrente: más chica, con su propio cierre en arco.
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
    # Cierre de la bolsa: arco por la cara de enfrente, cerca de arriba.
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
    # Asa de arriba: cinta doblada en arco, cosida atrás.
    top=peso(forma(np.array([[0,1.,.3]])))[0]
    asa=curva([(-46,top[1]-12,top[2]+16),(-40,top[1]+34,top[2]+18),(0,top[1]+52,top[2]+20),
               (40,top[1]+34,top[2]+18),(46,top[1]-12,top[2]+16)],40)
    cinta(o,asa,24,6,np.tile([0,0,1.],(40,1)),2.1)
    # Tirantes: cosidos arriba atrás, bajan por la espalda abombados y se aflojan abajo, donde
    # su cinta delgada llega a las esquinas.
    # (Pasada 5: los puntos de los tirantes caían en el centro de la espalda y la cinta se
    # enredaba en una mancha que asomaba junto al escritorio. Ahora salen de arriba, junto
    # al asa, y bajan abombados por su peso hasta las esquinas de abajo.)
    for sx in (-1,1):
        p0=espalda(sx*48,C*.8,4)
        p1=espalda(sx*128,-C*.84,4)
        mid=(p0+p1)/2+np.array([sx*14,-20,58])
        cam=curva([p0,p0+[sx*6,-50,26],mid,p1+[sx*4,70,30],p1],60)
        cinta(o,cam,54,13,np.tile([1.,0,0],(60,1)),2.4)
        # Costura del acolchado: una línea por en medio del tirante, por fuera.
        n=np.gradient(cam,axis=0)
        fuera=np.cross(n,[sx*1.,0,0])
        fuera/=np.linalg.norm(fuera,axis=1,keepdims=True)
        fuera*=np.sign(fuera[:,2:3]+1e-9)
        o.trazo(cam[8:-8]+fuera[8:-8]*7.8,.85,(.15,.15))
    # Etiqueta de tela cosida arriba al frente, sin letras (ahí va el nombre del niño).
    # (Pasada 5: chica y con los pliegues encima parecía una cara; ahora va más abajo, a la
    # izquierda, y de su tamaño: 9 x 4 cm.)
    ang=np.linspace(0,2*pi,80)
    for k,(rx_,ry_,w_) in enumerate(((46,21,1.2),(39,14,.8))):
        xs=np.clip(np.cos(ang)*1.3,-1,1)*rx_-70
        ys=np.clip(np.sin(ang)*1.3,-1,1)*ry_+C*.2
        o.trazo(frente(xs,ys,2.5),w_,0)
    if v>1:
        # Cuaderno asomándose por el tramo abierto.
        cu=Dibujo()
        cu.material="papel"
        cu.caja((0,0,0),(210,280,9),3,2.2,1.0,bisel=1.5)
        cu.trazo([(-100,-140,-5),(-100,140,-5)],.9,.1)
        pt=por_arriba(np.array([.6]),0)[0]
        poner(o,cu,rz(-8)@rx(3),np.array([pt[0]-10,pt[1]-110,-14]))
    o.material="madera"
    return o
