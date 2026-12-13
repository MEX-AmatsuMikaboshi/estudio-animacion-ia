"""Mesa chica de cocina con mantel de tela, el chiquihuite de las tortillas y el salero con
su pimentero. mm, Y arriba, centro en x=0, z=0.

Encargo 38 (rehecho). El mantel antes era hule calculado como una caja y en las esquinas
quedaban rayas sueltas. Ahora es tela de algodón calculada desde el paño extendido, como la
cobija de Astra (prueba_astra_recamara/recamara.py): lo que pasa del canto primero da una
vuelta redonda y después cae; en cada esquina el sobrante cuelga en punta y se junta en
pliegues que se abren hacia abajo. Las líneas de los pliegues van sobre la tela, 3 mm hacia
afuera, y la orilla de un doblez sale de la tela misma (tinta.py, «38»).
El chiquihuite espera las tortillas que se calientan en el comal: la servilleta está hecha
para atrás, alguien ya sacó una.
"""
from tinta import Dibujo, curva, aro, np, pi
from blandos import gauss

W,D,H=800,600,760     # cubierta
SX,SZ=1080,900        # mantel extendido
CORRE=(26,-14)        # el mantel quedó corrido: cuelga más de un lado que del otro
R_CANTO=13.           # vuelta de la tela en el canto

def mesa(o):
    # Cubierta de pino con canto suavizado; faldón metido; patas que se afinan.
    o.caja((0,H-13,0),(W,26,D),6,2.7,1.4,bisel=5)
    for z in (-D/2+40,D/2-40):
        o.caja((0,H-26-38,z),(W-110,76,20),3,2.3,0,vertical=False)
    for x in (-W/2+40,W/2-40):
        o.caja((x,H-26-38,0),(20,76,D-110),3,2.3,0,vertical=False)
    for sx in (-1,1):
        for sz in (-1,1):
            def afinar(p):
                f=np.clip((-p[...,1]+(H-26)/2-60)/(H-140),0,1)
                p[...,0]*=1-.25*f
                p[...,2]*=1-.25*f
                return p
            o.caja((sx*(W/2-45),(H-26)/2,sz*(D/2-45)),(42,H-26,42),4,2.6,1.4,deformar=afinar,div=6)

def exceso(t,r):
    # Empalme suave: la tela empieza a doblar un poco antes del canto (de Astra).
    return np.where(t>r,t,np.maximum(t+r,0)**2/(4*r))

def tela(X,Z,extra=0.):
    """Dónde queda el punto (X, Z) del mantel extendido ya puesto sobre la mesa.
    `extra` separa hacia afuera de la tela (para las líneas)."""
    X,Z=np.broadcast_arrays(np.asarray(X,float),np.asarray(Z,float))
    x=X+CORRE[0]
    z=Z+CORRE[1]
    dx=exceso(np.abs(x)-W/2,9.)
    dz=exceso(np.abs(z)-D/2,9.)
    d=np.hypot(dx,dz)
    co,si=dx/(d+1e-7),dz/(d+1e-7)
    r=R_CANTO
    L=np.maximum(d-r*pi/2,0)
    a=np.minimum(d/r,pi/2)
    caida=r*(1-np.cos(a))+L
    # Arriba, apenas ondula (algodón planchado, la marca del doblez en cruz).
    y=H+1.4+.9*gauss(x/9)*gauss(z/500)+.9*gauss(z/9)*gauss(x/600)
    # Pliegues: en los lados, pocos y anchos, que nacen cerca de las esquinas (la esquina jala
    # tela); en la esquina, tres que se abren en abanico, cada vez más hondos al bajar.
    esq=(2*co*si)                     # 1 en la diagonal, 0 en los lados
    th=np.arctan2(si,co)              # 0 en el lado X, pi/2 en el lado Z
    fase=np.sign(x)*1.3+np.sign(z)*.7
    abanico=(esq**1.3)*(14+.2*L)*np.cos(7*th+fase)
    crece=.45+.55*np.clip(L/150,0,1)
    lado_x=(1-esq**1.3)*co*(15*gauss((np.abs(z)-D/2+40)/110)*np.cos(z/34+fase)
                            +9*np.sin(z/26+2*fase)+4*np.sin(z/61+fase))*crece
    lado_z=(1-esq**1.3)*si*(15*gauss((np.abs(x)-W/2+50)/120)*np.cos(x/36+fase)
                            +9*np.sin(x/29+2.3*fase)+4*np.sin(x/70+fase))*crece
    ondula=(abanico+lado_x+lado_z)*(1-np.exp(-(L/35)**2))
    rad=(r+extra)*np.sin(a)+L*.12+ondula+extra*(L>0)
    yy=y-caida+extra*np.cos(a)
    xx=np.sign(x)*(np.abs(x)-dx+rad*co)
    zz=np.sign(z)*(np.abs(z)-dz+rad*si)
    # La punta de la esquina se redondea: el dobladillo no deja pico.
    return np.stack([xx,yy,zz],axis=-1)

def mantel(o):
    o.material="tela"
    # Malla más fina cerca del canto y en las esquinas.
    def ejes(S,M):
        a=np.linspace(-1,1,201)
        return np.sign(a)*np.abs(a)**.9*S/2
    xs,zs=ejes(SX,W),ejes(SZ,D)
    X,Z=np.meshgrid(xs,zs)
    o.superficie(tela(X,Z),2.45)
    # Dobladillo: una línea 14 mm adentro de la orilla, en las cuatro caídas.
    m=14
    for s in (-1,1):
        xx=np.linspace(-SX/2+m,SX/2-m,220)
        o.trazo(tela(xx,np.full(220,s*(SZ/2-m)),3.),1.2,(.02,.02))
        zz=np.linspace(-SZ/2+m,SZ/2-m,180)
        o.trazo(tela(np.full(180,s*(SX/2-m)),zz,3.),1.2,(.02,.02))
    # Pliegues de la esquina: siguen las crestas del abanico hacia abajo, de distinto largo.
    for sx in (-1,1):
        for sz in (-1,1):
            for k,(t0,largo,w) in enumerate(((.42,.9,1.5),(.58,.7,1.35),(.30,.55,1.2))):
                # Del canto (d≈25) hacia la punta, a lo largo de un ángulo casi fijo.
                d=np.linspace(30,30+largo*(np.hypot(SX/2-W/2,SZ/2-D/2)-40),40)
                th=t0*pi/2+.04*np.sin(d/60+k)
                xx=sx*(W/2+d*np.cos(th))-CORRE[0]
                zz=sz*(D/2+d*np.sin(th))-CORRE[1]
                o.trazo(tela(xx,zz,3.5),w,(.25,.5))
    # El canto: donde la tela da la vuelta, un trazo por lado que no llega a las esquinas
    # (ahí la tela se redondea y ya no marca la mesa).
    for s_,lado in ((1,'x'),(-1,'x'),(1,'z'),(-1,'z')):
        if lado=='x':
            zz=np.linspace(-D/2+55,D/2-60,70)-CORRE[1]
            xx=np.full(70,s_*(W/2+R_CANTO*.55)-CORRE[0])
        else:
            xx=np.linspace(-W/2+60,W/2-50,80)-CORRE[0]
            zz=np.full(80,s_*(D/2+R_CANTO*.55)-CORRE[1])
        o.trazo(tela(xx,zz,2.2),1.35,(.18,.22))
    # Pliegues de los lados: nacen abajo del canto y bajan hasta cerca del dobladillo, cada uno
    # de distinto largo; más juntos cerca de las esquinas, donde la esquina jala la tela.
    pliegues=[('x',1,(-250,-170,-60,70,190,255)),('x',-1,(-240,-120,30,150,245)),
              ('z',1,(-330,-200,-40,120,260,335)),('z',-1,(-335,-245,-90,60,210,320))]
    for lado,s_,pos in pliegues:
        for k,c in enumerate(pos):
            canto=(W/2 if lado=='x' else D/2)
            sobra=(SX/2 if lado=='x' else SZ/2)-s_*(CORRE[0] if lado=='x' else CORRE[1])-canto
            ini=26+9*(k%3)
            fin=sobra-(18+21*((k*7)%3))
            d=np.linspace(ini,fin,30)
            t=c+5*np.sin(d/40+k)
            if lado=='x':
                xx,zz=s_*(canto+d)-CORRE[0],t-CORRE[1]
            else:
                xx,zz=t-CORRE[0],s_*(canto+d)-CORRE[1]
            o.trazo(tela(xx,zz,3.5),1.15+.25*((k+1)%2),(.35,.3))
    o.material="madera"

def chiquihuite(o):
    """Canasta tejida de palma con servilleta de tela. La servilleta se echó para atrás y
    dejó ver las tortillas de enfrente."""
    x0,z0,y0=-150,40,H+2
    R=112
    perfil=[(0,84),(4,88),(30,97),(62,106),(80,111),(84,113)]
    o.torno(x0,z0,[(y0+h,r) for h,r in perfil],2.35,suave=True,n=120)
    # Borde enrollado de la palma.
    t=np.linspace(0,2*pi,140)
    o.tubo(np.c_[x0+(R+3)*np.cos(t),np.full(140,y0+86),z0+(R+3)*np.sin(t)],5.5,2.2,12,eje=(0,1,0))
    def lado(h,ang):
        r=np.interp(h,*np.array(perfil).T)+1.2
        return np.c_[x0+r*np.cos(ang),y0+h,z0+r*np.sin(ang)]
    # Tejido: tres hiladas (finas) y puntadas cortas alternadas, no en todos lados.
    for h in (24,46,66):
        o.trazo(lado(np.full(120,h),np.linspace(0,2*pi,120)),.8,0)
    for fila,(h0,h1) in enumerate(((4,24),(24,46),(46,66),(66,82))):
        for j in range(26):
            ang=(j+.5*(fila%2))*2*pi/26
            if (j+fila)%3==0:
                continue
            hh=np.linspace(h0+3,h1-3,6)
            o.trazo(lado(hh,ang+.045*(hh-h0)/(h1-h0)),.75,.2)
    # Tortillas: la de arriba, y las orillas de dos más abajo, sólo donde no hay servilleta.
    tt=np.linspace(0,2*pi,120)
    rr=np.linspace(0,1,10)
    T,Rr=np.meshgrid(tt,rr)
    rt=(R-10)*(1+.015*np.sin(3*T+.4))
    o.material="papel"
    o.superficie(np.stack([x0+Rr*rt*np.cos(T),y0+80+1.5*(1-Rr**2),z0+Rr*rt*np.sin(T)],axis=-1),1.7,True)
    for dy in (3.5,7):
        a=np.linspace(pi*1.1,pi*1.9,40)
        o.trazo(np.c_[x0+(R-11)*np.cos(a),np.full(40,y0+80-dy),z0+(R-11)*np.sin(a)],.85,.2)
    # Servilleta cuadrada de 36 cm, echada hacia atrás 11 cm.
    o.material="tela"
    S=360
    cx,cz=x0,z0+110
    def serv(u,v,extra=0.):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float))
        px,pz=cx+u,cz+v
        ex,ez=px-x0,pz-z0
        rho=np.hypot(ex,ez)
        ang=np.arctan2(ez,ex)
        rb=R+3
        d=exceso(rho-rb,10.)
        r=8.
        L=np.maximum(d-r*pi/2,0)
        a=np.minimum(d/r,pi/2)
        caida=r*(1-np.cos(a))+L
        # Arriba se hunde un poco sobre las tortillas y se arruga hacia la orilla de enfrente.
        top=y0+92-4*gauss(rho/60)+3*np.sin(u/35)*gauss((v+S/2)/60)
        onda=(6+.3*L)*np.cos(9*ang+.7)*(1-np.exp(-(L/25)**2))
        rad=rho-d+(r+extra)*np.sin(a)+L*.18+onda+extra*(L>0)
        yy=top-caida+extra*np.cos(a)
        return np.stack([x0+rad*np.cos(ang),yy,z0+rad*np.sin(ang)],axis=-1)
    a=np.linspace(-S/2,S/2,90)
    U,V=np.meshgrid(a,a)
    o.superficie(serv(U,V),2.1)
    # La orilla de enfrente se enrolla un poco (se jaló con la mano): doblez propio.
    u=np.linspace(-S/2+10,S/2-10,80)
    o.trazo(serv(u,np.full(80,-S/2+9),2.5),1.1,(.1,.1))
    for k,(u0,u1,v0,v1) in enumerate(((-120,-60,-150,-60),(40,110,-160,-90),(-20,30,-120,-40))):
        o.trazo(serv(np.linspace(u0,u1,30),np.linspace(v0,v1,30),2.5),1.05,(.3,.4))
    o.material="madera"

def salero(o,x,z,pimienta=False):
    """Salero (o pimentero) de vidrio con tapa de lámina abombada y agujeros."""
    y=H+2
    o.material="vidrio"
    o.torno(x,z,[(y,27),(y+4,29),(y+62,31),(y+70,28.5),(y+72,28),(y+72,0)],1.6,n=96)
    o.material="metal"
    o.torno(x,z,[(y+70,29.5),(y+80,29.8),(y+82,28),(y+90,22),(y+94,12),(y+95,0)],2.2,suave=False,n=96)
    o.trazo(aro((x,y+80.5,z),29.9,'y',96),1.0,0)
    # Agujeros en la cúpula.
    for k,(rr,an) in enumerate(((0,0),(11,.4),(11,2.5),(11,4.6),(18,1.5),(18,3.6),(18,5.6))):
        ax,az=x+rr*np.cos(an),z+rr*np.sin(an)
        hy=y+95-(rr/22)**2*4.5
        o.trazo(aro((ax,hy+.8,az),2.1,'y',14),1.1,0)
    # Lo de adentro: la sal hasta media altura; la pimienta, con puntitos.
    o.trazo(aro((x,y+34,z),30.6,'y',60,150,390),.8,.2)
    if pimienta:
        for k in range(9):
            an=2.2+.5*k
            hh=y+8+(k*7)%24
            px,pz=x+30.9*np.cos(an),z+30.9*np.sin(an)
            o.trazo([(px,hh,pz),(px,hh+1.2,pz)],1.5,0)
    o.trazo(np.linspace((x-21,y+14,z-21),(x-22,y+56,z-22),8),.85,.3)
    o.material="madera"

def mesa_cocina(v=3):
    o=Dibujo()
    mesa(o)
    mantel(o)
    if v>1:
        chiquihuite(o)
        salero(o,140,-80)
        salero(o,205,-58,True)
    return o
