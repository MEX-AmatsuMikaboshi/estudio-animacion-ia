"""Medidas del dibujo en mm. Pasos en planta y comprobaciones de los apoyos."""
from hashlib import sha256
from math import hypot
from tinta import Dibujo, giro, np
from escena import POSICIONES
from taller import nube
import cuarto,mesa,jarra,vitrina
from itertools import combinations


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



def patron(o):
    # Recorrer las aristas del mismo mallado usado por la pluma, sin proyectar.
    largos={s:0. for s in (-1,1)}
    anchos={s:0. for s in (-1,1)}
    esquinas=[]
    error=0.
    for e,s,p in o.faldas:
        (largos if e==2 else anchos)[s]+=mesa.largo(p[-1])
        caida=np.linalg.norm(np.diff(p,axis=0),axis=2).sum(0)
        fin=mesa.B if e==0 else mesa.A
        ideal=(mesa.VZ if e==2 else mesa.VX)[s]+mesa.corrimiento(e,s,np.linspace(-fin,fin,len(caida)))
        error=max(error,float(np.abs(caida-ideal).max()))
    for c in o.esquinas:
        panel=c.panel()
        anchos[c.i]+=mesa.largo(panel[:,-1])
        largos[c.j]+=mesa.largo(panel[-1])
        diag=mesa.largo(np.diagonal(panel,axis1=0,axis2=1).T)
        plana=hypot(c.a,c.b)
        exigir(abs(diag-plana)<.5,'Diagonal de la punta del mantel.')
        esquinas.append(dict(signos_xz=[c.i,c.j],plana_mm=round(plana,4),en_tela_mm=round(diag,4),
            punta_mm=panel[-1,-1].round(3).tolist()))
        for e,s,p in o.faldas:
            if (e==0 and s==c.i) or (e==2 and s==c.j):
                fila=c.j if e==0 else c.i
                costura=panel[0] if e==0 else panel[:,0]
                exigir(np.allclose(costura,p[:,0 if fila<0 else -1]),'Se abrió una esquina.')
    plano=[2*mesa.A+sum(mesa.VX.values()),2*mesa.B+sum(mesa.VZ.values())]
    lados=np.array([list(largos.values()),list(anchos.values())])
    exigir(np.max(np.abs(lados-np.array(plano)[:,None]))<.5 and error<.5,'Largo del mantel.')
    return dict(plano_mm=plano,lados_siguiendo_el_ruedo_mm=lados.round(4).tolist(),
                mayor_error_de_caida_mm=round(error,4),esquinas=esquinas)

def loza(o):
    res={}
    cargas={}
    for n,k,i,j in o.apoyos:
        v=np.vstack([p for p,_,_ in o.formas[i:j]])
        a,b=v.min(0),v.max(0)
        exigir(abs(a[1]-vitrina.BALDAS[k])<.01 and b[1]<[1118,1416,1831][k],'Apoyo o altura de '+n)
        exigir(a[0]>-481 and b[0]<481 and a[2]>-137 and b[2]<171,'Ancho y fondo de '+n)
        for x,u in cargas.setdefault(k,[]):
            exigir(a[0]>u or b[0]<x,'Otra pieza toca '+n)
        cargas[k].append((a[0],b[0]))
        res[n]=dict(nivel=k+1,base_mm=round(a[1],3),cima_mm=round(b[1],3))
    return res

def rutas(cajas):
    # Rectángulos que incluyen hasta el respaldo y todo el vuelo del mantel.
    obst={n:c[:,[0,2]] for n,c in cajas.items() if c[0,1]<1}
    obst.update(izq=[(-2600,-cuarto.FONDO),(-cuarto.M+18,0)],
                der=[(cuarto.M-18,-cuarto.FONDO),(2600,0)],
                ventana=[(-2160,-240),(2160,0)])
    inicio=[(0,-cuarto.FONDO),(0,-2940)]
    izq=inicio+[(-1829,-2940)]
    der=inicio+[(1766,-2940)]
    fondo=izq+[(-1829,-627)]
    caminos=dict(mesa=inicio+[(0,-2800)],cabecera_izquierda=izq+[(-1829,-1770)],
                 fondo_izquierda=fondo+[(-333,-627),(-333,-746)],
                 fondo_derecha=fondo+[(303,-627),(303,-675)],
                 ventana=fondo+[(-1245,-627)],cabecera_derecha=der+[(1766,-2030)],
                 trastero=der+[(1766,-1010),(1340,-1010)])
    res={}
    def probar(n,r):
        libre,tope=min((distancia(a,b,c),v) for a,b in zip(r,r[1:]) for v,c in obst.items())
        exigir(libre>=300,f'Ruta a {n} junto a {tope}, radio {libre:.2f}.')
        res[n]=dict(tramos_xz_mm=r,radio_libre_mm=round(libre,2),limite=tope)
    for n,r in caminos.items():
        probar(n,r)
    retirar=620
    lateral=obst['silla3']
    recorrido=lateral.copy()
    recorrido[1,0]+=retirar
    for n,c in obst.items():
        if n!='silla3':
            exigir(np.any((recorrido[0]>c[1])|(recorrido[1]<c[0])),'La silla toca '+n+' al salir.')
    obst['silla3']=lateral+[retirar,0]
    probar('entrar_al_asiento',inicio+[(1067,-2940),(1067,-2079)])
    hueco=obst['silla3'][0,0]-obst['mesa'][1,0]
    return dict(rutas=res,retiro_mm=retirar,hueco_al_retirar_mm=round(hueco,2))

def holgura(m,cajas):
    # Volumen rígido de la mesa y las cuatro sillas. La tela se mide por separado.
    patas=[]
    for n in ('mesa','vitrina','silla','silla1','silla2','silla3'):
        pies=[]
        for v,f,w in m[n].formas:
            piso=v[np.abs(v[:,1])<.01]
            if len(piso):
                pies.append(piso.mean(0)[[0,2]].round(2).tolist())
        exigir(len(pies)==4 and len(set(map(tuple,pies)))==4,'Cuatro apoyos de '+n)
        patas.append(dict(objeto=n,pies_locales_xz_mm=pies))
    def partes(n):
        p,a=POSICIONES[n]
        for (v,f,w),mat in zip(m[n].formas,m[n].materiales):
            if mat!='tela':
                q=v@giro(a)+p
                yield q.min(0),q.max(0)
    def cruza(a,b):
        return np.all(np.minimum(a[1],b[1])-np.maximum(a[0],b[0])>.01)
    for i,j in combinations(cajas,2):
        if cruza(cajas[i],cajas[j]):
            exigir(not any(cruza(a,b) for a in partes(i) for b in partes(j)),i+' contra '+j)
    # Una vez girada al frente en la cabecera. Se mide el espacio entre
    # las patas y bajo la faja, y el paso entre mantel y asiento.
    malla=nube(m['mesa'])
    # Revisar el mantel por triángulos, sin contar la tela como un bloque lleno.
    v,f,_=m['mesa'].formas[-1]
    p=(v+POSICIONES['mesa'][0])[f]
    bajos,altos=p.min(1),p.max(1)
    for n in ('silla','silla1','silla2','silla3'):
        for a,b in partes(n):
            exigir(not np.any(np.all((altos>a)&(bajos<b),axis=1)),n+' toca el mantel.')
    # Tras la retirada, una circunferencia que envuelve la silla completa
    # debe poder girar, alinearse con el tablero y volver a la mesa.
    s=nube(m['silla3'])
    radio=np.linalg.norm(s[:,[0,2]],axis=1).max()
    x,_,z=POSICIONES['silla3'][0]
    x+=620
    exigir(x+radio<cuarto.M-18 and x-radio>cajas['mesa'][1,0] and
           z+radio<cajas['vitrina'][0,2] and z-radio>-cuarto.FONDO,'Giro de la silla.')
    centro_z=POSICIONES['mesa'][0][2]
    sentada=s@giro(90)+[1060,0,centro_z]
    muslo=np.array([[sentada[:,0].min()-65,458,centro_z-190],[1060,603,centro_z+190]])
    exigir(not np.any(np.all((altos>muslo[0])&(bajos<muslo[1]),axis=1)) and
           not any(cruza(muslo,b) for b in partes('mesa')) and
           sentada[:,0].min()>cajas['mesa'][1,0] and sentada[:,0].max()<x+radio,
           'Vuelta de la silla y sitio para las piernas.')
    patas_mesa=np.vstack([v for (v,f,w),mat in zip(m['mesa'].formas,m['mesa'].materiales)
                         if mat=='madera' and v[:,1].min()<.01])
    ancho=2*np.abs(patas_mesa[patas_mesa[:,0]>0,2]).min()
    faja=min(p[0][1] for p in partes('mesa') if p[0][0]>480 and p[0][1]>625 and p[1][2]-p[0][2]>500)
    silla=nube(m['silla3'])
    alto=silla[(silla[:,2]<0)&(silla[:,1]<500),1].max()
    vuelo=malla[(malla[:,0]>780)&(abs(malla[:,2])<208)&(malla[:,1]>350),1].min()
    exigir(ancho>480 and faja-alto>160 and vuelo>alto,'Espacio de asiento y piernas.')
    return dict(apoyos=patas,radio_giro_mm=round(radio,2),centro_al_sentarse_mm=[1060,0,centro_z],
                volumen_de_prueba_muslos_mm=muslo.round(3).tolist(),hueco_entre_patas_mm=round(ancho,1),asiento_max_mm=round(alto,2),
                desde_asiento_hasta_faja_mm=round(faja-alto,1),desde_asiento_hasta_mantel_mm=round(vuelo-alto,1))

def medir(m):
    cajas={n:limites(m[n],*p) for n,p in POSICIONES.items()}
    for n,c in cajas.items():
        mesa_chica=n in ('jarra','frutero','servicio')
        exigir(abs(c[0,1]-(mesa.H if mesa_chica else 0))<.01,'Base de '+n)
        exigir(abs(c[:,0]).max()<cuarto.M-18 and c[0,2]>-cuarto.FONDO and c[1,2]<-18,'Planta de '+n)
        if mesa_chica:
            plano=(c-POSICIONES['mesa'][0])[:,[0,2]]
            exigir(np.all(abs(plano)<[mesa.A,mesa.B]),'Fuera del mantel '+n)
    exigir(len({firma(m[n]) for n in cajas if n.startswith('silla')})==4,'Sillas repetidas.')
    exigir(m['jarra'].materiales.count('agua')==1 and m['vitrina'].materiales.count('paño')==2,'Medios transparentes.')
    return dict(montaje=POSICIONES,limites_mm={n:c.round(2).tolist() for n,c in cajas.items()},
                mantel=patron(m['mesa']),loza=loza(m['vitrina']),paso=rutas(cajas),
                apoyos_y_holgura=holgura(m,cajas),agua_desde_la_base_mm=jarra.NIVEL,
                elevacion_frutas_mm=np.round(m['frutero'].caidas,3).tolist())
