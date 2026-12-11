"""T16 intento 2 · ¿Cambian los diseñadores la PROPORCIÓN (eje menor / mayor) de una elipse entre vuelta y vuelta?

En sencillo: un trazo de elipse de varias vueltas se corta en vueltas (como medir_elipses_sueltas.py de T15). De cada
vuelta se ajusta una elipse y se mide su proporción menor/mayor y su inclinación. Luego se mide cuánto cambian entre
vueltas del mismo trazo:
  - prop_cv: desviación de la proporción / proporción media;
  - abertura_sd: desviación de la abertura (arcsin de la proporción, en grados; es lo que mide la prueba 2b);
  - giro_sd: desviación de la inclinación del eje mayor (grados; solo si la elipse no es casi un círculo, prop < 0,8).
Diseñadores: personas de la REFERENCIA, trazos de elipse con > 1,2 vueltas (mismo filtro que T15).
Planeador v2: la función de vueltas sueltas SOLA (sin la mano), sobre elipses exactas de proporción 0,3-0,9 e
inclinación al azar, 3 vueltas, semilla 4242. Así se ve si la culpa es del planeador o no.
Todo [MEDIDO] con este script. Comando (desde proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/):
  python -I ../../nivel_2_figuras/cpu.py ../pelota/medir_proporcion.py [--corr 0.95]
Salida: ../pelota/proporcion.json (o proporcion_corr<c>.json si se pasa --corr: correlación x-y del planeador).
"""
import json
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "elipse_caja"))
import comun as cm  # noqa: E402
from comun import mo  # noqa: E402
from medir_elipses_sueltas import vueltas  # noqa: E402


def elipse_de(Q):
    """Proporción y ángulo del eje mayor por los momentos (covarianza) de los puntos de una vuelta."""
    Q = np.asarray(Q, float)
    C = np.cov((Q - Q.mean(0)).T)
    w, V = np.linalg.eigh(C)
    w = np.maximum(w, 1e-12)
    prop = float(np.sqrt(w[0] / w[1]))
    ang = float(np.degrees(np.arctan2(V[1, 1], V[0, 1])) % 180)
    return prop, ang


def cambio(xy):
    vs = vueltas(np.asarray(xy, float))
    if len(vs) < 2:
        return None
    pa = np.array([elipse_de(Q) for Q in vs])
    p, a = pa[:, 0], pa[:, 1]
    ab = np.degrees(np.arcsin(np.clip(p, 0, 1)))
    out = dict(vueltas=len(vs), prop=float(p.mean()), prop_cv=float(p.std() / p.mean()), abertura_sd=float(ab.std()))
    if p.mean() < 0.8:
        d = np.angle(np.exp(2j * np.radians(a - a[0])))      # diferencias de ángulo módulo 180°
        out["giro_sd"] = float(np.degrees(np.std(d)) / 2)
    return out


def resumen(lista):
    if not lista:
        return None
    r = {"n": len(lista)}
    for k in ("prop", "prop_cv", "abertura_sd", "giro_sd"):
        v = np.array([x[k] for x in lista if k in x])
        if len(v):
            r[k] = dict(zip(["p25", "p50", "p75"], [round(float(z), 4) for z in np.percentile(v, [25, 50, 75])]))
            r[k]["n"] = int(len(v))
    return r


def disenadores():
    out = []
    base = cm.OS / "sketches_json_first_viewpoint"
    for p in cm.REFERENCIA:
        for rj in sorted((base / p).glob("*/view1_*.json")):
            re_ = cm.OS / "sketches_labeling_first_viewpoint" / p / rj.parent.name / \
                f"strokes_lines_types_view1_{rj.stem.split('_')[-1]}.json"
            if not re_.exists():
                continue
            tr, _ = mo.trazos_de(rj, re_)
            for e, P in tr or []:
                m = mo.medir_trazo(P)
                if m["recto"] < .5 and m["cerrado"] < .35 and m["caja"] > 15 and m["giro_vueltas"] > 1.2:
                    s = cambio(P[:, :2])
                    if s:
                        s["grupo"] = "construccion" if e in cm.GRUPO_CONSTR else "otro"
                        out.append(s)
    return out


def planeador(corr, n=200, sem=4242):
    cm.usar_planeador_v2()
    rng = np.random.default_rng(sem)
    out = []
    for _ in range(n):
        prop = rng.uniform(0.3, 0.9)
        th = rng.uniform(0, np.pi)
        t = np.linspace(0, 2 * np.pi, 120, endpoint=False)
        E = np.column_stack([100 * np.cos(t), 100 * prop * np.sin(t)])
        R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        P = E @ R.T + 300
        Q = cm._vueltas_v2(P, 3.0, True, P[0], rng)
        s = cambio(Q)
        if s:
            out.append(s)
    return out


def main():
    corr = None
    if "--corr" in sys.argv:
        corr = float(sys.argv[sys.argv.index("--corr") + 1])
        cm.V2["corr_xy"] = corr
    dis = disenadores()
    out = dict(_como="python -I ../../nivel_2_figuras/cpu.py ../pelota/medir_proporcion.py"
                     + (f" --corr {corr}" if corr is not None else ""),
               disenadores_todas=resumen(dis),
               disenadores_construccion=resumen([x for x in dis if x["grupo"] == "construccion"]),
               planeador_v2=resumen(planeador(corr)), corr_xy=corr if corr is not None else 0.6,
               V2=dict(cm.V2))
    nombre = "proporcion.json" if corr is None else f"proporcion_corr{corr}.json"
    (AQUI / nombre).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
