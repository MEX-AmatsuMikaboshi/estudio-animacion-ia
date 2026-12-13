"""Urbana de una velocidad, lado de la transmisión hacia -Z."""
from taller import *
from scipy.optimize import brentq
VISTAS=[(10,8),(53,12),(-37,35)]
PAPEL=dict(tam=(2340,1800),lado=2140,grosor=1.12)
R=344
A=np.array([-520.,R,0])
B=np.array([520.,R,0])
PASO=12.7
P,Q=[PASO/(2*np.sin(pi/k)) for k in (48,18)]
# 26 intervalos en el plato, 8 en el piñón y 33 en cada tramo libre.
ALFA=pi*26/48
GAMMA=pi*(1-8/18)
dy=P*np.sin(ALFA)-Q*np.sin(GAMMA)
D=np.sqrt((PASO*33)**2-dy**2)+Q*np.cos(GAMMA)-P*np.cos(ALFA)
C=A+np.array([np.sqrt(D**2-62**2),-62,0])
S=C+[-157,513,0]
J=np.array([352.,701,0])
U=unit(np.array([-.31,1.,0]))
T=J+U*167
E=J+U*245+X*87
V=unit(S-C)
ZCAD=-48
GIRO=-12
CAIDA=10
BIELA=170*(np.cos(1.79)*X-np.sin(1.79)*Y)

def rueda(o,b,trasera):
    o.material='metal'
    j=len(o.formas)
    # Lona redondeada, asiento del talón y pista plana para la zapata.
    t=np.linspace(-.25*pi,1.25*pi,28)
    sec=np.c_[325+19*np.sin(t),19*np.cos(t)]
    def aro_perfil(sec,peso):
        u=np.linspace(0,2*pi,361)[:,None]
        m=np.stack([sec[:,0]*np.cos(u),sec[:,0]*np.sin(u),sec[:,1]+0*u],axis=-1)
        o.superficie(m+b,peso,True)
    o.material="madera"
    aro_perfil(sec,3.18)
    for k in (-1,1):
        o.trazo(aro(b+k*19.4*Z,324,'z',360),Fino(1.12),0,k*Z)
    # Rodadura casi lisa. Unas muescas allí donde da la vuelta.
    for a in ([11,15,19,25,29,128,133,166,171,176,241,246,304,309,315] if trasera
              else [32,36,41,75,80,84,193,197,203,208,264,268,337,342,347]):
        n=rot(Z,a)
        for k in (-1,1):
            o.gesto(np.array([[337,0,16*k],[342,3,10*k],[345,8,4*k]])@n+b,Fino(1.2,.84),.23)
    o.material="metal"
    aro_perfil(np.array([[317,12],[302,12],[295,7],[294,1],[295,-7],[302,-12],[317,-12]]),2.08)
    for k in (-1,1):
        o.trazo(aro(b+k*12.8*Z,302,'z',320),Fino(1.13),0,k*Z)
    h=27 if trasera else 33
    pieza(o,b,Z,[(-h-4,15),(-h,20),(-h+5,13),(-16,10),(16,10),(h-5,13),(h,20),(h+4,15)],1.96)
    for k in [-1,1]:
        pieza(o,b,Z*k,[(h-2,23),(h+3,23),(h+4,12),(62 if trasera else 50,10)],1.82)
        h2=64 if trasera else 50
        pieza(o,b,k*Z,[(h2-2,6),(h2+16,6),(h2+17,5)],1.45)
        pieza(o,b,k*Z,[(h2+5,11),(h2+12,11),(h2+13,9)],1.81,[(1,1.1)],6)
    ang=7 if trasera else 1
    for i in range(32):
        a=i*360/32+ang
        k=1 if i%2 else -1
        b0=b+X@rot(Z,a+(-1 if i%4<2 else 1)*67.5)*20+k*h*Z
        b1=b+X@rot(Z,a)*296
        o.trazo([b0,b1],Fino(1.02,.9 if i%2==0 else 0.),0)
        o.trazo([b1,(b1*.968+b0*.032)],Fino(2.4),.05)
    a=ang+5.625+(202.5 if trasera else 247.5)
    n=X@rot(Z,a)
    pieza(o,b,n,[(267,3.5),(275,4),(276,3),(296,3.1)],1.6,[(1,1)])
    return j

def s_dist(p):
    return np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]

def transmision(o):
    o.material='metal'
    c=C+Z*ZCAD
    a=A+Z*ZCAD
    pieza(o,A,-Z,[(32,23),(36,27),(51,26),(54,18)],1.95,[(2,1)])
    pieza(o,a,Z,[(-2,Q-2),(2,Q-2)],1.64)
    pieza(o,C,Z,[(-75,11),(-59,14),(-35,16),(35,16),(56,12),(75,11)],1.7)
    pieza(o,C,Z,[(-36,23),(-33,24),(33,24),(36,23)],2.35)
    # Corona calada, cinco brazos y tornillería de la araña.
    banda(o,c,'z',P-9,6,1.73)
    for i in range(5):
        m=rot(Z,72*i-38)
        q=Dibujo()
        q.material='metal'
        perfil(q,(0,0,0),'z',[(0,-21),(26,-16),(66,-8),(88,-12),(88,12),(66,8),(26,16),(0,21)],6,1.8)
        o.juntar(mover(q,m,c))
        pieza(o,c+72*X@m,-Z,[(3,5.6),(7,5.6),(8,4)],1.58)
    pieza(o,c,-Z,[(1,23),(10,22)],2)
    # Cada cuerda sobre el círculo de paso mide lo mismo que un eslabón recto.
    beta=np.arctan2(*(C-A)[1::-1])
    def vuelta(b,r,u,v,n):
        t=np.linspace(beta+u,beta+v,n+1)
        return b+r*np.c_[np.cos(t),np.sin(t),0*t]
    p=vuelta(c,P,-ALFA,ALFA,26)
    q=vuelta(a,Q,GAMMA,2*pi-GAMMA,8)
    eslabones=np.vstack([p,np.linspace(p[-1],q[0],34)[1:-1],q,np.linspace(q[-1],p[0],34)[1:-1]])
    marcha=cerrado(np.linspace(eslabones,np.roll(eslabones,-1,0),5,axis=1,endpoint=False).reshape(-1,3))
    o.tubo(marcha,4.65+.51*np.cos(2*pi*s_dist(marcha)/PASO),1.14,14,Z)
    for i,b in enumerate(eslabones):
        o.trazo([b-Z*5.3-X*.45,b-Z*5.3+X*.45],Fino(1.82),0,-Z)
        if i%2==0:
            j=unit(eslabones[(i+1)%100]-b)
            l=np.cross(j,Z)
            for k in [-1,1]:
                o.trazo([b+u*j+k*r*l-Z*4.5 for u,r in [(-3,2),(0,4),(6.35,3),(12.7,4),(16,2)]],
                       Fino(1.04),.17,-Z)
    ejes_pedales=[]
    for k in [-1,1]:
        b=C-k*BIELA
        n=unit(-k*BIELA)
        q=C+k*70*Z
        f=np.array([0,15,40,140,158,170])
        o.tubo(q+f[:,None]*n,[17,18,13,10,12,12],2.35,24,Z)
        pieza(o,q,k*Z,[(-14,20),(20,20),(22,13),(23,12)],1.84,[(2,1.21)])
        ejes_pedales.append(len(o.formas))
        pieza(o,b,k*Z,[(60,11),(81,12),(88,8),(173,8)],1.85,[(1,1.16)])
        for j in [-1,1]:
            o.caja(b+j*34*X+135*k*Z,(14,21,96),3,2.1,1.1)
            o.caja(b+(j*41.5)*X+135*k*Z,(2,11,59),1,1.53,0)
        for v in (95,175):
            o.caja(b+k*v*Z,(61,18,12),2,1.92,0)
    return marcha,eslabones,ejes_pedales

def cuadro(o):
    o.material='metal'
    tubo(o,C,T-126*U,18.2,2.88)
    tubo(o,S,T-9*U,14.8,2.72)
    tubo(o,C,S+25*V,15.8,2.7)
    pieza(o,J,U,[(12,19),(21,23),(32,22),(38,19),(161,19),(169,22),(180,21),(186,16)],
          2.35,[(2,1.3),(4,1.3),(6,1.4)])
    for k in [-1,1]:
        p=A+k*64*Z
        # Las vainas se ciñen al plato y abren a la altura del neumático.
        o.tubo(curva([p,C+[-235,33,40*k],C+[-136,20,32*k],C+[-83,12,29*k],C+21*Z*k]),
               np.linspace(7.4,10.2,72),2.38,18,Z)
        o.tubo(curva([p,A+[93,155,56*k],A+[200,335,33*k],S+[0,0,k*11]]),
               np.linspace(7,9.5,72),2.22,18,Z)
        perfil(o,p,'z',[(-19,-11),(26,-8),(40,13),(25,15),(17,37),(4,25),(-18,12)],6,1.93)
    pieza(o,S,V,[(20,18),(35,18),(36,14),(140,13),(145,18),(154,17)],2.3,[(1,1.23),(3,1.4)])
    tubo(o,S+V*27-20*X-21*Z,S+V*27-20*X+21*Z,6,1.87)
    # Sillín ancho atrás, nariz redonda, rieles a la tija.
    b=S+149*V
    for k in (-1,1):
        o.tubo(curva([b-78*X+k*45*Z+31*Y,b-53*X+19*k*Z+4*Y,b+k*19*Z,b+71*X+k*18*Z+6*Y,
                       b+108*X+k*9*Z+29*Y]),4.1,1.75,12,Z)
    pieza(o,b,Z,[(-27,13),(27,13)],1.74)
    o.material='tela'
    sec=[(-114,64,2,2),(-111,62,11,33),(-95,56,24,67),(-69,52,29,77),
         (-26,48,24,66),(22,46,19,41),(70,45,17,27),(125,46,18,24),(143,45,15,18),(154,43,3,3)]
    from scipy.interpolate import PchipInterpolator
    x,y,h,w=PchipInterpolator(np.arange(len(sec)),sec)(np.linspace(0,len(sec)-1,142)).T[:,:,None]
    t=np.arange(60)*pi/30
    pts=b+np.stack([x+0*t,y+h*np.sin(t),w*np.cos(t)],axis=-1)
    o.superficie(pts,2.95,True,True)
    for i in (34,56):
        o.trazo(pts[3:-4,i]+Z*np.sign(np.cos(t[i]))*1.45,1.4,.1)
    for i in [18,22,28]:
        o.trazo(pts[i,25:33]-2*Z,1.64,.27)
    # Se saltó la pintura donde se apoya el candado y junto al eje del pedal.
    for dist,shift,size in [(210,-3,29),(221,3,12),(456,5,39)]:
        u=unit(T-126*U-C)
        normal=unit(np.cross(u,Z))
        pts=[C+(dist+x*size)*u+normal*(shift+y)-Z*np.sqrt(19.7**2-(y+shift)**2)
               for x,y in [(0,0),(.43,-2),(.37,0),(.95,3),(.62,2),(1,6),(.32,3),(0,0)]]
        o.trazo(pts,1.24,.1,-Z)
    for i in [52,56]:
        o.gesto([C+v*V-16.7*Z+d*X for v,d in [(i,-7),(i+22,-3),(i+42,3)]],1.37)
    # Dos abrazaderas para la funda del freno trasero.
    for t in (.22,.83):
        n=unit(T-9*U-S)
        p=S+t*(T-9*U-S)
        pieza(o,p,n,[(-4,16.7),(4,16.7)],1.65)
        tubo(o,p+12*Y-6*Z,p+29*Y-7*Z,3.6,1.4)
        tubo(o,p+29*Y-7*Z-6*n,p+29*Y-7*Z+6*n,5,1.5)


def freno(o,b,p):
    o.material='metal'
    n=unit(p-b)
    u=n@rot(Z,-90)*(1 if b[0]>0 else -1)
    # Las zapatas siguen la pista del rin. Puente y pivote por encima de la cubierta.
    h=b+365*n
    tubo(o,h-u*20,h+u*35,7.5,1.9)
    pieza(o,h,u,[(31,10),(36,9),(39,6)],1.65)
    for k in (-1,1):
        desp=(26+5*k)*u
        centro=b+n*308+17.5*k*Z+desp
        barra(o,centro-23*u,centro+23*u,12,8,3,1.67)
        tubo(o,centro,centro+k*20*Z,4,1.34)
        p0=b+310*n+29*k*Z
        m=curva([p0,b+342*n+34*k*Z,b+361*n+26*k*Z,h,h+12*n-28*k*Z])
        o.tubo(m+desp,5.5,1.82,16,u)
    fin=h+31*u+12*n+28*Z
    ancla=h+21*u+12*n-28*Z
    tubo(o,fin,fin+14*n,5,1.6)
    o.trazo([fin+11*n,ancla,ancla-14*Z-4*n],1.45,0)
    return fin+13*n

def direccion(o):
    o.material='metal'
    for k in [-1,1]:
        p=B+k*50*Z
        o.tubo(curva([p,p+[-37,41,-5*k],p+[-88,164,-10*k],J+[17,-72,34*k],J+34*k*Z]),
               np.linspace(8,14.1,72),2.53,24,Z)
        perfil(o,p,'z',[(-16,-12),(4,-11),(12,5),(-12,35),(-24,24)],6,1.9)
    pieza(o,J,Z,[(-45,11),(-34,16),(0,17),(34,16),(45,11)],2.15)
    pieza(o,J,U,[(-10,15),(21,18),(24,15),(237,13),(246,15),(254,12)],2.12,[(4,1.43)])
    tubo(o,J+U*238,E,14,2.34)
    pieza(o,E,Z,[(-22,17),(22,17)],2.1,[(1,1.3)])
    manos=[]
    topes=[]
    for k in (-1,1):
        g=E+Y*57-X*51+Z*166*k
        e=unit(Z*k-X*.22+Y*.04)
        p=curva([E,E+49*k*Z,E+[-8,21,83*k],E+[-30,48,117*k],g,g+e*126])
        o.tubo(p,11.2,2.28,24,Y)
        topes.append(len(o.formas))
        pieza(o,g,e,[(4,17),(12,16),(45,15.7),(102,16),(120,17),(125,18),(128,14)],
              2.62,[(1,1.13),(4,1.2)])
        pieza(o,g,e,[(-28,14),(-15,15),(-10,12)],1.85)
        a=g-20*e
        tubo(o,a,a+[44,-19,0],10.5,2)
        f=a+[40,-16,0]
        pieza(o,f,Y,[(-12,8),(10,8)],1.92)
        o.tubo(curva([f,f+[13,-10,k*18],g+[49,-38,k*34],g+[37,-43,81*k],g+[38,-40,k*103]]),
               np.linspace(6.4,4.4,72),1.98,18,Y)
        manos.append(f-e*13)
        tubo(o,f,f-e*15,5.2,1.67)
        for j in ([67,74,82,88,95,102] if k<0 else [101,110]):
            o.gesto([g+(j+i)*e+y*Y+z*X for i,y,z in [(0,-8,-16),(1,6,-16),(2,16,-8),(4,17,4),(6,10,15)]],1.28)
    tim=E+[0,0,-52]
    tubo(o,tim,tim+31*Y,7,1.75)
    pieza(o,tim,Y,[(20,25),(24,26),(32,24),(40,18),(44,7),(46,4)],2.29,[(1,1.26)])
    tubo(o,tim+24*Y-19*Z,tim+[20,25,-36],4,1.63)
    return manos,topes

def modelo(giro_manubrio=GIRO):
    o=Dibujo()
    d=Dibujo()
    i=rueda(o,A,True)
    rueda(d,B,False)
    cuadro(o)
    cadena,eslabones,ejes_pedales=transmision(o)
    m=rot(U,giro_manubrio)
    def gira(p):
        return (p-J)@m+J
    puños,topes=direccion(d)
    fr=gira(freno(d,B,J))
    inicio=len(o.formas)
    o.juntar(mover(d,m,J-J@m))
    puente=A+365*unit(S-A)
    tubo(o,puente-35*Z,puente+35*Z,9,1.89)
    tr=freno(o,A,puente)
    t1,t2=[S+t*(T-9*U-S)+[0,29,-7] for t in (.22,.83)]
    o.tubo(curva([gira(puños[1]),gira(puños[1])+[52,-34,-76],T+[145,2,71],
                    fr+[29,62,44],fr]),2.71,1.52,12,Z)
    o.tubo(curva([gira(puños[0]),gira(puños[0])+[22,-31,79],T+[124,-13,-100],T+[42,26,-82],
                   t2]),2.65,1.54,12,Y)
    o.tubo([t2,t1],2.55,1.43,12,Y)
    o.tubo(curva([t1,S+[-19,34,-28],tr+[-43,55,-23],tr]),2.61,1.53,12,Z)
    # Girar el conjunto sobre dos ejes hasta que ambos neumáticos toquen el suelo.
    r=rot(X,CAIDA)
    atras=o.formas[i][0]@r
    delante=o.formas[inicio][0]@r
    def suelo(a):
        n=rot(Z,a)[:,1]
        return min(atras@n)-min(delante@n)
    r=r@rot(Z,brentq(suelo,-7,7))
    v=nube(o)@r
    pos=np.array([0,-min(atras@(rot(X,CAIDA).T@r)[:,1]),-v[:,2].max()])
    o.controles=dict(ejes_pedales=ejes_pedales,puño=inicio+topes[1],llantas=(i,inicio),cadena=cadena,eslabones=eslabones,
            rigido=r,origen=pos,manubrio=gira(E),rueda=gira(B),eje=gira(Z+J)-J,
            pedales=[C-k*BIELA+k*135*Z for k in (-1,1)])
    return mover(o,r,pos)
