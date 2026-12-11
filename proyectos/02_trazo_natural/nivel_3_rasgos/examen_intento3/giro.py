"""T08, intento 3, paso 1 (diagnóstico en CPU, no es una mano nueva ni cuenta como examen).
Pregunta: ¿el juez del examen 2 (../examen_intento2/juez_t08.pt) reconoce a la mano por el GIRO entre pasos
(la dirección cambia más de un punto al siguiente: mediana 0,17 rad contra 0,115 de la persona)?
Experimento: a los trazos de la mano del grupo "examen" se les suaviza la posición (filtro [1,2,1]/4 repetido k veces,
en píxeles, sin mover el primer ni el último punto y sin tocar los tiempos), con y sin volver a la cuadrícula de 1 px
(Quick, Draw! guarda píxeles enteros). Se mide el giro y la exactitud del juez. Control: lo mismo a las personas
(si el juez solo mirara el giro, las personas suavizadas pasarían por "mano" menos aún, y la mano suavizada por "persona").
Si la exactitud baja mucho cuando el giro llega al humano, el giro es la pista -> mano v9 contra el giro.
Comando (desde la raíz; CPU):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento3/giro.py
Salida: giro.json
"""
import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import torch

CARPETA = Path(__file__).resolve().parent
EX2 = CARPETA.parent / "examen_intento2"
spec = importlib.util.spec_from_file_location("examen_n3", CARPETA.parent / "examen.py")
e3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e3)
e3.CARPETA = EX2
e3.RUTA = EX2 / "dibujos.npz"


def giro_trazo(a):
    s = np.diff(a[:, :2], axis=0)
    s = s[np.hypot(*s.T) > 0]
    if len(s) <= 2:
        return None
    t = np.arctan2(s[:, 1], s[:, 0])
    return float(np.median(np.abs(np.angle(np.exp(1j * np.diff(t))))))


def suavizar(a, escala, k, cuadricula):
    a = a.copy()
    if k == 0 or len(a) < 3:
        return a
    p = a[:, :2] * escala
    for _ in range(k):
        q = p.copy()
        q[1:-1] = 0.25 * p[:-2] + 0.5 * p[1:-1] + 0.25 * p[2:]
        p = q
    if cuadricula:
        p = np.round(p)
    a[:, :2] = p / escala
    return a


def main():
    torch.set_num_threads(6)
    meta, dib = e3.leer()
    red = e3.juez.crear_red()
    red.load_state_dict(torch.load(EX2 / "juez_t08.pt", map_location="cpu")["red"])
    ex = [m for m in meta["dibujos"] if m["grupo"] == "examen"]
    P0 = [(a, m["escala"]) for m in ex if m["origen"] == "persona" for a in dib[m["clave"]] if len(a) >= 3]
    M0 = [(a, m["escala"]) for m in ex if m["origen"] == "mano" for a in dib[m["clave"]] if len(a) >= 3]

    def medir(P, M):
        f = [e3.juez.rasgos_entrada(a) for a in P + M]
        y = np.r_[np.ones(len(P)), np.zeros(len(M))]
        p = e3.juez.predecir(red, f, torch.device("cpu"), tam=64)
        gp = [g for g in map(giro_trazo, P) if g is not None]
        gm = [g for g in map(giro_trazo, M) if g is not None]
        return dict(exactitud_balanceada=round(float(e3.balanceada(p, y)), 4),
                    mano_reconocida_como_mano=round(float((p[len(P):] <= 0.5).mean()), 4),
                    personas_reconocidas=round(float((p[:len(P)] > 0.5).mean()), 4),
                    giro_mediano_persona=round(float(np.median(gp)), 4), giro_mediano_mano=round(float(np.median(gm)), 4))

    P = [a for a, _ in P0]
    res = {"n_trazos": [len(P0), len(M0)], "original": medir(P, [a for a, _ in M0])}
    print("original", res["original"], flush=True)
    for cuad in [False, True]:
        for k in [1, 2, 4]:
            nombre = f"mano_suave_k{k}" + ("_cuadricula" if cuad else "")
            res[nombre] = medir(P, [suavizar(a, s, k, cuad) for a, s in M0])
            print(nombre, res[nombre], flush=True)
    for k in [1, 2]:
        nombre = f"control_personas_suaves_k{k}_cuadricula"
        res[nombre] = medir([suavizar(a, s, k, True) for a, s in P0], [a for a, _ in M0])
        print(nombre, res[nombre], flush=True)
    res["nota"] = ("exactitud_balanceada: promedio de acertar personas y mano (50 % = no distingue). "
                   "giro: mediana por trazo de |cambio de dirección| entre pasos, en radianes. [MEDIDO] con este script.")
    (CARPETA / "giro.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
