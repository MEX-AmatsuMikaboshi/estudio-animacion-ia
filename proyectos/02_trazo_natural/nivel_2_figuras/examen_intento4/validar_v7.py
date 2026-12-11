"""T07, intento 4: ¿la mano v7 (metas quietas sin ruido) termina más como la persona que la v5?
Igual que ../examen_intento3/validar_v6.py (mismos planes, guías y personas del grupo "validacion" del intento 1;
el grupo "examen" no se toca), comparando v5 contra v7. Agrega "quieta al inicio".
Comando (desde la raíz; CPU, ~1 min):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/validar_v7.py
Salida: validar_v7.json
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


def quieto_al_inicio(T):
    return round(float(np.mean([np.array_equal(a[0, :2], a[1, :2]) for a in T])), 3)


def main():
    import trazo_mano_v5 as m5
    import trazo_mano_v7 as m7
    red = e.juez.crear_red()
    red.load_state_dict(torch.load(CARPETA.parent / "examen" / "juez_t07.pt", map_location="cpu")["red"])
    meta, dib = e.leer()
    ref = tn.Referencia(por_categoria=300, semilla=11, categorias=e.CATS)
    hum = [dib[m["clave"]] for m in meta["dibujos"] if m["grupo"] == "validacion" and m["origen"] == "persona"]
    th = [a for d in hum for a in d if len(a) >= 3]
    p = e.juez.predecir(red, [e.juez.rasgos_entrada(a) for a in th], torch.device("cpu"), tam=64)
    res = {"personas_validacion": dict(bt.medidas(th), quieto_al_inicio=quieto_al_inicio(th),
                                       naturalidad=tn.calificar(hum, ref, "p")["total"],
                                       juez_las_llama_persona=round(float((p > 0.5).mean()), 3))}
    print("personas", res["personas_validacion"], flush=True)
    for nombre, mano in [("v5", m5.ManoV5()), ("v7", m7.ManoV7())]:
        pl = tf.Planeador(mano=mano, lam=1.0)
        rng = np.random.default_rng(41)
        dibs, err = [], []
        for ci, cat in enumerate(e.CATS):
            for d in pl.dibujar(cat, n=N, semilla=83000 + 100 * ci):
                dibs.append(hf.a_pixeles(d["trazos"], d["plan"]["escala"], rng))
                err += [e.error_forma(a, g) for a, g in zip(d["trazos"], d["guias"])]
        T = [a for d in dibs for a in d if len(a) >= 3]
        r = bt.medidas(T)
        r["quieto_al_inicio"] = quieto_al_inicio(T)
        r["naturalidad"] = tn.calificar(dibs, ref, nombre)["total"]
        r["forma_error_medio_pct"] = round(100 * float(np.mean(err)), 2)
        r["trazos_error_mas_10pct"] = int((np.asarray(err) > 0.1).sum())
        q = e.juez.predecir(red, [e.juez.rasgos_entrada(a) for a in T], torch.device("cpu"), tam=64)
        r["juez_t07_la_llama_mano"] = round(float((q <= 0.5).mean()), 3)
        r["paso"] = int(mano.ck["paso"])
        res[nombre] = r
        print(nombre, r, flush=True)
    (CARPETA / "validar_v7.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    import os
    os._exit(0)
