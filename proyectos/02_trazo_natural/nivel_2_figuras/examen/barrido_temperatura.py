"""T07, idea para el intento 2: ¿bajar la TEMPERATURA de la mano v5 (menos azar en cada paso) le quita el giro de más
sin perder naturalidad? Se mide contra las personas del grupo "validacion" de dibujos.npz (el examen no se toca).
Comando (desde la raíz; en CPU): python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py
         proyectos/02_trazo_natural/nivel_2_figuras/examen/barrido_temperatura.py
Salida: barrido_temperatura.json
"""
import json
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[3] / "herramientas"))
sys.path.insert(0, str(CARPETA.parent))
sys.path.insert(0, str(CARPETA))
import trazo_figuras as tf  # noqa: E402
import trazo_naturalidad as tn  # noqa: E402
import hoja_figuras as hf  # noqa: E402
import examen as e  # noqa: E402

CATS = e.CATS
N = 40


def medidas(T):
    giro = []
    for a in T:
        s = np.diff(a[:, :2], axis=0)
        s = s[np.hypot(*s.T) > 0]
        if len(s) > 2:
            t = np.arctan2(s[:, 1], s[:, 0])
            giro.append(np.median(np.abs(np.angle(np.exp(1j * np.diff(t))))))
    return dict(giro_mediano_rad=round(float(np.median(giro)), 3),
                quieto_al_final=round(float(np.mean([np.array_equal(a[-2, :2], a[-1, :2]) for a in T])), 3),
                duracion_mediana_ms=round(float(np.median([a[-1, 2] - a[0, 2] for a in T])), 1))


def main():
    import trazo_mano_v5 as m5
    mano = m5.ManoV5()
    meta, dib = e.leer()
    ref = tn.Referencia(por_categoria=300, semilla=11, categorias=CATS)
    hum = [dib[m["clave"]] for m in meta["dibujos"] if m["grupo"] == "validacion" and m["origen"] == "persona"]
    res = {"personas_validacion": dict(medidas([a for d in hum for a in d if len(a) >= 3]),
                                       naturalidad=tn.calificar(hum, ref, "p")["total"])}
    print("personas", res["personas_validacion"], flush=True)
    original = mano.dibujar
    for temp in [1.0, 0.8, 0.6]:
        mano.dibujar = lambda g, semilla=0, _t=temp: original(g, semilla=semilla, temperatura=_t)
        pl = tf.Planeador(mano=mano, lam=1.0)
        rng = np.random.default_rng(31)
        dibs, err = [], []
        for ci, cat in enumerate(CATS):
            for d in pl.dibujar(cat, n=N, semilla=81000 + 100 * ci):
                dibs.append(hf.a_pixeles(d["trazos"], d["plan"]["escala"], rng))
                err += [e.error_forma(a, g) for a, g in zip(d["trazos"], d["guias"])]
        r = medidas([a for d in dibs for a in d if len(a) >= 3])
        r["naturalidad"] = tn.calificar(dibs, ref, str(temp))["total"]
        r["forma_error_medio_pct"] = round(100 * float(np.mean(err)), 2)
        r["trazos_error_mas_10pct"] = int((np.asarray(err) > 0.1).sum())
        res[f"temperatura_{temp}"] = r
        print(temp, r, flush=True)
    (CARPETA / "barrido_temperatura.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    import os
    os._exit(0)
