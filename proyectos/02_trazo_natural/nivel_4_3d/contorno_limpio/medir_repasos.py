"""Mide repasos de contorno en OpenSketch sin exportar sus dibujos."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "elipse_caja"))
import comun as cm

TOLERANCIAS = (.003, .005, .008)
COBERTURA = .70
ALINEACION = np.cos(np.deg2rad(20))


def distancias_arco(puntos):
    return np.r_[0., np.cumsum(np.linalg.norm(np.diff(puntos, axis=0), axis=1))]


def muestrear(puntos, paso):
    s = distancias_arco(puntos)
    if s[-1] <= 0:
        return puntos[:0], puntos[:0], s[-1]
    n = int(np.clip(np.ceil(s[-1] / paso), 3, 4096))
    marcas = np.linspace(0, s[-1], n + 1)
    centros = (marcas[:-1] + marcas[1:]) / 2
    bordes = np.column_stack([np.interp(marcas, s, eje) for eje in puntos.T])
    xy = np.column_stack([np.interp(centros, s, eje) for eje in puntos.T])
    tang = np.diff(bordes, axis=0)
    tang /= np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-12)
    return xy, tang, s[-1]


def medir(boceto):
    anteriores = []
    for tipo, trazo in zip(boceto["etiquetas"], boceto["trazos"], strict=True):
        if tipo not in cm.GRUPO_CONTORNO:
            continue
        xy, tang, longitud = muestrear(trazo[:, :2], .0015)
        if not len(xy):
            continue
        minimo, maximo = xy.min(0), xy.max(0)
        mejores = [None] * len(TOLERANCIAS)
        for arbol, t_anterior, largo_anterior in anteriores:
            margen = TOLERANCIAS[-1]
            if np.any(minimo > arbol.maxes + margen) or np.any(maximo < arbol.mins - margen):
                continue
            dist, vecino = arbol.query(xy, k=min(3, arbol.n))
            dist, vecino = dist.reshape(len(xy), -1), vecino.reshape(len(xy), -1)
            alineado = np.abs(np.einsum("nkc,nc->nk", t_anterior[vecino], tang)) >= ALINEACION
            distancia = np.min(np.where(alineado, dist, np.inf), axis=1)
            for i, tope in enumerate(TOLERANCIAS):
                cerca = distancia <= tope
                cobertura = float(cerca.mean())
                if cobertura >= COBERTURA:
                    mediana = float(np.median(distancia[cerca]))
                    dato = (cobertura, -mediana, longitud * cobertura / largo_anterior)
                    if mejores[i] is None or dato > mejores[i]:
                        mejores[i] = dato
        anteriores.append((cKDTree(xy), tang, longitud))
        yield mejores


def cuantiles(valores):
    return {f"p{q}": float(x) for q, x in zip((25, 50, 75, 90), np.percentile(valores, [25, 50, 75, 90]))}


def resumen(filas):
    n = len(filas)
    rep = [m for m in filas if m is not None]
    salida = dict(contornos=n, repasos=len(rep), fraccion=len(rep) / n,
                  repasos_por_100_base=100 * len(rep) / max(1, n - len(rep)))
    if rep:
        salida.update(distancia_lados=cuantiles([-m[1] for m in rep]),
                      cobertura_anterior=cuantiles([min(1., m[2]) for m in rep]))
    return salida


def main():
    personas = cm.REFERENCIA + cm.CONTROL
    bocetos = cm.cargar_opensketch(personas, con_etiquetas=True)
    grupos = defaultdict(list)
    for b in bocetos:
        filas = list(medir(b))
        grupos["todos"].extend(filas)
        grupos[b["vista"]].extend(filas)
        if b["persona"].startswith("Professional"):
            grupos["prof_" + b["vista"]].extend(filas)
    datos = dict(bocetos=len(bocetos), personas=personas,
                 cobertura=COBERTURA, alineacion_grados=20,
                 grupos={k: {str(t): resumen([f[i] for f in filas])
                             for i, t in enumerate(TOLERANCIAS)}
                         for k, filas in grupos.items()})
    (AQUI / "opensketch_repasos.json").write_text(
        json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: g["0.005"] for k, g in datos["grupos"].items()}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
