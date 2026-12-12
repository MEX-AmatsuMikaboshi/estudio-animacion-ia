"""Genera toda la entrega de la sala (encargo 35). Sólo procesador, un núcleo.

Desde la raíz del estudio:
  python -I proyectos/02_trazo_natural/prueba_claude_sala/generar.py
    Vuelve a dibujar las vistas vigentes de los cuatro muebles, sala_1.png, sala_2.png
    y comparacion_sofa.png, y escribe registro.json y comprobaciones.json.
  python -I proyectos/02_trazo_natural/prueba_claude_sala/generar.py --repetir
    Dibuja todo otra vez en una carpeta nueva repeticion_<fecha>/ y compara byte por byte.

Los modelos están separados de la escena: sofa.py, mesa.py, mueble_tv.py y planta.py
dan cada mueble; cuarto.py sólo los acomoda y pone las cámaras.
"""
import sys
import json
import time
import hashlib
import argparse
from pathlib import Path
from datetime import datetime
AQUI=Path(__file__).resolve().parent
sys.path.insert(0,str(AQUI))
sys.dont_write_bytecode=True
from nucleo import fijar
fijar(0)
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
from scipy import ndimage
from tinta import dibujar
import vistas
from cuarto import sala, toma, CAMARAS, SOFA, MESA, TELE, PLANTA

MUEBLES=('sofa','mesa_centro','mueble_tv','planta')
ANTES=AQUI.parent/'prueba_claude_objetos'/'sofa'
ASTRA=AQUI.parent/'prueba_astra_objetos'/'recamara.png'

def clave(o):
    """Huella del modelo (formas y trazos 3D), independiente de la cámara."""
    h=hashlib.sha256()
    for grupo in (o.formas,o.lineas):
        for datos in grupo:
            for v in datos:
                h.update(v.tobytes() if isinstance(v,np.ndarray) else repr(v).encode())
    return h.hexdigest()[:16]

def recorte(im):
    return ImageChops.invert(im.convert('L')).point(lambda x:255 if x>35 else 0).getbbox()

def encajar(im,lado):
    a,b,c,d=recorte(im)
    m=8
    # El mismo engrosamiento de 1 px para las tres antes de reducir (como hace Astra),
    # para que ninguna se vea más clara sólo por el tamaño de origen.
    im=im.convert('L').crop((a-m,b-m,c+m,d+m)).filter(ImageFilter.MinFilter(3))
    s=lado/max(im.size)
    return im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.Resampling.LANCZOS)

def comparacion(ruta_ahora):
    W,H=3300,1260
    hoja=Image.new('L',(W,H),255)
    dib=ImageDraw.Draw(hoja)
    titulo=ImageFont.truetype('georgia.ttf',54)
    letra=ImageFont.truetype('segoeui.ttf',34)
    piezas=[('Catálogo',ANTES/'anterior'/'ojos_34.png','antes del encargo 34'),
            ('Encargo 34',ANTES/'ojos_34.png','sin haber visto a Astra'),
            ('Encargo 35 (ahora)',ruta_ahora,'cojines sueltos, peso y uso')]
    for i,(nombre,ruta,nota) in enumerate(piezas):
        cx=550+i*1100
        if isinstance(ruta,Image.Image):
            mini=encajar(ruta,980)
        else:
            with Image.open(ruta) as im:
                im.load()
                mini=encajar(im,980)
        hoja.paste(mini,(cx-mini.width//2,640-mini.height//2))
        dib.text((cx,70),nombre,font=titulo,fill=0,anchor='mm')
        dib.text((cx,130),nota,font=letra,fill=0,anchor='mm')
        if i:
            dib.line((cx-550,60,cx-550,H-60),fill=0,width=2)
    return hoja

def piezas_chicas(ruta):
    """Indicador de guiones: cuántos pedacitos de tinta sueltos (3 a 60 píxeles) hay.
    Cuenta como tinta todo lo que se ve (menos de 230): con un umbral más bajo las líneas
    finas y grises se parten solas y parecen guiones sin serlo."""
    with Image.open(ruta) as im:
        a=np.asarray(im.convert('L'))<230
    etiquetas,n=ndimage.label(a,np.ones((3,3)))
    areas=np.bincount(etiquetas.ravel())[1:]
    return int(((areas>=3)&(areas<=60)).sum()),int(n)

def producir(dest,final=True):
    dest.mkdir(parents=True,exist_ok=True)
    registro={'fecha':datetime.now().isoformat(timespec='seconds'),'muebles':{},'sala':{}}
    modelos={}
    for n in MUEBLES:
        o=vistas.fabrica(n)(3)
        modelos[n]=clave(o)
        if n=='sofa':
            # Para la lámina: casi de frente y desde la izquierda, como la toma del encargo 34.
            piv,radio=o.limites()
            b=float(np.degrees(np.arcsin((vistas.OJO-piv[1])/(4.4*radio))))
            frente,ficha_frente=dibujar(o,(-16,round(b,3)),lado=1610)
            registro['comparacion_sofa']=ficha_frente
        (dest/n).mkdir(exist_ok=True)
        fichas=[]
        for i,ang in enumerate(vistas.tomas(o,n)):
            im,ficha=dibujar(o,ang,lado=1610)
            im.save(dest/n/f'{vistas.VISTAS[i]}.png')
            fichas.append(dict(ficha,vista=vistas.VISTAS[i]))
            print(n,vistas.VISTAS[i],flush=True)
        registro['muebles'][n]=dict(modelo=modelos[n],vistas=fichas)
    o=sala(3)
    for nombre in ('sala_1','sala_2'):
        im,info=toma(o,nombre)
        im.save(dest/f'{nombre}.png')
        registro['sala'][nombre]=dict(info,**CAMARAS[nombre])
        print(nombre,flush=True)
    registro['sala']['posiciones_mm']=dict(sofa=SOFA,mesa_centro=MESA,mueble_tv=TELE,planta=PLANTA)
    registro['sala']['modelos']=modelos
    comparacion(frente).save(dest/'comparacion_sofa.png')
    return registro

def comprobar(dest,registro):
    c={}
    def poner(nombre,ok,detalle):
        c[nombre]=dict(resultado='APROBADA' if ok else 'FALLIDA',detalle=detalle)
    for n in MUEBLES:
        tam=[Image.open(dest/n/f'{v}.png').size for v in vistas.VISTAS]
        poner(f'{n}: tres vistas de 1600 px o más',all(min(t)>=1600 for t in tam),str(tam))
        ojo=registro['muebles'][n]['vistas'][0]['ojo_mm'][1]
        poner(f'{n}: ojo a 1.45 m en la primera vista',abs(ojo-1450)<5,f'{ojo:.1f} mm')
    for s in ('sala_1','sala_2'):
        with Image.open(dest/f'{s}.png') as im:
            ok=im.size==(1920,1080) and im.mode=='L'
            a=np.asarray(im)
        tinta=float((a<128).mean())
        poner(f'{s}: 1920 x 1080, sólo línea',ok and tinta<.12,f'{im.size}, modo {im.mode}, tinta {tinta:.3f}')
        ojo=registro['sala'][s]['ojo_mm'][1]
        poner(f'{s}: ojo de pie a 1.45 m',abs(ojo-1450)<1,f'{ojo:.1f} mm')
    # Los muebles del cuarto son los mismos modelos de las vistas.
    iguales=all(registro['sala']['modelos'][n]==registro['muebles'][n]['modelo'] for n in MUEBLES)
    poner('el cuarto usa los mismos modelos que las vistas',iguales,str(registro['sala']['modelos']))
    ind={}
    for nombre,ruta in (('sala_1',dest/'sala_1.png'),('sala_2',dest/'sala_2.png'),
                        ('recamara de Astra',ASTRA),('sala del encargo 34',ANTES.parent/'sala.png')):
        if ruta.exists():
            ind[nombre]=piezas_chicas(ruta)
    c['indicador de pedacitos sueltos (no decide)']=dict(resultado='MEDIDO',detalle={k:dict(pedacitos=v[0],piezas_de_tinta=v[1]) for k,v in ind.items()})
    return c

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repetir',action='store_true')
    a=p.parse_args()
    t0=time.time()
    if a.repetir:
        dest=AQUI/datetime.now().strftime('repeticion_%Y%m%d_%H%M%S')
        producir(dest)
        iguales=[]
        for ruta in sorted(dest.rglob('*.png')):
            rel=ruta.relative_to(dest)
            original=AQUI/rel
            iguales.append((str(rel),original.exists() and original.read_bytes()==ruta.read_bytes()))
        bien=sum(ok for _,ok in iguales)
        print(f'{"APROBADA" if bien==len(iguales) else "FALLIDA"} · {bien} de {len(iguales)} imágenes idénticas · {time.time()-t0:.0f} s')
        for r,ok in iguales:
            if not ok:
                print('distinta:',r)
    else:
        registro=producir(AQUI)
        registro['segundos']=round(time.time()-t0,1)
        (AQUI/'registro.json').write_text(json.dumps(registro,ensure_ascii=False,indent=1,default=float),encoding='utf8')
        c=comprobar(AQUI,registro)
        (AQUI/'comprobaciones.json').write_text(json.dumps(c,ensure_ascii=False,indent=1),encoding='utf8')
        for k,v in c.items():
            print(v['resultado'],'·',k,'·',v['detalle'])
        print(f'{time.time()-t0:.0f} s')
