"""Comedor de Astra (encargo 41) con cortinas nuevas. Solo procesador.

Desde la raíz del estudio:
    python -I -B proyectos/02_trazo_natural/prueba_comedor_cortinas/generar.py
La primera vez guarda aquí; si ya hay imágenes, guarda en repeticion_FECHA y compara.
"""
import os
import sys
from datetime import datetime
from pathlib import Path
AQUI = Path(__file__).resolve().parent
ASTRA = AQUI.parent/'prueba_astra_comedor'
sys.dont_write_bytecode = True
sys.path[:0] = [str(AQUI), str(ASTRA)]
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
for k in ('OMP', 'MKL', 'OPENBLAS', 'NUMBA'):
    os.environ[k+'_NUM_THREADS'] = '1'
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import casa
import cortinas
import cuarto
import escena
from tinta import giro

def ojo(c):
    a, b = c['ang']
    k, n = np.cos(np.radians(b)), np.sin(np.radians(b))
    return np.array(c['centro'])-c['dist']*(giro(a)@np.array([[1., 0, 0], [0, -k, -n], [0, -n, k]]))[:, 2]

def tomas(modo, muebles):
    casa.cortina = lambda s: cortinas.cortina(s, modo)
    for s in (-1, 1):
        medida = cortinas.pano(s, modo)[2]
        assert abs(medida-1270).max() < 13, 'La tela cambia de ancho'
    for i, c in enumerate(escena.CAMARAS):
        cortinas.OJO = ojo(c)-[cuarto.VENTANA, 0, 0]
        im, info = escena.toma(escena.montar(muebles), i)
        assert np.allclose(info['ojo_mm'], ojo(c), atol=.02)
        a = np.array(im).astype(int)
        b = np.array(Image.open(ASTRA/f'comedor_{i+1}.png')).astype(int)
        y, x = np.nonzero(a != b)
        assert x.max() < 880 and y.max() < 400, 'Cambió algo fuera de la ventana'
        yield im

def lamina(ims):
    f = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 34)
    h = Image.new('L', (2220, 1240), 255)
    d = ImageDraw.Draw(h)
    viejas = [Image.open(ASTRA/f'comedor_{i}.png') for i in (1, 2)]
    for k, (t, par) in enumerate([('Antes', viejas), ('A. Rectas', ims['rectas']), ('B. Amarradas', ims['amarradas'])]):
        d.text((20+740*k, 12), t, font=f, fill=0)
        for j, (im, c) in enumerate(zip(par, [(140, 0, 760, 420), (360, 0, 900, 366)])):
            r = im.crop(c)
            r = r.resize((700, int(r.height*700/r.width)), Image.LANCZOS)
            h.paste(r, (20+740*k, 80+j*(r.height+60) if j == 0 else 640))
    return h

def main():
    ya = (AQUI/'lamina_cortinas.png').exists()
    d = AQUI/('repeticion_'+datetime.now().strftime('%Y%m%d_%H%M%S')) if ya else AQUI
    d.mkdir(exist_ok=True)
    muebles = escena.muebles()
    ims = {m: list(tomas(m, muebles)) for m in ('rectas', 'amarradas')}
    for m, par in ims.items():
        for i, im in enumerate(par, 1):
            im.save(d/f'comedor_{i}_{m}.png')
    lamina(ims).save(d/'lamina_cortinas.png')
    print('Guardado en', d)
    if ya:
        mal = [p.name for p in d.glob('*.png') if p.read_bytes() != (AQUI/p.name).read_bytes()]
        print('FALLIDA '+str(mal) if mal else 'APROBADA. Las 5 imágenes salen idénticas.')

if __name__ == '__main__':
    main()
