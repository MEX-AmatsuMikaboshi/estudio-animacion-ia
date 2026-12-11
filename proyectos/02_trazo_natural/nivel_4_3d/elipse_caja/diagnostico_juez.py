"""T15 · ¿Qué trazos de la mano delatan más al juez? (diagnóstico para el intento 2; CPU)

Rehace los 48 dibujos del examen (mismas semillas que examen.py), guarda el tipo de cada trazo (construcción, contorno,
oculta) y su pieza (elipse, arista, cruz…) y los califica con juez_cpu.pt. También califica a los diseñadores del
control por su tipo, para comparar. Todo [MEDIDO] con este script.
Comando (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/diagnostico_juez.py
Salida: diagnostico_juez.json
"""
import json

import numpy as np
import torch

import comun as cm
from comun import e3
import trazo_juez as tj
import juez_cpu as jc


def main():
    ref_b = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    cm.usar_pausas_disenadores(cm.RefOS([b["trazos"] for b in ref_b]))
    md = cm.modelo_duracion(ref_b)
    from trazo_mano_v13 import ManoV13
    rng = np.random.default_rng(1515)
    escenas = [cm.escena_elipse(rng) for _ in range(24)] + [cm.escena_caja(rng, 1) for _ in range(12)] + \
              [cm.escena_caja(rng, 2) for _ in range(12)]
    dib = e3.Dibujante(semilla=5000)
    dib.mano = ManoV13(ruta=jc.PT)
    trazos, info = [], []
    for i, esc in enumerate(escenas):
        dib.semilla = 5000 + 10000 * i
        r = cm.dibujar(esc, 5000 + i, dib, md)
        for d in r["dibujo"]:
            if len(d["xy_t"]) >= 3:
                trazos.append(d["xy_t"].copy())
                info.append((esc["tipo"], d["tipo"], d.get("sub", "?"), len(d["xy_t"])))
    red = tj.crear_red()
    red.load_state_dict(torch.load(cm.CARPETA / "juez_cpu.pt", map_location="cpu"))
    dev = torch.device("cpu")
    p = tj.predecir(red, jc.feats(trazos), dev)
    grupos = {}
    for (fig, tipo, sub, n), q in zip(info, p):
        for clave in (f"{fig}|{tipo}", f"{fig}|{tipo}|{sub}"):
            grupos.setdefault(clave, []).append(float(q))
    out = dict(_como="python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py "
                     "proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/diagnostico_juez.py",
               nota="prob = probabilidad de 'humano' que da el juez; 'acierta' = fracción que reconoce como mano (≤ 0,5)",
               mano={k: dict(n=len(v), prob_media=round(float(np.mean(v)), 3),
                             acierta=round(float(np.mean(np.asarray(v) <= 0.5)), 3)) for k, v in sorted(grupos.items())})
    ctl = cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True)
    dt, de = [], []
    for b in ctl:
        for a, e in zip(b["trazos"], b["etiquetas"]):
            dt.append(a)
            de.append("construccion" if e in cm.GRUPO_CONSTR else ("oculta" if e in cm.GRUPO_OCULTAS else "contorno"))
    pd = tj.predecir(red, jc.feats(dt), dev)
    de = [t for a, t in zip(dt, de) if len(a) >= 3]
    out["disenadores_control"] = {t: dict(n=int(sum(x == t for x in de)),
                                          prob_media=round(float(np.mean([q for q, x in zip(pd, de) if x == t])), 3),
                                          acierta=round(float(np.mean([q > 0.5 for q, x in zip(pd, de) if x == t])), 3))
                                  for t in sorted(set(de))}
    (cm.CARPETA / "diagnostico_juez.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=True, indent=1))   # la consola de Windows (cp1252) no imprime "≤"


if __name__ == "__main__":
    main()
