"""Medidas del dibujo en mm. Pasos en planta y comprobaciones de los apoyos."""
from hashlib import sha256
from math import hypot
from tinta import Dibujo, giro, np
from escena import posiciones
import cuarto, tendedero as ropa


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
    # Rectángulos conservadores. Se cuenta toda la ropa suspendida como obstáculo.
    # El único relieve que se puede pisar es la rejilla de la coladera.
    objetos={n:c[:,[0,2]] for n,c in cajas.items()}
    ventana=Dibujo()
    cuarto.ventana(ventana)
    objetos['ventana y planta']=limites(ventana)[:,[0,2]]
    marco=cuarto.M-101
    fondo=cuarto.FONDO
    objetos.update(izquierda=[(-2500,-fondo),(-marco,0)],
                   derecha=[(marco,-fondo),(2500,0)],pared=[(-2500,-12),(2500,0)])
    entrada=(0,-fondo)
    def llegar(x,z):
        return [entrada,(0,-1680),(x,-1680),(x,z)]
    # Se entra por el centro del vano. El camino hacia la ropa pasa
    # a un lado de la canasta y gira detrás de ella.
    ir_izq=llegar(-398,-975)
    caminos=dict(canasta=llegar(-398,-1500),cubeta=ir_izq+[(-675,-975)],
                 sabana=ir_izq+[(-1170,-975)],mezclilla=ir_izq+[(-492,-975)],
                 calcetines=llegar(15,-1040),camisa=llegar(1010,-1100),
                 tallador=llegar(137,-1040),pileta=llegar(614,-1040),
                 lavadora=llegar(1050,-1100),escoba=llegar(1320,-1590))
    datos={}
    for nombre,camino in caminos.items():
        radio,limite=min((distancia(a,b,r),n) for a,b in zip(camino,camino[1:])
                          for n,r in objetos.items())
        exigir(radio>=300,f'Paso a {nombre}, radio libre {radio:.1f} junto a {limite}.')
        datos[nombre]=dict(centros_xz_mm=camino,radio_libre_mm=round(radio,2),limite=limite)
    return datos


def medir(m):
    pos=posiciones(m)
    cajas={n:limites(o,*pos[n]) for n,o in m.items()}
    for n,c in cajas.items():
        if n!='tendedero':
            exigir(abs(c[0,1])<.01,n+' debe apoyar en el suelo.')
    exigir(abs(cajas['escoba'][1,0]-cuarto.M)<.01,'Mango contra el muro.')
    exigir(np.allclose(cajas['tendedero'][:,0],[-cuarto.M,cuarto.M]),'Anclajes al muro.')
    exigir(cajas['lavadora'][0,0]>cajas['lavadero'][1,0],'Separación del concreto y la lámina.')
    hueco=cajas['tendedero'][0,2]-cajas['canasta'][1,2]
    exigir(hueco>=600,'Paso detrás de la canasta.')
    # Las bases de las cuatro piezas circulares de conexión llevan su
    # centro y toda la circunferencia en el plano del muro, z=0.
    pared={}
    for n,centros in [('lavadero',[(266,1124),(112,355)]),('lavadora',[(40,1024),(-135,632)])]:
        puntos=[]
        for v,_,_ in m[n].formas:
            p=v@giro(pos[n][1])+pos[n][0]
            al_ras=p[abs(p[:,2])<.0001]
            if len(al_ras)>=48:
                puntos.append(al_ras.mean(0))
        pared[n]={}
        for tipo,(x,y) in zip(['alimentacion','desague'],centros):
            centro=np.array([x+pos[n][0][0],y,0])
            exigir(any(np.linalg.norm(q-centro)<.05 for q in puntos),n+' '+tipo+' al muro.')
            pared[n][tipo]=centro.tolist()

    t=m['tendedero']
    telas=[p for (p,_,_),mat in zip(t.formas,t.materiales) if mat=='tela']
    distancias=[]
    # Para cada mordaza, distancia de la tela correspondiente al eje del cordel.
    for (x,_,_),i in zip(ropa.PINZAS,[0,0,1,2,3,4,5,5]):
        d=float(np.linalg.norm(telas[i]-[x,ropa.cuerda(x),0],axis=1).min())
        exigir(d<=7,f'Falta tela en la pinza {x}.')
        distancias.append(round(d,2))
    exigir(len(distancias)==len(ropa.PINZAS)==8,'Ocho puntos de carga.')
    flecha=ropa.H-float(ropa.cuerda(np.arange(-ropa.L,ropa.L+1)).min())
    exigir(flecha>0,'Caída del cordel.')
    # Distancia mínima entre los volúmenes de cada prenda y las dos llaves.
    holguras={}
    for n in ('lavadero','lavadora'):
        altos=np.vstack([v for v,_,_ in m[n].formas if v[:,1].max()>900])+pos[n][0]
        a,b=altos.min(0),altos.max(0)
        def margen(v):
            p=v+pos['tendedero'][0]
            return np.linalg.norm(np.maximum(0,np.maximum(a-p.max(0),p.min(0)-b)))
        holguras[n]=round(float(min(map(margen,telas))),2)
        exigir(holguras[n]>0,'Tela en contacto con la llave de '+n)
    # Longitud de la tela siguiendo los dos paños y el doblez en la mitad.
    perfil=telas[0].reshape(-1,201,3)[:,100]
    longitud=np.linalg.norm(np.diff(perfil,axis=0),axis=1).sum()
    return dict(montaje=pos,limites_mm={n:c.round(2).tolist() for n,c in cajas.items()},
                sagita_cuerda_mm=round(flecha,2),eje_a_tela_en_pinzas_mm=distancias,
                largo_central_sabana_mm=round(float(longitud),2),
                salidas_al_muro_mm=pared,separacion_con_llaves_mm=holguras,
                paso_detras_canasta_mm=round(float(hueco),2),
                fondo_delante_del_lavadero_mm=round(float(cuarto.FONDO+cajas['lavadero'][0,2]),2),
                recorridos=rutas(cajas))
