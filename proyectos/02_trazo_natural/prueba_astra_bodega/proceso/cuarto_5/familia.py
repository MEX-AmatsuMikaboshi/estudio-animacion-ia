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
    o.caja((0,84,-81),(194,19,157),6,2,0)
    o.caja((0,117,-157),(174,68,12),6,2.05,0)
    o.material='madera'
    t=np.linspace(.12,2*pi*3+1.71,520)
    r=167+4*np.cos(.7*t)+3*np.sin(1.72*t)
    p=np.c_[np.cos(t)*r,np.sin(t)*(r+60)-101+1.5*t/pi+10,-40-4.57*t]
    izq=curva([[215,-425,-104],[186,-345,-82],[178,-121,-58],p[0]])
    der=curva([p[-1],[-181,11,-165],[-226,-268,-182],[-248,-378,-179]])
    for tramo in [np.vstack([izq[:-1],p[:117]]),p[116:275],p[274:433],np.vstack([p[432:],der[1:]])]:
        o.tubo(tramo,11.3,1.87,18,Z)
    for tramo in (p[117:248],p[277:403]):
        o.trazo(tramo-11.4*Z,1.29,.15,-Z)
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


def macetones():
    o=Dibujo()
    o.material='barro'
    for y in (0,76,152):
        o.torno(0,0,[(y,87),(y+8,90),(y+167,128),(y+169,139),(y+209,140),(y+212,135),
            (y+211,124),(y+171,120),(y+19,78)],2.05,[(1,1.22),(3,1.49),(6,1.52)],n=100)
    o.trazo([(x,y,-np.sqrt(141**2-x**2)) for x,y in [(7,362),(9,351),(20,347),(21,343),(28,343),(39,324)]],1.46,.09,-Z)
    return o

def botas():
    """Botas chicas con empeine vencido, suela y tira para tirar de ellas."""
    from oficio import moldura
    o=Dibujo()
    for j in [0,1]:
        q=Dibujo()
        q.material='madera'
        def forma(p):
            x,y,z=p.transpose(2,0,1).copy()
            v=np.exp(-((y-77)/22)**2)
            p[...,0]+=j*9*np.maximum(0,(y-98)/100)**2+x*v*.061*np.sin(y*.19-z*.04)
            p[...,2]+=4*v*np.cos(y*.27+x*.06)+j*y*.031
            p[...,1]+=np.sin(x*.068+z*.009+j)*4*np.maximum(0,(y-150)/52)
            return p
        moldura(q,[(0,89,-143,57,2.67),(6,91,-145,59,2.59),(16,91,-142,58,2.6)],2.39,anillos=[(2,1.3)])
        m=moldura(q,[(14,84,-140,56,2.64),(32,86,-134,54,2.5),(48,80,-109,54,2.7),
           (62,76,-78,51),(88,79,-53,46),(104,84,-51,49),(177,105,-59,58),
           (190,112,-61,61),(201,112,-61,61),(202,101,-54,55),(177,96,-51,52),
           (108,76,-44,45),(56,66,-38,37)],2.24,anillos=[(7,1.51),(9,1.45)],fn=forma)
        # La boca se abre hacia la pantorrilla.
        for u in (8,9):
            q.trazo(cerrado(m[u])+1.25*Y,1.63,0,Y)
        q.trazo(m[2,96:145]-Z*1.5,1.18,.18)
        for y in [75,88]:
            x=np.linspace(-32,23,38)
            q.trazo(forma(np.c_[x[7:31],0*x[7:31]+y+7*np.sin(x[7:31]/19),-66+.009*x[7:31]**2][None])[0],1.26,.29)
        q.tubo(curva([[0,170,53],[0,211,66],[0,219,57],[0,188,48]]),5,1.9,12,X)
        o.juntar(q,[(j-.5)*148,0,-30*j],-17 if j else 3)
    return o

def sombrero():
    """Sombrero de sol en un clavo. El ala de palma se vence a un lado."""
    o=Dibujo()
    o.material='madera'
    a=np.linspace(0,pi*2,169)[:-1]
    def aro_s(r,y):
        u=r/206
        return np.c_[r*np.cos(a),r*.91*np.sin(a),-y+u**3*(13*np.cos(a*2+.1)+5*np.sin(a*3))]
    perfil=[(210,28),(199,29),(132,36),(101,42),(96,50),(87,100),(76,132),(62,139),(22,127),(0,121)]
    q=np.array([aro_s(*s) for s in perfil])
    o.superficie(q,2.07,True)
    for i in [1,3,7]:
        o.trazo(cerrado(q[i]-2*Z),1.36,.01,-Z)
    for r,y in [(146,35),(159,34),(172,33)]:
        o.trazo(aro_s(r,y)[83:137]-3*Z,1.04,.23,-Z)
    o.material='tela'
    o.superficie([aro_s(99,46),aro_s(94,80)],2.03,True)
    for k in (-1,1):
        perfil_lazo=[(-25,2),(-49*k,-16),(-46*k,19),(0,6)]
        p=[[-72+x*.8,-56+y+x*.55,-94] for x,y in perfil_lazo]
        o.superficie([[p[0],p[1]],[p[-1],p[2]]],1.91)
    o.caja((-73,-57,-98),(21,24,17),6,2,0)
    pieza(o,[0,187,0],-Z,[(0,5),(41,5),(42,9),(48,9)],1.8)
    return o
