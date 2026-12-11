"""T08, intento 3: ¿por qué el juez reentrenado reconoce MEJOR a la mano suavizada (94 %) que a la sin suavizar (74 %)?
Compara, en píxeles del dibujo original, persona contra mano del grupo "examen" en el intento 2 (sin suavizar) y en el 3
(suavizada): largo de cada paso, fracción de pasos de 1 px o menos, intervalo de tiempo entre puntos, giro entre pasos
y número de puntos por trazo. [MEDIDO] con este script.
Comando (desde la raíz; CPU, sin torch):
  python -I proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento3/diagnostico.py
Salida: diagnostico.json
"""
import json
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent


def leer(ruta):
    with np.load(ruta) as z:
        meta = json.loads(str(z["meta"]))
        out = {"persona": [], "mano": []}
        for m in meta["dibujos"]:
            if m["grupo"] != "examen":
                continue
            a = z[m["clave"]]
            for n in np.unique(a[:, 3]):
                b = a[a[:, 3] == n][:, :3].astype(float)
                if len(b) >= 3:
                    b[:, :2] *= m["escala"]
                    out[m["origen"]].append(b)
    return out


def medidas(T):
    paso, dt, giro, n, rect = [], [], [], [], []
    for a in T:
        d = np.diff(a, axis=0)
        L = np.hypot(d[:, 0], d[:, 1])
        paso.append(L)
        dt.append(d[:, 2])
        n.append(len(a))
        s = d[L > 0, :2]
        if len(s) > 2:
            t = np.arctan2(s[:, 1], s[:, 0])
            giro.append(np.median(np.abs(np.angle(np.exp(1j * np.diff(t))))))
        # pasos exactamente horizontales o verticales (escalera de píxeles)
        rect.append(np.mean((np.abs(d[L > 0, 0]) < 1e-6) | (np.abs(d[L > 0, 1]) < 1e-6)) if (L > 0).any() else 0)
    paso, dt = np.concatenate(paso), np.concatenate(dt)
    q = lambda v: [round(float(x), 3) for x in np.quantile(v, [.1, .25, .5, .75, .9])]
    return dict(paso_px_cuantiles_10_25_50_75_90=q(paso), frac_pasos_hasta_1px=round(float((paso <= 1.0001).mean()), 3),
                frac_pasos_hasta_2px=round(float((paso <= 2.0001).mean()), 3),
                dt_ms_cuantiles=q(dt), giro_mediano=round(float(np.median(giro)), 4),
                puntos_por_trazo_mediana=float(np.median(n)), frac_pasos_horiz_o_vert=round(float(np.mean(rect)), 3))


def main():
    res = {}
    for nombre, ruta in [("intento2", CARPETA.parent / "examen_intento2" / "dibujos.npz"), ("intento3", CARPETA / "dibujos.npz")]:
        d = leer(ruta)
        for origen in ["persona", "mano"]:
            res[f"{nombre}_{origen}"] = medidas(d[origen])
            print(nombre, origen, res[f"{nombre}_{origen}"], flush=True)
    (CARPETA / "diagnostico.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
