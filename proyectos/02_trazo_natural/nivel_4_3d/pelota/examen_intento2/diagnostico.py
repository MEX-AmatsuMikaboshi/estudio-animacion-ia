"""Desde pelota: python -I ../../nivel_2_figuras/cpu.py examen_intento2/diagnostico.py"""
import json
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import pelota_comun as pc


def main():
    previo = json.loads((pc.AQUI / "examen/examen.json").read_text(encoding="utf-8"))
    ref = pc.cm.cargar_opensketch(pc.cm.REFERENCIA, con_etiquetas=True)
    _, _, dur = pc.preparar(ref)
    escenas = pc.escenas_examen(np.random.default_rng(1616))
    hechos, _ = pc.dibujar_lista(escenas, 6000, dur)
    filas = []
    for i, r in enumerate(hechos):
        for sub in ("ecuador", "meridiano"):
            exacta = pc._abertura(next(l.P for l in r["lineas"] if l.sub == sub))
            plan = pc._abertura(np.vstack([t.guia for t in r["plan"] if t.sub == sub]))
            dibujos = [d for d in r["dibujo"] if d["sub"] == sub]
            mano = pc._abertura(np.vstack([d["xy_t"][:, :2] for d in dibujos]))
            filas.append(dict(i=i, sub=sub, exacta=exacta, plan=plan, dibujo=mano,
                              puntos=sum(len(d["xy_t"]) for d in dibujos),
                              red=all(d["por_la_mano"] for d in dibujos),
                              diferencia_reproduccion=mano-previo["dibujos"][i]["cruz"][sub]["abertura_dibujada"]))
    (AQUI / "diagnostico.json").write_text(json.dumps(filas, indent=1), encoding="utf-8")
    for sub in ("ecuador", "meridiano"):
        f = [d for d in filas if d["sub"] == sub]
        print(sub, "red", sum(d["red"] for d in f), "de", len(f))
        for etapa in ("plan", "dibujo"):
            print(etapa, "fuera", [(d["i"], round(d[etapa]-d["exacta"], 2)) for d in f
                                   if abs(d[etapa]-d["exacta"]) > 5])
    print("Diferencia máxima frente a los dibujos guardados (grados):",
          max(abs(d["diferencia_reproduccion"]) for d in filas))


if __name__ == "__main__":
    main()
