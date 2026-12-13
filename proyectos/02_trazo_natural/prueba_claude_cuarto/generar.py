"""Genera toda la entrega del encargo 38 (cocina corregida y cuarto del hijo). Sólo
procesador, un núcleo.

Desde la raíz del estudio:
  python -I proyectos/02_trazo_natural/prueba_claude_cuarto/generar.py
    Dibuja cocina/cocina_1.png, cocina/cocina_2.png, cocina/antes_despues.png, las tres vistas
    de los muebles de la cocina que cambiaron (cocina/<mueble>/), cuarto/cuarto_1.png,
    cuarto/cuarto_2.png, las tres vistas de cada pieza nueva del cuarto (cuarto/<pieza>/),
    cuarto/mochila/antes_despues.png; escribe registro.json y comprobaciones.json.
  python -I proyectos/02_trazo_natural/prueba_claude_cuarto/generar.py --repetir
    Dibuja todo otra vez en repeticion_<fecha>/ y compara byte por byte.

Los modelos están separados de las escenas:
  cocina: estufa.py, tarja.py (mueble con tarja y alacena), garrafon.py, mesa_cocina.py,
          refri_astra.py y silla_astra.py; cocina.py sólo acomoda y pone las cámaras.
  cuarto: cama.py, escritorio.py (escritorio y silla), mochila.py, repisa.py, juguetes.py
          (balón, camioneta, trompo); cuarto_hijo.py sólo acomoda y pone las cámaras.
"""
import sys
import json
import time
import math
import hashlib
import argparse
from pathlib import Path
from datetime import datetime
AQUI=Path(__file__).resolve().parent
sys.path.insert(0,str(AQUI))
sys.dont_write_bytecode=True
from nucleo import fijar
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
from scipy import ndimage

RAIZ=AQUI.parent
CATALOGO_MOCHILA=RAIZ/'catalogo_objetos'/'mochila_lona'/'hoja_vistas.png'
# El director escribió el encargo y sus dos revisiones a las 02:24:24; esta sesión arrancó
# después (primera escritura propia a las 02:27).
INICIO='2026-12-12T02:24:30'
OJO=1450.
VISTAS=('01_ojos','02_tres_cuartos','03_arriba')

# Giro y elevación en grados; el frente de cada pieza mira hacia -Z. None: el ojo de pie a
# 1.45 m (sólo en muebles; en objetos chicos no tiene sentido).
COCINA={'mesa_cocina':[(-28,None),(40,20),(-15,58)],
        'alacena':[(-22,None),(34,8),(-18,-20)],
        'mueble_tarja':[(-24,None),(36,22),(-14,55)],
        'garrafon':[(-30,None),(48,18),(-20,55)],
        'estufa':[(25,None),(-38,20),(20,52)]}
CUARTO={'cama':[(35,None),(-42,22),(18,58)],
        'escritorio':[(-30,None),(42,28),(-12,62)],
        'silla':[(-30,None),(140,18),(-20,55)],
        'mochila':[(-41,17),(145,14),(-15,55)],
        'repisa':[(-25,None),(38,14),(-18,52)],
        'balon':[(-25,18),(60,4),(0,72)],
        'camioneta':[(35,24),(-130,14),(5,70)],
        'trompo':[(30,18),(-70,6),(10,66)]}
MUEBLES_OJO=('mesa_cocina','alacena','mueble_tarja','garrafon','estufa','cama','escritorio','silla','repisa')
MOCHILA_ANGULO=(-41,17)      # el de la hoja del catálogo: giro 221°, altura 17°

def fabrica(n):
    if n=='mesa_cocina':
        from mesa_cocina import mesa_cocina as f
    elif n=='alacena':
        from tarja import alacena as f
    elif n=='mueble_tarja':
        from tarja import mueble_tarja as f
    elif n=='garrafon':
        from garrafon import garrafon as f
    elif n=='estufa':
        from estufa import estufa as f
    elif n=='cama':
        from cama import cama as f
    elif n=='escritorio':
        from escritorio import escritorio as f
    elif n=='silla':
        from escritorio import silla as f
    elif n=='mochila':
        from mochila import mochila as f
    elif n=='repisa':
        from repisa import repisa as f
    elif n=='balon':
        from juguetes import balon as f
    elif n=='camioneta':
        from juguetes import camioneta as f
    elif n=='trompo':
        from juguetes import trompo as f
    else:
        raise KeyError(n)
    return f

def tomas(o,lista):
    piv,radio=o.limites()
    dist=4.4*radio
    res=[]
    for a,b in lista:
        if b is None:
            b=math.degrees(math.asin(min(.95,(OJO-piv[1])/dist)))
        res.append((a,round(b,3)))
    return res

def clave(o):
    """Huella del modelo (formas y trazos 3D), independiente de la cámara."""
    h=hashlib.sha256()
    for grupo in (o.formas,o.lineas):
        for datos in grupo:
            for v in datos:
                h.update(v.tobytes() if isinstance(v,np.ndarray) else repr(v).encode())
    return h.hexdigest()[:16]

def letra(t):
    try:
        return ImageFont.truetype('segoeui.ttf',t)
    except OSError:
        return ImageFont.load_default()

def titulo(t):
    try:
        return ImageFont.truetype('georgia.ttf',t)
    except OSError:
        return ImageFont.load_default()

def recorte(im):
    return ImageChops.invert(im.convert('L')).point(lambda x:255 if x>35 else 0).getbbox()

def encajar(im,ancho,alto):
    a,b,c,d=recorte(im)
    m=10
    im=im.convert('L').crop((max(0,a-m),max(0,b-m),c+m,d+m))
    s=min(ancho/im.width,alto/im.height)
    return im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.Resampling.LANCZOS)

def lamina_cocina(dest):
    """Antes (encargo 36) y ahora (encargo 38), las dos cámaras."""
    W,H=2000,1300
    hoja=Image.new('L',(W,H),255)
    d=ImageDraw.Draw(hoja)
    d.text((W/2,40),'Cocina: encargo 36 (antes) y encargo 38 (ahora)',font=titulo(44),fill=0,anchor='mm')
    for j,(col,base) in enumerate((('Encargo 36',AQUI/'cocina'/'antes'),('Encargo 38 (ahora)',dest/'cocina'))):
        d.text((40+j*980+470,100),col,font=letra(34),fill=0,anchor='mm')
        for i,n in enumerate(('cocina_1','cocina_2')):
            with Image.open(base/f'{n}.png') as im:
                mini=im.convert('L').resize((940,529),Image.Resampling.LANCZOS)
            x,y=40+j*980,140+i*570
            hoja.paste(mini,(x,y))
            d.rectangle((x,y,x+939,y+528),outline=0,width=2)
    d.text((W/2,H-30),'Mantel de tela, curvas lisas, azulejo con remate, puertas de tablero, tortillero y esponja, grieta',
           font=letra(26),fill=0,anchor='mm')
    hoja.save(dest/'cocina'/'antes_despues.png')

def lamina_mochila(dest,ahora):
    """La mochila del catálogo (hoja de vistas, giro 221° y altura 17°) y la nueva con el
    mismo ángulo, a la misma altura en la hoja."""
    W,H=2200,1300
    hoja=Image.new('L',(W,H),255)
    d=ImageDraw.Draw(hoja)
    with Image.open(CATALOGO_MOCHILA) as im:
        antes=im.convert('L').crop((0,293,236,474))
    piezas=[('Catálogo (mochila_lona)',antes,'giro 221°, altura 17°'),
            ('Encargo 38 (ahora)',ahora,'mismo ángulo: tres cuartos de frente, 17° arriba')]
    for i,(nombre,im,nota) in enumerate(piezas):
        cx=550+i*1100
        mini=encajar(im,950,1000)
        hoja.paste(mini,(cx-mini.width//2,H-80-mini.height))
        d.text((cx,60),nombre,font=titulo(52),fill=0,anchor='mm')
        d.text((cx,120),nota,font=letra(30),fill=0,anchor='mm')
    d.line((1100,50,1100,H-50),fill=0,width=2)
    d.text((W/2,H-30),'Misma altura en la hoja; la de antes se amplía desde su recorte de 236 px',font=letra(26),fill=0,anchor='mm')
    hoja.save(dest/'cuarto'/'mochila'/'antes_despues.png')

def producir(dest):
    from tinta import dibujar
    import cocina
    import cuarto_hijo
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'cocina').mkdir(exist_ok=True)
    (dest/'cuarto').mkdir(exist_ok=True)
    reg={'fecha':datetime.now().isoformat(timespec='seconds'),'muebles':{},'cocina':{},'cuarto':{}}
    mochila_ahora=None
    for grupo,tabla in (('cocina',COCINA),('cuarto',CUARTO)):
        for n,lista in tabla.items():
            o=fabrica(n)(3)
            carpeta=dest/grupo/n
            carpeta.mkdir(parents=True,exist_ok=True)
            fichas=[]
            for i,ang in enumerate(tomas(o,lista)):
                im,ficha=dibujar(o,ang,lado=1610)
                im.save(carpeta/f'{VISTAS[i]}.png')
                fichas.append(dict(ficha,vista=VISTAS[i]))
                if n=='mochila' and i==0:
                    mochila_ahora=im
                print(grupo,n,VISTAS[i],flush=True)
            reg['muebles'][n]=dict(modelo=clave(o),vistas=fichas)
    o=cocina.cocina(3)
    for n in ('cocina_1','cocina_2'):
        im,info=cocina.toma(o,n)
        im.save(dest/'cocina'/f'{n}.png')
        reg['cocina'][n]=dict(info,**cocina.CAMARAS[n])
        print(n,flush=True)
    o=cuarto_hijo.cuarto_hijo(3)
    for n in ('cuarto_1','cuarto_2'):
        im,info=cuarto_hijo.toma(o,n)
        im.save(dest/'cuarto'/f'{n}.png')
        reg['cuarto'][n]=dict(info,**cuarto_hijo.CAMARAS[n])
        print(n,flush=True)
    lamina_cocina(dest)
    lamina_mochila(dest,mochila_ahora)
    return reg

def pedacitos(ruta):
    """Indicador de guiones: pedacitos de tinta sueltos (3 a 60 píxeles). No decide."""
    with Image.open(ruta) as im:
        a=np.asarray(im.convert('L'))<230
    et,n=ndimage.label(a,np.ones((3,3)))
    areas=np.bincount(et.ravel())[1:]
    return int(((areas>=3)&(areas<=60)).sum())

def negro(ruta):
    with Image.open(ruta) as im:
        a=np.asarray(im.convert('L'))
    return float((a<128).mean())

def comprobar(dest,reg):
    c={}
    def poner(nombre,ok,detalle):
        c[nombre]=dict(resultado='APROBADA' if ok else 'FALLIDA',detalle=detalle)
    for grupo,tabla in (('cocina',COCINA),('cuarto',CUARTO)):
        for n in tabla:
            carpeta=dest/grupo/n
            tam=[Image.open(carpeta/f'{v}.png').size for v in VISTAS]
            poner(f'{n}: tres vistas de 1600 px o más',all(min(t)>=1600 for t in tam),str(tam))
            if n in MUEBLES_OJO:
                ojo=reg['muebles'][n]['vistas'][0]['ojo_mm'][1]
                poner(f'{n}: ojo a 1.45 m en la primera vista',abs(ojo-OJO)<5,f'{ojo:.1f} mm')
    for grupo,nombres in (('cocina',('cocina_1','cocina_2')),('cuarto',('cuarto_1','cuarto_2'))):
        for s in nombres:
            ruta=dest/grupo/f'{s}.png'
            with Image.open(ruta) as im:
                ok=im.size==(1920,1080) and im.mode=='L'
                tam,modo=im.size,im.mode
            t=negro(ruta)
            poner(f'{s}: 1920 x 1080, sólo línea',ok and t<.12,f'{tam}, modo {modo}, tinta {t:.3f}')
            ojo=reg[grupo][s]['ojo_mm'][1]
            poner(f'{s}: ojo de pie a 1.45 m',abs(ojo-OJO)<1,f'{ojo:.1f} mm')
    # Las escenas usan los mismos modelos que las vistas (se arman con v=3).
    iguales={n:clave(fabrica(n)(3))==reg['muebles'][n]['modelo'] for n in list(COCINA)+list(CUARTO)}
    poner('las escenas usan los mismos modelos que las vistas',all(iguales.values()),str(iguales))
    # El cuaderno del escritorio es el mismo modelo que el de la sala (mesa.py copiado sin cambios).
    a=(AQUI/'mesa.py').read_bytes()
    b=(RAIZ/'prueba_claude_casa'/'mesa.py').read_bytes()
    poner('el cuaderno es el mismo modelo que el de la sala (mesa.py idéntico)',a==b,f'{len(a)} y {len(b)} bytes')
    # Nada cambió fuera de esta carpeta: archivos más nuevos que el inicio en las carpetas leídas.
    inicio=datetime.fromisoformat(INICIO).timestamp()
    nuevos=[]
    for carpeta in (RAIZ/'prueba_claude_casa',RAIZ/'prueba_astra_recamara',RAIZ/'catalogo_objetos'/'mochila_lona'):
        for p in carpeta.rglob('*'):
            if p.is_file() and p.stat().st_mtime>inicio:
                nuevos.append(str(p.relative_to(RAIZ)))
    poner('no se escribió nada en las carpetas que sólo se leen',not nuevos,nuevos[:10] or 'ninguno')
    ind={}
    antes=AQUI/'cocina'/'antes'
    for nombre,ruta in (('cocina_1 (36)',antes/'cocina_1.png'),('cocina_1 (38)',dest/'cocina'/'cocina_1.png'),
                        ('cocina_2 (36)',antes/'cocina_2.png'),('cocina_2 (38)',dest/'cocina'/'cocina_2.png'),
                        ('cuarto_1',dest/'cuarto'/'cuarto_1.png'),('cuarto_2',dest/'cuarto'/'cuarto_2.png'),
                        ('recamara_1 de Astra',RAIZ/'prueba_astra_recamara'/'recamara_1.png'),
                        ('recamara_2 de Astra',RAIZ/'prueba_astra_recamara'/'recamara_2.png')):
        ind[nombre]=dict(pedacitos=pedacitos(ruta),tinta=round(negro(ruta),4))
    c['indicadores (no deciden)']=dict(resultado='MEDIDO',detalle=ind)
    return c

def repetir():
    t0=time.time()
    dest=AQUI/datetime.now().strftime('repeticion_%Y%m%d_%H%M%S')
    producir(dest)
    iguales=[]
    for ruta in sorted(dest.rglob('*.png')):
        rel=ruta.relative_to(dest)
        original=AQUI/rel
        iguales.append((str(rel),original.exists() and original.read_bytes()==ruta.read_bytes()))
    bien=sum(ok for _,ok in iguales)
    linea=f'{"APROBADA" if bien==len(iguales) else "FALLIDA"} · {bien} de {len(iguales)} imágenes idénticas · {time.time()-t0:.0f} s'
    print(linea)
    for r,ok in iguales:
        if not ok:
            print('distinta:',r)
    (dest/'resultado.txt').write_text(linea+'\n'+'\n'.join(r for r,ok in iguales if not ok),encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repetir',action='store_true')
    p.add_argument('--nucleo',type=int,default=0)
    a=p.parse_args()
    fijar(a.nucleo)
    if a.repetir:
        repetir()
    else:
        t0=time.time()
        reg=producir(AQUI)
        reg['segundos']=round(time.time()-t0,1)
        (AQUI/'registro.json').write_text(json.dumps(reg,ensure_ascii=False,indent=1,default=float),encoding='utf8')
        c=comprobar(AQUI,reg)
        (AQUI/'comprobaciones.json').write_text(json.dumps(c,ensure_ascii=False,indent=1),encoding='utf8')
        for k,v in c.items():
            print(v['resultado'],'·',k,'·',v['detalle'])
        print(f'{time.time()-t0:.0f} s')
