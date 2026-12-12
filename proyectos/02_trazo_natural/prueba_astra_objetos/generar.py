"""Desde la raíz del estudio, en PowerShell:
python -I -B proyectos/02_trazo_natural/prueba_astra_objetos/generar.py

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
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from catalogo import BASE, TOMAS, VISTAS, antes, recorte
from tinta import dibujar, np
from recamara import cama, buro
from comedor import silla, refrigerador
from rincon import escena

FABRICAS={'cama':cama,'buro':buro,'silla':silla,'refrigerador':refrigerador}
NOMBRES={'cama':'Cama','buro':'Buró','silla':'Silla de comedor','refrigerador':'Refrigerador'}
PORTADA={'cama':1,'buro':0,'silla':0,'refrigerador':0}
LAMINA='lamina_antes_despues.png'
TAM=1800
LADO=1614
TITULOS=('A la altura de los ojos','Tres cuartos opuesto','Desde arriba')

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

def tinta_en_hoja(img,centro,par,lado):
    # Misma compensación de 1 px por borde para las dos columnas al reducir.
    im=par.filter(ImageFilter.MinFilter(3))
    mini=im.resize((lado,lado),Image.Resampling.LANCZOS)
    x,y=centro
    img.paste(mini,(x-lado//2,y-lado//2))

def ruta_vista(d,n,i,nueva):
    return (d/n if nueva else d/n/'antes')/(VISTAS[i]+'.png')

def lamina(d):
    hoja=Image.new('L',(3440,2060),255)
    dibujo=ImageDraw.Draw(hoja)
    for j,n in enumerate(NOMBRES):
        fila,col=divmod(j,2)
        corte=1720
        iz,der=(corte+26,3404) if col else (36,corte-26)
        y=30 if not fila else 1040
        mid=(iz+der)//2
        ancho=der-iz
        i=PORTADA[n]
        lado=min(ancho//2,896 if not fila else 920)
        centros=(mid-ancho//4,mid+ancho//4)
        for k,cx in enumerate(centros):
            imagen=abrir(ruta_vista(d,n,i,k))
            tinta_en_hoja(hoja,(cx,y+(531 if not fila else 530)),imagen,lado)
            rotulo(hoja,(cx,y+62),('ANTES','DESPUÉS')[k],31)
        rotulo(hoja,(mid,y+57),NOMBRES[n],55,'georgia')
        if col==0:
            dibujo.line((corte,y+35,corte,y+932),0,2)
    dibujo.line((68,1018,3372,1018),0,2)
    return hoja

def hoja_objeto(d,n):
    hoja=Image.new('L',(2940,2040),255)
    for i,t in enumerate(TITULOS):
        x=595+935*i
        a,b=TOMAS[n][i]
        rotulo(hoja,(x,77),t,44,'georgia')
        rotulo(hoja,(x,147),f'Giro {a}°    /    Elevación {b}°',30,'segoeui')
        for j in (0,1):
            tinta_en_hoja(hoja,(x,648+j*915),abrir(ruta_vista(d,n,i,j)),910)
    for j,etiqueta in enumerate(('ANTES','DESPUÉS')):
        banda=Image.new('L',(370,70),255)
        rotulo(banda,(185,35),etiqueta,33)
        hoja.paste(banda.transpose(Image.Transpose.ROTATE_90),(40,463+j*915))
    ImageDraw.Draw(hoja).line((34,1103,2904,1103),0,2)
    return hoja

def clave(o):
    """Firma de la forma y de los trazos 3D, independientes de la cámara."""
    h=hashlib.sha256()
    for grupo in [o.formas,o.lineas]:
        for datos in grupo:
            for v in datos:
                h.update(v.tobytes() if isinstance(v,np.ndarray) else repr(v).encode())
    return h.hexdigest()

def verificar(d):
    bitacora=json.loads((d/'camaras.json').read_text(encoding='utf8'))
    pruebas={}
    def exigir(condicion,texto):
        if not condicion:
            raise ValueError('FALLIDA · '+texto)
    def png(ruta,tam):
        i=abrir(ruta)
        # En dos guiones antiguos la tinta original es gris oscura. Conservar su valor.
        minimo,maximo=i.getextrema()
        permitido=50 if ruta.parent.name in ('antes','catalogo') else 0
        exigir(i.size==tam and i.mode=='L' and minimo<=permitido and maximo==255,str(ruta))
        return i
    for n in NOMBRES:
        a=bitacora[n]
        exigir(len(a)==3 and len(set(t['modelo'] for t in a))==1,n+' modelo')
        exigir(1370<a[0]['ojo_mm'][1]<1550,n+' altura del ojo')
        for i,v in enumerate(VISTAS):
            exigir(tuple(a[i]['angulo'])==TOMAS[n][i],n+' cámara')
            lados=[]
            for k in (0,1):
                im=png(ruta_vista(d,n,i,k),(TAM,TAM))
                x,y,X,Y=recorte(im)
                exigir(min(x,y,TAM-X,TAM-Y)>65,n+' márgenes')
                lados.append(max(X-x,Y-y))
            exigir(lados==[LADO,LADO],n+' escala')
            previa=igualar(png(d/n/'catalogo'/(v+'.png'),(2100,2100)))
            exigir(previa.tobytes()==abrir(ruta_vista(d,n,i,False)).tobytes(),n+' antes')
            pruebas[n+'/'+v]=lados
        png(d/n/'comparacion.png',(2940,2040))
    png(d/'recamara.png',(1920,1080))
    png(d/LAMINA,(3440,2060))
    for n in ('cama','buro'):
        exigir(bitacora['recamara'][n]==bitacora[n][0]['modelo'],'muebles en la recámara')
    print('APROBADA · Dimensiones, modo de línea, encuadre, cámaras, modelos y escala de los 12 pares.')
    return pruebas

def producir(d,originales=None):
    d=Path(d)
    if originales is None:
        antes(d,TOMAS)
        originales=d
    muebles={n:fn() for n,fn in FABRICAS.items()}
    datos={}
    for n,o in muebles.items():
        datos[n]=[]
        for i,v in enumerate(VISTAS):
            org=abrir(originales/n/'catalogo'/(v+'.png'))
            if originales!=d:
                guardar(org,d/n/'catalogo'/(v+'.png'))
            guardar(igualar(org),ruta_vista(d,n,i,False))
            img,ficha=dibujar(o,TOMAS[n][i],lado=1610)
            guardar(igualar(img),ruta_vista(d,n,i,True))
            datos[n].append(dict(ficha,modelo=clave(o)))
            print(n,v,flush=True)
        guardar(hoja_objeto(d,n),d/n/'comparacion.png')
    guardar(lamina(d),d/LAMINA)
    foto,info=escena(muebles['cama'],muebles['buro'])
    datos['recamara']=dict(info,**{n:clave(muebles[n]) for n in ('cama','buro')})
    guardar(foto,d/'recamara.png')
    with (d/'camaras.json').open('x',encoding='utf8') as f:
        json.dump(datos,f,ensure_ascii=False,indent=2)
    medidas=verificar(d)
    with (d/'medidas.json').open('x',encoding='utf8') as f:
        json.dump(medidas,f,indent=2)
    print(d/LAMINA,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--comprobar',action='store_true')
    args=p.parse_args()
    if args.comprobar:
        verificar(BASE)
    else:
        salida=BASE/datetime.now().strftime('repeticion_%Y%m%d_%H%M%S_%f')
        salida.mkdir()
        producir(salida)
