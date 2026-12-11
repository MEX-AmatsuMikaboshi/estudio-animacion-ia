"""Desde pelota: python -I ../../nivel_2_figuras/cpu.py examen_intento2/leer_juez.py"""
import json

import numpy as np
import torch

from arcos import AQUI, pc
import juez_cpu as jc


def main():
    ref_b = pc.cm.cargar_opensketch(pc.cm.REFERENCIA, con_etiquetas=True)
    pc.preparar(ref_b)
    escenas = pc.escenas_examen(np.random.default_rng(1616))
    etiquetas = []
    for i, escena in enumerate(escenas):
        lineas, _ = pc.lineas_pelota(escena)
        pc.e3.ajustar(lineas, pc.cm.CELDA)
        plan = pc.e3.Planeador(semilla=6000 + i).planear(lineas, "pelota")
        etiquetas.extend((t.tipo, t.sub) for t in plan)
    with np.load(AQUI / "trazos_mano_juez.npz") as z:
        trazos = jc.leer_lista(z, "pru")
    assert len(trazos) == len(etiquetas)
    red = jc.tj.crear_red()
    red.load_state_dict(torch.load(AQUI / "juez_cpu_arcos.pt", map_location="cpu", weights_only=True))
    # Se predice en los mismos lotes que en el examen. Solo después se agrupan las respuestas.
    validos = [(et, len(a)) for et, a in zip(etiquetas, trazos) if len(a) >= 3]
    prob = jc.tj.predecir(red, jc.feats(trazos), torch.device("cpu"))
    salida = []
    for tipo, sub in sorted(set(etiquetas)):
        indices = [i for i, (et, _) in enumerate(validos) if et == (tipo, sub)]
        salida.append(dict(tipo=tipo, sub=sub, trazos=len(indices), detectados=int((prob[indices] <= .5).sum()),
                           puntos_mediana=float(np.median([validos[i][1] for i in indices]))))
    juez = json.loads((AQUI / "juez_cpu_arcos.json").read_text(encoding="utf-8"))
    n = sum(d["trazos"] for d in salida)
    assert n == juez["prueba"]["mano"]
    assert np.isclose(sum(d["detectados"] for d in salida) / n, juez["acierto_mano"])
    (AQUI / "juez_por_linea.json").write_text(json.dumps(salida, indent=1), encoding="utf-8")
    print(json.dumps(salida, indent=1))


if __name__ == "__main__":
    main()
