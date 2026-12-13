"""Una caja ranurada. Bordes, golpes y cinta comparten coordenadas del papel."""
from taller import *
VISTAS=[(30,24),(-42,11),(6,51)]
def caja(w,h,d,i):
    o=Dibujo()
    a,b=w/2,d/2
    # Cada número es una historia de uso, no una semilla de ruido.
    lado,caida,panza,pliegue,apertura,centro=[
        ( 1,19,8,16,(6,3),.23),     # mudanza, esquina baja
        (-1,26,11,27,(1,3),-.36),  # peso en la esquina izquierda
        ( 1,8,5,8,(55,64),.12),     # abierta entre dos usos
        (1,4,3,3,(4,10),.34),    # cinta cortada
        ( 1,12,7,3,(1,2),-.12),   # reforzada
        (-1,17,8,9,(24,43),.21),    # se despegó una solapa
        ( 1,5,4,2,(1,2),.43)][i]
    def papel(u,v,t):
        u,v,t=np.broadcast_arrays(u,v,t)
        curva=np.sin(pi*t)
        p=(1-u*u)
        q=(1-v*v)
        ang=(u*lado+1)*.5
        golpe=np.exp(-((1-lado*u)**2+(v+1)**2)*15)
        presion=np.exp(-((t-([.2,.66,.44,.57,.31,.81,.3][i]))/.145)**2)
        x=a*u+u*(q*panza*(curva*.67+.36*t)-pliegue*golpe*presion)+t*(i-3)*1.2
        z=b*v+v*p*(panza*curva+3*t)+pliegue*.77*golpe*presion
        y=h*t-t**3*(caida*(p*(.48+.38*(1-v))+.58*ang**4*(1-v)/2)
                  +3*np.sin(5*u+i)*np.cos(3*v-i)+3*np.sin(v*pi))
        return np.stack([x,y,z],axis=-1)
    r=anillo(w,d,5,6,48)/[a,b]
    t=np.linspace(0,1,25)[:,None]
    m=papel(r[:,0],r[:,1],t)
    o.material='madera'
    o.superficie(m,2.53,True)
    o.superficie([m[0],m[0]*[.01,1,.01]],2)
    for k in (-1,1):
        for v in (-1,1):
            o.trazo(papel(k,v,t[:,0])+[-k*.59,0,-v*.59],1.55,.025,(k,0,v))
    u=np.linspace(-1,1,76)
    f=np.linspace(0,1,22)[:,None]
    def tapa(u,k,f):
        ang=np.radians(apertura[(k+1)//2])
        v=k*(1-f*(1-3/b)*np.cos(ang))
        q=papel(u,v,1)
        q[...,1]+=f*(b*np.sin(ang)+u*(3+i)+np.sin(4*u+i)*3)+3*np.sin(pi*f)
        if i in (0,1,4):
            # Donde aprieta la cinta se reduce el desnivel y desaparece el hueco.
            fuerza=np.exp(-((u-centro)/.27)**4)
            if i==4:
                fuerza=np.maximum(fuerza,np.exp(-((u-.56)/.24)**4))
            q[...,1]+=f**3*fuerza*(papel(u,0,1)[...,1]+6-q[...,1])
        q[...,0]-=f*k*1.7
        return q
    for k in (-1,1):
        # Solapas chicas al fondo. Nacen del lateral, quedan debajo del cierre.
        q=papel(k*(1-f*b/a*.92),u,1)
        q[...,1]-=np.minimum(f*78,11)
        o.superficie(q,1.81)
        largo=tapa(u,k,f)
        o.superficie(largo,2.31)
        o.trazo(largo[0,1:-1]+[0,.42,k*.4],1.63,.009,(0,.14,k))
        o.trazo(largo[-1]+[0,.28,0],1.56,.006,Y)
        o.trazo(q[0,1:-1]+[k*.25,.3,0],1.58,.03,(k,.12,0))
        for j in [0,-1]:
            o.trazo(largo[:,j]+[0,.28,0],1.42,.018,Y)
    # Dos quiebres se encuentran en el mismo golpe de la esquina.
    nivel=[.2,.66,.44,.57,.31,.81,.3][i]
    for j,pts in enumerate([[(1,nivel),(.9,nivel+.035),(.81,nivel+.09),(.58,nivel+.13)],
                     [(1,nivel-.046),(.92,nivel-.063),(.89,nivel-.048),(.71,nivel-.052)],
                     [(.97,nivel+.04),(.94,nivel+.12),(.79,nivel+.23)]]):
        if i in (3,4,6) or (i in (2,5) and j>0):
            continue
        p=curva(pts,42)
        o.trazo(papel(lado*p[:,0],-1,p[:,1])-Z*2,1.36,(.06,.41),-Z)
    p=curva([(-1,nivel),(-.92,nivel+.002),(-.75,nivel+.082),(-.61,nivel+.21)])
    if i in (0,1,2): o.trazo(papel(lado,p[:,0],p[:,1])+2*X*lado,1.44,(.01,.42),X*lado)
    k=-lado
    for pts in ([1,.96,.93,.77],[.94,.89,.73,.62]):
        if i in (0,1,5): o.trazo(papel(k*np.array(pts)*.97,-1,np.array([.94,.948,.917,.87]))-2*Z,1.28,.34,-Z)
    # En la boca cede una franja del papel exterior.
    a0,b0=(-.56,-.32) if lado>0 else (.27,.59)
    x=np.linspace(a0,b0,16)
    y=1-(np.sin(np.linspace(0,pi,16))**.58)*(7+4*(np.arange(16)%2)+np.sin(x*17)*3)/h
    if i in (0,1):
        o.trazo(papel(x,-1,y)-Z*1.6,1.49,.04,-Z)
        for x0,y0 in zip(x[2:-2:2],y[2:-2:2]):
            o.trazo(papel([x0,x0+.006],-1,[y0,1])-Z*1.6,Fino(1.06),.13,-Z)
    def cinta(c,ancho,cola):
        for k in (-1,1):
            n=k*Z
            for j in (-1,1):
                v=np.linspace(0,1,52)
                u=c+j*ancho/w+(i-2)*.012*(1-v)*k
                p=tapa(u,k,v)+.51*Y
                o.trazo(p,1.53,.01,Y)
                t=np.linspace(1,cola+.013*j,31)
                p=papel(u[0]+(1-t)*.058,k,t)+.65*n
                p[0]=tapa(u[0],k,0)+.51*Y
                o.trazo(p,1.54,.018,n)
            x=np.linspace(-1,1,14)
            y=cola+.013*x+np.array([0,1,0,2,-.5,1,-3,0,2,0,-1,2,1,0])/h
            o.trazo(papel(c+x*ancho/w+(i-2)*.012*k+(1-y)*.058,k,y)+.65*n,1.48,.02,n)
        if i in (0,1,4,6):
            # Enlazar las dos mitades de la cinta allí donde une las tapas.
            pts=[tapa(np.linspace(c-ancho/w,c+ancho/w,15),j,1)+.55*Y for j in [-1,1]]
            o.superficie(pts,1.43)
    if i in (0,4):
        p=curva([[-.97,.036],[-.83,.056],[-.77,.05],[-.57,.07],[-.12,.068]])
        o.trazo(papel(p[:,0],-1,p[:,1])-1.38*Z,1.24,.25,-Z)
    if i==2:
        # Cartón reutilizado para guardar cosas a mano. Lengüeta plegada hacia dentro.
        p=anillo(112,33,15)
        borde=papel(p[:,0]/a,-1,.75+p[:,1]/h)-Z*1.3
        o.trazo(cerrado(borde),2.17,0,-Z)
        p=curva([[-54,2],[-44,-5],[21,-4],[45,-8],[54,3]])
        o.trazo(papel(p[:,0]/a,-1,.75+p[:,1]/h)-Z*1.4,1.55,.08,-Z)
    if i==3:
        # Restos de una vieja etiqueta que se desprendió en diagonal.
        p=np.array([[-.85,.58],[-.85,.83],[-.23,.86],[-.22,.69],[-.42,.71],
                    [-.38,.66],[-.61,.52],[-.66,.58],[-.73,.5],[-.85,.58]])
        o.trazo(papel(p[:,0],-1,p[:,1])-Z,1.46,0,-Z)
    if i not in (2,3):
        cinta(centro,48,[.7,.53,.8,.67,.77,.63,.73][i])
    if i==4:
        cinta(.56,34,.47)
    return o

def modelo():
    return caja(380,235,288,0)
