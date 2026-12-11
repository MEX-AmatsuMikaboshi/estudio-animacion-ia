"""T15 intento 2 · ¿La mano "grabada como tableta" (comun.Tableta) queda con el mismo muestreo que los diseñadores?
[MEDIDO con este script]. Usa los trazos de la mano del examen (caché) y los diseñadores del control.
Comando (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/diagnostico_tableta.py
Salida: diagnostico_tableta.json
"""
import json
import sys

import numpy as np

import comun as cm
sys.argv = sys.argv[:1]
import juez_cpu as jc  # noqa: E402
import diagnostico_muestreo as dm  # noqa: E402


def main():
    z = np.load(cm.CARPETA / "trazos_mano_juez.npz")
    mano = jc.leer_lista(z, "pru")
    ref = [a for b in cm.cargar_opensketch(cm.REFERENCIA) for a in b]
    tab = cm.Tableta(ref)
    rg = np.random.default_rng(4242)
    grab = [tab.grabar(a, rg) for a in mano]
    ctl = [a for b in cm.cargar_opensketch(cm.CONTROL) for a in b]
    # la forma no debe cambiar: distancia de cada punto grabado al trazo original (en fracción del trazo)
    err = []
    for a, g in zip(mano, grab):
        lado = max(float(np.ptp(a[:, :2], 0).max()), 1e-9)
        d = cm._dist_poli(g[:, :2], cm._denso(a[:, :2], paso=lado / 500))
        err.append(float(d.max() / lado))
    def giro(lista):
        """Giro (grados) entre pasos seguidos que sí se mueven: si la grabación rellena en línea recta, sale ~0."""
        g = []
        for a in lista:
            d = np.diff(np.asarray(a, float)[:, :2], axis=0)
            d = d[np.hypot(d[:, 0], d[:, 1]) > 1e-9]
            if len(d) < 3:
                continue
            ang = np.arctan2(d[:, 1], d[:, 0])
            g.extend(np.degrees(np.abs(np.angle(np.exp(1j * np.diff(ang))))).tolist())
        g = np.asarray(g)
        return dict(percentiles_10_25_50_75_90=[round(float(x), 3) for x in np.percentile(g, [10, 25, 50, 75, 90])],
                    frac_menos_de_0_5_grados=round(float(np.mean(g < 0.5)), 4))

    out = dict(_nota="percentiles 10, 25, 50, 75, 90", mano_original=dm.medir(mano), mano_grabada=dm.medir(grab),
               disenadores_control=dm.medir(ctl),
               giro_entre_pasos=dict(mano_original=giro(mano), mano_grabada=giro(grab), disenadores_control=giro(ctl)),
               desvio_max_grabada_al_trazo_frac_p50_p90_max=[round(float(x), 4) for x in np.percentile(err, [50, 90, 100])])
    (cm.CARPETA / "diagnostico_tableta.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__":
    main()
