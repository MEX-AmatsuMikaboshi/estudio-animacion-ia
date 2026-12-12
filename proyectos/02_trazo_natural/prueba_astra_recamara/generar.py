"""Desde la raíz del estudio, en PowerShell:
python -I -B proyectos/02_trazo_natural/prueba_astra_recamara/generar.py

Crea una carpeta nueva en esta misma prueba y comprueba el resultado.
Añadir --comprobar para revisar los archivos de la entrega sin regenerarlos.
"""
import os
import sys
from pathlib import Path
import argparse
from datetime import datetime
import json
import hashlib

os.environ['CUDA_VISIBLE_DEVICES']='-1'
for nombre in ('OMP','MKL','OPENBLAS','NUMEXPR','NUMBA','BLIS'):
    os.environ[nombre+'_NUM_THREADS']='1'
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))

def un_procesador():
    """Limitar este proceso, sin cambiar la configuración del equipo."""
    if os.name=='nt':
        import ctypes as ct
        lib=ct.WinDLL('kernel32',use_last_error=True)
        lib.GetCurrentProcess.restype=ct.c_void_p
        proc=ct.c_void_p(lib.GetCurrentProcess())
        disponibles,total=ct.c_size_t(),ct.c_size_t()
        if not lib.GetProcessAffinityMask(proc,ct.byref(disponibles),ct.byref(total)):
            raise ct.WinError(ct.get_last_error())
        mascara=disponibles.value & -disponibles.value
        if not lib.SetProcessAffinityMask(proc,ct.c_size_t(mascara)):
            raise ct.WinError(ct.get_last_error())
        if not lib.GetProcessAffinityMask(proc,ct.byref(disponibles),ct.byref(total)) or disponibles.value!=mascara:
            raise RuntimeError('No se pudo limitar el proceso a un procesador lógico.')
    elif hasattr(os,'sched_setaffinity'):
        os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})

un_procesador()
from PIL import Image, ImageDraw, ImageFont, ImageChops
from tinta import dibujar, np
from escena import CAMARAS, POS_R, POS_C, montar, mobiliario, toma
from comoda import TAPA, VIDRIO
from tocador import perfume, cepillo

BASE=Path(__file__).resolve().parent
ANTERIOR=BASE.parent/'prueba_astra_objetos'/'recamara.png'
CATALOGO=BASE.parent/'catalogo_objetos'
ANGULOS={'ropero':[(19,6),(-15,13),(31,26)],'comoda':[(-14,7),(28,17),(-18,30)]}
NOMBRES=('01_ojos.png','02_tres_cuartos.png','03_arriba.png')
TAM=1800
LADO=1614

def recorte(im):
    return ImageChops.invert(im).point(lambda v:255 if v>35 else 0).getbbox()

def guardar(im,ruta):
    ruta.parent.mkdir(parents=True,exist_ok=True)
    with ruta.open('xb') as f:
        im.save(f,format='PNG')

def abrir(ruta):
    with Image.open(ruta) as img:
        img.load()
        return img.copy()

def igualar(im,lado=LADO):
    """Una ampliación uniforme por dibujo, sin alterar la relación alto/ancho."""
    a,b,c,d=recorte(im)
    s=lado/max(c-a,d-b)
    margen=5
    dibujo=im.crop((a-margen,b-margen,c+margen,d+margen))
    # El antialias puede añadir un píxel a la silueta cuantizada. Ajustar el
    # factor común de ancho y alto sobre la tinta medida, nunca estirar un eje.
    for intento in range(3):
        x,y=(int(round(u*s)) for u in dibujo.size)
        fondo=Image.new('L',(TAM,TAM),255)
        fondo.paste(dibujo.resize((x,y),Image.Resampling.LANCZOS),((TAM-x)//2,(TAM-y)//2))
        a1,b1,c1,d1=recorte(fondo)
        observado=max(c1-a1,d1-b1)
        if observado==lado:
            break
        s*=lado/observado
    return fondo

def rotulo(im,xy,texto,px,fuente='segoeuib',ancla='mm'):
    letra=ImageFont.truetype(fuente+'.ttf',px)
    ImageDraw.Draw(im).text(xy,texto,font=letra,fill=0,anchor=ancla)

def clave(o):
    """Firma de la forma y de los trazos 3D, independientes de la cámara."""
    h=hashlib.sha256()
    for grupo in [o.formas,o.lineas]:
        for datos in grupo:
            for v in datos:
                h.update(v.tobytes() if isinstance(v,np.ndarray) else repr(v).encode())
    h.update(repr(o.materiales).encode())
    return h.hexdigest()


def catalogo():
    # El director del estudio sólo interviene en la fila de comparación del ropero viejo.
    import importlib.util
    spec=importlib.util.spec_from_file_location('referencia_catalogo',CATALOGO/'generar.py')
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.torch.set_num_threads(1)
    mod.torch.set_num_interop_threads(1)
    mod.v.LADO=2100
    guion=json.loads((CATALOGO/'ropero/guion.json').read_text(encoding='utf8'))
    vistas=mod.Vistas(guion)
    for a,b in ANGULOS['ropero']:
        yield igualar(vistas.tomar(a,b)[0].convert('L'))


def comparar_recamaras(actual):
    hoja=Image.new('L',(2000,2384),255)
    for j,(nombre,im) in enumerate([('ANTES',abrir(ANTERIOR)),('DESPUÉS',actual)]):
        y=1192*j
        rotulo(hoja,(40,y+56),nombre,30,ancla='lm')
        rotulo(hoja,(1960,y+56),'Recámara   /   La misma cámara',31,'georgia','rm')
        hoja.paste(im,(40,y+98))
    return hoja


def comparar_roperos(d):
    hoja=Image.new('L',(2520,2276),255)
    rotulo(hoja,(70,65),'Ropero',54,'georgia','lm')
    rotulo(hoja,(2450,65),'Mismos ángulos de cámara por columna     /     Apertura de las puertas por fila',29,'segoeui','rm')
    for i,((a,b),nombre) in enumerate(zip(ANGULOS['ropero'],NOMBRES)):
        x=560+755*i
        rotulo(hoja,(x,162),f'Giro {a}°    /    Elevación {b}°',30,'segoeui')
        for j,carpeta in enumerate(('ropero/antes','ropero')):
            im=abrir(d/carpeta/nombre)
            # Misma altura de tinta en las dos filas. Conservar el ancho de cada pieza.
            x1,y1,x2,y2=recorte(im)
            r=928/(y2-y1)
            dibujo=im.crop((x1-6,y1-6,x2+6,y2+6))
            dibujo=dibujo.resize(tuple(round(m*r) for m in dibujo.size),Image.Resampling.LANCZOS)
            hoja.paste(dibujo,(x-dibujo.width//2,220+j*1022))
    for j,n in enumerate(('ANTES    /    CATÁLOGO     ·     28° y 57°','DESPUÉS    /    RECÁMARA     ·     42° y 3°')):
        etiqueta=Image.new('L',(850,65),255)
        rotulo(etiqueta,(425,32),n,31)
        hoja.paste(etiqueta.transpose(Image.Transpose.ROTATE_90),(61,271+1022*j))
    ImageDraw.Draw(hoja).line((54,1197,2466,1197),0,2)
    return hoja


def exigir(condicion,detalle):
    if not condicion:
        raise ValueError('FALLIDA · '+detalle)


def caja(o):
    v=np.vstack([p for p,_,_ in o.formas])
    exigir(np.isfinite(v).all() and all(np.isfinite(l[0]).all() for l in o.lineas),'coordenadas')
    return np.array([v.min(0),v.max(0)])


def medir(m,esc):
    # Medida conservadora. Los envolventes incluyen lo que sobresale, también la hoja abierta.
    limites={}
    for nombre,pos,giro in [('cama',(0,0,0),0),('buro',(1131,0,818),0),
                            ('ropero',POS_R,90),('comoda',POS_C,90)]:
        from tinta import Dibujo
        obj=Dibujo()
        obj.juntar(m[nombre],pos,giro)
        b=caja(obj)
        exigir(abs(b[0,1])<1e-7,nombre+' toca el piso')
        exigir(b[0,0]>-1350 and b[1,0]<2782 and b[1,2]<1089,nombre+' dentro del cuarto')
        for otro,c in limites.items():
            exigir(np.any(c[1]<b[0]) or np.any(c[0]>b[1]),nombre+' separado de '+otro)
        limites[nombre]=b
    for accesorio in (perfume(),cepillo()):
        exigir(abs(caja(accesorio)[0,1])<1e-7,'apoyo sobre la cómoda')
    # El cristal es una superficie, nunca una ventana dibujada a mano en el espejo.
    salon,virtual=esc
    for (a,_,_),(b,_,_) in zip(salon.formas,virtual.formas):
        exigir(np.allclose(a[:,0]+b[:,0],2*(POS_C[0]+VIDRIO)) and
               np.array_equal(a[:,1:],b[:,1:]),'reflejo de la habitación')
    return dict(limites_mm={n:v.round(3).tolist() for n,v in limites.items()},
                cubierta_mm=TAPA,plano_espejo_x_mm=POS_C[0]+VIDRIO,
                distancia_entre_muebles_mm=round(limites['ropero'][0,2]-limites['comoda'][1,2],3))


def sha(ruta):
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def archivos():
    lista={'recamara_1.png':(1920,1080),'recamara_2.png':(1920,1080),
           'antes_despues_recamara.png':(2000,2384),'ropero/comparacion.png':(2520,2276)}
    for carpeta in ('ropero','ropero/antes','comoda'):
        for n in NOMBRES:
            lista[carpeta+'/'+n]=(TAM,TAM)
    return lista


def verificar(d):
    registro=json.loads((d/'camaras.json').read_text(encoding='utf8'))
    m=mobiliario()
    esc=montar(m)
    exigir(registro['medidas']==medir(m,esc),'medidas y apoyos')
    firmas={n:clave(o) for n,o in m.items()}
    exigir(registro['muebles']==firmas,'geometrías y trazos actuales')
    for n,angulos in ANGULOS.items():
        vistas=registro[n]
        exigir(len(vistas)==3 and len(set(angulos))==3,n+' tres cámaras')
        exigir(1370<vistas[0]['ojo_mm'][1]<1550,n+' altura del ojo')
        for a,v in zip(angulos,vistas):
            exigir(tuple(v['angulo'])==a and firmas[n]==v['modelo'],n+' mismo modelo')
    esperado=[clave(o) for o in esc]
    exigir(len(registro['cuarto'])==2,'dos cámaras')
    for j,v in enumerate(registro['cuarto']):
        exigir(v['montaje']==esperado and tuple(v['angulo'])==CAMARAS[j]['ang'],'montaje único')
    exigir(registro['cuarto'][0]['ojo_mm']==[2361.55,1570.19,-4035.19] and
           registro['cuarto'][0]['focal_px']==2660,'cámara original')
    for nombre,tam in archivos().items():
        im=abrir(d/nombre)
        exigir(im.size==tam and im.mode=='L' and im.getextrema()==(0,255),nombre+' formato')
        exigir(sha(d/nombre)==registro['sha256'][nombre],nombre+' integridad')
        if tam==(TAM,TAM):
            x1,y1,x2,y2=recorte(im)
            exigir(min(x1,y1,TAM-x2,TAM-y2)>65 and min(x2-x1,y2-y1)>500,nombre+' margen')
            exigir(abs(max(x2-x1,y2-y1)-LADO)<=1,nombre+' escala')
    exigir(abrir(d/'antes_despues_recamara.png').tobytes()==
           comparar_recamaras(abrir(d/'recamara_1.png')).tobytes(),'par del cuarto a tamaño real')
    exigir(abrir(d/'ropero/comparacion.png').tobytes()==comparar_roperos(d).tobytes(),'pares del ropero')
    print('APROBADA · 13 PNG, medidas, márgenes, láminas, cámaras, firmas 3D, apoyos y simetría del reflejo.')


def producir(d):
    exigir(not any((d/f).exists() for f in [*archivos(),'camaras.json']),'destino libre')
    m=mobiliario()
    esc=montar(m)
    datos=dict(muebles={n:clave(o) for n,o in m.items()},cuarto=[],medidas=medir(m,esc))
    for i in (0,1):
        foto,info=toma(esc,i)
        guardar(foto,d/f'recamara_{i+1}.png')
        datos['cuarto'].append(dict(info,montaje=[clave(o) for o in esc]))
        if i==0:
            guardar(comparar_recamaras(foto),d/'antes_despues_recamara.png')
        print('Cámara',i+1,flush=True)
    for n,angulos in ANGULOS.items():
        datos[n]=[]
        for nombre,a in zip(NOMBRES,angulos):
            im,info=dibujar(m[n],a,lado=1610)
            guardar(igualar(im),d/n/nombre)
            datos[n].append(dict(info,modelo=clave(m[n])))
            print(n,nombre,flush=True)
    for nombre,im in zip(NOMBRES,catalogo(),strict=True):
        guardar(im,d/'ropero/antes'/nombre)
        print('Catálogo',nombre,flush=True)
    guardar(comparar_roperos(d),d/'ropero/comparacion.png')
    datos['sha256']={f:sha(d/f) for f in archivos()}
    with (d/'camaras.json').open('x',encoding='utf8') as f:
        json.dump(datos,f,ensure_ascii=False,indent=2)
    verificar(d)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--comprobar',action='store_true',help='Revisar la entrega ya dibujada')
    if p.parse_args().comprobar:
        verificar(BASE)
    else:
        salida=BASE/datetime.now().strftime('repeticion_%Y%m%d_%H%M%S_%f')
        salida.mkdir()
        print(salida.name,flush=True)
        producir(salida)
        if (BASE/'camaras.json').exists():
            cambios=[n for n in archivos() if sha(BASE/n)!=sha(salida/n)]
            exigir(not cambios,'diferencias de archivo '+str(cambios))
            print('APROBADA · 13 de 13 imágenes idénticas a la entrega, byte por byte.')
