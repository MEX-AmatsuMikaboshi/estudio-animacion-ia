"""Cuerda con cargas puntuales. Las costuras y los pliegues se trazan en el patrón de cada prenda."""
from oficio import Dibujo,curva,tubo,pieza,aro,np,pi
from scipy.interpolate import PchipInterpolator as Pchip
s=np.sin
c=np.cos
VISTAS=[(4,3),(-33,7),(30,20)]
PAPEL=dict(tam=(3200,1930),lado=2970,dist=11800,grosor=1.17)
F=1780
L=1710
H=2120
# Abscisas de las pinzas, peso relativo y ángulo que quedó al soltar el resorte.
PINZAS=[(-1462,1.2,-12),(-788,1.32,7),(-649,1.,-5),(-297,1.,13),
        (-43,.15,-14),(204,.15,8),(774,.49,10),(1154,.51,-9)]

def cuerda(x):
    x=np.asarray(x,dtype=float)
    y=H+0*x-13*(1-(x/L)**2)
    for a,m,_ in PINZAS:
        y-=.069*m*(np.minimum(a,x)+L)*(L-np.maximum(a,x))/(2*L)
    return y

def vector(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)

def b(x,l,an):
    return np.exp(-((x-l)/an)**2)

def perfil(x,v):
    return Pchip(*np.array(v).T)(x)

def tela(o,fn,u,v,m=144,n=136,w=2.93):
    t=fn(np.linspace(*u,m),np.linspace(*v,n)[:,None])
    o.superficie(t,w)
    return t

def lapiz(o,fn):
    def linea(pts,w=1.65,p=(.08,.34),suave=True):
        g=curva(pts,106) if suave else np.concatenate([np.linspace(i,j,25) for i,j in zip(pts,pts[1:])])
        o.trazo(fn(*g.T)+[0,0,-.83],w,p)
    return linea

def tender(o):
    o.material='metal'
    for k in (-1,1):
        pieza(o,(F*k,H,0),(-k,0,0),[(0,33),(4,35),(8,33),(11,16),(17,10),(39,6)],2.3,[(2,1.4)])
        o.tubo(aro((1725*k,H,0),20,'z'),4,2.1,eje=(0,0,1))
        for y in [-23,23]:
            pieza(o,(k*1772,H+y,0),(-k,0,0),[(0,4),(3,4)],1.35)
    o.material="madera"
    xs=np.unique(np.r_[np.linspace(-L,L,137),[a for a,m,g in PINZAS]])
    o.tubo(vector(xs,cuerda(xs),0),3.25,1.96,eje=(0,1,0))
    for k in (-1,1):
        n=1596 if k==1 else 1652
        p=curva([(k*1680,cuerda(1680*k),0),(1710*k,H,1),(1716*k,H,7),(1708*k,H+7,9),
                 ((n+21)*k,cuerda((n+21)*k)+2,8),(n*k,cuerda(n*k),5),((n-3)*k,cuerda(n*k)-26,6),((n-(29 if k==1 else 13))*k,H-85,17)])
        o.tubo(p,3.2,1.89,eje=(0,0,1))
        for j in range(2):
            o.tubo(aro((k*(n+2+7*j),cuerda(k*(n+2+7*j)),4),8,'x'),3.35,1.61)
    for x,_,a in PINZAS:
        # Dos palas de madera que se abren detrás del muelle.
        u=Dibujo()
        for k in (-1,1):
            def pala(p):
                p[...,2]+=k*(5.7+.17*np.maximum(0,p[...,1]+7)+1.9*b(p[...,1],-22,5))
                return p
            u.caja((0,22,0),(16,83,7),1.7,2.11,0,deformar=pala,div=26)
        u.material="metal"
        pieza(u,(-8,20,0),(1,0,0),[(0,5.2),(16,5.2)],1.55)
        u.trazo([(-5,26,-14),(-5,14,-12),(5,14,-13),(5,21,-14)],1.48,.06)
        t=np.radians(a)
        rot=np.array([[c(t),s(t),0],[-s(t),c(t),0],[0,0,1]])
        for p,_,_ in u.formas:
            p[:]=p@rot
        for p,_,_,_ in u.lineas:
            p[:]=p@rot
        o.juntar(u,(x,cuerda(x),0),0)

# Dos hojas de la misma sábana, unidas por la vuelta de arriba.
def sabana(u,t,cara=-1):
    q=u+.068*t-.048*t*t+.036*t*s(5*u+1)
    arr=-1462+674*u
    # Una bolsa de aire a la izquierda y dos quiebres muy juntos a la derecha.
    aire=94*b(q,.26,.219)-39*b(q,.102,.051)+39*b(q,.07,.05)
    aire+=43*b(q,.51,.15)-33*b(q,.745,.067)+63*b(q,.852,.074)-55*b(q,.916,.047)
    aire+=88*b(q,.42,.39)*s(3.7*t)+56*b(q,.92,.12)*t
    dx=23*t**1.73-47*t*s(3*u+1.4)+32*t**5*b(u,.04,.119)+8*s(t*7)*c(5*u)-47*t**5*b(q,.96,.105)
    ancho=25*b(q,.107,.068)-39*b(q,.27,.177)+44*b(q,.894,.096)
    largo=920+140*s(pi*u)-94*t**4*b(u,.055,.12)+ancho+41*u
    if cara>0:
        largo+=64+5*u
        dx-=38*t**2
    y=cuerda(arr)-t*largo+9*t**17*(b(u,0,.009)+b(u,1,.011))
    z=-(aire*t**.68+55*t**2)+cara*(6+20*t+41*t*b(q,.7,.19))
    return vector(arr+dx,y,z)

def colcha(o):
    u=np.linspace(0,1,201)
    t=np.linspace(0,1,141)[:,None]
    a=np.linspace(0,pi,21)[:,None]
    puente=vector(-1462+674*u,cuerda(-1462+674*u)+6*s(a),6*c(a))
    o.superficie(np.concatenate([sabana(u,t,1)[:0:-1],puente,sabana(u,t)[1:]]),3.04)
    r=lapiz(o,sabana)
    for j,w in [(.941,1.57),(.954,1.31),(.99,1.68)]:
        r([(0,j),(1,j)],w,.014)
    r([(.013,.02),(.013,1)],1.4,.04)
    r([(.987,0),(.987,1)],1.39,.02)
    for l in [
        [(0,0),(.034,.071),(.099,.14),(.232,.21),(.41,.24),(.589,.222),(.765,.166),(.922,.059),(.998,.004)],
        [(.03,.012),(.104,.086),(.202,.136),(.35,.161)],
        [(.005,.02),(.062,.192),(.09,.389),(.082,.697),(.06,.848)],
        [(.992,.002),(.908,.102),(.863,.24),(.842,.39),(.846,.48)],
        [(.975,.01),(.882,.108),(.757,.195),(.595,.266)],
        [(.993,.033),(.956,.12),(.939,.32)],
        [(.885,.991),(.839,.844),(.831,.696),(.836,.591)],
        [(.702,.985),(.688,.849),(.708,.705)],
        [(.265,.99),(.218,.929),(.172,.805),(.159,.672)],
        [(.055,.981),(.107,.87),(.114,.79)]]:
        r(l,2.35,(.035,.45))
    r([(.207,.855),(.188,.797),(.18,.714)],1.52,.39)
    r([(.827,.313),(.866,.171),(.929,.093)],1.73,.25)
    r([(.006,.02),(.033,.186),(.031,.322)],1.76,(.03,.56))
    r([(.894,.016),(.803,.068),(.742,.085)],1.76,.35)
    r([(.39,.918),(.323,.837),(.276,.688),(.259,.597)],2.05,(.46,.51))
    r([(.968,.95),(.935,.882),(.931,.826)],1.65,.27)
    r([(.062,.074),(.035,.036),(.011,.028)],1.55,.2)
    o.trazo(sabana(u,.989,1),1.65,.04)


def mezclilla(u,t,k):
    # De la costura central al costado, en cada mitad. Desde el tiro se abren las piernas.
    extrem=perfil(t,[(0,176),(.045,183),(.15,215),(.29,224),(.37,217),(.59,208),
        (.61,212 if k<0 else 206),(.66,202),(.74,206),(.93,195),(1,202)])
    centro=perfil(t,[(0,0),(.265,0),(.29,10),(.39,24),(.58,36),(.64,35),(.74,43),(.94,36),(1,42)])
    pierna=np.clip((t-.265)/.735,0,1)
    dx=15*s(t*4.6)+14*t*t+perfil(t,[(0,0),(.25,0),(.58,12),(.63,-2),(.7,8),(1,19)])*(1 if k>0 else -.46)
    x=-473+k*((1-u)*centro+u*extrem)+dx+k*24*pierna**2
    z=-6-36*t**.8-19*k*pierna-26*s(u*3.4)*np.minimum(t*5,1)*(.45+t)
    z+=t*(38*k*u+27*k*pierna-19*b(t,.65-.09*u,.038))
    z-=21*t*b(u,.08+.12*t,.15)+28*pierna*b(u,.81,.137)
    largo=815+34*k*u-25*pierna*k+12*b(u,.77,.192)*t**7
    caida=34*(1-u**2)*(1-t)**1.7
    return vector(x,cuerda(-473+k*176*u)-largo*t-caida,z)

def jeans(o):
    t=np.unique(np.r_[np.linspace(0,1,139),.265])[:,None]
    u=np.linspace(0,1,82)
    for k in (-1,1):
        o.superficie(mezclilla(u,t,k),3.02)
    for k in [-1,1]:
        fn=lambda u,t:mezclilla(u,t,k)
        r=lapiz(o,fn)
        for v,w in [(.043,2.22),(.035,1.23),(.113,2.16),(.971,1.97),(.98,1.27)]:
            r([(0,v),(1,v if v!=.113 else .078)],w,0)
        r([(.043,.046),(.035,.236),(.055,.319),(.032,.49),(.053,.672),(.041,.996)],1.41,.013)
        r([(.955,.051),(.971,.306),(.945,.46),(.97,.68),(.932,.993)],1.7,.014)
        # Canesú, costura cargada, presilla y bolsa de cinco lados.
        y=.139 if k<0 else .129
        bolsa=[(.163,y),(.825,y-.022),(.793,y+.094),(.505,y+.134),(.199,y+.116),(.163,y)]
        r(bolsa,2.26,0,False)
        r([(.166,y+.017),(.821,y-.005)],1.57,.015)
        r([(.205,y+.061),(.447,y+.074),(.542,y+.06),(.611,y+.059),(.763,y+.046)],1.68,.12)
        r([(.569,.005),(.644,.004),(.67,.06),(.6,.061),(.569,.005)],1.97,0,False)
        r([(.998,.004),(.882,.022),(.762,.027)],1.71,(.07,.42))
        r([(.055,.273),(.172,.293),(.483,.314)],2.25,(.02,.59))
        if k<0:
            r([(.968,.588),(.616,.606),(.304,.65),(.648,.64)],2.37,.32,False)
            r([(.91,.654),(.56,.67),(.354,.701)],1.98,.34,False)
            r([(.794,.977),(.67,.881),(.698,.751)],1.89,(.03,.61))
            r([(.056,.79),(.15,.814),(.299,.82)],1.6,.28)
        else:
            r([(.07,.636),(.305,.65),(.555,.691)],2.29,.35,False)
            r([(.948,.516),(.712,.567),(.567,.566)],1.84,.26,False)
            r([(.05,.316),(.245,.367),(.36,.46)],1.95,.42)
            r([(.946,.89),(.681,.915),(.556,.944)],1.86,.36,False)
    o.trazo(mezclilla(0,np.linspace(.001,.273,71),1)+[0,0,-1],2.49,.02)

def calcetin(o,centro,j):
    # Del puño al talón y de ahí a la puntera redonda.
    iz=[(-42,16),(-40,54),(-39,89),(-41,115),(-54,159),(-53,181),(-31,197),
        (14,218),(62,244),(95,249),(116,241),(130,227)]
    de=[(38,10),(40,48),(33,92),(36,106),(51,120),(75,136),(104,154),
        (128,173),(137,190),(138,207),(136,217),(130,227)]
    def f(u,t):
        n=np.linspace(0,1,len(iz))
        def cont(arr):
            return Pchip(n,arr)(t)
        x,y=np.moveaxis(cont(iz)*(1-u[...,None])+cont(de)*u[...,None],-1,0)
        x+=7*t*s(6*t)+j*14*s(t*4)
        y-=(14+2.6*(.53-u))*b(u,.525,.224)*(1-t)**8
        z=-5-24*t+15*s(5*t)*s(4*u)*t*(1-t)+j*24*t**1.7
        return vector(centro+x-29*j*t*t,cuerda(centro)-y*(1+j*.085)-j*35*t*u*(1-t),z)
    tela(o,f,(0,1),(0,1),66,84,2.93)
    r=lapiz(o,f)
    for v in (.048,.083,.147):
        r([(0,v),(1,v)],1.58,.03)
    r([(0,.312),(.22,.366),(.317,.44),(.33,.542)],1.79,.03)
    r([(0,.742),(.392,.696),(.726,.642),(1,.629)],1.71,.04)
    r([(.965,.257),(.746,.279),(.462,.27)],1.5,.3)
    r([(.51,.013),(.427,.092),(.489,.18)],1.79,.33)

# Camisa. El eje de la botonadura recorre la misma superficie que la bolsa.
def pecho(u,t):
    a=abs(u)
    x0=964+190*u
    anch=perfil(t,[(0,190),(.09,212),(.198,225),(.296,224),(.328,216),(.363,218),
                         (.49,205),(.67,212),(.85,217),(1,235)])
    cuello=67*b(u,0,.313)
    arr=34*(1-u*u)+cuello
    pin=(1-t)**2.2
    largo=632+29*s(3.95*u+.4)*t**4-22*a**3+27*b(u,-.61,.17)-14*b(u,.77,.22)
    largo+=12*b(u,.59,.12)*t**4+18*b(u,-.16,.2)
    x=964+u*anch+66*t*t+15*s(5*t)+t**2*(19*s(5*u+.2)-15*b(u,.81,.16))
    y=cuerda(x0)-arr*pin-t*largo
    j=u+.077*s(5*t)+.062*t
    z=-5-t**.67*(49+54*b(j,-.386,.29)-31*b(j,-.667,.096)+26*b(j,-.845,.177)
               -30*b(j,.57,.173)+56*b(j,.4,.14)+37*b(j,.78,.096))
    z+=t*(55*u+36*s(6*t+1.3*u))-12*b(a,1-.94*t,.09)*s(pi*t)
    return vector(x,y,z)

def manga(u,t,k):
    # El borde interior sigue la sisa desde la pinza hasta la axila.
    a=pecho(k,.30*t)
    p=pecho(k,0.)
    hombro=curva([(0,0,0),(64,-49,1),(106,-119,-7),(137,-169,-13)],101)
    bajo=curva([(137,-169,-13),(109,-184,-5),(83,-201,2),
            (51,-214,7),(22,-221,6)],101)
    # Parche de cuatro orillas. Una manga se dobla hacia la cámara.
    top=Pchip(np.linspace(0,1,101),hombro)(u)*[k,1,k]
    ext=Pchip(np.linspace(0,1,101),bajo)(t)*[k,1,k]
    v=a+top*(1-t[...,None])+(ext-a+p)*u[...,None]-hombro[-1]*[k,1,k]*((1-t)*u)[...,None]
    return v+vector(12*k*u*t,4*s(pi*u)*t*(1 if k==1 else -1),
                    (-15 if k==1 else 12)*u*s(5*t)-18*s(pi*u)*t)

def camisa(o):
    tela(o,pecho,(-1,1),(0,1),181)
    for k in (-1,1):
        fn=lambda u,t:manga(u,t,k)
        tela(o,fn,(0,1),(0,1),62,72)
        r=lapiz(o,fn)
        r([(.831,.001),(.831,1)],1.87,.008)
        r([(.89,.001),(.89,1)],1.22,.02)
        r([(.04,.015),(.212,.224),(.4,.38),(.741,.55)],1.84,(.03,.48))
        if k<0:
            r([(.034,.8),(.421,.686),(.535,.635)],1.89,.31)
        else:
            r([(.972,.664),(.701,.794),(.238,.93)],2.18,.26)
    r=lapiz(o,pecho)
    r([(-1,.978),(1,.978)],1.79,.008)
    for u in [-.059,.067]:
        r([(u,.012),(u,.998)],1.98,.009)
    for i,t in enumerate([.146,.285,.433,.58,.728,.871]):
        a=np.linspace(0,2*pi,48)
        o.trazo(pecho(.003+.031*c(a),t+.0102*s(a))+[0,0,-1.4],1.92,0)
    r([( .226,.229),(.724,.226),(.71,.396),(.503,.424),(.24,.391),( .226,.229)],1.95,.015,False)
    r([(.231,.251),(.721,.247)],1.62,.036)
    def espalda(u,v):
        y=cuerda(964+u*66)-52+9*u*u-4*s(2.1*u)
        return vector(964+u*66,y-v*86,13+18*(1-u*u))
    tela(o,espalda,(-1,1),(0,1),85,23,2.48)
    lapiz(o,espalda)([(-1,.22),(1,.22)],1.64,.04)
    # Gajos de cuello doblado, con puntas desiguales.
    for k in (-1,1):
        u=np.linspace(0,1,72)
        t=np.linspace(0,1,39)[:,None]
        pos=k*(.065+.31*u)
        inicio=pecho(pos,0)
        fin=pecho(k*(.034+.275*u),.017+.166*u)
        col=inicio*(1-t[...,None])+fin*t[...,None]+vector(k*18*(1-u)*(1-t),0*t,-6-18*s(t*pi)-7*t)
        col[...,1]+=(1-t)*(32-24*u)
        o.superficie(col,2.51)
        o.trazo(col[-1]+[0,0,-.35],1.86,.02)
        o.trazo(col[0]+[0,0,-1],1.54,.04)
    for l in [
        [(-.99,0),(-.856,.068),(-.721,.139),(-.397,.214)],
        [(-.987,.012),(-.739,.057),(-.442,.086)],
        [(-.973,.039),(-.818,.185),(-.785,.268),(-.83,.33)],
        [(.99,.007),(.682,.071),(.426,.099)],
        [(.981,.011),(.837,.08),(.632,.167)],
        [(.967,.035),(.936,.148),(.814,.204)],
        [(-.975,.307),(-.68,.355),(-.482,.425)],
        [(-.974,.329),(-.81,.412),(-.776,.531),(-.704,.599)],
        [(.996,.312),(.872,.382),(.766,.495),(.672,.559)],
        [(.972,.361),(.949,.427),(.813,.517)],
        [(-.951,.621),(-.884,.681),(-.837,.791)],
        [(-.735,.99),(-.676,.867),(-.558,.714),(-.571,.602)],
        [(-.419,.974),(-.461,.899),(-.426,.78)],
        [(.913,.96),(.707,.893),(.61,.817),(.567,.616)],
        [(.146,.72),(.337,.673),(.497,.583)]]:
        r(l,2.07,(.055,.5))
    r([(.055,.584),(.148,.558),(.28,.548)],1.69,(.07,.54))
    r([(-.067,.442),(-.177,.436),(-.279,.409)],1.72,(.04,.57))
    r([(-.064,.729),(-.187,.714),(-.332,.671)],1.75,(.07,.52))
    r([(-.495,.886),(-.528,.831),(-.512,.781)],1.47,.33)

def modelo():
    o=Dibujo()
    tender(o)
    o.material="tela"
    colcha(o)
    jeans(o)
    calcetin(o,-43,0)
    calcetin(o,204,1)
    camisa(o)
    return o
