"""Director 3D con siluetas redondas en dos arcos y puntas de caja acotadas."""
import argparse
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trazo_director_v5 as v5
from trazo_director_contorno import _vecino_en_trazo

Taller = v5.Taller
leer_guion = v5.leer_guion
pintar = v5.pintar
td = v5.td


def _partir_silueta(linea):
    puntos, espacio = linea.P, linea.P3
    if not np.allclose(puntos[0], puntos[-1], rtol=0., atol=1e-8):
        puntos = np.concatenate((puntos, puntos[:1]))
        if espacio is not None:
            espacio = np.concatenate((espacio, espacio[:1]))
    mitad = len(puntos) // 2
    arcos = [replace(linea, P=puntos[s], P3=espacio[s] if espacio is not None else None, cerrada=False)
             for s in (slice(None, mitad + 1), slice(mitad, None))]
    return arcos, puntos


def _aristas_visibles(plan, dibujo):
    for trazo, d in zip(plan, dibujo, strict=True):
        l = trazo.linea
        if l.tipo == "contorno" and l.sub == "arista" and len(l.P) == 2:
            yield l, d


class Pincel(v5.Pincel):
    desvio_arco_libre = .0025
    desvio_arco_suave = .0025

    def planear_escena(self, taller, grupos, semilla):
        self.siluetas = {}
        abiertos = []
        for pieza, lineas in grupos:
            guias = []
            for l in lineas:
                if l.tipo == "contorno" and l.sub == "silueta" and l.cerrada and len(l.P) >= 5:
                    arcos, puntos = _partir_silueta(l)
                    guias.extend(arcos)
                    self.siluetas.update((id(arco), puntos) for arco in arcos)
                else:
                    guias.append(l)
            abiertos.append((pieza, guias))
        return super().planear_escena(taller, abiertos, semilla)

    def _acotar_arcos(self, dibujo, plan):
        for trazo, d in zip(plan, dibujo, strict=True):
            guia = self.siluetas.get(id(trazo.linea))
            if guia is None:
                continue
            p = d["xy_t"][:, :2]
            vecino, _ = _vecino_en_trazo(p, guia)
            desvio = p - vecino
            distancia = np.linalg.norm(desvio, axis=1)
            # Conserva la variación fina y comprime solo los desvíos grandes del arco.
            diametro = np.ptp(guia, axis=0).max()
            libre = self.desvio_arco_libre * diametro
            suave = self.desvio_arco_suave * diametro
            if suave <= 1e-9:
                continue
            extra = np.maximum(0., distancia - libre)
            reduce = extra - suave * np.tanh(extra / suave)
            p -= desvio * (reduce / np.maximum(distancia, 1e-12))[:, None]

    def ajustar_dibujo(self, dibujo, plan, lado):
        super().ajustar_dibujo(dibujo, plan, lado)
        self._acotar_arcos(dibujo, plan)
        if not self.caja_sola:
            return
        for linea, d in _aristas_visibles(plan, dibujo):
            inicio, fin = linea.P
            eje = fin - inicio
            largo = np.linalg.norm(eje)
            if largo <= 4.:
                continue
            eje /= largo
            p = d["xy_t"][:, :2]
            s = (p - inicio) @ eje
            # Dentro de la arista y en el primer píxel de salida se conserva el gesto.
            exceso = np.maximum(-s, s - largo)
            fuera = np.maximum(0., exceso - 1.)
            correccion = fuera - np.tanh(fuera)
            p += np.where(s < 0, correccion, -correccion)[:, None] * eje


def dibujar_guion(guion, lado_px=480, camara=None, taller=None, pincel=None):
    if pincel is None:
        pincel = Pincel()
    return v5.dibujar_guion(guion, lado_px, camara, taller, pincel)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("accion", choices=["dibujar"])
    ap.add_argument("entrada", type=Path)
    ap.add_argument("--salida", type=Path, required=True)
    ap.add_argument("--lado", type=int, default=480)
    args = ap.parse_args()
    if not 128 <= args.lado <= 2048:
        ap.error("--lado debe ser de 128 a 2048 píxeles")
    import torch
    torch.set_num_threads(4)
    resultado = dibujar_guion(args.entrada.read_text(encoding="utf-8"), args.lado)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    pintar(resultado).save(args.salida)


if __name__ == "__main__":
    main()
