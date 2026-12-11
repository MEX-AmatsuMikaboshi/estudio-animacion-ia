"""T08, intento 2: ¿la mano v8 (que practicó con rasgos) dibuja los rasgos más como la persona que la v7?

En sencillo:
  - Modelos (guías): 60 dibujos por rasgo de la "reserva" de trazo_mano_v8 (cubetas 6–9, sin personas del examen 1);
    la v8 NUNCA vio esos dibujos. Se toman del final de la reserva (orden por id) para no gastar los del examen 2.
  - Personas: el grupo "validacion" del examen 1 (60 por rasgo; ni la v7 ni la v8 las vieron).
  - Se miden por rasgo: velocidad media del dibujo, duración, giro entre pasos, quieta al final, temblor
    (trazo_naturalidad), naturalidad total, forma y cuántos trazos llama "persona" el juez del examen 1.
Comando (desde la raíz; CPU):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento2/validar_v8.py
Salida: validar_v8.json
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import torch

CARPETA = Path(__file__).resolve().parent
N3 = CARPETA.parent
sys.path.insert(0, str(N3.parents[2] / "herramientas"))
sys.path.insert(0, str(N3.parent / "nivel_2_figuras"))
import trazo_datos  # noqa: E402
import trazo_naturalidad as tn  # noqa: E402
import hoja_figuras as hf  # noqa: E402


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


e3 = cargar("examen_n3", N3 / "examen.py")
p3 = cargar("preparar_n3", N3 / "preparar.py")
bt = cargar("barrido_n2", N3.parent / "nivel_2_figuras" / "examen" / "barrido_temperatura.py")
N = 60


def resumen(dibs, ref, nombre, red):
    T = [a for d in dibs for a in d if len(a) >= 3]
    r = bt.medidas(T)
    cal = tn.calificar(dibs, ref, nombre)
    r["naturalidad"] = cal["total"]
    r["naturalidad_por_medida"] = {k: (v["nota"] if v else None) for k, v in cal["por_rasgo"].items()}
    r["vel_media_mediana"] = round(float(np.median([e3.rasgos_dibujo(d)["vel_media"] for d in dibs])), 3)
    q = e3.juez.predecir(red, [e3.juez.rasgos_entrada(a) for a in T], torch.device("cpu"), tam=64)
    r["juez_t08_la_llama_persona"] = round(float((q > 0.5).mean()), 3)
    return r


def main():
    import trazo_mano_v7 as m7
    import trazo_mano_v8 as m8
    red = e3.juez.crear_red()
    red.load_state_dict(torch.load(N3 / "juez_t08.pt", map_location="cpu")["red"])
    meta, dib = e3.leer()
    ref = tn.Referencia(por_categoria=300, semilla=11, categorias=e3.CATS)
    modelos = {}
    for cat in e3.CATS:
        c = trazo_datos.Conjunto(cat)
        res_idx = np.asarray([d for d in range(c.n_dibujos) if m8.es_reserva(cat, c.ids[d])])
        res_idx = res_idx[np.argsort(c.ids[res_idx])][::-1]          # del final: el examen 2 toma del principio
        modelos[cat] = p3.tomar(c, res_idx, N)
    res = {"nota": "modelos = reserva v8 (no vista); personas = grupo validacion del examen 1"}
    hum = {cat: [dib[m["clave"]] for m in meta["dibujos"]
                 if m["grupo"] == "validacion" and m["origen"] == "persona" and m["categoria"] == cat] for cat in e3.CATS}
    res["personas"] = resumen([d for v in hum.values() for d in v], ref, "p", red)
    res["personas_por_rasgo"] = {cat: resumen(hum[cat], ref, "p", red) for cat in e3.CATS}
    print("personas", res["personas"], flush=True)
    # opcional: nombre=ruta.pt ... para comparar varios puntos de control de la v8 (si no, v8 = mano_v8.pt)
    extra = [x.split("=", 1) for x in sys.argv[1:] if "=" in x]
    manos = [("v7", lambda: m7.ManoV7())] + ([(n, lambda r=r: m8.ManoV8(ruta=str(N3.parents[2] / r))) for n, r in extra]
                                             or [("v8", lambda: m8.ManoV8())])
    nombres = [n for n, _ in manos]
    for nombre, hacer in manos:
        mano = hacer()
        rng = np.random.default_rng(91)
        todos, err, por = [], [], {}
        for ci, cat in enumerate(e3.CATS):
            hechos = p3.redibujar(mano, modelos[cat], semilla=91000 + 1000 * ci)
            dibs = []
            for (trazos, gs), (_, _, esc) in zip(hechos, modelos[cat]):
                dibs.append(hf.a_pixeles(trazos, esc, rng))
                err += [e3.error_forma(a, g) for a, g in zip(trazos, gs)]
            por[cat] = resumen(dibs, ref, nombre, red)
            todos += dibs
        r = resumen(todos, ref, nombre, red)
        r["forma_error_medio_pct"] = round(100 * float(np.mean(err)), 2)
        r["paso"] = int(mano.ck["paso"])
        r["por_rasgo"] = por
        res[nombre] = r
        print(nombre, {k: v for k, v in r.items() if k != "por_rasgo"}, flush=True)
    print("velocidad media (mediana) por rasgo  persona / " + " / ".join(nombres) + ":", flush=True)
    for cat in e3.CATS:
        print(f"  {cat:6s} {res['personas_por_rasgo'][cat]['vel_media_mediana']:.3f} / "
              + " / ".join(f"{res[n]['por_rasgo'][cat]['vel_media_mediana']:.3f}" for n in nombres), flush=True)
    salida = "validar_v8.json" if not extra else "validar_v8_" + "_".join(n for n, _ in extra) + ".json"
    (CARPETA / salida).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    import os
    os._exit(0)
