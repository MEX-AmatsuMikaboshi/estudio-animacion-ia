"""Perfil radial cerrado, silueta en perspectiva y recorte de un sólido de revolución."""
from collections import defaultdict
from dataclasses import dataclass

import numpy as np


VUELTA = 2 * np.pi
MARGEN = 0.001
EPS = 1e-9
TOL_ALTURA = 1e-12


def validar_perfil(datos):
    """El perfil empieza y acaba sobre su eje. El cierre axial es implícito."""
    if not isinstance(datos, list) or not 3 <= len(datos) <= 128:
        raise ValueError("da entre 3 y 128 puntos [radio, altura] en 'perfil'.")
    try:
        p = np.asarray(datos, dtype=float)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("cada punto del perfil debe tener un radio y una altura numéricos.") from None
    if p.shape != (len(datos), 2) or not np.isfinite(p).all():
        raise ValueError("cada punto del perfil debe tener un radio y una altura finitos.")
    r, h = p.T
    if r[0] != 0 or r[-1] != 0 or (r[1:-1] <= 0).any():
        raise ValueError("solo el primero y el último punto deben tener radio 0.")
    if h.min() != 0 or h[0] != 0 or not .05 <= h.max() <= 20 or not .025 <= r.max() <= 10:
        raise ValueError("parte de altura 0 y usa un alto y un diámetro de 0,05 a 20.")
    segmentos = np.diff(p, axis=0)
    if h[-1] <= 0 or np.any(np.linalg.norm(segmentos, axis=1) < 1e-6):
        raise ValueError("termina por encima de la base y separa los puntos consecutivos.")
    ii, jj = np.triu_indices(len(p) - 1, k=2)
    a, b, c, d = p[ii], p[ii + 1], p[jj], p[jj + 1]

    def lado(u, v):
        return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]

    cajas = ((np.maximum(a, b) >= np.minimum(c, d)) & (np.maximum(c, d) >= np.minimum(a, b))).all(1)
    cruces = (lado(b - a, c - a) * lado(b - a, d - a) <= 0) & (lado(d - c, a - c) * lado(d - c, b - c) <= 0)
    antes, despues = segmentos[:-1], segmentos[1:]
    retrocesos = (np.abs(lado(antes, despues)) < 1e-14) & (np.sum(antes * despues, axis=1) < 0)
    if np.any(cajas & cruces) or retrocesos.any():
        raise ValueError("el perfil se cruza o vuelve sobre sí mismo.")
    return p


def bandas(perfil):
    """Cada intervalo de altura contiene cero o más capas radiales de material."""
    alturas = np.unique(perfil[:, 1])
    r, h = perfil.T
    for baja, alta in zip(alturas[:-1], alturas[1:]):
        j = np.flatnonzero((np.minimum(h[:-1], h[1:]) <= baja) &
                           (np.maximum(h[:-1], h[1:]) >= alta))
        lado = (r[j + 1] - r[j]) / (h[j + 1] - h[j])
        radio = r[j, None] + lado[:, None] * (np.array([baja, alta]) - h[j, None])
        radio = radio[np.argsort(radio.mean(1))]
        capas = np.vstack(([[0., 0.]], radio)) if baja < h[-1] else radio
        for interior, exterior in capas.reshape(-1, 2, 2):
            yield baja, alta, interior, exterior


def tramo_vertical(ojo, destinos, baja, alta):
    """Acota el rayo a una banda y al recorrido anterior al punto de prueba."""
    d = destinos - ojo
    paralelo = abs(d[:, 1]) < 1e-13
    raiz = np.array([baja, alta]) - ojo[1]
    limites = raiz / np.where(paralelo, 1., d[:, 1])[:, None]
    inicio = np.maximum(0., limites.min(1))
    fin = np.minimum(1 - MARGEN, limites.max(1))
    inicio[paralelo] = 0
    fin[paralelo] = 1 - MARGEN if baja + TOL_ALTURA < ojo[1] < alta - TOL_ALTURA else 0
    i = np.flatnonzero(fin - inicio > 1e-12)
    a = ojo + d[i] * inicio[i, None]
    b = ojo + d[i] * fin[i, None]
    return i, a, b


def radios(a, b, baja, alta, pared):
    u = (np.column_stack((a[:, 1], b[:, 1])) - baja) / (alta - baja)
    return pared[0] + u * (pared[1] - pared[0])


def coeficientes(a, b, radio):
    xz = a[:, [0, 2]]
    dxz = b[:, [0, 2]] - xz
    r = radio[:, 0]
    dr = radio[:, 1] - r
    return (np.sum(dxz * dxz, axis=1) - dr ** 2,
            2 * (np.sum(xz * dxz, axis=1) - r * dr),
            np.sum(xz * xz, axis=1) - r ** 2)


def raices(a, b, c):
    """Eventos de entrada o salida en la pared, acotados al tramo [0, 1]."""
    cuadratica = abs(a) > 1e-13
    disc = b * b - 4 * a * c
    q = -.5 * (b + np.copysign(np.sqrt(np.maximum(0, disc)), b))
    hay = cuadratica & (disc > 0) & (abs(q) > 1e-30)
    x = np.divide(q, a, out=np.zeros_like(a), where=hay)
    y = np.divide(c, q, out=np.zeros_like(a), where=hay)
    np.divide(-c, b, out=x, where=~cuadratica & (abs(b) > 1e-13))
    return np.clip(np.column_stack((x, y)), 0, 1)


def material(a, b, exterior, interior):
    out = coeficientes(a, b, exterior)
    in_ = coeficientes(a, b, interior)
    out = (out[0], out[1], out[2] + EPS)
    in_ = (in_[0], in_[1], in_[2] - EPS)
    eventos = np.column_stack((np.zeros(len(a)), raices(*out), raices(*in_), np.ones(len(a))))
    eventos.sort(axis=1)
    u = (eventos[:, 1:] + eventos[:, :-1]) / 2

    def evaluar(coefs):
        x, y, z = (c[:, None] for c in coefs)
        return (x * u + y) * u + z

    sin_agujero = (interior == 0).all(1)
    return np.any((evaluar(out) < 0) & ((evaluar(in_) > 0) | sin_agujero[:, None]), axis=1)


@dataclass
class Curva:
    nombre: str
    puntos: np.ndarray
    silueta: bool


class Solido:
    def __init__(self, perfil, anillos, figura):
        self.perfil = perfil
        self.anillos = anillos
        self.figura = figura
        self.base = figura.c - figura.R[:, 1] * figura.tam[1] / 2
        self.bandas = list(bandas(perfil))

    def local(self, puntos):
        return (puntos - self.base) @ self.figura.R

    def mundo(self, puntos):
        return puntos @ self.figura.R.T + self.base

    def cortes_en_altura(self, altura):
        """En la unión horizontal de dos bandas, material adentro en ambos lados."""
        inferiores, superiores = [], []
        for baja, alta, interior, exterior in self.bandas:
            if abs(alta - altura) <= TOL_ALTURA:
                inferiores.append((interior[1], exterior[1]))
            if abs(baja - altura) <= TOL_ALTURA:
                superiores.append((interior[0], exterior[0]))
        for i, e in inferiores:
            for j, f in superiores:
                dentro, fuera = max(i, j), min(e, f)
                if dentro < fuera:
                    yield dentro, fuera

    def libres(self, puntos, ojo):
        ojo, puntos = self.local(ojo), self.local(puntos)
        libres = np.ones(len(puntos), bool)
        for baja, alta, interior, exterior in self.bandas:
            pendientes = np.flatnonzero(libres)
            i, a, b = tramo_vertical(ojo, puntos[pendientes], baja, alta)
            if len(i):
                r = radios(a, b, baja, alta, exterior)
                hueco = radios(a, b, baja, alta, interior)
                libres[pendientes[i[material(a, b, r, hueco)]]] = False
        paralelas = np.flatnonzero(libres & (abs(puntos[:, 1] - ojo[1]) < 1e-13))
        if len(paralelas):
            a = np.broadcast_to(ojo, (len(paralelas), 3))
            b = ojo + (puntos[paralelas] - ojo) * (1 - MARGEN)
            for r0, r1 in self.cortes_en_altura(ojo[1]):
                pared = np.full((len(paralelas), 2), r1)
                hueco = np.full_like(pared, r0)
                libres[paralelas[material(a, b, pared, hueco)]] = False
        return libres

    def curvas(self, ojo):
        """Une generatrices tangentes y arcos entre las caras que cambian de lado."""
        ojo = self.local(ojo)
        alcance = np.hypot(ojo[0], ojo[2])
        rumbo = np.arctan2(ojo[2], ojo[0])
        r, h = self.perfil.T
        dr, dh = np.diff(r), np.diff(h)
        a = dh * alcance
        b = dh * r[:-1] + dr * (ojo[1] - h[:-1])
        amplitud = np.divide(b, a, where=abs(a) > 1e-14, out=np.full_like(a, np.inf))
        raices_theta = {}
        aristas, detalles = [], []

        def vertice(i, t):
            t %= VUELTA
            return i, 0. if r[i] == 0 or min(t, VUELTA - t) < 1e-10 else round(t, 10)

        def puntos(i, t):
            ang = np.asarray(t) + rumbo
            return np.column_stack((r[i] * np.cos(ang), np.broadcast_to(h[i], ang.shape), r[i] * np.sin(ang)))

        for i in np.flatnonzero(abs(amplitud) < 1 - 1e-12):
            t = np.arccos(amplitud[i])
            raices_theta[i] = (t, VUELTA - t)
            for u in raices_theta[i]:
                p = np.vstack((puntos(i, [u]), puntos(i + 1, [u])))
                aristas.append((vertice(i, u), vertice(i + 1, u), p))

        for i in np.flatnonzero(r > 0):
            cortes = sorted({0., VUELTA, *(round(t, 10) for j in (i - 1, i) for t in raices_theta.get(j, ()))})
            for x, y in zip(cortes[:-1], cortes[1:]):
                cos = np.cos((x + y) / 2)
                antes, despues = (a[j] * cos - b[j] >= 0 for j in (i - 1, i))
                segmento = puntos(i, np.linspace(x, y, max(3, int(np.ceil(192 * (y - x) / VUELTA)) + 1)))
                if antes != despues:
                    aristas.append((vertice(i, x), vertice(i, y), segmento))
                elif i in self.anillos:
                    detalles.append(Curva(self.anillos[i], self.mundo(segmento), False))

        siluetas = unir(aristas)
        return [Curva(f"silueta_{i}", self.mundo(p), True) for i, p in enumerate(siluetas)] + detalles


def unir(aristas):
    """El horizonte es un conjunto de ciclos. Suelda los extremos en cada anillo."""
    adyacentes = defaultdict(list)
    for i, (a, b, _) in enumerate(aristas):
        adyacentes[a].append(i)
        adyacentes[b].append(i)
    if any(len(incidentes) % 2 for incidentes in adyacentes.values()):
        raise ValueError("La silueta calculada dejó un extremo sin cerrar.")
    usadas = set()
    for i, (origen, siguiente, segmento) in enumerate(aristas):
        if i in usadas:
            continue
        usadas.add(i)
        recorrido = [segmento]
        while siguiente != origen:
            k = next(j for j in adyacentes[siguiente] if j not in usadas)
            usadas.add(k)
            a, b, p = aristas[k]
            siguiente, p = (b, p) if a == siguiente else (a, p[::-1])
            recorrido.append(p[1:])
        puntos = np.concatenate(recorrido)
        puntos[-1] = puntos[0]
        yield puntos
