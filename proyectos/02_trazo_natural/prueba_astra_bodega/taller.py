"""Transformaciones rígidas. Vectores de fila y milímetros."""
from oficio import Dibujo,np,aro,pi,curva,pieza,tubo,unir,cerrado
from tinta import anillo,giro
X,Y,Z=np.eye(3)
def unit(p):
    return p/np.linalg.norm(p)
def rot(n,a):
    x,y,z=unit(np.asarray(n))
    u=np.radians(a)
    k=np.array([[0,z,-y],[-z,0,x],[y,-x,0]])
    return np.eye(3)+np.sin(u)*k+(1-np.cos(u))*k@k

def mover(o,m,pos=0):
    o.formas=[(p@m+pos,f,w) for p,f,w in o.formas]
    o.lineas=[(p@m+pos,w,t,None if n is None else n@m) for p,w,t,n in o.lineas]
    return o

def barra(o,a,b,w,d,r=2,peso=2,canto=0,eje=Z):
    v=np.subtract(b,a)
    x=unit(np.cross(v,eje))
    y=unit(v)
    mat=np.array([x,y,np.cross(x,y)])
    q=Dibujo()
    q.material=o.material
    q.caja((0,0,0),(w,np.linalg.norm(v),d),r,peso,canto,vertical=False)
    o.juntar(mover(q,mat,a+v*.5))

def perfil(o,c,d,pts,alto,peso,canto=0,r=0):
    """Extrusión de un perfil plano. Triangular incluso un contorno cóncavo."""
    from scipy.spatial import Delaunay
    from scipy.interpolate import CubicSpline
    pts=np.array(pts)
    if r:
        pts=CubicSpline(np.arange(len(pts)+1),cerrado(pts),bc_type='periodic')(
                    np.arange(0,len(pts),1/r))
    t=Delaunay(pts).simplices
    x,y=pts[t].mean(1).T
    dentro=x!=x
    for (a,b),(u,v) in zip(pts,np.roll(pts,1,0)):
        if b!=v:
            dentro^=((b>y)!=(v>y))&(x<(u-a)*(y-b)/(v-b)+a)
    t=t[dentro]
    m={'z':[X,Y,Z],'y':[X,Z,Y],'x':[Z,Y,X]}[d]
    flat=pts@m[:2]+c
    pp=[flat+i*m[2]*alto/2 for i in (-1,1)]
    o.superficie(pp,peso,True)
    p,f,w=o.formas[-1]
    o.formas[-1]=(p,np.vstack([f,t,t+len(pts)]).astype(np.int32),w)
    if canto:
        for i,v in zip([-1,1],pp):
            o.trazo(cerrado(v),canto,0,i*m[2])

def banda(o,c,eje,radio,r,w,ini=0,fin=360,n=260):
    p=aro(c,radio,eje,n,ini,fin)
    o.tubo(p,r,w,16,eje=dict(x=X,y=Y,z=Z)[eje])

def nube(o):
    return np.vstack([p for p,_,_ in o.formas])

class Fino(float):
    """Anchos en píxeles de papel para acercamiento y plano general."""
    def __new__(cls,cerca,lejos=0.):
        self=super().__new__(cls,cerca)
        self.lejano=lejos
        return self
