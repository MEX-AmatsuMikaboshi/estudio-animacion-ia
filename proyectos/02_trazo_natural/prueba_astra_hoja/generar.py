"""Desde la carpeta de la prueba, ejecutar python -B -X utf8 generar.py
Salida en una carpeta nueva. Requiere Python, NumPy, Pillow, Numba y FFmpeg.
"""
import os
import ctypes
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
for nombre in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS",
               "MKL_NUM_THREADS", "NUMBA_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[nombre] = "1"


def limitar():
    # El codificador y el decodificador heredan la afinidad del proceso.
    tope = max(1,min(2,(os.cpu_count() or 2)//2))
    if os.name == 'nt':
        kernel = ctypes.WinDLL("kernel32",use_last_error=True)
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        h = ctypes.c_void_p(kernel.GetCurrentProcess())
        mask, todo = ctypes.c_size_t(), ctypes.c_size_t()
        if not kernel.GetProcessAffinityMask(h,ctypes.byref(mask),ctypes.byref(todo)):
            raise ctypes.WinError(ctypes.get_last_error())
        bits = [1<<i for i in range(64) if mask.value & (1<<i)]
        if not kernel.SetProcessAffinityMask(h,ctypes.c_size_t(sum(bits[:tope]))):
            raise ctypes.WinError(ctypes.get_last_error())
    elif hasattr(os,"sched_setaffinity"):
        os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[:tope])


limitar()
sys.dont_write_bytecode = True
import argparse
import json
import subprocess as sp
import csv
from datetime import datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from caida import movimiento, camara
from tinta import W,H,dibujar,estudio

AQUI = Path(__file__).resolve().parent
CARTA = ((279.4,215.9),4.825,1.)
SERVILLETA = ((244.,244.),1.97,.19)
FF = ['ffmpeg','-nostdin','-v','error','-filter_threads','1','-threads','1']


def leer(ruta):
    return json.loads(ruta.read_text(encoding='utf-8'))


def fuente(n, negrita=False):
    nombre = 'segoeuib.ttf' if negrita else 'segoeui.ttf'
    try:
        return ImageFont.truetype(nombre,n)
    except OSError:
        return ImageFont.load_default(n)


def secuencia(ruta, fps):
    cmd = FF+['-hwaccel','none','-i',str(ruta),'-threads','1','-f','rawvideo','-pix_fmt','gray','-']
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        while True:
            raw = proc.stdout.read(W*H)
            if not raw:
                break
            yield Image.frombytes('L',(W,H),raw)
        if proc.wait():
            raise RuntimeError("Error al decodificar "+str(ruta))


def tira(ruta, cuadros, seleccion, fps, nombre):
    cols = 4
    ancho, alto, borde, pie = 480,270,22,48
    filas = (len(seleccion)+cols-1)//cols
    detalle = len(seleccion)==16
    extra = 64 if detalle else 0
    img = Image.new('L',(cols*(ancho+borde)+borde,filas*(alto+pie)+114+extra),243)
    d = ImageDraw.Draw(img)
    d.text((borde,21),nombre,fill=28,font=fuente(32,True))
    d.text((img.width-borde,33),f'PLANO FIJO     /     {fps} CUADROS POR SEGUNDO',
           font=fuente(17,True),anchor="ra",fill=89)
    for i,k in enumerate(seleccion):
        x,y = borde+(ancho+borde)*(i%cols),90+(alto+pie)*(i//cols)
        if detalle and i>=12:
            # Mismo recorte para todo el contacto, sin seguir la hoja.
            if i==12:
                d.text((borde,y+4),"El apoyo, de cerca",font=fuente(26,True),fill=36)
            y+=extra
            foto = cuadros[k].crop((742,675,1318,999)).resize((ancho,alto),Image.Resampling.LANCZOS)
        else:
            foto = cuadros[k].resize((ancho,alto),Image.Resampling.LANCZOS)
        img.paste(foto,(x,y))
        d.text((x,y+alto+6),f'{k:03}',font=fuente(19,True),fill=42)
        d.text((x+ancho,y+alto+6),(f'{k/fps:.2f} s').replace('.',','),anchor='ra',
               font=fuente(18),fill=76)
    img.save(ruta)


def verificar(ruta, datos, info, seleccion, etiqueta):
    fps = datos["fps"]
    cmd = ['ffprobe','-v','error','-select_streams','v:0','-show_entries',
           'stream=width,height,avg_frame_rate,duration,codec_name,nb_frames','-of','json',str(ruta)]
    metadatos = json.loads(sp.check_output(cmd))["streams"][0]
    print(metadatos, flush=True)
    assert (metadatos["width"],metadatos["height"],metadatos["avg_frame_rate"]) == (W,H,f'{fps}/1')
    assert 4 <= float(metadatos["duration"]) <= 7
    fotogramas = {}
    anterior = None
    fin = 0
    diferencia = []
    for i,foto in enumerate(secuencia(ruta,fps)):
        if i in seleccion:
            fotogramas[i]=foto
        a = np.asarray(foto)
        if anterior is not None:
            delta = np.abs(a.astype('int16')-anterior)
            if delta.max()>16:
                fin = i
            diferencia.append(int(delta.max()))
        anterior = a
    assert i+1 == len(info) == int(metadatos['nb_frames'])
    print('Último cambio mayor a 16 niveles:',fin,'en',len(info),'cuadros')
    print('Últimos 12 cambios máximos:',diferencia[-12:])
    titulo = {'final':'Una hoja al caer', 'servilleta':'La caída de una servilleta'}
    tira(ruta.with_name('tira_'+etiqueta+'.png'),fotogramas,seleccion,fps,
         titulo.get(etiqueta,'La caída de una hoja    /    '+etiqueta))


def generar(datos, objeto, etiqueta, salida, fondo):
    fps=datos['fps']
    video=salida/('hoja_final.mp4' if etiqueta=='final' else etiqueta+'.mp4')
    if any(p.exists() for p in [video,salida/(etiqueta+'.csv'),salida/('tira_'+etiqueta+'.png')]):
        raise FileExistsError("Se conservan las salidas. Ejecutar sin --original para una carpeta nueva.")
    cuadros=movimiento(datos,*objeto)
    n = max(round(4.5*fps),len(cuadros)+round(fps*.91))
    if n>7*fps:
        raise ValueError('Falta tiempo para el reposo. Revisar la altura o la masa.')
    print(etiqueta,'·',n,'cuadros',flush=True)
    cmd = FF + ['-n','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r',str(fps),'-i','-',
                '-an','-c:v','libx264','-threads','1','-preset','fast','-qp','9','-g','240',
                '-pix_fmt','yuv420p','-movflags','+faststart',str(video)]
    info=[]
    alto_inicial = cuadros[0][0][:,:,1].min()
    assert alto_inicial>0
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        try:
            for i in range(n):
                if i<len(cuadros):
                    s,b = cuadros[i]
                    a = camara(datos,s)
                    xy = a[:,:,:2].reshape(-1,2)
                    margen = min(xy.min(),(np.array([W,H])-xy).min())
                    frame = dibujar(fondo,s,datos,etiqueta=='servilleta').tobytes()
                fila=[i,i/fps,*b[1:],*xy.mean(0),margen,s[:,:,1].min(),np.mean(s[:,:,1]==0)]
                if datos.get("version",1)>=4:
                    fila[2:5]=s.mean((0,1))
                    fila.extend(s[[0,0,-1,-1],[0,-1,-1,0],1])
                info.append(fila)
                proc.stdin.write(frame)
        finally:
            proc.stdin.close()
        if proc.wait():
            raise RuntimeError("No se pudo crear "+str(video))
    with (salida/(etiqueta+'.csv')).open('x',encoding='utf-8',newline='') as f:
        w=csv.writer(f)
        if datos.get('version',1)>=4:
            w.writerow(('cuadro s centro_x_mm centro_altura_mm centro_z_mm balanceo_guia_deg '
                        'inclinacion_guia_deg rumbo_guia_deg arco_guia_mm centro_x_px centro_y_px '
                        'margen_px altura_min_mm fraccion_apoyada esquina_fondo_izq_mm '
                        'esquina_fondo_der_mm esquina_frente_der_mm esquina_frente_izq_mm').split())
        else:
            w.writerow('cuadro s x_mm altura_libre_mm z_mm balanceo_deg inclinacion_deg rumbo_deg arco_mm centro_x_px centro_y_px margen_px altura_min_mm fraccion_apoyada'.split())
        w.writerows(np.round(info,5))
    primer=next(i for i,row in enumerate(info) if row[13]>0)
    print("Contacto",primer,"Margen mínimo",min(r[11] for r in info),flush=True)
    seleccion = np.round(np.linspace(0,primer,9)).astype(int).tolist()+[primer+4,primer+8,n-1]
    if etiqueta=='v3':
        seleccion=[0,13,22,34,46,52,59,73,82,87,92,n-1]
    elif etiqueta=='final' and objeto==CARTA and primer==75:
        seleccion=[0,12,22,32,44,48,55,61,68,75,80,n-1,75,80,84,90]
    elif etiqueta=='servilleta' and objeto==SERVILLETA and primer==95:
        seleccion=[0,14,24,37,54,60,68,78,86,95,103,n-1]
    verificar(video,datos,info,seleccion,etiqueta)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('version',nargs='?',choices=['v1','v2','v3','final','servilleta','todo'],default='todo')
    cli.add_argument('--original',action='store_true',help='Primer render solamente. Nunca sustituye videos existentes.')
    args = cli.parse_args()
    salida = AQUI
    if not args.original:
        salida = AQUI / datetime.now().strftime("repeticion_%Y%m%d_%H%M%S_%f")
        salida.mkdir()
    print(salida,flush=True)

    for etiqueta in (['v1','v2','v3','final','servilleta'] if args.version=='todo' else [args.version]):
        datos = leer(AQUI / (etiqueta+'.json' if etiqueta.startswith('v') else 'movimiento.json'))
        objeto = SERVILLETA if etiqueta=='servilleta' else CARTA
        generar(datos,objeto,etiqueta,salida,estudio(datos.get("version",1)))


if __name__=='__main__':
    main()
