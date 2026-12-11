"""Reintenta con la mano v15 los círculos de la cruz que antes quedaban en el respaldo."""
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import pelota_comun as pc


def partir(trazo, lado):
    guia = trazo.guia
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(guia, axis=0), axis=1))]
    n = int(np.clip(np.ceil(s[-1] / (.5 * lado)), 1, 48))
    cortes = np.linspace(0, s[-1], n + 1)
    piezas = []
    for ini, fin in zip(cortes[:-1], cortes[1:]):
        dist = np.r_[ini, s[(s > ini) & (s < fin)], fin]
        xy = np.column_stack([np.interp(dist, s, p) for p in guia.T])
        piezas.append(pc.e3.Trazo(xy, trazo.tipo, trazo.sub, trazo.presion, trazo.velocidad_px_s))
    return piezas


def unir(trazos, piezas):
    bloques = []
    tiempo = 0.
    for i, (trazo, pieza) in enumerate(zip(trazos, piezas)):
        h = pieza["xy_t"].copy()
        xy = h[:, :2]
        s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        u = s / s[-1] if s[-1] > 0 else np.linspace(0, 1, len(h))
        # Solo se empalman los extremos contiguos. El inicio y el final reales quedan libres.
        if i:
            xy += (trazo.guia[0] - xy[0]) * np.maximum(0., 1 - 4 * u[:, None])
        if i < len(piezas) - 1:
            xy += (trazo.guia[-1] - xy[-1]) * np.maximum(0., 4 * u[:, None] - 3)
        h[:, 2] += tiempo
        tiempo = h[-1, 2]
        bloques.append(h[1:] if i else h)
    return np.vstack(bloques)


class ManoPorArcos:
    def __init__(self, semilla):
        self.base = pc.nuevo_dibujante(semilla)
        self.semilla = semilla
        self.ultimo = {}
        self.conteos = []

    def dibujar(self, trazos, lado):
        self.base.semilla = self.semilla
        dibujo = self.base.dibujar(trazos, lado)
        original = self.base.ultimo.copy()
        grupos, arcos = [], []
        for trazo, d in zip(trazos, dibujo):
            if trazo.sub in ("ecuador", "meridiano") and not d["por_la_mano"]:
                trozos = partir(trazo, lado)
                grupos.append((d, len(arcos), len(arcos) + len(trozos)))
                arcos.extend(trozos)
        self.base.semilla = self.semilla + 217
        piezas = self.base.dibujar(arcos, lado) if arcos else []
        for d, ini, fin in grupos:
            d["xy_t"] = unir(arcos[ini:fin], piezas[ini:fin])
            d["arcos_red"] = sum(p["por_la_mano"] for p in piezas[ini:fin])
            d["arcos_totales"] = fin - ini
            d["por_la_mano"] = d["arcos_red"] == fin - ini
        self.ultimo = dict(primera_pasada=original, curvas_reintentadas=len(grupos), arcos=len(arcos),
                           arcos_red=sum(p["por_la_mano"] for p in piezas))
        self.conteos.append(self.ultimo)
        return dibujo
