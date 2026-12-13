"""Medidas del dibujo en mm. Pasos en planta y comprobaciones de los apoyos."""
from hashlib import sha256
from math import hypot
from tinta import Dibujo, giro, np
from escena import POSICIONES
import cuarto, bicicleta as bici, anaquel


def exigir(ok, mensaje):
    if not ok:
        raise ValueError('FALLIDA. '+mensaje)


def firma(o):
    """Huella de vértices, triángulos y trazos, incluidos anchos y normales."""
    h=sha256()
    for grupo in (o.formas, o.lineas):
        for elemento in grupo:
            for parte in elemento:
                if parte is None:
                    h.update(b'-')
                    continue
                if hasattr(parte,"lejano"): h.update(str(parte.lejano).encode())
                a=np.asarray(parte)
                h.update(str((a.dtype,a.shape)).encode())
                h.update(a.tobytes())
    h.update(str(o.materiales).encode())
    return h.hexdigest()


def limites(o,pos=(0,0,0),angulo=0):
    pts=np.vstack([p for p,_,_ in o.formas])@giro(angulo)+pos
    exigir(np.isfinite(pts).all(),'Coordenadas del modelo.')
    return np.array([pts.min(0),pts.max(0)])


def distancia(a,b,caja):
    # Mínimo exacto de un tramo horizontal o vertical a un rectángulo.
    exigir(a[0]==b[0] or a[1]==b[1],'El tramo debe seguir un eje.')
    def separacion(i):
        return max(0,caja[0][i]-max(a[i],b[i]),min(a[i],b[i])-caja[1][i])
    return hypot(separacion(0),separacion(1))


def rutas(cajas):
    """Radio libre exacto para poligonales ortogonales y obstáculos rectangulares."""
    obstaculos={n:c[:,[0,2]] for n,c in cajas.items()}
    obstaculos.update(izq=[(-2400,-cuarto.FONDO),(-1800,0)],
                      der=[(1800,-cuarto.FONDO),(2400,0)],fondo=[(-2400,-192),(2400,0)],
                      manguera=[(1640,-1810),(1880,-1160)])
    entrada=(0,-cuarto.FONDO)
    pasillo=[entrada,(0,-990)]
    izq=pasillo+[(-804,-990)]
    der=pasillo+[(1227,-990)]
    caminos=dict(balon=[entrada,(0,-1540)],caja=[entrada,(0,-1540),(270,-1540)],
                 bicicleta=pasillo+[(-265,-990)],escalera=izq+[(-804,-1135)],
                 botas=izq+[(-804,-1250)],anaquel=der+[(1227,-813)],
                 macetas=der+[(1227,-1010)])
    res={}
    for n,r in caminos.items():
        radio,tope=min((distancia(a,b,c),k) for a,b in zip(r,r[1:]) for k,c in obstaculos.items())
        exigir(radio>=300,f'Paso a {n}, radio libre {radio:.1f} junto a {tope}.')
        res[n]=dict(tramos_xz_mm=r,radio_libre_mm=round(radio,2),tope=tope)
    return res

def mecanismo(o):
    b=o.controles
    puntos=b['eslabones']
    paso=np.linalg.norm(np.roll(puntos,1,axis=0)-puntos,axis=1)
    exigir(len(paso)==100 and np.allclose(paso,bici.PASO,atol=1e-7),'Paso de cadena.')
    exigir(np.ptp(puntos[:,2])<1e-7 and abs(puntos[0,2]-bici.ZCAD)<1e-7,'Alineación de cadena.')
    for eje,r,idx in [(bici.C,bici.P,slice(0,27)),(bici.A,bici.Q,slice(59,68))]:
        radios=np.linalg.norm((puntos-eje)[:,:2],axis=1)
        exigir(np.allclose(radios[idx],r) and min(radios)>=r-1e-6,'Engrane de cadena.')
    brazos=np.array(b['pedales'])-bici.C
    exigir(np.allclose(brazos.sum(0),0) and np.allclose(np.linalg.norm(brazos[:,:2],axis=1),170),
           'Bielas opuestas.')
    for i,eje in zip(b['ejes_pedales'],b['pedales']):
        p=(o.formas[i][0]-b['origen'])@b['rigido'].T
        exigir(np.allclose(p.mean(0)[:2],eje[:2]),'Eje del pedal fuera de su biela.')
    contactos=[]
    for i in b['llantas']:
        v=o.formas[i][0]
        exigir(abs(v[:,1].min())<1e-6,'Apoyo de llanta.')
        contactos.append(v[v[:,1].argmin()].round(3).tolist())
    puño=o.formas[b['puño']][0]
    exigir(abs(puño[:,2].max())<1e-6,'Apoyo del puño.')
    # Comprobar el desplazamiento real de cada vértice de la dirección respecto al cuadro.
    test=bici.modelo(0)
    c=test.controles
    m=bici.rot(bici.U,bici.GIRO)
    indices=range(b['llantas'][1],b['puño']+1)
    maximo=0.
    for i in indices:
        antes=(test.formas[i][0]-c['origen'])@c['rigido'].T
        ahora=(o.formas[i][0]-b['origen'])@b['rigido'].T
        maximo=max(maximo,float(np.abs((antes-bici.J)@m+bici.J-ahora).max()))
    exigir(maximo<1e-6 and abs(bici.GIRO)>0,'Giro solidario de rueda, horquilla y manubrio.')
    rayos=[w for p,w,_,_ in o.lineas if len(p)==2 and hasattr(w,'lejano') and np.linalg.norm(p[1]-p[0])>240]
    exigir(len(rayos)==64 and sum(w.lejano>0 for w in rayos)==32,'Rayos de ambas ruedas.')
    return dict(apoyos_de_llantas_locales_mm=contactos,puño_z_mm=round(float(puño[:,2].max()),3),
                n_eslabones=len(paso),paso_mm=round(float(paso.mean()),5),
                desviacion_maxima_paso_mm=float(abs(paso-bici.PASO).max()),
                dientes=[48,18],radios_de_paso_mm=[round(float(r),4) for r in (bici.P,bici.Q)],
                distancia_entre_centros_mm=round(float(bici.D),5),bielas_mm=brazos.round(4).tolist(),
                giro_grados=bici.GIRO,error_maximo_giro_mm=maximo,
                rayos_por_rueda=[len(rayos)//2,sum(w.lejano>0 for w in rayos)//2])

def cargar(o):
    estantes={}
    medidas={}
    for nombre,n,a,b in o.apoyos:
        p=np.vstack([v for v,_,_ in o.formas[a:b]])
        lo,hi=p.min(0),p.max(0)
        exigir(abs(lo[1]-anaquel.BALDAS[n])<.01,'Base de '+nombre)
        exigir(abs(p[:,0]).max()<anaquel.A-4 and abs(p[:,2]).max()<anaquel.B-4,'Borde de '+nombre)
        if n<len(anaquel.BALDAS)-1:
            exigir(hi[1]<anaquel.BALDAS[n+1]-34,'Altura de '+nombre)
        for l,h in estantes.setdefault(n,[]):
            exigir(l>hi[0] or h<lo[0],'Carga encimada en '+nombre)
        estantes[n].append((lo[0],hi[0]))
        medidas[nombre]=dict(nivel=n+1,apoyo_mm=round(float(lo[1]),3),tope_mm=round(float(hi[1]),3))
    return medidas

def medir(m):
    cajas={n:limites(m[n],*p) for n,p in POSICIONES.items()}
    for n,c in cajas.items():
        exigir(abs(c[0,1])<1e-5 and c[1,2]<1e-5,n+' sin apoyo o fuera del fondo.')
        exigir(max(abs(c[:,0]))<cuarto.M-14 and c[0,2]>-cuarto.FONDO,n+' fuera de planta.')
    for n in ('escalera','anaquel'):
        apoyos=set()
        for v,_,_ in m[n].formas:
            piso=v[abs(v[:,1])<.01]
            if len(piso):
                apoyos.add(tuple(np.sign(piso.mean(0)[[0,2]])))
        exigir(len(apoyos)==4,n+' requiere cuatro apoyos.')
    # Descartar cruces de las cajas envolventes de las piezas individuales.
    from itertools import combinations
    for i,j in combinations(cajas,2):
        def solapan(a,b):
            return np.all(np.minimum(a[1],b[1])-np.maximum(a[0],b[0])>.01)
        if not solapan(cajas[i],cajas[j]):
            continue
        def partes(n):
            pos,g=POSICIONES[n]
            return [(p.min(0),p.max(0)) for v,_,_ in m[n].formas for p in [v@giro(g)+pos]]
        exigir(not any(solapan(a,b) for a in partes(i) for b in partes(j)),i+' contra '+j)
    return dict(montaje=POSICIONES,limites_mm={n:c.round(3).tolist() for n,c in cajas.items()},
                bicicleta=mecanismo(m['bicicleta']),carga=cargar(m['anaquel']),recorridos=rutas(cajas))

