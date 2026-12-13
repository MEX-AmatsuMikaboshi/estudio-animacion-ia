"""Licuadora de jarra gruesa con copita desmontable."""
from utiles import *
VISTAS=((10,14),(-42,10),(144,38))
PAPEL=dict(grosor=1.29)

def cable():
    p=cordon([(0,23,81),(0,21,104),(-11,12,132),(-44,3.2,151),(-91,3.2,154),
      (-137,3.2,132),(-152,3.2,88),(-123,3.2,56),(-118,3.2,23),(-143,3.2,1),
      (-171,6,-6),(-189,8,-16)],380)
    p[:,1]=np.maximum(p[:,1],3.2)
    return p

def motor(o):
    for x in [-48,48]:
        for z in [-53,53]:
            o.torno(x,z,[(0,10),(2,11),(9,12)],2.37)
            tornillo(o,[x,2.2,z],-Y)
    o.material='metal'
    o.torno(0,0,[(5,66),(7,84),(11,88),(16,88),(20,85)],2.55,[(2,1.4)],128)
    o.torno(0,0,[(17,84),(21,87),(32,85),(77,76),(101,68),(112,61),(116,56),(117,50)],
        2.72,[(6,1.39)],152,suave=True)
    for y,r in [(91,72.1),(103,67.5)]:
        banda(o,[0,y,0],'y',r,1.78,1.73)
    for s in [1,-1]:
        o.gesto([(s*71,29,-50),(s*69,51,-44),(s*62,81,-44)],1.4,.4,[s,0,-.6])
        o.gesto([(s*69,32,-52),(s*65,53,-50),(s*62,64,-50)],1.16,.4,[s,0,-.6])
    for i in range(6):
        y=38+7*i
        r=85.3-(y-32)*.2
        o.trazo(aro([0,y,0],r,n=80,a=64,b=116),1.86,.062,Z)
    for r in (31,39,47):
        o.trazo(aro([0,5,0],r,n=112),1.38,0,-Y)
    o.material="madera"
    q=Dibujo()
    dial(q,[0,0,0],21,118)
    o.juntar(mover(q,rot(X,13),[0,54,-82]))
    o.trazo(aro([0,0,0],25.4,'z',32,88,132)@rot(X,13)+[0,55,-87],1.14,.38,-Z)
    o.torno(0,0,[(116,48),(120,53),(126,55),(129,55),(133,50),(146,49),(150,51),
                   (156,51),(158,48)],2.42,[(2,1.6),(6,1.24)],128)
    for a in np.radians(np.arange(0,360,20)):
        v=X*np.cos(a)+Z*np.sin(a)
        o.trazo([Y*133+v*50,Y*145+v*49.5],1.37,.18,v)
    pieza(o,[0,23,81],Z-.09*Y,[(0,8),(9,8),(10,6),(19,5),(22,4)],2,[(1,1.38)])
    p=cable()
    flexible(o,p,3.2,2.16)
    clavija(o,p[-1],(p[-1]-p[-2])*[1,0,1])

def seccion(y,r):
    a=np.arange(160)*pi/80
    c,s=np.cos(a),np.sin(a)
    k=2+1.6*np.clip((y-167)/104,0,1)
    e=r/(abs(c)**k+abs(s)**k)**(1/k)
    pico=np.exp(-(np.arctan2(s,-c)/.29)**2)*np.clip((y-299)/51,0,1)**2*np.clip((r-37)/31,0,1)
    return np.c_[c*e-18*pico,y+5*pico,s*e]

def jarra(o):
    o.material='cristal'
    secc=[(159.65,45.8),(162,46),(168,47),(178,48),(230,56),(285,64),(323,68),(345,69),(351,71)]
    u=np.arange(len(secc))
    a=np.array([seccion(y,r) for y,r in PchipInterpolator(u,secc)(np.linspace(0,u[-1],81))])
    o.superficie(a,3.22,True,True)
    o.material='vidrio'
    banda(o,[0,158,0],'y',45.6,2.4,2.2)
    for i in [20,79]:
        o.trazo(cerrado(a[i]),1.6,0)
    for j in [18,62,98,142]:
        v=a[53,j]-Y*a[53,j,1]
        o.trazo(a[32:74,j],1.52,.18,v)
        o.trazo(a[41:70,j+3],1.04,.27,v)
    for i in range(32,72,4):
        o.trazo(a[i,117:124 if i%8==0 else 121],1.68,.09,-Z)
    for s in [-1,1]:
        o.gesto([(-40,194,s*35),(-48,235,s*45),(-52,273,s*54)],1.46,.36,[-1,0,s])
    p=cordon([(64,323,0),(83,326,0),(111,328,0),(121,311,0),(116,260,0),
            (106,218,0),(91,206,0),(62,201,0),(52,200,0)],151)
    r=10+5*np.exp(-((np.arange(len(p))-1)/14)**2)+4*np.exp(-((np.arange(len(p))-147)/14)**2)
    o.tubo(p,r,2.95,32,Z)
    for j in [0,-1]:
        eje=unit(p[j]-p[1 if not j else -2])
        pieza(o,p[j],eje,[(-3,r[j]-.1),(0,r[j]),(2,r[j]-.3),(4,r[j]-2),(5,r[j]-6),(5.6,2)],2.95)
    unir(o,len(o.formas)-3,2.95)
    for s in [1,-1]:
        o.trazo((p+s*r[:,None]*Z)[12:-11],1.46,.18,s*Z)
    # Pared y cierre siguen el mismo pico.
    o.material='madera'
    g=[seccion(y,r) for y,r in [(350,70),(352,74),(357,74),(360,71),(364,61),(367,36),(368,24)]]
    o.superficie(g,2.63,True,True)
    o.trazo(cerrado(g[3]),1.54,0)
    o.torno(0,0,[(366,31),(370,30),(372,26),(380,26),(383,24)],2.21,[(1,1.52),(4,1.45)],108)
    o.trazo(aro([0,383,0],19,n=112),1.25,0,Y)
    o.material='metal'
    o.torno(0,0,[(157,40),(164,40),(166,20),(169,14),(174,10),(182,9)],1.91,[(2,1.23)])
    for i in range(4):
        q=Dibujo()
        q.material='metal'
        h=17 if i%2 else 6
        p=np.array([[6,-8,171],[24,-6,173],[39,-1,171+h],[35,7,172+h],[21,8,175],[6,6,174]])
        q.superficie([p[:,[0,2,1]]+Y*j for j in [0,1.5]],2.14,True,True)
        q.trazo(p[[0,1,2]][:,[0,2,1]]+Y*1.5,1.23,0)
        o.juntar(q,angulo=23+90*i)
    pieza(o,[0,173,0],Y,[(0,11),(8,11),(11,7)],2.05,[(2,1.2)],6)
def modelo():
    o=Dibujo()
    motor(o)
    jarra(o)
    return o
