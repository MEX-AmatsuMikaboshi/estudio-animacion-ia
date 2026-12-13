"""Encargo 45, revisión: ¿qué pieza o línea pone la tinta de un recuadro de una vista grande?
Usa el mismo encuadre que `generar.py --vista` (1100 px). Quita una cosa a la vez y dice cuánta
tinta del recuadro se va.
python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/quien_dibuja.py servicio 270 38 520 570 560 595 [--despues]"""
import sys
import copy
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path(__file__).resolve().parent))
from generar import cargar_generar_catalogo, entrada, TRAZO


def main():
    import importlib
    import numpy as np
    nombre, g, h = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    x0, y0, x1, y1 = (int(v) for v in sys.argv[4:8])
    lado = 'despues' if '--despues' in sys.argv else 'antes'
    G = cargar_generar_catalogo()
    e = entrada(nombre, lado)
    sys.path.insert(0, str(TRAZO / e['carpeta']))
    modulo = importlib.import_module(e['modulo'])
    obj = getattr(modulo, e['funcion'])(*e.get('args', []))
    pluma = G.PlumaAstra(obj, modulo)
    foco = pluma.preparar([(g, h)], 1100)

    def tinta(o):
        p = copy.copy(pluma)
        p.obj = o
        a = np.asarray(p.dibujar((g, h), 1100, foco)[0], float)[y0:y1, x0:x1]
        return float((255 - a).sum() / 255)

    base = tinta(obj)
    print('tinta en el recuadro:', round(base, 1))
    for k in range(len(obj.formas)):
        o = copy.copy(obj)
        o.formas = obj.formas[:k] + obj.formas[k + 1:]
        o.materiales = obj.materiales[:k] + obj.materiales[k + 1:]
        t = tinta(o)
        if abs(t - base) > .5:
            v = obj.formas[k][0]
            print(f'  pieza {k} ({obj.materiales[k]}, {np.round(v.min(0), 1)} a {np.round(v.max(0), 1)}): {round(t - base, 1)}')
    for k in range(len(obj.lineas)):
        o = copy.copy(obj)
        o.lineas = obj.lineas[:k] + obj.lineas[k + 1:]
        t = tinta(o)
        if abs(t - base) > .5:
            p = obj.lineas[k][0]
            print(f'  línea {k} ({len(p)} puntos, {np.round(p.min(0), 1)} a {np.round(p.max(0), 1)}): {round(t - base, 1)}')


if __name__ == '__main__':
    main()
