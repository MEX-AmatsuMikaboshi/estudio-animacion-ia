"""T15 intento 3 · ¿Cuántas veces repasa un diseñador la misma línea de contorno? [MEDIDO con este script]

En sencillo: para cada trazo de contorno (etiquetas 0, 1, 2 y 24 de OpenSketch) miro si al menos el 70 % de sus
puntos caen a 3 píxeles o menos de un trazo de contorno ANTERIOR del mismo boceto. Si sí, es un "repaso".
La fracción de repasos es la cifra que usa el planeador v2 (comun.V2["prob_repaso"], antes 0,15 supuesta).
Solo se miden las personas de la REFERENCIA (las del control quedan para el examen).
Los umbrales 70 % y 3 px son [DECISIÓN DE DISEÑO]; también se dan con 2 y 5 px para ver cuánto dependen.

Comando (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/medir_repasos.py
Salida: medir_repasos.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as cm  # noqa: E402


def denso(p, paso):
    out = [p[:1]]
    for a, b in zip(p[:-1], p[1:]):
        n = int(min(np.ceil(np.hypot(*(b - a)) / paso), 2000))
        if n > 1:
            out.append(a + (b - a) * (np.arange(1, n + 1)[:, None] / n))
        else:
            out.append(b[None])
    return np.concatenate(out)


def main():
    bocetos = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    res = {}
    for umbral_px in (2.0, 3.0, 5.0):
        n_cont, n_rep, por_persona = 0, 0, {}
        for b in bocetos:
            prev = []
            for e, a in zip(b["etiquetas"], b["trazos"]):
                if e not in cm.GRUPO_CONTORNO:
                    continue
                p = a[:, :2] * b["escala_px"]           # de vuelta a píxeles del boceto
                if len(p) < 3:
                    continue
                n_cont += 1
                rep = False
                if prev:
                    arbol = cKDTree(np.concatenate(prev))
                    d, _ = arbol.query(p, k=1)
                    rep = bool(np.mean(d <= umbral_px) >= 0.70)
                n_rep += rep
                pp = por_persona.setdefault(b["persona"], [0, 0])
                pp[0] += 1
                pp[1] += rep
                prev.append(denso(p, 1.0))
        res[f"{umbral_px:g}px"] = dict(trazos_contorno=n_cont, repasos=n_rep, fraccion=round(n_rep / max(n_cont, 1), 4),
                                       por_persona={k: round(v[1] / max(v[0], 1), 4) for k, v in por_persona.items()})
        print(umbral_px, res[f"{umbral_px:g}px"], flush=True)
    out = dict(_como="python -I proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/medir_repasos.py",
               _que="fracción de trazos de contorno que repasan (>= 70 % de puntos a <= N px) un contorno anterior",
               personas=cm.REFERENCIA, resultados=res)
    (cm.CARPETA / "medir_repasos.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
