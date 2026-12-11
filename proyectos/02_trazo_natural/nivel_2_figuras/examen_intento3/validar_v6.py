"""T07, intento 3: ¿la mano v6 (practicó más el final del trazo) termina más como la persona que la v5?
Se dibujan los MISMOS planes y guías con v5 y v6 (temperatura 1, lambda 1) y se mide contra las personas del grupo
"validacion" del intento 1 (el grupo "examen" no se toca):
  - giro entre pasos, quedarse quieta al final, duración, naturalidad y forma (como barrido_temperatura.py);
  - qué fracción de los trazos de la mano reconoce como "mano" el juez del intento 1 (juez_t07.pt; entrenado contra
    la v5, así que es solo una pista: el examen de verdad reentrena el juez desde cero).
Comando (desde la raíz; CPU, ~1 min):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento3/validar_v6.py
Salida: validar_v6.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[3] / "herramientas"))
sys.path.insert(0, str(CARPETA.parent))
sys.path.insert(0, str(CARPETA.parent / "examen"))
import trazo_figuras as tf  # noqa: E402
import trazo_naturalidad as tn  # noqa: E402
import hoja_figuras as hf  # noqa: E402
import examen as e  # noqa: E402   (../examen/examen.py)
import barrido_temperatura as bt  # noqa: E402

N = 40


def main():
    import trazo_mano_v5 as m5
    import trazo_mano_v6 as m6
    red = e.juez.crear_red()
    red.load_state_dict(torch.load(CARPETA.parent / "examen" / "juez_t07.pt", map_location="cpu")["red"])
    meta, dib = e.leer()
    ref = tn.Referencia(por_categoria=300, semilla=11, categorias=e.CATS)
    hum = [dib[m["clave"]] for m in meta["dibujos"] if m["grupo"] == "validacion" and m["origen"] == "persona"]
    th = [a for d in hum for a in d if len(a) >= 3]
    p = e.juez.predecir(red, [e.juez.rasgos_entrada(a) for a in th], torch.device("cpu"), tam=64)
    res = {"personas_validacion": dict(bt.medidas(th), naturalidad=tn.calificar(hum, ref, "p")["total"],
                                       juez_las_llama_persona=round(float((p > 0.5).mean()), 3))}
    print("personas", res["personas_validacion"], flush=True)
    for nombre, mano in [("v5", m5.ManoV5()), ("v6", m6.ManoV6())]:
        pl = tf.Planeador(mano=mano, lam=1.0)
        rng = np.random.default_rng(41)
        dibs, err = [], []
        for ci, cat in enumerate(e.CATS):
            for d in pl.dibujar(cat, n=N, semilla=83000 + 100 * ci):
                dibs.append(hf.a_pixeles(d["trazos"], d["plan"]["escala"], rng))
                err += [e.error_forma(a, g) for a, g in zip(d["trazos"], d["guias"])]
        T = [a for d in dibs for a in d if len(a) >= 3]
        r = bt.medidas(T)
        r["naturalidad"] = tn.calificar(dibs, ref, nombre)["total"]
        r["forma_error_medio_pct"] = round(100 * float(np.mean(err)), 2)
        r["trazos_error_mas_10pct"] = int((np.asarray(err) > 0.1).sum())
        q = e.juez.predecir(red, [e.juez.rasgos_entrada(a) for a in T], torch.device("cpu"), tam=64)
        r["juez_t07_la_llama_mano"] = round(float((q <= 0.5).mean()), 3)
        r["paso"] = int(mano.ck["paso"])
        res[nombre] = r
        print(nombre, r, flush=True)
    (CARPETA / "validar_v6.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    import os
    os._exit(0)
