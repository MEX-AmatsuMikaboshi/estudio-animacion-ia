"""T08, intento 2: prepara el examen del nivel 3 con la MANO v8 (corrida 3: nivel_3_rasgos/mano_v8_c3.pt).

Igual que ../preparar.py (mismas categorías, filtro, cuotas, guías perfectas, orden y pausas del modelo humano), con
estos cambios [DECISIÓN DE DISEÑO]:
  - Personas Y modelos salen SOLO de la "reserva" de trazo_mano_v8 (cubetas 6–9 del md5 del id, sin las personas del
    examen 1): la v8 nunca vio a ninguno.
  - Se quitan los 200 últimos de la reserva (orden por id), que es de donde validar_v8.py tomó sus 60 modelos.
  - Lo que queda se reparte al azar (semilla 8102, un sorteo APARTE del de a_pixeles para poder reproducirlo)
    en mitad A = modelos y mitad B = personas.
Comando (desde la raíz; en el procesador):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento2/preparar.py
Salida: dibujos.npz, hoja_mano.png, hoja_humanos.png en esta carpeta.
"""
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
N3 = CARPETA.parent
sys.path.insert(0, str(N3.parents[2] / "herramientas"))
sys.path.insert(0, str(N3.parent / "nivel_2_figuras"))
import trazo_datos  # noqa: E402
import hoja_figuras as hf  # noqa: E402

spec = importlib.util.spec_from_file_location("preparar_n3", N3 / "preparar.py")
p3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p3)
PT = N3 / "mano_v8_c3.pt"
SEMILLA_PARTIR = 8102
SEMILLA_PIXELES = 8103


def main():
    import trazo_mano_v8 as m8
    t0 = time.time()
    mano = m8.ManoV8(ruta=str(PT))
    rng_p = np.random.default_rng(SEMILLA_PARTIR)
    rng = np.random.default_rng(SEMILLA_PIXELES)
    total = sum(c for _, c in p3.CUOTAS)
    guardar, meta = {}, []
    celdas_mano, celdas_hum = [], []
    for ci, cat in enumerate(p3.CATS):
        c = trazo_datos.Conjunto(cat)
        res_idx = np.asarray([d for d in range(c.n_dibujos) if m8.es_reserva(cat, c.ids[d])])
        res_idx = res_idx[np.argsort(c.ids[res_idx])][:-200]
        orden = rng_p.permutation(res_idx)
        a_idx, b_idx = orden[: len(orden) // 2], orden[len(orden) // 2:]
        modelos = p3.tomar(c, a_idx, total)
        hum = p3.tomar(c, b_idx, total)
        maq = []
        for b in range(0, total, 50):
            maq += p3.redibujar(mano, modelos[b:b + 50], semilla=180000 + 1000 * ci + b)
        for k in range(total):
            grupo = "entreno" if k < 300 else ("validacion" if k < 360 else "examen")
            tr, kid, esc = hum[k]
            guardar[f"p{len(meta)}"] = p3.empacar(tr)
            meta.append(dict(clave=f"p{len(meta)}", origen="persona", categoria=cat, grupo=grupo, id=kid, escala=esc))
            trazos, gs = maq[k]
            px = hf.a_pixeles(trazos, modelos[k][2], rng)
            guardar[f"m{len(meta)}"] = p3.empacar(px)
            guardar[f"g{len(meta)}"] = p3.empacar(gs, cols=2)
            meta.append(dict(clave=f"m{len(meta)}", origen="mano", categoria=cat, grupo=grupo, id=modelos[k][1],
                             escala=modelos[k][2], guia=f"g{len(meta)}"))
            if grupo == "examen" and len(celdas_mano) < 10 * (ci + 1):
                celdas_mano.append((gs, px))
                celdas_hum.append((None, tr))
        print(f"{cat}: {total} personas y {total} de la mano; reserva {len(res_idx)} ({time.time() - t0:.0f} s)", flush=True)
    assert p3.CUOTAS == [("entreno", 300), ("validacion", 60), ("examen", 100)]
    guardar["meta"] = np.asarray(json.dumps(dict(mano="v8_c3", paso_mano=int(mano.ck["paso"]), temperatura=1.0,
                                                 guia="dibujo humano de la reserva v8 (mitad A), vuelto perfecto",
                                                 dibujos=meta), ensure_ascii=False))
    tmp = CARPETA / "dibujos_temporal.npz"
    np.savez_compressed(tmp, **guardar)
    tmp.replace(CARPETA / "dibujos.npz")
    rot = [f"{p3.CATS[i // 10]}" for i in range(len(celdas_mano))]
    hf.hoja(celdas_mano, CARPETA / "hoja_mano.png", columnas=10, rotulos=rot,
            titulo="Mano v8 (c3): 10 de cada rasgo (gris = guía; color = velocidad, rojo rápido; verde = inicio)")
    hf.hoja(celdas_hum, CARPETA / "hoja_humanos.png", columnas=10, rotulos=rot,
            titulo="Personas (Quick, Draw!, reserva v8): 10 de cada rasgo")
    print(f"guardé dibujos.npz: {len(meta)} dibujos (mano v8 c3, paso {mano.ck['paso']}); {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    import os
    os._exit(0)
