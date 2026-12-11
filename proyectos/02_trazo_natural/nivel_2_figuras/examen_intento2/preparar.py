"""T07 · Examen del nivel 2, intento 2. Igual que ../examen/preparar.py con tres cambios:
  1) la mano v5 dibuja con TEMPERATURA 0,7 (menos azar en cada paso). Por qué: en ../examen/barrido_temperatura.json
     (solo dibujos de validación) bajar la temperatura le quitó giro de más (1,0: 0,124 rad; 0,6: 0,100; personas 0,084)
     y alargó los trazos hacia lo humano, sin bajar la naturalidad. [MEDIDO] 0,7 = punto medio [DECISIÓN DE DISEÑO];
  2) personas NUEVAS: se excluyen las del intento 1 y las de las hojas;
  3) otras semillas.
Comando (desde la raíz; en CPU, ~30 s):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento2/preparar.py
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

TEMPERATURA = 0.7


def main():
    import trazo_mano_v5 as m5
    mano = m5.ManoV5()
    original = mano.dibujar
    mano.dibujar = lambda g, semilla=0: original(g, semilla=semilla, temperatura=TEMPERATURA)
    pl = tf.Planeador(mano=mano, lam=1.0)
    fuera = p1.ya_usados()
    with np.load(CARPETA.parent / "examen" / "dibujos.npz") as z:
        fuera |= {m["id"] for m in json.loads(str(z["meta"]))["dibujos"] if m["origen"] == "persona"}
    print("personas excluidas (hojas + intento 1):", len(fuera), flush=True)
    rng = np.random.default_rng(7307)
    total = sum(c for _, c in p1.CUOTAS)
    guardar, meta = {}, []
    for ci, cat in enumerate(p1.CATS):
        hum = p1.personas(cat, total, rng, fuera)
        maq = []
        for b in range(0, total, 50):
            esperar_si_caliente()
            maq += pl.dibujar(cat, n=min(50, total - b), semilla=73000 + 1000 * ci + b)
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
    guardar["meta"] = np.asarray(json.dumps(dict(mano="v5", paso_mano=int(mano.ck["paso"]), lam=1.0, temperatura=TEMPERATURA,
                                                 dibujos=meta), ensure_ascii=False))
    tmp = CARPETA / "dibujos_temporal.npz"
    np.savez_compressed(tmp, **guardar)
    tmp.replace(CARPETA / "dibujos.npz")
    print(f"guardé dibujos.npz: {len(meta)} dibujos (mano v5, paso {mano.ck['paso']}, temperatura {TEMPERATURA})", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    import os
    os._exit(0)
