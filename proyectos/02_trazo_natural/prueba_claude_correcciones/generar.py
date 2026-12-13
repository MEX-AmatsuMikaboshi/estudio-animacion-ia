"""Encargo 45: dibuja cada objeto corregido junto a su original, con las mismas medidas.

Desde la raíz del estudio, en PowerShell:

  python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/generar.py mochila
  python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/generar.py --todos
  python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/generar.py --lamina
  python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/generar.py --repetir mochila cama_individual
  python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/generar.py --rapido mochila
  python -I -B proyectos/02_trazo_natural/prueba_claude_correcciones/generar.py --vista mochila 90 12

Qué hace:
- "Antes" es el objeto tal como lo carga el catálogo (`catalogo_casa/objetos.json`); "después" es
  la entrada de `entradas_catalogo.json` (misma función, otra carpeta y otro módulo).
- Cada lado se dibuja en su propio proceso, con la misma pluma (`PlumaAstra`) y las mismas
  medidas que `catalogo_casa/generar.py`, que se importa sin cambiarlo.
- Deja en `<objeto>/`: `hoja_vistas.png` (16 vistas), `vuelta.mp4` (72 cuadros de 720 px),
  `antes_despues.png` (tres ángulos), `peor.png` (los tres cuadros del peor parpadeo) y
  `datos.json` (parpadeo antes y después, medido igual que en `PRUEBA_VUELTA.md`).
- `--repetir` dibuja otra vez en `repeticion/` y compara byte por byte.
- Solo procesador: CUDA apagado, un hilo por proceso, a lo más 2 procesos fijados a los dos
  últimos procesadores lógicos. No escribe fuera de esta carpeta.
"""
import os
import sys

os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
for _n in ('OMP', 'MKL', 'OPENBLAS', 'NUMEXPR', 'NUMBA', 'BLIS'):
    os.environ[_n + '_NUM_THREADS'] = '1'
sys.dont_write_bytecode = True

import json
import time
import hashlib
import argparse
import subprocess
import importlib.util
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TRAZO = AQUI.parent
CATALOGO = TRAZO / 'catalogo_casa'
RAIZ = TRAZO.parent.parent

# Ángulos (giro, altura) donde se ve cada falla; son los mismos en el antes y el después.
COMPARAR = {
    'mochila': [(0, 12), (90, 12), (255, 20)],
    'cama_individual': [(45, 12), (90, 38), (135, 12)],
    'trompo': [(0, 12), (45, 38), (270, 12)],
    'balon': [(0, 12), (45, 38), (180, 12)],
    'camioneta': [(0, 12), (45, 38), (270, 12)],
    'comoda': [(0, 12), (180, 12), (135, 38)],
    'lavabo': [(0, 12), (180, 12), (270, 12)],
    'lavabo_r24': [(0, 12), (265, 20), (315, 12)],
    'regadera': [(0, 12), (180, 12), (135, 38)],
    'tendedero': [(0, 12), (180, 12), (225, 38)],
    'servicio': [(270, 38), (38, 38), (0, 12)],
    'manguera': [(0, 12), (180, 12), (90, 38)],
    'plancha_burro': [(0, 12), (45, 38), (315, 12)],
    'alacena': [(0, 12), (85, 20), (315, 12)],
    'librero': [(0, 12), (80, 20), (315, 12)],
    'ropero': [(0, 12), (95, 20), (315, 12)],
}


def cargar_generar_catalogo():
    spec = importlib.util.spec_from_file_location('gen_catalogo', CATALOGO / 'generar.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def entradas():
    d = json.loads((AQUI / 'entradas_catalogo.json').read_text(encoding='utf8'))
    todo = {**d['objetos'], **d.get('solo_para_medir', {})}
    return {k: v for k, v in todo.items() if isinstance(v, dict)}


def entrada(nombre, lado):
    if lado == 'antes':
        nombre = entradas().get(nombre, {}).get('antes', nombre)
        return json.loads((CATALOGO / 'objetos.json').read_text(encoding='utf8'))['objetos'][nombre]
    return entradas()[nombre]


# ----------------------------------------------------------------- trabajo de un lado

def trabajar(nombre, lado, cpu, destino, modo):
    G = cargar_generar_catalogo()
    if cpu is not None:
        G.fijar_procesador(cpu)
    import importlib
    import numpy as np
    from PIL import Image
    e = entrada(nombre, lado)
    sys.path.insert(0, str(TRAZO / e['carpeta']))
    t0 = time.time()
    modulo = importlib.import_module(e['modulo'])
    obj = getattr(modulo, e['funcion'])(*e.get('args', []))
    pluma = G.PlumaAstra(obj, modulo)
    sale = Path(destino) / nombre
    (sale / 'vistas').mkdir(parents=True, exist_ok=True)
    datos = dict(lado=lado, carpeta=e['carpeta'], construye=f"{e['modulo']}.{e['funcion']}",
                 firma_modelo=pluma.firma(), segundos_modelo=round(time.time() - t0, 1))
    hoja_ang = [(g, h) for h in G.ALTURAS for g in G.GIROS]
    comp = COMPARAR.get(nombre, [(0, 12), (90, 12), (180, 12)])
    foco = pluma.preparar(hoja_ang + comp, G.CELDA)
    for k, a in enumerate(comp):
        im, _ = pluma.dibujar(a, G.CELDA, foco)
        im.save(sale / 'vistas' / f'{lado}_{k}.png', optimize=True)
    print(nombre, lado, 'comparación lista', flush=True)
    if modo == 'rapido':
        (sale / f'datos_{lado}.json').write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding='utf8')
        return
    if lado == 'despues':
        vistas = {}
        foco_h = pluma.preparar(hoja_ang, G.CELDA)
        for i, h in enumerate(G.ALTURAS):
            for j, g in enumerate(G.GIROS):
                vistas[(i, j)], _ = pluma.dibujar((g, h), G.CELDA, foco_h)
        hoja(G, nombre, e, vistas).save(sale / 'hoja_vistas.png', optimize=True)
        datos['hoja'] = dict(foco_px=round(foco_h, 3), margen_minimo_px=min(G.margen_minimo(v) for v in vistas.values()))
        print(nombre, lado, 'hoja lista', flush=True)
    angulos = [(k * 360 / G.CUADROS, G.ALTURA_VUELTA) for k in range(G.CUADROS)]
    foco_v = pluma.preparar(angulos, G.LADO_VUELTA)
    cuadros, medidas = [], []
    for a in angulos:
        im, _ = pluma.dibujar(a, G.LADO_VUELTA, foco_v)
        cuadros.append(im)
        medidas.append(G.medir_cuadro(im))
    tinta = np.array([m['tinta'] for m in medidas])
    media = float(tinta.mean())
    cambio = np.abs(np.diff(np.r_[tinta, tinta[0]])) / media
    parpadeo = np.abs(tinta - (np.roll(tinta, 1) + np.roll(tinta, -1)) / 2) / media
    pedazos = np.array([m['pedazos'] for m in medidas])
    salto = np.abs(np.diff(np.r_[pedazos, pedazos[0]]))
    peor = int(parpadeo.argmax())
    datos['vuelta'] = dict(cuadros=G.CUADROS, lado_px=G.LADO_VUELTA, altura=G.ALTURA_VUELTA,
                           tinta_media=round(media, 1),
                           parpadeo_medio_pct=round(float(parpadeo.mean()) * 100, 2),
                           parpadeo_max_pct=round(float(parpadeo.max()) * 100, 2),
                           cuadro_parpadeo_max=peor,
                           cambio_max_pct=round(float(cambio.max()) * 100, 2),
                           salto_pedazos_max=int(salto.max()), cuadro_salto_pedazos=int(salto.argmax()),
                           margen_minimo_px=min(G.margen_minimo(c) for c in cuadros),
                           por_cuadro=medidas)
    tira = Image.new('L', (G.LADO_VUELTA * 3, G.LADO_VUELTA), 255)
    for k, idx in enumerate((peor - 1, peor, peor + 1)):
        tira.paste(cuadros[idx % G.CUADROS], (k * G.LADO_VUELTA, 0))
    tira.save(sale / 'vistas' / f'{lado}_peor.png', optimize=True)
    if lado == 'despues':
        G.vuelta_mp4(cuadros, sale / 'vuelta.mp4')
    (sale / f'datos_{lado}.json').write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding='utf8')
    print(nombre, lado, 'TERMINADO', round(time.time() - t0, 1), 's', flush=True)


def hoja(G, nombre, e, vistas):
    from PIL import Image, ImageDraw
    izq, arriba, pie = 150, 190, 40
    W = izq + G.CELDA * len(G.GIROS) + 30
    H = arriba + G.CELDA * len(G.ALTURAS) + pie
    img = Image.new('L', (W, H), 255)
    d = ImageDraw.Draw(img)
    d.text((izq, 24), f"{e['titulo']} (corregido)", font=G.fuente(54, True), fill=0)
    d.text((izq, 96), f"Claude, encargo 45, sobre el original de {e['autor_original']} · "
                      f"8 giros x 2 alturas, misma escala en los 16 dibujos", font=G.fuente(30), fill=60)
    for j, g in enumerate(G.GIROS):
        x = izq + j * G.CELDA + G.CELDA // 2
        rot = {0: ' (frente)', 180: ' (atrás)'}.get(g, '')
        d.text((x, arriba - 26), f"giro {g}°{rot}", font=G.fuente(28), fill=0, anchor='mm')
    for i, h in enumerate(G.ALTURAS):
        y = arriba + i * G.CELDA + G.CELDA // 2
        d.text((izq // 2 + 5, y), f"{h}°", font=G.fuente(40, True), fill=0, anchor='mm')
        d.text((izq // 2 + 5, y + 44), "arriba", font=G.fuente(24), fill=60, anchor='mm')
    for (i, j), im in vistas.items():
        img.paste(im, (izq + j * G.CELDA, arriba + i * G.CELDA))
    for j in range(1, len(G.GIROS)):
        x = izq + j * G.CELDA
        d.line((x, arriba, x, arriba + G.CELDA * len(G.ALTURAS)), fill=225, width=1)
    d.line((izq, arriba + G.CELDA, izq + G.CELDA * len(G.GIROS), arriba + G.CELDA), fill=225, width=1)
    return img


# ----------------------------------------------------------------- antes y después

def antes_despues(nombre, destino):
    G = cargar_generar_catalogo()
    from PIL import Image, ImageDraw
    sale = Path(destino) / nombre
    e = entradas()[nombre]
    comp = COMPARAR.get(nombre, [(0, 12), (90, 12), (180, 12)])
    C = G.CELDA
    izq, arriba = 170, 150
    img = Image.new('L', (izq + 3 * C + 20, arriba + 2 * C + 30), 255)
    d = ImageDraw.Draw(img)
    d.text((20, 20), f"{e['titulo']}: antes y después", font=G.fuente(46, True), fill=0)
    d.text((20, 80), e['corrige'], font=G.fuente(24), fill=60)
    for k, (g, h) in enumerate(comp):
        d.text((izq + k * C + C // 2, arriba - 18), f'giro {g}°, {h}° arriba', font=G.fuente(26), fill=0, anchor='mm')
    for i, lado in enumerate(('antes', 'despues')):
        y = arriba + i * C
        d.text((izq // 2, y + C // 2), 'antes' if i == 0 else 'después', font=G.fuente(34, True), fill=0, anchor='mm')
        for k in range(len(comp)):
            p = sale / 'vistas' / f'{lado}_{k}.png'
            if p.exists():
                with Image.open(p) as m:
                    img.paste(m.convert('L'), (izq + k * C, y))
    for k in range(1, 3):
        d.line((izq + k * C, arriba, izq + k * C, arriba + 2 * C), fill=225)
    d.line((izq, arriba + C, izq + 3 * C, arriba + C), fill=170, width=2)
    img.save(sale / 'antes_despues.png', optimize=True)
    # Datos juntos.
    datos = dict(nombre=nombre, titulo=e['titulo'], corrige=e['corrige'], angulos_comparados=comp)
    for lado in ('antes', 'despues'):
        p = sale / f'datos_{lado}.json'
        if p.exists():
            datos[lado] = json.loads(p.read_text(encoding='utf8'))
            if 'vuelta' in datos[lado]:
                datos[lado]['vuelta'].pop('por_cuadro', None)
    (sale / 'datos.json').write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding='utf8')
    if (sale / 'vistas' / 'despues_peor.png').exists():
        with Image.open(sale / 'vistas' / 'despues_peor.png') as m:
            m.save(sale / 'peor.png', optimize=True)


def lamina(destino):
    G = cargar_generar_catalogo()
    from PIL import Image, ImageDraw
    objetos = json.loads((AQUI / 'entradas_catalogo.json').read_text(encoding='utf8'))['objetos']
    nombres = [n for n in objetos if (Path(destino) / n / 'antes_despues.png').exists()]
    ancho = 1500
    filas = []
    for n in nombres:
        with Image.open(Path(destino) / n / 'antes_despues.png') as m:
            m = m.convert('L')
            m = m.resize((ancho, round(m.height * ancho / m.width)), Image.Resampling.LANCZOS)
            filas.append(m)
    col = 2
    alto_f = [max(f.height for f in filas[i:i + col]) for i in range(0, len(filas), col)]
    img = Image.new('L', (40 + col * (ancho + 30), 140 + sum(alto_f) + 30 * len(alto_f)), 255)
    d = ImageDraw.Draw(img)
    d.text((30, 30), f'Encargo 45: {len(filas)} objetos corregidos, antes (arriba) y después (abajo)',
           font=G.fuente(56, True), fill=0)
    y = 130
    for r, h in enumerate(alto_f):
        for c in range(col):
            k = r * col + c
            if k < len(filas):
                img.paste(filas[k], (30 + c * (ancho + 30), y))
        y += h + 30
    img.save(Path(destino) / 'lamina_antes_despues.png', optimize=True)
    print('lamina_antes_despues.png', img.size)


def vista(nombre, g, h, lado, lado_px=1100):
    """Una vista grande para revisar de cerca (en revision/)."""
    G = cargar_generar_catalogo()
    import importlib
    e = entrada(nombre, lado)
    sys.path.insert(0, str(TRAZO / e['carpeta']))
    modulo = importlib.import_module(e['modulo'])
    obj = getattr(modulo, e['funcion'])(*e.get('args', []))
    pluma = G.PlumaAstra(obj, modulo)
    foco = pluma.preparar([(g, h)], lado_px)
    im, _ = pluma.dibujar((g, h), lado_px, foco)
    (AQUI / 'revision').mkdir(exist_ok=True)
    ruta = AQUI / 'revision' / f'{nombre}_{lado}_{int(g)}_{int(h)}.png'
    im.save(ruta)
    print(ruta)


# ----------------------------------------------------------------- ejecución

def lanzar(tareas, destino, modo):
    G = cargar_generar_catalogo()
    cpus = G.procesadores_disponibles()[-2:]
    (AQUI / 'registros').mkdir(exist_ok=True)
    libres, activos, pendientes, fallas = list(cpus), [], list(tareas), []
    t0 = time.time()
    while pendientes or activos:
        while pendientes and libres:
            n, lado = pendientes.pop(0)
            cpu = libres.pop(0)
            cmd = [sys.executable, '-I', '-B', '-X', 'utf8', str(Path(__file__)), '--trabajador', n,
                   '--lado', lado, '--cpu', str(cpu), '--destino', str(destino), '--modo', modo]
            log = open(AQUI / 'registros' / f'{n}_{lado}.txt', 'w', encoding='utf8')
            p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=str(RAIZ))
            activos.append((p, n, lado, cpu, log, time.time()))
        time.sleep(0.5)
        for item in list(activos):
            p, n, lado, cpu, log, ti = item
            if p.poll() is not None:
                log.close()
                activos.remove(item)
                libres.append(cpu)
                if p.returncode:
                    fallas.append(f'{n}/{lado}')
                print(f'[{time.time() - t0:6.0f} s] {n} {lado}: '
                      f'{"bien" if p.returncode == 0 else "FALLÓ"} en {time.time() - ti:.0f} s', flush=True)
    return fallas


def comparar_bytes(a, b):
    def h(p):
        return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
    return h(a) is not None and h(a) == h(b)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('nombres', nargs='*')
    ap.add_argument('--todos', action='store_true')
    ap.add_argument('--lamina', action='store_true')
    ap.add_argument('--repetir', action='store_true')
    ap.add_argument('--rapido', action='store_true', help='solo las tres vistas de comparación')
    ap.add_argument('--rehacer-antes', action='store_true')
    ap.add_argument('--vista', nargs=3)
    ap.add_argument('--antes', action='store_true')
    ap.add_argument('--trabajador')
    ap.add_argument('--lado')
    ap.add_argument('--cpu', type=int)
    ap.add_argument('--destino')
    ap.add_argument('--modo', default='completo')
    a = ap.parse_args()
    if a.trabajador:
        trabajar(a.trabajador, a.lado, a.cpu, a.destino, a.modo)
        return
    if a.vista:
        vista(a.vista[0], float(a.vista[1]), float(a.vista[2]), 'antes' if a.antes else 'despues')
        return
    nombres = list(entradas()) if a.todos else a.nombres
    destino = AQUI / 'repeticion' if a.repetir else AQUI
    modo = 'rapido' if a.rapido else 'completo'
    if nombres:
        tareas = []
        for n in nombres:
            hecho = (destino / n / 'datos_antes.json').exists()
            if a.repetir or a.rehacer_antes or not hecho or (modo == 'completo' and 'vuelta' not in
                                                             json.loads((destino / n / 'datos_antes.json').read_text(encoding='utf8'))):
                tareas.append((n, 'antes'))
            tareas.append((n, 'despues'))
        fallas = lanzar(tareas, destino, modo)
        for n in nombres:
            antes_despues(n, destino)
        print('Fallas:', fallas or 'ninguna')
        if a.repetir:
            for n in nombres:
                for f in ('hoja_vistas.png', 'antes_despues.png', 'vuelta.mp4'):
                    print(n, f, 'IDÉNTICO' if comparar_bytes(AQUI / n / f, destino / n / f) else 'DISTINTO')
    if a.lamina:
        lamina(AQUI)


if __name__ == '__main__':
    main()
