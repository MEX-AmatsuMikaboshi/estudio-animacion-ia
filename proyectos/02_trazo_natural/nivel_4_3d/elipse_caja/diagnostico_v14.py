"""T15 intento 3 · DESARROLLO (no es el examen): ¿la mano v14 queda con el muestreo y el giro entre pasos de un
diseñador, sin perder naturalidad ni forma? [MEDIDO con este script]

Escenas del DESARROLLO (semilla 15: 12 elipses + 6 cajas de 1 punto + 6 de 2), planeador v2, semillas de mano 1500+i
(como desarrollo.py; el examen usa 1515 y 5000). Compara contra los diseñadores del CONTROL.

Comando (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/diagnostico_v14.py --mano mano_v14_c1.pt
  (--mano mano_v13_c2.pt --clase v13 para la mano de antes)
Salida: diagnostico_v14_<nombre del .pt>.json
"""
import argparse
import json
import sys
import time

import numpy as np

import comun as cm
from comun import e3, tn

ap = argparse.ArgumentParser()
ap.add_argument("--mano", default="mano_v14_c1.pt")
ap.add_argument("--clase", default="v14", choices=["v13", "v14"])
ap.add_argument("--escala", type=float, default=0.46, help="Dibujante.ESCALA_REL (0,46 = la de siempre)")
ARGS = ap.parse_args()
sys.argv = sys.argv[:1]
import diagnostico_muestreo as dm  # noqa: E402


def giro(lista):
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


def main():
    t0 = time.time()
    cm.usar_planeador_v2()
    ref_b = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    ref = cm.RefOS([b["trazos"] for b in ref_b])
    cm.usar_pausas_disenadores(ref)
    md = cm.modelo_duracion(ref_b)
    ctl = [a for b in cm.cargar_opensketch(cm.CONTROL) for a in b]
    rng = np.random.default_rng(15)
    escenas = [cm.escena_elipse(rng) for _ in range(12)] + [cm.escena_caja(rng, 1) for _ in range(6)] + \
              [cm.escena_caja(rng, 2) for _ in range(6)]
    dib = e3.Dibujante(semilla=1500)
    if ARGS.clase == "v14":
        from trazo_mano_v14 import ManoV14 as Mano
    else:
        from trazo_mano_v13 import ManoV13 as Mano
    dib.mano = Mano(ruta=cm.CARPETA / ARGS.mano)
    dib.ESCALA_REL = ARGS.escala
    hechos, formas, largos_u = [], [], []
    for i, esc in enumerate(escenas):
        dib.semilla = 1500 + i
        r = cm.dibujar(esc, 1500 + i, dib, md)
        S = dib.ultimo["escala_mano_px"]
        largos_u += [float(np.hypot(*np.diff(d["xy_t"][:, :2], axis=0).T).sum() / S) for d in r["dibujo"]]
        hechos.append(r)
        formas.append(cm.medir_forma(r)["dist_media_frac"])
    trazos = [d["xy_t"] for r in hechos for d in r["dibujo"]]
    nota = tn.calificar([cm.normalizar(cm.a_tiempo(r["dibujo"])) for r in hechos], ref, "desarrollo_" + ARGS.mano)
    out = dict(_como="python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py "
                     f"proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/diagnostico_v14.py --mano {ARGS.mano} --clase {ARGS.clase}",
               _fecha=time.strftime("%Y-%m-%d %H:%M"), mano=ARGS.mano, escala_rel=ARGS.escala,
               largo_trazo_en_unidades_de_mano_p10_50_90=[round(float(x), 3) for x in np.percentile(largos_u, [10, 50, 90])],
               muestreo=dict(mano=dm.medir(trazos), disenadores_control=dm.medir(ctl)),
               giro_entre_pasos=dict(mano=giro(trazos), disenadores_control=giro(ctl)),
               forma_media_frac=float(np.mean(formas)), forma_peor_frac=float(np.max(formas)),
               naturalidad=nota["total"],
               por_rasgo={k: (round(v["nota"], 1) if v else None) for k, v in nota["por_rasgo"].items()},
               segundos=round(time.time() - t0))
    nombre = ARGS.mano.replace(".pt", "") + ("" if ARGS.escala == 0.46 else f"_escala{ARGS.escala:g}")
    (cm.CARPETA / f"diagnostico_v14_{nombre}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                                                encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("largo_trazo_en_unidades_de_mano_p10_50_90", "muestreo", "giro_entre_pasos", "forma_media_frac", "forma_peor_frac",
                                          "naturalidad", "por_rasgo")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
