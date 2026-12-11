"""T07 · Examen del nivel 2, intento 4. Igual que ../examen/preparar.py con tres cambios:
  1) dibuja la mano v7 (herramientas/trazo_mano_v7.py: metas quietas sin ruido), temperatura 1, lambda 1;
  2) personas NUEVAS: se excluyen las de las hojas y las de los intentos 1 y 2 (el 3 no abrió examen);
  3) otras semillas.
Comando (desde la raíz; en CPU, ~30 s):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/preparar.py
"""
import json
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[3] / "herramientas"))
sys.path.insert(0, str(CARPETA.parent))
sys.path.insert(0, str(CARPETA.parent / "examen"))
import trazo_figuras as tf  # noqa: E402
import hoja_figuras as hf  # noqa: E402
import preparar as p1  # noqa: E402   (../examen/preparar.py)
from trazo_vigilante import esperar_si_caliente  # noqa: E402


def main():
    import trazo_mano_v7 as m7
    mano = m7.ManoV7()
    pl = tf.Planeador(mano=mano, lam=1.0)
    fuera = p1.ya_usados()
    for previo in ["examen", "examen_intento2"]:
        with np.load(CARPETA.parent / previo / "dibujos.npz") as z:
            fuera |= {m["id"] for m in json.loads(str(z["meta"]))["dibujos"] if m["origen"] == "persona"}
    print("personas excluidas (hojas + intentos 1 y 2):", len(fuera), flush=True)
    rng = np.random.default_rng(7407)
    total = sum(c for _, c in p1.CUOTAS)
    guardar, meta = {}, []
    for ci, cat in enumerate(p1.CATS):
        hum = p1.personas(cat, total, rng, fuera)
        maq = []
        for b in range(0, total, 50):
            esperar_si_caliente()
            maq += pl.dibujar(cat, n=min(50, total - b), semilla=74000 + 1000 * ci + b)
        k = 0
        for grupo, cuota in p1.CUOTAS:
            for j in range(cuota):
                tr, kid, esc = hum[k]
                guardar[f"p{len(meta)}"] = p1.empacar_dibujo(tr)
                meta.append(dict(clave=f"p{len(meta)}", origen="persona", categoria=cat, grupo=grupo, id=kid, escala=esc))
                d = maq[k]
                px = hf.a_pixeles(d["trazos"], d["plan"]["escala"], rng)
                guardar[f"m{len(meta)}"] = p1.empacar_dibujo(px)
                guardar[f"g{len(meta)}"] = np.concatenate([np.c_[g, np.full(len(g), n)] for n, g in enumerate(d["guias"])]).astype(np.float32)
                meta.append(dict(clave=f"m{len(meta)}", origen="mano", categoria=cat, grupo=grupo, id=str(d["plan"].get("id")),
                                 escala=float(d["plan"]["escala"]), guia=f"g{len(meta)}"))
                k += 1
        print(f"{cat}: {total} personas y {total} de la mano", flush=True)
    guardar["meta"] = np.asarray(json.dumps(dict(mano="v7", paso_mano=int(mano.ck["paso"]), lam=1.0, temperatura=1.0,
                                                 dibujos=meta), ensure_ascii=False))
    tmp = CARPETA / "dibujos_temporal.npz"
    np.savez_compressed(tmp, **guardar)
    tmp.replace(CARPETA / "dibujos.npz")
    print(f"guardé dibujos.npz: {len(meta)} dibujos (mano v7, paso {mano.ck['paso']}, temperatura 1)", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    import os
    os._exit(0)
