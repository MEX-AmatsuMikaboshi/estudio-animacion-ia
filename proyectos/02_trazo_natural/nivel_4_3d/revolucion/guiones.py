"""Perfiles de los tres objetos de T26. Las medidas son de diseño, en unidades del guion."""
import numpy as np
from scipy.interpolate import PchipInterpolator


def pared(controles, muestras):
    h, r = np.asarray(controles, float).T
    y = np.unique(np.r_[np.linspace(h[0], h[-1], muestras), h])
    return np.column_stack((PchipInterpolator(h, r)(y), y)).round(8).tolist()


def recipiente(exterior, interior, muestras, fondo):
    fuera = pared(exterior, muestras)
    dentro = pared(interior, muestras - 6)[::-1]
    p = [[0, 0]] + fuera + dentro + [[0, fondo]]
    anillos = dict(base=1, boca_exterior=len(fuera), boca_interior=len(fuera) + 1,
                   fondo_interior=len(p) - 2)
    return p, anillos


def florero():
    return recipiente([(0, .39), (.12, .47), (.35, .65), (.68, .72), (.98, .68),
                       (1.28, .56), (1.64, .34), (1.97, .29), (2.16, .31), (2.32, .37)],
                      [(.19, .33), (.37, .55), (.69, .63), (.97, .59), (1.30, .46),
                       (1.66, .26), (1.97, .21), (2.16, .23), (2.32, .29)], 24, .19)


def vaso():
    return recipiente([(0, .43), (.07, .46), (.27, .48), (.91, .55), (1.66, .65)],
                      [(.21, .36), (.29, .39), (.93, .48), (1.66, .575)], 16, .21)


def foco():
    casquillo = [[0, 0], [.19, 0], [.28, .08], [.33, .16], [.33, .43], [.36, .45],
                 [.36, .56], [.33, .59], [.28, .64]]
    vidrio = pared([(.64, .28), (.85, .30), (1.04, .39), (1.22, .52), (1.48, .69),
                    (1.72, .74)], 20)
    theta = np.linspace(np.pi / 2, 0, 20)[1:]
    corona = np.column_stack((.74 * np.sin(theta), 1.72 + .71 * np.cos(theta))).round(8).tolist()
    return casquillo + vidrio[1:] + corona, dict(base=1, aro_base=3, aro_alto=5, union_vidrio=8)


OBJETOS = {"florero": (florero, 2601), "vaso": (vaso, 2602), "foco": (foco, 2603)}


def guion(nombre):
    perfil, semilla = OBJETOS[nombre]
    puntos, anillos = perfil()
    return dict(modo="3d", semilla=semilla, camara=dict(vuelta=24, altura=0, distancia=4.4),
                piezas=[dict(nombre=nombre, figura="revolución", perfil=puntos, anillos=anillos)])
