"""Comprobaciones sobre las coordenadas reales de la escena. Distancias en mm."""
from hashlib import sha256
from scipy.spatial import ConvexHull, cKDTree
import numpy as np
from escena import POSICIONES, puerta, mesa, silla, patio, manguera, familia
from taller import nube,giro

def exigir(ok,m):
    if not ok:
        raise ValueError('FALLIDA. '+m)

def firma(o):
    h=sha256()
    for grupo in (o.formas,o.lineas):
        for elemento in grupo:
            for v in elemento:
                if v is None:
                    h.update(b'-')
                    continue
                if hasattr(v,'lejano'):
                    h.update(str(v.lejano).encode())
                a=np.asarray(v)
                exigir(np.isfinite(a).all(),'Coordenadas no finitas.')
                h.update(str((a.dtype,a.shape)).encode())
                h.update(a.tobytes())
    h.update(str(o.materiales).encode())
    return h.hexdigest()

def huella(v):
    p=v[:,[0,2]]
    return p[ConvexHull(p).vertices]

def rect(x,z,u,v):
    return np.array([[x,z],[u,z],[u,v],[x,v]],float)

def obstaculos(m):
    # Se envuelve toda la proyección, incluso las hojas de las plantas.
    # El disco sí puede pisar el tapete y subir el escalón.
    out={}
    for n,(p,a) in POSICIONES.items():
        if n not in ('tapete','puerta'):
            out[n]=huella(nube(m[n])@giro(a)+p)
    x=patio.ENTRADA
    for i,(p,f,w) in enumerate(m['puerta'].formas):
        if p[:,1].max()>165 and p[:,1].min()<2070:
            out['puerta '+str(i)]=huella(p+[x,0,0])
    M=patio.M
    L=patio.L
    out.update({'fachada izquierda':rect(-M,-22,x-512,160),
                'fachada derecha':rect(x+512,-22,M,160),
                'pared izquierda':rect(-M-60,-L,-M+54,0),
                'pared derecha':rect(M-54,-L,M+60,0),
                'fondo':rect(-M,-L-80,M,-L+122),
                'ventana':rect(343,-196,1913,90)})
    return out

def distancia(puntos,pol):
    # Polígonos convexos ordenados. Distancia al interior o a la arista más próxima.
    # Descartar sólo las muestras que distan al menos un metro de la caja.
    zona=np.all((puntos>=pol.min(0)-1000)&(puntos<=pol.max(0)+1000),axis=1)
    puntos=puntos[zona]
    if not len(puntos):
        return np.array([1000.])
    d=np.roll(pol,-1,axis=0)-pol
    v=puntos[:,None,:]-pol[None,:,:]
    dentro=np.all((d[:,0]*v[:,:,1]-d[:,1]*v[:,:,0])>=-1e-6,axis=1)
    u=np.clip(np.sum(v*d,axis=2)/np.sum(d*d,axis=1),0.,1.)
    menor=np.sqrt(np.sum((v-u[:,:,None]*d)**2,axis=2).min(axis=1))
    return np.where(dentro,0,menor)

def recorridos():
    x=patio.ENTRADA
    ang=np.linspace(0,np.pi/2,26)
    arco=[(float(x+439-312*np.cos(a)),float(160+312*np.sin(a))) for a in ang]
    portal=[(x+460,1300),(x+460,795),(x+439,540)]+arco[::-1]+[(x+127,-652),(-235,-1700)]
    return {'entrada':portal,
            'llave':[portal[-1],(38,-2200),(38,-3970),(-1300,-3970),(-1810,-3890)],
            'silla':[portal[-1],(1590,-1700),(1630,-2120)],
            'reja':[portal[-1],(40,-2200),(40,-4050),(484,-5130),(484,-6650)],
            'bote':[(484,-5130),(-650,-5130),(-650,-5960)]}

def pasos(m):
    obs=obstaculos(m)
    r={}
    for nombre,camino in recorridos().items():
        # Cada centro sobre el recorrido continuo dista como máximo 2 mm de una muestra.
        tramos=[np.linspace(a,b,max(2,int(np.ceil(np.linalg.norm(np.subtract(a,b))/4))+1))
                for a,b in zip(camino,camino[1:])]
        pts=np.vstack(tramos)
        margen,obj=min((float(distancia(pts,pol).min())-2,k) for k,pol in obs.items())
        exigir(margen>=300,f'Paso {nombre} junto a {obj}, radio disponible {margen:.2f}')
        r[nombre]=dict(radio_libre_conservador_mm=round(margen,2),mas_proximo=obj,
                       centro_xz_mm=np.round(camino,2).tolist())
    pos,ang=POSICIONES['manguera']
    llave=(np.array([-512,744,-88])@giro(ang)+pos)[[0,2]]
    alcance=float(np.linalg.norm(llave-recorridos()['llave'][-1]))
    exigir(alcance<650,'La llave queda lejos.')
    return r,round(alcance,1)

def riego(obj):
    p=manguera.camino()
    exigir(np.allclose(p[0],manguera.BOCA),'Unión de la manguera.')
    secciones=[]
    for (v,f,w),material in zip(obj.formas,obj.materiales):
        if material!='goma':
            continue
        a=v.reshape(-1,24,3)
        if secciones:
            exigir(np.array_equal(secciones[-1][-1],a[0]),'Salto entre tramos del tubo.')
            a=a[1:]
        secciones.append(a)
    circ=np.vstack(secciones)
    exigir(np.allclose(circ.mean(1),p),'Centro de cada sección.')
    radios=np.linalg.norm(circ-p[:,None,:],axis=-1)
    exigir(np.allclose(radios,manguera.R,atol=1e-7),'Se estrecha la manguera.')
    vecinos=cKDTree(p).query_pairs(25,output_type='ndarray')
    i,j=vecinos[vecinos[:,1]-vecinos[:,0]>20].T
    min_dist=float(np.min(np.linalg.norm(p[i]-p[j],axis=1)))
    exigir(23.9999<=min_dist<=24.01,'Cruces sin apoyo o con penetración.')
    exigir(np.max(p[j,1]-p[i,1])>23.95,'Vuelta superior.')
    contactos=np.where(np.abs(p[:,1]-manguera.R)<.001)[0]
    exigir(len(contactos)>len(p)/2,'Falta apoyo en el piso.')
    return dict(secciones=len(p),diametro_mm=2*manguera.R,centros_en_cruce_mm=round(min_dist,4),
                secciones_a_ras=len(contactos),longitud_eje_mm=round(float(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()),2))

def apoyos(m):
    datos={}
    for n,(p,a) in POSICIONES.items():
        pts=nube(m[n])@giro(a)+p
        y=float(pts[:,1].min())
        exigir(abs(y-(puerta.ESCALON if n=='tapete' else 0))<.01,'Apoyo de '+n+' '+str(y))
        datos[n]=round(y,3)
        if n in ('silla','mesa'):
            pies=[v for v,f,w in m[n].formas if abs(v[:,1].min())<.01]
            exigir(len(pies)==4,'Cuatro patas de '+n)
            datos['pies_'+n]=[np.round((v.mean(0)@giro(a)+p)[[0,2]],2).tolist() for v in pies]
        if n=='tapete':
            exigir(np.max(np.abs(pts[:,0]-patio.ENTRADA))<677 and pts[:,2].min()>-573 and pts[:,2].max()<-22,'Tapete fuera del peldaño.')
    mesa_obj=nube(familia.tarea())
    exigir(abs(mesa_obj[:,1].min())<1e-6 and np.max(abs(mesa_obj[:,[0,2]]))<mesa.W/2,'Útiles fuera del tablero.')
    # La franja entre asiento y faldón admite un bloque de muslos de 120 mm.
    libre=mesa.BAJO-mesa.f-silla.ASIENTO
    exigir(libre>=120,'Altura insuficiente bajo la faja.')
    ps,a=POSICIONES['silla']
    pm,b=POSICIONES['mesa']
    pies=np.array([np.array([x,0,z])@giro(a)+ps for x in [-138,138] for z in [-700,-312]])
    local=(pies-pm)@giro(-b)
    exigir(np.max(abs(local[:,2]))<mesa.PATA-mesa.a/2,'Paso de las piernas entre las patas.')
    return datos,libre

def medir(m):
    contactos,libre=apoyos(m)
    caminos,alcance=pasos(m)
    return dict(apoyos_mm=contactos,altura_asiento_a_faja_mm=libre,recorridos=caminos,
        distancia_horizontal_llave_mm=alcance,riego=riego(m['manguera']),
        hoja_grados=puerta.APERTURA,colocacion_mm_grados=POSICIONES)
