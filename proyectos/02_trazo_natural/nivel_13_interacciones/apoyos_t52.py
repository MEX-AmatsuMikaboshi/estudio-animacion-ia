"""Objetos del catálogo y utilidades compartidas de los planos de contacto de T52."""
from dataclasses import replace
import os
from pathlib import Path
import sys

os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '2'

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parent
sys.path[:0] = [str(AQUI), str(PROYECTO / 'nivel_11_materiales'),
                str(PROYECTO / 'nivel_12_peso_en_movimiento')]

import numpy as np

from cama import ESCALA, bloque, curva, leer
from ensambles_cotidianos import celular as modelo_celular
from libro_y_papel import marcas_libro, mover
from trazo_tinta_digital import Peso


def parametros(nombre):
    return leer(PROYECTO / 'catalogo_objetos' / nombre / 'guion.json')['parametros']


def libro():
    return utileria(marcas_libro(), np.diag([.69, .77, .685]), 'libro')


def celular():
    matriz = np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]])
    return utileria(modelo_celular(parametros('celular'), ESCALA)[0], matriz, 'celular')


def utileria(piezas, matriz, nombre):
    piezas = [mover(p, matriz, np.zeros(3)) for p in piezas]
    for i, p in enumerate(piezas):
        p.pieza = replace(p.pieza, nombre=f'{nombre}_{i}')
    vertices = np.concatenate([p.vertices for p in piezas])*ESCALA
    normalizar = -(vertices.min(0)+vertices.max(0))/2
    normalizar[1] = -vertices[:, 1].min()
    return [mover(p, np.eye(3), normalizar) for p in piezas], vertices+normalizar


def traslado(piezas, delta):
    return [mover(p, np.eye(3), np.asarray(delta)) for p in piezas]


def suave(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def pesos(nombre, linea, tamaño):
    guia = linea.extra['nombre']
    if guia.startswith(('pliegue', 'quiebre_tela', 'pagina', 'junta', 'pantalla', 'camara_frontal', 'veta')):
        ancho = .95 if guia.startswith(('pliegue', 'quiebre_tela', 'veta')) else 1.15
        return Peso(ancho, True, .22)
    if nombre.startswith(('suelo', 'marco')):
        return Peso(1.10, False, .15)
    return Peso(2.40 if nombre.startswith(('cama_cobija', 'mantel', 'libro', 'celular')) else 1.92,
                False, .25)


def curva_de_malla(malla, coordenadas, nombre):
    """Convierte un camino en índices fraccionarios en una guía sobre sus triángulos."""
    r, c = np.asarray(coordenadas).T
    i = np.minimum(r.astype(int), malla.shape[0]-2)
    j = np.minimum(c.astype(int), malla.shape[1]-2)
    u, v = (r-i)[:, None], (c-j)[:, None]
    a, b, d, e = malla[i, j], malla[i, j+1], malla[i+1, j], malla[i+1, j+1]
    puntos = np.where(u <= v, (1-v)*a+(v-u)*b+u*e, (1-u)*a+(u-v)*d+v*e)
    return curva(puntos/ESCALA, nombre, False, 'arista')


def medir_margenes(datos, columnas, resumen):
    tabla = np.asarray(datos)
    fallas = (tabla[:, 1:] < -1e-6).any(axis=1)
    informe = dict(instantes=len(tabla), penetraciones=int(fallas.sum()), columnas=columnas,
                   minimos=dict(zip(columnas[1:], tabla[:, 1:].min(0).tolist(), strict=True)),
                   datos=tabla.tolist(), **resumen)
    return informe


def tira_guion(ruta, fotos, indices, fps):
    from PIL import Image, ImageDraw, ImageFont

    w, h = 480, 270
    tira = Image.new('RGB', (4*(w+12)-12, 2*(h+36)), 'white')
    labels = ImageDraw.Draw(tira)
    fuente = ImageFont.truetype('arial.ttf', 21)
    for k, (foto, i) in enumerate(zip(fotos, indices, strict=True)):
        x, y = k%4*(w+12), k//4*(h+36)
        tira.paste(foto.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        labels.text((x+10, y+h+5), f'{i/fps:.2f} s', font=fuente, fill='#202020')
    tira.save(ruta)
