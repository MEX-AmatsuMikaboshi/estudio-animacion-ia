"""Intento 2, paso 1: comparar la mano v1 y la v2 en las 480 guías de VALIDACIÓN del intento 1 (no en el examen).

Juez: el del intento 1 (nivel_1_mano/examen/juez_t06.pt), entrenado contra la v1. Mide cuántos trazos de cada
mano llama "humanos" y los tiempos de entrada y salida. Corre en CPU (no usa la gráfica).
Comando (desde la raíz):  python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/comparar_v1.py
Salida: comparar_v1.json en esta carpeta.
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

CARPETA = Path(__file__).resolve().parent
EX1 = CARPETA.parent / "examen"
sys.path.insert(0, str(CARPETA.parents[3] / "herramientas"))
import trazo_juez as juez  # noqa: E402
import trazo_mano as mano  # noqa: E402
import trazo_mano_v2 as mano2  # noqa: E402


def por_trazo(z, nombre):
    P, I = z[nombre], z["inicio_" + nombre]
    return [P[a:b] for a, b in zip(I[:-1], I[1:])]


def q(v):
    return [round(float(x), 1) for x in np.quantile(v, [.25, .5, .75])]


def resumen(trazos, p):
    return dict(llamados_humanos=int((p > .5).sum()), n=len(trazos), p_media=round(float(p.mean()), 4),
                primer_intervalo_ms=q([a[1, 2] - a[0, 2] for a in trazos]),
                ultimo_intervalo_ms=q([a[-1, 2] - a[-2, 2] for a in trazos]),
                duracion_ms=q([a[-1, 2] for a in trazos]), puntos=q([len(a) for a in trazos]),
                puntos_max=int(max(len(a) for a in trazos)))


def main():
    torch.set_num_threads(4)
    dev = torch.device("cpu")
    red = juez.crear_red()
    red.load_state_dict(torch.load(EX1 / "juez_t06.pt", map_location=dev)["red"])
    red.eval()
    with np.load(EX1 / "pares.npz") as z:
        val = np.flatnonzero(z["grupo"] == "validacion")
        personas, maquinas, guias = por_trazo(z, "persona"), por_trazo(z, "mano"), por_trazo(z, "guia")
        escalas = z["escala"]
    personas = [personas[i] for i in val]
    v1 = [maquinas[i] for i in val]
    G = [guias[i].astype(float) for i in val]
    m = mano2.ManoV2(dev=dev)
    gen = []
    for b in range(0, len(G), 120):
        gen += m.dibujar(G[b:b + 120], semilla=7100 + b)
    rng = np.random.default_rng(7200)
    v2 = [mano.a_pixeles(a, escalas[i], rng) for a, i in zip(gen, val)]

    def juzgar(trazos):
        return juez.predecir(red, [juez.rasgos_entrada(a) for a in trazos], dev, tam=64)

    res = {"_como": "python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/comparar_v1.py",
           "_juez": "nivel_1_mano/examen/juez_t06.pt (entrenado contra la v1)",
           "persona": resumen(personas, juzgar(personas)), "mano_v1": resumen(v1, juzgar(v1)),
           "mano_v2": resumen(v2, juzgar(v2)),
           "error_forma_medio_v1": round(float(np.mean([mano.error_guia(a, g) for a, g in zip(v1, G) if len(a) < 3000])), 4),
           "error_forma_medio_v2": round(float(np.mean([mano.error_guia(a, g) for a, g in zip(v2, G)])), 4)}
    (CARPETA / "comparar_v1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
