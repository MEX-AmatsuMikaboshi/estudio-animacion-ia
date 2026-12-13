"""Desde la raíz del estudio
python -I -B proyectos/02_trazo_natural/prueba_astra_cocina/generar.py
Para revisar sin escribir, añadir --comprobar. Para repetir también los giros, --completo.
"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
import cpu
import argparse,json
from datetime import datetime
from PIL import Image,ImageChops,ImageDraw,ImageFont
import escena,control,fichas,comparar
from fichas import MODULOS,huella,firma
from control import exigir
from estudio import guardar
from tinta import dibujar

VISTAS=('01_frente.png','02_costado.png','03_arriba.png')
BARRA=('cocinando_1.png','cocinando_2.png')
TITULOS=('Licuadora','Tabla de picar','Sartén','Olla de aluminio','Microondas','Plancha y burro')
HOJA='piezas.png'
REG='camaras.json'

def serial(datos):
    return json.dumps(datos,ensure_ascii=False,allow_nan=False,indent=2)+'\n'

def leer(p):
    return json.loads(p.read_text(encoding='utf8'))

def salidas():
    for m in MODULOS:
        for nombre in VISTAS:
            yield m.__name__+'/'+nombre,m.PAPEL.get('tam',(1800,1800))
    for n in BARRA: yield n,(1920,1080)
    yield HOJA,(2160,1530)

def revisar_png(p,tam,aislado=True):
    with Image.open(p) as im:
        exigir(im.format=='PNG' and im.size==tam and im.mode=='L','Formato de '+str(p))
        im.load()
        exigir(im.getextrema()[0]<48 and im.getextrema()[1]==255,'Falta tinta o papel '+str(p))
        a,b,c,d=ImageChops.invert(im).point(lambda x:255 if x>35 else 0).getbbox()
        if aislado:
            exigir(min(a,b,im.width-c,im.height-d)>4,'Recorte de '+str(p))
        return dict(tamano_px=tam,caja_px=[a,b,c,d],sha256=huella(p))

def inventario(d):
    sal={}
    for nombre,tam in salidas():
        if '/' in nombre: exigir(min(tam)>=1600,'Resolución '+nombre)
        sal[nombre]=revisar_png(d/nombre,tam,nombre not in BARRA)
    exigir(len(set(x['sha256'] for x in sal.values()))==21,'Faltan dibujos distintos')
    return sal

def lamina(d):
    hoja=Image.new('L',(2160,1530),255)
    t=ImageDraw.Draw(hoja)
    letra=ImageFont.truetype('segoeui.ttf',31)
    for i,m in enumerate(MODULOS):
        x,y=360+720*(i%3),340+750*(i//3)
        with Image.open(d/m.__name__/VISTAS[0]) as im:
            recorte=im.crop(ImageChops.invert(im).getbbox())
            recorte.thumbnail((626,546),Image.Resampling.LANCZOS)
            hoja.paste(recorte,(x-recorte.width//2,y-recorte.height//2))
        t.text((x,y+339),TITULOS[i],fill=0,anchor='mm',font=letra)
    guardar(hoja,d/HOJA)

def modelos():
    return {m.__name__:m.modelo() for m in MODULOS}

def producir(d):
    exigir(d.resolve().is_relative_to(BASE),'Carpeta fuera de cocina')
    if d!=BASE: d.mkdir(exist_ok=False)
    for n,_ in salidas():
        exigir(not (d/n).exists(),'Ya existe '+n)
    objs=modelos()
    p=escena.piezas()
    medidas=control.medir(p,objs)
    c={}
    for m in MODULOS:
        nombre=m.__name__
        pieza=objs[nombre]
        original=firma(pieza)
        exigir(len(set(m.VISTAS))==3,'Tres ángulos por pieza')
        for n,a in zip(VISTAS,m.VISTAS):
            im,info=dibujar(pieza,a,**m.PAPEL)
            exigir(firma(pieza)==original,'Cambió '+nombre)
            ruta=nombre+'/'+n
            guardar(im,d/ruta)
            c[ruta]=dict(info,modelo_sha256=original)
        print('Tres vistas de',nombre,flush=True)
    lamina(d)
    o=escena.montar(p)
    original=firma(o)
    for i,n in enumerate(BARRA):
        im,info=escena.toma(o,i)
        exigir(firma(o)==original,'Cambió la barra')
        guardar(im,d/n)
        c[n]=dict(info,modelo_sha256=original)
        print(n,flush=True)
    medidas['vidrio']=control.vidrio(o)
    datos=dict(medidas=medidas,camaras=c,imagenes=inventario(d))
    with (d/REG).open('x',encoding='utf8',newline='\n') as f:
        f.write(serial(datos))

def revisar_giros(d,objs):
    datos=leer(d/'vueltas/control.json')
    for n,o in objs.items():
        p=d/'vueltas'/n
        exigir(datos[n]['modelo']==firma(o),'Modelo del giro '+n)
        for nombre,h in datos[n]['archivos'].items():
            exigir(huella(p/nombre)==h,'Cambio en '+nombre)
        for e in (12,38):
            for a in range(0,360,45):
                revisar_png(p/f'h{e}_{a:03}.png',(960,960))
        revisar_png(p/'debajo.png',(960,960))
        exigir(fichas.info_video(p/'vuelta.mp4')==datos[n]['video'],'Vídeo '+n)
    medidas=leer(d/'prueba_giro/medidas.json')
    import numpy as np
    for n in ('licuadora','microondas'):
        r=medidas[n]
        exigir(r['paso']==5,'Paso de la secuencia')
        for k,v in comparar.medir(objs[n],r['inicio']).items():
            exigir(v==r[k],'Cambió la presión '+n)
        for modo in ('gradual','corte'):
            valores=[]
            for j in range(12):
                ruta=d/'prueba_giro'/n/modo/f'{j:02d}.png'
                revisar_png(ruta,(640,640))
                with Image.open(ruta) as im:
                    valores.append(round(float((255.-np.asarray(im)).sum()/255),2))
            exigir(valores==r[modo]['tinta_px'],'Tinta en '+n)
        exigir(r['gradual']['maximo_porcentaje']<r['corte']['maximo_porcentaje'],'Prueba de presión '+n)
    print('APROBADA. 96 vistas de giro, seis bases, seis vídeos completos y dos comparaciones de doce pasos.',flush=True)

def comprobar(d,extras):
    datos=leer(d/REG)
    exigir(serial(inventario(d))==serial(datos['imagenes']),'Huellas de imágenes')
    objs=modelos()
    p=escena.piezas()
    o=escena.montar(p)
    med=control.medir(p,objs)
    med['vidrio']=control.vidrio(o)
    exigir(serial(med)==serial(datos['medidas']),'Montaje y vidrio')
    c=datos['camaras']
    for m in MODULOS:
        n=m.__name__
        for ruta,a in zip(VISTAS,m.VISTAS):
            t=c[n+'/'+ruta]
            exigir(t['angulo']==list(a) and t['modelo_sha256']==firma(objs[n]),'Cámara de '+n)
    for i,n in enumerate(BARRA):
        exigir(c[n]['modelo_sha256']==firma(o) and c[n]['angulo']==list(escena.CAMARAS[i]['ang']),'Cámara de barra')
    exigir(c[BARRA[0]]['ojo_mm']!=c[BARRA[1]]['ojo_mm'],'Segunda cámara')
    print('APROBADA. 18 dibujos, lámina, dos tomas, apoyos, cables y vidrio.',flush=True)
    revisar_giros(extras,objs)

def main():
    parser=argparse.ArgumentParser(description='Dibujo local de la cocina en CPU.')
    g=parser.add_mutually_exclusive_group()
    g.add_argument('--comprobar',action='store_true')
    g.add_argument('--completo',action='store_true')
    args=parser.parse_args()
    if args.comprobar:
        comprobar(BASE,BASE)
        return
    repetir=(BASE/REG).exists() or any((BASE/n).exists() for n,_ in salidas())
    d=BASE/('repeticion_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')) if repetir else BASE
    producir(d)
    extras=d if args.completo and repetir else BASE
    if not (extras/'prueba_giro').exists(): comparar.comparar(extras/'prueba_giro')
    if not (extras/'vueltas').exists(): fichas.producir(extras/'vueltas')
    comprobar(d,extras)
    if repetir:
        nombres=[REG]+[n for n,_ in salidas()]
        if args.completo:
            for sub in ('vueltas','prueba_giro'):
                nombres.extend(str(f.relative_to(d)) for f in (d/sub).rglob('*') if f.is_file())
        dif=[n for n in nombres if not (BASE/n).is_file() or huella(BASE/n)!=huella(d/n)]
        exigir(not dif,'Diferencias al repetir '+str(dif))
        print('APROBADA.',len(nombres),'archivos idénticos byte por byte.')
    print('Carpeta de salida',d)

if __name__=='__main__':
    main()
