"""Catálogo nuevo de la casa (encargo 43): dibuja cualquier objeto por su nombre.

Desde la raíz del estudio, en PowerShell:

  python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py bicicleta
  python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py bicicleta cubeta --sin-vuelta
  python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py --todos
  python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py --cuarto bano
  python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py --lista
  python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py --indices --lamina

Qué hace:
- Lee `objetos.json`: de qué carpeta sale cada objeto y qué función de esa carpeta lo construye.
- Cada objeto se dibuja en **su propio proceso**, porque los módulos se llaman igual entre
  carpetas (`tinta`, `mesa`, `silla`). El código original se importa tal cual: no se copia
  ni se cambia, y con `-B` no se escribe nada en esas carpetas.
- Deja en `<cuarto>/<objeto>/`: `hoja_vistas.png` (8 giros x 2 alturas, misma escala),
  `vuelta.mp4` (72 cuadros de 720 px, una vuelta completa), `miniatura.png` y `datos.json`
  (medidas sacadas del modelo, cámaras, firma del modelo y la medida de tinta de la vuelta).
- Solo procesador: CUDA desactivado, sin Ollama, un hilo por proceso y a lo más 2 procesos,
  cada uno fijado a un procesador lógico distinto (los dos últimos del equipo).
- Con `--destino CARPETA` escribe en otra carpeta (para repetir y comparar).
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
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TRAZO = AQUI.parent                      # proyectos/02_trazo_natural
REGISTRO = json.loads((AQUI / 'objetos.json').read_text(encoding='utf8'))
OBJETOS = REGISTRO['objetos']
CUARTOS = REGISTRO['cuartos']

GIROS = [0, 45, 90, 135, 180, 225, 270, 315]   # 0 = de frente (el frente mira a -Z en las dos plumas)
ALTURAS = [12, 38]                             # elevación de la cámara en grados
ALTURA_VUELTA = 20
CUADROS = 72
CELDA = 640                                    # lado de cada dibujo en la hoja
LADO_VUELTA = 720
GROSOR = 0.55                                  # la pluma se pensó para 1800 px; aquí se dibuja a 640-720 px
OCUPA = 0.92                                   # fracción del cuadro que puede ocupar el objeto
MAX_PROCESOS = 2


# ----------------------------------------------------------------- procesador

def procesadores_disponibles():
    """Lista de procesadores lógicos permitidos a este proceso (Windows o Linux)."""
    if os.name == 'nt':
        import ctypes as ct
        k = ct.WinDLL('kernel32', use_last_error=True)
        k.GetCurrentProcess.restype = ct.c_void_p
        proc = ct.c_void_p(k.GetCurrentProcess())
        a, b = ct.c_size_t(), ct.c_size_t()
        if not k.GetProcessAffinityMask(proc, ct.byref(a), ct.byref(b)):
            raise ct.WinError(ct.get_last_error())
        return [i for i in range(64) if a.value >> i & 1]
    if hasattr(os, 'sched_getaffinity'):
        return sorted(os.sched_getaffinity(0))
    return list(range(os.cpu_count() or 1))


def fijar_procesador(cpu):
    if os.name == 'nt':
        import ctypes as ct
        k = ct.WinDLL('kernel32', use_last_error=True)
        k.GetCurrentProcess.restype = ct.c_void_p
        proc = ct.c_void_p(k.GetCurrentProcess())
        if not k.SetProcessAffinityMask(proc, ct.c_size_t(1 << cpu)):
            raise ct.WinError(ct.get_last_error())
    elif hasattr(os, 'sched_setaffinity'):
        os.sched_setaffinity(0, {cpu})


# ----------------------------------------------------------------- utilidades

def carpeta_objeto(nombre, destino=None):
    e = OBJETOS[nombre]
    base = Path(destino) if destino else AQUI
    return base / e['cuarto'] / nombre


def fuente(px, negrita=False):
    from PIL import ImageFont
    for f in (('segoeuib.ttf' if negrita else 'segoeui.ttf'), 'arial.ttf'):
        try:
            return ImageFont.truetype(f, px)
        except OSError:
            pass
    return ImageFont.load_default()


def caja_tinta(im, umbral=200):
    import numpy as np
    a = np.asarray(im)
    f = np.nonzero((a < umbral).any(1))[0]
    c = np.nonzero((a < umbral).any(0))[0]
    if not len(f):
        return None
    return int(c[0]), int(f[0]), int(c[-1]) + 1, int(f[-1]) + 1


def margen_minimo(im):
    b = caja_tinta(im)
    if b is None:
        return -1
    w, h = im.size
    return min(b[0], b[1], w - b[2], h - b[3])


def medir_cuadro(im):
    """Tinta total y pedazos sueltos de un cuadro de la vuelta (para PRUEBA_VUELTA.md)."""
    import numpy as np
    from scipy import ndimage
    a = np.asarray(im, dtype=np.float32)
    tinta = float((255 - a).sum() / 255.0)
    negro = a < 128
    etiquetas, n = ndimage.label(negro, structure=np.ones((3, 3)))
    if n:
        tam = np.bincount(etiquetas.ravel())[1:]
        chicos = int((tam <= 12).sum())
    else:
        chicos = 0
    return dict(tinta=round(tinta, 1), pedazos=int(n), puntitos=chicos)


# ----------------------------------------------------------------- las dos plumas

class PlumaAstra:
    """Pluma de Astra (`tinta.py` de cada carpeta, también la usan las carpetas de Claude 35-38)."""

    def __init__(self, obj, modulo):
        import numpy as np
        import tinta
        self.np, self.tinta, self.obj = np, tinta, obj
        self.grosor_autor = float(getattr(modulo, 'PAPEL', {}).get('grosor', 1.0))
        self.centro, self.radio = obj.limites()
        self.dist = 4.4 * self.radio
        pts = [p for p, _, _ in obj.formas] + [l[0] for l in obj.lineas]
        self.puntos = np.vstack(pts)
        self.formas = np.vstack([p for p, _, _ in obj.formas])

    def extension(self, a, b):
        np = self.np
        c, s = np.cos(np.radians(b)), np.sin(np.radians(b))
        mat = self.tinta.giro(a) @ np.array([[1., 0, 0], [0, -c, -s], [0, -s, c]])
        q = (self.puntos - self.centro) @ mat + [0, 0, self.dist]
        return float(np.abs(q[:, :2] / q[:, 2:3]).max())

    def preparar(self, angulos, lado):
        ext = max(self.extension(a, b) for a, b in angulos)
        return lado * OCUPA * 0.5 / ext

    def dibujar(self, ang, lado, foco):
        im, info = self.tinta.dibujar(self.obj, ang, tam=(lado, lado), centro=self.centro, dist=self.dist,
                                      foco=foco, despl=(0, 0), grosor=GROSOR * self.grosor_autor)
        return im.convert('L'), info

    def firma(self):
        h = hashlib.sha256()
        for grupo in (self.obj.formas, self.obj.lineas):
            for datos in grupo:
                for v in datos:
                    h.update(v.tobytes() if hasattr(v, 'tobytes') else repr(v).encode())
        return h.hexdigest()


class PlumaClaude34:
    """Motor propio de Claude del encargo 34 (`motor.py`), solo para la mesa de comedor."""

    def __init__(self, partes, modulo):
        import numpy as np
        import motor
        from vistas_comunes import Camara
        self.np, self.motor, self.Camara = np, motor, Camara
        self.partes = partes
        self.contactos = getattr(modulo, 'CONTACTOS', {}).get('mesa')
        self.grosor_autor = 1.0
        self.formas = np.vstack([p.V for p in partes])
        self.centro = (self.formas.min(0) + self.formas.max(0)) * .5
        self.radio = float(np.linalg.norm(self.formas - self.centro, axis=1).max())
        self.dist = 4.4 * self.radio

    def camara(self, ang, lado):
        return self.Camara(self.centro, self.radio, ang[0], ang[1], lado)

    def preparar(self, angulos, lado):
        np = self.np
        ext = 0
        for a, b in angulos:
            q = self.camara((a, b), lado).a_camara(self.formas)
            ext = max(ext, float(np.abs(q[:, :2] / q[:, 2:3]).max()))
        return lado * OCUPA * 0.5 / ext

    def dibujar(self, ang, lado, foco):
        cam = self.camara(ang, lado)
        cam.escala = foco
        im, datos = self.motor.dibujar(self.partes, cam, grosor=GROSOR, contactos=self.contactos)
        return im.convert('L'), dict(angulo=list(ang), ojo_mm=[round(float(x), 2) for x in cam.ojo])

    def firma(self):
        h = hashlib.sha256()
        for p in self.partes:
            h.update(p.V.tobytes())
            h.update(p.F.tobytes())
        return h.hexdigest()


# ----------------------------------------------------------------- hoja y vuelta

def hoja(nombre, vistas, foco, pluma):
    from PIL import Image, ImageDraw
    e = OBJETOS[nombre]
    izq, arriba, pie = 150, 190, 40
    W = izq + CELDA * len(GIROS) + 30
    H = arriba + CELDA * len(ALTURAS) + pie
    img = Image.new('L', (W, H), 255)
    d = ImageDraw.Draw(img)
    d.text((izq, 24), f"{e['titulo']}", font=fuente(54, True), fill=0)
    d.text((izq, 96), f"{CUARTOS[e['cuarto']]} · {e['autor']}, encargo {e['encargos']} · "
                      f"8 giros x 2 alturas, misma escala en los 16 dibujos", font=fuente(30), fill=60)
    for j, g in enumerate(GIROS):
        x = izq + j * CELDA + CELDA // 2
        rot = {0: ' (frente)', 180: ' (atrás)'}.get(g, '')
        d.text((x, arriba - 26), f"giro {g}°{rot}", font=fuente(28), fill=0, anchor='mm')
    for i, h in enumerate(ALTURAS):
        y = arriba + i * CELDA + CELDA // 2
        d.text((izq // 2 + 5, y), f"{h}°", font=fuente(40, True), fill=0, anchor='mm')
        d.text((izq // 2 + 5, y + 44), "arriba", font=fuente(24), fill=60, anchor='mm')
    for (i, j), im in vistas.items():
        img.paste(im, (izq + j * CELDA, arriba + i * CELDA))
    for j in range(1, len(GIROS)):
        x = izq + j * CELDA
        d.line((x, arriba, x, arriba + CELDA * len(ALTURAS)), fill=225, width=1)
    d.line((izq, arriba + CELDA, izq + CELDA * len(GIROS), arriba + CELDA), fill=225, width=1)
    return img


def vuelta_mp4(cuadros, ruta, fps=12):
    import numpy as np
    import av
    tmp = ruta.with_suffix('.tmp.mp4')
    cont = av.open(str(tmp), mode='w')
    st = cont.add_stream('libx264', rate=fps)
    st.width, st.height = cuadros[0].size
    st.pix_fmt = 'yuv420p'
    st.options = {'crf': '20', 'preset': 'medium', 'threads': '1'}
    for im in cuadros:
        f = av.VideoFrame.from_ndarray(np.asarray(im.convert('RGB')), format='rgb24')
        for p in st.encode(f):
            cont.mux(p)
    for p in st.encode():
        cont.mux(p)
    cont.close()
    tmp.replace(ruta)


def trabajar(nombre, cpu, destino, con_hoja, con_vuelta):
    if cpu is not None:
        fijar_procesador(cpu)
    import importlib
    import numpy as np
    from PIL import Image
    e = OBJETOS[nombre]
    origen = TRAZO / e['carpeta']
    sys.path.insert(0, str(origen))
    t0 = time.time()
    modulo = importlib.import_module(e['modulo'])
    obj = getattr(modulo, e['funcion'])(*e.get('args', []))
    pluma = PlumaClaude34(obj, modulo) if e.get('motor') == 'motor34' else PlumaAstra(obj, modulo)
    sale = carpeta_objeto(nombre, destino)
    sale.mkdir(parents=True, exist_ok=True)
    lo, hi = pluma.formas.min(0), pluma.formas.max(0)
    datos = dict(nombre=nombre, titulo=e['titulo'], cuarto=e['cuarto'], autor=e['autor'],
                 encargos=e['encargos'], carpeta=e['carpeta'],
                 construye=f"{e['modulo']}.{e['funcion']}({', '.join(map(str, e.get('args', [])))})",
                 firma_modelo=pluma.firma(),
                 medidas_mm=dict(ancho_x=round(float(hi[0] - lo[0]), 1), alto_y=round(float(hi[1] - lo[1]), 1),
                                 fondo_z=round(float(hi[2] - lo[2]), 1), piso_y=round(float(lo[1]), 1)),
                 grosor=round(GROSOR * pluma.grosor_autor, 3),
                 segundos_modelo=round(time.time() - t0, 1))
    print(nombre, 'modelo listo', datos['medidas_mm'], flush=True)
    if con_hoja:
        t1 = time.time()
        angulos = [(g, h) for h in ALTURAS for g in GIROS]
        foco = pluma.preparar(angulos, CELDA)
        vistas, margenes = {}, {}
        for i, h in enumerate(ALTURAS):
            for j, g in enumerate(GIROS):
                im, _ = pluma.dibujar((g, h), CELDA, foco)
                vistas[(i, j)] = im
                margenes[f'{g}/{h}'] = margen_minimo(im)
        hoja(nombre, vistas, foco, pluma).save(sale / 'hoja_vistas.png', optimize=True)
        port = vistas[(0, e.get('portada', 7))]
        b = caja_tinta(port)
        mini = port.crop((max(0, b[0] - 12), max(0, b[1] - 12), min(CELDA, b[2] + 12), min(CELDA, b[3] + 12)))
        mini.thumbnail((360, 360), Image.Resampling.LANCZOS)
        mini.save(sale / 'miniatura.png', optimize=True)
        datos['hoja'] = dict(giros=GIROS, alturas=ALTURAS, celda_px=CELDA, foco_px=round(foco, 3),
                             distancia_mm=round(float(pluma.dist), 1), margen_minimo_px=margenes,
                             recortado=[k for k, v in margenes.items() if v < 2],
                             segundos=round(time.time() - t1, 1))
        print(nombre, 'hoja lista', round(time.time() - t1, 1), 's', flush=True)
    if con_vuelta:
        t2 = time.time()
        angulos = [(k * 360 / CUADROS, ALTURA_VUELTA) for k in range(CUADROS)]
        foco = pluma.preparar(angulos, LADO_VUELTA)
        cuadros, medidas = [], []
        for a in angulos:
            im, _ = pluma.dibujar(a, LADO_VUELTA, foco)
            cuadros.append(im)
            medidas.append(medir_cuadro(im))
        vuelta_mp4(cuadros, sale / 'vuelta.mp4')
        tinta = np.array([m['tinta'] for m in medidas])
        media = float(tinta.mean())
        # Cambio entre cuadros seguidos y "parpadeo": cuánto se aparta un cuadro del promedio de sus dos vecinos.
        cambio = np.abs(np.diff(np.r_[tinta, tinta[0]])) / media
        parpadeo = np.abs(tinta - (np.roll(tinta, 1) + np.roll(tinta, -1)) / 2) / media
        peor = int(parpadeo.argmax())
        tira = Image.new('L', (LADO_VUELTA * 3, LADO_VUELTA), 255)
        for k, idx in enumerate((peor - 1, peor, peor + 1)):
            tira.paste(cuadros[idx % CUADROS], (k * LADO_VUELTA, 0))
        (AQUI / 'prueba_vuelta').mkdir(exist_ok=True)
        if destino is None:
            tira.save(AQUI / 'prueba_vuelta' / f'{nombre}_peor.png', optimize=True)
        datos['vuelta'] = dict(cuadros=CUADROS, lado_px=LADO_VUELTA, altura=ALTURA_VUELTA, fps=12,
                               foco_px=round(foco, 3), margen_minimo_px=min(margen_minimo(c) for c in cuadros),
                               tinta_media=round(media, 1),
                               cambio_medio_pct=round(float(cambio.mean()) * 100, 2),
                               cambio_max_pct=round(float(cambio.max()) * 100, 2),
                               cuadro_cambio_max=int(cambio.argmax()),
                               parpadeo_max_pct=round(float(parpadeo.max()) * 100, 2),
                               cuadro_parpadeo_max=peor,
                               pedazos_min_max=[int(min(m['pedazos'] for m in medidas)),
                                                int(max(m['pedazos'] for m in medidas))],
                               por_cuadro=medidas, segundos=round(time.time() - t2, 1))
        print(nombre, 'vuelta lista', round(time.time() - t2, 1), 's', flush=True)
    viejo = {}
    if (sale / 'datos.json').exists():
        viejo = json.loads((sale / 'datos.json').read_text(encoding='utf8'))
    viejo.update(datos)
    (sale / 'datos.json').write_text(json.dumps(viejo, ensure_ascii=False, indent=1), encoding='utf8')
    print(nombre, 'TERMINADO', round(time.time() - t0, 1), 's', flush=True)


# ----------------------------------------------------------------- índices y lámina

def indices():
    """INDICE.md de cada cuarto: miniatura, enlaces y pendientes (los pendientes salen de `pendientes.json`)."""
    pend = {}
    if (AQUI / 'pendientes.json').exists():
        pend = json.loads((AQUI / 'pendientes.json').read_text(encoding='utf8'))
    for c, titulo in CUARTOS.items():
        lista = [n for n, e in OBJETOS.items() if e['cuarto'] == c]
        (AQUI / c).mkdir(exist_ok=True)
        r = [f'# {titulo}', '']
        if not lista:
            r += ['Todavía no hay objetos de este cuarto con la regla nueva.', '']
        else:
            r += [f'{len(lista)} objetos. Cada uno: hoja de 16 vistas, vuelta de 72 cuadros y ficha. '
                  'Todos **esperan el visto bueno del usuario**.', '',
                  '| | Objeto | Autor y encargo | Archivos |', '|---|---|---|---|']
            for n in lista:
                e = OBJETOS[n]
                r.append(f"| ![{e['titulo']}]({n}/miniatura.png) | **{e['titulo']}** (`{n}`) | "
                         f"{e['autor']}, {e['encargos']} | [ficha]({n}/ficha.md) · "
                         f"[hoja]({n}/hoja_vistas.png) · [vuelta]({n}/vuelta.mp4) |")
            r += ['', '## Pendientes: ángulos donde se ve roto o raro', '']
            hay = [(n, pend[n]) for n in lista if pend.get(n)]
            if hay:
                for n, t in hay:
                    r.append(f"- **{OBJETOS[n]['titulo']}**: {t}")
            else:
                r.append('- Ninguno visto en las hojas.')
            r.append('')
        r.append('Para repetir un objeto: `python -I -B proyectos/02_trazo_natural/catalogo_casa/generar.py NOMBRE`.')
        (AQUI / c / 'INDICE.md').write_text('\n'.join(r) + '\n', encoding='utf8')
        print('INDICE', c, len(lista))


def rotulo_ajustado(d, texto, ancho):
    """El nombre cabe en su celda: primero en un renglón con letra de 24 a 20; si no, en dos."""
    for px in (24, 22, 20):
        letra = fuente(px, True)
        if d.textlength(texto, font=letra) <= ancho:
            return [texto], letra
    letra = fuente(22, True)
    palabras = texto.split()
    mejor = None
    for k in range(1, len(palabras)):
        a, b = ' '.join(palabras[:k]), ' '.join(palabras[k:])
        largo = max(d.textlength(a, font=letra), d.textlength(b, font=letra))
        if mejor is None or largo < mejor[0]:
            mejor = (largo, [a, b])
    return mejor[1], letra


def lamina():
    from PIL import Image, ImageDraw
    col, celda, rot = 8, 380, 64
    filas = []
    for c, titulo in CUARTOS.items():
        lista = [n for n, e in OBJETOS.items() if e['cuarto'] == c]
        if lista:
            filas.append((titulo, lista))
    alto = 150
    for _, lista in filas:
        alto += 70 + ((len(lista) + col - 1) // col) * (celda + rot)
    W = 60 + col * celda
    img = Image.new('L', (W, alto + 20), 255)
    d = ImageDraw.Draw(img)
    total = sum(len(l) for _, l in filas)
    d.text((30, 30), f'La casa con la regla nueva: {total} objetos', font=fuente(58, True), fill=0)
    d.text((30, 100), 'Cada dibujo a giro 315°, 12° arriba. Escalas distintas entre objetos. '
                      'Todos esperan el visto bueno del usuario.', font=fuente(28), fill=70)
    y = 150
    for titulo, lista in filas:
        d.text((30, y + 18), titulo, font=fuente(42, True), fill=0)
        d.line((30, y + 64, W - 30, y + 64), fill=170, width=2)
        y += 70
        for k, n in enumerate(lista):
            fila, j = divmod(k, col)
            x0, y0 = 30 + j * celda, y + fila * (celda + rot)
            p = carpeta_objeto(n) / 'miniatura.png'
            if p.exists():
                with Image.open(p) as m:
                    m = m.convert('L')
                    m.thumbnail((celda - 40, celda - 40), Image.Resampling.LANCZOS)
                    img.paste(m, (x0 + (celda - m.width) // 2, y0 + (celda - 40 - m.height) // 2))
            e = OBJETOS[n]
            renglones, letra = rotulo_ajustado(d, e['titulo'], celda - 16)
            for k2, t in enumerate(renglones):
                d.text((x0 + celda // 2, y0 + celda - 22 + k2 * 26), t, font=letra, fill=0, anchor='mt')
            d.text((x0 + celda // 2, y0 + celda - 20 + len(renglones) * 26), e['autor'], font=fuente(20), fill=90, anchor='mt')
        y += ((len(lista) + col - 1) // col) * (celda + rot)
    img.save(AQUI / 'lamina_general.png', optimize=True)
    print('lamina_general.png', img.size)


# ----------------------------------------------------------------- ejecución

def lanzar(nombres, procesos, destino, con_hoja, con_vuelta):
    cpus = procesadores_disponibles()[-procesos:]
    (AQUI / 'registros').mkdir(exist_ok=True)
    libres = list(cpus)
    activos = []
    pendientes = list(nombres)
    fallas = []
    t0 = time.time()
    while pendientes or activos:
        while pendientes and libres:
            n = pendientes.pop(0)
            cpu = libres.pop(0)
            cmd = [sys.executable, '-I', '-B', '-X', 'utf8', str(Path(__file__)), '--trabajador', n,
                   '--cpu', str(cpu)]
            if destino:
                cmd += ['--destino', str(destino)]
            if not con_hoja:
                cmd.append('--sin-hoja')
            if not con_vuelta:
                cmd.append('--sin-vuelta')
            log = open(AQUI / 'registros' / f'{n}.txt', 'w', encoding='utf8')
            p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=str(TRAZO.parent.parent))
            activos.append((p, n, cpu, log, time.time()))
            print(f'[{time.time() - t0:7.0f} s] empieza {n} en el procesador {cpu}', flush=True)
        time.sleep(0.5)
        for item in list(activos):
            p, n, cpu, log, ti = item
            if p.poll() is not None:
                log.close()
                activos.remove(item)
                libres.append(cpu)
                estado = 'bien' if p.returncode == 0 else f'FALLÓ ({p.returncode})'
                if p.returncode:
                    fallas.append(n)
                print(f'[{time.time() - t0:7.0f} s] {n}: {estado} en {time.time() - ti:.0f} s', flush=True)
    print('Fallas:', fallas or 'ninguna')
    return fallas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('nombres', nargs='*')
    ap.add_argument('--todos', action='store_true')
    ap.add_argument('--cuarto')
    ap.add_argument('--lista', action='store_true')
    ap.add_argument('--sin-hoja', action='store_true')
    ap.add_argument('--sin-vuelta', action='store_true')
    ap.add_argument('--procesos', type=int, default=MAX_PROCESOS)
    ap.add_argument('--destino')
    ap.add_argument('--indices', action='store_true')
    ap.add_argument('--lamina', action='store_true')
    ap.add_argument('--trabajador')
    ap.add_argument('--cpu', type=int)
    a = ap.parse_args()
    if a.trabajador:
        trabajar(a.trabajador, a.cpu, a.destino, not a.sin_hoja, not a.sin_vuelta)
        return
    if a.lista:
        for n, e in OBJETOS.items():
            print(f"{n:22s} {e['cuarto']:12s} {e['autor']:7s} {e['carpeta']}")
        return
    nombres = list(OBJETOS) if a.todos else [n for n, e in OBJETOS.items() if e['cuarto'] == a.cuarto] if a.cuarto else a.nombres
    for n in nombres:
        if n not in OBJETOS:
            raise SystemExit(f'No conozco "{n}". Usa --lista.')
    if nombres:
        fallas = lanzar(nombres, max(1, min(MAX_PROCESOS, a.procesos)), a.destino, not a.sin_hoja, not a.sin_vuelta)
        if fallas:
            raise SystemExit(1)
    if a.indices:
        indices()
    if a.lamina:
        lamina()


if __name__ == '__main__':
    main()
