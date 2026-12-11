"""T07 examen, intento 1: ¿en qué se diferencian los trazos de la mano v5 y los de las personas? (CPU, segundos)
Comando (desde la raíz): python -I proyectos/02_trazo_natural/nivel_2_figuras/examen/diagnostico.py
Salida: diagnostico.json (cuartiles 25/50/75 de cada medida, solo el grupo "examen")."""
import json
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA))
import examen as e  # noqa: E402


def q(v):
    return [round(float(x), 3) for x in np.quantile(v, [.25, .5, .75])]


def main():
    meta, dib = e.leer()
    out = {}
    for o in ["persona", "mano"]:
        T = [a for m in meta["dibujos"] if m["grupo"] == "examen" and m["origen"] == o for a in dib[m["clave"]] if len(a) >= 3]
        d = [np.diff(a, axis=0) for a in T]
        giro = []
        for a in T:
            s = np.diff(a[:, :2], axis=0)
            s = s[np.hypot(*s.T) > 0]
            if len(s) > 2:
                t = np.arctan2(s[:, 1], s[:, 0])
                giro.append(np.median(np.abs(np.angle(np.exp(1j * np.diff(t))))))
        out[o] = dict(
            n_trazos=len(T),
            duracion_ms=q([a[-1, 2] - a[0, 2] for a in T]),
            puntos=q([len(a) for a in T]),
            primer_intervalo_ms=q([a[1, 2] - a[0, 2] for a in T]),
            ultimo_intervalo_ms=q([a[-1, 2] - a[-2, 2] for a in T]),
            quieto_al_final=round(float(np.mean([np.array_equal(a[-2, :2], a[-1, :2]) for a in T])), 3),
            quieto_al_inicio=round(float(np.mean([np.array_equal(a[0, :2], a[1, :2]) for a in T])), 3),
            pasos_sin_moverse=round(float(np.mean(np.concatenate([np.hypot(x[:, 0], x[:, 1]) == 0 for x in d]))), 3),
            intervalo_ms=q(np.concatenate([x[:, 2] for x in d])),
            giro_mediano_rad=q(giro))
    (CARPETA / "diagnostico.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
