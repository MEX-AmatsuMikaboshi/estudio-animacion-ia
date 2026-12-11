"""Dos comprobaciones del tapado de una curva por superficies trianguladas."""
import numpy as np

MARGEN = .0015


def cruz2(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


class Rayos:
    """Recorta en 3D por el primer cruce de cada rayo con las caras de la malla."""

    def __init__(self, triangulos, ojo):
        a, b, c = triangulos.transpose(1, 0, 2)
        ab, ac, ao = b - a, c - a, ojo - a
        cruz = np.cross(ao, ab)
        self.ojo = ojo
        self.det = np.cross(ac, ab)
        self.u = np.cross(ac, ao)
        self.v = cruz
        self.t = np.einsum("ij,ij->i", ac, cruz)

    def libres(self, puntos):
        libres = np.empty(len(puntos), dtype=bool)
        for i in range(0, len(puntos), 64):
            d = puntos[i:i + 64] - self.ojo
            det = np.einsum("ik,jk->ij", d, self.det)
            inv = np.divide(1, det, out=np.zeros_like(det), where=np.abs(det) > 1e-12)
            u = np.einsum("ik,jk->ij", d, self.u) * inv
            v = np.einsum("ik,jk->ij", d, self.v) * inv
            t = self.t * inv
            cruza = (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-9) & (t < 1 - MARGEN)
            libres[i:i + 64] = ~cruza.any(axis=1)
        return libres


class CarasProyectadas:
    """Comprueba en 2D con coordenadas baricéntricas y profundidad recíproca."""

    def __init__(self, triangulos, vista):
        self.vista = vista
        q = triangulos.reshape(-1, 3)
        z = vista.a_camara(q)[:, 2]
        t = vista.proyectar(q).reshape(-1, 3, 2)
        a, b, c = t.transpose(1, 0, 2)
        self.a, self.ab, self.ac = a, b - a, c - a
        self.z_inversa = (1 / z).reshape(-1, 3)
        self.minimo = t.min(1)
        self.maximo = t.max(1)
        self.denom = cruz2(self.ab, self.ac)

    def libres(self, puntos):
        xy = self.vista.proyectar(puntos)
        z = self.vista.a_camara(puntos)[:, 2]
        bloques = np.floor(xy / 24).astype(int)
        libres = np.ones(len(puntos), bool)
        for bloque in np.unique(bloques, axis=0):
            indices = np.flatnonzero(np.all(bloques == bloque, axis=1))
            area = xy[indices]
            caras = np.all(self.minimo <= area.max(0) + 1e-9, axis=1)
            caras &= np.all(self.maximo >= area.min(0) - 1e-9, axis=1) & (np.abs(self.denom) > 1e-11)
            if not caras.any():
                continue
            p = area[:, None] - self.a[caras]
            u = cruz2(p, self.ac[caras]) / self.denom[caras]
            v = cruz2(self.ab[caras], p) / self.denom[caras]
            w = 1 - u - v
            za, zb, zc = self.z_inversa[caras].T
            cerca = w * za + u * zb + v * zc > 1 / ((1 - MARGEN) * z[indices, None])
            dentro = (u >= -1e-9) & (v >= -1e-9) & (w >= -1e-9)
            libres[indices] = ~(cerca & dentro).any(axis=1)
        return libres
