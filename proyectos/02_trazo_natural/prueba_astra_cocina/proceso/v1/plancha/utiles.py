"""Elementos comunes de cocina. El eje Y sube, el frente mira a -Z."""
import cpu
from taller import *
from oficio import moldura,oval
from scipy.interpolate import CubicSpline,PchipInterpolator

def cordon(pasos,n):
    p=np.asarray(pasos,float)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return CubicSpline(s,p,bc_type='natural')(np.linspace(0,s[-1],n))

def flexible(o,p,r,peso=2.1):
    # Repartir el cambio de sección sin torcer la funda al doblar en 3D.
    v=np.gradient(p,axis=0)
    v/=np.linalg.norm(v,axis=1)[:,None]
    u=np.empty_like(v)
    u[0]=unit(np.cross(np.eye(3)[np.argmin(abs(v[0]))],v[0]))
    for i in range(1,len(v)):
        u[i]=unit(u[i-1]-np.dot(u[i-1],v[i])*v[i])
    a=np.arange(20)[None,:,None]*pi/10
    sec=p[:,None,:]+r*(np.cos(a)*u[:,None]+np.sin(a)*np.cross(v,u)[:,None])
    o.material='goma'
    for j in range(0,len(p)-1,50):
        o.superficie(sec[j:j+51],peso,True)

def clavija(o,p,d,f=1):
    q=Dibujo()
    pieza(q,[0,0,0],X,[(-3,3),(3,3.4),(9,4.6),(11,5.4)],1.8,[(2,1.)])
    q.caja((21,0,0),(26,14,25),6,2,1.1,vertical=False)
    q.caja((34,0,0),(4,16,27),1.8,2,0)
    for z in [-6.4,6.4]:
        q.material='metal'
        q.caja((44,0,z),(16,6,1.75),.82,1.72,0)
        for s in [1,-1]:
            q.trazo(aro([48,0,z+.9*s],1.18,'z',26),1.08,0,s*Z)
    x=unit(d*1.)
    m=np.array([x,Y,np.cross(x,Y)])
    o.juntar(mover(q,m*f,p))

def tornillo(o,c,d,r=4,ranura=True):
    e=pieza(o,c,d,[(-r*.7,r*.88),(0,r),(.27*r,.97*r),(.43*r,.82*r),(.51*r,.55*r)],1.83)
    if ranura:
        for a in [.54,2.11]:
            v=(e[0]*np.cos(a)+e[2]*np.sin(a))*r*.6
            p=c+e[1]*r*.52
            o.trazo([p-v,p+v],1.37,.12,d)

def dial(o,c,r,ang):
    c=np.asarray(c)
    pieza(o,c,-Z,[(-7,r*1.36),(2,r*1.36),(4,r*1.27),(4.3,r*1.04)],1.9,[(1,1.25)],96)
    pieza(o,c,-Z,[(4,r*.82),(6,r),(r*.8,r*.94),(r*.89,r*.85)],2.35,[(3,1.32)],96)
    u=X*np.cos(np.radians(ang))+Y*np.sin(np.radians(ang))
    barra(o,c+u*r*.14-Z*r*.91,c+u*r*.81-Z*r*.91,r*.14,r*.11,r*.05,1.62)
    for a in np.linspace(-32,212,9):
        v=X*np.cos(np.radians(a))+Y*np.sin(np.radians(a))
        o.trazo([c+r*1.085*v-Z*4.35,c+r*1.24*v-Z*4.35],1.49,.1,-Z)

def ovalado(p,w,h,n=64):
    t=np.arange(n)*2*pi/n
    return p+np.c_[w*np.cos(t),h*np.sin(t)]

def contorno(h,xy):
    return np.c_[xy[:,0],np.full(len(xy),h),xy[:,1]]

def marco(o,exterior,interior,peso=2.5,aros=()):
    # Aros en el mismo orden. El canto del hueco vuelve por debajo.
    a=np.array([*exterior,*interior[::-1],exterior[0]])
    o.superficie(a,peso,True)
    for i,w,n in aros:
        o.trazo(cerrado(a[i]),w,0,n)
