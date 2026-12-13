"""Una sola trayectoria. Levantar sólo el tramo que pasa por encima."""
from taller import *
from oficio import cruceta
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
VISTAS=((22,28),(-49,24),(-3,66))
PAPEL=dict(tam=(1900,1680),lado=1740,grosor=1.12)
R=12.
BOCA=np.array([-512,616,-152.])

def camino():
    suelo=[(-614,-408),(-571,-622),(-352,-810),(-38,-882),(281,-823),
        (493,-639),(421,-355),(134,-194),(-183,-204),(-425,-410),
        (-353,-671),(-100,-800),(263,-740),(469,-455),(352,-194),
        (165,-243),(-101,-318),(-305,-405),(-326,-563),(-207,-692),
        (16,-723),(249,-663),(307,-493),(184,-361),(-65,-371),
        (-222,-482),(-141,-615),(21,-638),(205,-855),(441,-857),(603,-842),(674,-935)]
    p=curva([BOCA,(-513,570,-153),(-523,374,-167),(-553,190,-219),
             (-587,60,-283),(-608,19,-353),*[(x,R,z) for x,z in suelo]],8000)
    p[:,1]=np.maximum(R,p[:,1])
    p[p[:,2]<-410,1]=R
    largo=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    s=np.arange(0,largo[-1],3.)
    q=np.column_stack([np.interp(s,largo,v) for v in p.T])
    pares=cKDTree(q[:,[0,2]]).query_pairs(R*2,output_type='ndarray')
    i,j=pares[(pares[:,1]-pares[:,0]>50)&(pares[:,0]>240)].T
    altura=np.sqrt((R*2)**2-np.linalg.norm((q[j]-q[i])[:,[0,2]],axis=1)**2)
    # Flexión repartida hacia ambos lados del punto de apoyo.
    k=np.arange(-45,46)
    for _ in range(12):
        antes=q[:,1].copy()
        ajustados=antes.copy()
        for a,b,h in zip(i,j,altura):
            if antes[b]+1e-6<antes[a]+h:
                l=b+k
                ajustados[l]=np.maximum(ajustados[l],antes[a]+h-(k*3)**2/652)
        q[:,1]+=gaussian_filter1d(ajustados-antes,6)
    for a,b,h in sorted(zip(i,j,altura),key=lambda t:t[1]):
        q[b,1]=max(q[b,1],q[a,1]+h)
    q[-37:,1]+=3*(.5-.5*np.cos(np.linspace(0,pi,37)))
    q[-4:,1]=15
    return q

def llave():
    o=Dibujo()
    o.material='metal'
    b=np.array([-512,744,0])
    pieza(o,b,-Z,[(0,48),(7,49),(11,47),(14,39),(21,31),(22,23),(25,22)],2.48,[(2,1.36),(5,1.24)])
    pieza(o,b-20*Z,-Z,[(0,16),(65,16),(78,24),(98,24),(115,17)],2.28,[(1,1.5)])
    pieza(o,b-43*Z,-Z,[(0,23),(17,23)],2.1,[(0,1.36)],n=6)
    c=b-88*Z
    cruceta(o,c+9*Y,Y-.27*Z,-12,1.32)
    a=np.array([c,c-37*Z,c-51*Z-4*Y,c-63*Z-19*Y,c-64*Z-43*Y])
    o.tubo(curva(a),np.linspace(19,15,72),2.38)
    pieza(o,BOCA,Y,[(-4,14),(0,16),(5,16),(7,15),(31,15),(34,19),(38,19),(40,23),
                      (63,23),(66,19),(80,17),(82,21),(91,21),(93,17)],2.24,[(1,1.2),(4,1.4),(9,1.66),(11,1.4)])
    for t in np.arange(12)*pi/6:
        v=23*np.array([np.cos(t),0,np.sin(t)])
        o.trazo(np.array([BOCA+Y*42,BOCA+Y*61])+v,1.48,.07,v)
    return o

def modelo():
    o=llave()
    p=camino()
    o.material='goma'
    # Transporte de la sección por el eje para no retorcer la malla.
    e=np.gradient(p,axis=0)
    e/=np.linalg.norm(e,axis=1)[:,None]
    u=np.empty_like(e)
    u[0]=unit(np.cross(Z,e[0]))
    for i in range(1,len(p)):
        u[i]=unit(u[i-1]-e[i]*np.dot(e[i],u[i-1]))
    v=np.cross(u,e)
    a=np.linspace(0,2*pi,24,endpoint=False)[None,:,None]
    q=p[:,None]+R*(np.sin(a)*v[:,None]+np.cos(a)*u[:,None])
    for j in range(0,len(q)-1,40):
        o.superficie(q[j:j+41],2.62,True)
    o.material='metal'
    d=unit(p[-1]-p[-2])
    pieza(o,p[-1],d,[(-8,12),(-6,13.7),(1,13.7),(3,13),(24,13),(26,15),(29,15),
                 (32,13),(53,13),(54,12),(54,9),(46,9)],2.23,[(2,1.14),(4,1.46),(7,1.24),(10,1.57)])
    for z in (38,44,50):
        pieza(o,p[-1]+d*z,d,[(0,13.5),(1.5,13.5)],1.32)
    return o
