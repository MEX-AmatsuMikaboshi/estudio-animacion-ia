"""Resume la medida de la vuelta de todos los objetos (para PRUEBA_VUELTA.md).

  python -I -B proyectos/02_trazo_natural/catalogo_casa/prueba_vuelta.py [obj1 obj2 ...]

La medida la toma `generar.py` al dibujar cada cuadro (`datos.json`, apartado `vuelta`):
- tinta: cuánta tinta tiene el cuadro (suma de lo oscuro de cada píxel).
- cambio: cuánto cambia la tinta de un cuadro al siguiente, en % de la tinta media del objeto.
- parpadeo: cuánto se aparta un cuadro del promedio de sus dos vecinos. Un giro parejo da casi 0;
  una línea que aparece o se borra en un solo cuadro da un pico.
- pedazos: cuántos trazos sueltos hay en el cuadro. Si salta de un cuadro a otro, alguna línea se
  partió o se juntó.
Escribe `prueba_vuelta/medidas.md` y, si se dan nombres, `prueba_vuelta/lamina_cinco.png` con los
tres cuadros seguidos alrededor del peor parpadeo de cada uno.
"""
import sys
import json
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
OBJ = json.loads((AQUI / 'objetos.json').read_text(encoding='utf8'))['objetos']


def medir(n):
    e = OBJ[n]
    d = json.loads((AQUI / e['cuarto'] / n / 'datos.json').read_text(encoding='utf8'))
    v = d['vuelta']
    t = np.array([c['tinta'] for c in v['por_cuadro']])
    p = np.array([c['pedazos'] for c in v['por_cuadro']], float)
    m = t.mean()
    parp = np.abs(t - (np.roll(t, 1) + np.roll(t, -1)) / 2) / m * 100
    pp = np.abs(p - (np.roll(p, 1) + np.roll(p, -1)) / 2)
    salto = np.abs(np.diff(np.r_[p, p[0]]))
    return dict(nombre=n, titulo=e['titulo'], autor=e['autor'],
                cambio_medio=float(np.abs(np.diff(np.r_[t, t[0]])).mean() / m * 100),
                cambio_max=float(np.abs(np.diff(np.r_[t, t[0]])).max() / m * 100),
                parpadeo_medio=float(parp.mean()), parpadeo_max=float(parp.max()),
                cuadro_parpadeo=int(parp.argmax()),
                pedazos_medio=float(p.mean()), pedazos_salto_max=int(salto.max()),
                cuadro_salto=int(salto.argmax()), pedazos_parpadeo_max=float(pp.max()),
                cuadros_con_parpadeo_mayor_1pct=int((parp > 1).sum()),
                margen=v['margen_minimo_px'])


def main():
    filas = [medir(n) for n in OBJ if (AQUI / OBJ[n]['cuarto'] / n / 'datos.json').exists()
             and 'vuelta' in json.loads((AQUI / OBJ[n]['cuarto'] / n / 'datos.json').read_text(encoding='utf8'))]
    filas.sort(key=lambda f: -f['parpadeo_max'])
    r = ['# Medidas de la vuelta (salen de `prueba_vuelta.py`)', '',
         'Ordenado del peor al mejor parpadeo. Porcentajes de la tinta media de cada objeto. 72 cuadros, 5° entre cuadros.', '',
         '| Objeto | Autor | Cambio medio % | Cambio máx. % | Parpadeo medio % | Parpadeo máx. % (cuadro) | Cuadros con parpadeo > 1 % | Pedazos (media) | Salto máx. de pedazos (cuadro) | Margen mín. px |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for f in filas:
        r.append(f"| {f['titulo']} (`{f['nombre']}`) | {f['autor']} | {f['cambio_medio']:.2f} | {f['cambio_max']:.2f} | "
                 f"{f['parpadeo_medio']:.2f} | {f['parpadeo_max']:.2f} ({f['cuadro_parpadeo']}) | "
                 f"{f['cuadros_con_parpadeo_mayor_1pct']} | {f['pedazos_medio']:.0f} | "
                 f"{f['pedazos_salto_max']} ({f['cuadro_salto']}) | {f['margen']} |")
    (AQUI / 'prueba_vuelta').mkdir(exist_ok=True)
    (AQUI / 'prueba_vuelta' / 'medidas.md').write_text('\n'.join(r) + '\n', encoding='utf8')
    (AQUI / 'prueba_vuelta' / 'medidas.json').write_text(json.dumps(filas, ensure_ascii=False, indent=1), encoding='utf8')
    print('\n'.join(r[4:]))
    elegidos = sys.argv[1:]
    if elegidos:
        from PIL import Image, ImageDraw
        tiras = []
        for n in elegidos:
            with Image.open(AQUI / 'prueba_vuelta' / f'{n}_peor.png') as im:
                tiras.append((n, im.convert('L').resize((im.width // 2, im.height // 2), Image.Resampling.LANCZOS)))
        W = max(t.width for _, t in tiras)
        H = sum(t.height + 40 for _, t in tiras)
        hoja = Image.new('L', (W, H), 255)
        d = ImageDraw.Draw(hoja)
        y = 0
        info = {f['nombre']: f for f in filas}
        for n, t in tiras:
            c = info[n]['cuadro_parpadeo']
            d.text((10, y + 12), f"{OBJ[n]['titulo']}: cuadros {c - 1}, {c} y {c + 1} "
                                 f"(parpadeo {info[n]['parpadeo_max']:.2f} % en el de en medio)", fill=0)
            hoja.paste(t, (0, y + 40))
            y += t.height + 40
        hoja.save(AQUI / 'prueba_vuelta' / 'lamina_cinco.png')
        print('lamina_cinco.png', hoja.size)


if __name__ == '__main__':
    main()
