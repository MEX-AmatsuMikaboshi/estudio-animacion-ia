"""Audita la profundidad por rayos 3D y por triángulos proyectados."""
import numpy as np

from profundidad import Auditoria

MARGEN = 1e-6
BALDOSA = 12


def cruz(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


class Triangulos:
    def __init__(self, malla, vista):
        n = len(malla)
        puntos = malla.reshape(-1, 3)
        pantalla = vista.proyectar(puntos).reshape(n, 3, 2)
        self.minimos, self.maximos = pantalla.min(1), pantalla.max(1)
        self.minimo, self.maximo = self.minimos.min(0), self.maximos.max(0)
        self.ojo = vista.ojo
        self.pantalla = pantalla
        self.z_inversa = 1. / vista.a_camara(puntos)[:, 2].reshape(n, 3)
        a, b, c = malla.transpose(1, 0, 2)
        ab, ac, ao = b - a, c - a, self.ojo - a
        opuesta = np.cross(ao, ab)
        self.det = np.cross(ac, ab)
        self.u = np.cross(ac, ao)
        self.v = opuesta
        self.t = np.einsum("ij,ij->i", ac, opuesta)
        self.cache = {}

    def profundidad(self, p, xy, z):
        rt = np.full(len(p), -np.inf)
        pt = rt.copy()
        mosaico = np.floor(xy / BALDOSA).astype(int)
        for fila in np.unique(mosaico, axis=0):
            clave = tuple(fila)
            if clave not in self.cache:
                lo, hi = fila * BALDOSA, (fila + 1) * BALDOSA
                caras = np.all((self.minimos <= hi + 1e-8) & (self.maximos >= lo - 1e-8), axis=1)
                self.cache[clave] = np.flatnonzero(caras)
            j = self.cache[clave]
            if not len(j):
                continue
            i = np.flatnonzero(np.all(mosaico == fila, axis=1))
            d = p[i] - self.ojo
            det = np.einsum("ik,jk->ij", d, self.det[j])
            valido = np.abs(det) > 1e-12
            r = np.divide(1., det, out=np.zeros_like(det), where=valido)
            u = np.einsum("ik,jk->ij", d, self.u[j]) * r
            v = np.einsum("ik,jk->ij", d, self.v[j]) * r
            t = self.t[j] * r
            dentro = valido & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1. + 1e-9) & (t > 0.)
            rt[i] = np.max(np.where(dentro, z[i, None] * (1. - t), -np.inf), axis=1)

            a, b, c = self.pantalla[j].transpose(1, 0, 2)
            ab, ac = b - a, c - a
            d = xy[i, None] - a
            area = cruz(ab, ac)
            valido = np.abs(area) > 1e-11
            area_segura = np.where(valido, area, 1.)
            u, v = cruz(d, ac) / area_segura, cruz(ab, d) / area_segura
            w = 1. - u - v
            za, zb, zc = self.z_inversa[j].T
            inv = w * za + u * zb + v * zc
            dentro = valido & (u >= -1e-9) & (v >= -1e-9) & (w >= -1e-9) & (inv > 0.)
            inv = np.where(dentro, inv, 1.)
            pt[i] = np.max(np.where(dentro, z[i, None] - 1. / inv, -np.inf), axis=1)
        return rt, pt


class ExamenVisibilidad(Auditoria):
    def __init__(self, vista, solidos):
        super().__init__(vista, solidos)
        self.empates = dict(guias=0, tinta=0)

    def libres(self, puntos, origen, dominio, omitir=()):
        xy = self.vista.proyectar(puntos)
        z = self.vista.a_camara(puntos)[:, 2]
        libre = np.ones(len(puntos), bool)
        for nombre, malla in self.solidos.items():
            if nombre in omitir:
                continue
            candidatos = np.all((xy >= malla.minimo - 1e-8) & (xy <= malla.maximo + 1e-8), axis=1)
            if not candidatos.any():
                continue
            rayos, papel = malla.profundidad(puntos[candidatos], xy[candidatos], z[candidatos])
            delante = rayos > MARGEN
            control = papel > MARGEN
            empate = ~delante & ~control & ((np.abs(rayos) <= MARGEN) | (np.abs(papel) <= MARGEN))
            empate |= (np.abs(rayos - MARGEN) < 1e-10) & (np.abs(papel - MARGEN) < 1e-10)
            diferencia = (delante != control) & ~empate
            self.empates[dominio] += int(empate.sum())
            self.muestras[dominio] += len(rayos) - int(empate.sum())
            self.desacuerdos[dominio] += int(diferencia.sum())
            if diferencia.any():
                raise AssertionError((dominio, origen, nombre, rayos[diferencia][:5], papel[diferencia][:5]))
            tapados = int(delante.sum())
            if tapados:
                clave = f"{nombre}>{origen}"
                self.tapados[dominio][clave] = self.tapados[dominio].get(clave, 0) + tapados
            libre[candidatos] &= ~delante
        return libre
