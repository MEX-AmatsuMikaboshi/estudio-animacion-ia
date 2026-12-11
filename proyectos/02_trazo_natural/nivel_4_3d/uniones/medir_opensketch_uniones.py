"""Mide extremos de contorno que convergen en una esquina de OpenSketch."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import json
import sys

import numpy as np
from scipy.spatial import cKDTree

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "elipse_caja"))
import comun as cm

MARGEN = .001
DISTANCIAS = (.008, .012, .016)


def extremos(trazos, escala):
    for i, trazo in enumerate(trazos):
        for salida, datos in enumerate((trazo, trazo[::-1])):
            xy = datos[:, :2] / escala
            s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
            if s[-1] < .035 or np.linalg.norm(xy[-1] - xy[0]) < .018:
                continue
            s, indices = np.unique(s, return_index=True)
            xy, p = xy[indices], datos[indices, 2]
            marcas = np.linspace(.003, .015, 9)
            ajuste = np.column_stack([np.interp(marcas, s, eje) for eje in xy.T])
            centro = ajuste.mean(0)
            direccion = ajuste[-1] - ajuste[0]
            largo = np.linalg.norm(direccion)
            if largo < .010:
                continue
            direccion /= largo
            normal = direccion[::-1] * [-1, 1]
            if np.max(np.abs((ajuste - centro) @ normal)) > .0015:
                continue
            if abs((xy[0] - centro) @ normal) > .003:
                continue
            zona_interior = np.linspace(.020, min(.045, s[-1] * .65), 13)
            interior = np.median(np.interp(zona_interior, s, p))
            punta = np.median(np.interp(np.linspace(0, .003, 7), s, p))
            if not np.isfinite([interior, punta]).all() or interior <= 0 or punta < 0:
                continue
            yield (i, salida, xy[0], centro, direccion, float(punta / interior))


def parejas(puntas):
    if len(puntas) < 2:
        return []
    centros = np.array([p[2] for p in puntas])
    cercanas = cKDTree(centros).query_pairs(2 * DISTANCIAS[-1], output_type="ndarray")
    candidatas = []
    for i, j in cercanas:
        trazo_a, _, a, ca, da, _ = puntas[i]
        trazo_b, _, b, cb, db, _ = puntas[j]
        if trazo_a == trazo_b or abs(da @ db) > np.cos(np.radians(30)):
            continue
        pasos = np.linalg.solve(np.column_stack((da, -db)), cb - ca)
        vertice = ca + pasos[0] * da
        distancia = max(np.linalg.norm(vertice - a), np.linalg.norm(vertice - b))
        if distancia <= DISTANCIAS[-1]:
            adelantos = (float((vertice - a) @ da), float((vertice - b) @ db))
            costo = distancia + .5 * np.linalg.norm(a - b)
            candidatas.append((costo, int(i), int(j), float(distancia), adelantos))
    return sorted(candidatas)


def medir_boceto(trazos, escala):
    puntas = list(extremos(trazos, escala))
    candidatas = parejas(puntas)
    for tolerancia in DISTANCIAS:
        usadas, filas = set(), []
        for _, i, j, distancia, adelantos in candidatas:
            if i in usadas or j in usadas or distancia > tolerancia:
                continue
            usadas.update((i, j))
            filas.append(dict(desvio=adelantos, presion=[puntas[k][-1] for k in (i, j)],
                              salida=[bool(puntas[k][1]) for k in (i, j)],
                              hueco=float(np.linalg.norm(puntas[i][2] - puntas[j][2]))))
        yield str(tolerancia), filas


def cuantiles(x):
    return {f"p{q}": float(v) for q, v in zip((25, 50, 75), np.percentile(x, (25, 50, 75)))}


def resumir(filas):
    desvio = np.array([f["desvio"] for f in filas]).ravel()
    presion = np.array([f["presion"] for f in filas])
    salida = np.array([f["salida"] for f in filas], bool)
    return dict(uniones=len(filas), puntas=len(desvio),
                sobrepasan=int((desvio > MARGEN).sum()),
                quedan_cortas=int((desvio < -MARGEN).sum()),
                llegan=int((np.abs(desvio) <= MARGEN).sum()),
                ambos_cortos=int(np.all(np.array([f["desvio"] for f in filas]) < -MARGEN, axis=1).sum()),
                hueco=cuantiles([f["hueco"] for f in filas]),
                desvio_firmado=cuantiles(desvio),
                presion_entrada=cuantiles(presion[~salida]),
                presion_salida=cuantiles(presion[salida]),
                presion_menor_por_union=cuantiles(presion.min(1)),
                presion_mayor_por_union=cuantiles(presion.max(1)),
                puntas_con_presion_menor_90_pct=int((presion < .9).sum()))


def main():
    bocetos = defaultdict(list)
    base = cm.OS / "sketches_json_first_viewpoint"
    etiquetas = cm.OS / "sketches_labeling_first_viewpoint"
    for ruta in sorted(base.glob("*/*/view1_presentation.json")):
        persona, objeto, _ = ruta.relative_to(base).parts
        etq = etiquetas / persona / objeto / "strokes_lines_types_view1_presentation.json"
        if not etq.exists():
            continue
        datos, _ = cm.mo.trazos_de(ruta, etq)
        if not datos:
            continue
        datos = [(e, p) for e, p in datos if e in cm.ETIQUETAS_OK and len(p) >= 3
                 and np.isfinite(p).all()]
        if not datos:
            continue
        escala = np.ptp(np.vstack([p[:, :2] for _, p in datos]), axis=0).max()
        if escala <= 0:
            continue
        contornos = [p for e, p in datos if e in cm.GRUPO_CONTORNO]
        filas = dict(medir_boceto(contornos, escala))
        grupo = "profesionales" if persona.startswith("Professional") else "estudiantes"
        bocetos[grupo].append((persona, objeto, filas))
        bocetos["todos"].append((persona, objeto, filas))
    grupos = {}
    for grupo, datos in bocetos.items():
        grupos[grupo] = dict(bocetos=len(datos), personas=len({p for p, _, _ in datos}),
                             por_tolerancia={str(t): resumir([f for _, _, b in datos for f in b[str(t)]])
                                             for t in DISTANCIAS})
    resultado = dict(margen=MARGEN, grupos=grupos,
                     uniones_por_boceto={f"{p}/{o}": {t: len(f) for t, f in b.items()}
                                         for p, o, b in bocetos["todos"]})
    (AQUI / "opensketch_uniones.json").write_text(
        json.dumps(resultado, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({g: dict(bocetos=d["bocetos"], **d["por_tolerancia"]["0.012"])
                      for g, d in grupos.items()}, indent=2))


if __name__ == "__main__":
    main()
