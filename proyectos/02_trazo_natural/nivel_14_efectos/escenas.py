"""Guías de línea para el agua y el vapor sobre los objetos de la cocina v2."""
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / 'nivel_13_interacciones'))

from apoyos_t52 import ESCALA, bloque, parametros, suave, traslado
from cama import curva, leer, plano_fijo
from cocina_volumen import cocina_nueva, puntos_llave
from ensambles import v
from libro_y_papel import mover
from muebles_recamara import perfil
from trazo_tinta_digital import Peso

import numpy as np


class Lineas:
    def __init__(self, nombre, guias):
        self.pieza = v.td.Pieza(nombre, 'cilindro', 1., 1., 1.)
        self.trazos = guias
        self.vertices = np.vstack([g.puntos for g in guias])

    def guias(self, vista):
        yield from self.trazos


def marca(puntos, nombre, cerrada=False):
    return curva(np.asarray(puntos)/ESCALA, nombre, cerrada, 'arista')


def arco(x, y, z, radio, inicio, fin, nombre, ola=0., fase=0.):
    a = np.linspace(inicio, fin, 65)
    xyz = np.column_stack((x+radio*np.cos(a), y+ola*np.sin(3*a+fase), z+radio*np.sin(a)))
    return marca(xyz, nombre, fin-inicio >= 2*np.pi-1e-6)


def cocina():
    return cocina_nueva(leer(BASE / 'nivel_9_fondos/cocina/plano.json'), BASE / 'catalogo_objetos')


def pesos(nombre, linea, tamaño):
    from demostracion import peso

    trazo = linea.extra['nombre']
    if nombre == 'efecto_vapor':
        fino = trazo.endswith('_corte')
        return Peso(.68 if fino else 1.13, True, .40)
    if nombre == 'efecto_agua':
        return Peso(1.61 if trazo.startswith('chorro') else 1.02, True, .26)
    if nombre == 'te_superficie' or trazo in ('unión_fondo', 'aro_desague', 'boca_desague'):
        return Peso(.86, True, .20)
    if nombre.startswith(('mueble_frente', 'mueble_tirador')):
        return Peso(1.04, True, .17)
    if nombre.startswith('vaso_'):
        return Peso(1.37 if trazo.startswith(('boca', 'brillo')) else 2.12, True, .27)
    return peso(nombre, linea, tamaño)


def grupo(modelo, nombre):
    return modelo.grupos[nombre][0]


def brazo(p, giro, pivote):
    a = np.deg2rad(giro)
    c, s = np.cos(a), np.sin(a)
    matriz = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    return mover(p, matriz, pivote-pivote @ matriz)


def agua(cuadro):
    modelo = cocina()
    x, salida, z = puntos_llave(modelo)[-1]
    x_tar, z_tar = modelo.plano['mueble_xz']
    y_encimera = modelo.plano['cubierta_y']
    y_suelo = y_encimera-parametros('fregadero')['profundidad']
    y_vaso = y_suelo+8
    llenado = y_vaso+16.8
    plato = bloque('soporte_vaso', [x, y_suelo+4, z+4], [139, 8, 136], 3, ESCALA)
    pvaso, = parametros('vaso')['piezas']
    contorno = pvaso['perfil']
    marcas = [(i, nombre) for nombre, i in pvaso['anillos'].items() if nombre.startswith('boca')]
    vaso, = traslado([perfil('vaso_vidrio', contorno, ESCALA, marcas)], [x, y_vaso, z])
    base = [*grupo(modelo, 'mueble'), *grupo(modelo, 'fregadero'), plato]
    palanca = base.pop(next(i for i, p in enumerate(base) if p.pieza.nombre == 'fregadero_llave_palanca'))
    pivote = np.array([x_tar+47, y_encimera+60, z_tar+parametros('fregadero')['fondo']/2-40])
    plano = plano_fijo([x+706, 1546, z-1150], [x+19, 1017, z+56], 40, cuadro)
    plano['mueble_xz'] = modelo.plano['mueble_xz']

    def nivel(t):
        u = np.clip((t-.61)/2.24, 0, 1)
        # La fase casi lineal ocupa la parte central de la toma.
        return llenado+92*(.70*u+.30*suave(u))

    def dibujar_agua(t):
        guias = []
        altura = nivel(t)
        activa = float(suave((t-.42)/.11)*(1-suave((t-2.58)/.18)))
        cabeza = salida-(salida-altura)*float(suave((t-.43)/.20))
        cola = salida-(salida-altura)*float(suave((t-2.75)/.16))
        visible = cola-cabeza
        if visible > 3:
            u = np.linspace(0, 1, 80)
            yy = cola-visible*u
            onda = (1.45*np.sin(11*u-14*t)+1.04*np.sin(19*u-24*t))*u
            radio = (4.6-2.1*u+.73*np.sin(14*u-18*t))*(.45+.55*min(1., visible/100))
            for signo in (-1, 1):
                xx = x+onda+signo*radio
                zz = z+1.42*np.sin(8*u-16*t)*u
                guias.append(marca(np.column_stack((xx, yy, zz)), f'chorro_{signo}'))
        if t >= .63:
            radio = float(np.interp(altura-y_vaso, [16.8, 43, 69, 95, 133], [28, 34.6, 38, 41, 45.8]))
            pulso = float(suave((t-.63)/.17)*(1-suave((t-2.86)/.23)))
            guias.append(arco(x, altura, z, radio, .03, 2*np.pi+.03, 'nivel', 1.15*pulso, 25*t))
            for i, edad in enumerate(((t-.63)*3.3%1, ((t-.63)*3.3-.52)%1)):
                if .08 < edad < .90 and pulso > .075:
                    theta = .4+i*2.73+1.48*edad
                    guias.append(arco(x, altura+1.1, z, 4+edad*(radio-6), theta,
                                      theta+2.15*(.82-.35*edad)*pulso, f'onda_{i}', .53, 30*t))
            # Dos lenguas de la corona nacen del impacto. Se reducen al formarse la poza.
            golpe = (1-suave((t-.76)/.72)) * suave((t-.62)/.11) * (1-suave((t-2.76)/.12))
            if golpe > .04:
                u = np.linspace(0, 1, 43)
                for i, (sig, angulo) in enumerate(((-1, -.12), (1, .48))):
                    fase = (6.2*(t-.63)+.28*i)%1
                    ro = 5+u*(9+9*fase)
                    alto = (13+18*np.sin(np.pi*fase))*golpe
                    yy = altura+u**1.18*alto
                    xx, zz = x+sig*ro*np.cos(angulo), z+ro*np.sin(angulo)
                    ida = np.column_stack((xx, yy, zz))
                    regresa = ida[1:-1][::-1].copy()
                    regresa[:, 0] += sig*3*np.sin(np.pi*u[1:-1][::-1])
                    guias.append(marca(np.vstack((ida, regresa)), f'salpicadura_{i}', True))
                    if .19 < fase < .70:
                        guias.append(arco(x+sig*(17+4*fase), altura+alto+7-11*fase, z+4, 1.9,
                                          0, 2*np.pi, f'gota_{i}'))
        return activa, altura, visible, guias

    def escena(t):
        abierta, _, _, guias = dibujar_agua(t)
        extras = [vaso]
        if guias:
            extras.append(Lineas('efecto_agua', guias))
        return plano, [*base, brazo(palanca, -21*abierta, pivote)], extras

    def medir(fin):
        tiempos = np.linspace(0, fin, round(240*fin)+1)
        datos = [(float(t), *dibujar_agua(t)[:3]) for t in tiempos]
        tabla = np.asarray(datos)
        assert np.diff(tabla[:, 2]).min() > -1e-8 and tabla[-1, 3] < 1e-8
        assert salida > y_vaso+132.8 > tabla[:, 2].max()
        return dict(instantes=len(tabla), subida_mm=float(np.ptp(tabla[:, 2])),
                    margen_al_borde_mm=float(y_vaso+132.8-tabla[:, 2].max()),
                    altura_boca_vaso_mm=float(y_vaso+132.8), altura_salida_grifo_mm=float(salida),
                    apoyo_vaso_mm=float(vaso.vertices[:, 1].min()*ESCALA-y_vaso),
                    max_longitud_chorro_mm=float(tabla[:, 3].max()),
                    columnas=['s', 'apertura_normalizada', 'nivel_y_mm', 'longitud_chorro_mm'], datos=tabla.tolist())

    return escena, medir


def vapor(cuadro):
    modelo = cocina()
    taza = grupo(modelo, 'taza_1')
    x, z = modelo.plano['servicios'][0]['taza']
    tapa = taza[0].vertices[:, 1].max()*ESCALA
    piezas = [*grupo(modelo, 'mesa'), *grupo(modelo, 'plato_1'), *taza, *grupo(modelo, 'mueble')]
    plano = plano_fijo([x+632, tapa+545, z-1020], [x+16, tapa+73, z], 27, cuadro)
    plano['mueble_xz'] = modelo.plano['mueble_xz']
    te = Lineas('te_superficie', [arco(x, tapa-12, z, 43, .08, 2.83, 'superficie_te')])
    nacimientos = (0., .47, .91, 1.39, 1.91, 2.35, 2.83)
    vida = 1.19

    def volutas(t):
        guias = []
        for i, origen in enumerate(nacimientos):
            edad = (t-origen)/vida
            if not 0.015 < edad < 1.:
                continue
            u = np.linspace(0, 1, 100)
            lado = [-1, 1, 1, -1][i%4]
            alto = 68*suave(edad/.51)+25*edad
            y = tapa+2+119*edad**1.53+alto*u
            angulo = 6.2*u-3.1*edad+i*.69
            comba = (7+13*edad)*(u+.26)*np.sin(angulo)+10*lado*u**2
            giro = (7+10*edad)*np.cos(angulo)*u
            eje = x+lado*(12+33*edad)+comba
            ancho = (2+3*edad)*np.sin(np.pi*u)**.8
            principal = np.column_stack((eje-ancho, y, z+giro))
            segunda = np.column_stack((eje+ancho, y, z+giro+2.6*np.sin(np.pi*u)))
            fin = max(12, int(100*(1-.56*suave((edad-.68)/.30))))
            guias.append(marca(principal[:fin], f'voluta_{i}_curva'))
            if edad > .13:
                guias.append(marca(segunda[8:max(14, fin-16)], f'voluta_{i}_corte'))
            if edad > .58:
                corte = min(94, fin+11)
                guias.append(marca(principal[corte:], f'voluta_{i}_cola_corte'))
        return guias

    def escena(t):
        guias = volutas(t)
        extras = [te]
        if guias:
            extras.append(Lineas('efecto_vapor', guias))
        return plano, piezas, extras

    def medir(fin):
        puntos = [g.puntos for t in np.linspace(0, fin, 241) for g in volutas(t)]
        alturas = np.vstack(puntos)[:, 1]*ESCALA-tapa
        assert alturas.min() > 0
        return dict(volutas_emitidas=len(nacimientos), margen_min_sobre_labio_mm=float(alturas.min()),
                    altura_max_sobre_labio_mm=float(alturas.max()), nacimientos_s=nacimientos,
                    duracion_individual_s=vida, apoyo_taza_mm=float(taza[0].vertices[:, 1].min()*ESCALA
                         -grupo(modelo, 'mesa')[0].vertices[:, 1].max()*ESCALA))

    return escena, medir
