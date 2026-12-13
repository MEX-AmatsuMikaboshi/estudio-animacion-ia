"""Lavadero cobijero, dos apoyos, llave y descarga. El muro está en z=0."""
from oficio import Dibujo,tubo,pieza,curva,np,aro,cerrado,cruceta,unir
from tinta import anillo
VISTAS=[(26,29),(-7,-4),(-16,54)]
def seccion(x,z,w,d,y,r=24):
    p=anillo(w,d,r,9,132)
    return np.c_[p[:,0]+x,0*p[:,0]+y,p[:,1]+z]

def labio(y,v):
    p=seccion(0,-350,1000-2*v,700-2*v,y,23-v)
    x,h,z=p.T
    # Pérdidas de material distintas en la arista de uso y al pie de la pila.
    fr=np.clip((-z-625)/51,0,1)
    uso=np.interp(x,[-500,-434,-397,-381,-370,-351,-338,-322,-310,-290,-157,
                -133,-120,-111,-88,35,78,95,102,108,146,326,403,435,473,500],
                [2,1,2,5,8,7,4,6,3,1,3,7,6,1,2,2,0,4,7,4,1,3,1,6,9,1])
    golpe=np.interp(x,[-500,-271,-244,-218,-191,-177,-110,248,256,277,312,319,361,479,500],
                    [0,2,6,14,5,1,2,1,6,4,13,9,1,3,2])
    a=np.clip((y-813)/37,0,1)*fr
    b=np.clip((575-y)/45,0,1)*fr
    h+=golpe*b-uso*a
    z+=uso*a*.62+golpe*b*.47
    h+=1.2*np.sin(z/77+x/112)
    z+=fr*(1.6*np.sin(x/88)+.6*np.sin(x/15))
    return p

def pila(o):
    o.material='madera'
    # La base y las dos medias coronas tienen el mismo material. Ninguna costura en medio.
    desde=len(o.formas)
    a=np.array([labio(h,v) for h,v in [(530,14),(533,6),(540,1),(558,0),(678,0),
                                     (824,0),(842,2),(848,6),(850,13)]])
    o.superficie(a,2.99,True)
    filo=a[7].copy()
    filo[filo[:,2]<-674]+=[0,1,-1.3]
    o.trazo(cerrado(filo),2.11,.002,(0,1,0))
    for j,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        o.trazo(a[1:8,141*j+4]+[sx,0,sz],1.98,.035,(sx,0,sz))
    # Fondo. El borde interior de cada cavidad está hecho con la misma sección que el borde superior.
    o.superficie([a[0],a[0]*[0,1,0]+[0,0,-350]],2.26,True)
    for der in [False,True]:
        x,w,h=(266,370,590) if der else (-211,478,755)
        x0,x1=(46,491) if der else (-491,58)
        ext=seccion((x0+x1)/2,-350,x1-x0,684,850,9)
        ext[:,1]+=1.2*np.sin(ext[:,2]/77+ext[:,0]/112)
        fr=ext[:,2]<-670
        frente=a[-1][a[-1,:,2]<-664]
        ext[fr,1]=np.interp(ext[fr,0],frente[:,0],frente[:,1])-3
        ext[:,1]-=np.where((abs(ext[:,0])>480)|(ext[:,2]>-19),2,0)
        ad=seccion(x,-348,w+14,618,850,39)
        ad[:,1]+=1.2*np.sin(ad[:,2]/77+ad[:,0]/112)
        fondo=seccion(x,-348,w-37,561,h,38)
        if not der:
            fondo[:,1]+=69*np.clip((-fondo[:,2]-148)/480,0,1)
        m=[ad,seccion(x,-348,w,604,844,32),seccion(x,-348,w-6,598,832,30),
            fondo+[0,14,0],fondo,seccion(x,-348,w-58,540,h-7,30)]
        if not der:
            m[-1][:,1]+=69*np.clip((-m[-1][:,2]-148)/480,0,1)
        o.superficie([ext,*m],2.63,True)
        o.trazo(cerrado(ad)+[0,.4,0],2.32,0)
        # Entrar unos milímetros en el hueco. La línea de la curva y la
        # de la esquina comparten su último punto, aun en la rampa.
        ang=np.repeat(np.arange(4)*np.pi/2,141)+np.tile(
            np.r_[np.linspace(0,np.pi/2,10),np.full(131,np.pi/2)],4)
        # Los tramos rectos entre cada par de esquinas tienen 131 puntos interiores.
        exterior=np.c_[np.cos(ang),ang*0,np.sin(ang)]
        interior=m[4]-exterior*3+[0,2.1,0]
        if der:
            o.trazo(cerrado(interior),1.75,0)
        else:
            o.trazo(np.vstack([interior[3*141+9:],interior[:2*141+1]]),1.75,.054)
        for j in (0,1):
            k=141*j+4
            o.trazo([ad[k]+[0,.4,0],m[1][k]-3*exterior[k]+[0,2,0],
                     m[2][k]-3*exterior[k]+[0,2,0],m[3][k]-3*exterior[k]+[0,2,0],
                     interior[k]],1.62,.018)
        if der:
            o.superficie([m[-1],m[-1]*[0,1,0]+[x,0,-348]],1.64,True)
        else:
            # Fondo con pendiente y cuneta libre en la parte posterior.
            o.superficie([m[-1],m[-1]*[0,0,0]+[x,730,-348]],1.5,True)
            xx,zz=np.meshgrid([x-215,x+215],[-627,-148,-68])
            o.superficie(np.stack([xx,749+69*np.clip((-zz-148)/480,0,1),zz],axis=2),.0)
    unir(o,desde,2.93)
    for j,z in enumerate(range(-551,-171,71)):
        def inclina(p):
            p[...,1]-=69/480*p[...,2]
            return p
        o.caja((-211,749+69*(-z-148)/480,z),(359-j*.86,22,26),12,1.63,0,deformar=inclina,div=6,bisel=11)
    for x,z,y in [(-211,-112,750),(266,-288,583)]:
        o.material="metal"
        o.torno(x,z,[(y-6,32),(y+3,33),(y+5,28),(y+5,19),(y,17)],2.2,[(3,1.65)])
        for j in (-7,0,7):
            o.trazo([(x+j,y+2,z-16),(x+j,y+2,z+16)],1.5,.08)
    o.material="madera"
    for j in [-391,406]:
        x=filo[filo[:,2]<-675]
        v=x[np.argmin(abs(x[:,0]-j))]
        fin=x[np.argmin(abs(x[:,0]-j-(61 if j<0 else 48)))]
        if j<0:
            o.trazo([v,v+[6,-9,-8],v+[15,-10,-10],v+[29,-20,-9],v+[40,-19,-8],fin],1.96,.07)
            o.trazo([v+[14,-10,-10],v+[16,-21,-11],v+[11,-30,-11]],1.46,(0,.42))
        else:
            o.trazo([v,v+[7,-9,-6],v+[21,-8,-6],v+[31,-14,-6],v+[40,-9,-6],fin],1.71,.1)
    o.trazo(cerrado(a[1]+[0,-.3,0]),1.92,0,(0,-1,0))
    q=a[1][a[1,:,2]<-672]
    for x1,x2,r in [(-242,-186,19),(269,329,16)]:
        p1=q[np.argmin(abs(q[:,0]-x1))]
        p2=q[np.argmin(abs(q[:,0]-x2))]
        o.trazo([p1,p1+[3,8,-9],[x1+18,543+r,-705],[x2-11,542+r,-705],p2+[-4,9,-10],p2],1.84,.025)
    # La tabla del molde dejó una pequeña ceja en la franja inferior.
    vuelta=a[3]+(a[4]-a[3])*(25/120)
    for k,j,cola in [(-1,2,[(-445,585,-703),(-359,581,-703),(-254,584,-703),(-161,581,-702)]),
                     (1,3,[(452,581,-704),(404,584,-703),(327,586,-704)])]:
        i=j*141+4
        lado=vuelta[i:i-5*k:-k]
        o.trazo(np.vstack([lado+[k,0,-1],cola]),1.44,(.002,.38),(0,0,-1))
    # Jabón dejado en el borde central.
    o.material="loza"
    def gastado(p):
        p[...,1]-=6*np.exp(-(p[...,2]/37)**2)*np.maximum(0,p[...,1]/17)
        return p
    o.caja((54,866,-407),(38,34,102),20,2.65,0,deformar=gastado,div=18)
    o.gesto([(44,881,-442),(46,879,-429),(48,878,-405),(50,881,-377)],1.45,.36)

def pies(o):
    o.material="madera"
    for k in [-1,1]:
        x=383*k
        o.caja((x,265,-339),(130,530,610),9,2.76,1.78,bisel=4)
        for y in ([147,338] if k<0 else [141,344]):
            pts=[(x-64,y,-645),(x-33,y+1,-645),(x+11,y-2,-645),(x+64,y,-645)]
            o.trazo(pts,1.24,(.01,.08))
            o.gesto([(x-64*k,y,-645),(x-66*k,y,-566),(x-65*k,y+2,-465),(x-66*k,y+1,-392)],1.12,(0,.45))
        o.trazo([(x+(25+9*k)*k,1,-643),(x+20*k,13,-645),(x+13*k,16,-645),(x+7*k,29-8*k,-645)],1.55,(.04,.38))
        o.caja((x,515,-339),(153,30,627),6,2.37,0)

RETORNO=[(266,530,-288),(266,435,-288),(263,360,-288),(234,317,-288),
         (175,305,-288),(129,326,-288),(112,345,-288),(112,363,-276),(112,355,-225),(112,355,0)]
def tubos(o):
    o.material="metal"
    # Acoplar el ramal del tallador al tubo que baja antes del sifón.
    camino=[(-211,530,-112),(-211,459,-112),(-197,441,-112),(-143,437,-121),
            (69,437,-242),(217,437,-288),(266,437,-288)]
    desde=len(o.formas)
    for p in [camino,RETORNO]:
        o.tubo(curva(p,136),21,2.55,eje=(1,0,1))
    unir(o,desde,2.55)
    for x,z in [(-211,-112),(266,-288)]:
        pieza(o,(x,530,z),(0,-1,0),[(0,40),(12,41),(18,35),(19,30),(43,26),(47,21)],2.47,[(1,1.36),(3,1.49)])
    for y in [454,412]:
        o.torno(266,-288,[(y,25),(y+14,25)],2.14,[(0,1.21)])
    pieza(o,(112,355,0),(0,0,-1),[(0,45),(10,46),(13,34),(22,28),(39,25)],2.36,[(1,1.43)])
    pieza(o,(266,1124,0),(0,0,-1),[(0,52),(9,52),(15,41),(18,31),(24,23),(45,22),
           (49,18),(133,18),(158,23),(185,19)],2.6,[(1,1.63),(4,1.66),(6,1.65)])
    cruceta(o,(266,1136,-156),(0,1,0),-7,1.19)
    salida=curva([(266,1124,-169),(266,1124,-214),(266,1110,-243),(266,1084,-252),(266,1058,-252)])
    o.tubo(salida,17.5,2.44)
    pieza(o,(266,1075,-252),(0,-1,0),[(0,20),(7,22),(13,19),(29,18),(32,15)],2.48,[(1,1.4),(2,1.41),(4,1.62)])

def modelo():
    o=Dibujo()
    pies(o)
    pila(o)
    tubos(o)
    return o
