"""T07, intento 4, paso 1 (CPU, sin entrenar): ¿el ruido de ±0,5 píxel de `preparar` borra los pasos quietos?

Pregunta, en sencillo: en Quick, Draw! la persona deja el dedo quieto antes de soltar y la pantalla anota un punto
repetido (mismo píxel). Al preparar los datos de la mano, a cada punto se le suma un ruido de ±0,5 píxel. Si eso
convierte los pasos quietos en "pasitos al azar", la mano no puede aprender a quedarse quieta.

Qué mide (en los trazos de la parte "entreno" de datos_mano_v5.npz):
  a) cuántos trazos crudos terminan con un paso de desplazamiento 0 (último punto = penúltimo);
  b) cuántas METAS del último paso (columna Y que ve la red) miden menos de 0,5 px y menos de 0,05 px;
  c) simulación: si la mano copiara perfecto esas metas con ruido y luego se pasa a píxeles (como en el examen,
     con una cuadrícula al azar), ¿cuántos trazos quedarían "quietos al final"? Y lo mismo sin ruido en los pasos quietos.
  d) lo mismo para los pasos de en medio (pasos sin moverse).
Comando (desde la raíz): python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/ruido_quieto.py
Salida: ruido_quieto.json
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[3]
sys.path.insert(0, str(RAIZ / "herramientas"))
import trazo_mano as m1  # noqa: E402
import trazo_mano_v5 as m5  # noqa: E402

N_MAX = 60000   # tope de trazos revisados (para que nada crezca sin control)


def main():
    z = np.load(m5.DATOS5)
    parte = z["parte"]
    it = z["inicio_trazo"]
    esc = z["escala"]
    ini = z["inicio"]
    rng = np.random.default_rng(4040)
    ent = np.flatnonzero(parte == "entreno")
    sel = rng.choice(ent, min(N_MAX, len(ent)), replace=False)
    T = z["trazos"]
    Y = z["Y"]
    crudo_quieto, meta_05, meta_005, sim_ruido, sim_sin, medio_crudo, medio_meta = [], [], [], [], [], [], []
    for i in sel:
        a = T[it[i]:it[i + 1]].astype(float)
        e = float(esc[i])
        px = a[:, :2] * e                                  # en píxeles de la pantalla
        dpx = np.diff(px, axis=0)
        cero = np.all(np.abs(dpx) < 1e-3, axis=1)
        crudo_quieto.append(bool(cero[-1]))
        medio_crudo.append(float(cero[:-1].mean()) if len(cero) > 1 else 0.0)
        y = Y[ini[i]:ini[i + 1], :2].astype(float) / m1.ESC * e   # metas en píxeles
        n_y = np.hypot(y[:, 0], y[:, 1])
        meta_05.append(bool(n_y[-1] < 0.5))
        meta_005.append(bool(n_y[-1] < 0.05))
        medio_meta.append(float((n_y[:-1] < 0.05).mean()) if len(n_y) > 1 else 0.0)
        # simulación: posición final reconstruida con la meta, luego a píxeles con una cuadrícula al azar
        off = rng.uniform(0, 1, 2)
        p_pen = px[-2] + rng.uniform(-0.5, 0.5, 2)         # la mano no está exactamente en un píxel
        fin_ruido = p_pen + y[-1]
        fin_sin = p_pen + (np.zeros(2) if cero[-1] else y[-1])
        r = lambda q: np.round(q + off)  # noqa: E731
        sim_ruido.append(bool(np.array_equal(r(p_pen), r(fin_ruido))))
        sim_sin.append(bool(np.array_equal(r(p_pen), r(fin_sin))))
    res = {
        "n_trazos": int(len(sel)),
        "a_crudo_termina_quieto": round(float(np.mean(crudo_quieto)), 4),
        "b_meta_ultimo_paso_menor_0.5px": round(float(np.mean(meta_05)), 4),
        "b_meta_ultimo_paso_menor_0.05px": round(float(np.mean(meta_005)), 4),
        "c_sim_quieto_al_final_con_ruido": round(float(np.mean(sim_ruido)), 4),
        "c_sim_quieto_al_final_sin_ruido_en_quietos": round(float(np.mean(sim_sin)), 4),
        "d_pasos_de_en_medio_sin_moverse_crudo": round(float(np.mean(medio_crudo)), 4),
        "d_pasos_de_en_medio_meta_menor_0.05px": round(float(np.mean(medio_meta)), 4),
        "nota": "[MEDIDO] con este script sobre datos_mano_v5.npz (parte entreno, muestra al azar, semilla 4040)",
    }
    (CARPETA / "ruido_quieto.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(res, ensure_ascii=False, indent=1), flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
