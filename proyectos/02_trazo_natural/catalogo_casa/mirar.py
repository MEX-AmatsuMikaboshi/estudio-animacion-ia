"""Junta en una imagen algunas celdas de las hojas, a tamaño completo, para revisarlas de cerca.

  python -I -B proyectos/02_trazo_natural/catalogo_casa/mirar.py salida.png ropero:90:12 comoda:180:12

Cada pedido es objeto:giro:altura. La imagen queda en `revision/`.
"""
import sys
import json
from pathlib import Path
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
OBJ = json.loads((AQUI / 'objetos.json').read_text(encoding='utf8'))['objetos']
GIROS = [0, 45, 90, 135, 180, 225, 270, 315]
ALTURAS = [12, 38]
CELDA, IZQ, ARRIBA = 640, 150, 190


def celda(n, g, h):
    with Image.open(AQUI / OBJ[n]['cuarto'] / n / 'hoja_vistas.png') as im:
        x = IZQ + GIROS.index(g) * CELDA
        y = ARRIBA + ALTURAS.index(h) * CELDA
        return im.convert('L').crop((x, y, x + CELDA, y + CELDA))


def main():
    salida, pedidos = sys.argv[1], sys.argv[2:]
    cols = min(4, len(pedidos))
    filas = (len(pedidos) + cols - 1) // cols
    hoja = Image.new('L', (cols * CELDA, filas * (CELDA + 30)), 255)
    d = ImageDraw.Draw(hoja)
    for k, p in enumerate(pedidos):
        n, g, h = p.split(':')
        f, c = divmod(k, cols)
        hoja.paste(celda(n, int(g), int(h)), (c * CELDA, f * (CELDA + 30) + 30))
        d.text((c * CELDA + 10, f * (CELDA + 30) + 8), f'{n} giro {g} altura {h}', fill=0)
    (AQUI / 'revision').mkdir(exist_ok=True)
    hoja.save(AQUI / 'revision' / salida)
    print(AQUI / 'revision' / salida)


if __name__ == '__main__':
    main()
