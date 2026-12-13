"""Desde la raíz del estudio, ejecutar
python -I -B proyectos/02_trazo_natural/prueba_astra_comedor/generar.py
Añadir --comprobar para verificar la entrega sin escribir.
"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
import cpu  # Reservar un procesador lógico antes de importar bibliotecas numéricas.
from datetime import datetime
from hashlib import sha256
import argparse
import json
from PIL import Image, ImageChops
from escena import CAMARAS, MODULOS, muebles, montar, toma
from control import firma, medir, exigir
from tinta import dibujar
from pruebas import guardar
from comparacion import comparar, ORIGEN

NOMBRES=('01_frente.png','02_costado.png','03_arriba.png')
SALAS=('comedor_1.png','comedor_2.png')
PAR='antes_despues_silla.png'
REGISTRO='camaras.json'


def huella(ruta):
    return sha256(ruta.read_bytes()).hexdigest()


def formatos():
    for mod in MODULOS:
        exigir(len(set(mod.VISTAS))==3,mod.__name__+' requiere tres ángulos.')
        for archivo in NOMBRES:
            yield mod.__name__+'/'+archivo,getattr(mod,'PAPEL',{}).get('tam',(1800,1800))
    for nombre in SALAS:
        yield nombre,(1920,1080)
    yield PAR,(2200,1580)


def revisar_png(d):
    datos={}
    for nombre,tam in formatos():
        ruta=d/nombre
        with Image.open(ruta) as im:
            exigir(im.format=='PNG' and im.size==tam and im.mode=='L','Formato de '+nombre)
            im.load()
            exigir(im.getextrema()==(0,255),'Falta tinta o papel en '+nombre)
            caja=ImageChops.invert(im).point(lambda x:255 if x>40 else 0).getbbox()
            if nombre not in SALAS:
                a,b,c,e=caja
                exigir(min(a,b,im.width-c,im.height-e)>4,'Recorte de '+nombre)
            if '/' in nombre:
                exigir(min(tam)>=1600,'Resolución de '+nombre)
            datos[nombre]=dict(tamano_px=tam,caja_tinta_px=caja,sha256=huella(ruta))
    exigir(len(datos)==21 and len({v['sha256'] for v in datos.values()})==21,
           'Se esperaban 21 imágenes distintas.')
    return datos


def serial(datos):
    return json.dumps(datos,indent=2,ensure_ascii=False,allow_nan=False)+'\n'


def producir(d):
    exigir(d.resolve().is_relative_to(BASE),'Destino fuera del comedor.')
    if d!=BASE:
        d.mkdir(parents=True,exist_ok=False)
    for nombre,_ in formatos():
        exigir(not (d/nombre).exists(),'Ya existe '+nombre)
    exigir(not (d/REGISTRO).exists(),'Ya existe un registro en el destino.')
    m=muebles()
    medidas=medir(m)
    camaras={}
    for mod in MODULOS:
        n=mod.__name__
        pieza=m[n]
        original=firma(pieza)
        for archivo,a in zip(NOMBRES,mod.VISTAS):
            im,info=dibujar(pieza,a,**getattr(mod,'PAPEL',{}))
            exigir(firma(pieza)==original,n+' cambió de forma entre ángulos.')
            nombre=n+'/'+archivo
            guardar(im,d/nombre)
            camaras[nombre]=dict(info,modelo_sha256=original)
        print('Tres vistas de '+n,flush=True)
    guardar(comparar(),d/PAR)
    sala=montar(m)
    original=firma(sala)
    for i,nombre in enumerate(SALAS):
        im,info=toma(sala,i)
        exigir(firma(sala)==original,'Cambió el cuarto entre tomas.')
        guardar(im,d/nombre)
        camaras[nombre]=dict(info,modelo_sha256=original)
        print(nombre,flush=True)
    datos=dict(medidas=medidas,camaras=camaras,imagenes=revisar_png(d),
               antes_catalogo_sha256=[huella(r) for r in ORIGEN])
    with (d/REGISTRO).open('x',encoding='utf8',newline='\n') as f:
        f.write(serial(datos))
    return datos


def comprobar(d):
    registro=json.loads((d/REGISTRO).read_text(encoding='utf8'))
    exigir([huella(r) for r in ORIGEN]==registro['antes_catalogo_sha256'],'Cambió uno de los guiones del catálogo.')
    exigir(serial(revisar_png(d))==serial(registro['imagenes']),'Imágenes diferentes del registro.')
    m=muebles()
    exigir(serial(medir(m))==serial(registro['medidas']),'Cambió la distribución.')
    camaras=registro['camaras']
    for mod in MODULOS:
        n=mod.__name__
        original=firma(m[n])
        for archivo,a in zip(NOMBRES,mod.VISTAS):
            info=camaras[n+'/'+archivo]
            exigir(info['modelo_sha256']==original and info['angulo']==list(a),'Modelo o giro de '+n)
    cuarto=firma(montar(m))
    exigir(len(CAMARAS)==2,'Cantidad de cámaras del cuarto.')
    for nombre,ajustes in zip(SALAS,CAMARAS):
        info=camaras[nombre]
        exigir(info['modelo_sha256']==cuarto,'Montaje de '+nombre)
        medios=info['vidrios']
        exigir(sorted(d['medio'] for d in medios)==['agua','botella','paño','paño'] and
                all(d['tinta_desviada']>0 for d in medios),'Desvío de tinta en '+nombre)
        for clave,campo in [('ang','angulo'),('centro','centro_mm'),('despl','desplazamiento_px'),
                             ('dist','distancia_mm'),('foco','focal_px'),('grosor','grosor')]:
            valor=ajustes[clave]
            exigir(info[campo]==(list(valor) if isinstance(valor,tuple) else valor),'Cámara de '+nombre)
    exigir(camaras[SALAS[0]]['ojo_mm']!=camaras[SALAS[1]]['ojo_mm'],'Falta la segunda cámara.')
    print('APROBADA. 21 PNG, seis modelos en tres ángulos, dos cámaras del mismo cuarto, mantel, apoyos, vidrio, recorridos y retiro de silla.')


def main():
    p=argparse.ArgumentParser(description='Dibujar el comedor en CPU, sin reemplazar vistas guardadas.')
    p.add_argument('--comprobar',action='store_true',help='Revisar los originales sin generar nuevas vistas.')
    if p.parse_args().comprobar:
        comprobar(BASE)
        return
    repeticion=any((BASE/n).exists() for n,_ in formatos()) or (BASE/REGISTRO).exists()
    destino=BASE/('repeticion_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')) if repeticion else BASE
    producir(destino)
    comprobar(destino)
    print('Carpeta de salida',destino)
    if repeticion and (BASE/REGISTRO).is_file():
        dif=[n for n in [k for k,_ in formatos()]+[REGISTRO]
             if not (BASE/n).is_file() or (BASE/n).read_bytes()!=(destino/n).read_bytes()]
        if dif:
            raise ValueError(f"FALLIDA. Diferencias con la primera entrega {dif}")
        else:
            print('APROBADA. Los 21 PNG y camaras.json coinciden byte por byte.')

if __name__=='__main__':
    main()
