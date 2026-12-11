"""T15 · ¿Qué tan sueltas son las vueltas de una elipse de construcción? Diseñadores (OpenSketch) contra la mano v13.

En sencillo: un trazo de elipse de varias vueltas se corta en vueltas (cada 360° de giro del lápiz). De cada vuelta se
mide su caja (ancho y alto) y su centro. "Soltura" = cuánto cambian de una vuelta a otra, relativo al tamaño:
  - tam_cv: desviación del tamaño de las vueltas / tamaño medio;
  - centro_corrido: desviación del centro de las vueltas / tamaño medio.
Diseñadores: personas de la REFERENCIA, trazos con > 1,2 vueltas, cerrados, de más de 15 px (como medir_opensketch.py).
Mano: la construcción de 12 elipses dibujadas con el planeador de hoy (semilla 777, no usada en examen ni desarrollo).
Todo [MEDIDO] con este script. Comando (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/medir_elipses_sueltas.py
Salida: elipses_sueltas.json
Intento 2: con --v2 usa el planeador v2 (comun.usar_planeador_v2) y escribe elipses_sueltas_v2.json.
"""
import json
import sys

import numpy as np

import comun as cm
from comun import e3, mo


def vueltas(xy):
    seg = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    ok = np.r_[True, seg > 1e-6]
    xy = xy[ok]
    if len(xy) < 8:
        return []
    ang = np.arctan2(np.diff(xy[:, 1]), np.diff(xy[:, 0]))
    # giro CON signo (el temblor de ida y vuelta se cancela); con valor absoluto el temblor cortaba vueltas falsas
    giro = np.abs(np.r_[0, np.cumsum(np.angle(np.exp(1j * np.diff(ang))))])
    giro = np.maximum.accumulate(giro)
    k = (giro // (2 * np.pi)).astype(int)
    out = []
    for v in range(k.max() + 1):
        Q = xy[1:][k == v]
        if len(Q) >= 6 and (v < k.max() or (giro[-1] % (2 * np.pi)) > 1.5 * np.pi):   # vueltas casi completas
            out.append(Q)
    return out


def soltura(xy):
    vs = vueltas(np.asarray(xy, float))
    if len(vs) < 2:
        return None
    tam = np.array([np.ptp(Q, 0) for Q in vs])               # (n, 2)
    cen = np.array([(Q.min(0) + Q.max(0)) / 2 for Q in vs])
    m = float(tam.mean())
    return dict(vueltas=len(vs), tam_cv=float(np.linalg.norm(tam.std(0)) / m),
                centro_corrido=float(np.linalg.norm(cen.std(0)) / m))


def resumen(lista):
    if not lista:
        return None
    r = {}
    for k in ("tam_cv", "centro_corrido"):
        v = np.array([x[k] for x in lista])
        r[k] = dict(zip(["p25", "p50", "p75"], [round(float(a), 4) for a in np.percentile(v, [25, 50, 75])]))
    r["n"] = len(lista)
    return r


def main():
    dis = []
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
                    s = soltura(P[:, :2])
                    if s:
                        s["grupo"] = "construccion" if e in cm.GRUPO_CONSTR else "otro"
                        dis.append(s)
    V2 = "--v2" in sys.argv
    if V2:
        cm.usar_planeador_v2()
    ref_b = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    cm.usar_pausas_disenadores(cm.RefOS([b["trazos"] for b in ref_b]))
    md = cm.modelo_duracion(ref_b)
    from trazo_mano_v13 import ManoV13
    dib = e3.Dibujante(semilla=777)
    dib.mano = ManoV13(ruta=cm.CARPETA / "mano_v13_c2.pt")
    rng = np.random.default_rng(777)
    mano = []
    for i in range(12):
        r = cm.dibujar(cm.escena_elipse(rng), 777 + i, dib, md)
        for d in r["dibujo"]:
            if d["tipo"] == "construccion":
                s = soltura(d["xy_t"][:, :2])
                if s:
                    mano.append(s)
    out = dict(_como="python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py "
                     "proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/medir_elipses_sueltas.py",
               disenadores_todas=resumen(dis),
               disenadores_construccion=resumen([x for x in dis if x["grupo"] == "construccion"]),
               **{("mano_v13_planeador_v2" if V2 else "mano_v13_construccion"): resumen(mano)},
               planeador_v2=cm.V2 if V2 else None)
    (cm.CARPETA / ("elipses_sueltas_v2.json" if V2 else "elipses_sueltas.json")).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
