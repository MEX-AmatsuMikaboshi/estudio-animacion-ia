"""Olla de aluminio con el labio golpeado delante a la izquierda."""
from utiles import *
VISTAS=((14,21),(-63,14),(147,42))
PAPEL=dict(grosor=1.24)

def abollar(p):
    x,y,z=np.moveaxis(p,-1,0)
    r=np.hypot(x,z)
    theta=np.arctan2(z,x)
    ang=(theta+2.07+.003*(y-130))
    d=np.exp(-(ang/.116)**2)
    golpe=7.5*d*np.exp(-((y-121)/18)**2)
    x-=golpe*x/r
    z-=golpe*z/r
    y-=6.5*d*np.clip((y-109)/26,0,1)
    return p

def asa():
    o=Dibujo()
    o.material='metal'
    def arco(p):
        x,y,z=np.moveaxis(p,-1,0)
        x-=.00435*z*z
        return p
    # Los cantos de arriba y abajo se barren en arcos concéntricos.
    from tinta import anillo
    sec=anillo(93,43,9,10,32)
    placas=[]
    for r in (112,117,119):
        z,y=sec.T
        placas.append(np.c_[r*np.cos(z/114),y+94,r*np.sin(z/114)])
    o.superficie(placas,2.37,True)
    # Cerrar las caras por meridianos, sin cuerda recta en mitad del arco.
    v,f,w=o.formas[-1]
    n=len(sec)
    j=np.arange(53)
    from tinta import malla
    tri=np.r_[j,n-32-j][malla(2,len(j),False)]
    o.formas[-1]=(v,np.vstack([f,tri,tri+2*n]).astype(np.int32),w)
    for y,z in [(106,0),(82,-24),(82,24)]:
        d=unit(X+Z*z/114)
        tornillo(o,[119-.00435*z*z,y,z],d,6,False)
    p=cordon([(108,96,-35),(127,100,-39),(147,110,-42),(160,115,-38),(164,116,-25),
              (164,116,25),(160,115,38),(147,110,42),(127,100,39),(108,96,35)],180)
    o.tubo(p,6,2.39,28,Y)
    o.material='madera'
    pieza(o,[164,116,0],Z,[(-34,7),(-32,10),(-28,11),(0,10),(28,11),(32,10),(34,7)],
           2.72,[(2,1.47),(4,1.47)],76)
    o.gesto([(171.9,123.9,-26),(171.2,123.2,0),(171.9,123.9,26)],1.21,.31,X+Y)
    return o

def tapa(o):
    o.material='metal'
    o.torno(0,0,[(129,104),(133,106),(135,112),(137,118),(139,119),(141,117),(142,106),
       (144,103),(150,99),(156,87),(162,61),(165,37),(166,23)],2.79,
       [(5,1.41),(7,1.55)],196,suave=True)
    for a,b in [(13,88),(148,223),(242,286)]:
        o.trazo(aro([0,156.3,0],87,n=88,a=a,b=b),1.37,.31,Y)
    o.torno(0,0,[(165,26),(167,28),(169,26),(170,18)],2.05,[(2,1.35)],112)
    o.material='madera'
    o.torno(0,0,[(169,17),(173,15),(180,15),(186,22),(190,26),(195,27),
            (199,24),(201,16),(202,4)],2.68,[(6,1.39)],116,suave=True)
    o.trazo(aro([0,201,0],16,n=100),1.34,0,Y)

def modelo():
    o=Dibujo()
    o.material='metal'
    o.torno(0,0,[(0,92),(1,100),(4,107),(10,112),(19,114),(39,114.3),(107,114.5),
       (126,115),(130,117),(132,121),(135,122),(137,119),(136,114),(131,112),(107,111),
       (40,111),(20,110),(9,104),(5,92)],2.98,[(9,1.55)],240,abollar,True)
    for r in [79,89]:
        o.trazo(aro([0,0,0],r,n=168),1.39,0,-Y)
    for a,b in [(0,66),(118,196),(249,334)]:
        o.trazo(aro([0,14,0],113.7,n=112,a=a,b=b),1.46,.24)
    for ang in [-121,-117,-51,114,55]:
        y=np.linspace(16,114 if ang!=-117 else 68,84)
        a=np.radians(ang+(np.exp(-(y-16)/10)*3)+y/28)
        r=114.98-.96*np.exp(-(y-16)/7)
        o.trazo(abollar(np.c_[r*np.cos(a),y,r*np.sin(a)]),1.56,.32,[np.cos(a[40]),0,np.sin(a[40])])
    o.juntar(asa())
    o.juntar(asa(),angulo=180)
    tapa(o)
    return o
