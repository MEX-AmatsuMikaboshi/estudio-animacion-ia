"""T07 · Examen del nivel 2 (intento 1): prepara los dibujos de personas y de la máquina.

En sencillo:
  - PERSONAS: dibujos de la "reserva" de cada figura (el 40 % del que no salió ningún plan ni ningún trazo de
    entrenamiento de la mano v5), con el mismo filtro que los planes (la figura da la vuelta). Se reparten en
    entreno / validacion / examen para el juez. No se usan los que ya salieron en las hojas de esta carpeta.
  - MÁQUINA: el planeador (planes humanos de la parte "entreno") + la mano, con lambda = 1 (la forma se mueve
    hacia la de la persona del plan) [DECISIÓN DE DISEÑO: con lambda=1 Claude acertó 20/30 a ciegas y con 0, 24/30].
  - Mismo número de dibujos de cada lado y en cada grupo.
Comando (desde la raíz; usa la GPU para la mano, así que va con el vigilante):
  python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_2_figuras/examen/gpu_preparar.csv
         -- python -I proyectos/02_trazo_natural/nivel_2_figuras/examen/preparar.py --mano v5
Salida: dibujos.npz (cada dibujo como lista de trazos (x, y, t, número de trazo) en unidades del dibujo)
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[3] / "herramientas"))
sys.path.insert(0, str(CARPETA.parent))
import trazo_figuras as tf  # noqa: E402
import trazo_medidas as tm  # noqa: E402
import hoja_figuras as hf  # noqa: E402
from trazo_vigilante import esperar_si_caliente  # noqa: E402

CATS = ["circle", "square", "triangle", "hexagon", "star"]
CUOTAS = [("entreno", 300), ("validacion", 60), ("examen", 100)]   # dibujos por figura y por lado
MAX_REVISAR = 6000          # tope de dibujos de la reserva revisados por figura


def ya_usados():
    """Ids de personas que salieron en las hojas de nivel_2_figuras (no deben repetirse en el examen)."""
    out = set()
    for f in CARPETA.parent.glob("clave_hoja*.json"):
        for v in json.loads(f.read_text(encoding="utf8")).values():
            if v.get("origen") == "persona":
                out.add(str(v.get("plan_o_dibujo")))
    return out


def personas(cat, n, rng, fuera):
    c, _, reserva = tf.particion(cat)
    out = []
    for d in rng.permutation(reserva)[:MAX_REVISAR]:
        kid = str(c.ids[d])
        if kid in fuera:
            continue
        p, _ = tf.plan_de(c.dibujo(d), cat)
        if p is None:
            continue
        tr = [tm.limpiar(a) for a in c.dibujo(d)]
        tr = [a for a in tr if len(a) >= 3]
        out.append((tr, kid, float(c.escala[d])))
        if len(out) == n:
            return out
    raise ValueError(f"solo hay {len(out)}/{n} personas para {cat}")


def empacar_dibujo(trazos):
    return np.concatenate([np.c_[np.asarray(a, float)[:, :3], np.full(len(a), k)] for k, a in enumerate(trazos)]).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mano", choices=["v4", "v5"], default="v5")
    ap.add_argument("--lam", type=float, default=1.0)
    a = ap.parse_args()
    if a.mano == "v5":
        import trazo_mano_v5 as m5
        mano = m5.ManoV5()
    else:
        import trazo_mano_v4 as m4
        mano = m4.ManoV4()
    pl = tf.Planeador(mano=mano, lam=a.lam)
    fuera = ya_usados()
    rng = np.random.default_rng(7207)
    total = sum(c for _, c in CUOTAS)
    guardar, meta = {}, []
    for ci, cat in enumerate(CATS):
        hum = personas(cat, total, rng, fuera)
        maq = []
        for b in range(0, total, 50):                     # de 50 en 50, con el freno de la gráfica entre lotes
            esperar_si_caliente()
            maq += pl.dibujar(cat, n=min(50, total - b), semilla=72000 + 1000 * ci + b)
        k = 0
        for grupo, cuota in CUOTAS:
            for j in range(cuota):
                tr, kid, esc = hum[k]
                guardar[f"p{len(meta)}"] = empacar_dibujo(tr)
                meta.append(dict(clave=f"p{len(meta)}", origen="persona", categoria=cat, grupo=grupo, id=kid, escala=esc))
                d = maq[k]
                px = hf.a_pixeles(d["trazos"], d["plan"]["escala"], rng)
                guardar[f"m{len(meta)}"] = empacar_dibujo(px)
                guardar[f"g{len(meta)}"] = np.concatenate([np.c_[g, np.full(len(g), n)] for n, g in enumerate(d["guias"])]).astype(np.float32)
                meta.append(dict(clave=f"m{len(meta)}", origen="mano", categoria=cat, grupo=grupo, id=str(d["plan"].get("id")),
                                 escala=float(d["plan"]["escala"]), guia=f"g{len(meta)}"))
                k += 1
        print(f"{cat}: {total} personas y {total} de la mano", flush=True)
    guardar["meta"] = np.asarray(json.dumps(dict(mano=a.mano, paso_mano=int(mano.ck["paso"]), lam=a.lam, dibujos=meta), ensure_ascii=False))
    tmp = CARPETA / "dibujos_temporal.npz"
    np.savez_compressed(tmp, **guardar)
    tmp.replace(CARPETA / "dibujos.npz")
    print(f"guardé dibujos.npz: {len(meta)} dibujos (mano {a.mano}, paso {mano.ck['paso']}, lambda {a.lam})", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    import os
    os._exit(0)
