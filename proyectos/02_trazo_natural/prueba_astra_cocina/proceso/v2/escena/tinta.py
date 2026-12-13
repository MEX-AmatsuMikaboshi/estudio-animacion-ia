"""Dibujo en CPU. La malla decide qué se tapa. En el papel sólo se imprimen líneas."""
import os
os.environ['CUDA_VISIBLE_DEVICES']='-1'
for key in ('OMP','MKL','OPENBLAS','NUMEXPR','NUMBA','BLIS'):
    os.environ[key+'_NUM_THREADS']='1'
from math import ceil, floor, sqrt, sin, pi
import numpy as np
from PIL import Image
from numba import njit
from scipy.interpolate import CubicSpline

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

    def juntar(self,otro,pos=(0,0,0),angulo=0):
        self.materiales.extend(otro.materiales)
        m=giro(angulo)
        for v,f,w in otro.formas:
            self.formas.append((v@m+pos,f,w))
        for v,w,p,n in otro.lineas:
            self.lineas.append((v@m+pos,w,p,None if n is None else n@m))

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

    def trazo(self,p,w=1.45,puntas=.2,normal=None):
        """Grosor en el papel. Las puntas se afinan en una fracción o en ambos extremos."""
        if w>0:
            self.lineas.append((np.asarray(p,float),w,puntas,None if normal is None else np.asarray(normal,float)))

    def gesto(self,p,w=1.35,puntas=.32,normal=None):
        self.trazo(curva(p),w,puntas,normal)

    def caja(self,c,tam,r=4,peso=2.45,canto=1.55,*,deformar=None,bisel=None,
             vertical=True,div=1,tapas=True):
        """Listón con esquinas y cantos redondeados. El bisel no se encierra con tinta."""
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
        # Para una tabla arqueada, cerrar la tapa por secciones transversales.
        # Un abanico desde el centro cortaría la curva por dentro.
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
        if suave:
            from scipy.interpolate import PchipInterpolator
            u=np.arange(len(perfil))
            perfil=PchipInterpolator(u,perfil,axis=0)(np.linspace(0,u[-1],6*u[-1]+1))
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
    # Interpolar el inverso de la distancia para respetar la perspectiva.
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
                # En un contacto coplanario el primer apoyo conserva el píxel.
                if iz>zbuf[iy,ix]+2.e-6:
                    zbuf[iy,ix]=iz
                    partes[iy,ix]=ident

@njit
def pluma(im,x,y,r):
    # Subpíxel en el borde del pincel, tinta negra sin rellenos.
    h,w=im.shape
    for i in range(max(0,ceil(y-r-.5)),min(h,floor(y+r+.5)+1)):
        for j in range(max(0,ceil(x-r-.5)),min(w,floor(x+r+.5)+1)):
            d=sqrt((i-y)**2+(j-x)**2)-r
            if d<.5:
                im[i,j]=min(im[i,j],max(0,int(255*(.5+d))))

@njit
def contornos(im,zbuf,partes,pesos,material,esc,umbral,dist):
    h,w=im.shape
    for i in range(1,h):
        for j in range(1,w):
            a=partes[i,j]
            if a==partes[i-1,j] and a==partes[i,j-1] and material[a]!=1 and material[a]!=6:
                continue
            for di,dj in ((-1,0),(0,-1)):
                b=partes[i+di,j+dj]
                # Tramos consecutivos del mismo tubo no llevan junta de tinta.
                if material[a]==10 and material[b]==10 and abs(a-b)<=1:
                    continue
                if a==b:
                    # Dos caídas de la misma tela pueden ocultarse entre sí.
                    if material[a]==1 or material[a]==6:
                        salto=dist*abs(1/zbuf[i,j]-1/zbuf[i+di,j+dj])
                        inicio=18. if material[a]==1 else 29.
                        if salto>inicio:
                            pluma(im,j+dj*.5,i+di*.5,pesos[a]*esc*.337*min(1.,(salto-inicio)/32))
                    continue
                primero=zbuf[i,j]>zbuf[i+di,j+dj]
                idx=a if primero else b
                # En el contacto rasante, conservar el peso del pie, no el del piso.
                if a and b and (material[a]==8)!=(material[b]==8):
                    idx=b if material[a]==8 else a
                    primero=idx==a
                peso=pesos[idx]
                if peso<=0:
                    continue
                exterior=(a==0 or b==0)
                # Línea más presente bajo el apoyo. Disminuye al separarse del contacto.
                fuerza=1.15 if exterior else .88
                if di and i>=4 and i+3<h:
                    if partes[i-4,j]==b and partes[i+3,j]==a:
                        fuerza*=.965 if primero else 1.075
                if not exterior and abs(zbuf[i,j]-zbuf[i+di,j+dj])<umbral:
                    fuerza*=.98
                # La presión cambia lentamente al recorrer madera, se suelta y vuelve
                # a cargar al seguir tela o un vientre de barro. El vidrio se afina.
                mat=material[idx]
                if mat==1:
                    fuerza*=1.+.195*sin((i+.63*j)/esc*.036)+.096*sin((j-.32*i)/esc*.061)
                elif mat==2:
                    fuerza*=1.10+.22*sin((i-.5*j)/esc*.093)
                elif mat==3:
                    fuerza*=.82+.025*sin((j-i)/esc*.013)
                elif mat==4:
                    fuerza*=.86+.13*sin((j+i)/esc*.091)
                elif mat==6 or mat==9:
                    fuerza*=1.03+.155*sin((i+.38*j)/esc*.021)+.05*sin(j/esc*.043)
                elif mat==7:
                    fuerza*=.94+.12*sin((2*i-j)/esc*.12)
                elif mat==8:
                    fuerza*=.84+.045*sin(j/esc*.02)
                else:
                    fuerza*=.96+.082*sin((i+.51*j)/esc*.018)+.048*sin((j-.39*i)/esc*.012)
                pluma(im,j+dj*.5,i+di*.5,peso*fuerza*esc*.5)

@njit
def pincel(im,zbuf,pts,ancho,entrar,salir,tol):
    h,w=im.shape
    total=0.
    largo=np.empty(len(pts)-1)
    for i in range(len(largo)):
        largo[i]=sqrt((pts[i+1,0]-pts[i,0])**2+(pts[i+1,1]-pts[i,1])**2)
        total+=largo[i]
    if ancho<.045 or total<.1:
        return
    # Resolver cada gesto completo antes de entintar. Un tramo visible de
    # menos de un píxel entre dos oclusiones no deja una hilera de motas.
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

def dibujar(obj,ang,tam=(1800,1800),lado=1610,*,centro=None,dist=None,
            foco=None,despl=(0,0),grosor=1.,ss=3,reflejo=None,bruto=False,gradual=True):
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
    caras=[(cam(p),f,t) for p,f,t in obj.formas]
    if foco is None:
        pts=plano(np.vstack([p for p,_,_ in caras]))
        delta=np.ptp(pts,axis=0)
        foco=min(lado/delta.max(),(h-145)/delta[1],(w-145)/delta[0])
        despl=-(pts.min(0)+pts.max(0))*.5*foco
    offset=ss*(np.array([w,h])*.5+despl)-.5
    def proy(q):
        return np.c_[plano(q)*foco*ss+offset,dist/q[:,2]]
    zbuf=np.zeros((ss*h,ss*w),np.float32)
    partes=np.zeros(zbuf.shape,np.int16)
    im=np.full(zbuf.shape,255,np.uint8)
    cristales=[]
    for i,(p,f,t) in enumerate(caras,1):
        if obj.materiales[i-1]=='cristal':
            cristales.append((proy(p),f,t))
            continue
        if p[:,2].min()<60:
            if p[:,2].max()<60:
                continue
            p,f=recortar(p,f)
            if not len(f):
                continue
        proyectar_caras(proy(p),f,i,zbuf,partes)
    pesos=np.array([0.]+[peso*grosor for _,_,peso in caras])
    materiales=dict(madera=0,tela=1,barro=2,vidrio=3,hoja=4,espejo=5,loza=6,metal=7,muro=8,cuenco=9,goma=10)
    materiales['cristal']=3
    tipos=np.array([0]+[materiales[n] for n in obj.materiales])
    assert len(tipos)==len(pesos)
    contornos(im,zbuf,partes,pesos,tipos,ss,4/foco,dist)
    # La pared transparente sólo suma su silueta visible. No tapa ni
    # desplaza una sola muestra del fondo, del asa ni del rotor.
    for p,f,t in cristales:
        x,y=np.maximum(0,np.floor(p[:,:2].min(0)-6*ss).astype(int))
        u,v=np.minimum([w*ss,h*ss],np.ceil(p[:,:2].max(0)+6*ss).astype(int))
        if u<=x or v<=y:
            continue
        z=np.zeros((v-y,u-x),np.float32)
        a=np.zeros_like(z,dtype=np.int16)
        proyectar_caras(p-[x,y,0],f,1,z,a)
        silueta(im[y:v,x:u],zbuf[y:v,x:u],z,ss*grosor*t*.49)
    # Mismo ojo y misma proyección para las piezas virtuales tras el azogue.
    # Se dibuja sólo el rectángulo mínimo y se conserva exclusivamente el cristal visible.
    if reflejo is not None:
        for ident in np.flatnonzero(tipos==materiales["espejo"]):
            yy,xx=np.nonzero(partes==ident)
            if not len(yy):
                continue
            x0,y0=xx.min()//ss,yy.min()//ss
            ancho,alto=xx.max()//ss-x0+1,yy.max()//ss-y0+1
            corr=np.array(despl)+[(w-ancho)/2-x0,(h-alto)/2-y0]
            det=dibujar(reflejo,ang,(ancho,alto),centro=centro,dist=dist,foco=foco,
                        despl=corr,grosor=.59*grosor,ss=ss,bruto=True)
            im[yy,xx]=np.minimum(im[yy,xx],det[yy-ss*y0,xx-ss*x0])
    for p,t,puntas,n in obj.lineas:
        # Los detalles se deciden en el papel, sin cambiar de modelo.
        if hasattr(t,'lejano') and foco/dist < .68:
            t=t.lejano
            if not t:
                continue
        if n is not None:
            d=ojo-p.mean(0)
            incidencia=np.dot(d,n)/np.linalg.norm(d)/np.linalg.norm(n)
            if incidencia<=(0 if gradual else .045):
                continue
            f=min(1.,incidencia/.36) if gradual else 1.
            t=t*f*f*(3-2*f)
        inicio,fin=np.broadcast_to(puntas,2)
        p=cam(p)
        if p[:,2].min()<60:
            for segmento in recortar_linea(p):
                pincel(im,zbuf,proy(segmento),ss*grosor*t,inicio,fin,max(.77/foco,1.12/dist))
        else:
            pincel(im,zbuf,proy(p),ss*grosor*t,inicio,fin,max(.4/foco,.21/dist))
    if bruto:
        return im
    imagen=Image.fromarray(im).resize(tam,Image.Resampling.LANCZOS)
    return imagen,dict(angulo=ang,distancia_mm=round(float(dist),2),ojo_mm=np.round(ojo,2).tolist(),
                       focal_px=round(float(foco),4),centro_mm=np.round(centro,4).tolist(),
                       desplazamiento_px=np.round(despl,4).tolist(),grosor=grosor,
                       piezas=len(caras),trazos_interiores=len(obj.lineas))


@njit
def silueta(im,solido,cristal,r):
    for y in range(1,im.shape[0]):
        for x in range(1,im.shape[1]):
            a=cristal[y,x]
            for dy,dx in ((0,-1),(-1,0)):
                b=cristal[y+dy,x+dx]
                if (a==0)!=(b==0) and max(a,b)>min(solido[y,x],solido[y+dy,x+dx]):
                    pluma(im,x+.5*dx,y+.5*dy,r)

# Recortar en el espacio del ojo
# conserva el mismo modelo completo y deja fuera lo que hay a la espalda.
def interseccion(a,b):
    return a+(b-a)*((60-a[2])/(b[2]-a[2]))

def recortar(p,f):
    ancho=(p[f,2]>=60).sum(axis=1)
    todo=f[ancho==3]
    parcial=f[(ancho==1)|(ancho==2)]
    if not len(parcial):
        return p,todo
    dib=[]
    for tri in p[parcial]:
        salida=[]
        for a,b in zip(tri,tri[[1,2,0]]):
            if a[2]>=60:
                salida.append(a)
            if (a[2]>=60)!=(b[2]>=60):
                salida.append(interseccion(a,b))
        for j in range(2,len(salida)):
            dib.extend([salida[0],salida[j-1],salida[j]])
    return np.vstack([p,dib]),np.vstack([todo,len(p)+np.arange(len(dib),dtype=np.int32).reshape(-1,3)])

def recortar_linea(p):
    trozo=[]
    for a,b in zip(p,p[1:]):
        if a[2]>=60:
            trozo.append(a)
        if (a[2]>=60)!=(b[2]>=60):
            trozo.append(interseccion(a,b))
            if b[2]<60:
                yield np.array(trozo)
                trozo=[]
    if trozo:
        yield np.array(trozo+[p[-1]])
