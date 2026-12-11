"""Desde pelota: python -I ../../nivel_2_figuras/cpu.py examen_intento3/medir_borde.py"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

AQUI = Path(__file__).resolve().parent
ANTERIOR = AQUI.parent / "examen_intento2"
sys.path.insert(0, str(AQUI.parent))
import pelota_comun as pc


def guardar(nombre, valor):
    (AQUI / nombre).write_text(json.dumps(valor, ensure_ascii=False, indent=1, allow_nan=False), encoding="utf-8")


def largo(xy):
    return float(np.linalg.norm(np.diff(xy, axis=0), axis=1).sum())


def muestra(xy, n=128):
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    return np.column_stack([np.interp(np.linspace(0, s[-1], n), s, x) for x in xy.T])


def circulo(xy):
    """Ajuste por mínimos cuadrados sobre puntos equidistantes. Unidades del trazo original."""
    if len(xy) < 8 or np.ptp(xy, axis=0).min() < 15:
        return None
    p = muestra(xy)
    origen = p.mean(0)
    p -= origen
    m = np.column_stack([2*p, np.ones(len(p))])
    sol, _, rango, _ = np.linalg.lstsq(m, (p*p).sum(1), rcond=None)
    c = sol[:2]
    r = np.sqrt(max(0., sol[2] + c @ c))
    v = p - c
    fase = np.unwrap(np.arctan2(v[:, 1], v[:, 0]))
    if rango != 3 or r < 12 or abs(fase[-1] - fase[0]) < .85 * 2*np.pi:
        return None
    if np.quantile(abs(np.linalg.norm(v, axis=1) - r), .90) > .06 * 2*r:
        return None
    return origen + c, float(2*r)


def emparejar(p, longitud, apoyos, indice):
    mejor = None
    for j, centro, diam in apoyos:
        if j == indice:
            continue
        v = p - centro
        error = float(np.quantile(abs(np.linalg.norm(v, axis=1) / diam - .5), .90))
        if error > .07:
            continue
        fase = np.unwrap(np.arctan2(v[:, 1], v[:, 0]))
        if abs(fase[-1] - fase[0]) * diam/2 < .65 * longitud:
            continue
        if mejor is None or error < mejor[0]:
            mejor = error, j, centro, diam
    return mejor


def contabilizar(candidatos, tolerancia):
    filas, previos = [], []
    for indice, xy, p, longitud, (error, j, centro, diam) in candidatos:
        if error > tolerancia:
            continue
        cercanos = [arbol for c, d, arbol in previos
                    if np.linalg.norm(c - centro) <= .08*diam and abs(d - diam) <= .14*diam]
        repaso = False
        if cercanos:
            dist = np.min([a.query(p)[0] for a in cercanos], axis=0)
            repaso = bool((dist <= .02*diam).mean() >= .7)
        previos.append((centro, diam, cKDTree(muestra(xy, 256))))
        filas.append(dict(trazo=indice, apoyo=j, diametro_px=diam, largo=longitud/diam, repaso=repaso,
                          puntos=len(xy)))
    return filas


def humanos(bocetos):
    por_tol = {t: [] for t in (.03, .05, .07)}
    for b in bocetos:
        lineas = [a[:, :2] * b["escala_px"] for a in b["trazos"]]
        apoyos = []
        for i, xy in enumerate(lineas):
            c = circulo(xy)
            if c is not None:
                apoyos.append((i, *c))
        candidatos = []
        for i, (xy, et) in enumerate(zip(lineas, b["etiquetas"])):
            if et not in (0, 24) or not apoyos:
                continue
            longitud = largo(xy)
            if longitud <= 0:
                continue
            p = muestra(xy)
            par = emparejar(p, longitud, apoyos, i)
            if par is not None:
                candidatos.append((i, xy, p, longitud, par))
        for t, grupo in por_tol.items():
            filas = contabilizar(candidatos, t)
            if filas:
                grupo.append(dict(id="/".join(b[k] for k in ("persona", "objeto", "vista")), trazos=filas))
    return por_tol


def filas_pelota(dibujo, lineas):
    borde = next(l.P for l in lineas if l.tipo == "contorno" and l.sub == "silueta")
    centro, diam = circulo(borde)
    candidatos = []
    for i, d in enumerate(dibujo):
        if d["tipo"] == "contorno" and d["sub"] == "silueta":
            xy = d["xy_t"][:, :2]
            candidatos.append((i, xy, muestra(xy), largo(xy), (0., -1, centro, diam)))
    return contabilizar(candidatos, 0.)


def maquina():
    grupos, cursor = [], 0
    with np.load(ANTERIOR / "trazos_mano_juez.npz") as z:
        puntos, limites = z["pru_p"], z["pru_i"]
    for i, esc in enumerate(pc.escenas_examen(np.random.default_rng(1616))):
        lineas, _ = pc.lineas_pelota(esc)
        pc.e3.ajustar(lineas, pc.cm.CELDA)
        plan = pc.e3.Planeador(semilla=6000+i).planear(lineas, "pelota")
        dibujo = []
        for t in plan:
            dibujo.append(dict(tipo=t.tipo, sub=t.sub, xy_t=puntos[limites[cursor]:limites[cursor+1]]))
            cursor += 1
        grupos.append(dict(id=str(i), trazos=filas_pelota(dibujo, lineas)))
    assert cursor == len(limites) - 1 and sum(len(g["trazos"]) for g in grupos) == 1398
    return grupos


def resumen(grupos):
    medianas = [float(np.median([r["largo"] for r in g["trazos"]])) for g in grupos]
    filas = [r for g in grupos for r in g["trazos"]]
    if not filas:
        return dict(dibujos=0, trazos=0)
    personas = sorted({g["id"].split("/")[0] for g in grupos if "/" in g["id"]})
    return dict(dibujos=len(grupos), personas=personas, trazos=len(filas),
                largo_mediana_por_dibujo=float(np.median(medianas)),
                largo_p25_p50_p75_por_trazo=np.quantile([r["largo"] for r in filas], [.25,.5,.75]).tolist(),
                repasos_por_trazo=float(np.mean([r["repaso"] for r in filas])),
                puntos_mediana=float(np.median([r["puntos"] for r in filas])))


def main():
    bocetos = pc.cm.cargar_opensketch(pc.cm.REFERENCIA, con_etiquetas=True)
    pc.preparar(bocetos)
    referencia = humanos(bocetos)
    base = maquina()
    fuente = {str(t): resumen(g) for t, g in referencia.items()}
    informe = dict(bocetos_consultados=len(bocetos), personas_consultadas=pc.cm.REFERENCIA,
                   referencia=fuente, intento2=resumen(base))
    guardar("medicion.json", informe)
    guardar("muestras.json", dict(humanos=referencia[.05], intento2=base))
    print(json.dumps(informe, ensure_ascii=False, indent=1), flush=True)


if __name__ == "__main__":
    main()
