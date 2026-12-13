"""Arma `ficha.md` de cada objeto y `pendientes.json`.

Desde la raíz del estudio:
  python -I -B proyectos/02_trazo_natural/catalogo_casa/fichas.py

- El texto de cada ficha está en `fichas_texto.md`: lo escribió Claude mirando la hoja de vistas
  de cada objeto y leyendo el RESULTADO, la REVISION_DIRECTOR y el CRITERIO de su cuarto.
- Lo repetitivo lo pone este programa: encabezado, medidas sacadas del modelo (`datos.json`),
  la medida de la vuelta, los enlaces, el comando y el estado.
"""
import json
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REG = json.loads((AQUI / 'objetos.json').read_text(encoding='utf8'))
OBJ, CUARTOS = REG['objetos'], REG['cuartos']
ETIQUETAS = {'que': 'Qué es', 'armado': 'Cómo está armado', 'reconocible': 'Qué lo hace reconocible',
             'huella': 'Huella de uso y su causa', 'falta': 'Qué le falta según la revisión',
             'giro': 'Lo que se ve al girarlo', 'fuentes': 'Fuentes que ya citaba su cuarto'}
AUTORES = {'Astra': 'Astra (GPT-6.3, por Codex)', 'Claude': 'Claude (Opus 5.5, por CLI)'}


def leer_textos():
    """`fichas_texto.md`: un bloque `## nombre` por objeto y líneas `- clave: texto`."""
    t = (AQUI / 'fichas_texto.md').read_text(encoding='utf8')
    textos, actual = {}, None
    for linea in t.splitlines():
        m = re.match(r'^## (\w+)\s*$', linea)
        if m:
            actual = textos.setdefault(m.group(1), {})
            continue
        m = re.match(r'^- (\w+): (.*)$', linea)
        if m and actual is not None:
            actual[m.group(1)] = m.group(2).strip()
    return textos


def mm(x):
    return f'{x / 10:.1f} cm' if x < 1000 else f'{x / 1000:.2f} m'


def ficha(n, txt):
    e = OBJ[n]
    d = json.loads((AQUI / e['cuarto'] / n / 'datos.json').read_text(encoding='utf8'))
    m = d['medidas_mm']
    r = [f"# {e['titulo']}", '',
         f"**{CUARTOS[e['cuarto']]}** · {AUTORES[e['autor']]}{', con arreglos de Claude' if e.get('autor_original') == 'Astra' else ''}, {'encargos' if ' y ' in e['encargos'] else 'encargo'} {e['encargos']} · "
         f"**Estado: espera el visto bueno del usuario.**", '',
         f"[Hoja de 16 vistas](hoja_vistas.png) · [Vuelta completa](vuelta.mp4) · "
         f"[Vistas originales](../../../{e['vistas_originales']}/) · "
         f"Sale de `{e['carpeta']}/{e['modulo']}.py`, función `{d['construye']}`.", '']
    for k in ('que', 'armado'):
        r.append(f"- **{ETIQUETAS[k]}.** {txt[k]}")
    medidas = (f"- **Medidas** [MEDIDO en el modelo, caja que lo encierra todo]: "
               f"{mm(m['ancho_x'])} de ancho × {mm(m['alto_y'])} de alto × {mm(m['fondo_z'])} de fondo.")
    if txt.get('medidas'):
        medidas += ' ' + txt['medidas']
    r.append(medidas)
    for k in ('reconocible', 'huella', 'falta', 'giro', 'fuentes'):
        r.append(f"- **{ETIQUETAS[k]}.** {txt[k]}")
    v = d.get('vuelta')
    if v:
        r.append(f"- **La vuelta** [MEDIDO]: 72 cuadros a {v['altura']}° de altura. La tinta cambia "
                 f"{v['cambio_medio_pct']} % en promedio entre cuadros seguidos (máximo {v['cambio_max_pct']} %, "
                 f"cuadro {v['cuadro_cambio_max']}). Ver `PRUEBA_VUELTA.md`.")
    r += ['', 'Para repetir el dibujo, desde la raíz del estudio:', '', '```powershell',
          f'python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py {n}', '```', '']
    return '\n'.join(r)


def main():
    textos = leer_textos()
    faltan = [n for n in OBJ if n not in textos]
    pendientes = {}
    for n, txt in textos.items():
        if n not in OBJ:
            raise SystemExit(f'{n} no está en objetos.json')
        sin = [k for k in ETIQUETAS if not txt.get(k)]
        if sin:
            raise SystemExit(f'{n}: falta {sin}')
        (AQUI / OBJ[n]['cuarto'] / n / 'ficha.md').write_text(ficha(n, txt), encoding='utf8')
        if txt.get('roto'):
            pendientes[n] = txt['roto']
    (AQUI / 'pendientes.json').write_text(json.dumps(pendientes, ensure_ascii=False, indent=1), encoding='utf8')
    print(len(textos), 'fichas;', len(pendientes), 'con pendientes; sin texto todavía:', faltan)


if __name__ == '__main__':
    main()
