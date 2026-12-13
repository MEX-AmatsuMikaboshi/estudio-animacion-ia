"""Piezas tapizadas: cojín de caja (cara, banda y vivo) y cojín suelto (dos caras y costura).

Milímetros, Y hacia arriba. Cada cara es su propia pieza: la costura sale del borde
entre dos piezas y por eso no se corta. Los pliegues se dibujan 2 mm por fuera de la tela.
"""
from tinta import curva, np, pi

def gauss(t):
    return np.exp(-t*t)

def redondear(u,t,n=7):
    # Cuadrado -> superelipse: lados rectos, esquinas redondas.
    m=np.maximum(np.abs(u),np.abs(t))
    r=(np.abs(u)**n+np.abs(t)**n)**(1/n)
    s=np.where(r>1e-9,m/np.maximum(r,1e-9),1.)
    return u*s,t*s

def perimetro(n):
    k=np.linspace(0,4,4*n,endpoint=False)
    u=np.select([k<1,k<2,k<3,k>=3],[-1+2*k,k*0+1,1-2*(k-2),k*0-1])
    t=np.select([k<1,k<2,k<3,k>=3],[k*0-1,-1+2*(k-1),k*0+1,1-2*(k-3)])
    return u,t

def base(normal,arriba=(0,1,0)):
    """Columnas: ancho, grosor (normal de la cara) y alto de la pieza."""
    n=np.asarray(normal,float)
    n/=np.linalg.norm(n)
    a=np.asarray(arriba,float)
    a=a-n*np.dot(a,n)
    a/=np.linalg.norm(a)
    x=np.cross(n,a)
    return np.c_[x,n,a]

class Cojin:
    """Cojín de caja. Local: x ancho, z fondo (frente en -z), y grosor (0 abajo, H arriba)."""
    def __init__(self,W,D,H,R=np.eye(3),origen=(0,0,0),corona=22,panza=9,n=7,
                 hundidos=(),rodar=0,cuerpo=None):
        self.W,self.D,self.H,self.n=W,D,H,n
        self.R=np.asarray(R,float)
        self.o=np.asarray(origen,float)
        self.corona,self.panza=corona,panza
        self.hundidos=hundidos      # (x, z, ancho, fondo, mm)
        self.rodar=rodar            # el canto de enfrente se va hacia adelante y abajo
        self.cuerpo=cuerpo          # deformación extra en coordenadas locales

    def hundir(self,x,z):
        g=0.
        for xs,zs,sx,sz,S in self.hundidos:
            g=g+S*gauss((x-xs)/sx)*gauss((z-zs)/sz)
        return g

    def deformar(self,p):
        x,y,z=p[...,0],p[...,1],p[...,2]
        f=np.clip(y/self.H,0,1.3)
        g=self.hundir(x,z)
        # Lo que se hunde empuja el relleno hacia los lados: un anillo apenas más alto.
        anillo=0.
        for xs,zs,sx,sz,S in self.hundidos:
            r=np.hypot((x-xs)/sx,(z-zs)/sz)
            anillo=anillo+.16*S*gauss((r-1.55)/.55)
        y=y-(g-anillo)*f**1.4
        if self.rodar:
            fr=np.clip((-z/(self.D/2)-.55)/.45,0,1)**2*gauss(x/(self.W*.42))
            y=y-self.rodar*fr*f
            z=z-.6*self.rodar*fr*np.sin(pi*np.clip(f,0,1))
        q=np.stack([x,y,z],axis=-1)
        if self.cuerpo is not None:
            q=self.cuerpo(q)
        return q

    def mundo(self,p):
        return p@self.R.T+self.o

    def local_cara(self,u,t):
        uu,tt=redondear(u,t,self.n)
        x=uu*self.W/2
        z=tt*self.D/2
        m=np.clip((1-np.abs(uu)**6)*(1-np.abs(tt)**6),0,1)
        y=self.H+self.corona*m**.32
        return self.deformar(np.stack([x,y,z],axis=-1))

    def local_banda(self,u,t,s):
        uu,tt=redondear(u,t,self.n)
        x=uu*self.W/2
        z=tt*self.D/2
        nx=np.sign(uu)*np.abs(uu)**(self.n-1)/(self.W/2)
        nz=np.sign(tt)*np.abs(tt)**(self.n-1)/(self.D/2)
        l=np.hypot(nx,nz)+1e-12
        g=self.hundir(x,z)
        off=self.panza*(1+g/40)*np.sin(pi*s)**.8
        x,z=np.broadcast_arrays(x+nx/l*off,z+nz/l*off)
        y=np.broadcast_to(s*self.H,x.shape)
        return self.deformar(np.stack([x,y,z],axis=-1))

    def cara(self,u,t,off=0.):
        u,t=np.broadcast_arrays(np.asarray(u,float),np.asarray(t,float))
        p=self.local_cara(u,t)
        if off:
            e=1e-3
            du=self.local_cara(np.clip(u+e,-1,1),t)-self.local_cara(np.clip(u-e,-1,1),t)
            dt=self.local_cara(u,np.clip(t+e,-1,1))-self.local_cara(u,np.clip(t-e,-1,1))
            nrm=np.cross(dt,du)
            nrm*=np.sign(nrm[...,1:2]+1e-9)
            p=p+off*nrm/(np.linalg.norm(nrm,axis=-1,keepdims=True)+1e-12)
        return self.mundo(p)

    def banda(self,u,t,s,off=0.):
        p=self.local_banda(u,t,s)
        if off:
            x=p[...,0]
            z=p[...,2]
            c=np.stack([x/(self.W/2)**2,x*0,z/(self.D/2)**2],axis=-1)
            c/=np.linalg.norm(c,axis=-1,keepdims=True)+1e-12
            p=p+off*c
        return self.mundo(p)

    def poner(self,o,peso=2.6,res=61,vuelta=168,alturas=11):
        a=np.sin(np.linspace(-pi/2,pi/2,res))
        u,t=np.meshgrid(a,a)
        o.superficie(self.cara(u,t),peso)
        pu,pt=perimetro(vuelta//4)
        s=np.linspace(0,1,alturas)
        o.superficie(self.mundo(self.local_banda(pu[None,:],pt[None,:],s[:,None])),peso,circular=True)

    def pliegue(self,o,pts,w=1.5,puntas=.35,n=60):
        """Pliegue sobre la cara, dado en coordenadas (u, t) de -1 a 1."""
        c=curva(pts,n)
        o.trazo(self.cara(c[:,0],c[:,1],2.),w,puntas)

    def pliegue_banda(self,o,u,t,s0,s1,w=1.4,puntas=.3,n=20):
        s=np.linspace(s0,s1,n)
        o.trazo(self.banda(np.full(n,u),np.full(n,t),s,2.),w,puntas)

class Suelto:
    """Cojín decorativo de costura al canto, con puntas. Local: x ancho, z alto, y grosor."""
    def __init__(self,L,T,R,origen,pinza=.11,deforma=None,apoyos=()):
        self.L,self.T,self.pinza=L,T,pinza
        self.R=np.asarray(R,float)
        self.o=np.asarray(origen,float)
        self.deforma=deforma
        self.apoyos=apoyos   # (normal, punto): la tela no pasa de ese plano

    def local(self,u,t,cara):
        u,t=np.broadcast_arrays(np.asarray(u,float),np.asarray(t,float))
        # El relleno jala hacia adentro el centro de cada orilla; las esquinas quedan
        # afuera como puntas.
        x=self.L/2*u*(1-self.pinza*(1-t*t))
        z=self.L/2*t*(1-self.pinza*(1-u*u))
        marg=np.sqrt(np.clip((1-u*u)*(1-t*t),0,1))
        y=cara*self.T*marg**.72
        p=np.stack([x,y,z],axis=-1)
        if self.deforma is not None:
            p=self.deforma(p,u,t,cara,marg)
        return p

    def mundo(self,p):
        q=p@self.R.T+self.o
        for nrm,pt in self.apoyos:
            nrm=np.asarray(nrm,float)
            d=(q-pt)@nrm
            # Aplanar contra el apoyo con un borde suave: el relleno se redondea
            # al llegar a la pared, no se corta en una arista.
            k=34.
            empuje=.5*(-d+np.sqrt(d*d+k*k))
            q=q+empuje[...,None]*nrm
        return q

    def punto(self,u,t,cara,off=0.):
        p=self.local(u,t,cara)
        if off:
            e=1e-3
            u,t=np.broadcast_arrays(np.asarray(u,float),np.asarray(t,float))
            du=self.local(np.clip(u+e,-1,1),t,cara)-self.local(np.clip(u-e,-1,1),t,cara)
            dt=self.local(u,np.clip(t+e,-1,1),cara)-self.local(u,np.clip(t-e,-1,1),cara)
            nrm=np.cross(dt,du)
            nrm*=np.sign(nrm[...,1:2]*cara+1e-12)
            p=p+off*nrm/(np.linalg.norm(nrm,axis=-1,keepdims=True)+1e-12)
        return self.mundo(p)

    def poner(self,o,peso=2.55,res=71):
        a=np.sin(np.linspace(-pi/2,pi/2,res))
        u,t=np.meshgrid(a,a)
        for cara in (1,-1):
            o.superficie(self.punto(u,t,cara),peso)

    def pliegue(self,o,pts,w=1.5,puntas=.35,cara=1,n=50):
        c=curva(pts,n)
        o.trazo(self.punto(c[:,0],c[:,1],cara,2.),w,puntas)
