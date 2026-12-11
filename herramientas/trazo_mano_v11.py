"""T12. La mano v10 en CPU, con el ritmo de un recorrido humano parecido."""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trazo_mano_v10 import ManoV10

BANCO = (Path(__file__).resolve().parents[1] / "proyectos/02_trazo_natural/"
         "nivel_2_figuras/descarrilados/perfiles_entrenamiento.npz")


def recorrido(a):
    """Distancia relativa y descripción del largo y los giros en cuatro cuartos."""
    xy = a[:, :2]
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    if s[-1] < 1e-8 or len(a) < 3:
        return None
    longitud = s[-1]
    s /= longitud
    # Una fracción de índice distingue puntos quietos consecutivos en la misma posición.
    u = .99 * s + .01 * np.linspace(0., 1., len(a))
    q = np.linspace(0., 1., 18)
    puntos = np.column_stack([np.interp(q, s, coord) for coord in xy.T])
    v = np.diff(puntos, axis=0)
    ang = np.arctan2(v[:, 1], v[:, 0])
    giros = np.abs(np.diff(np.unwrap(ang))).reshape(4, 4).sum(axis=1)
    return u, np.r_[np.log(longitud), np.log1p(giros)]


class Perfiles:
    def __init__(self, ruta=BANCO):
        with np.load(ruta) as z:
            self.inicios = z["inicios"]
            self.perfiles = z["perfiles"]
            self.arbol = cKDTree(z["descriptores"])

    def aplicar(self, a, peso):
        r = recorrido(a)
        if r is None or a[-1, 2] <= a[0, 2]:
            return a
        u, descriptor = r
        _, k = self.arbol.query(descriptor)
        arco, tiempo = self.perfiles[self.inicios[k]:self.inicios[k+1]].T
        b = a.copy()
        duracion = a[-1, 2] - a[0, 2]
        humano = a[0, 2] + duracion * np.interp(u, arco, tiempo)
        b[:, 2] += peso * (humano - a[:, 2])
        b[[0, -1], 2] = a[[0, -1], 2]
        if not np.all(np.diff(b[:, 2]) > 0):
            raise ValueError("El perfil produjo intervalos no positivos.")
        return b


class ManoV11(ManoV10):
    def __init__(self, peso, dev=None, ruta=None):
        super().__init__(dev=dev, ruta=ruta)
        if not 0 <= peso <= 1:
            raise ValueError("El peso debe estar entre cero y uno.")
        self.peso = peso
        self.perfiles = Perfiles()

    def dibujar(self, guias, **opciones):
        base = super().dibujar(guias, **opciones)
        return [self.perfiles.aplicar(a, self.peso) for a in base]
