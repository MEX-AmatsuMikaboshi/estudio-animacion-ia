"""T07 · ¿La mano v5 (que practicó con figuras) se sale menos de la guía que la v4?

Los MISMOS planes y las MISMAS guías (lambda = 1) se dibujan con la v4 y con la v5. Se mide:
  - error de forma por trazo (trazo_mano.error_guia: distancia media trazo-guía / tamaño de la guía);
  - cuántos trazos se "descarrilan" (error > 10 % y > 25 % del tamaño) [DECISIÓN DE DISEÑO: umbrales];
  - naturalidad (trazo_naturalidad.calificar) contra personas de las mismas figuras, y la de personas de la
    reserva como punto de comparación.
Comando (desde la raíz; usa la GPU, así que va con el vigilante y sin otro entrenamiento corriendo):
  python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_2_figuras/gpu_comparar_v5.csv
         -- python -I proyectos/02_trazo_natural/nivel_2_figuras/comparar_v5.py
Salida: comparar_v5.json
"""
import json
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[2] / "herramientas"))
sys.path.insert(0, str(CARPETA))
import trazo_figuras as tf  # noqa: E402
import trazo_mano as m1  # noqa: E402
import trazo_naturalidad as tn  # noqa: E402
import hoja_figuras as hf  # noqa: E402

CATS = ["circle", "square", "triangle", "hexagon", "star"]
N = 40            # dibujos por figura


def main():
    import trazo_mano_v4 as m4
    import trazo_mano_v5 as m5
    manos = {"v4": m4.ManoV4(), "v5": m5.ManoV5()}
    ref = tn.Referencia(por_categoria=300, semilla=11, categorias=CATS)
    pl = tf.Planeador(lam=1.0)
    rng_h = np.random.default_rng(99)
    res = {"n_por_figura": N, "lambda": 1.0, "por_mano": {}}
    # personas de la reserva (punto de comparación para la naturalidad)
    hum = []
    for cat in CATS:
        hum += [tr for tr, _ in hf.humanos(cat, N, rng_h)]
    res["personas_reserva"] = {"naturalidad": tn.calificar(hum, ref, "personas")["total"], "n_dibujos": len(hum)}
    for nombre, mano in manos.items():
        pl.mano = mano
        errs, dibs, por_cat = [], [], {}
        for ci, cat in enumerate(CATS):
            rng = np.random.default_rng(500 + ci)
            e_cat = []
            for d in pl.dibujar(cat, n=N, semilla=9100 + 100 * ci):     # misma semilla = mismos planes y guías
                px = hf.a_pixeles(d["trazos"], d["plan"]["escala"], rng)
                dibs.append(px)
                e_cat += [m1.error_guia(a, g) for a, g in zip(d["trazos"], d["guias"])]
            e_cat = np.asarray(e_cat)
            por_cat[cat] = {"error_mediano_pct": round(100 * float(np.median(e_cat)), 2),
                            "trazos_error_mas_10pct": int((e_cat > 0.10).sum()),
                            "trazos_error_mas_25pct": int((e_cat > 0.25).sum()), "trazos": int(len(e_cat))}
            errs.append(e_cat)
        e = np.concatenate(errs)
        cal = tn.calificar(dibs, ref, nombre)
        res["por_mano"][nombre] = {"error_medio_pct": round(100 * float(e.mean()), 2),
                                   "error_mediano_pct": round(100 * float(np.median(e)), 2),
                                   "trazos_error_mas_10pct": int((e > 0.10).sum()),
                                   "trazos_error_mas_25pct": int((e > 0.25).sum()), "trazos": int(len(e)),
                                   "naturalidad": cal["total"],
                                   "naturalidad_por_rasgo": {k: (v["nota"] if v else None) for k, v in cal["por_rasgo"].items()},
                                   "por_figura": por_cat}
        print(nombre, json.dumps({k: v for k, v in res["por_mano"][nombre].items() if k != "por_figura"}, ensure_ascii=False), flush=True)
    print("personas", res["personas_reserva"], flush=True)
    (CARPETA / "comparar_v5.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")
    print("guardé comparar_v5.json", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    import os
    os._exit(0)
