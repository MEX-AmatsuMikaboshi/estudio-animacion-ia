"""Caídas desde la misma altura sobre dos cojines iguales."""
from copy import copy
from dataclasses import replace
from types import SimpleNamespace

import numpy as np

from cama import ESCALA, bloque, curva, plano_fijo
from tela import Tela
from apoyos import HZ, apoyo, claves, distancia_a_huella, instantes, tinta

TIEMPOS_LIBRO = [0, .18, .33, .43, .49, .61, .78, 1.03, 1.29]
LIBRO = claves(TIEMPOS_LIBRO, [(420, -8, 0), (420, -8, 0), (325, -6, 0), (115, -4, 0),
                              (0, -2, 0), (0, 0, 58), (0, 0, 36), (0, 0, 44), (0, 0, 42)])
TIEMPOS_PAPEL = [0, .18, .42, .68, .95, 1.22, 1.48, 1.75, 2.02, 2.16, 2.30, 2.50]
# Aire bajo la primera esquina, desplazamiento lateral, inclinación y ondulación.
PAPEL = claves(TIEMPOS_PAPEL, [(420, -22, -11, 12), (420, -22, -11, 12), (374, 39, 34, 27),
                              (314, 75, 4, 23), (258, 22, -28, 26), (222, -53, -9, 15),
                              (168, -75, 31, 24), (125, -12, 20, 20), (46, 48, -18, 17),
                              (0, 55, -11, 15), (0, 61, -6, 11), (0, 67, 0, 0)])
HUELLA_I = (-359., 0., 204., 202.)
HUELLA_D = (384., 0., 245., 202.)
ALTURA_BANCA = 410.
ALTURA_COJIN = 123.


def giro(angulo_hoja, rumbo):
    c, s = np.cos(np.deg2rad([angulo_hoja, rumbo])), np.sin(np.deg2rad([angulo_hoja, rumbo]))
    ladeo = np.array([[c[0], s[0], 0], [-s[0], c[0], 0], [0, 0, 1]])
    yaw = np.array([[c[1], 0, s[1]], [0, 1, 0], [-s[1], 0, c[1]]])
    return ladeo @ yaw


def marcas_libro():
    tapa = [curva(np.array([[-64, 51.1, 83], [74, 51.1, 83], [74, 51.1, 124], [-64, 51.1, 124]])/ESCALA,
                  "junta_recuadro", True, "arista")]
    tapa += [curva(np.array([[-100+k, 51.1, -133], [-100+k, 51.1, 133]])/ESCALA,
                   f"junta_lomo_{k}", False, "arista") for k in (0, 6)]
    paginas = []
    for i, y in enumerate((13, 21, 33, 41)):
        paginas += [curva(np.array([[-97+i*3, y, -148.2], [96-i*5, y, -148.2]])/ESCALA,
                          f"pagina_corte_{i}", False, "arista"),
                    curva(np.array([[111.2, y+.8, -128+i*5], [111.2, y+.8, 137-i*4]])/ESCALA,
                          f"pagina_lado_{i}", False, "arista")]
    return [bloque("libro_tapa_inferior", [0, 2.5, 0], [232, 5, 305], 1.8, ESCALA),
            bloque("libro_paginas", [0, 25, 0], [222, 40, 296], 2.4, ESCALA, paginas),
            bloque("libro_tapa_superior", [0, 48, 0], [232, 6, 305], 2.1, ESCALA, tapa)]


def mover(p, matriz, traslado):
    q = copy(p)
    q.vertices = p.vertices @ matriz + traslado/ESCALA
    q.triangulos = p.triangulos @ matriz + traslado/ESCALA

    def guias(vista):
        local = SimpleNamespace(ojo=(vista.ojo-traslado/ESCALA) @ matriz.T)
        return [replace(g, puntos=g.puntos @ matriz + traslado/ESCALA) for g in p.guias(local)]

    q.guias = guias
    return q


def preparar(cuadro):
    libro = marcas_libro()
    libro_local = np.vstack([p.vertices for p in libro])*ESCALA
    y0 = ALTURA_BANCA + ALTURA_COJIN
    u, w = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(-1, 1, 11))
    mesa = [bloque("mesa_tabla", [0, ALTURA_BANCA-20, 0], [1556, 40, 607], 13, ESCALA)]
    mesa += [bloque(f"mesa_pata_{i}", [x, (ALTURA_BANCA-40)/2, z],
                     [58, ALTURA_BANCA-40, 64], 7, ESCALA)
             for i, (x, z) in enumerate((x, z) for x in (-685, 685) for z in (-231, 231))]

    def pose_libro(t):
        aire, inclinacion, baja = LIBRO(t)
        matriz = giro(inclinacion, 9.)
        libre = libro_local @ matriz
        coloca = np.array([HUELLA_I[0], y0-baja+aire-libre[:, 1].min(), 0.])
        return matriz, coloca, libre+coloca, baja

    def pose_papel(t):
        aire, deriva, angulo, flexion = PAPEL(t)
        fase = 5.2*min(t, 2.5)
        y = flexion*(.55*np.sin(2.7*u-fase+.55*w) + .5*w**4*(.5+u**2))
        local = np.stack((104*u, y, 142*w), axis=-1)
        c, s = np.cos(np.deg2rad(angulo)), np.sin(np.deg2rad(angulo))
        dx = local[:, :, 0]*c-local[:, :, 1]*s
        malla = local @ giro(angulo, -8.)
        malla += [HUELLA_D[0]-17+deriva, y0+aire-malla[:, :, 1].min(), 0.]
        return malla, float(np.diff(dx, axis=1).min())

    def escena(t):
        matriz, coloca, _, baja = pose_libro(t)
        piezas = [mover(p, matriz, coloca) for p in libro]
        hoja, _ = pose_papel(t)
        papel = Tela("papel", hoja, (), ESCALA)
        izquierda = apoyo("cojin_libro", [-371, ALTURA_BANCA, 0], 670, 543, ALTURA_COJIN, HUELLA_I, baja)
        derecha = apoyo("cojin_papel", [371, ALTURA_BANCA, 0], 670, 543, ALTURA_COJIN, HUELLA_D, 0.)
        return [*mesa, izquierda, derecha, *piezas, papel], []

    def medir(fin):
        datos = []
        for t in instantes(fin, [*TIEMPOS_LIBRO, *TIEMPOS_PAPEL]):
            _, _, libro_v, baja = pose_libro(t)
            hoja, tramo_min = pose_papel(t)
            papel = hoja.reshape(-1, 3)
            sep_libro = libro_v[:, 1].min()-(y0-baja)
            sep_papel = papel[:, 1].min()-y0
            huella_libro = distancia_a_huella(libro_v, HUELLA_I)
            huella_papel = distancia_a_huella(papel, HUELLA_D)
            datos.append([t, sep_libro, sep_papel, baja, huella_libro, huella_papel, tramo_min,
                          papel[:, 0].min()-libro_v[:, 0].max()])
        a = np.array(datos)
        assert a[:, 1:3].min() > -1e-7 and a[:, 4:].min() > 0
        return dict(instantes=len(a), frecuencia_hz=HZ, penetraciones=0, altura_inicial_mm=420,
                    caida_libro_s=.49-.18, caida_papel_s=2.16-.18, primer_contacto_libro_s=.49,
                    primer_contacto_papel_s=2.16, hundimiento_maximo_mm=float(a[:, 3].max()),
                    hundimiento_final_mm=float(a[-1, 3]), holgura_minima_mm=float(a[:, 1:3].min()),
                    margen_minimo_huella_mm=float(a[:, 4:6].min()),
                    margen_malla_papel_mm=float(a[:, 6].min()), distancia_lateral_min_mm=float(a[:, 7].min()),
                    columnas=["s", "separacion_libro_mm", "separacion_papel_mm", "hundimiento_mm",
                              "margen_libro_mm", "margen_papel_mm", "avance_x_min_papel_mm", "separacion_x_mm"],
                    datos=a.tolist())

    plano = plano_fijo([1060, 1280, -2590], [0, 473, 0], 49, cuadro)
    return plano, escena, tinta, medir
