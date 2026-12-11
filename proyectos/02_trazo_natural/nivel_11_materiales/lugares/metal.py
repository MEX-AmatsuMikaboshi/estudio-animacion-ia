"""Dibuja otra muestra de metal para repetir la lectura a ciegas."""
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

from cama import ESCALA, Entintador, bloque, cocina, plano_fijo
from muestrario import trazo, peso_material
from trazo_tinta_digital import Peso
from PIL import Image, ImageDraw, ImageFont
import numpy as np


def piezas():
    marcas = []
    for i, y in enumerate((178, 185)):
        marcas.extend([trazo(f"junta_pestana_f{i}", [(-151, y, -130.4), (151, y, -130.4)]),
                       trazo(f"junta_pestana_l{i}", [(160.4, y, -123), (160.4, y, 122)])])
    for i, (inicio, fin) in enumerate(((-136, -28), (-123, -15), (-119, -11), (4, 76), (15, 88), (19, 92))):
        y = 31+5*(i%3)+18*(i//3)
        marcas.append(trazo(f"reflejo_metal_f{i}", [(inicio, y, -130.4), (fin, y+85, -130.4)]))
    for i, (z, x) in enumerate(((-77, -112), (-70, -108), (-58, -101))):
        marcas.append(trazo(f"reflejo_metal_t{i}", [(x, 200.4, z), (91+i*7, 200.4, z+118)]))
    for i, z in enumerate((-84, -76, -65)):
        marcas.append(trazo(f"reflejo_metal_l{i}", [(160.4, 34, z), (160.4, 131, z+99)]))
    for x, y in ((-140, 31), (-140, 160), (136, 31), (136, 160)):
        t = np.arange(24)*np.pi/12
        marcas.append(trazo("junta_remache", np.column_stack((x+5.7*np.cos(t), y+5.7*np.sin(t),
                                                              np.full(len(t), -130.4))), True))
        marcas.append(trazo("reflejo_metal_ranura", [(x-2.9, y-2.1, -130.5), (x+2.9, y+2.1, -130.5)]))
    return [bloque("metal", [0, 100, 0], [320, 200, 260], 3.4, ESCALA, marcas)]


def pesos(nombre, linea, tamaño):
    guia = linea.extra['nombre']
    if guia.startswith('reflejo_metal'):
        return Peso(1.30 if guia.endswith(('0', '3')) else .86, True, .13)
    if guia.startswith('junta_pestana'):
        return Peso(1.28, True, .19)
    if guia.startswith('silueta'):
        return Peso(2.47, False, .26)
    return peso_material(nombre, linea, tamaño)


def main():
    cocina.torch.set_num_threads(2)
    vista = plano_fijo([481, 403, -619], [0, 95, 0], 38, (540, 458))
    foto, medidas = Entintador().dibujar(piezas(), vista, True, pesos=pesos)
    if medidas['desacuerdos']:
        raise ValueError(medidas['desacuerdos'])
    foto.thumbnail((480, 407), Image.Resampling.LANCZOS)
    recorte = Image.new('RGB', (480, 404), 'white')
    recorte.paste(foto, (0, -10))
    recorte.save(AQUI/'a_ciegas/muestra_r2.png')
    hoja = Image.new('RGB', (960, 449), 'white')
    with Image.open(AQUI/'a_ciegas/caja_4.png') as antes:
        hoja.paste(antes, (0, 45))
    hoja.paste(recorte, (480, 45))
    letra = ImageFont.truetype('arial.ttf', 24)
    texto = ImageDraw.Draw(hoja)
    texto.text((20, 10), 'Metal de T45', font=letra, fill='black')
    texto.text((500, 10), 'Pestaña y reflejos de la nueva muestra', font=letra, fill='black')
    hoja.save(AQUI/'metal_antes_y_despues.png')


if __name__ == '__main__':
    main()
