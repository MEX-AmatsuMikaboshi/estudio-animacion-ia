"""Frutero de loza pintada. Cada fruta se posa sobre lo anterior."""
from taller import *
from tinta import proyectar_caras
VISTAS=[(-9,18),(-58,6),(142,43)]
PAPEL=dict(grosor=1.39)
def fruta(k,a,b,hoja):
    q=Dibujo()
    q.material='cuenco'
    if k=='pera':
        perfil=[(1,2),(0,11),(5,20),(17,30),(32,35),(47,32),(66,22),(88,14),(94,8),(92,2)]
        alt=92
    elif k=='manzana':
        perfil=[(5,1),(0,15),(4,23),(17,33),(42,41),(57,39),(69,30),(72,19),(64,6),(59,1)]
        alt=60
    else:
        perfil=[(0,1),(2,15),(10,28),(25,37),(42,39),(62,32),(73,21),(78,7),(77,2)]
        alt=77
    def lobulos(p):
        x,y,z=np.moveaxis(p,-1,0)
        t=np.arctan2(z,x)
        f=np.cos(5*t+a)
        if k=='manzana':
            y+=2.4*f*(y/70)**4
            x*=1+.032*f
            z*=1+.032*f
        if k=='pera':
            x+=.0011*(y-30)**2
        return p
    q.torno(0,0,perfil,2.19,[],86,lobulos,True)
    if k!='naranja':
        c=np.array([4 if k=='pera' else 0,alt,0])
        q.tubo(curva(c+np.array([(0,-2,0),(2,8,0),(5,17,-1),(5,23,-1)])),2.2,1.75,14,Z)
        if k=="manzana": q.trazo(aro(c+7*Y,7,"y",48,197,329),1.24,.26)
        if hoja:
            t=np.linspace(0,1,48)[:,None]
            r=c+[4,17,-1]+t*[42,10,-8]+np.sin(pi*t)*[0,9,-3]
            w=np.sin(pi*t**.85)*[0,8,6]
            q.material='hoja'
            q.superficie([r-w,r+np.sin(t*pi)*[0,1,-3],r+w],1.84)
            q.trazo((r+np.sin(t*pi)*[0,1,-3])[3:37],1.06,.29)
    else:
        q.trazo(aro([0,78,0],4.1),1.24,0)
    mover(q,np.eye(3),(0,-35,0))
    return mover(q,rot(Z,a)@giro(b),(0,35,0))
def bajar(o,q):
    # Proyección vertical a medio milímetro. La distancia de caída se calcula
    # entre la cara inferior de la fruta y el punto más alto ya ocupado.
    def techo(obj,s):
        z=np.zeros((750,750),np.float32)
        idx=np.zeros_like(z,np.int16)
        for v,f,_ in obj.formas:
            p=v[:,[0,2,1]]*[2,2,s]+[375,375,500]
            proyectar_caras(p,f,1,z,idx)
        return z
    a=techo(o,1)
    b=techo(q,-1)
    alto=float(np.max(a+b))-1000
    assert 15<alto<225
    o.juntar(q,(0,alto,0))
    return alto
def modelo():
    o=Dibujo()
    o.material='cuenco'
    o.torno(0,0,[(0,66),(5,70),(9,69),(14,56),(22,50),(31,61),(43,95),
        (58,117),(83,139),(104,149),(109,154),(114,154),(116,149),
        (111,144),(82,131),(52,96),(42,66),(40,2)],2.63,[(2,1.37),(5,1.34),(10,1.42),(12,1.49)],152,suave=True)
    # Pinceladas en forma de hojas, sobre la curva del plato.
    for i in range(11):
        a=i*2*pi/11
        for lado in [-1,1]:
            t=np.linspace(0,1,50)
            ang=a+lado*(.01+.21*t)
            y=63+(30+3*np.sin(i))*t
            def rama(h):
                r=np.interp(h,[58,70,83,94,104],[117,129,139,145,149])+.54
                return np.c_[r*np.cos(ang),h,r*np.sin(ang)]
            p=np.sin(t*pi)*6
            o.trazo(np.vstack([rama(y+p),rama(y-p)[::-1]]),1.42,.08,[np.cos(a),-.79,np.sin(a)])
    o.caidas=[]
    for k,x,z,a,b,h in [
          ('naranja',0,0,12,47,False),('manzana',-74,41,17,-28,False),
          ('pera',81,35,-29,7,True),('manzana',14,-85,16,5,True),
          ('naranja',-76,-49,-19,-41,False),('naranja',-3,87,-6,-23,False),
          ('manzana',70,-45,-9,8,False),('pera',-33,18,64,37,True)]:
        q=fruta(k,a,b,h)
        mover(q,np.eye(3),(x,0,z))
        o.caidas.append(bajar(o,q))
    return o
