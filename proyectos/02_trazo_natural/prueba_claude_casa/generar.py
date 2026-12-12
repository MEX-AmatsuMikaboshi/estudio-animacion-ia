"""Genera toda la entrega del encargo 36 (sala corregida y cocina). Sólo procesador, un núcleo.

Desde la raíz del estudio:
  python -I proyectos/02_trazo_natural/prueba_claude_casa/generar.py
    Dibuja sala/sala_1.png, sala/sala_2.png, sala/antes_despues.png, las tres vistas de cada
    mueble (los nuevos de la cocina en cocina/<mueble>/ y los de la sala en sala/muebles/),
    cocina/cocina_1.png, cocina/cocina_2.png y antes_despues_estufa.png; escribe
    registro.json y comprobaciones.json.
  python -I proyectos/02_trazo_natural/prueba_claude_casa/generar.py --repetir
    Dibuja todo otra vez en repeticion_<fecha>/ y compara byte por byte.

Los modelos están separados de las escenas: sofa.py, mesa.py, mueble_tv.py, planta.py,
estufa.py, tarja.py (mueble con tarja y alacena), garrafon.py, mesa_cocina.py,
refri_astra.py y silla_astra.py dan cada mueble; cuarto.py (sala) y cocina.py sólo los
acomodan y ponen las cámaras.
"""
import sys
import json
import time
import hashlib
import argparse
import subprocess
from pathlib import Path
from datetime import datetime
AQUI=Path(__file__).resolve().parent
sys.path.insert(0,str(AQUI))
sys.dont_write_bytecode=True
from nucleo import fijar
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
from scipy import ndimage

SALA_ANTES=AQUI.parent/'prueba_claude_sala'
ESTUFA_34=AQUI.parent/'prueba_claude_objetos'/'estufa'
ASTRA=AQUI.parent/'prueba_astra_objetos'
MUEBLES_SALA=('sofa','mesa_centro','mueble_tv','planta')
MUEBLES_COCINA=('estufa','mueble_tarja','alacena','garrafon','mesa_cocina')
INICIO='2026-12-12T01:40:00'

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
    im=im.convert('L').crop((a-m,b-m,c+m,d+m))
    s=min(ancho/im.width,alto/im.height)
    return im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.Resampling.LANCZOS)

def lamina_sala(dest):
    """Antes (encargo 35) y ahora, las dos cámaras."""
    W,H=2000,1300
    hoja=Image.new('L',(W,H),255)
    d=ImageDraw.Draw(hoja)
    d.text((W/2,40),'Sala: encargo 35 (antes) y encargo 36 (ahora)',font=titulo(44),fill=0,anchor='mm')
    for j,(col,base) in enumerate((('Encargo 35',SALA_ANTES),('Encargo 36 (ahora)',dest/'sala'))):
        d.text((40+j*980+470,100),col,font=letra(34),fill=0,anchor='mm')
        for i,n in enumerate(('sala_1','sala_2')):
            with Image.open(base/f'{n}.png') as im:
                mini=im.convert('L').resize((940,529),Image.Resampling.LANCZOS)
            x,y=40+j*980,140+i*570
            hoja.paste(mini,(x,y))
            d.rectangle((x,y,x+939,y+528),outline=0,width=2)
    d.text((W/2,H-30),'Planta, cobija, cojines del respaldo, cámara 2, foto, taza y control',font=letra(28),fill=0,anchor='mm')
    hoja.save(dest/'sala'/'antes_despues.png')

def lamina_estufa(dest,ahora):
    """Catálogo, encargo 34 y ahora, con el mismo ángulo (giro 25°, altura 14°)."""
    W,H=3300,1500
    hoja=Image.new('L',(W,H),255)
    d=ImageDraw.Draw(hoja)
    piezas=[('Catálogo',ESTUFA_34/'anterior'/'ojos_34.png','antes del encargo 34'),
            ('Encargo 34',ESTUFA_34/'ojos_34.png','tapa como tabla, trapo parejo'),
            ('Encargo 36 (ahora)',ahora,'lámina doblada, vidrio, frijoles y tortillas')]
    for i,(nombre,ruta,nota) in enumerate(piezas):
        cx=550+i*1100
        if isinstance(ruta,Image.Image):
            mini=encajar(ruta,1000,1250)
        else:
            with Image.open(ruta) as im:
                im.load()
                mini=encajar(im,1000,1250)
        hoja.paste(mini,(cx-mini.width//2,H-60-mini.height))
        d.text((cx,60),nombre,font=titulo(54),fill=0,anchor='mm')
        d.text((cx,120),nota,font=letra(32),fill=0,anchor='mm')
        if i:
            d.line((cx-550,50,cx-550,H-50),fill=0,width=2)
    d.text((W/2,H-22),'Las tres con el mismo ángulo: giro 25°, cámara 14° arriba',font=letra(26),fill=0,anchor='mm')
    hoja.save(dest/'antes_despues_estufa.png')

def producir(dest):
    from tinta import dibujar
    import vistas
    import cuarto
    import cocina
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'sala').mkdir(exist_ok=True)
    (dest/'cocina').mkdir(exist_ok=True)
    reg={'fecha':datetime.now().isoformat(timespec='seconds'),'muebles':{},'sala':{},'cocina':{}}
    for n in MUEBLES_SALA+MUEBLES_COCINA:
        o=vistas.fabrica(n)(3)
        carpeta=dest/('sala/muebles' if n in MUEBLES_SALA else 'cocina')/n
        carpeta.mkdir(parents=True,exist_ok=True)
        fichas=[]
        for i,ang in enumerate(vistas.tomas(o,n)):
            im,ficha=dibujar(o,ang,lado=1610)
            im.save(carpeta/f'{vistas.VISTAS[i]}.png')
            fichas.append(dict(ficha,vista=vistas.VISTAS[i]))
            print(n,vistas.VISTAS[i],flush=True)
        if n=='estufa':
            ahora,ficha=dibujar(o,vistas.ESTUFA_CATALOGO,lado=1610)
            ahora.save(carpeta/'angulo_catalogo.png')
            reg['estufa_angulo_catalogo']=ficha
        reg['muebles'][n]=dict(modelo=clave(o),vistas=fichas)
    o=cuarto.sala(3)
    for n in ('sala_1','sala_2'):
        im,info=cuarto.toma(o,n)
        im.save(dest/'sala'/f'{n}.png')
        reg['sala'][n]=dict(info,**cuarto.CAMARAS[n])
        print(n,flush=True)
    o=cocina.cocina(3)
    for n in ('cocina_1','cocina_2'):
        im,info=cocina.toma(o,n)
        im.save(dest/'cocina'/f'{n}.png')
        reg['cocina'][n]=dict(info,**cocina.CAMARAS[n])
        print(n,flush=True)
    lamina_sala(dest)
    lamina_estufa(dest,ahora)
    return reg

ASTRA_HUELLA='''
import sys,hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,{ruta!r})
import numpy as np
from comedor import refrigerador, silla
def clave(o):
    h=hashlib.sha256()
    for grupo in (o.formas,o.lineas):
        for datos in grupo:
            for v in datos:
                h.update(v.tobytes() if isinstance(v,np.ndarray) else repr(v).encode())
    return h.hexdigest()[:16]
print(clave(refrigerador(1)),clave(silla(1)))
'''

def huellas_astra():
    """Importa el archivo de Astra en otro proceso (sólo lee; sin __pycache__) y saca la
    huella de su refrigerador y su silla para compararla con las copias."""
    r=subprocess.run([sys.executable,'-I','-B','-c',ASTRA_HUELLA.format(ruta=str(ASTRA))],
                     capture_output=True,text=True,timeout=300)
    if r.returncode:
        return None,None,r.stderr[-400:]
    a,b=r.stdout.split()
    return a,b,''

def pedacitos(ruta):
    """Indicador de guiones: pedacitos de tinta sueltos (3 a 60 píxeles). No decide."""
    with Image.open(ruta) as im:
        a=np.asarray(im.convert('L'))<230
    et,n=ndimage.label(a,np.ones((3,3)))
    areas=np.bincount(et.ravel())[1:]
    return int(((areas>=3)&(areas<=60)).sum())

def negro(ruta,caja=None):
    """Fracción de tinta oscura (<128) en la imagen o en un recorte."""
    with Image.open(ruta) as im:
        a=np.asarray(im.convert('L'))
    if caja:
        x0,y0,x1,y1=caja
        a=a[y0:y1,x0:x1]
    return float((a<128).mean())

def comprobar(dest,reg):
    import vistas
    from refri_astra import refrigerador
    from silla_astra import silla
    c={}
    def poner(nombre,ok,detalle):
        c[nombre]=dict(resultado='APROBADA' if ok else 'FALLIDA',detalle=detalle)
    for n in MUEBLES_SALA+MUEBLES_COCINA:
        carpeta=dest/('sala/muebles' if n in MUEBLES_SALA else 'cocina')/n
        tam=[Image.open(carpeta/f'{v}.png').size for v in vistas.VISTAS]
        poner(f'{n}: tres vistas de 1600 px o más',all(min(t)>=1600 for t in tam),str(tam))
        ojo=reg['muebles'][n]['vistas'][0]['ojo_mm'][1]
        poner(f'{n}: ojo a 1.45 m en la primera vista',abs(ojo-1450)<5,f'{ojo:.1f} mm')
    for grupo,nombres in (('sala',('sala_1','sala_2')),('cocina',('cocina_1','cocina_2'))):
        for s in nombres:
            ruta=dest/grupo/f'{s}.png'
            with Image.open(ruta) as im:
                ok=im.size==(1920,1080) and im.mode=='L'
                tam,modo=im.size,im.mode
            t=negro(ruta)
            poner(f'{s}: 1920 x 1080, sólo línea',ok and t<.12,f'{tam}, modo {modo}, tinta {t:.3f}')
            ojo=reg[grupo][s]['ojo_mm'][1]
            poner(f'{s}: ojo de pie a 1.45 m',abs(ojo-1450)<1,f'{ojo:.1f} mm')
    # Los muebles de los cuartos son los mismos modelos de las vistas (se arman con v=3).
    import cuarto, cocina, importlib
    from estufa import estufa
    from tarja import mueble_tarja, alacena
    from garrafon import garrafon
    from mesa_cocina import mesa_cocina
    iguales={n:clave(f(3))==reg['muebles'][n]['modelo'] for n,f in
             (('estufa',estufa),('mueble_tarja',mueble_tarja),('alacena',alacena),
              ('garrafon',garrafon),('mesa_cocina',mesa_cocina))}
    poner('la cocina usa los mismos modelos que las vistas',all(iguales.values()),str(iguales))
    # El refri y la silla son los de Astra tal cual.
    a,b,err=huellas_astra()
    mia_r,mia_s=clave(refrigerador(1)),clave(silla(1))
    poner('refrigerador idéntico al de Astra (geometría)',a==mia_r,f'Astra {a} · copia {mia_r} {err}')
    poner('silla idéntica a la de Astra (geometría)',b==mia_s,f'Astra {b} · copia {mia_s} {err}')
    # Nada cambió fuera de esta carpeta: archivos más nuevos que el inicio en las carpetas leídas.
    inicio=datetime.fromisoformat(INICIO).timestamp()
    nuevos=[]
    for carpeta in (ASTRA,SALA_ANTES,AQUI.parent/'prueba_claude_objetos'):
        for p in carpeta.rglob('*'):
            if p.is_file() and p.stat().st_mtime>inicio:
                nuevos.append(str(p.relative_to(AQUI.parent)))
    poner('no se escribió nada en las carpetas que sólo se leen',not nuevos,nuevos[:10] or 'ninguno')
    # Indicadores (no deciden): pedacitos sueltos y negro en parrillas y escurridor.
    ind={}
    for nombre,ruta in (('sala_1 (35)',SALA_ANTES/'sala_1.png'),('sala_1 (36)',dest/'sala'/'sala_1.png'),
                        ('sala_2 (35)',SALA_ANTES/'sala_2.png'),('sala_2 (36)',dest/'sala'/'sala_2.png'),
                        ('cocina_1',dest/'cocina'/'cocina_1.png'),('cocina_2',dest/'cocina'/'cocina_2.png'),
                        ('recamara de Astra',ASTRA/'recamara.png')):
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
