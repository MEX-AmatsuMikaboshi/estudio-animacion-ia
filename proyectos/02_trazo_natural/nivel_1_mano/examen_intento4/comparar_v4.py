"""Intento 4, paso 1: la mano v4 (decide su propio tiempo) contra la v2 en las 480 guías de VALIDACIÓN del intento 2.

No es el examen: es la prueba para decidir si vale la pena abrir uno. Mide, para persona, v2 y v4:
  - el juez del intento 2 (entrenado contra la v2; a la v4 nunca la vio, así que solo es una pista);
  - medidas que NO dependen de ningún juez: giro entre pasos, autocorrelación del paso, pasitos cortos
    (donde_mira.camino), correlación paso-intervalo (como examen_intento3/paso_y_tiempo.py),
    primer y último intervalo, duración y puntos (examen.diagnostico);
  - naturalidad (trazo_naturalidad.py) y error de forma.
CPU. Comando: python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento4/comparar_v4.py [--temp_dt 1.0]
Salida: comparar_v4.json (o comparar_v4_tdt<valor>.json si se cambia la temperatura del tiempo)
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

CARPETA = Path(__file__).resolve().parent
EX2 = CARPETA.parent / "examen_intento2"
sys.path.insert(0, str(CARPETA))
import examen as ex  # noqa: E402
import donde_mira as dm  # noqa: E402
import trazo_mano_v4 as mano4  # noqa: E402


def corr_paso_tiempo(trazos):
    c = []
    for a in trazos:
        if len(a) < 8:
            continue
        d = np.hypot(*np.diff(a[:, :2], axis=0).T)[1:-1]
        dt = np.diff(a[:, 2])[1:-1]
        if np.std(dt) > 0 and np.std(d) > 0:
            c.append(np.corrcoef(dt, d)[0, 1])
    return [round(float(x), 3) for x in np.quantile(c, [.25, .5, .75])]


def main():
    temp_dt = float(sys.argv[sys.argv.index("--temp_dt") + 1]) if "--temp_dt" in sys.argv else 1.0
    torch.set_num_threads(4)
    dev = torch.device("cpu")
    red = ex.juez.crear_red()
    red.load_state_dict(torch.load(EX2 / "juez_t06.pt", map_location=dev)["red"])
    red.eval()
    ref = ex.naturalidad.Referencia(por_categoria=300, categorias=ex.mano.CATS)
    with np.load(EX2 / "pares.npz") as z:
        val = np.flatnonzero(z["grupo"] == "validacion")
        P, G, M = ex.por_trazo(z, "persona"), ex.por_trazo(z, "guia"), ex.por_trazo(z, "mano")
        esc = z["escala"]
    P = [P[i].astype(float) for i in val]
    M = [M[i].astype(float) for i in val]
    G = [G[i].astype(float) for i in val]
    m = mano4.ManoV4(dev=dev)
    gen = []
    for b in range(0, len(G), 120):
        gen += m.dibujar(G[b:b + 120], semilla=9300 + b, temp_dt=temp_dt)
    rng = np.random.default_rng(9400)
    v4 = [ex.mano.a_pixeles(a, esc[i], rng) for a, i in zip(gen, val)]

    def medir(trazos):
        p = ex.juez.predecir(red, [ex.juez.rasgos_entrada(a) for a in trazos], dev, tam=64)
        nat = ex.naturalidad.calificar([[a] for a in trazos], ref, "x")
        return dict(llamados_humanos_juez_intento2=int((p > .5).sum()), naturalidad=nat["total"],
                    naturalidad_por_rasgo={k: (v["nota"] if v else None) for k, v in nat["por_rasgo"].items()},
                    error_forma=round(float(np.mean([ex.error_forma(a, g) for a, g in zip(trazos, G)])), 4),
                    puntos_max=int(max(len(a) for a in trazos)), corr_paso_intervalo=corr_paso_tiempo(trazos),
                    **dm.camino(trazos), **{k: [round(x, 1) for x in v] if isinstance(v, list) else round(v, 3)
                                           for k, v in ex.diagnostico(trazos).items()})

    res = {"_como": "python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento4/comparar_v4.py"
                    + (f" --temp_dt {temp_dt}" if temp_dt != 1.0 else ""),
           "_mano_v4_paso": int(m.ck["paso"]), "_temp_dt": temp_dt, "n": len(val),
           "persona": medir(P), "mano_v2": medir(M), "mano_v4": medir(v4)}
    ex.escribir("comparar_v4.json" if temp_dt == 1.0 else f"comparar_v4_tdt{temp_dt}.json", res)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
