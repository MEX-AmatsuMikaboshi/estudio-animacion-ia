"""Trazos de presión continua. Dibujo propio en gris, sin imágenes de entrada."""
import numpy as np
from PIL import Image, ImageDraw
from numba import njit

W, H = 1920, 1080
PAPEL = 254


def curva(p, muestras=14):
    """Interpola un trazo dibujado en coordenadas del plano o de la lámina."""
    p = np.array(p, dtype=float)
    p = np.vstack([p[0], p, p[-1]])
    a,b,c,d = [p[i:i+len(p)-3,None,:] for i in range(4)]
    t = (np.arange(muestras)/muestras)[None,:,None]
    q = b + .5*t*((c-a) + t*((2*a-5*b+4*c-d)+t*(3*(b-c)-a+d)))
    return np.vstack([q.reshape(-1,q.shape[-1]),p[-1]])


def pluma(d, p, ancho, color, escala=4, puntas=.32):
    q = curva(p)
    t = np.linspace(0,1,len(q))
    r = ancho*.5*(.91+.12*np.sin(5*t+.2)+.045*np.cos(11*t))
    r *= puntas+(1-puntas)*np.sin(np.pi*t)**.37
    v = np.gradient(q,axis=0)
    n = v[:,::-1]*[-1,1]*r[:,None]/np.maximum(.001, np.linalg.norm(v,axis=1)[:,None])
    d.polygon(list(map(tuple, np.round((np.vstack([q+n,(q-n)[::-1]])+.5)*escala))), color)


def estudio(revision=1):
    """Piso, dos cuadernos cerrados y lápiz. Una sola impresión para todo el plano."""
    s = 4
    img = Image.new("L",(W*s,H*s),PAPEL)
    d = ImageDraw.Draw(img)
    def linea(p,w=1.6,c=110,k=.46):
        if revision>=2:
            c = min(205,c+21)
            p = esquinas(p)
        pluma(d,p,w,c,s,k)
    def blanco(p):
        d.polygon([(x*s,y*s) for x,y in p],PAPEL)
    def pared(p,*args):
        if revision>=4:
            args=(args[0],min(212,args[1]+22),*args[2:])
        linea([(x,y-55*(revision>=2)) for x,y in p],*args)
    # Zoclo y tablas. Las juntas se pierden al acercarse al centro del plano.
    pared([(-20,606),(344,592),(633,579),(1117,562),(1536,542),(1940,527)],1.7,146,.9)
    pared([(-30,614),(166,606),(466,595),(735,583)],1.1,164)
    pared([(1336,561),(1605,549),(1940,536)],1.2,171)
    pared([(-30,670),(340,655),(710,638),(1142,621),(1540,602),(1940,586)],1.9,113,.9)
    pared([(-10,675),(96,670),(375,658)],1.25,144)
    pared([(1598,603),(1775,594),(1940,588)],1.35,143)
    pared([(1569,542),(1569.6,556),(1569,600)],1.05,159)
    linea([(-40,825),(370,804),(590,793),(804,783)],1.45,157)
    linea([(1193,766),(1472,752),(1940,729)],1.45,160)
    linea([(1626,745),(1660,821),(1705,919)],1.45,157)
    linea([(192 if revision>=2 else 139,612 if revision>=2 else 667),(82,728),(-25,840)],1.45,162)
    if revision>=4:
        linea([(-10,1024),(327,1008),(748,984)],1.6,134)
        linea([(1346,951),(1520,941),(1940,919)],1.45,142)
        linea([(448,1001),(406,1046),(360,1090)],1.5,145)
    else:
        linea([(-10,1018),(327,999),(814,972)],1.6,124)
        linea([(1128,953),(1489,933),(1940,907)],1.45,135)
        linea([(448,995),(406,1041),(360,1090)],1.5,145)
    for x,y,l in [(633,888,56),(652,893,14),(1574,864,79),(1643,867,17),
                  (73,940,41),(97,935,20),(1312,692,53),(1844,1010,90),
                  (1811,1017,61),(1224,1022,33),(1237,1025,56),(1450,767,22)]:
        linea([(x,y),(x+l*.4,y-.5),(x+l,y-l*.058)],1.1,157,.08)
    # Contacto con el suelo, con trazos, sin relleno de sombra.
    linea([(51,868),(203,881),(349,897),(520,852),(576,836)],2.4,106)
    linea([(112,877),(208,884),(289,894)],1.25,150)
    for i in range(12):
        linea([(157+16*i,871+1.8*i),(132+16*i,877+1.8*i)],1.45,132)
    # Cuaderno inferior, lomo a la izquierda.
    blanco([(93,818),(267,751),(523,777),(523,837),(355,896),(105,870),(93,863)])
    linea([(96,816),(88,833),(91,857),(103,870),(216,882),(350,896),(360,895),(525,838)],2.55,66,.82)
    linea([(96,815),(220,829),(358,844),(455,809),(528,782)],2.25,65,.85)
    linea([(96,817),(159,794),(248,760),(276,751),(434,770),(528,782)],1.85,92)
    linea([(353,845),(351,855),(350,884),(354,895)],2.7,74,.85)
    linea([(523,785),(521,807),(521,830),(525,837)],2.2,74,.85)
    linea([(350,890),(448,858),(521,831)],1.6,92)
    linea([(115,824),(108,835),(108,857),(116,871)],1.55,107)
    linea([(308,845),(303,854),(304,884),(307,891)],1.45,112)
    linea([(367,848),(414,832),(503,800)],1.3,133)
    linea([(391,868),(428,857),(468,842)],1.05,139)
    linea([(476,834),(501,825),(521,817)],1.4,138)
    for i in range(5):
        linea([(327+i*4,885),(332+i*4,874)],1.2,134)
    # Cuaderno superior, ligeramente torcido, cinta de tela.
    blanco([(112,750),(232,662),(503,711),(506,749),(386,842),(121,789),(112,782)])
    linea([(114,752),(110,765),(113,781),(125,789),(252,815),(382,841),(393,838),(506,750)],2.5,60,.9)
    linea([(114,750),(169,709),(226,664),(235,663),(326,678),(461,703),(503,711),(502,716),(426,771),(382,802),(369,802),(261,780),(114,750)],2.45,66,.93)
    linea([(114,755),(256,784),(375,808),(383,805),(496,721)],1.5,98)
    linea([(500,720),(499,729),(501,744),(505,750)],1.85,79)
    linea([(124,783),(228,805),(378,835),(389,832),(500,745)],1.65,90)
    linea([(380,805),(377,813),(378,828),(383,841)],2.15,72)
    linea([(132,756),(129,768),(132,786)],2,87)
    linea([(135,752),(188,712),(247,668)],1.6,96)
    linea([(140,754),(192,714),(249,670)],1.1,146)
    linea([(140,768),(227,785),(272,795)],1.25,131)
    linea([(253,802),(329,817),(370,824)],1.15,136)
    linea([(349,825),(366,827),(377,828)],1.1,129)
    linea([(386,813),(412,792),(478,745)],1.3,125)
    linea([(416,806),(475,760),(495,744)],1.15,143)
    cinta = [(220,787),(213,794),(201,819),(183,838),(198,835),(207,844),(223,817),(231,797),(240,791)]
    blanco(cinta)
    linea(cinta,1.9,77,.78)
    linea([(204,833),(215,818),(222,800)],1.2,119)
    # Lápiz afilado con virola y goma.
    def lap(p):
        return [(394+.97*x+.245*y,970-.245*x+.97*y) for x,y in p]
    linea(lap([(-18,8),(61,9),(169,10),(233,10)]),1.9,99)
    linea(lap([(101,12),(180,12),(213,12)]),1.3,151)
    p=lap([(0,-7),(174,-7),(206,0),(174,7),(0,7),(-3,4),(-3,-4),(0,-7)])
    blanco(p)
    linea(p[:2],2.1,60,.9)
    linea(p[1:5],1.95,59,.9)
    linea(p[4:],1.9,59,.8)
    linea(lap([(175,-7),(172,-3),(175,1),(172,4),(175,7)]),1.65,82)
    linea(lap([(191,-3),(194,0),(191,3)]),2,65)
    linea(lap([(192,0),(199,0),(206,0)]),3.2,49)
    for x in (14,17,25,28):
        linea(lap([(x,-7),(x-1,0),(x,7)]),1.55,89)
    for y in (-3,4):
        linea(lap([(28,y),(92,y+.25),(172,y)]),1.33,87)
    return img.resize((W,H),Image.Resampling.LANCZOS)

@njit
def triangulo(zbuf, a,b,c):
    x,y,z = a
    u,v,h = b[0]-x, b[1]-y, b[2]-z
    m,n,l = c[0]-x, c[1]-y, c[2]-z
    det = u*n-v*m
    if abs(det)<1e-8:
        return
    for j in range(max(0,int(min(y,b[1],c[1]))), min(zbuf.shape[0],int(max(y,b[1],c[1]))+1)):
        for i in range(max(0,int(min(x,b[0],c[0]))), min(zbuf.shape[1],int(max(x,b[0],c[0]))+1)):
            p = ((i-x)*n-(j-y)*m)/det
            q = ((j-y)*u-(i-x)*v)/det
            if p>=-1.e-6 and q>=-1.e-6 and p+q<=1.000001:
                zbuf[j,i] = max(zbuf[j,i], z+p*h+q*l)


@njit
def superficie(p,zbuf):
    for j in range(p.shape[0]-1):
        for i in range(p.shape[1]-1):
            a,b,c,d = p[j,i],p[j,i+1],p[j+1,i+1],p[j+1,i]
            triangulo(zbuf,a,b,c)
            triangulo(zbuf,a,c,d)


@njit
def segmento(ink, zbuf, a, b, r1, r2, tono):
    dx,dy,dz = b[0]-a[0],b[1]-a[1],b[2]-a[2]
    pasos = 1+int(np.hypot(dx,dy)*.84)
    for k in range(pasos+1):
        t = k/pasos
        x,y,z = a[0]+dx*t,a[1]+dy*t,a[2]+dz*t
        r = r1+(r2-r1)*t
        j,i = int(y+.5),int(x+.5)
        if not (0<=j<ink.shape[0] and 0<=i<ink.shape[1]):
            continue
        if zbuf[j,i] > z+2.0:
            continue
        for f in range(max(0,int(y-r)),min(ink.shape[0],int(y+r)+1)):
            dy2 = (f-y)**2
            for col in range(max(0,int(x-r)),min(ink.shape[1],int(x+r)+1)):
                if (col-x)**2+dy2<=r*r:
                    ink[f,col] = min(ink[f,col],tono)


@njit
def trazo(ink,zbuf,p,r,tono):
    for i in range(len(p)-1):
        segmento(ink,zbuf,p[i],p[i+1],r[i],r[i+1],tono)


@njit
def quiebres(ink,zbuf,m,q,radio):
    # La silueta puede atravesar el interior al verse de canto.
    puntos = np.zeros((4,3))
    for j in range(m.shape[0]-1):
        for i in range(m.shape[1]-1):
            n = 0
            for x,y,dx,dy in ((0,0,1,0),(1,0,0,1),(0,1,1,0),(0,0,0,1)):
                a = q[j+y,i+x]
                b = q[j+y+dy,i+x+dx]
                if (a<0) != (b<0):
                    for h in range(3):
                        puntos[n,h] = (a*m[j+y+dy,i+x+dx,h]-b*m[j+y,i+x,h])/(a-b)
                    n += 1
            if n>=2:
                segmento(ink,zbuf,puntos[0],puntos[1],radio,radio,30)


def dibujar(fondo, malla, datos, blanda=False):
    from caida import camara
    s = 4
    p = camara(datos,malla)
    final = datos.get("version",1)>=4
    if final:
        # Suavizado de una esquina de tinta, del orden de un milímetro.
        for j,i,dj,di,fuerza in [(0,0,1,1,.28),(-1,0,-2,1,.33),
                                  (0,-1,1,-2,.22),(-1,-1,-2,-2,.36)]:
            p[j,i]+=fuerza*(p[dj,i]+p[j,di]-2*p[j,i])
    izq, arriba = np.floor(p[:,:,:2].min((0,1))-12).astype(int)
    der, abajo = np.ceil(p[:,:,:2].max((0,1))+12).astype(int)
    if min(izq,arriba,W-der,H-abajo)<0:
        raise ValueError(f"Sale de cuadro: {izq,arriba,der,abajo}")
    zona = (izq,arriba,der,abajo)
    local = (p-[izq-.5,arriba-.5,0])*[s,s,1]
    zbuf = np.full(((abajo-arriba)*s,(der-izq)*s), -1e5, np.float32)
    superficie(local,zbuf)
    ink = np.full(zbuf.shape,255,np.uint8)
    du = np.gradient(local,axis=1)
    dv = np.gradient(local,axis=0)
    normal = du[:,:,0]*dv[:,:,1]-du[:,:,1]*dv[:,:,0]
    fina = datos.get("version",1)>=3
    if fina:
        # Una muestra vecina no debe comerse la línea de un borde rasante.
        zvisible = np.minimum.reduce([zbuf, np.roll(zbuf,1,0),np.roll(zbuf,-1,0),
                                      np.roll(zbuf,1,1),np.roll(zbuf,-1,1)])
        apoyo(ink,zbuf,local,malla,s)
    else:
        zvisible = zbuf
    quiebres(ink,zvisible,local,normal,s*1.45)
    for i,borde in enumerate([local[0],local[:,-1],local[-1,::-1],local[::-1,0]]):
        t = np.linspace(0,1,len(borde))
        grosor = [2.9,3.3,3.9,3.3][i]
        r = s*.5*grosor*(1+.13*np.sin(5*t+i)+.07*np.cos(9*t+3*i))
        if final:
            # La presión también cae en las puntas. Sin ruido temporal.
            r*=(.83+.17*np.sin(np.pi*t)**.40)
        if fina:
            r *= 1.+.07*np.cos(16*t+2*i)-.035*np.sin(24*t+4*i)
            if blanda:
                r *= .9
        trazo(ink,zvisible,borde,r,24)
    if datos.get("version",1)>=2:
        detalles(local,normal,ink,zvisible,s,blanda,fina)
    mascara = Image.fromarray(np.where((zbuf>-1e4)|(ink<255),255,0).astype('uint8'))
    capa = Image.fromarray(ink)
    tam = (der-izq,abajo-arriba)
    img = fondo.copy()
    img.paste(PAPEL,zona,mascara.resize(tam,Image.Resampling.LANCZOS))
    tinta = np.minimum(img.crop(zona),capa.resize(tam,Image.Resampling.LANCZOS))
    img.paste(Image.fromarray(tinta),zona)
    return img

def esquinas(p):
    # Limita el alcance de la tangente al cambiar de un trazo largo a uno breve.
    q=[p[0]]
    for i in range(1,len(p)-1):
        a,b,c=np.asarray(p[i-1:i+2],float)
        izq,der=np.linalg.norm(b-a),np.linalg.norm(c-b)
        if izq>der*2.3:
            q.append(b+(a-b)*der/izq)
        q.append(b)
        if der>izq*2.3:
            q.append(b+(c-b)*izq/der)
    return q+[p[-1]]

def muestrear(m,q):
    # El dibujo vive en las coordenadas de la lámina, no en la pantalla.
    x,y = (.5+.5*q).T
    i,j = x*(m.shape[1]-1),y*(m.shape[0]-1)
    ix = np.clip(i.astype(int),0,m.shape[1]-2)
    iy = np.clip(j.astype(int),0,m.shape[0]-2)
    u,v = (i-ix)[:,None],(j-iy)[:,None]
    return (1-v)*((1-u)*m[iy,ix]+u*m[iy,ix+1])+v*((1-u)*m[iy+1,ix]+u*m[iy+1,ix+1])


def detalles(local,normal,ink,zbuf,s,blanda,fina):
    def marca(q, ancho=1.9, tono=65, reverso=False):
        xy=muestrear(local,q)
        t=np.linspace(0,1,len(q))
        r=s*.5*ancho*(.18+.91*np.sin(np.pi*t)**.42)
        if not reverso:
            area=muestrear(normal[:,:,None],q)[:,0]
            r *= np.clip(area/(s*s*3.0),0.,1.)
        if fina and not reverso:
            r*=np.clip((area/(s*s)-.7)/4.,0.,1.)
        trazo(ink,zbuf,xy,r,tono)
    if blanda:
        for f in (.865,.912):
            for signo in (-1,1):
                t=np.linspace(-f,f,155)
                c=np.full_like(t,signo*f)
                marca(np.stack([t,c],axis=1),1.45,106,True)
                marca(np.stack([c,t],axis=1),1.45,106,True)
        return
    # Ramita dibujada a pluma, visible solo por la cara de arriba.
    def rama(p, ancho=1.95):
        marca(curva(p)*[.009,.01165]+([.49,.38] if fina else [.55,.49]),ancho,52)
    rama([(-4,27),(-3,15),(0,3),(8,-9),(11,-21)],2.35)
    rama([(-2,11),(-9,8),(-14,0),(-17,-9),(-8,-5),(-3,2),(-2,11)])
    rama([(-2,16),(3,9),(12,5),(21,6),(16,12),(9,16),(-2,16)])
    rama([(8,-9),(5,-18),(7,-28),(14,-36),(16,-27),(14,-17),(8,-9)])
    rama([(1,1),(4,-5),(12,-10),(24,-12),(20,-6),(14,-2),(1,1)],1.8)
    rama([(-5,7),(-9,1),(-10,-1)],1.25)
    rama([(3,13),(8,11),(12,10)],1.3)
    rama([(-12,24),(-3,27),(11,28)],1.65)
    marca(curva([(.73,.935),(.86,.904),(.933,.856),(.976,.767)]),1.65,93,True)

def apoyo(ink,zbuf,p,m,s):
    """Trazos a ras del piso a medida que lo alcanza el borde cercano."""
    if m[:,:,1].min()>53:
        return
    for ini,fin,debajo,desplazado,ancho,tono in [
            (4,78,3.0,2.,3.7,88),(6,31,5.7,-6.,1.55,125),
            (53,85,5.2,8.,2.15,117),(64,82,8.4,9.5,1.35,150)]:
        q=p[-1,ini:fin].copy()
        h=m[-1,ini:fin,1]
        q[:,0]+=s*desplazado
        q[:,1]+=s*(debajo+.81*h)
        q[:,2]-=80.
        t=np.linspace(0,1,len(q))
        peso=np.sin(np.pi*t)**.5*np.clip(1.-h/46,0.,1.)**2
        trazo(ink,zbuf,q,s*.5*ancho*peso,tono)
