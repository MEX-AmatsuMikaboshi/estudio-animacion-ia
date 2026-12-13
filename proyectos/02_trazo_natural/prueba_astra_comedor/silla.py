"""Silla de tres barrotes. El frente mira hacia -Z."""
from taller import *
VISTAS=[(31,13),(-67,6),(149,35)]
PAPEL=dict(grosor=1.14)
def poste(y):
    return 187+np.interp(y,[0,58,298,452,547,695,902],[50,37,1,0,2,25,72])
def asiento(p):
    x,y,z=np.moveaxis(p,-1,0)
    y-=11*np.clip((y+14)/28,0,1)*np.exp(-((x/154)**4+(z/139)**4))
    x*=1-.076*(z+203)/406
    z-=11*np.maximum(0,1-(x/214)**2)*np.maximum(0,-z/203)
    return p

def sentar(o,uso):
    sec=[]
    for y,b in [(424,9),(425,5),(429,1),(434,0),(446,0),(452,1),(456,5),(458,11)]:
        a=anillo(439-2*b,408-2*b,39-b,14,44)
        sec.append(np.c_[a[:,0],a[:,0]*0+y-441,a[:,1]])
    sec.extend([sec[-1]*[k,1,k] for k in np.linspace(.98,.005,45)])
    p=asiento(np.array(sec))+[0,441,-39]
    o.superficie(p,2.83,True,True)
    o.trazo(cerrado(p[6]),1.55,0,Y)
    for i in [-1,1]:
        a=np.linspace(-161+17*uso,131-29*i,94)
        x=i*(114+9*uso+11*np.sin(a/77+i))
        q=asiento(np.c_[x,a*0+17,a])+[0,442,-39]
        o.trazo(q,Fino(1.28,.86),.46,Y)

def modelo(uso=0):
    o=Dibujo()
    for s in [-1,1]:
        x=s*175
        z=-174
        def abrir(p):
            a=(1-p[...,1]/338)**2
            p[...,0]+=9*s*a
            p[...,2]-=17*a
            return p
        o.torno(x,z,[(0,16),(5,18),(17,19),(34,16),(56,14),(221,19),
                (251,22),(267,19),(281,15),(291,19),(306,23),(321,22),(335,17),(345,19)],
                2.65,[(2,1.21),(7,1.12),(9,1.14)],56,abrir,True)
        o.caja((x,386,z),(43,88,44),5,2.43,1.22,vertical=False)
        def curva_poste(p):
            y=p[...,1]+441
            p[...,0]*=1-.26*np.clip((270-y)/270,0,1)
            p[...,2]+=poste(y)
            return p
        o.caja((s*176,441,0),(43,882,46),7,2.58,1.25,deformar=curva_poste,div=29)
        pieza(o,[s*176,881,poste(880)],Y,[(0,27),(4,28),(10,27),(14,21),(17,13),(18,2)],2.27,[(2,1.17)])
        tubo(o,(s*178,176,-175),(s*176,176,poste(176)),13,2.25)
        o.caja((s*175,393,5),(31,64,326),4,2.17,1.04,vertical=False)
        o.caja((0,393,147 if s==1 else -176),(327,64,32),4,2.19,1.13,vertical=False)
    tubo(o,(-176,176,5),(176,176,5),12,2.2)
    sentar(o,uso)
    def tabla(y,h,arco):
        def doblar(p):
            x=p[...,0]
            p[...,1]+=arco*(1-(x/159)**2)
            p[...,2]+=poste(y+p[...,1])+26*(1-(x/159)**2)
            return p
        o.caja((0,y,0),(318,h,27),6,2.45,1.23,deformar=doblar,div=24,vertical=False)
    tabla(531,40,8)
    tabla(827,70,31)
    for s in [-1,0,1]:
        f=np.linspace(0,1,61)
        p=anillo(40,17,5)
        x=s*(88+12*f[:,None])+p[:,0]*((16 if s else 23)+26*(f[:,None]-.48)**2)/20
        arco=1-(x/159)**2
        y=(547+8*arco)*(1-f[:,None])+(795+31*arco)*f[:,None]
        z=poste(y)+26*arco-19*np.sin(f[:,None]*pi)+p[:,1]
        m=np.stack([x,y,z],axis=2)
        o.superficie(m,2.34,True,True)
        for k in [-1,1]:
            o.trazo(m[2:-2,5 if k==1 else 27],Fino(1.05),.16,k*Z)
    for s in [-1,1]:
        for y in [530+uso*2*s,829-uso*s]:
            pieza(o,[s*176,y,poste(y)-22],-Z,[(0,6),(2,6),(3,5)],1.5)
        a=np.linspace(-119+23*uso,108+11*uso,77)
        y=829+31*(1-(a/159)**2)+11*np.sin(a/96+1.13*uso)
        z=poste(y)+26*(1-(a/159)**2)
        o.trazo(np.c_[a,y,z+s*14],Fino(1.22,.97),.49,s*Z)
    if uso in (0,2):
        for s in (-1,1):
            x=np.linspace(-139+uso*52,3+uso*38,60)
            y=847+31*(1-(x/159)**2)+4*np.sin(x/39+uso)
            o.trazo(np.c_[x,y,poste(y)+26*(1-(x/159)**2)+s*14],Fino(1.08,.78),.41,s*Z)
    if uso==1:
        # Unión reparada en la cara del dado.
        pieza(o,[-175,370,-195],-Z,[(0,7),(3,6)],1.62)
    return o
