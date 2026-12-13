"""Tres hábitos de crecimiento. Superficies sobre nervios curvos, sin siluetas pegadas."""
from taller import *
from scipy.interpolate import PchipInterpolator
VISTAS=((4,12),(-27,24),(34,47))
PAPEL=dict(tam=(2048,1770),lado=1860,grosor=1.1)
def base(ang):
    return X@giro(ang),Z@giro(ang)
def bez(a,b,c,d,n=60):
    t=np.linspace(0,1,n)[:,None]
    return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
def normal(p):
    return p/np.linalg.norm(p,axis=1)[:,None]

def lamina(o,p,v,ancho,giro0,giro1,tipo,nervio=True):
    """La sección gira alrededor de la tangente y se pliega en el nervio."""
    t=np.linspace(0,1,len(p))
    u=normal(np.gradient(p,axis=0))
    r=normal(np.cross(v,u))
    f=np.cross(u,r)
    a=np.radians(giro0+(giro1-giro0)*(3-2*t)*t**2)[:,None]
    ancho_lateral=np.cos(a)*f+np.sin(a)*r
    arriba=np.cos(a)*r-np.sin(a)*f
    k=np.linspace(-1,1,13)
    cinta=tipo=='cinta'
    if cinta:
        radio=ancho*np.interp(t,[0,.16,.46,.8,1],[.22,.8,1,.53,.018])
    else:
        radio=ancho*PchipInterpolator([0,.06,.24,.42,.7,.88,1],[.05,.47,.88,1,.77,.38,.014])(t)
    # El borde se vence, una mitad un poco más que la otra.
    h=.31*abs(k)**1.65 if cinta else .18*abs(k)-.24*k**4
    sup=np.array([p+radio[:,None]*((j+.028*j*j*np.sin(6*t)[:,None])*ancho_lateral+
                (b+j**3*.053*np.sin(t*8+giro0)[:,None])*arriba) for j,b in zip(k,h)]).swapaxes(0,1)
    o.superficie(sup,2.12 if cinta else 2.42)
    if nervio:
        for lado in [-1,1]:
            l=int(len(t)*(.62 if cinta else .91))
            o.trazo(p[:l]+lado*.15*arriba[:l],Fino(1.19 if cinta else 1.52,0 if cinta else 1.02),(.045,.43),lado*arriba[l//2])
    if not cinta:
        for i,signo in [(13,1),(21,-1),(29,1)]:
            camino=np.array([sup[i+j,6+signo*j] for j in range(6)])
            o.gesto(camino+.21*arriba[i:i+6],Fino(1.02),(.1,.72),arriba[i])
    return sup

def tierra(o,y,r):
    o.material='barro'
    def lomos(p):
        x,h,z=np.moveaxis(p,-1,0)
        p[...,1]+=2*np.sin(x*.065+z*.036)+2.5*np.cos(z*.084)
        return p
    o.torno(0,0,[(y-15,r),(y,r),(y+3,r*.65),(y+5,r*.23),(y+6,1)],1.98,n=104,transformar=lomos)
    for i,(a,b,c) in enumerate(((213,.66,8),(226,.71,4),(334,.63,5),(84,.8,7),(127,.51,6),(31,.69,4))):
        x,_,z=base(a)[0]*b*r
        o.torno(x,z,[(y,c*.8),(y+5,c),(y+7,c*.63),(y+8,.3)],1.38,n=16)

def hule():
    o=Dibujo()
    o.material='cuenco'
    o.torno(0,0,[(0,168),(3,173),(37,190),(45,189),(46,181),(17,162),(15,154)],2.38,[(3,1.51)],108,suave=True)
    o.torno(0,0,[(15,143),(23,149),(295,189),(303,192),(306,204),(361,207),(370,201),(368,186),(357,182),(323,177),(95,145)],
            2.68,[(4,1.7),(6,1.62),(8,1.89)],128,suave=True)
    for a,b,y,r in [(198,263,282,188),(275,303,287,189),(93,164,64,156)]:
        o.trazo(aro([0,y,0],r,'y',52,a,b),1.48,.31)
    tierra(o,330,180)
    tronco=np.array([[-16,321,8],[-19,464,18],[12,684,3],[18,795,-12],[8,944,12],[33,1093,20],[47,1225,14]],float)
    def centro(y):
        return np.array([PchipInterpolator(tronco[:,1],v)(y) for v in tronco.T])
    o.material='madera'
    p=curva(tronco,120)
    o.tubo(p,np.linspace(17,6,len(p)),2.38)
    o.gesto([[-26,360,3],[-25,460,4],[-4,578,-6]],1.3)
    for y in (402,503,602,780,1010):
        c=centro(y)
        o.trazo(aro(c,(1230-y)*.013+7),Fino(1.53,1.1),.16)
    o.material='hoja'
    for y,a,L,ancho,alzar,cae,g0,g1 in [
          (602,168,232,80,41,-148,-7,-61),(691,39,249,89,69,-78,12,37),
          (741,-56,244,85,123,-62,12,23),(818,132,272,90,58,-36,-9,-20),
          (900,196,220,82,97,-2,4,31),(955,1,275,85,76,-37,5,61),
          (1048,22,195,72,96,51,2,21),(1097,159,244,78,146,18,0,-39),
          (1182,-14,173,56,118,126,5,19)]:
        u,v=base(a)
        q=centro(y)
        b=q+u*68+Y*(37+max(0,cae)*.2)
        o.tubo(bez(q,q+u*22+18*Y,b-20*u-7*Y,b,20),np.linspace(6.5,4.2,20),1.88,eje=v)
        p=bez(b,b+u*.45*L+alzar*Y,b+u*.89*L+(.52*alzar+.88*cae)*Y-12*v,b+u*L+cae*Y-31*v)
        lamina(o,p,v,ancho,g0,g1,'hule')
    b=tronco[-1]
    p=bez(b-Y*18,b-19*X+48*Y,b+19*X+133*Y,b+47*X+222*Y)
    o.tubo(p,np.interp(np.linspace(0,1,60),[0,.22,.71,1],[6,14,9,.8]),2.05)
    o.trazo(p[7:44]-Z*14.2,1.24,.27)
    a=centro(444)
    q=bez(a,a-78*X+42*Y,a-93*X+156*Y-18*Z,a-116*X+263*Y-17*Z)
    o.tubo(q,np.linspace(7,4,60),1.96)
    for j,ang,L,rx in [(34,213,164,47),(59,158,197,-22)]:
        u,v=base(ang)
        b=q[j]+u*45+17*Y
        tubo(o,q[j],b,3.6,1.88)
        p=bez(b,b+u*.36*L+76*Y,b+u*.8*L+42*Y,b+u*L-28*Y+v*11)
        lamina(o,p,v,56,-3,rx,'hule')
    return o

def cinta():
    o=Dibujo()
    o.material='metal'
    o.torno(0,0,[(0,112),(2,117),(7,117),(10,113),(192,113),(195,118),(201,118),(203,110),(196,108),(151,108)],2.3,[(3,1.46),(5,1.48),(7,1.54)],112)
    for y in [41,58,141]:
        o.trazo(aro([0,y,0],113.3),Fino(1.62,1),0)
    tierra(o,178,111)
    o.material='hoja'
    for i,(a,l,h,cae,roll) in enumerate([
        (0,281,154,-21,46),(147,233,240,-17,-59),(210,261,194,-67,54),
        (317,219,202,-82,-43),(66,224,241,-7,12),(267,171,196,-41,64),
        (110,193,308,148,89),(182,209,236,77,-34),(23,174,310,140,32),
        (247,133,236,92,-54),(44,108,197,216,60),(163,122,217,155,45)]):
        u,v=base(a)
        q=u*18+Y*176
        p=bez(q,q+.15*l*u+h*Y,q+u*l*.9+v*35+h*.84*Y,q+l*u+cae*Y-v*12)
        lamina(o,p,v,16+i%3,5,roll,'cinta',i%3==1)
    p=curva([(-9,182,-4),(-69,293,-35),(-189,336,-98),(-316,264,-135),(-358,126,-156)])
    o.tubo(p,3,1.83,eje=Z)
    for i in range(6):
        u,v=base(72*i+12)
        a=p[-1]
        lamina(o,bez(a,a+Y*54+u*12,a+Y*65+u*57,a+u*(54+6*i)+Y*(31-i*13)),v,7,13,45*i,'cinta',False)
    return o

def nopal():
    o=Dibujo()
    o.material='barro'
    o.torno(0,0,[(0,123),(12,126),(16,121),(65,165),(149,190),(161,197),(178,196),(181,183),(175,177),(96,152)],
            2.38,[(2,1.46),(5,1.46),(7,1.52)],120,suave=True)
    o.trazo(aro([0,131,0],187),1.74,0)
    for a in np.arange(11)*2*pi/11:
        t=np.linspace(-.25,.25,64)
        h=124-43*np.cos(t*6)**2
        cur=PchipInterpolator(np.arange(6),[[0,123],[12,126],[16,121],[65,165],[149,190],[161,197]])(np.linspace(3,4,60))
        r=np.interp(h,cur[:,0],cur[:,1])+1.4
        o.trazo(np.c_[r*np.cos(a+t),h,r*np.sin(a+t)],Fino(1.58,1.11),.12)
    tierra(o,148,175)
    o.material='hoja'
    def penca(c,L,R,ang,yaw,seed):
        m=rot(Z,ang)@giro(yaw)
        t=np.linspace(0,pi,61)
        a=np.arange(64)*pi/32
        an=R*np.sin(t)*(.91-.17*np.cos(t))
        alto=L*(1-np.cos(t))*.5
        q=np.array([np.c_[w*np.cos(a),a*0+y,w*.31*np.sin(a)] for w,y in zip(an,alto)])
        o.superficie(q@m+c,2.58,True,True)
        for lado in [-1,1]:
            for i,(u,v) in enumerate([(-.62,.55),(-.21,.8),(.59,.74),(.13,.51),(-.21,.31),(.67,.38)]):
                j=round(np.arccos(1-2*v)*60/pi)
                w=an[j]
                f=u+.08*np.sin(i*3+seed)
                d=np.array([w*f,alto[j],lado*(w*.31*np.sqrt(1-f*f)+.89)])@m+c
                o.gesto([d-2.6*X+Y,d-1.2*Y,d+3*X+3*Y],Fino(2.32,1.3),.36,lado*Z@m)
                if i%2:
                    o.trazo([d,d+(-4*X+10*Y+2*lado*Z)@m],Fino(1.3),(.02,.64),lado*Z@m)
        return np.array(c)+L*Y@m
    c=penca([0,131,-18],279,108,-4,-11,0)
    l=penca(c-62*X-63*Y,233,91,34,18,1)
    r=penca(c+54*X-71*Y,248,84,-42,-23,2)
    p=penca(c-26*Y,192,65,4,52,4)
    b=penca(r-20*Y-14*X,131,53,23,26,3)
    penca(l-23*Y+14*X,105,43,-26,-49,5)
    # Botón y una flor abierta, con pétalos que salen del mismo receptáculo.
    o.tubo(curva([p-12*Y,p+8*Y,p+26*Y,p+35*Y],24),np.interp(np.linspace(0,1,24),[0,.4,.7,.87,1],[8,12,11,7,1]),2.)
    a=l-28*X-31*Y
    o.tubo([a,a-21*X+19*Y,a-24*X+32*Y],[8,14,19],1.9)
    for i in range(8):
        u,v=base(i*45)
        q=a-24*X+26*Y
        p=bez(q,q+u*17+Y*4,q+u*33+Y*29,q+u*44+Y*(25+7*np.sin(i*4)),26)
        t=np.linspace(0,pi,len(p))
        o.superficie([p+(18*j*np.sin(t))[:,None]*v for j in [-1,0,1]],1.82)
    return o

def modelo():
    o=Dibujo()
    o.juntar(hule(),(-114,0,136))
    o.juntar(cinta(),(-441,0,-299),-7)
    o.juntar(nopal(),(559,0,25))
    return o
