"""T15 · Diagnóstico 2: duración, largo, puntos por trazo y temblor, por tipo de trazo, en los diseñadores de la
referencia contra los dibujos de desarrollo de la mano v13 (pausas de diseñador). Todo normalizado igual que en
trazo_naturalidad (lado mayor del dibujo = 1). [MEDIDO con este script]
Comando (desde esta carpeta, solo procesador):
  python -I ../../nivel_2_figuras/cpu.py diagnostico_duracion.py
Salida: diagnostico_duracion.json
"""
import json

import numpy as np

import comun as cm
import trazo_medidas as tm
from comun import e3

CONSTR = set(range(5, 21)) | {25}
CONTORNO = {0, 1, 2, 24}


def filas(trazos):
    out = []
    for a in trazos:
        r = tm.rasgos_trazo(a)
        if "temblor_rms" in r:
            out.append((r["largo"], r["duracion_s"], len(a), r["temblor_rms"]))
    return np.asarray(out)


def resumen(F):
    if len(F) == 0:
        return {}
    med = np.median(F, 0)
    return dict(n=int(len(F)), largo=float(med[0]), duracion_s=float(med[1]), puntos=float(med[2]),
                temblor=float(med[3]), vel=float(np.median(F[:, 0] / F[:, 1])))


def main():
    ref_b = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    ref = cm.RefOS([b["trazos"] for b in ref_b])
    cm.usar_pausas_disenadores(ref)
    out = {}
    for nombre, grupo in [("construccion", CONSTR), ("contorno", CONTORNO)]:
        out[f"diseñador_{nombre}"] = resumen(filas([a for b in ref_b for e, a in zip(b["etiquetas"], b["trazos"])
                                                    if e in grupo]))
    from trazo_mano_v13 import ManoV13
    dib = e3.Dibujante(semilla=15)
    dib.mano = ManoV13()
    rng = np.random.default_rng(15)
    escenas = [cm.escena_elipse(rng) for _ in range(8)] + [cm.escena_caja(rng, 1) for _ in range(4)] + \
              [cm.escena_caja(rng, 2) for _ in range(4)]
    por_tipo = {"construccion": [], "contorno": []}
    for i, esc in enumerate(escenas):
        r = cm.dibujar(esc, 1500 + i, dib)
        tr = cm.normalizar(cm.a_tiempo(r["dibujo"]))
        for d, a in zip(r["dibujo"], tr):
            por_tipo[d["tipo"] if d["tipo"] in por_tipo else "construccion"].append(a)
    for k, v in por_tipo.items():
        out[f"mano_v13_{k}"] = resumen(filas(v))
    for k, v in out.items():
        print(f"{k:28s}", {a: round(b, 4) for a, b in v.items()})
    out["_como"] = "python -I ../../nivel_2_figuras/cpu.py diagnostico_duracion.py (desde nivel_4_3d/elipse_caja)"
    (cm.CARPETA / "diagnostico_duracion.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                                          encoding="utf-8")


if __name__ == "__main__":
    main()
