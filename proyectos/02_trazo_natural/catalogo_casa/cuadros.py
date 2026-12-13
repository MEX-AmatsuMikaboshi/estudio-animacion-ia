"""Redibuja cuadros sueltos de la vuelta de un objeto, igual que `generar.py`, para mirarlos de cerca.

  python -I -B proyectos/02_trazo_natural/catalogo_casa/cuadros.py librero 15 16 17

Deja `prueba_vuelta/<objeto>_cuadros_<a>-<b>.png` (los cuadros en fila, a 720 px) y una cuarta
imagen con lo que cambia entre el primero y el segundo cuadro: gris lo que está en los dos,
negro lo que aparece y una cruz chica donde algo desaparece. Corre en su propio proceso, con
el código original de la carpeta del objeto (solo se lee).
"""
import sys
import importlib.util
from pathlib import Path

AQUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('generar_catalogo', AQUI / 'generar.py')
G = importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)


def main():
    nombre, numeros = sys.argv[1], [int(x) for x in sys.argv[2:]]
    cpus = G.procesadores_disponibles()
    G.fijar_procesador(cpus[-1])
    import importlib
    import numpy as np
    from PIL import Image, ImageDraw
    e = G.OBJETOS[nombre]
    sys.path.insert(0, str(G.TRAZO / e['carpeta']))
    modulo = importlib.import_module(e['modulo'])
    obj = getattr(modulo, e['funcion'])(*e.get('args', []))
    pluma = G.PlumaClaude34(obj, modulo) if e.get('motor') == 'motor34' else G.PlumaAstra(obj, modulo)
    angulos = [(k * 360 / G.CUADROS, G.ALTURA_VUELTA) for k in range(G.CUADROS)]
    foco = pluma.preparar(angulos, G.LADO_VUELTA)
    L = G.LADO_VUELTA
    imgs = [pluma.dibujar(angulos[k % G.CUADROS], L, foco)[0] for k in numeros]
    tira = Image.new('L', (L * len(imgs), L + 30), 255)
    d = ImageDraw.Draw(tira)
    for i, (k, im) in enumerate(zip(numeros, imgs)):
        tira.paste(im, (i * L, 30))
        d.text((i * L + 10, 8), f'cuadro {k} (giro {k * 360 // G.CUADROS}°)', fill=0)
    salida = AQUI / 'prueba_vuelta' / f'{nombre}_cuadros_{numeros[0]}-{numeros[-1]}.png'
    tira.save(salida)
    if len(imgs) >= 2:
        a = np.asarray(imgs[0]) < 128
        b = np.asarray(imgs[1]) < 128
        dif = np.full(a.shape, 255, np.uint8)
        dif[a & b] = 170
        dif[b & ~a] = 0
        dif[a & ~b] = 225
        Image.fromarray(dif).save(salida.with_name(salida.stem + '_cambio.png'))
    print(salida)


if __name__ == '__main__':
    main()
