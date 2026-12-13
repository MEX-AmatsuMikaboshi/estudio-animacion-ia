"""Comprobaciones de este dibujo. Los mm son del modelo, no normas de instalación."""
from pathlib import Path
from hashlib import sha256
import json
from PIL import Image
from tinta import Dibujo, np
from escena import muebles, montar, POS, CAMARAS, VISTAS
from regadera import CAIDA, ANCHO, ANILLAS
from lavabo import MESA,LUNA,jabonera,vaso
from casa import papel
from comparacion import ANGULOS, ORIGEN, tinta

NOMBRES=['01_frente.png','02_costado.png','03_arriba.png']
PAR='antes_despues_lavabo.png'
TAM={**{f'bano_{i}.png':(1920,1080) for i in (1,2)},
     **{n+'/'+f:(1800,1800) for n in VISTAS for f in NOMBRES},
     PAR:(2540,1780)}

def exigir(condicion,mensaje):
    if not condicion:
        raise ValueError('FALLIDA · '+mensaje)

def firma(o):
    h=sha256()
    for lista in (o.formas,o.lineas):
        for fila in lista:
            for v in fila:
                h.update(v.tobytes() if isinstance(v,np.ndarray) else repr(v).encode())
    h.update(repr(o.materiales).encode())
    return h.hexdigest()

def sello(p):
    return sha256(p.read_bytes()).hexdigest()

def limites(o):
    p=np.vstack([v for v,_,_ in o.formas])
    exigir(np.isfinite(p).all() and all(np.isfinite(v).all() for v,*_ in o.lineas),'coordenadas finitas')
    return np.array([p.min(0),p.max(0)])

def comprobar_recorridos(cajas,regadera,radio=300):
    """[DECISIÓN DE DISEÑO] Barrer un disco en planta por tramos rectos.
    El tapete se pisa. Se cruza sólo el borde frontal de 110 mm de la regadera.
    Se revisan los salientes hasta 1.80 m de altura, incluida la tela recogida.
    """
    obstaculos={n:b[:,[0,2]] for n,b in cajas.items() if n!='regadera'}
    obstaculos.update({
        'pared izquierda':[[-1500,-1950],[-1500,0]],
        'pared derecha':[[1500,-1950],[1500,0]],
        'pared del fondo':[[-1500,0],[1500,0]],
        'entrada izquierda':[[-1500,-1950],[-575,-1918]],
        'entrada derecha':[[225,-1950],[1500,-1918]]})
    pos,giro=POS['regadera']
    exigir(giro==0,'orientación de la entrada de la regadera')
    for i,(v,_,_) in enumerate(regadera.formas):
        a,b=v.min(0)+pos,v.max(0)+pos
        if a[1]>1800 or b[1]<=20:
            continue
        if b[1]<=110 and b[2]<=-1046:
            continue
        obstaculos['regadera '+str(i)]=[a[[0,2]],b[[0,2]]]
    entrada=[(-175,-1950),(-175,-1525)]
    recorridos={'lavabo':(-934,-820),'excusado':(-94,-1030),
                'toalla':(-975,-886),'regadera':(782,-565)}
    for destino,(x,z) in recorridos.items():
        ruta=entrada+[(x,-1525),(x,z)]
        for p,q in zip(ruta,ruta[1:]):
            # Distancia exacta del segmento paralelo a un eje a cada rectángulo.
            inf,sup=np.minimum(p,q),np.maximum(p,q)
            for n,(a,b) in obstaculos.items():
                d=np.maximum(0,np.maximum(inf-b,a-sup))
                exigir(d@d>=radio**2,'camino a '+destino+' junto a '+n)

def medir(m,esc):
    cajas={}
    for n,(pos,giro) in {**POS,'papel':((-477,569,0),0)}.items():
        a=Dibujo()
        a.juntar(papel() if n=='papel' else m[n],pos,giro)
        b=limites(a)
        exigir((b[0]>=[-1500.001,-.001,-1950.001]).all() and
               (b[1]<=[1500.001,2800.001,.001]).all(),n+' dentro del cuarto')
        if n in ('lavabo','excusado','regadera'):
            exigir(abs(b[0,1])<1.e-5,n+' apoya en piso')
        if n=='toalla':
            exigir(abs(b[0,0]+1500)<.001 and b[0,1]>0,'toallero contra la pared')
        for otro,c in cajas.items():
            exigir(np.any(b[1]<c[0]) or np.any(b[0]>c[1]),n+' libre de '+otro)
        cajas[n]=b
    for obj in (vaso(),jabonera()):
        exigir(limites(obj)[0,1]==0,'apoyo del accesorio')
    # El riel tiene dos rectas y un codo de cuarto de circunferencia.
    largo_riel=-CAIDA-103+np.pi*103/2+ANCHO-205
    paño=m['regadera'].formas[-1][0].reshape(136,-1,3)
    tendida=np.linalg.norm(np.diff(paño,axis=1),axis=2).sum(1)
    exigir(tendida.min()>largo_riel,'tela suficiente para cubrir el riel')
    exigir(np.all(np.diff(paño[:,:,0],axis=1)>0),'pliegues de la cortina sin cruces')
    exigir(paño[:,:,2].min()>-1046 and paño[:,:,1].min()>16,'cortina dentro del bordo y sin tocar el piso')
    hueco=float(paño[:,:,0].min()-72)
    # Trayecto local de la entrada a la regadera. El tapete puede pisarse.
    paso=float(1950+cajas['excusado'][0,2])
    seco=float(1950+cajas['regadera'][0,2])
    puerta=(251-26)-(-601+26)
    exigir(min(paso,seco,puerta)>700,'paso de diseño en la zona seca')
    comprobar_recorridos(cajas,m['regadera'])
    # El espacio entre la taza y el bordo no se cuenta como paso.
    lateral=float(cajas['regadera'][0,0]-cajas['excusado'][1,0])
    o,virtual=esc
    a=Dibujo()
    a.juntar(m['toalla'],*POS['toalla'])
    for (p,_,_),(real,_,_),(q,_,_) in zip(a.formas,o.formas[1:1+len(a.formas)],
                                            virtual.formas[1:1+len(a.formas)],strict=True):
        exigir(np.array_equal(p,real),'posición real de la toalla')
        exigir(np.array_equal(p[:,:2],q[:,:2]) and np.allclose(p[:,2]+q[:,2],2*LUNA),'reflejo de la toalla')
    return dict(cuarto_mm=[3000,1950],limites_mm={n:b.round(3).tolist() for n,b in cajas.items()},
                repisa_lavabo_mm=MESA,vidrio_z_mm=LUNA,puerta_mm=puerta,
                paso_frente_excusado_mm=paso,franja_seca_frente_regadera_mm=seco,
                entre_taza_y_bordo_mm=lateral,abertura_frontal_cortina_mm=round(hueco,2),
                largo_riel_mm=round(largo_riel,2),tela_minima_mm=round(float(tendida.min()),2),
                borde_inferior_sobre_plato_mm=round(float(paño[:,:,1].min()-16),2),argollas=len(ANILLAS))

def verificar(d):
    data=json.loads((d/'camaras.json').read_text(encoding='utf8'))
    m=muebles()
    esc=montar(m)
    exigir(data['medidas']==medir(m,esc),'distribución, apoyos y tela')
    exigir(data['catalogo']==sello(ORIGEN/'lavabo'/'guion.json'),'guion del lavabo anterior')
    exigir(data['comparacion']==[list(a) for a in ANGULOS],'pares de ángulos')
    for n,angulos in VISTAS.items():
        exigir(len(set(angulos))==len(data[n])==3,n+' tres vistas')
        for v,ang in zip(data[n],angulos):
            exigir(firma(m[n])==v['modelo'] and tuple(v['angulo'])==ang,n+' mismo modelo y trazos')
    exigir(len(data['cuarto'])==2 and CAMARAS[0]!=CAMARAS[1],'dos cámaras')
    for c,v in zip(CAMARAS,data['cuarto']):
        exigir(v['montaje']==[firma(o) for o in esc],'montaje y reflejo únicos')
        exigir(tuple(v['angulo'])==c['ang'] and v['distancia_mm']==c['dist'] and
               v['focal_px']==c['foco'] and v['grosor']==c['grosor'] and tuple(v['centro_mm'])==c['centro']
               and tuple(v['desplazamiento_px'])==c['despl'],'cámara del cuarto')
    for nombre,tam in TAM.items():
        with Image.open(d/nombre) as im:
            exigir(im.format=='PNG' and im.size==tam and im.mode=='L' and im.getextrema()==(0,255),nombre+' imagen')
            if tam==(1800,1800):
                x,y,u,v=tinta(im)
                exigir(min(x,y,1800-u,1800-v)>75 and max(u-x,v-y)>=1600,nombre+' márgenes')
        exigir(sello(d/nombre)==data['sha256'][nombre],nombre+' firma')
    print('APROBADA · 15 PNG, medidas, apoyos, cuatro recorridos, cortina, reflejo y geometrías de las dos cámaras.')
