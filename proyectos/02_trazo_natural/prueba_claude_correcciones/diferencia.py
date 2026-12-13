"""Encargo 45, ayuda de revisión: qué tinta aparece o se va en un cuadro de la vuelta.
Dibuja los cuadros k-1, k y k+1 (720 px, 20° arriba, misma escala que la vuelta) y guarda en
revision/ una imagen: gris = cuadro k; rojo = tinta que solo está en k; azul = tinta que está en
los vecinos y no en k.
python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/diferencia.py mochila 51 [--antes]"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path(__file__).resolve().parent))
from generar import cargar_generar_catalogo, entrada, TRAZO, AQUI


def main():
    import importlib
    import numpy as np
    from PIL import Image
    nombre, k = sys.argv[1], int(sys.argv[2])
    lado = 'antes' if '--antes' in sys.argv else 'despues'
    G = cargar_generar_catalogo()
    e = entrada(nombre, lado)
    sys.path.insert(0, str(TRAZO / e['carpeta']))
    modulo = importlib.import_module(e['modulo'])
    obj = getattr(modulo, e['funcion'])(*e.get('args', []))
    pluma = G.PlumaAstra(obj, modulo)
    angulos = [(i * 360 / G.CUADROS, G.ALTURA_VUELTA) for i in range(G.CUADROS)]
    foco = pluma.preparar(angulos, G.LADO_VUELTA)
    f = [np.asarray(pluma.dibujar(angulos[(k + d) % 72], G.LADO_VUELTA, foco)[0], float) for d in (-1, 0, 1)]
    t = [(255 - a) / 255 for a in f]
    vec = (t[0] + t[2]) / 2
    rgb = np.stack([f[1]] * 3, -1)
    solo = np.clip(t[1] - vec, 0, 1)
    falta = np.clip(vec - t[1], 0, 1)
    rgb[..., 1] -= 255 * np.maximum(solo, falta)
    rgb[..., 2] -= 255 * solo
    rgb[..., 0] -= 255 * falta
    (AQUI / 'revision').mkdir(exist_ok=True)
    ruta = AQUI / 'revision' / f'dif_{nombre}_{lado}_{k}.png'
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(ruta)
    print(ruta, 'tinta solo en k:', round(solo.sum()), 'falta en k:', round(falta.sum()))


if __name__ == '__main__':
    main()
