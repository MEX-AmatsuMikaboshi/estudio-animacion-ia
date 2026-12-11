"""T13. Mide en OpenSketch cómo dibujan los diseñadores en perspectiva. Solo lee; no copia dibujos.

Datos: Gryaditskaya et al., "OpenSketch: A Richly-Annotated Dataset of Product Design Sketches",
ACM ToG (SIGGRAPH Asia) 2019, https://repo-sam.inria.fr/d3/OpenSketch/ . Licencia [SIN VERIFICAR]:
solo medir y entrenar dentro del estudio.

Qué mide, por boceto (todo [MEDIDO] con este script):
  - orden: en qué momento del boceto (0 = primer trazo, 1 = último) aparece cada grupo de trazos;
  - por trazo: largo, duración, velocidad media, variación de la velocidad (cv), presión media y máxima,
    lo recto que es (cuerda / largo);
  - se pasa de la esquina: en pares de líneas rectas que se cruzan cerca de la punta de una, cuánto
    sigue la línea más allá del cruce (en % de su largo). Si para antes, es negativo (no llega);
  - elipses: en trazos curvos y casi cerrados, cuántas vueltas da el lápiz (giro total / 360°);
  - repaso: fracción de trazos que pasan casi encima (≤ 3 px en el 70 % de sus puntos) de un trazo anterior.
Uso (desde la raíz):  python -I investigacion/14_trazo_natural/perspectiva/medir_opensketch.py
Escribe habitos_opensketch.json en la misma carpeta.
"""
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
OS = RAIZ / "proyectos/02_trazo_natural/datos/opensketch"
GRUPOS = {
    "ejes_y_rejillas": {6},
    "andamio_y_fuga": {7, 8, 10},
    "cuadro_de_elipse": {9},
    "proporciones": {16, 17, 18, 19},
    "secciones": {5, 11, 12},
    "otras_construcciones": {13, 14, 15, 20, 25},
    "ocultas": {3, 4},
    "contorno_final": {0, 1, 2, 24},
    "sombreado": {22},
    "texto_marcas_fondo": {21, 23, 26},
}
DE_GRUPO = {n: g for g, ns in GRUPOS.items() for n in ns}
CONSTRUCCION = {"ejes_y_rejillas", "andamio_y_fuga", "cuadro_de_elipse", "proporciones", "otras_construcciones"}
MAX_RECTAS = 400          # tope de líneas rectas por boceto para los cruces (memoria)
MAX_PUNTOS = 5000         # tope de puntos por trazo


def trazos_de(ruta_json, ruta_etq):
    d = json.loads(ruta_json.read_text(encoding="utf8"))
    etq = json.loads(ruta_etq.read_text(encoding="utf8"))["strokes_line_types"]
    vivos = [s for s in d["strokes"] if not s["is_removed"]]
    if len(vivos) != len(etq):
        return None, d
    out = []
    for s, e in zip(vivos, etq):
        if not isinstance(s["points"], list):      # algunos trazos traen "points" vacío como {}
            continue
        P = np.asarray([[q["x"], q["y"], q["p"], q["t"]] for q in s["points"][:MAX_PUNTOS]], float)
        if len(P) < 2:
            continue
        out.append((int(e), P))
    return out, d


def medir_trazo(P):
    xy, p, t = P[:, :2], P[:, 2], P[:, 3]
    seg = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    largo = float(seg.sum())
    dur = float(t[-1] - t[0])
    dt = np.diff(t)
    ok = dt > 1e-4
    v = seg[ok] / dt[ok]
    cuerda = float(np.linalg.norm(xy[-1] - xy[0]))
    ang = np.arctan2(np.diff(xy[:, 1])[seg > .5], np.diff(xy[:, 0])[seg > .5])
    giro = float(np.abs(np.sum(np.angle(np.exp(1j * np.diff(ang)))))) if len(ang) > 2 else 0.0
    caja = float(np.ptp(xy, axis=0).max()) if len(xy) else 0.0
    return dict(largo=largo, dur=dur, vel=largo / dur if dur > 0 else np.nan,
                cv=float(v.std() / v.mean()) if len(v) > 3 and v.mean() > 0 else np.nan,
                p_media=float(p.mean()), p_max=float(p.max()),
                recto=cuerda / largo if largo > 0 else np.nan, giro_vueltas=giro / (2 * np.pi),
                cerrado=cuerda / caja if caja > 0 else np.nan, caja=caja)


def repasos(trazos):
    """Fracción de trazos que pasan casi encima de puntos ya dibujados."""
    vistos, n, rep = [], 0, 0
    for _, P in trazos:
        xy = P[:, :2]
        if vistos:
            arbol = cKDTree(np.concatenate(vistos))
            d = arbol.query(xy)[0]
            rep += int((d <= 3).mean() >= .7)
        n += 1
        vistos.append(xy[::2])
    return rep, n


def main():
    filas, por_grupo, sobrepaso, vueltas, primeros = [], {}, {"construccion": [], "contorno_final": []}, [], []
    orden = {g: [] for g in GRUPOS}
    conteo = dict(bocetos=0, saltados=0, trazos=0, repasados=0)
    for rj in sorted((OS / "sketches_json_first_viewpoint").glob("*/*/view1_*.json")):
        tipo = rj.stem.split("_")[-1]
        re_ = OS / "sketches_labeling_first_viewpoint" / rj.parent.parent.name / rj.parent.name / \
            f"strokes_lines_types_view1_{tipo}.json"
        if not re_.exists():
            conteo["saltados"] += 1
            continue
        tr, d = trazos_de(rj, re_)
        if tr is None or len(tr) < 5:
            conteo["saltados"] += 1
            continue
        conteo["bocetos"] += 1
        conteo["trazos"] += len(tr)
        lado = max(d["canvas"]["width"], d["canvas"]["height"])
        N = len(tr)
        primeros.append(DE_GRUPO.get(tr[0][0], "?"))
        rectas = {"construccion": [], "contorno_final": []}
        for i, (e, P) in enumerate(tr):
            g = DE_GRUPO.get(e, "?")
            m = medir_trazo(P)
            m["largo_rel"] = m["largo"] / lado
            orden.setdefault(g, []).append(i / max(N - 1, 1))
            por_grupo.setdefault(g, []).append(m)
            clase = "construccion" if g in CONSTRUCCION else ("contorno_final" if g == "contorno_final" else None)
            if clase and m["recto"] > .98 and m["largo"] > 20:
                rectas[clase].append((P[0, :2], P[-1, :2], m["largo"]))
            if m["recto"] < .5 and m["cerrado"] < .35 and m["caja"] > 15 and m["giro_vueltas"] > .75:
                vueltas.append(dict(grupo=g, vueltas=m["giro_vueltas"]))
        todas = rectas["construccion"] + rectas["contorno_final"]
        for clase in rectas:
            mias = rectas[clase][:MAX_RECTAS]
            # cruces de cada línea de esta clase contra cualquier recta del boceto
            for la in pasarse_contra(mias, todas[:MAX_RECTAS]):
                sobrepaso[clase].append(la)
        rp, n = repasos(tr)
        conteo["repasados"] += rp
        filas.append(dict(boceto=f"{rj.parent.parent.name}/{rj.parent.name}/{tipo}", trazos=N, repasados=rp))

    def q(v):
        v = np.asarray([x for x in v if np.isfinite(x)], float)
        if len(v) == 0:
            return None
        return dict(n=int(len(v)), p25=round(float(np.percentile(v, 25)), 3),
                    mediana=round(float(np.median(v)), 3), p75=round(float(np.percentile(v, 75)), 3))

    resumen = dict(
        fuente="OpenSketch (Gryaditskaya et al. 2019), primera vista, conceptos y presentaciones; licencia [SIN VERIFICAR]",
        script="investigacion/14_trazo_natural/perspectiva/medir_opensketch.py",
        conteo=conteo,
        primer_trazo={g: primeros.count(g) for g in sorted(set(primeros))},
        momento_del_boceto={g: q(v) for g, v in orden.items() if v},
        por_grupo={g: {k: q([m[k] for m in ms]) for k in ["largo_rel", "dur", "vel", "cv", "p_media", "p_max", "recto"]}
                   for g, ms in por_grupo.items()},
        se_pasa_de_la_esquina={c: dict(q(v) or {}, frac_se_pasa=round(float(np.mean(np.asarray(v) > 0)), 3) if v else None)
                               for c, v in sobrepaso.items()},
        elipses_vueltas=dict(todas=q([x["vueltas"] for x in vueltas]),
                             frac_mas_de_1_2_vueltas=round(float(np.mean([x["vueltas"] > 1.2 for x in vueltas])), 3) if vueltas else None,
                             por_grupo={g: q([x["vueltas"] for x in vueltas if x["grupo"] == g])
                                        for g in sorted({x["grupo"] for x in vueltas})}),
        repaso_frac=round(conteo["repasados"] / max(conteo["trazos"], 1), 3),
    )
    (AQUI / "habitos_opensketch.json").write_text(json.dumps(dict(resumen=resumen, bocetos=filas),
                                                           ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(resumen, ensure_ascii=False, indent=1))


def pasarse_contra(mias, todas):
    """Como pasarse(), pero las líneas propias se cruzan contra todas las rectas del boceto."""
    res = []
    for linea in mias:
        res += _pasarse_una(linea, [r for r in todas if r is not linea])
    return res


def _pasarse_una(linea, otras):
    a0, a1, la = linea
    da = (a1 - a0) / la
    res = []
    for b0, b1, lb in otras:
        db = (b1 - b0) / lb
        den = da[0] * db[1] - da[1] * db[0]
        if abs(den) < np.sin(np.radians(20)):
            continue
        w = b0 - a0
        s = (w[0] * db[1] - w[1] * db[0]) / den
        u = (w[0] * da[1] - w[1] * da[0]) / den
        if not (-.1 * lb <= u <= 1.1 * lb):
            continue
        if .75 * la <= s <= 1.25 * la:
            res.append((la - s) / la)
        elif -.25 * la <= s <= .25 * la:
            res.append(s / la)
    return res


if __name__ == "__main__":
    main()
