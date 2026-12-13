"""Una tira continua sobre el tubo. Cada orilla conserva su lugar al girar."""
from oficio import Dibujo, np, pi, pieza, tubo, curva
from scipy.interpolate import CubicSpline
COTA=1250
BARRA=-98
seno=np.sin

def soporte(o):
    o.material='metal'
    for k in (-1,1):
        pieza(o,(k*295,COTA,0),(0,0,-1),
            [(0,33),(6,33),(10,29),(13,22),(26,17),(76,13),(82,17),(108,18),(116,13),(119,5)],
            2.52,[(2,1.43),(4,1.57),(6,1.46)])
    tubo(o,(-295,COTA,BARRA),(295,COTA,BARRA),12.5,2.55)
    for i,j in [(-271,-161),(220,254)]:
        o.trazo([(i,COTA+7,BARRA-10.6),(j,COTA+7,BARRA-10.6)],1.3,.26)

def onda(p,c,l):
    return np.exp(-((p-c)/l)**2)

def vuelta(u,a):
    u,a=np.broadcast_arrays(u,a)
    r=16+7*onda(u,.28,.061)+4*onda(u,.34,.046)+13*onda(u,.78,.058)+5*onda(u,.60,.086)
    return np.stack([-184+395*u + 9*seno(2*pi*u),COTA+r*seno(a),BARRA+r*np.cos(a)],axis=-1)

def paño(u,t,cara=-1):
    u,t=np.broadcast_arrays(u,t)
    d=t**.69
    p=vuelta(u,pi if cara<0 else 0)
    j=u+.025*t*seno(7*u)-.037*t**2
    extra=3*onda(u,0,.017)+7*onda(u,1,.025)
    if cara<0:
        largo=641-158*u+31*seno(5*u-1.2)+40*onda(u,.89,.098)-32*onda(u,.29,.073)
        fondo=20+44*onda(j,.09,.105)-15*onda(j,.217,.042)+47*onda(j,.296,.068)
        fondo+=25*onda(j,.47,.144)+38*onda(j,.76,.085)-18*onda(j,.66,.065)
        fondo+=17*onda(j,.877,.044)+22*onda(j,.983,.052)
        fondo+=10*seno(8*t+j*18)*t**3
        dx=-26+15*seno(u*6-1.4)+7*seno(14*u)*t
    else:
        largo=663+55*u-17*seno(6*u)+24*onda(u,.15,.062)
        fondo=16+12*seno(u*20+2*d)+6*seno(u*32)-4*d
        dx=13+22*seno(5*u+.4)
    redon=7*(onda(u,0,.018)+onda(u,1,.018))*t**27
    return p+np.stack([d*dx+4*seno(6*t)*u,-t*(largo-extra)+redon,
                       cara*(d*fondo+extra*t**6)],axis=-1)

def toalla():
    o=Dibujo()
    soporte(o)
    o.material='tela'
    u=np.linspace(0,1,181)
    t=np.linspace(0,1,116)[:,None]
    rev=paño(u,t,1)
    lomo=vuelta(u,np.linspace(0,pi,37)[:,None])
    frente=paño(u,t)
    o.superficie(np.concatenate([rev[:0:-1],lomo,frente[1:]]),2.97)
    def raya(u,t,w,p=.16,cara=-1):
        o.trazo(paño(u,t,cara)+[0,0,-.32],w,p)
    raya(u,1,1.84,.004)
    raya(1,t[:,0],2.02,(.22,.01))
    for k in (1,-1):
        L=667 if k==1 else 586
        for mm,w in ((11,1.64),(49,1.37),(81,1.65),(88,1.31)):
            raya(u,1-mm/L,w,.016,k)
        for x in [.019,.981]:
            raya(x,t[:,0],1.25,(.25,.015),k)
    for a,b,y,h,v in [(.228,.184,.014,.71,.018),(.313,.37,.06,.56,-.019),
                     (.44,.412,.2,.78,.021),(.668,.678,.012,.851,-.014),
                     (.812,.863,.006,.46,-.013),(.899,.93,.26,.59,.012),
                     (.048,.083,.55,.992,-.012)]:
        f=np.linspace(0,1,103)
        raya(a+(b-a)*f+v*seno(f*pi),y+(h-y)*f,2.14,(.12,.49))
    for l in [[(.278,.19),(.284,.16),(.291,.13)],[(.262,.107),(.27,.077),(.302,.041)],
              [(.71,.064),(.736,.093),(.747,.155)],[(.72,.121),(.752,.177),(.775,.257)],
              [(.58,.836),(.514,.809),(.49,.759)],[(.527,.844),(.501,.83),(.466,.784)],
              [(.92,.848),(.897,.817),(.87,.756)],[(.27,.832),(.25,.813),(.23,.793)]]:
        raya(*curva(l).T,1.67,.4)
    for x in (.264,.301,.625,.786):
        a=np.linspace(1.53,pi,38)
        o.trazo(vuelta(x+.009*seno(a*3),a)+[0,.7,-.5],1.8,.36)
    return o
