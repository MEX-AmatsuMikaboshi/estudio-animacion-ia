"""Lo que se guarda. Las cintas se atan al hilo del papalote."""
from taller import *

def balon():
    # Truncar un icosaedro y llevar cada junta al balón.
    from scipy.spatial import ConvexHull
    o=Dibujo()
    o.material="madera"
    phi=(1+np.sqrt(5))/2
    vv=np.array([np.roll(unit(np.array([0,i,j*phi])),k) for k in range(3)
                       for j in (-1,1) for i in (-1,1)])@rot([1,2,-.2],18)
    aristas=set()
    vecinas=[[] for p in vv]
    for t in ConvexHull(vv).simplices:
        for i,j in zip(t,np.roll(t,1)):
            aristas.add(tuple(sorted((i,j))))
    def inflar(p,r=110):
        p=np.array(p)
        q=p/np.linalg.norm(p,axis=-1,keepdims=True)
        a=q*r+[0,106,0]
        a[...,1]=np.maximum(a[...,1],0)
        return a
    t=np.linspace(-pi/2,pi/2,67)[:,None]
    s=np.linspace(0,pi*2,120,endpoint=False)
    o.superficie(inflar(np.stack([np.cos(t)*np.cos(s),np.sin(t)+s*0,np.cos(t)*np.sin(s)],-1)),2.39,True)
    for i,j in sorted(aristas):
        a,b=vv[i],vv[j]
        p,q=(a*2+b)/3,(b*2+a)/3
        vecinas[i].append(p)
        vecinas[j].append(q)
        o.trazo(inflar(np.linspace(p,q,22),111),1.5,.02)
    for a,g in zip(vv,vecinas):
        b=unit(g[0]-a@ g[0]*a)
        c=np.cross(a,b)
        ps=np.array(g)[np.argsort(np.arctan2(g@c,g@b))]
        for i,j in zip(ps,np.roll(ps,1,0)):
            o.trazo(inflar(np.linspace(i,j,22),111),1.94,.02)
    return o

def papalote():
    o=Dibujo()
    top=np.array([3,218,-17])
    pie=np.array([5,-328,-21])
    centro=np.array([0,0,-42])
    puntas=[top,[245,0,-9],pie,[-245,0,-11]]
    for j in range(4):
        a,b=np.array(puntas[j]),np.array(puntas[(j+1)%4])
        t=np.linspace(0,1,48)[:,None]
        u=np.linspace(0,1,22)[:,None,None]
        dir=unit(np.cross(b-a,Z))
        def hoja(u,t):
            return centro+(u*(a*(1-t)+b*t-centro+dir*7*np.sin(pi*t)+
                            Z*(9*u-29)*np.sin(pi*t)*(1-u)))
        o.superficie(hoja(u,t),2.13)
        o.trazo(hoja(.945,t)-2*Z,1.12,.04,-Z)
        if j in (0,3):
            o.trazo(hoja(np.linspace(.62,.93,27)[:,None],.1 if j==0 else .86)-2*Z,1.28,.38,-Z)
    o.material='madera'
    tubo(o,top+9*Y-5*Z,pie-9*Y-5*Z,4.1,1.77)
    o.tubo(curva([[-252,0,-15],[-106,6,-38],[0,0,-48],[116,4,-35],[250,0,-13]]),3.8,1.75,16,Y)
    o.trazo(curva([top+7*Y,[3,261,-20],[26,273,-13],[41,259,-19],top+5*Y]),1.88,0)
    pieza(o,[26,273,0],-Z,[(0,5),(19,5),(20,9),(25,9)],1.97)
    # Cola guardada en un segundo clavo para dejar libre el manubrio.
    p=curva([pie,[28,-453,-25],[123,-531,-34],[240,-515,-20],
             [321,-386,-16],[363,-303,-21],[390,-390,-28],[423,-464,-41]],208)
    pieza(o,[363,-303,0],-Z,[(0,5),(24,5),(25,9),(31,8)],1.98)
    o.trazo(p,2.04,0)
    o.material='tela'
    for j,grados in [(16,21),(59,-62),(103,46),(141,-15),(192,30)]:
        m=rot(Z,grados)
        for k in (-1,1):
            u=np.linspace(0,1,19)[:,None]
            v=np.linspace(-1,1,11)
            ancho=4+u*(16+4*k*np.sin(j))
            q=np.stack([k*u*(39+np.cos(j)*7+6*abs(v)),ancho*v-u**2*(9+k*5),
                       (1+.17*u)*6*np.sin(4*v+.1*j)-4*u],axis=-1)@m+p[j]
            o.superficie(q,1.84)
            o.trazo(q[2:14,4]-Z*2,1.09,.3)
        o.caja(p[j]-5*Z,(14,16,14),5,1.79,0)
    return o

def manguera():
    o=Dibujo()
    o.material='metal'
    o.caja((0,85,-9),(148,105,18),8,1.93,1.15)
    o.caja((0,91,-81),(194,23,157),6,2,0)
    o.caja((0,116,-155),(174,72,15),6,2.05,0)
    o.material='madera'
    t=np.linspace(.12,2*pi*4+1.71,560)
    r=169+6*np.cos(.7*t)+4*np.sin(1.72*t)
    p=np.c_[np.cos(t)*r,np.sin(t)*(r+49)-101-3*t/pi,-38-3.83*t]
    izq=curva([[252,-437,-155],[191,-376,-116],[180,-121,-58],p[0]])
    der=curva([p[-1],[-181,11,-165],[-226,-260,-182],[-248,-354,-179]])
    o.tubo(np.vstack([izq[:-1],p,der[1:]]),11.3,1.89,15,Z)
    for ext,signo in [(izq,0),(der,-1)]:
        eje=unit(ext[signo]-ext[1 if signo==0 else -2])
        pieza(o,ext[signo],eje,[(-24,15),(4,15),(6,18),(26,18),(29,12),(42,12)],1.97,[(1,1.18),(3,1.32)])
    return o

def maceta():
    o=Dibujo()
    o.material="barro"
    o.torno(0,0,[(0,63),(9,65),(107,86),(113,94),(136,94),(141,89),(141,79),(121,76)],
            2.66,[(1,1.55),(3,1.78),(6,1.38)])
    o.trazo(aro((0,89,0),83),1.45,0)
    o.material="hoja"
    # Hojas carnosas, unas erguidas y las más viejas caídas hacia la ventana.
    ramas=[(-90,356,20,61),(-185,196,2,85),(71,323,25,42),(157,177,40,83),
           (-95,89,-102,123),(-22,245,-75,72),(138,92,-98,133),(38,155,-113,101),(109,237,-44,84)]
    for i,(x,y,z,h) in enumerate(ramas):
        t=np.linspace(0,1,75)[:,None]
        v=np.array([z,0.,-x])
        v/=np.linalg.norm(v)
        a=np.array([x,0,z])*(.08+.92*t**1.35)+(122+np.sin(pi*t)*h+t*(y-122))*[0,1,0]
        ancho=(23+4*(i%3))*np.sin(t**1.22*pi)**.86
        ancho2=ancho*([0,.61,0]+v)
        o.superficie([a-ancho2,a+ancho*[0,.26,-.35],a+ancho2],2.14)
        if i in (2,4,6,7):
            o.trazo((a+ancho*[0,.30,-.37])[14:56],1.27,.36)
    return o

