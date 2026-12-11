"""¿El largo de cada paso sigue a su intervalo de tiempo? (correlación dentro de cada trazo, validación del intento 2)

En la pantalla, si un intervalo dura el doble, la pluma avanza más o menos el doble. Si al suavizar los datos
por PUNTOS (v3) se borró esa relación, la mano v3 la tendrá más débil que la persona.
Comando: python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento3/paso_y_tiempo.py [--v3]
Salida: paso_y_tiempo.json
"""
import json
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
EX2 = CARPETA.parent / "examen_intento2"
sys.path.insert(0, str(CARPETA))
import examen as ex  # noqa: E402


def corr(trazos):
    c = []
    for a in trazos:
        if len(a) < 8:
            continue
        d = np.hypot(*np.diff(a[:, :2], axis=0).T)[1:-1]
        dt = np.diff(a[:, 2])[1:-1]
        if np.std(dt) > 0 and np.std(d) > 0:
            c.append(np.corrcoef(dt, d)[0, 1])
    return [round(float(x), 3) for x in np.quantile(c, [.25, .5, .75])]


def main():
    with np.load(EX2 / "pares.npz") as z:
        val = np.flatnonzero(z["grupo"] == "validacion")
        P, M, C = ex.por_trazo(z, "persona"), ex.por_trazo(z, "mano"), ex.por_trazo(z, "continua")
        G, esc = ex.por_trazo(z, "guia"), z["escala"]
    res = {"persona": corr([P[i] for i in val]), "mano_v2_pixeles": corr([M[i] for i in val]),
           "mano_v2_continua": corr([C[i] for i in val])}
    if "--v3" in sys.argv:
        import torch
        import trazo_mano_v3 as mano3
        m = mano3.ManoV3(dev=torch.device("cpu"))
        gen = []
        Gs = [G[i].astype(float) for i in val]
        for b in range(0, len(Gs), 120):
            gen += m.dibujar(Gs[b:b + 120], semilla=8300 + b)
        rng = np.random.default_rng(8400)
        res["mano_v3_pixeles"] = corr([ex.mano.a_pixeles(a, esc[i], rng) for a, i in zip(gen, val)])
        res["mano_v3_paso"] = int(m.ck["paso"])
    ex.escribir("paso_y_tiempo.json", res)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
