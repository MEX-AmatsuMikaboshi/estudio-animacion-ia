"""Garrafón de agua de 20 L acostado en su base inclinable de varilla, con llave de plástico.
mm, Y arriba, la boca hacia -Z (al frente), centro de la base en x=0, z=0.

Medidas: ≈ 27 cm de diámetro y ≈ 49 cm de largo [SIN VERIFICAR]; boca de 55 mm
(petainer.com, ver CRITERIO.md). Le queda menos de la mitad: se ve la raya del agua a
través del plástico.
"""
from tinta import Dibujo, curva, aro, np, pi
from piezas import rx, poner

R0=135          # radio del cuerpo
LARGO=500
INCL=10         # grados que baja la boca
YEJE=330        # alto del eje a la mitad
AGUA=392        # nivel del agua (alto en el cuarto): lo cambiaron hace poco, va lleno a 2/3

def _R():
    return rx(-90-INCL)

def _pos():
    # El centro del garrafón (y=250 local) queda en (0, YEJE, 0).
    return np.array([0,YEJE,0.])-_R()@np.array([0,LARGO/2,0.])

def eje_y(z):
    """Alto del eje del garrafón en la posición z del cuarto."""
    return YEJE+z*np.tan(np.radians(INCL))

def botella():
    a=Dibujo()
    # Fondo con su canto, cuerpo, hombro que se cierra a la boca, cuello y llave.
    # (Pasada 2: el hombro era una cúpula y parecía tanque. Ahora baja casi en cono hasta
    # un cuello angosto con su collarín, como el garrafón real.)
    # (Encargo 38: el hombro se veía hecho de pedazos rectos. Ahora el perfil es una curva
    # calculada punto por punto: canto del fondo en cuarto de círculo, cuerpo recto y hombro
    # en superelipse hasta el cuello, con 40 puntos.)
    fondo=[(0,0),(0,R0-24)]+[(24-24*np.cos(t),R0-24+24*np.sin(t)) for t in np.linspace(.12,pi/2,12)]
    u=np.linspace(0,1,40)[1:]
    hombro=[(362+108*x,31+(R0-31)*(1-x**2.3)**(1/2.3)) for x in u]
    perfil=(fondo+hombro+[(474,31),(477,35),(480,36.5),(486,36.5),(489,35),(491,31),(505,31)])
    a.torno(0,0,perfil,1.95,n=160)
    # Anillos del plástico: tres franjas marcadas, línea fina que se pierde en los lados.
    for y in (120,215,310):
        for dy in (-7,7):
            a.trazo(aro((0,y+dy,0),R0+1.2,'y',90),.85,(.0,.0))
    # Llave de plástico chica en la boca y su palanca hacia arriba (local +Z = arriba).
    a.torno(0,0,[(503,33),(508,34),(516,33),(518,20),(548,18),(551,13),(556,0)],2.0,[(2,1.0)],n=40)
    a.caja((0,534,22),(10,16,26),3,1.9,0,bisel=2.5)
    return a

def base(o):
    """Base de varilla soldada: dos cunas bajo el garrafón, cuatro patas y largueros."""
    r=6
    peso=2.2
    for z in (150,-120):
        yc=eje_y(z)
        # La cuna abraza un poco más de media vuelta; las puntas quedan tapadas por el garrafón.
        t=np.linspace(-.08,pi+.08,44)
        rr=R0+r+1
        cuna=np.c_[rr*np.cos(t),yc-rr*np.sin(t),np.full(44,z)]
        o.tubo(cuna,r,peso,10,eje=(0,0,1))
        a=.55
        for s in (-1,1):
            # Pata: nace soldada a la cuna, abajo del ecuador, y baja abriéndose un poco.
            p0=np.array([s*rr*np.cos(a),yc-rr*np.sin(a),z])
            pata=curva([p0,(s*(rr+4),yc*.45,z+np.sign(z)*8),(s*(rr+14),14,z+np.sign(z)*16)],20)
            o.tubo(pata,r,peso,10,eje=(1,0,0))
            o.torno(s*(rr+14),z+np.sign(z)*16,[(0,11),(3,12),(14,11),(18,7)],1.9,n=20)
    # Largueros de abajo y una cruceta que amarra las dos cunas.
    for s in (-1,1):
        x=s*(R0+r+1+12)
        o.tubo(np.linspace((x,42,150+14),(x,42,-120-14),20),r*.9,peso,10,eje=(0,1,0))
    o.tubo(np.linspace((-(R0+r+13),42,22),((R0+r+13),42,22),20),r*.9,peso,10,eje=(0,1,0))

def nivel_agua(o):
    """La raya del agua: donde el plano del agua toca el plástico, del lado de enfrente."""
    R=_R()
    pos=_pos()
    pts=[]
    for yl in np.linspace(40,370,80):
        # Centro del garrafón en esa sección y su altura.
        c=R@np.array([0,yl,0.])+pos
        dy=AGUA-c[1]
        if abs(dy)>=R0-2:
            continue
        # En la sección (aprox. vertical) el agua corta a lo ancho en x = ±sqrt(R²-dy²).
        x=np.sqrt(R0**2-dy**2)
        pts.append((c,x,dy))
    if not pts:
        return
    # Dos rayas: la de enfrente a la izquierda y a la derecha (se ve sólo la que da a la cámara).
    for s in (-1,1):
        q=np.array([(s*(x+1.5),AGUA,c[2]) for c,x,dy in pts])
        o.trazo(q,.8,(.25,.25))

def garrafon(v=3):
    o=Dibujo()
    poner(o,botella(),_R(),_pos())
    base(o)
    if v>1:
        nivel_agua(o)
        # Un reflejo largo en el plástico, arriba del cuerpo.
        R=_R()
        pos=_pos()
        # (Pasada 2: cruzaba los anillos y parecía grieta; ahora va entre dos anillos.)
        a=R@np.array([0,236,0.])+pos
        b=R@np.array([0,296,0.])+pos
        for k,ang in enumerate((2.2,2.33)):
            lado=np.array([np.cos(ang),np.sin(ang),0])*(R0+1.5)
            q=np.linspace(a,b,12)+lado
            o.trazo(q if k==0 else q[2:-2],1.0,(.3,.4))
    return o
