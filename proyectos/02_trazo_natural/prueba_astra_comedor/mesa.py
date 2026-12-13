"""Patrón de tela en mm. Las líneas del borde se cortan en el paño plano."""
from taller import *
from scipy.optimize import root
from scipy.interpolate import CubicSpline
VISTAS=[(31,16),(-64,8),(145,37)]
PAPEL=dict(tam=(2180,1660),lado=1960,grosor=1.15)
A,B,H=798,448,762
R=10.
C=R*pi/2
VX={-1:209,1:235}
VZ={-1:223,1:201}

def largo(p):
    return np.linalg.norm(np.diff(p,axis=0),axis=1).sum()

def pata(o,x,z):
    perfil=[(0,22),(4,25),(12,25),(18,23),(25,22),(37,29),(49,30),(66,26),
             (81,20),(99,19),(110,22),(115,24),(121,22),(128,21),
             (340,31),(383,33),(397,31),(409,25),(415,26),(419,32),(431,32),
             (438,27),(456,34),(484,43),(510,40),(544,26),(565,22),
             (575,25),(586,36),(597,35),(605,30),(620,34)]
    o.torno(x,z,perfil,2.7,[(3,1.15),(12,1.53),(19,1.38),(21,1.45),(29,1.3)],72,suave=True)
    o.caja((x,674,z),(79,114,79),6,2.45,1.05,vertical=False)
    if x*z<0 or z<0:
        for t in [.25,1.52,2.87,4.16,5.03]:
            alturas=np.linspace(146+24*np.sin(x+z+t*24),336+34*np.cos(t*42+x),44)
            radios=np.interp(alturas,*np.array(perfil).T)+1.25
            u=t+.078*np.sin((alturas-174)*.018)
            o.trazo(np.c_[x+radios*np.cos(u),alturas,z+radios*np.sin(u)],Fino(1.05),.48)

def pendiente(e,s,t):
    # Inclinación lateral y memoria de las dobleces de guardado.
    g=lambda c,d:np.exp(-((t-c)/d)**2)
    if e==2:
        return (.045+.049*np.cos(.009*t+s)+.126*g(-680,46)-.095*g(-555,64)
              +.123*g(665+s*48,72)+.06*g(-190*s,100)-.071*g(381*s,71)
              +.028*np.sin(t*.021+s))
    return .072+.059*np.cos(t*.015+s*2)-.075*g(-268*s,49)+.098*g(354,43)+.032*np.sin(t*.026+s)

def corrimiento(e,s,t):
    # Un tirón mueve paño de un lado al otro. No se crea tela:
    # sobre cada sección transversal ambos vuelos suman el mismo largo.
    fin=B if e==0 else A
    f=1-(t/fin)**4
    if e==2:
        desvio=12*np.sin(.008*t+.33)+14*np.exp(-((t+495)/86)**2)-11*np.exp(-((t-467)/130)**2)
    else:
        desvio=8*np.sin(.009*t-.6)
    return s*f*desvio

from functools import lru_cache
@lru_cache(None)
def recoger(e,s):
    fin,vuelo=(B,VX[s]) if e==0 else (A,VZ[s])
    t=np.linspace(-fin,fin,2001)
    u=vuelo+corrimiento(e,s,t)
    p=(u-C)*np.gradient(pendiente(e,s,t),t)
    # Integrar el avance horizontal que cabe después de formar la onda.
    q=1-np.sqrt(1-p*p-np.gradient(u,t)**2)
    a=np.r_[0,np.cumsum(.5*(q[1:]+q[:-1])*np.diff(t))]
    return t,a-a[-1]/2,vuelo
def rec(e,s,t,u):
    r,a,b=recoger(e,s)
    f=np.maximum(0,(u-C)/(b-C))
    return np.interp(t,r,a)*np.where(f<=1,f*f,1+.43*(f-1))
def costado(e,s,t,u):
    t,u=np.broadcast_arrays(t,u)
    theta=pendiente(e,s,t)
    vuelo=VX[s] if e==0 else VZ[s]
    u=u+corrimiento(e,s,t)*np.maximum(0,(u-C)/(vuelo-C))
    a=np.minimum(u/R,pi/2)
    d=np.maximum(0,u-C)
    # Conservar la longitud de la caída. La punta del tablero queda dentro del arco.
    y=H-R*(1-np.cos(a))-d*np.cos(theta)
    v=s*((A if e==0 else B)+R*np.sin(a)+d*np.sin(theta))
    desplazamiento=rec(e,s,t,C+(u-C)*(vuelo-C)/(vuelo-C+corrimiento(e,s,t)))
    y+=d*np.cos(theta)-np.sqrt(np.maximum(0,(d*np.cos(theta))**2-desplazamiento**2))
    t=t-desplazamiento
    return np.stack([v,y,t] if e==0 else [t,y,v],axis=-1)

class Esquina:
    def __init__(self,i,j):
        self.i,self.j=i,j
        self.a,self.b=VX[i],VZ[j]
        # Abanico de generatrices. Dos lomos y un valle de alturas desiguales.
        self.u=np.linspace(0,1,1501)
        t=self.u
        l=pendiente(0,i,j*B)
        h=pendiente(2,j,i*A)
        f=.27+i*.042+j*.017
        g=.76-j*.055
        self.base=l*(1-t)+h*t
        self.ondas=CubicSpline([0,f*.36,f,(f+g)*.5,g,g+.67*(1-g),1],
                    [0,.34,1,.10+.072*i,.84-.14*j,.22,0])(t)
        self.phi=t*pi/2+(.33*i-.053*j)*np.sin(pi*t)
        sol=root(self.error,[.42,0])
        assert sol.success
        self.k=sol.x
        self.rumbo(self.k)
    def rumbo(self,k):
        a=self.base+self.ondas*k[0]
        self.vec=np.c_[np.sin(a)*np.cos(self.phi),-np.cos(a),np.sin(a)*np.sin(self.phi)]
        self.arco=np.r_[0,np.cumsum(np.linalg.norm(np.diff(self.vec,axis=0),axis=1))]
        self.arco*=pi*.5/self.arco[-1]
        self.arco+=k[1]*np.sin(2*self.arco)
    def punto(self,u,v):
        u,v=np.broadcast_arrays(u,v)
        r=np.hypot(u,v)
        a=np.arctan2(v,u)
        d=np.maximum(r-C,0)
        q=np.stack([np.interp(a,self.arco,x) for x in self.vec.T],axis=-1)
        b=np.minimum(r/R,pi/2)
        plano=np.stack([np.cos(a)*np.sin(b),np.cos(b)-1,np.sin(a)*np.sin(b)],axis=-1)
        p=(q*d[...,None]+plano*R+[A,H,B])*[self.i,1,self.j]
        p[...,0]-=rec(2,self.j,self.i*A,v)
        p[...,2]-=rec(0,self.i,self.j*B,u)
        xz=p[...,[0,2]]*[self.i,self.j]-[A,B]-plano[...,[0,2]]*R
        p[...,1]=H+plano[...,1]*R-np.sqrt(np.maximum(0,d*d-(xz*xz).sum(-1)))
        return p
    def orillas(self,m=0):
        u,v=self.a-m,self.b-m
        return self.punto(u,np.linspace(0,v,181)),self.punto(np.linspace(u,0,181),v)
    def error(self,k):
        self.rumbo(k)
        return np.array(list(map(largo,self.orillas())))-[self.b,self.a]
    def panel(self):
        # Las dos aristas de cada esquina usan los mismos puntos que las faldas.
        u,v=np.meshgrid(np.linspace(0,self.a,151),np.linspace(0,self.b,151))
        return self.punto(u,v)

def modelo():
    o=Dibujo()
    for i in [-1,1]:
        for j in [-1,1]:
            pata(o,i*708,j*353)
        o.caja((0,683,i*353),(1354,92,36),5,2.3,0)
        o.caja((i*708,683,0),(36,92,643),5,2.3,0)
    o.caja((0,744,0),(1610,34,910),10,2.38,0)
    o.material='tela'
    ini=len(o.formas)
    o.superficie([[[-A,H,-B],[A,H,-B]],[[-A,H,B],[A,H,B]]])
    o.esquinas=[]
    o.faldas=[]
    for s in [-1,1]:
        for j in [-1,1]:
            c=Esquina(s,j)
            o.esquinas.append(c)
            o.superficie(c.panel())
            for f,al,w in [(.29,.71,1.61),(.53,.73,1.83),(.72,.56,1.26)]:
                u=np.linspace(.064,al,83)
                a=f*pi/2+.092*s*np.cos(4*u+j)
                r=u*np.minimum(c.a/np.cos(a),c.b/np.sin(a))
                o.trazo(c.punto(r*np.cos(a),r*np.sin(a)),w,.39)
            for m,w in [(14,1.53),(43,1.13)]:
                a,b=c.orillas(m)
                o.trazo(np.vstack([a,b[1:]]),w,0)
        for e,fin,vuelo in [(0,B,VX[s]),(2,A,VZ[s])]:
            t,u=np.meshgrid(np.linspace(-fin,fin,341),np.linspace(0,vuelo,151))
            p=costado(e,s,t,u)
            o.faldas.append((e,s,p))
            o.superficie(p)
            for m,w in [(14,1.53),(43,1.13)]:
                o.trazo(costado(e,s,t[0],vuelo-m),w,0)
            o.trazo(costado(e,s,t[0],9),1.62,.034,s*np.eye(3)[e]+Y)
            for c,d,l in ([(-624,100,92),(195*s,64,170),(679,-89,115)] if e==2 else [(-288,64,102),(301,-36,47)]):
                f=np.linspace(0,1,62)
                t0=c+f*d
                if e==0 or c==195*s or (c<0 and s==1): continue
                v=s*((A if e==0 else B)-l*1.38*(1-f)**1.5-12)
                o.trazo(np.c_[v,0*v+H,t0] if e==0 else np.c_[t0,0*v+H,v],1.25,.49,Y)
            for centro in ([-525,0,525] if e==2 else [0]):
                for dx,an,al in [(-40,13,6),(0,21,9.2),(40,13,6)]:
                    x=np.array([-an,0,an,0,-an])+centro+dx
                    y=vuelo-28.5+np.array([0,al,0,-al,0])
                    i=np.linspace(0,4,49)
                    o.trazo(costado(e,s,np.interp(i,range(5),x),np.interp(i,range(5),y)),Fino(1.41,1.14),0)
            for c,l,d in ([(-723,132,69),(-606,71,-18),(-147*s,97,-50),(595+s*65,123,41),
                           (705,46,14)] if e==2 else [(-349,112,39),(278,101,-45),(351,61,21)]):
                f=np.linspace(0,1,72)
                o.trazo(costado(e,s,c+d*f**1.85-12*s*np.sin(f*2.3),vuelo-55-l*f),1.46,.39,s*np.eye(3)[e])
    unir(o,ini,2.76)
    return o
