"""Estufa de piso de 76 cm, 4 quemadores, con horno y tapa de vidrio levantada. mm, Y arriba,
frente hacia -Z, centro en x=0.

Encargo 36 (rehecha). La historia: se hicieron frijoles y tortillas. El comal quedó en el
quemador de adelante a la izquierda; la olla de frijoles, atrás a la derecha, con la tapa
movida y la cuchara de palo encima; su perilla quedó en fuego bajo. El trapo cuelga del
jalador del horno.
"""
from tinta import Dibujo, curva, aro, np, pi
from blandos import gauss
from piezas import rx, ry, rz, poner, rectangulo_redondo, reflejo, tela_colgada

W,D=760,620          # cuerpo
H=905                # alto del cuerpo, sin cubierta
YC=920               # cara de arriba de la cubierta
ZF=-D/2              # frente del cuerpo
ZD=ZF-33             # cara de enfrente de la puerta del horno
QUEMADORES=[(-178,-128),(178,-128),(-178,168),(178,168)]   # (x, z)
YP=YC+33             # cara de arriba de la parrilla

def cuerpo(o):
    # Caja de lámina: dobleces de radio chico, no aristas vivas.
    # (Pasada 2: el cuerpo llega hasta el frente; antes la puerta y el panel flotaban
    # 3 cm delante de él y se veían como cajas pegadas.)
    o.caja((0,(H+40)/2,0),(W,H-40,D),5,2.75,1.35,bisel=4)
    # Cubierta: lámina con dobladillo al frente, vuela 8 mm.
    o.caja((0,YC-9,-4),(W+8,18,D+8),7,2.7,1.3,bisel=5)
    # Respaldo bajo atrás, donde van las bisagras de la tapa.
    o.caja((0,YC+26,D/2-18),(W+8,52,34),6,2.55,1.25,bisel=4)
    # Panel de perillas: la lámina del frente doblada hacia adentro arriba.
    o.caja((0,830,ZF-6),(W-6,128,16),5,2.5,1.25,bisel=4)
    # Niveladores.
    for sx in (-1,1):
        for sz in (-1,1):
            o.torno(sx*(W/2-48),sz*(D/2-60),[(0,17),(4,19),(12,19),(16,14),(40,14)],2.2,[(1,1.0)],n=24)

def horno(o):
    # Puerta: lámina sobre un marco, cantos redondos y un poco gruesa.
    yc,h=470,540
    o.caja((0,yc,ZD+17),(W-24,h,34),9,2.8,1.4,bisel=8)
    # Ventana del horno: vidrio oscuro metido en un marco; sólo su orilla y dos reflejos.
    zv=ZD-.5
    o.caja((0,yc+20,zv+1.5),(W-210,250,3),20,2.0,0,bisel=1.4)
    marco=rectangulo_redondo(W-176,284,34,10)
    o.trazo(np.c_[marco[:,0],marco[:,1]+yc+20,np.full(len(marco),ZD-.6)],1.15,0)
    reflejo(o,(-205,yc+105,zv-.6),(-150,yc+45,zv-.6),1.05,.3,2,(26,0,0))
    # Jalador de tubo sobre dos postes, a lo ancho de la puerta.
    yj=yc+h/2-38
    zj=ZD-44
    for x in (-300,300):
        o.tubo(np.linspace((x,yj,ZD),(x,yj,zj+4),10),9,2.3,16,eje=(1,0,0))
    o.tubo(curva([(-318,yj,zj),(0,yj,zj-1),(318,yj,zj)],40),11,2.6,20,eje=(0,1,0))
    for x in (-318,318):
        o.torno(0,0,[(0,11),(3,10.4),(4,6),(4.5,0)],2.2,n=20,
                transformar=lambda p,x=x: np.stack([x+np.sign(x)*p[...,1],p[...,0]+yj,p[...,2]+zj],axis=-1))
    # Cajón de abajo con su ranura para jalar.
    o.caja((0,128,ZF-12),(W-30,136,22),6,2.55,1.3,bisel=5)
    ranura=rectangulo_redondo(180,14,7,6)
    o.trazo(np.c_[ranura[:,0],ranura[:,1]+176,np.full(len(ranura),ZF-23.6)],1.3,0)
    return yj,zj

def perillas(o):
    """Cinco perillas: los cuatro quemadores y el horno. La de la olla quedó en fuego bajo."""
    # La del comal (adelante izquierda) y la de la olla (atrás derecha) quedaron prendidas.
    giros=(96,4,-3,128,0)
    for k,x in enumerate((-270,-135,0,135,270)):
        a=Dibujo()
        a.torno(0,0,[(0,24),(5,25),(8,22),(26,20),(30,18.5),(31,0)],2.45,[(2,1.1)],n=40)
        # Ceja para agarrar: atraviesa la cara de la perilla.
        a.caja((0,25,0),(7,20,28),3,2.2,0,bisel=2.5)
        # Gira la perilla (eje Y local hacia el frente, -Z).
        poner(o,a,rz(giros[k])@rx(-90),(x,830,ZF-14))
    # Marquita de la posición en el panel, encima de cada perilla.
    for x in (-270,-135,0,135,270):
        o.trazo([(x,868,ZF-14.4),(x,876,ZF-14.4)],1.2,.1)

def quemadores(o):
    for i,(x,z) in enumerate(QUEMADORES):
        r=(46,52,46,40)[i]
        # Taza esmaltada, cabeza con su corona de ranuras (sin dibujarlas) y la tapita.
        o.torno(x,z,[(YC,r+16),(YC+3,r+14),(YC+8,r+2),(YC+8,0)],2.2,n=48)
        o.torno(x,z,[(YC+8,r),(YC+20,r-1),(YC+21,r-6),(YC+23,r-8),(YC+23,0)],2.35,n=48)
        o.torno(x,z,[(YC+23,r*.62),(YC+27,r*.6),(YC+29,r*.4),(YC+29,0)],2.1,n=40)

def parrillas(o):
    """Dos parrillas de alambrón, cada una para dos quemadores. Pocas varillas y finas:
    el marco, una barra al centro y cuatro dedos por quemador que llegan al fuego."""
    r=4.6
    peso=1.75
    for sx in (-1,1):
        xc=sx*182
        marco=rectangulo_redondo(344,566,24,6)
        p=np.c_[xc+marco[:,0],np.full(len(marco),YP-r),18+marco[:,1]]
        o.tubo(p,r,peso,10,eje=(0,1,0))
        o.tubo(np.linspace((xc-172,YP-r,18),(xc+172,YP-r,18),20),r,peso,10,eje=(0,1,0))
        for z in (-128,168):
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                # Del marco (o de la barra) hacia el quemador; se queda a 62 mm del centro.
                if dz:
                    zfin=z+dz*62
                    if z<18:
                        zini=18-283 if dz<0 else 18
                    else:
                        zini=18+283 if dz>0 else 18
                    a,b=(xc,YP-r,zini),(xc,YP-r+1,zfin)
                else:
                    a,b=(xc+dx*172,YP-r,z),(xc+dx*62,YP-r+1,z)
                q=curva([a,(np.array(a)+np.array(b))/2+[0,2,0],b],16)
                o.tubo(q,r*.92,peso,10,eje=(0,1,0))
        # Patitas de hule en las esquinas, sobre la cubierta.
        for ex in (-1,1):
            for ez in (-1,1):
                o.torno(xc+ex*160,18+ez*270,[(YC,6),(YP-2*r,5)],1.6,n=12)

def tapa_vidrio(o):
    """Tapa de vidrio templado levantada. El vidrio no tapa nada: sólo sus cantos (dos líneas
    por el grosor), el perfil de lámina de abajo, las bisagras y dos reflejos cortados."""
    z=D/2-20
    y0,y1=YC+60,YC+60+585
    w=W-14
    marco=rectangulo_redondo(w,y1-y0,16,8)
    for dz,peso in ((-3,1.7),(3,1.0)):
        o.trazo(np.c_[marco[:,0],marco[:,1]+(y0+y1)/2,np.full(len(marco),z+dz)],peso,0)
    # Perfil de lámina que abraza el canto de abajo del vidrio.
    o.caja((0,y0+11,z),(w-16,26,14),4,2.4,1.1,bisel=3)
    for x in (-w/2+70,w/2-70):
        o.caja((x,YC+44,z+4),(46,34,20),5,2.3,1.0,bisel=3)
    # Reflejo: dos rayas en diagonal que se cortan antes de la orilla, y otra más chica.
    # (Pasada 3: el reflejo chico junto a la olla parecía vapor; se quitó.)
    reflejo(o,(-230,y0+430,z-3.4),(-120,y0+300,z-3.4),1.15,.35,2,(34,0,0))
    # El vidrio no es superficie, pero cuenta para encuadrar: un triángulo sin área en sus
    # esquinas de arriba (no se dibuja ni tapa nada).
    o.forma_libre(np.array([(-w/2,y1,z),(w/2,y1,z),(w/2,y1,z)],float),np.array([[0,1,2]],np.int32),0.)

def azulejos(o,ancho=W+60,alto=600,lado=150):
    """Azulejo de la pared detrás de la estufa (va pegado a la pared, z = D/2 + 30).
    Juntas que no son reglas: se pierden donde pega la luz y cada fila va un poco movida."""
    z=D/2+28
    y0=YC
    for k in range(1,int(alto/lado)+1):
        y=y0+k*lado
        xs=np.linspace(-ancho/2,ancho/2,30)
        o.trazo(np.c_[xs,y+1.2*np.sin(xs/170+k),np.full(30,z)],.95,(.05,.05))
    for j in range(1,int(ancho/lado)+1):
        x=-ancho/2+j*lado+2*np.sin(j)
        ys=np.linspace(y0,y0+alto,20)
        o.trazo(np.c_[x+1.5*np.sin(ys/120+j),ys,np.full(20,z)],.95,(.03,.05))
    o.trazo(np.c_[np.linspace(-ancho/2,ancho/2,30),np.full(30,y0+alto),np.full(30,z)],1.25,0)

def comal(o):
    """Comal de lámina sobre el quemador de adelante a la izquierda; la orilla sube un poco."""
    x,z=QUEMADORES[0]
    o.torno(x,z,[(YP,0),(YP,150),(YP+3,158),(YP+8,162),(YP+9.5,160),(YP+5,150),(YP+4.5,0)],2.45,n=160)
    # (Pasada 2: el aro de uso lo hacía parecer plato.) Una tortilla calentándose, corrida
    # hacia atrás, de orilla no del todo redonda y un poco inflada.
    t=np.linspace(0,2*pi,90,endpoint=False)
    rr=np.linspace(0,1,12)
    T,Rr=np.meshgrid(t,rr)
    # (Pasada 3: con la orilla muy ondulada y el centro inflado parecía huevo estrellado.)
    radio=74*(1+.012*np.sin(3*T+.5))
    xx=x+34+Rr*radio*np.cos(T)
    zz=z+30+Rr*radio*np.sin(T)
    yy=YP+5+1.2+2.5*(1-Rr**2)
    o.superficie(np.stack([xx,yy,zz],axis=-1),2.0,True)

def olla(o):
    """Olla de peltre con frijoles, atrás a la derecha. Tapa movida para que salga el vapor;
    la cuchara de palo descansa sobre la tapa."""
    x,z=QUEMADORES[3]
    y=YP
    r=118
    # (38: perfil más denso en el fondo redondo y en el labio, para que no se vean pedazos.)
    fondo=[(y+18-18*np.cos(t),r-18+18*np.sin(t)) for t in np.linspace(0,pi/2,9)]
    fondo[0]=(y,r-18-4)
    labio=[(y+163+5*np.sin(t),r+2+3*(1-np.cos(t))) for t in np.linspace(0,pi,9)]
    o.torno(x,z,[(y,0)]+fondo+[(y+90,r+1)]+labio+[(y+160,r-3),(y+150,r-4),(y+150,0)],2.6,[(9,1.1)],n=160)
    # Asas de alambre forrado a los lados.
    for s in (-1,1):
        q=curva([(x+s*(r+2),y+150,z-34),(x+s*(r+26),y+156,z-30),(x+s*(r+30),y+158,z),
                 (x+s*(r+26),y+156,z+30),(x+s*(r+2),y+150,z+34)],30)
        o.tubo(q,4.2,2.0,10,eje=(0,1,0))
    # Tapa: un poco girada y corrida hacia el frente, apoyada en la orilla de atrás.
    t=Dibujo()
    # (38: la tapa era de tres tramos rectos. Ahora es una cúpula de 30 puntos.)
    cup=[(5+27*np.sin(a),(r+4)*np.cos(a)**.8+0) for a in np.linspace(0,pi/2*.92,30)]
    t.torno(0,0,[(0,r+4),(2,r+6.5),(4.2,r+5)]+cup[1:]+[(32.5,0)],2.4,n=160)
    t.torno(0,0,[(31,16),(33,17.5),(36,18.5),(42,18.5),(46,17),(49,13),(50.5,6),(51,0)],2.2,suave=True,n=96)
    R=rx(-4)
    poner(o,t,R,(x+6,y+172,z-26))
    # Cuchara de palo recargada en la tapa, el mango hacia afuera.
    c=Dibujo()
    mango=np.linspace((0,0,0),(270,0,0),24)
    c.tubo(mango,np.linspace(7,9,24),2.3,12,eje=(0,0,1))
    c.torno(0,0,[(0,0),(4,24),(10,32),(16,30),(20,20),(22,0)],2.3,n=36,
            transformar=lambda p: np.stack([-p[...,1]+2,p[...,2]*.32-2,p[...,0]],axis=-1))
    poner(o,c,ry(-150)@rz(-9),(x-20,y+206,z-40))

def trapo(o,yj,zj):
    """Trapo de cocina echado sobre el jalador. Cuelga más de adelante que de atrás y queda
    chueco (una orilla más baja): lo dejaron de prisa. Pliegues de distinto largo."""
    zt=zj
    # (Pasada 3: la capa de atrás, más corta, para que no se asome por el lado.)
    # (Pasada 4: la capa de atrás cuelga pegada al tubo, no a la puerta: entre las dos
    # capas sólo queda el grueso del tubo y ya no se asoma de lado como escalón.)
    camino=[(0,yj-170,zt+17),(0,yj-90,zt+17),(0,yj-25,zt+15),(0,yj+15,zt+1),
            (0,yj-8,zt-15),(0,yj-90,zt-22),(0,yj-210,zt-26),(0,yj-330,zt-24)]
    def pliegues(w,s):
        fase=pi*(w*1.7+.25*np.sin(w*2.3+.4))+.3
        return np.sin(fase)*(1 if s>.5 else .45)
    def hem(w,s):
        # Del lado de adelante cuelga chueco: la orilla derecha 40 mm más abajo.
        return (-40*(w+1)/2-6*pliegues(w,s)) if s>.5 else (-6*w)
    # Del lado de adelante la cara que se ve es la de -Z (lado -1 en la tela).
    lineas=[(-.55,.62,1.0,-1,1.3,(.15,.55)),(.15,.7,1.0,-1,1.25,(.12,.6)),(.62,.58,1.0,-1,1.15,(.15,.6))]
    t=Dibujo()
    tela_colgada(t,np.array(camino,float),270,7,pliegues,16,(1,0,0),2.55,hem,lineas)
    # (Pasada 2: sin girarlo; girado se metía en el tubo y arriba salía como navaja.)
    poner(o,t,np.eye(3),(105,0,0))

def estufa(v=3):
    o=Dibujo()
    cuerpo(o)
    yj,zj=horno(o)
    perillas(o)
    quemadores(o)
    parrillas(o)
    tapa_vidrio(o)
    if v>1:
        comal(o)
        olla(o)
        trapo(o,yj,zj)
    return o
