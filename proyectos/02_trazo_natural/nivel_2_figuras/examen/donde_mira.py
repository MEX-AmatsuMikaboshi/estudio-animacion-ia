"""T07 examen, intento 1: ¿QUÉ mira el juez? Experimento de diagnóstico (no es una mano nueva ni cuenta para el examen).
Al juez del intento 1 (juez_t07.pt) se le enseñan los trazos de la mano del grupo "examen" con un cambio a la vez:
  a) "quieta al final": a una parte de los trazos se les agrega un último punto en el mismo lugar, con un intervalo
     sacado de los últimos intervalos de las personas de ENTRENO, hasta llegar al 32 % humano;
  b) "sin el final": a personas y mano se les quitan los 3 últimos puntos (si el juez se apoya en el final, baja);
  c) "sin el inicio": lo mismo con los 3 primeros puntos.
Si la exactitud baja mucho en (a) o (b), la mano tiene que aprender a terminar como la persona (siguiente intento).
Comando (desde la raíz; CPU): python -I proyectos/02_trazo_natural/nivel_2_figuras/examen/donde_mira.py
Salida: donde_mira.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA))
import examen as e  # noqa: E402


def main():
    torch.set_num_threads(4)
    red = e.juez.crear_red()
    red.load_state_dict(torch.load(CARPETA / "juez_t07.pt", map_location="cpu")["red"])
    meta, dib = e.leer()
    rng = np.random.default_rng(7210)

    def trazos(grupo, origen):
        return [a for m in meta["dibujos"] if m["grupo"] == grupo and m["origen"] == origen for a in dib[m["clave"]] if len(a) >= 3]
    ultimos = np.asarray([a[-1, 2] - a[-2, 2] for a in trazos("entreno", "persona") if np.array_equal(a[-2, :2], a[-1, :2])])
    P, M = trazos("examen", "persona"), trazos("examen", "mano")

    def exactitud(P, M):
        f = [e.juez.rasgos_entrada(a) for a in P + M]
        y = np.r_[np.ones(len(P)), np.zeros(len(M))]
        p = e.juez.predecir(red, f, torch.device("cpu"), tam=64)
        return round(float(e.balanceada(p, y)), 4), round(float(((p > 0.5) == 0)[len(P):].mean()), 4)
    res = {}
    res["original"] = exactitud(P, M)
    quieta = np.mean([np.array_equal(a[-2, :2], a[-1, :2]) for a in M])
    falta = max(0.0, (0.32 - quieta) / (1 - quieta))
    M2 = []
    for a in M:
        if not np.array_equal(a[-2, :2], a[-1, :2]) and rng.random() < falta:
            a = np.vstack([a, [a[-1, 0], a[-1, 1], a[-1, 2] + rng.choice(ultimos)]])
        M2.append(a)
    res["a_quieta_al_final"] = exactitud(P, M2)
    res["b_sin_el_final"] = exactitud([a[:-3] for a in P if len(a) > 5], [a[:-3] for a in M if len(a) > 5])
    res["c_sin_el_inicio"] = exactitud([a[3:] for a in P if len(a) > 5], [a[3:] for a in M if len(a) > 5])
    res["nota"] = "cada valor: [exactitud balanceada del juez, fracción de trazos de la mano que reconoce como mano]"
    (CARPETA / "donde_mira.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
