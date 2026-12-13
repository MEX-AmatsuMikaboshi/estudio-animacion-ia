"""Encargo 45, revisión: ¿qué línea o qué pieza deja pedacitos sueltos en una vista?
Dibuja el modelo como en la hoja (640 px, misma escala) y luego quita una cosa a la vez; reporta
cuáles hacen desaparecer manchitas sueltas (componentes de tinta de menos de 40 px).
python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/buscar_sueltos.py servicio 270 38 [--despues]"""
import sys
import copy
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path(__file__).resolve().parent))
from generar import cargar_generar_catalogo, entrada, TRAZO


def main():
    import importlib
    import numpy as np
    from scipy import ndimage
    nombre, g, h = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    lado = 'despues' if '--despues' in sys.argv else 'antes'
    G = cargar_generar_catalogo()
    e = entrada(nombre, lado)
    sys.path.insert(0, str(TRAZO / e['carpeta']))
    modulo = importlib.import_module(e['modulo'])
    obj = getattr(modulo, e['funcion'])(*e.get('args', []))
    pluma = G.PlumaAstra(obj, modulo)
    foco = pluma.preparar([(a, b) for b in G.ALTURAS for a in G.GIROS], G.CELDA)

    def sueltos(o):
        p = copy.copy(pluma)
        p.obj = o
        im = np.asarray(p.dibujar((g, h), G.CELDA, foco)[0]) < 128
        lab, n = ndimage.label(im, structure=np.ones((3, 3)))
        tam = np.bincount(lab.ravel())[1:]
        chicos = [(int(t), tuple(int(v) for v in ndimage.center_of_mass(im, lab, i + 1))) for i, t in enumerate(tam) if t < 40]
        return chicos

    if '--solo-linea' in sys.argv:
        k = int(sys.argv[sys.argv.index('--solo-linea') + 1])
        o = copy.copy(obj)
        o.lineas = [obj.lineas[k]]
        p = copy.copy(pluma)
        p.obj = o
        ruta = Path(__file__).resolve().parent / 'revision' / f'linea_{nombre}_{k}_{int(g)}_{int(h)}.png'
        p.dibujar((g, h), G.CELDA, foco)[0].save(ruta)
        print(ruta, obj.lineas[k][0][:3], obj.lineas[k][3])
        return
    base = sueltos(obj)
    print('manchitas sueltas (px, centro fila/columna):', base)
    from PIL import Image, ImageDraw
    im = pluma.dibujar((g, h), G.CELDA, foco)[0].convert('RGB')
    d = ImageDraw.Draw(im)
    for t, (f, c) in base:
        if t >= 8:
            d.ellipse((c - 9, f - 9, c + 9, f + 9), outline=(255, 0, 0), width=2)
    (Path(__file__).resolve().parent / 'revision').mkdir(exist_ok=True)
    im.save(Path(__file__).resolve().parent / 'revision' / f'sueltos_{nombre}_{lado}_{int(g)}_{int(h)}.png')
    if '--solo-marcar' in sys.argv:
        return
    for k in range(len(obj.lineas)):
        o = copy.copy(obj)
        o.lineas = obj.lineas[:k] + obj.lineas[k + 1:]
        s = sueltos(o)
        if len(s) < len(base):
            p = obj.lineas[k][0]
            print(f'  sin la línea {k} ({len(p)} puntos, de {np.round(p[0], 1)} a {np.round(p[-1], 1)}, grosor {obj.lineas[k][1]}):', s)
    for k in range(len(obj.formas)):
        o = copy.copy(obj)
        o.formas = obj.formas[:k] + obj.formas[k + 1:]
        o.materiales = obj.materiales[:k] + obj.materiales[k + 1:]
        s = sueltos(o)
        if len(s) < len(base):
            v = obj.formas[k][0]
            print(f'  sin la pieza {k} ({obj.materiales[k]}, de {np.round(v.min(0), 1)} a {np.round(v.max(0), 1)}):', s)


if __name__ == '__main__':
    main()
