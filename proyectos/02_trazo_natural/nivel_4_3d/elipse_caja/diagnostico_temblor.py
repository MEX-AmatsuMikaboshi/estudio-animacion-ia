"""T15 · Diagnóstico: ¿el temblor de más viene de la mano o del dibujante (tamaño y tiempo)?

Toma 300 trazos de diseñadores de la parte "vigilar" de la v13 (personas de la referencia, bocetos que la mano no vio
al aprender), los redibuja la mano v13 desde su guía, y compara el temblor (trazo_medidas, R5) de lo real contra lo
de la mano, en las mismas unidades y (a) con el tiempo de la mano, (b) estirado a la duración real del trazo.
Comando (desde la raíz, solo procesador):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/diagnostico_temblor.py
Salida: diagnostico_temblor.json. Todo [MEDIDO] con este script.
"""
import json
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[3] / "herramientas"))
import trazo_medidas as tm  # noqa: E402
from trazo_mano_v13 import DATOS13, ManoV13  # noqa: E402

N = 300


def temblor(a):
    return tm.rasgos_trazo(a).get("temblor_rms")


def main():
    z = np.load(DATOS13)
    T, it, G, ig = z["trazos"], z["inicio_trazo"], z["guias"], z["inicio_guia"]
    val = np.flatnonzero(z["parte"] == "prueba")
    rng = np.random.default_rng(0)
    val = rng.permutation(val)[:N]
    reales = [T[it[i]:it[i + 1]].astype(float) for i in val]
    guias = [G[ig[i]:ig[i + 1]].astype(float) for i in val]
    mano = ManoV13()
    hechos = []
    for a in range(0, N, 24):
        hechos += mano.dibujar(guias[a:a + 24], semilla=a)
    estirados = []
    for H, R in zip(hechos, reales):
        H = H.copy()
        if H[-1, 2] > 0:
            H[:, 2] *= (R[-1, 2] - R[0, 2]) / H[-1, 2]
        estirados.append(H)
    out = {}
    for nombre, cj in [("diseñador", reales), ("mano_v13_su_tiempo", hechos), ("mano_v13_tiempo_real", estirados)]:
        v = np.asarray([x for x in (temblor(a) for a in cj) if x is not None])
        dur = np.asarray([a[-1, 2] - a[0, 2] for a in cj])
        pasos = np.concatenate([np.hypot(*np.diff(a[:, :2], axis=0).T) for a in cj])
        out[nombre] = dict(n=int(len(v)), temblor_mediana=float(np.median(v)), temblor_p75=float(np.percentile(v, 75)),
                           duracion_mediana_ms=float(np.median(dur)), paso_mediano=float(np.median(pasos)),
                           puntos_mediana=float(np.median([len(a) for a in cj])))
        print(nombre, out[nombre], flush=True)
    out["_como"] = ("python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py "
                    "proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/diagnostico_temblor.py")
    (AQUI / "diagnostico_temblor.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
