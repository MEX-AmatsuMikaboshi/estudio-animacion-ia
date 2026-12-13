"""Encargo 45, ayuda de revisión: tinta y pedazos por cuadro, antes y después.
python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/ver_tinta.py mochila 44 58"""
import sys
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
n = sys.argv[1]
a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 72)
d = {l: json.loads((AQUI / n / f'datos_{l}.json').read_text(encoding='utf8'))['vuelta'] for l in ('antes', 'despues')}
for l in d:
    pc = d[l]['por_cuadro']
    t = [c['tinta'] for c in pc]
    m = sum(t) / len(t)
    print(l, 'media', round(m), 'parpadeo max', d[l]['parpadeo_max_pct'], 'en', d[l]['cuadro_parpadeo_max'])
    for k in range(a, b):
        par = abs(t[k % 72] - (t[(k - 1) % 72] + t[(k + 1) % 72]) / 2) / m * 100
        print(f'  {k:3d} {k*5:4d}° tinta {t[k % 72]:9.0f} parpadeo {par:5.2f} pedazos {pc[k % 72]["pedazos"]}')
