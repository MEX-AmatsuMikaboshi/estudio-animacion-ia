"""Superficies blandas con una zona plana de contacto rodeada por el hundimiento."""
import numpy as np
from scipy.interpolate import PchipInterpolator

from cama import ESCALA, Superficie, curva, rectangulo_redondo
from trazo_tinta_digital import Peso

HZ = 240


def claves(tiempos, valores):
    curva_t = PchipInterpolator(tiempos, valores, axis=0)
    return lambda t: curva_t(np.clip(t, tiempos[0], tiempos[-1]))


def instantes(fin, claves_s=()):
    return np.unique(np.r_[np.arange(round(fin*HZ)+1)/HZ, claves_s])


def aro(x, y, z, medio_x, medio_z, radio):
    xz = rectangulo_redondo(medio_x, medio_z, radio, z)
    return np.column_stack((xz[:, 0]+x, np.full(len(xz), y), xz[:, 1]))


def apoyo(nombre, centro, ancho, fondo, alto, huella, hundimiento):
    x, y, z = centro
    xh, zh, wx, wz = huella
    w, d = ancho/2, fondo/2
    r = min(72., ancho*.12, fondo*.12)
    perfiles = [(0., .62), (.07, .36), (.25, .06), (.49, 0.), (.70, .05), (.90, .23), (1., .57)]
    aros = [aro(x, y+alto*f, z, w-r*costado, d-r*costado, r*(1-.48*costado))
            for f, costado in perfiles]
    fondo_plano = np.tile([x, y, z], (len(aros[0]), 1))
    tapa = aro(xh, y+alto-hundimiento, zh, wx, wz, 25)
    cima = np.tile([xh, y+alto-hundimiento, zh], (len(aros[0]), 1))
    pespuntes = [curva(aros[i]/ESCALA, f"junta_{nombre}_{i}", sub="arista") for i in (1, 5)]
    # Líneas de tensión sobre las caras reales del borde de la depresión.
    fuerza = np.clip(hundimiento/38, 0, 1)
    if fuerza > .035:
        for i, mitad in ((1, .29), (7, .42), (10, .24), (15, .33), (19, .42), (22, .32), (25, .31)):
            base = tapa[i]
            medio = .52*aros[-1][i] + .48*aros[-1][(i+1) % len(tapa)]
            puntos = np.stack((base, base + fuerza*.35*(aros[-1][i]-base),
                               base + fuerza*mitad*(medio-base)))
            pespuntes.append(curva(puntos/ESCALA, f"pliegue_{nombre}_{i}", False, "arista"))
    return Superficie(nombre, [a/ESCALA for a in [fondo_plano, *aros, tapa, cima]], pespuntes)


def distancia_a_huella(vertices, huella, radio=25.):
    # Rectángulo interior de la meseta. Las caras también quedan dentro por convexidad.
    x, z, w, d = huella
    return float(np.min([w-radio-np.max(abs(vertices[:, 0]-x)),
                         d-radio-np.max(abs(vertices[:, 2]-z))]))


def tinta(nombre, linea, tamaño):
    guia = linea.extra["nombre"]
    if guia.startswith(("pliegue", "junta", "pagina", "presilla")):
        return Peso(1.23 if guia.startswith("junta") else .87, True, .20)
    if nombre.startswith(("ventana", "mesa", "cama_", "marco", "suelo")):
        return Peso(1.52, False, .22)
    return Peso(2.42, False, .30)
