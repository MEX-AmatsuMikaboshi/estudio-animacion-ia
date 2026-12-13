"""Vistas de estudio y giro, fuera del catálogo común. Una sola CPU, incluso al codificar."""
import cpu
import subprocess, json, hashlib
from datetime import datetime
from vueltas import BASE,ajustes,guardar,dibujar,mosaico,np
import licuadora,tabla,sarten,olla,microondas,plancha
MODULOS=(licuadora,tabla,sarten,olla,microondas,plancha)

def huella(ruta):
    return hashlib.sha256(ruta.read_bytes()).hexdigest()

def firma(o):
    h=hashlib.sha256()
    for fila in o.formas+o.lineas:
        for elemento in fila:
            if elemento is None:
                h.update(b'-')
            else:
                a=np.asarray(elemento)
                h.update(str((a.dtype,a.shape)).encode())
                h.update(a.tobytes())
    h.update(str(o.materiales).encode())
    return h.hexdigest()

def video(o,p):
    conf=ajustes(o,tam=720)
    # El proceso hijo hereda la afinidad del proceso que lo crea.
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-filter_threads','1',
         '-f','rawvideo','-pix_fmt','gray','-video_size','720x720','-framerate','12',
         '-i','pipe:0','-an','-c:v','libx264','-pix_fmt','yuv420p','-threads','1',
         '-crf','13','-preset','veryfast','-movflags','+faststart',str(p)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for a in range(0,360,5):
            im=dibujar(o,(a,19),**conf)[0]
            ff.stdin.write(im.tobytes())
        ff.stdin.close()
        if ff.wait(): raise RuntimeError('FALLIDA la codificación de '+str(p))
    return info_video(p)

def info_video(p):
    r=subprocess.check_output(['ffprobe','-v','error','-threads','1','-select_streams','v:0',
        '-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,duration',
        '-of','json',str(p)])
    info=json.loads(r)['streams'][0]
    if (info['width'],info['height'],int(info['nb_read_frames']),float(info['duration']))!=(720,720,72,6.):
        raise ValueError('FALLIDA la lectura de '+str(p))
    return info

def por_objeto(m,d):
    nombre=m.__name__
    p=d/nombre
    p.mkdir(exist_ok=False,parents=True)
    o=m.modelo()
    original=firma(o)
    for e in [12,38]:
        ims=[]
        for a in range(0,360,45):
            im=dibujar(o,(a,e),tam=(960,960),lado=835,ss=3,grosor=.9)[0]
            guardar(im,p/f'h{e}_{a:03}.png')
            ims.append(im)
        guardar(mosaico(ims,4),p/f'tira_{e}.png')
    guardar(dibujar(o,(156,-42),tam=(960,960),lado=820,grosor=.91)[0],p/'debajo.png')
    print('16 vistas y base',nombre,flush=True)
    v=video(o,p/'vuelta.mp4')
    if original!=firma(o): raise AssertionError('Cambió el modelo')
    print('Vídeo comprobado',nombre,flush=True)
    return dict(modelo=original,video=v,archivos={f.name:huella(f) for f in sorted(p.iterdir())})

def producir(d):
    if not d.resolve().is_relative_to(BASE): raise ValueError(d)
    d.mkdir(exist_ok=False)
    datos={m.__name__:por_objeto(m,d) for m in MODULOS}
    with (d/'control.json').open('x',encoding='utf8',newline='\n') as f:
        json.dump(datos,f,ensure_ascii=False,indent=2)
    return datos
if __name__=='__main__':
    d=BASE/'vueltas'
    if d.exists():
        d=BASE/('vueltas_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    producir(d)
