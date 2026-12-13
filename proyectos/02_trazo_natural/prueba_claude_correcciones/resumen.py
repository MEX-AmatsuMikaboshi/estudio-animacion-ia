"""Encargo 45: tabla del parpadeo antes y después (mismo método que PRUEBA_VUELTA.md) y
revisión de márgenes, a partir de los `datos.json` de cada carpeta.
python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/resumen.py"""
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CAT = AQUI.parent / 'catalogo_casa'
d = json.loads((AQUI / 'entradas_catalogo.json').read_text(encoding='utf8'))
nombres = list(d['objetos']) + [k for k, v in d.get('solo_para_medir', {}).items() if isinstance(v, dict)]
cat = json.loads((CAT / 'objetos.json').read_text(encoding='utf8'))['objetos']
print('| Objeto | Parpadeo medio antes → después | Peor parpadeo antes (cuadro) | Peor después (cuadro) | '
      'Salto de pedazos antes → después | Catálogo (comprobación) | Margen hoja / vuelta |')
print('|---|---|---|---|---|---|---|')
for n in nombres:
    p = AQUI / n / 'datos.json'
    if not p.exists():
        print(f'| {n} | sin datos | | | | | |')
        continue
    x = json.loads(p.read_text(encoding='utf8'))
    a, b = x.get('antes', {}).get('vuelta'), x.get('despues', {}).get('vuelta')
    if not a or not b:
        print(f'| {n} | sin vuelta | | | | | |')
        continue
    original = d.get('solo_para_medir', {}).get(n, {}).get('antes', n)
    c = CAT / cat[original]['cuarto'] / original / 'datos.json'
    ref = ''
    if c.exists():
        v = json.loads(c.read_text(encoding='utf8')).get('vuelta', {})
        igual = abs(v.get('parpadeo_max_pct', -1) - a['parpadeo_max_pct']) < .005
        ref = f"{v.get('parpadeo_max_pct')} % ({'igual' if igual else 'DISTINTO'})"
    m = x['despues'].get('hoja', {}).get('margen_minimo_px', '?')
    print(f"| {x['titulo']} | {a['parpadeo_medio_pct']} → {b['parpadeo_medio_pct']} % | "
          f"{a['parpadeo_max_pct']} % ({a['cuadro_parpadeo_max']}, {a['cuadro_parpadeo_max'] * 5}°) | "
          f"{b['parpadeo_max_pct']} % ({b['cuadro_parpadeo_max']}, {b['cuadro_parpadeo_max'] * 5}°) | "
          f"{a['salto_pedazos_max']} → {b['salto_pedazos_max']} | {ref} | {m} / {b['margen_minimo_px']} px |")
