"""Compara cinco paños en el mismo respaldo y prueba la felpa en el baño."""
import argparse
from dataclasses import asdict, dataclass
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys


AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

from cama import ESCALA, Entintador, bloque, cocina, curva, guardar, leer, plano_fijo
from muestrario import peso_material
from tela import Obstaculo, Tela, dobladillo, malla_de_tela
from trazo_tinta_digital import Peso

import numpy as np
from PIL import Image, ImageDraw, ImageFont


@dataclass(frozen=True)
class Paño:
    titulo: str
    flexion: float
    traccion: float
    onda: float
    amplitud: float
    orilla: float
    pliegues: tuple


# Los pliegues se expresan como columna, inicio y fin en la cara frontal.
PAÑOS = {
    'mezclilla': Paño('Mezclilla', .86, 1., 2.1, 26, .52,
                     ((.27, .05, .56), (.69, .15, .76))),
    'algodon': Paño('Algodón de sábana', .30, .90, 2.8, 19, .15,
                   ((.18, .12, .63), (.44, .20, .72), (.73, .28, .82))),
    'saten': Paño('Satén de seda', .08, .86, 3.7, 33, 0.,
                 ((.15, .11, .75), (.35, .15, .93), (.63, .04, .88), (.81, .33, .9))),
    'felpa': Paño('Felpa de toalla', .40, .92, 2.3, 31, .71,
                  ((.20, .18, .61), (.48, .10, .67), (.79, .22, .63))),
    'punto': Paño('Tejido de punto', .22, .10, 2.7, 35, .52,
                   ((.24, .09, .71), (.53, .21, .83), (.75, .11, .67))),
}

CUADRO = (620, 620)
PLANO = plano_fijo([1080, 1060, -1510], [0, 455, 3], 36, CUADRO)


def silla():
    guion = leer(AQUI.parents[1] / 'catalogo_objetos/silla_barrotes/guion.json')
    piezas = []
    for pieza in guion['parametros']['piezas']:
        x, y, z = pieza['en']
        w, h, d = pieza['tam']
        radio = 7 if pieza['nombre'] == 'travesano_superior' else min(6, min(w, h, d)*.19)
        piezas.append(bloque('silla_'+pieza['nombre'], [x, y+h/2, z], [w, h, d], radio, ESCALA))
    apoyo = next(p for p in piezas if p.pieza.nombre == 'silla_travesano_superior')
    return piezas, apoyo


def superficie(malla, escala, u, v):
    """Coloca un trazo sobre los mismos triángulos que ocultan las líneas."""
    u, v = np.broadcast_arrays(u, v)
    f = 16 + 35*np.asarray(v)
    c = (malla.shape[1]-1)*np.asarray(u)
    i = np.minimum(f.astype(int), malla.shape[0]-2)
    j = np.minimum(c.astype(int), malla.shape[1]-2)
    a, b = (f-i)[..., None], (c-j)[..., None]
    p, q, r, s = malla[i, j], malla[i, j+1], malla[i+1, j+1], malla[i+1, j]
    return np.where(a <= b, p*(1-b)+q*(b-a)+r*a, p*(1-a)+s*(a-b)+r*b)/escala


def rasgos(tipo, paño, malla, escala):
    detalles = [dobladillo(malla, escala, paño.orilla)] if paño.orilla else []

    def añadir(nombre, u, v):
        detalles.append(curva(superficie(malla, escala, u, v), nombre, False, 'arista'))

    for i, (col, desde, hasta) in enumerate(paño.pliegues):
        t = np.linspace(0, 1, 35)
        v = desde+(hasta-desde)*t
        u = col+(.035 if i % 2 else -.052)*t+.020*np.sin(np.pi*t)
        añadir(f'pliegue_{i}', u, v)
        if tipo == 'saten':
            corte = (t > .25) & (t < .71)
            añadir(f'brillo_{i}', u[corte]+.025, v[corte])

    if tipo == 'mezclilla':
        for i, u in enumerate(np.linspace(.11, .88, 19)):
            añadir(f'pespunte_{i}', [u, u+.018], [.959, .963])
        for i, u in enumerate(np.linspace(.12, .30, 6)):
            añadir(f'sarga_{i}', [u, u+.018], [.75+.07*np.sin(i), .724+.07*np.sin(i)])
    elif tipo == 'algodon':
        t = np.linspace(.04, .96, 40)
        añadir('costura_de_sabana', t, .936+.006*np.sin(t*5))
    elif tipo == 'felpa':
        t = np.linspace(.025, .975, 48)
        añadir('banda', t, .86+0*t)
        rng = np.random.default_rng(142)
        for i, (u, v) in enumerate(rng.uniform([.035, .45], [.965, .85], size=(23, 2))):
            añadir(f'bucle_{i}', [u-.009, u-.007, u+.005, u+.011], [v+.009, v-.009, v-.015, v])
    elif tipo == 'punto':
        for i, u in enumerate(np.linspace(.043, .962, 28)):
            añadir(f'costilla_{i}', [u-.004, u, u+.003], [.855, .921, .968])
        for i, u in enumerate((.19, .24, .30, .68, .73)):
            for j in range(3):
                v = .60+.057*j+.015*(i % 3)
                añadir(f'punto_{i}_{j}', [u-.018, u-.010, u+.002, u+.014], [v, v+.027, v+.038, v-.002])
    return detalles


def colgar(tipo, apoyo, piezas, escala, *, rasgos_de_tela=rasgos):
    paño = PAÑOS[tipo]
    extremos = apoyo.vertices * escala
    bajo, alto = extremos.min(0), extremos.max(0)
    x0, _, z0 = (bajo+alto)/2
    u, t_reposo = np.meshgrid(np.linspace(-1, 1, 25), np.arange(-160., 351., 10.))
    t = t_reposo+23*u
    fase = paño.onda*np.pi*u+.63*np.sin(4*u)+.71+t/550
    lado_recto = max((alto[2]-bajo[2])/2-7, 2.)
    radio = 10.5
    sobra = np.maximum(abs(t)-lado_recto-radio*np.pi/2, 0)
    arco = np.clip((abs(t)-lado_recto)/radio, 0, np.pi/2)
    desarrollo = sobra/(sobra+87.)
    x = x0 + (159-13*desarrollo)*u + 9*desarrollo*np.sin(fase+.38) + 16*desarrollo**2
    y = alto[1]+2.6-radio*(1-np.cos(arco))-.93*sobra
    y += desarrollo*(8*np.cos(fase)-7*u)+6*desarrollo**2
    perfil = (np.minimum(abs(t), lado_recto)+radio*np.sin(arco)
              +(paño.amplitud*(.85+.67*np.cos(fase))+9*u)*desarrollo)
    z = z0-np.sign(t)*perfil
    inicial = np.stack((x, y, z), axis=-1)
    reposo = np.stack((177*u, t_reposo), axis=-1)
    fijos = abs(t) < 5.
    candidatos = {}
    for pieza in piezas:
        verts = pieza.vertices*escala
        if np.all(verts.max(0) >= [x0-240, alto[1]-410, z0-105]) and np.all(
                verts.min(0) <= [x0+240, alto[1]+45, z0+105]):
            candidatos[pieza.pieza.nombre] = Obstaculo(verts)
    gravedad, guia = 2000., .056
    malla, datos = malla_de_tela(inicial, reposo, fijos, candidatos, flexion=paño.flexion,
                                margen=2.6, traccion=paño.traccion, gravedad=gravedad,
                                guia_profundidad=guia)
    tela = Tela('paño_'+tipo, malla, rasgos_de_tela(tipo, paño, malla, escala), escala)
    caras = tela.triangulos*escala
    min_tela, max_tela = malla.min(axis=(0, 1)), malla.max(axis=(0, 1))
    contactos = {}
    for pieza in piezas:
        nombre = pieza.pieza.nombre
        obstaculo = candidatos.get(nombre)
        if obstaculo is None:
            verts = pieza.vertices*escala
            caja = np.maximum(0, np.maximum(verts.min(0)-max_tela, min_tela-verts.max(0)))
            if np.any(caja):
                contactos[nombre] = dict(triangulos_interiores=0, cota_por_cajas_mm=float(np.linalg.norm(caja)))
                continue
            obstaculo = Obstaculo(verts)
        contactos[nombre] = obstaculo.auditar(caras)
    datos.update(parametros=asdict(paño), triangulos=len(caras), contactos=contactos,
                 gravedad_efectiva_mm_s2=gravedad, fraccion_de_guia_en_profundidad=guia,
                 caida_mm=float(alto[1]-malla[-1, :, 1].min()),
                 amplitud_borde_frontal_mm=float(np.ptp(malla[-1, :, 2])),
                 desplazamiento_maximo_mm=float(np.linalg.norm(malla-inicial, axis=2).max()),
                 separacion_hilera_superior_mm=float(abs(malla[fijos, 1]-alto[1]).max()))
    return tela, datos


def peso(nombre, linea, tamaño):
    if not nombre.startswith('paño_'):
        return peso_material(nombre, linea, tamaño)
    guia = linea.extra['nombre']
    if guia.startswith(('bucle', 'punto', 'sarga', 'pespunte', 'costilla', 'brillo')):
        return Peso(.66, True, .24)
    if guia.startswith(('pliegue', 'junta', 'banda', 'costura')):
        return Peso(1.10 if nombre != 'paño_saten' else .81, True, .21)
    return Peso(2.14 if nombre != 'paño_saten' else 1.60, False, .26)


def dibujar(entintador, tipo, piezas, apoyo, plano, escala, extras=(), pesos=peso, *, archivo=None, colision=()):
    tela, datos = colgar(tipo, apoyo, [*piezas, *colision], escala)
    if datos['cruces_propios']['pares_con_cruce'] or any(
            d['triangulos_interiores'] for d in datos['contactos'].values()):
        guardar(AQUI/f'{archivo or tipo}.json', datos)
        raise ValueError(f"{tipo}: cruces propios, o entre silla y paño; consulta las medidas.")
    imagen, tinta = entintador.dibujar([*piezas, tela], plano, True, extras, escala=escala, pesos=pesos)
    visibles = [d['guia'] for d in tinta['trazos'] if d['pieza'] == tela.pieza.nombre]
    datos.update(comparaciones=tinta['comparaciones'], desacuerdos=tinta['desacuerdos'],
                 guias_de_tela=visibles, tamaño_imagen=imagen.size, camara=plano)
    guardar(AQUI/f'{archivo or tipo}.json', datos)
    if tinta['desacuerdos'] or not tinta['comparaciones'] or not visibles:
        raise ValueError(f'{tipo}: problema de visibilidad.')
    imagen.save(AQUI/f'{archivo or tipo}.png')
    print(tipo if archivo is None else archivo, datos['caida_mm'], datos['comparaciones'], flush=True)


def baño(entintador):
    carpeta = AQUI.parent/'lugares'
    sys.path.insert(0, str(carpeta))
    spec = spec_from_file_location('materiales_en_lugares', carpeta/'generar.py')
    lugares = module_from_spec(spec)
    spec.loader.exec_module(lugares)
    from telas_lugares import pared_trasera

    plano, piezas, extras, escala, pesos, _ = lugares.bano()
    piezas = [p for p in piezas if p.pieza.nombre != 'toalla']
    apoyo = next(p for p in piezas if p.pieza.nombre == 'toallero_barra')
    pared = pared_trasera(plano['pared_z'], 700, escala)
    base = lugares.peso_material(pesos)

    def peso_baño(nombre, linea, tamaño):
        return peso(nombre, linea, tamaño) if nombre.startswith('paño_') else base(nombre, linea, tamaño)

    dibujar(entintador, 'felpa', piezas, apoyo, plano, escala, extras, peso_baño,
            archivo='felpa_bano', colision=[pared])


def lamina():
    hoja = Image.new('RGB', (5*CUADRO[0]+64, CUADRO[1]+154), 'white')
    texto = ImageDraw.Draw(hoja)
    titulo = ImageFont.truetype('arialbd.ttf', 45)
    rotulo = ImageFont.truetype('arial.ttf', 33)
    texto.text((32, 26), 'Cinco telas sobre la misma silla', fill='black', font=titulo)
    texto.line((32, 96, hoja.width-32, 96), fill='#aaa', width=2)
    for i, (tipo, paño) in enumerate(PAÑOS.items()):
        x = 32+i*CUADRO[0]
        with Image.open(AQUI/f'{tipo}.png') as imagen:
            hoja.paste(imagen, (x, 105))
        texto.text((x+CUADRO[0]/2, CUADRO[1]+126), paño.titulo, anchor='mb', fill='black', font=rotulo)
    hoja.save(AQUI/'cinco_telas.png')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=(*PAÑOS, 'baño', 'lamina', 'todo'), default='todo', nargs='?')
    modo = cli.parse_args().modo
    if modo == 'lamina':
        lamina()
        return
    cocina.torch.set_num_threads(2)
    mano = Entintador()
    if modo == 'baño':
        baño(mano)
        return
    piezas, apoyo = silla()
    for tipo in PAÑOS if modo == 'todo' else (modo,):
        dibujar(mano, tipo, piezas, apoyo, PLANO, ESCALA)
    if modo == 'todo':
        lamina()
        baño(mano)


if __name__ == '__main__':
    main()
