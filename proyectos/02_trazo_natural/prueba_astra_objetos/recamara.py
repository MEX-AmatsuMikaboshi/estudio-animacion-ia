"""Piezas originales. En milímetros, Y hacia arriba, cabecera al fondo (+Z)."""
from tinta import Dibujo, anillo, aro, curva, giro, np, pi

def gauss(t):
    return np.exp(-t*t)

def veta(o,origen,eje,lateral,largo,alto=1.,peso=1.15):
    def hacer(pts,w):
        v=curva(pts)
        o.trazo(origen+v[:,0,None]*largo*np.array(eje)+v[:,1,None]*alto*np.array(lateral),w,.38)
    hacer([(0,0),(.34,1),(.59,4),(.75,3.1),(1,2.7)],peso)
    hacer([(.19,-2),(.31,-2.1),(.59,.3),(.75,.4)],peso*.91)

def madera_cama(o,v):
    # Dos costados abrazan la base del colchón. Los apoyos traseros suben hasta la cabecera.
    for s in (-1,1):
        o.caja((s*737,247,1),(40,193,1900),6)
        o.caja((s*714,100,-904),(79,200,83),9)
        o.caja((s*751,509,998),(79,1018,80),9)
        o.caja((s*751,1014,998),(91,28,95),9,2,1.25)
        o.caja((s*751,989,998),(83,16,84),6,1.8,0)
        veta(o,(s*790.6,587,995),(0,1,0),(0,0,1),221,1.8)
    o.caja((0,247,-945),(1516,194,44),6)
    o.caja((0,186,-969),(1492,26,9),3,1.9,0)
    o.caja((0,526,995),(1437,122,44),5)
    # Dos paños delgados y una traviesa central, bajo un remate suavemente arqueado.
    for s in (-1,1):
        o.caja((s*361,773,1000),(709,420,26),5,2,0)
        o.caja((s*673,762,979),(52,354,34),5,2,1.3)
        for y in (608,844):
            o.trazo(aro((s*673,y,961),8,'z'),1.45,0)
        if s>0:
            veta(o,(s*205,815,986.9),(s,0,0),(0,1,0),352,2.2)
    o.caja((0,750,977),(47,365,34),6,2.25,1.36)
    def arco(p):
        p[...,1]+=52*np.cos(p[...,0]/1470*pi)
        return p
    o.caja((0,936,981),(1446,122,63),10,2.5,1.68,deformar=arco,div=44)
    o.caja((0,1007,980),(1440,24,88),8,2.2,1.3,deformar=arco,div=50)
    for a,b,h in ((-701,-350,898),(-285,525,898),(553,705,898),(-600,-272,976)):
        x=np.linspace(a,b,56)
        o.trazo(np.c_[x,h+52*np.cos(x/1470*pi),x*0+949.4],1.22,.23)
    veta(o,(-455,229,-967.2),(1,0,0),(0,1,0),280,2.)

def colchon(o):
    # Colchón encajado. El ribete queda dentro de la zona que más sobresale.
    perfil=[(284,34),(302,12),(353,8),(409,1),(460,0),(507,4),(528,12),(542,28),(548,65)]
    anillos=[]
    for y,b in perfil:
        u=anillo(1450-2*b,1916-2*b,max(35,96-b),16,30)
        x,z=u.T
        anillos.append(np.c_[x,y-6*gauss((z-554)/138)*gauss((abs(x)-720)/140),z])
    o.superficie(anillos,2.5,True,True)
    o.trazo(np.vstack([anillos[5],anillos[5][0]]),1.9,0)
    for s in [-1,1]:
        o.gesto([(s*721,503,641),(s*724,473,624),(s*725,453,614)],1.38,(0,.55))

def almohada(o,s,v):
    # Una funda se recarga más que la otra. Unión de caras en el vivo perimetral.
    def pos(u,t,cara=1):
        u,t=np.broadcast_arrays(np.asarray(u),np.asarray(t))
        k=(u*t)**4
        x=349*u*(1-.062*t*t+.038*k)+12*t*t-12*gauss((t+.48)/.28)*u**5
        z=223*t*(1-.106*u*u+.096*k)+8*np.sin(4*u+1)*t**3
        if v>1:
            x+=8*np.sin(4*t+.5)*u**5
            z+=(-15*gauss((u-.46*s)/.15)+11*gauss((u+.7*s)/.23))*t**4
        margen=np.sqrt(np.maximum(0,(1-u*u)*(1-t*t)))
        borde=604+35*t+19*t*t+12*k+9*u*s+8*np.sin(u*5+t)
        if s<0:
            borde+=45*(t+.82)**2/2+14*np.sin(u*6+1.3)*t*t
            z*=.92
        else:
            borde-=21*gauss((u-.4)/.54)*gauss((t+.83)/.4)
            borde+=18*gauss((u+.71)/.14)*gauss((t+.97)/.38)
            z+=16*gauss((u+.47)/.46)*gauss((t+.87)/.48)
        alza=159 if s<0 else 107
        h=borde+alza*margen**.81
        h-=(44 if s<0 else 68)*gauss((u-.12*s)/.43)*gauss((t+.03)/.56)
        h+=15*np.sin(9*u+1)*gauss((t-.88)/.17)*margen
        h-=18*gauss((u-.69*s+.22*t)/.062)*gauss((t+.75)/.38)*margen
        if cara<0:
            h=np.maximum(548,borde-143*margen**.77)
        p=np.stack([x,h,z],axis=-1)
        return p@giro(-8 if s==1 else 3)+[s*350,0,734 if s<0 else 652]
    a=np.sin(np.linspace(-pi/2,pi/2,89))
    u,t=np.meshgrid(a,a)
    for cara in (1,-1):
        o.superficie(pos(u,t,cara),2.6)
    for k in (-1,1):
        o.trazo(pos(a,k),1.7,.07)
        o.trazo(pos(k,a),1.6,.08)
    def gesto(pts,w=1.5):
        o.trazo(pos(*curva(pts).T),w*1.19,.34)
    # Costura lateral de la funda, rota por las arrugas y la presión.
    for t0,t1 in ((-.71,-.56),(-.34,.08),(.37,.62)):
        uu=np.linspace(t0,t1,62)
        o.trazo(pos(s*(.81+.025*np.sin(4*uu)),uu),1.44,.14)
    for u0 in (-.71,.54):
        for e in ((0,.027,.049) if u0*s<0 else (0,.038)):
            a0=u0+e
            o.trazo(pos(a0+np.linspace(0,.048-e*.4,12),np.linspace(-.999,-.955-e*.6,12),-1),1.42,.24)
    for k in (-1,1):
        gesto([(.97*k,-.92),(.81*k,-.86),(.66*k,-.68),(.47*k,-.58)],1.75)
        gesto([(.92*k,.88),(.85*k,.71),(.67*k,.54)],1.58)
    gesto([(.18,-.996),(.31,-.91),(.40,-.77)],1.55)
    gesto([(-.95,-.52),(-.72,-.47),(-.46,-.26)],1.64)
    if s>0:
        gesto([(-.38,.47),(-.2,.28),(.12,.24),(.41,.34),(.69,.61)],1.7)
        gesto([(.33,.21),(.51,.18),(.78,.28)])
        gesto([(.86,-.93),(.67,-.91),(.49,-.86)])
    else:
        gesto([(-.52,.92),(-.48,.73),(-.37,.46)])
        gesto([(-.17,.47),(-.29,.21),(-.27,.11)])

def cobija(o,v):
    # Coordenadas sobre la tela extendida. La longitud que supera un canto se gasta
    # primero en la vuelta redonda y después en la caída, también en diagonal.
    def anchos(z,signo):
        return 1046+signo*33+42*np.sin(z/258+1)+29*gauss((z+755)/169)
    def cab(x):
        return 309+61*np.sin(x/310)-132*gauss((x-500)/196)+42*gauss((x+589)/150)
    def vuelta(x):
        return 171+25*np.sin(x/176+.7)+97*gauss((x-439)/164)
    def pie(x):
        return -1213+52*np.sin((x+62)/273)-29*gauss((x+370)/115)+42*gauss((x-1071)/107)
    def tela(x,z,extra=0):
        x,z=np.broadcast_arrays(x,z)
        dx,dz=np.maximum(abs(x)-659,0.),np.maximum(-z-889,0.)
        d=np.hypot(dx,dz)
        co,si=dx/(d+1.e-7),dz/(d+1.e-7)
        r=115+49*(co*si)**2*4
        L=np.maximum(d-r*pi/2,0)
        a=np.minimum(d/r,pi/2)
        caida=r*(1-np.cos(a))+L
        h=574+8*gauss((z+515)/255)+11*np.sin(.008*x+.004*z)*gauss((z+139)/320)
        h+=24*gauss((z-.48*x+186)/58)*gauss((x-275)/310)
        h+=19*gauss((z+.68*x+261)/73)*gauss((x+467)/312)
        h-=8*gauss((x+95)/186)*gauss((z+390)/393)
        # Pliegues verticales en los puntos donde sobra paño. Los de la esquina
        # se abren en abanico. No hay desplazamientos aleatorios.
        lateral=(30*gauss((z+529+L*.14)/85)+22*gauss((z-98-L*.27)/72)
                 -11*gauss((z+415+L*.34)/67)+10*np.cos(z/126))
        frontal=(16*gauss((x+408-L*.21)/62)+26*gauss((x-288+L*.18)/145)
                 +25*gauss((x+578+L*.15)/48)-12*gauss((x+300)/91))
        esquina=(2*co*si)**3*(36*np.cos(9*(co-si)+x/480)+31)
        ondula=(lateral*co+frontal*si+esquina)*(1-np.exp(-(d/129)**2))
        rad=(r+extra)*np.sin(a)+L*.10+ondula
        y=h-caida+extra*np.cos(a)+.19*ondula
        return np.stack([np.sign(x)*(np.minimum(abs(x),659)+rad*co),
                         y,np.maximum(z,-889)-rad*si],axis=-1)
    def lienzo(u,t,solapa=False):
        u,t=np.broadcast_arrays(u,t)
        x=u*1024
        for _ in range(3):
            z=cab(x)-t*(vuelta(x) if solapa else cab(x)-pie(x))
            x=u*anchos(z,np.sign(u))
        z=cab(x)-t*(vuelta(x) if solapa else cab(x)-pie(x))
        if not solapa:
            # Los dos extremos del pie se redondean al coser la bastilla.
            x=x-34*u**46*t**66
            z=z+28*u**54*t**44
        grosor=0
        if solapa:
            grosor=13+14*np.sqrt(np.maximum(0,np.sin(t*pi)))+9*gauss((x-454)/177)
        return tela(x,z,grosor)
    u=np.linspace(-1,1,355)
    t=np.linspace(0,1,264)
    o.superficie(lienzo(*np.meshgrid(u,t)),2.94)
    o.superficie(lienzo(*np.meshgrid(u,np.linspace(0,1,32)),True),2.65)
    # Unión redonda en la vuelta.
    a=np.linspace(0,pi,14)[:,None]
    # Las dos orillas del dobladillo siguen la misma curva.
    xu=anchos(cab(u*1024),np.sign(u))*u
    o.superficie(tela(xu,cab(xu)+10*np.sin(a),.5*(1-np.cos(a))*(13+9*gauss((xu-454)/177))),2.5)
    def linea(pts,peso=1.72):
        x,z=curva(pts,100).T
        x=np.clip(x,-anchos(z,-1)+3,anchos(z,1)-3)
        z=np.maximum(z,pie(x)+5)
        o.trazo(tela(x,z),peso,.33)
    o.trazo(lienzo(u,1,True),2.,.035)
    for a,b in [(-.995,-.61),(-.53,.05),(.16,.71),(.74,.99)]:
        uu=np.linspace(a,b,68)
        o.trazo(lienzo(uu,.88,True),1.43,.13)
    for k in (-1,1):
        o.trazo(lienzo(k*.981,t),1.65,.025)
        o.trazo(lienzo(.981*k,np.linspace(0,1,64),True),1.5,.02)
        for z,c in [(-529,1),(86,-1)]:
            linea([(k*559,z+112*c),(k*693,z+34*c),(k*810,z+16*c),(k*965,z-12*c)])
        linea([(k*846,-723),(k*934,-697),(k*1026,-674)],1.59)
        linea([(k*668,-917),(k*749,-986),(k*816,-1132),(k*862,-1199)],2.69)
        linea([(k*764,-891),(k*904,-940),(k*1041,-1009)],2.32)
        linea([(k*611,-943),(k*649,-1072),(k*642,-1195)],1.68)
        if k>0:
            linea([(k*604,-897),(k*693,-986),(k*734,-1086)],1.71)
        else:
            linea([(-731,-1205),(-732,-1152),(-722,-1119)],1.72)
    o.trazo(lienzo(u,.987),1.55,.015)
    linea([(-557,-860),(-492,-910),(-410,-971),(-364,-1160)],2.05)
    linea([(-516,-962),(-436,-1045),(-417,-1154)],1.5)
    linea([(261,-1175),(287,-1109),(348,-958),(388,-913)])
    linea([(-623,78),(-563,36),(-378,-37),(-279,-145)],1.86)
    linea([(-582,28),(-490,-20),(-411,-34)],1.42)
    linea([(467,-47),(336,-82),(255,-99),(74,-192)],2.1)
    linea([(437,-58),(334,-133),(289,-182)],1.55)
    linea([(647,-586),(568,-601),(512,-670)],1.72)
    linea([(59,-119),(114,-101),(185,-84)],1.35)
    linea([(-311,-254),(-209,-326),(-48,-357),(12,-384)],1.28)
    linea([(-954,-411),(-865,-382),(-796,-385)],1.38)
    for k in (-1,1):
        for i in (0,1,2,4):
            u0=.74*k-i*.012
            o.trazo(lienzo(np.linspace(u0,u0-.019,28),np.linspace(.138,.172-.003*i,28)),1.61,.25)
    # El par de franjas cuenta dónde cambia de dirección la tela.
    for z,peso in [(-831,2.06),(-798,1.42)]:
        xs=np.linspace(-anchos(z,-1),anchos(z,1),270)
        o.trazo(tela(xs,z+33*np.sin(xs/265)+18*gauss((xs+515)/104)),peso,.006)
    for k in (-1,1):
        for a,b,c in [(0.54,.38,-.034),(.61,.21,.052),(.24,.58,.045)]:
            h=np.linspace(0,b,60)
            o.trazo(lienzo(k*(a+h*c/b),h,True),1.55,(.12,.55))

def cama(v=3):
    o=Dibujo()
    madera_cama(o,v)
    colchon(o)
    for s in (-1,1):
        almohada(o,s,v)
    cobija(o,v)
    return o

def libro(o,x,y,z,w,h,d,ang,marca=False):
    a=Dibujo()
    for k in (1.5,h-1.5):
        a.caja((0,k,0),(w,3,d),2,1.93,0)
    a.caja((0,h/2,0),(w-5,h-6,d-6),2,1.62,1.12)
    a.caja((-w/2+1,h/2,0),(6,h-3,d-1),2.8,1.72,0)
    for x1,x2,altura in [(-.47,.19,.41),(-.38,.04,.59),(.19,.46,.67)]:
        a.gesto([(w*x1,h*altura,-d/2+3),(w*(x1+x2)*.5,h*altura+.33,-d/2+3),
                 (w*x2,h*altura-.38,-d/2+3)],.98,.22)
    a.gesto([(-w/2+12,h,-d*.49),(-w/2+11,h,-d*.12),(-w/2+11,h,d*.46)],1.45,.15)
    for j in (0,3,6):
        a.trazo([(w/2-2.4,7+j,d*.15),(w/2-2.4,8.5+j,-d*.41+j*8)],1.,.25)
    if marca:
        pts=curva([(18,h*.4,-d/2+4),(17,h*.4,-d/2-3),(14,h*.4-3,-d/2-12),
                   (8,h*.4-17,-d/2-17),(4,h*.4-29,-d/2-17)])
        a.superficie([pts,pts+[9,0,0]],1.67)
    o.juntar(a,(x,y,z),ang)

def lentes(o):
    # Acetato redondeado y dos patillas dobladas. El hueco no oculta lo que hay detrás.
    a=Dibujo()
    for k in (-1,1):
        q=anillo(54,39,13,18,9)
        x,z=q.T
        marco=np.c_[k*(x*(1+.056*z/20)+33),6-.13*z+.002*x*x,z-1.5*np.sin((x+27)/54*pi)]
        a.tubo(np.vstack([marco,marco[0]]),1.6+.55*np.r_[z,z[0]]/19,1.56,18,eje=(0,1,0))
        a.caja((k*60,9,10),(6,7,6),1,1.6,1.07)
        a.trazo(aro((k*60,12.55,10),1.11),.92,0)
        patilla=curva([(k*61,9,10),(k*59,14,10),(k*43,14,8),(k*4,15,k*3),
                       (-k*35,15,-k*4),(-k*47,12,-k*9),(-k*55,11,-k*14)],68)
        patilla[:,1]+=k*np.linspace(0,3,len(patilla))
        a.tubo(patilla,np.interp(np.arange(68),[0,14,36,55,65,67],[2,1.37,1.43,2.24,2,1]),1.58,eje=(0,0,1))
    a.tubo(curva([(-7,5,5),(-4,5.5,8),(3,5.5,8),(7,5,5)],27),1.54,1.58,eje=(0,1,0))
    o.juntar(a,(88,532.7,-54),-9)

def buro(v=3):
    o=Dibujo()
    # Los cuatro montantes comparten los rebajos de los costados y del cajón.
    for s in (-1,1):
        for k in (-1,1):
            def afinar(p):
                f=np.clip((-p[...,1]-146)/96,0,1)
                p[...,0]*=1-.24*f
                p[...,2]*=1-.24*f
                return p
            o.caja((s*206,253,k*174),(42,506,42),5,2.65,1.68,deformar=afinar,div=6)
        o.caja((s*208,315,0),(19,360,312),3.2,2.4,1.18)
        for h in (140,475):
            o.caja((s*219,h,0),(12,45,310),3.2,2,1.3)
        if s<0:
            veta(o,(s*217.6,197,-107),(0,1,0),(0,0,1),169,1.,1.1)
    o.caja((0,307,177),(388,369,24),4,2,0)
    o.caja((0,126,0),(418,23,366),4,2.3,1.7)
    o.caja((0,109,-177),(374,26,23),4,2.3,1.7)
    o.caja((0,335,-170),(371,27,41),3,2.4,1.4)
    o.caja((0,425,-171),(362,143,45),6,2.65,1.7)
    o.caja((0,500,0),(369,8,385),3,2.18,0)
    o.caja((0,519,0),(484,30,419),13,2.8,1.82,bisel=6)
    for s in (-1,1):
        o.torno(s*52,0,[(0,9),(3,10),(6,9),(7,6),(18,5.8)],2.12,[(2,1.45)],
                transformar=lambda p: np.stack([p[...,0],424+p[...,2],-193-p[...,1]],axis=-1))
    camino=curva([(-52,424,-204),(-52,424,-210),(-49,424,-217),(-38,424,-220),(0,424,-223),
                  (38,424,-220),(49,424,-217),(52,424,-210),(52,424,-204)],84)
    o.tubo(camino,np.interp(np.abs(camino[:,0]),[0,32,48,52],[7.4,6.6,5.4,5.1]),2.45,eje=(0,1,0))
    o.gesto([(-39,428,-224.9),(-23,428,-227.3),(17,428,-228.1)],1.28)
    veta(o,(-151,385,-193.6),(1,0,0),(0,1,0),164,1.1)
    veta(o,(39,465,-193.6),(1,0,0),(0,1,0),123,.73)
    if v>1:
        lentes(o)
        for k in (-1,1):
            for r,a,b in [(6,15,254),(9,132,352)]:
                o.trazo(aro((k*217.63,323,74),(r*1.52,r*.68),'x',38,a,b),1.38,.25)
            for i,h in enumerate([52,58,86]):
                o.gesto([(k*217.6,193+i*27,66+i*7),(k*217.6,264,h+8),
                         (k*217.6,330,h),(k*217.6,361,h+8),(k*217.6,422,72+i*6)],1.44,.26)
        for h in [145,474]:
            for k in (-1,1):
                o.trazo(aro((k*205,h,-195.1),4,'z'),1.59,0)
        o.gesto([(-158,481,-193.65),(-128,482,-193.65),(-88,478,-193.65),
                 (8,477,-193.65),(96,481,-193.65)],1.25,.34)
        o.gesto([(141,525,-209.6),(151,524,-209.6),(154,526,-209.6)],1.53,.21)
        for k in (-1,1):
            for dx in ((0,2,4.4,8) if k<0 else (0,3,7)):
                x=k*(176-dx)
                o.trazo([(x,494,-193.56),(x-k*4,486+dx/2,-193.56)],1.27,.12)
            for i in (0,2.8,6,11):
                o.trazo([(k*224.95,152,-148+i),(k*224.95,141+i,-141+i)],1.34,.16)
    for a,b in [(13,83),(107,184),(288,327)]:
        o.trazo(aro((-96,534.15,19),38,'y',56,a,b),1.15,.25)
    veta(o,(-204,534.12,-161),(1,0,0),(0,0,1),178,1.3)
    o.gesto([(131,528,-209.5),(140,526,-209.5),(148,526.2,-209.5)],1.38)
    libro(o,-36,137.5,-38,209,37,246,-7)
    libro(o,-46,174.5,-62,163,26,218,5,True)
    return o
