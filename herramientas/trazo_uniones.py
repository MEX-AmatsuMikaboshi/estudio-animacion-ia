"""Opción de pincel para suavizar uniones de aristas y arcos muy próximos."""
from dataclasses import dataclass
from itertools import combinations

import numpy as np
from scipy.spatial import cKDTree

from trazo_director_contorno import ContornoLimpio, _arco, _en_arco, _unitarios
from trazo_director_v2 import e3

PINTAR_BASE = e3.pintar


@dataclass
class Muestras:
    linea: object
    xy: np.ndarray
    tangente: np.ndarray
    largo: float
    arbol: cKDTree

    @classmethod
    def de_linea(cls, linea):
        s = _arco(linea.P)
        marcas = np.linspace(0, s[-1], int(np.clip(np.ceil(s[-1] / .6) + 1, 2, 2048)))
        xy = _en_arco(linea.P, s, marcas)
        t = _unitarios(np.gradient(xy, axis=0))
        return cls(linea, xy, t, float(s[-1]), cKDTree(xy))


def curva_suave(a):
    a = np.clip(a, 0, 1)
    return a * a * (3 - 2 * a)


class Uniones:
    def __init__(self, grupos, presion, atenuar_arcos=False):
        self.lineas = [Muestras.de_linea(l) for _, ls in grupos for l in ls if l.tipo == "contorno"]
        self.centros = {"esquinas": [], "paralelas": []}
        self.presion = presion
        self.piezas = {id(l): pieza.nombre for pieza, ls in grupos for l in ls}
        self.atenuar_arcos = atenuar_arcos
        self.perfiles = {id(l.linea): np.ones(len(l.xy)) for l in self.lineas}
        self.tonos = {id(l.linea): np.ones(len(l.xy)) for l in self.lineas}
        self.arboles = {id(l.linea): l.arbol for l in self.lineas}
        for a, b in combinations(self.lineas, 2):
            if np.any(a.arbol.mins > b.arbol.maxes + 5) or np.any(b.arbol.mins > a.arbol.maxes + 5):
                continue
            self.esquinas(a, b)
            self.esquinas(b, a)
            primero, segundo = (a, b) if a.largo >= b.largo else (b, a)
            self.paralelas(primero, segundo)

    def reducir(self, linea, peso, piso):
        factor = 1 - (1 - piso) * peso
        perfil = self.perfiles[id(linea.linea)]
        np.minimum(perfil, factor, out=perfil)

    def esquinas(self, a, b):
        if a.linea.cerrada or a.largo < 2:
            return
        for i in (0, -1):
            punta = a.xy[i]
            d, j = b.arbol.query(punta)
            vecina = b.xy[j]
            angulo = abs(a.tangente[i] @ b.tangente[j])
            if d > 3.5 or angulo > .88:
                continue
            centro = (punta + vecina) / 2
            self.centros["esquinas"].append(centro)
            # Un trazo continuo conserva la unión. Entre dos puntas, la arista larga predomina.
            j_interior = b.linea.cerrada or min(j, len(b.xy) - 1 - j) * b.largo / (len(b.xy) - 1) > 6.
            piso = self.presion if j_interior or a.largo <= b.largo else .85
            r = np.linalg.norm(a.xy - centro, axis=1)
            fuerza = curva_suave((3.5 - d) / 1.75) * curva_suave(1 - r / 7.5)
            self.reducir(a, fuerza, piso)

    def paralelas(self, primaria, secundaria):
        d, j = primaria.arbol.query(secundaria.xy)
        otras = primaria.tangente[j]
        delta = primaria.xy[j] - secundaria.xy
        alineadas = np.abs(np.sum(otras * secundaria.tangente, axis=1)) >= .94
        al_lado = np.abs(np.sum(delta * secundaria.tangente, axis=1)) <= .60 * d + .12
        cerca = alineadas & al_lado & (d < 4.5)
        paso = secundaria.largo / (len(d) - 1)
        bordes = np.flatnonzero(np.diff(np.r_[False, cerca, False]))
        fuerza = np.zeros_like(d)
        for a, b in bordes.reshape(-1, 2):
            if (b - a) * paso < 3.6:
                continue
            self.centros["paralelas"].extend(secundaria.xy[a:b])
            i = np.arange(a, b)
            desde_borde = np.minimum(i - a + 1, b - i) * paso
            entrada = curva_suave(desde_borde / 3.2)
            fuerza[a:b] = entrada * curva_suave((4.5 - d[a:b]) / 2.)
        self.reducir(secundaria, fuerza, self.presion)
        if self.atenuar_arcos:
            p, s = primaria.linea, secundaria.linea
            pieza = self.piezas[id(s)]
            aros = {p.extra.get("nombre"), s.extra.get("nombre")}
            if pieza.startswith("rueda_") and pieza == self.piezas[id(p)] and aros == {"inferior", "superior"}:
                tono = self.tonos[id(s)]
                np.minimum(tono, 1 - .68 * fuerza, out=tono)

    def aplicar(self, dibujo, plan):
        for d, t in zip(dibujo, plan, strict=True):
            clave = id(t.linea)
            perfil = self.perfiles.get(clave)
            if perfil is not None and np.any(perfil < 1):
                d["pincel_union"] = (self.arboles[clave], perfil, self.tonos[clave])


class ContornoConUniones(ContornoLimpio):
    def __init__(self, presion, atenuar_arcos=False):
        super().__init__()
        if not 0 < presion <= 1:
            raise ValueError("La presión relativa debe estar en (0, 1].")
        self.presion = presion
        self.atenuar_arcos = atenuar_arcos

    def planear_escena(self, taller, grupos, semilla):
        self.uniones = Uniones(grupos, self.presion, self.atenuar_arcos)
        return super().planear_escena(taller, grupos, semilla)

    def ajustar_dibujo(self, dibujo, plan, lado):
        super().ajustar_dibujo(dibujo, plan, lado)
        self.uniones.aplicar(dibujo, plan)


class PincelLocal:
    """Recibe los segmentos del pincel base y ajusta su ancho antes de dibujarlos."""
    def __init__(self, lienzo, desp, zoom, pincel):
        self.lienzo = lienzo
        self.desp = np.asarray(desp)
        self.zoom = zoom
        self.arbol, self.presion, self.tono = pincel
        self.segmentos = []

    def line(self, puntos, fill, width):
        self.segmentos.append((puntos, fill, width))

    def pintar(self):
        if not self.segmentos:
            return
        centros = np.array([p for p, _, _ in self.segmentos]).mean(1) / self.zoom - self.desp
        _, indices = self.arbol.query(centros)
        for (puntos, color, ancho), i in zip(self.segmentos, indices, strict=True):
            tinta = round(color * self.tono[i]) if isinstance(color, int) else color
            self.lienzo.line(puntos, fill=tinta, width=max(1, round(ancho * self.presion[i])))


def pintar(dr, dibujo, desp=(0, 0), zoom=1.0, grosor=2.2, hasta_ms=None, colores=None):
    if not any("pincel_union" in d for d in dibujo):
        return PINTAR_BASE(dr, dibujo, desp, zoom, grosor, hasta_ms, colores)
    tiempo = 0.
    for trazo in dibujo:
        if hasta_ms is not None and tiempo + trazo["pausa_ms"] > hasta_ms:
            break
        restante = None if hasta_ms is None else hasta_ms - tiempo
        pincel = trazo.get("pincel_union")
        destino = dr if pincel is None else PincelLocal(dr, desp, zoom, pincel)
        tiempo += PINTAR_BASE(destino, [trazo], desp, zoom, grosor, restante, colores)
        if pincel is not None:
            destino.pintar()
    return tiempo
