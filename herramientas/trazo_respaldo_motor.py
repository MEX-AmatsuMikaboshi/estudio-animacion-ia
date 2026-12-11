"""Reintenta las guías del respaldo con la misma mano 3D y conserva el orden de dibujo."""
from dataclasses import replace

import numpy as np

from trazo_director_contorno import _arco, _en_arco


def partir(trazo, s, n):
    cortes = np.linspace(0., s[-1], n + 1)
    for inicio, fin in zip(cortes[:-1], cortes[1:]):
        marcas = np.r_[inicio, s[(inicio < s) & (s < fin)], fin]
        yield replace(trazo, guia=_en_arco(trazo.guia, s, marcas))


def unir(tramos, dibujo):
    """Une arcos en un solo trazo, corrigiendo suavemente las puntas internas (T16)."""
    bloques, tiempo = [], 0.
    for i, (tramo, trazo) in enumerate(zip(tramos, dibujo, strict=True)):
        h = trazo["xy_t"].copy()
        xy = h[:, :2]
        s = _arco(xy)
        u = s / max(s[-1], 1e-9)
        if i:
            xy += np.maximum(0., 1 - 4 * u[:, None]) * (tramo.guia[0] - xy[0])
        if i + 1 < len(tramos):
            xy += np.maximum(0., 4 * u[:, None] - 3) * (tramo.guia[-1] - xy[-1])
        h[:, 2] += tiempo
        tiempo = h[-1, 2]
        bloques.append(h[1:] if i else h)
    return np.concatenate(bloques)


class DibujanteConRescate:
    """Amplía guías diminutas y divide guías largas después de que actúe el dibujante base."""

    def __init__(self, base, cortos=True, arcos=True):
        self.base = base
        self.semilla = base.semilla
        self.cortos = cortos
        self.arcos = arcos
        self.ultimo = {}

    def dibujar(self, trazos, lado):
        self.base.semilla = self.semilla
        dibujo = self.base.dibujar(trazos, lado)
        info = dict(self.base.ultimo)
        escala = self.base.ESCALA_REL * lado
        piso = self.base.MIN_MANO * escala
        cortos, arcos, grupos = [], [], []
        for i, (t, d) in enumerate(zip(trazos, dibujo, strict=True)):
            if d["por_la_mano"]:
                continue
            s = _arco(t.guia)
            largo = s[-1]
            if self.cortos and 0 < largo < piso:
                centro = t.guia[0]
                factor = min(16., .10 * escala / largo)
                ampliado = centro + (t.guia - centro) * factor
                cortos.append((i, centro, factor, replace(t, guia=ampliado)))
            elif self.arcos and largo >= .20 * lado:
                n = int(np.clip(np.ceil(largo / (.25 * lado)), 2, 24))
                ini = len(arcos)
                arcos.extend(partir(t, s, n))
                grupos.append((i, ini, len(arcos)))

        self.base.semilla = self.semilla + 20000
        muestra_cortos = self.base.dibujar([t for _, _, _, t in cortos], lado) if cortos else []
        recuperados = 0
        for (i, centro, factor, _), d in zip(cortos, muestra_cortos, strict=True):
            if d["por_la_mano"]:
                h = d["xy_t"]
                h[:, :2] = centro + (h[:, :2] - centro) / factor
                dibujo[i].update(xy_t=h, por_la_mano=True, rescate="ampliacion")
                recuperados += 1

        self.base.semilla = self.semilla + 40000
        muestra_arcos = self.base.dibujar(arcos, lado) if arcos else []
        unidos = 0
        for i, ini, fin in grupos:
            partes = muestra_arcos[ini:fin]
            if all(d["por_la_mano"] for d in partes):
                h = unir(arcos[ini:fin], partes)
                dibujo[i].update(xy_t=h, por_la_mano=True, rescate="arcos")
                unidos += 1

        rescatados = recuperados + unidos
        info["por_la_mano"] += rescatados
        info["de_un_toque"] -= rescatados
        self.ultimo = dict(info, cortos_intentados=len(cortos), cortos_rescatados=recuperados,
                           arcos_intentados=len(grupos), arcos_rescatados=unidos)
        return dibujo
