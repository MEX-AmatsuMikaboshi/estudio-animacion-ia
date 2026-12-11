"""T57. Dibuja el guion gráfico, rueda y monta Tarde de lluvia en CPU."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rodaje import AQUI, CUADRO, EFECTOS, FPS, Alero, Cocina, Recamara
from apoyos_t52 import tira_guion
from linea_v2 import codificar, cocina, extraer, guardar, leer, ver_video


PLANOS = leer(AQUI/'planos.json')
CALLE = EFECTOS/'lluvia_calle/lluvia_calle.mp4'
VELA = EFECTOS/'vela/vela.mp4'
CORTE_CALLE = PLANOS[0]['dibujos']
INICIO_RECAMARA = CORTE_CALLE+PLANOS[1]['dibujos']
CORTE_RECAMARA = PLANOS[2]['dibujos']
CORTE_COCINA = PLANOS[4]['dibujos']
RECORTE_MECHA = (432, 500, 1440, 1067)


def origen(numero):
    if numero == 0:
        return CALLE, 0, True, None
    if numero == 3:
        return VELA, CORTE_RECAMARA, False, RECORTE_MECHA
    raise ValueError(numero)


def copiar_plano(ruta, numero, dibujos):
    video, inicio, espejo, recorte = origen(numero)
    filtros = [f'trim=start_frame={2*inicio}:end_frame={2*(inicio+dibujos)}', 'setpts=PTS-STARTPTS']
    if espejo:
        filtros.append('hflip')
    if recorte:
        x, y, x1, y1 = recorte
        filtros.extend([f'crop={x1-x}:{y1-y}:{x}:{y}:exact=1', 'scale=1920:1080:flags=lanczos'])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(video), '-an', '-vf', ','.join(filtros),
                    '-c:v', 'libx264', '-threads', '3', '-pix_fmt', 'yuv420p', '-qp', '17',
                    '-g', '1', '-movflags', '+faststart', str(ruta)], check=True)


def fotograma(numero, dibujo):
    video, inicio, espejo, recorte = origen(numero)
    foto, = extraer(video, (inicio+dibujo,), *CUADRO)
    if espejo:
        foto = foto.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if recorte:
        foto = foto.crop(recorte)
    return foto


def ajustar_texto(texto, tinta, fuente, ancho):
    lineas, linea = [], ''
    for palabra in texto.split():
        intento = f'{linea} {palabra}'.strip()
        if linea and tinta.textlength(intento, font=fuente) > ancho:
            lineas.append(linea)
            linea = palabra
        else:
            linea = intento
    return '\n'.join([*lineas, linea])


def guion_grafico(ruta, fotos):
    hoja = Image.new('RGB', (1920, 1220), '#fff')
    rotulo = ImageDraw.Draw(hoja)
    titulo = ImageFont.truetype('arialbd.ttf', 52)
    subtitulo = ImageFont.truetype('arial.ttf', 22)
    nombre = ImageFont.truetype('arialbd.ttf', 28)
    cuerpo = ImageFont.truetype('arial.ttf', 21)
    rotulo.text((42, 23), 'Tarde de lluvia', font=titulo, fill='#111')
    total = sum(p['dibujos'] for p in PLANOS)/FPS
    rotulo.text((45, 88), f'Guion gráfico · seis planos · {total:.2f} s'.replace('.', ','),
                font=subtitulo, fill='#333')
    inicio = 0
    for i, (plano, foto) in enumerate(zip(PLANOS, fotos, strict=True)):
        x, y = 42+(i%3)*620, 145+(i//3)*533
        fin = inicio+plano['dibujos']
        rotulo.text((x, y), f'{i+1:02d}  {plano["nombre"]}', font=nombre, fill='#111')
        tiempo = f'{inicio/FPS:.2f}–{fin/FPS:.2f} s'.replace('.', ',')
        rotulo.text((x+586, y+4), tiempo, font=subtitulo, fill='#333', anchor='ra')
        hoja.paste(foto.resize((596, 335), Image.Resampling.LANCZOS), (x, y+40))
        rotulo.rectangle((x, y+40, x+595, y+374), outline='#aaa', width=1)
        for dy, texto in ((388, plano['accion']), (449, plano['corte'])):
            rotulo.multiline_text((x, y+dy), ajustar_texto(texto, rotulo, cuerpo, 596), font=cuerpo,
                                 fill='#222', spacing=4)
        inicio = fin
    hoja.save(ruta)


def previo():
    tamaño = (1280, 720)
    alero, cocina = Alero(tamaño), Cocina(tamaño)
    recamara = Recamara(INICIO_RECAMARA, tamaño)
    fotos = []
    destino = AQUI/'previas'
    destino.mkdir(exist_ok=True)
    for n, plano in enumerate(PLANOS):
        i = plano['muestra']
        if n == 1:
            foto = alero.dibujar(CORTE_CALLE+i)
        elif n == 2:
            foto, datos = recamara.dibujar(i)
            print(plano['id'], datos['guias'], flush=True)
        elif n >= 4:
            foto, datos = cocina.dibujar(n-4, i+(CORTE_COCINA if n == 5 else 0))
            print(plano['id'], datos['guias'], flush=True)
        else:
            foto = fotograma(n, i)
        foto.save(destino/f'{plano["id"]}.png')
        fotos.append(foto)
    guion_grafico(AQUI/'guion_grafico.png', fotos)


def rodar(ruta, dibujar, dibujos, necesarias):
    registros = []

    def render(i):
        foto, datos = dibujar(i)
        registros.append(datos)
        return foto

    codificar(ruta, CUADRO, dibujos, FPS, render)
    cantidades = {nombre: sum(bool(r['guias'].get(nombre)) for r in registros) for nombre in necesarias}
    desacuerdos = sum(d['desacuerdos'] for d in registros)
    if desacuerdos or any(cantidades[nombre] < dibujos*fracción for nombre, fracción in necesarias.items()):
        raise ValueError(dict(plano=ruta.stem, visibles=cantidades, desacuerdos=desacuerdos))
    return dict(visibles=cantidades, desacuerdos=desacuerdos,
                comparaciones=sum(d['comparaciones'] for d in registros))


def montar(tmp):
    alero = Alero()
    cocina = Cocina()
    recamara = Recamara(INICIO_RECAMARA)
    fotos, lista, mediciones, tiras = [], [], [], []
    inicio = 0
    for n, plano in enumerate(PLANOS):
        cantidad = plano['dibujos']
        ruta = tmp/f'{plano["id"]}.mp4'
        datos = {}
        if n == 1:
            codificar(ruta, CUADRO, cantidad, FPS, lambda i: alero.dibujar(CORTE_CALLE+i))
            datos = alero.medidas()
        elif n == 2:
            datos = rodar(ruta, recamara.dibujar, cantidad,
                          dict(cortina=1., vela_cera=1., lluvia_en_ventana=.9, efecto_llama=1.))
        elif n >= 4:
            primer_dibujo = CORTE_COCINA if n == 5 else 0
            datos = rodar(ruta, lambda i: cocina.dibujar(n-4, primer_dibujo+i), cantidad,
                          dict(taza_1_cuerpo=1., vaso_vidrio=1., efecto_agua=.7, efecto_vapor=.8))
        else:
            copiar_plano(ruta, n, cantidad)
        fotos.extend(extraer(ruta, (plano['muestra'],), 960, 540))
        indices = np.linspace(0, cantidad-1, 8).round().astype(int).tolist()
        tira = tmp/f'{plano["id"]}.png'
        tira_guion(tira, extraer(ruta, indices, 480, 270), indices, FPS)
        tiras.append(tira)
        mediciones.append(dict(id=plano['id'], inicio_dibujo=inicio, dibujos=cantidad,
                               tira_dibujos=indices, **datos))
        inicio += cantidad
        lista.append(f"file '{ruta.name}'")
    if not 20 <= inicio/FPS <= 30:
        raise ValueError('Duración fuera del intervalo acordado.')
    (tmp/'montaje.txt').write_text('\n'.join(lista)+'\n', encoding='ascii')
    salida = tmp/'tarde_de_lluvia.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(tmp/'montaje.txt'),
                    '-c', 'copy', '-movflags', '+faststart', str(salida)], check=True)
    video = ver_video(salida, *CUADRO, 2*FPS, inicio)
    video['duracion_s'] = inicio/FPS
    guion_grafico(tmp/'guion_grafico.png', fotos)
    guardar(tmp/'medidas.json', dict(video=video, planos=mediciones, taza_apoyo_mm=cocina.apoyo,
                                      taza_margen_al_canto_mm=cocina.margen, grifo=cocina.agua_medidas))
    for ruta in (salida, tmp/'guion_grafico.png', tmp/'medidas.json'):
        ruta.replace(AQUI/ruta.name)
    destino = AQUI/'tiras'
    destino.mkdir(exist_ok=True)
    for tira in tiras:
        tira.replace(destino/tira.name)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--previa', action='store_true', help='Dibuja un cuadro por plano y el guion gráfico.')
    args = cli.parse_args()
    cocina.torch.set_num_threads(2)
    if args.previa:
        previo()
        return
    with TemporaryDirectory(dir=AQUI, prefix='.render_') as carpeta:
        montar(Path(carpeta))


if __name__ == '__main__':
    main()
