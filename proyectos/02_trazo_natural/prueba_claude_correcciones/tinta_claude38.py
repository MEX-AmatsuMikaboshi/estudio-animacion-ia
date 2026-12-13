"""La pluma de Claude para las correcciones (encargo 45).

Sale de `prueba_claude_cuarto/tinta.py` (encargo 38), que a su vez es copia de la pluma de
Astra 6.3. Lo que cambia aquí está marcado con «45»; lo demás es igual, línea por línea:

1. Regla 24 (`prueba_astra_cocina/RECETA_8.md`): una marca de adentro con normal se adelgaza
   poco a poco al voltearse su cara, con el factor u²(3 − 2u), u = coseno / 0.36. Antes se
   apagaba de golpe cuando el coseno bajaba de 0.045.
2. El pincel resuelve cada trazo completo antes de entintar y no deja pedacitos de menos de
   6.5 px entre dos tapados (copiado de `prueba_astra_cocina/tinta.py`, función `pincel`).
3. Material `tela_lisa`: tela con la presión de la tela, pero sin la línea por salto de
   profundidad. Para piezas que no se doblan sobre sí mismas (cuerpo y tirantes de la
   mochila): esa línea salía en puntitos en la silueta y hacía que la tela ganara y perdiera
   líneas al girar.
4. Pliegues vivos (regla 20): en una tela marcada con `pliegue_vivo`, cada doblez es una sola
   línea, la orilla de la tela que queda adelante, calculada para la cámara de cada dibujo
   (método de `prueba_comedor_cortinas/cortinas.py`, función `dobleces`, generalizado a
   cualquier dirección de vista).
5. La línea de la tela que se tapa a sí misma (la de la «38») entra poco a poco pasando el
   umbral, como en `prueba_astra_cocina/tinta.py`: cerca del umbral ya no sale en puntitos.
6. Dos piezas seguidas de la misma tela (`tela` y `tela_lisa`) no llevan junta donde se tocan.
"""
import os
os.environ['CUDA_VISIBLE_DEVICES']='-1'
for key in ('OMP','MKL','OPENBLAS','NUMEXPR','NUMBA','BLIS'):
    os.environ[key+'_NUM_THREADS']='1'
from math import ceil, floor, sqrt, sin, pi
import numpy as np
from PIL import Image
from numba import njit
from scipy.interpolate import CubicSpline

GRADUAL=True   # 45: regla 24

def curva(p, n=72):
    p=np.asarray(p,dtype=float)
    if len(p)<3:
        return np.linspace(*p,n)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)**.6)]
    return CubicSpline(d,p,bc_type="natural")(np.linspace(0,d[-1],n))

def giro(a):
    t=np.radians(a)
    c,s=np.cos(t),np.sin(t)
    return np.array([[c,0,-s],[0,1,0],[s,0,c]])

def anillo(w,d,r,n=10,rectas=1):
    r=min(w*.499,d*.499,r)
    pts=[]
    for i,(x,z) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        a=(i+np.arange(n+1)/n)*pi*.5
        pts.append(np.c_[x*(w/2-r)+r*np.cos(a),z*(d/2-r)+r*np.sin(a)])
    return np.concatenate([np.vstack([p,np.linspace(p[-1],pts[(i+1)%4][0],rectas+1)[1:-1]])
                           for i,p in enumerate(pts)])

def aro(c,r,eje='y',n=80,a=0,b=360):
    t=np.linspace(np.radians(a),np.radians(b),n)
    rx,ry=np.broadcast_to(r,2)
    return c+np.array([rx*np.cos(t),ry*np.sin(t),0*t])[list(dict(y=(0,2,1),z=(0,1,2),x=(2,0,1))[eje])].T

def malla(n,m,circular):
    g=np.arange(n*m).reshape(n,m)
    if circular:
        g=np.column_stack([g,g[:,0]])
    i,j,k,l=[a.ravel() for a in (g[:-1,:-1],g[:-1,1:],g[1:,1:],g[1:,:-1])]
    return np.vstack([np.c_[i,j,k],np.c_[i,k,l]]).astype(np.int32)

class Dibujo:
    def __init__(self):
        self.formas=[]
        self.material="madera"
        self.materiales=[]
        self.lineas=[]
        self.vivos=[]      # 45: telas con pliegues calculados para cada cámara

    def juntar(self,otro,pos=(0,0,0),angulo=0):
        self.materiales.extend(otro.materiales)
        m=giro(angulo)
        for v,f,w in otro.formas:
            self.formas.append((v@m+pos,f,w))
        for v,w,p,n in otro.lineas:
            self.lineas.append((v@m+pos,w,p,None if n is None else n@m))
        for g,w,op in getattr(otro,'vivos',()):
            self.vivos.append((g@m+pos,w,op))

    def superficie(self,pts,peso=2.4,circular=False,tapas=False):
        p=np.asarray(pts,float)
        n,m,_=p.shape
        v=p.reshape(-1,3)
        f=malla(n,m,circular)
        if tapas:
            a=np.arange(m)
            t=np.c_[a,np.roll(a,1),a*0+len(v)]
            f=np.vstack([f,t,t+[(n-1)*m,(n-1)*m,1]]).astype(np.int32)
            v=np.vstack([v,p[0].mean(0),p[-1].mean(0)])
        self.materiales.append(self.material)
        self.formas.append((v,f,peso))

    def superficie_caras(self,v,f,peso=2.4):
        self.materiales.append(self.material)
        self.formas.append((np.asarray(v,float),np.asarray(f,np.int32),peso))

    def forma_libre(self,v,f,peso):
        self.materiales.append(self.material)
        self.formas.append((np.asarray(v,float),np.asarray(f,np.int32),peso))

    def trazo(self,p,w=1.45,puntas=.2,normal=None):
        if w>0:
            self.lineas.append((np.asarray(p,float),w,puntas,None if normal is None else np.asarray(normal,float)))

    def gesto(self,p,w=1.35,puntas=.32,normal=None):
        self.trazo(curva(p),w,puntas,normal)

    def pliegue_vivo(self,grid,peso=1.4,minimo=5.,largo=24,hueco=6):
        """45: la malla `grid` (filas, columnas, 3) lleva sus dobleces calculados en cada
        dibujo. Las filas deben ir a lo largo de los dobleces y las columnas cruzarlos."""
        self.vivos.append((np.asarray(grid,float),peso,dict(minimo=minimo,largo=largo,hueco=hueco)))

    def caja(self,c,tam,r=4,peso=2.45,canto=1.55,*,deformar=None,bisel=None,
             vertical=True,div=1,tapas=True):
        x,y,z=c
        w,h,d=tam
        r=min(r,w*.49,d*.49)
        b=min(h*.45,r*.94, r*.68 if bisel is None else bisel)
        puntos=[]
        def forma(u,v):
            plano=anillo(w-2*v,d-2*v,r-v,10,div)
            return np.c_[plano[:,0],plano[:,0]*0+u,plano[:,1]]
        for signo in [-1,1]:
            for a in np.linspace(pi/2,0,6)[::(-signo)]:
                puntos.append(forma(signo*(h/2-b+b*np.sin(a)),b*(1-np.cos(a))))
            if signo<0:
                for u in np.linspace(-h/2+b,h/2-b,div+1)[1:-1]:
                    puntos.append(forma(u,0))
        def poner(p):
            return (p if deformar is None else deformar(p.copy()))+np.array(c)
        grid=poner(np.array(puntos))
        self.superficie(grid,peso,True,tapas)
        if tapas and deformar is not None and div>1:
            v,f,ancho=self.formas[-1]
            m=grid.shape[1]
            idx=np.arange(21+div)
            extremos=np.array([idx,m-div-idx])
            tri=extremos.ravel()[malla(2,len(idx),False)]
            self.formas[-1]=(v[:-2],np.vstack([f[:-2*m],tri,tri+(len(grid)-1)*m]),ancho)
        if canto:
            for signo in (-1,1):
                q=poner(forma(signo*(h/2-b*.27),b*.24))
                self.trazo(np.vstack([q,q[0]]),canto,0,(0,signo,0))
            if vertical:
                for i,(a,s) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                    self.trazo(grid[4:-4,i*(10+div)+5],canto,.07,(a,0,s))

    def torno(self,x,z,perfil,peso=2,aros=(),n=64,transformar=None,suave=False):
        n=max(n,96)
        if suave:
            from scipy.interpolate import PchipInterpolator
            alturas,radios=np.array(perfil,float).T
            y=np.linspace(alturas[:-1],alturas[1:],6,endpoint=False).T.ravel()
            y=np.r_[y,alturas[-1]]
            if np.all(np.diff(alturas)>0):
                perfil=list(zip(y,PchipInterpolator(alturas,radios)(y)))
                aros=[(i*6,w) for i,w in aros]
        t=np.arange(n)*2*pi/n
        m=np.array([np.c_[x+r*np.cos(t),t*0+y,z+r*np.sin(t)] for y,r in perfil])
        if transformar is not None:
            m=transformar(m)
        self.superficie(m,peso,True,True)
        for i,w in aros:
            self.trazo(np.vstack([m[i],m[i,0]]),w,0)

    def tubo(self,camino,radio,peso=2.2,n=20,eje=(1,0,0),aros=()):
        p=np.array(camino,float)
        tang=np.gradient(p,axis=0)
        u=np.cross(tang,eje)
        u/=np.linalg.norm(u,axis=1,keepdims=True)
        v=np.cross(u,tang)
        v/=np.linalg.norm(v,axis=1,keepdims=True)
        a=(2*pi/n)*np.arange(n)[None,:,None]
        r=np.broadcast_to(radio,len(p))[:,None,None]
        pts=p[:,None,:]+r*(np.cos(a)*u[:,None,:]+np.sin(a)*v[:,None,:])
        self.superficie(pts,peso,True,True)
        for i,w in aros:
            self.trazo(np.vstack([pts[i],pts[i,0]]),w,0)

    def limites(self):
        v=np.vstack([p for p,_,_ in self.formas])
        centro=(v.min(0)+v.max(0))*.5
        return centro,np.linalg.norm(v-centro,axis=1).max()

@njit
def proyectar_caras(pts,caras,ident,zbuf,partes):
    alto,ancho=zbuf.shape
    for i,j,k in caras:
        x,y,z=pts[i]
        u,v,b=pts[j]
        h,l,c=pts[k]
        x0=max(0,ceil(min(x,u,h)))
        y0=max(0,ceil(min(y,v,l)))
        x1=min(ancho-1,floor(max(x,u,h)))
        y1=min(alto-1,floor(max(y,v,l)))
        u-=x
        h-=x
        v-=y
        l-=y
        det=u*l-h*v
        if abs(det)<1.e-10:
            continue
        for iy in range(y0,y1+1):
            dy=iy-y
            for ix in range(x0,x1+1):
                dx=ix-x
                a1=(dx*l-dy*h)/det
                if a1< -1.e-7 or a1>1.0000001:
                    continue
                a2=(u*dy-v*dx)/det
                if a2< -1.e-7 or a1+a2>1.0000001:
                    continue
                iz=z+(b-z)*a1+(c-z)*a2
                if iz>zbuf[iy,ix]:
                    zbuf[iy,ix]=iz
                    partes[iy,ix]=ident

@njit
def pluma(im,x,y,r):
    h,w=im.shape
    for i in range(max(0,ceil(y-r-.5)),min(h,floor(y+r+.5)+1)):
        for j in range(max(0,ceil(x-r-.5)),min(w,floor(x+r+.5)+1)):
            d=sqrt((i-y)**2+(j-x)**2)-r
            if d<.5:
                im[i,j]=min(im[i,j],max(0,int(255*(.5+d))))

@njit
def contornos(im,zbuf,partes,pesos,material,esc,umbral,dist,salto):
    h,w=im.shape
    for i in range(1,h):
        for j in range(1,w):
            a=partes[i,j]
            for di,dj in ((-1,0),(0,-1)):
                b=partes[i+di,j+dj]
                # 45: una tela partida en dos piezas seguidas (tela y tela lisa) no lleva
                # junta donde las dos se tocan a la misma profundidad.
                if a!=b and abs(a-b)==1 and a>0 and b>0 and material[a]+material[b]==12 \
                        and (material[a]==1 or material[b]==1):
                    if abs(dist/max(zbuf[i,j],1e-6)-dist/max(zbuf[i+di,j+dj],1e-6))<salto:
                        continue
                if a==b:
                    if a>0 and material[a]==1:
                        z1=dist/max(zbuf[i,j],1e-6)
                        z2=dist/max(zbuf[i+di,j+dj],1e-6)
                        if abs(z1-z2)>salto:
                            # 45: entra poco a poco, como en prueba_astra_cocina/tinta.py:
                            # cerca del umbral la línea es fina y no sale en puntitos.
                            pluma(im,j+dj*.5,i+di*.5,pesos[a]*.62*esc*.5*min(1.,(abs(z1-z2)-salto)/40.))
                    continue
                primero=zbuf[i,j]>zbuf[i+di,j+dj]
                idx=a if primero else b
                peso=pesos[idx]
                if peso<=0:
                    continue
                exterior=(a==0 or b==0)
                fuerza=1.15 if exterior else .88
                if di and i>=4 and i+3<h:
                    if partes[i-4,j]==b and partes[i+3,j]==a:
                        fuerza*=.965 if primero else 1.075
                if not exterior and abs(zbuf[i,j]-zbuf[i+di,j+dj])<umbral:
                    fuerza*=.86
                mat=material[idx]
                if mat==1 or mat==11:   # 45: la tela lisa conserva la presión de la tela
                    fuerza*=1.+.195*sin((i+.63*j)/esc*.036)+.096*sin((j-.32*i)/esc*.061)
                elif mat==2:
                    fuerza*=1.10+.22*sin((i-.5*j)/esc*.093)
                elif mat==3:
                    fuerza*=.82+.025*sin((j-i)/esc*.013)
                elif mat==4:
                    fuerza*=.86+.13*sin((j+i)/esc*.091)
                else:
                    fuerza*=.96+.082*sin((i+.51*j)/esc*.018)+.048*sin((j-.39*i)/esc*.012)
                pluma(im,j+dj*.5,i+di*.5,peso*fuerza*esc*.5)

@njit
def pincel(im,zbuf,pts,ancho,entrar,salir,tol):
    # 45: copiado de prueba_astra_cocina/tinta.py. Cada trazo se resuelve completo antes de
    # entintar: un tramo visible de menos de 6.5 px entre dos tapados no deja motas.
    h,w=im.shape
    total=0.
    largo=np.empty(len(pts)-1)
    for i in range(len(largo)):
        largo[i]=sqrt((pts[i+1,0]-pts[i,0])**2+(pts[i+1,1]-pts[i,1])**2)
        total+=largo[i]
    if ancho<.045 or total<.1:
        return
    muestras=np.empty((int(total/.64)+2*len(largo)+2,4))
    cuenta=0
    s=0.
    for i in range(len(largo)):
        x0,y0,z0=pts[i]
        x1,y1,z1=pts[i+1]
        n=max(1,ceil(largo[i]/.64))
        for k in range(n+1):
            t=k/n
            x=x0+t*(x1-x0)
            y=y0+t*(y1-y0)
            if x<1 or y<1 or x>=w-2 or y>=h-2:
                continue
            u,v=int(x),int(y)
            iz=z0+t*(z1-z0)
            vecino=min(zbuf[v,u],zbuf[v+1,u],zbuf[v,u+1],zbuf[v+1,u+1])
            p=(s+largo[i]*t)/total
            muestras[cuenta,0]=x
            muestras[cuenta,1]=y
            muestras[cuenta,2]=p
            muestras[cuenta,3]=1. if iz+tol>=vecino else 0.
            cuenta+=1
        s+=largo[i]
    i=0
    while i<cuenta:
        if muestras[i,3]==0:
            i+=1
            continue
        a=i
        while i<cuenta and muestras[i,3]:
            i+=1
        if a>0 and i<cuenta and (muestras[i-1,2]-muestras[a,2])*total<6.5:
            continue
        for j in range(a,i):
            x,y,p=muestras[j,0],muestras[j,1],muestras[j,2]
            val=1.
            if entrar>0:
                val=min(val,p/entrar)
            if salir>0:
                val=min(val,(1-p)/salir)
            val=(.11+.89*sqrt(max(0.,val)))*(.94+.12*sin(4.4*p+.25))
            pluma(im,x,y,ancho*val*.5)

def camara(ojo,mira):
    ojo,mira=np.asarray(ojo,float),np.asarray(mira,float)
    d=mira-ojo
    dist=float(np.linalg.norm(d))
    d/=dist
    b=np.degrees(np.arcsin(-d[1]))
    a=np.degrees(np.arctan2(-d[0],d[2]))
    return (float(a),float(b)),mira,dist

def dobleces(m,ojo,minimo=5.,largo=24,hueco=6):
    """45: orilla de cada doblez vista desde el ojo: donde la tela se voltea.
    Generaliza `dobleces` de prueba_comedor_cortinas/cortinas.py a cualquier dirección de
    vista: lo que una orilla tapa se mide en el plano perpendicular a la mirada."""
    from scipy.ndimage import gaussian_filter1d
    du=np.gradient(m,axis=1)
    dv=np.gradient(m,axis=0)
    mira=m-ojo
    g=(np.cross(du,dv)*mira).sum(-1)
    vivas,listas=[],[]
    for i in range(len(m)):
        j=np.flatnonzero(g[i,:-1]*g[i,1:]<0)
        j=j[(j>2)&(j<m.shape[1]-4)]
        cruces=[(k+g[i,k]/(g[i,k]-g[i,k+1]),np.sign(g[i,k])) for k in j]
        frente=np.sign(g[i].sum())
        buenos,n=[],0
        while n<len(cruces):
            par=cruces[n:n+2]
            if par[0][1]==frente and len(par)==2:
                a,b=(m[i,int(round(v))] for v,_ in par)
                d=a-ojo
                d=d/np.linalg.norm(d)
                ab=a-b
                tapa=np.linalg.norm(ab-np.dot(ab,d)*d)
                if tapa>minimo:
                    antes=m[i,max(0,int(par[0][0])-8)]
                    luego=m[i,min(m.shape[1]-1,int(par[1][0])+8)]
                    cerca=np.linalg.norm(antes-ojo)<np.linalg.norm(luego-ojo)
                    buenos.append(par[0] if cerca else par[1])
                n+=2
            else:
                buenos.append(par[0])
                n+=1
        cruces=buenos
        siguen=[]
        for c in vivas:
            u,signo=c['u'][-1],c['signo']
            cerca=[(abs(v-u),n) for n,(v,sg) in enumerate(cruces) if sg==signo]
            if cerca and min(cerca)[0]<6:
                n=min(cerca)[1]
                v=cruces.pop(n)[0]
                c['u'].extend(np.linspace(u,v,c['falta']+2)[1:])
                c['falta']=0
                siguen.append(c)
            elif c['falta']<hueco:
                c['falta']+=1
                siguen.append(c)
            else:
                listas.append(c)
        vivas=siguen+[dict(ini=i,u=[v],signo=sg,falta=0) for v,sg in cruces]
    for c in listas+vivas:
        if len(c['u'])<largo:
            continue
        u=gaussian_filter1d(np.array(c['u']),1.5)
        fila=np.arange(c['ini'],c['ini']+len(u))
        k=np.clip(np.floor(u).astype(int),0,m.shape[1]-2)
        r=(u-k)[:,None]
        p=m[fila,k]*(1-r)+m[fila,k+1]*r
        v=ojo-p
        p=p+3*v/np.linalg.norm(v,axis=1,keepdims=True)
        yield p,(0 if fila[0]==0 else .30),(0 if fila[-1]==len(m)-1 else .30)

CERCA=60.
SALTO_TELA=45.
MATERIALES=dict(madera=0,tela=1,barro=2,vidrio=3,hoja=4,metal=0,plastico=0,papel=0,tela_lisa=11)

def dibujar(obj,ang,tam=(1800,1800),lado=1610,*,centro=None,dist=None,
            foco=None,despl=(0,0),grosor=1.,ss=3):
    piv,radio=obj.limites()
    if centro is None:
        centro=piv
    if dist is None:
        dist=4.4*radio
    w,h=tam
    a,b=ang
    c,s=np.cos(np.radians(b)),np.sin(np.radians(b))
    mat=giro(a)@np.array([[1.,0,0],[0,-c,-s],[0,-s,c]])
    ojo=centro+mat[:,2]*(-dist)
    def cam(p):
        return (p-centro)@mat+[0,0,dist]
    def plano(q):
        return q[:,:2]/q[:,2,None]
    caras=[]
    assert len(obj.materiales)==len(obj.formas),(len(obj.materiales),len(obj.formas))
    tipos=[0]
    for (p,f,t),m in zip(obj.formas,obj.materiales):
        q=cam(p)
        if q[:,2].min()<=CERCA:
            f=f[(q[f,2]>CERCA).all(1)]
            if not len(f):
                continue
        caras.append((q,f,t))
        tipos.append(MATERIALES[m])
    tipos=np.array(tipos,np.int64)
    if foco is None:
        pts=plano(np.vstack([p[np.unique(f)] for p,f,_ in caras]))
        delta=np.ptp(pts,axis=0)
        foco=lado/delta.max()
        despl=-(pts.min(0)+pts.max(0))*.5*foco
    offset=ss*(np.array([w,h])*.5+despl)-.5
    def proy(q):
        z=np.maximum(q[:,2],CERCA)
        return np.c_[q[:,:2]/z[:,None]*foco*ss+offset,dist/z]
    zbuf=np.zeros((ss*h,ss*w),np.float32)
    partes=np.zeros(zbuf.shape,np.int16)
    im=np.full(zbuf.shape,255,np.uint8)
    for i,(p,f,t) in enumerate(caras,1):
        proyectar_caras(proy(p),f,i,zbuf,partes)
    pesos=np.array([0.]+[peso*grosor for _,_,peso in caras])
    contornos(im,zbuf,partes,pesos,tipos,ss,4/foco,float(dist),SALTO_TELA)
    lineas=list(obj.lineas)
    # 45: pliegues vivos, calculados para este ojo.
    for g,peso,op in getattr(obj,'vivos',()):
        for p,ini,fin in dobleces(g,ojo,**op):
            lineas.append((p,peso,(ini,fin),None))
    for p,t,puntas,n in lineas:
        if n is not None:
            d=ojo-p.mean(0)
            inc=np.dot(d,n)/np.linalg.norm(d)/np.linalg.norm(n)
            if GRADUAL:
                # 45: regla 24.
                if inc<=0:
                    continue
                f=min(1.,inc/.36)
                t=t*f*f*(3-2*f)
            elif inc<.045:
                continue
        q=cam(p)
        if q[:,2].min()<=CERCA:
            dentro=q[:,2]>CERCA
            if dentro.sum()<2:
                continue
            idx=np.flatnonzero(dentro)
            q=q[idx[0]:idx[-1]+1]
            if (q[:,2]<=CERCA).any():
                continue
        inicio,fin=np.broadcast_to(puntas,2)
        pincel(im,zbuf,proy(q),ss*grosor*t,inicio,fin,.73/foco)
    imagen=Image.fromarray(im).resize(tam,Image.Resampling.LANCZOS)
    return imagen,dict(angulo=[round(float(a),3),round(float(b),3)],distancia_mm=round(float(dist),2),
                       ojo_mm=np.round(ojo,2).tolist(),piezas=len(caras),trazos_interiores=len(lineas))
