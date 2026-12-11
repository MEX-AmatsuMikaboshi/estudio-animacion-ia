"""Desde pelota: python -I ../../nivel_2_figuras/cpu.py examen_intento2/elipses_comparables.py

Hoja adicional para el usuario. Excluye los trazos de la hoja puntuada. Se obtiene del caché del juez,
sin volver a dibujar ni entrenar. Los filtros se aplican a la mano y al humano por igual.
"""
import json

import numpy as np

from arcos import AQUI, pc
from hoja import crear
import examen_intento3 as pintor
import juez_cpu as jc

SALIDA = AQUI / "comparacion_visual"


def parece_elipse(dibujo):
    xy = dibujo[0]["xy_t"][:, :2]
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    xy = np.column_stack([np.interp(np.linspace(0, s[-1], 192), s, p) for p in xy.T])
    rad = (xy - (xy.max(0) + xy.min(0)) / 2) / (np.ptp(xy, axis=0) / 2)
    error = abs(np.linalg.norm(rad, axis=1) - 1)
    fase = np.unwrap(np.arctan2(rad[:, 1], rad[:, 0]))
    giro = np.diff(fase)
    if abs(giro.sum()) < .9 * np.abs(giro).sum():
        return False
    return np.median(error) <= .10 and np.quantile(error, .9) <= .23


def main():
    SALIDA.mkdir(exist_ok=True)
    anterior = json.loads((AQUI / "clave.json").read_text(encoding="utf-8"))
    omitir_pelotas = {d["pelota"] for d in anterior if d["quien"] == "mano"}
    omitir_humanos = {(d["persona"], d["objeto"], d["vista"], d["trazo"]) for d in anterior if d["quien"] == "disenador"}
    pc.preparar(pc.cm.cargar_opensketch(pc.cm.REFERENCIA, con_etiquetas=True))
    control = pc.cm.cargar_opensketch(pc.cm.CONTROL, con_etiquetas=True)
    with np.load(AQUI / "trazos_mano_juez.npz") as z:
        trazos = jc.leer_lista(z, "pru")
    k = 0
    hechos = []
    examen = json.loads((AQUI / "examen.json").read_text(encoding="utf-8"))
    for i, escena in enumerate(pc.escenas_examen(np.random.default_rng(1616))):
        lineas, _ = pc.lineas_pelota(escena)
        pc.e3.ajustar(lineas, pc.cm.CELDA)
        plan = pc.e3.Planeador(semilla=6000 + i).planear(lineas, "pelota")
        dibujo = []
        for t in plan:
            dibujo.append(dict(sub=t.sub, tipo=t.tipo, presion=t.presion, pausa_ms=t.pausa_ms, xy_t=trazos[k]))
            k += 1
        r = dict(dibujo=dibujo, lineas=lineas)
        cruz = pc.medir_cruz(r)
        for sub, campo in (("ecuador", "abertura_dibujada"), ("meridiano", "abertura_dibujada"), ("eje", "angulo")):
            assert np.isclose(cruz[sub][campo], examen["dibujos"][i]["cruz"][sub][campo], rtol=0, atol=1e-6)
        hechos.append(r)
    assert k == len(trazos)
    pintor.SALIDA = SALIDA
    n = crear(hechos, control, pintor.hoja, SALIDA, 1622, parece_elipse, omitir_humanos, omitir_pelotas)
    print("Piezas de la segunda hoja:", n, flush=True)
    # En la hoja con contexto se ve la pelota completa y la elipse humana entera.
    from hoja import canonica
    clave = json.loads((SALIDA / "clave.json").read_text(encoding="utf-8"))
    indice = {(b["persona"], b["objeto"], b["vista"]): b for b in control}
    dibujos, textos = [], []
    for d in clave:
        if d["quien"] == "mano":
            dib = hechos[d["pelota"]]["dibujo"]
            txt = f'pelota {d["pelota"]}, {d["sub"]}'
        else:
            b = indice[d["persona"], d["objeto"], d["vista"]]
            dib, _ = canonica(b["trazos"][d["trazo"]])
            txt = "elipse de diseñador"
        dibujos.append((dib, None))
        textos.append(f'{d["numero"]} · {txt}')
    pintor.hoja(dibujos, textos, "con_contexto.png")


if __name__ == "__main__":
    main()
