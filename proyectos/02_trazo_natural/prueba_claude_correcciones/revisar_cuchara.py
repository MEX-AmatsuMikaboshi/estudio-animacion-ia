"""Encargo 45, revisión: ¿la cucharita del servicio de Astra atraviesa la pared de la taza?
Mide, para cada punto de la cucharita, a qué distancia del eje de la taza queda y la compara
con el radio de adentro y de afuera de la taza a esa altura.
python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/revisar_cuchara.py"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path(__file__).resolve().parent))
import base45
base45.preparar('prueba_astra_comedor/tinta.py', 'prueba_astra_comedor')
import numpy as np
S = base45.original('prueba_astra_comedor', 'servicio')
o = S.modelo()
# La taza es la segunda pieza agregada; la cuchara, las últimas. Se identifican por forma.
afuera = [(0, 25), (5, 27), (11, 34), (24, 40), (54, 45), (73, 47), (76, 45)]
adentro = [(75, 42), (52, 41), (24, 36), (12, 25), (11, 2)]
ya, ra = np.array(afuera).T
yi, ri = np.array(adentro[::-1]).T
centro = np.array([3, 8.6, -2])
for k, (v, f, w) in enumerate(o.formas):
    print(k, o.materiales[k], v.shape, np.round(v.min(0), 1), np.round(v.max(0), 1))
cuchara = [k for k, m in enumerate(o.materiales) if m == 'metal']
for k in cuchara:
    v = o.formas[k][0]
    y = v[:, 1] - centro[1]
    r = np.hypot(v[:, 0] - centro[0], v[:, 2] - centro[2])
    rin = np.interp(y, yi, ri)
    rout = np.interp(y, ya, ra)
    dentro = (r > rin) & (r < rout) & (y > 11) & (y < 76)
    print('pieza', k, 'puntos dentro de la pared de la taza:', int(dentro.sum()), 'de', len(v))
    if dentro.any():
        print('   alturas', np.round(np.percentile(y[dentro], [0, 50, 100]), 1),
              'radio', np.round(np.percentile(r[dentro], [0, 100]), 1))
