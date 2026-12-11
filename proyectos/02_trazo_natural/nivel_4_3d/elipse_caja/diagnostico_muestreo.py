"""T15 · Muestreo de los trazos: puntos por trazo, ms entre puntos y paso relativo, mano contra diseñadores del control.
[MEDIDO con este script]. Comando (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/diagnostico_muestreo.py
Salida: diagnostico_muestreo.json
"""
import json

import numpy as np

import comun as cm
import juez_cpu as jc


def q(v):
    return [round(float(x), 4) for x in np.percentile(v, [10, 25, 50, 75, 90])]


def medir(lista):
    pts, dt, paso, dur = [], [], [], []
    for a in lista:
        if len(a) < 3:
            continue
        b = jc.por_trazo(a)
        d = np.diff(b, axis=0)
        pts.append(len(a))
        dt.extend(d[:, 2].tolist())
        paso.extend(np.hypot(d[:, 0], d[:, 1]).tolist())
        dur.append(b[-1, 2])
    return dict(n=len(pts), puntos=q(pts), ms_entre_puntos=q(dt), paso_rel_al_trazo=q(paso), dur_ms=q(dur),
                frac_dt_cero=round(float(np.mean(np.asarray(dt) <= 0)), 4))


def main():
    z = np.load(cm.CARPETA / "trazos_mano_juez.npz")
    mano = jc.leer_lista(z, "pru")
    ctl = [a for b in cm.cargar_opensketch(cm.CONTROL) for a in b]
    out = dict(_nota="percentiles 10, 25, 50, 75, 90", mano_examen=medir(mano), disenadores_control=medir(ctl))
    (cm.CARPETA / "diagnostico_muestreo.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__":
    main()
