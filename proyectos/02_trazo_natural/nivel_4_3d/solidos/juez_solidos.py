"""T17. Reusa el juez de T15 y T16 con cuatro épocas y trazos de los tres sólidos."""
import json
import sys

from solidos import (AQUI, MANO_EXAMEN, MANO_JUEZ, SEM_EXAMEN, SEM_JUEZ, cm, dibujar_lista, escenas)

COMANDO = "python -I -B ../../nivel_2_figuras/cpu.py juez_solidos.py"


def generar(sem_esc, _sem_mano, _n_el, _n_c1, _n_c2, modelo_dur):
    cm.V2["prob_repaso"] = .85
    if sem_esc == 1515:
        lista, semilla = escenas(SEM_EXAMEN, 4), MANO_EXAMEN
    else:
        lista, semilla = escenas(SEM_JUEZ, 12), MANO_JUEZ
    return [d["xy_t"].copy() for r in dibujar_lista(lista, semilla, modelo_dur) for d in r["dibujo"]]


def main():
    sys.argv = [sys.argv[0], "--epocas", "4", "--planeador", "v2", "--prob-repaso", "0.85", "--mano", "v14",
                "--pt", "mano_v15_c3.pt", "--cache", str(AQUI / "trazos_mano_juez.npz")]
    import juez_cpu as juez

    juez.generar = generar
    juez.cm.CARPETA = AQUI
    juez.main()
    salida = AQUI / "juez_cpu.json"
    resultado = json.loads(salida.read_text(encoding="utf-8"))
    resultado.update(_como=COMANDO, semilla_examen=SEM_EXAMEN, semilla_entrenamiento=SEM_JUEZ,
                     dibujos_examen=36, dibujos_entrenamiento=108, mano="v15 c3")
    salida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
