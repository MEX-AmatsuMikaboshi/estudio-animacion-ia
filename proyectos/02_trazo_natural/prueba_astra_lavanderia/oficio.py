"""Piezas comunes. Milímetros, Y hacia arriba y frente hacia -Z."""
from tinta import Dibujo, giro, np, curva, pi, aro
from scipy.interpolate import PchipInterpolator

def cerrado(p):
    return np.vstack([p,p[0]])

def oval(y,ancho,frente,atras,grado=2,espalda=None,n=160):
    """Cambiar la redondez de atrás sin hacer cuadrado el labio de delante."""
    t=np.arange(n)*2*pi/n
    c,s=np.cos(t),np.sin(t)
    m=np.where(s>0,espalda or grado,grado)
    r=(abs(c)**m+abs(s)**m)**(-1/m)
    return np.c_[r*c*ancho/2,0*t+y,(frente+atras+r*s*(atras-frente))/2]

def moldura(o,secciones,peso,*,tapas=True,anillos=(),fn=None,pasos=4):
    a=np.array([oval(*s) for s in secciones])
    u=np.arange(len(a))
    a=PchipInterpolator(u,a,axis=0)(np.linspace(0,len(a)-1,pasos*(len(a)-1)+1))
    if fn:
        a=fn(a)
    o.superficie(a,peso,True,tapas)
    for k,w in anillos:
        o.trazo(cerrado(a[k*pasos]),w,0)
    return a[::pasos]

def ejes(v,b=(1,0,0)):
    y=np.array(v)/np.linalg.norm(v)
    z=np.cross(b,y)
    z/=np.linalg.norm(z)
    return np.array([np.cross(y,z),y,z])

def pieza(o,p,d,perfil,w=2.,aros=(),n=48):
    eje=ejes(d,(0,1,0) if abs(d[0])>.85*np.linalg.norm(d) else (1,0,0))
    o.torno(0,0,perfil,w,aros,n,transformar=lambda a:a@eje+p)
    return eje

def tubo(o,a,b,r,peso=2,aros=()):
    d=np.subtract(b,a)
    return pieza(o,a,d,[(0,r),(np.linalg.norm(d),r)],peso,aros)

def cruceta(o,base,d,angulo,escala=1.):
    o.material="metal"
    p=np.array(base)
    def escala_perfil(a):
        return np.array(a)*escala
    m=pieza(o,p,d,escala_perfil([(0,29),(3,30),(6,29),(10,19),(15,16),
                 (25,14),(28,15),(30,13),(48,11)]),2.12,[(2,1.18),(6,1.5)])
    c=p+m[1]*45*escala
    for a in np.radians(angulo+np.arange(4)*90):
        u=m[0]*np.cos(a)+m[2]*np.sin(a)
        pieza(o,c,u,escala_perfil([(7,7),(18,5.5),(30,7),(36,8.6),(40,7),(42,4),(42.5,1)]),1.92)
    pieza(o,c,d,escala_perfil([(-10,12),(6,14),(10,13),(13,8),(14,7)]),2.03,[(2,1.28)])

def unir(o,i,peso):
    """Soldar las caras de un mismo material sin imprimir las uniones internas."""
    vs,fs=[],[]
    n=0
    for p,f,_ in o.formas[i:]:
        vs.append(p)
        fs.append(f+n)
        n+=len(p)
    o.formas[i:]=[(np.vstack(vs),np.vstack(fs),peso)]
    del o.materiales[i+1:]
