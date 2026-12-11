"""T16 · Prueba 4: el juez reentrenado, con el MISMO código que T15 (elipse_caja/juez_cpu.py, en CPU, 4 épocas),
pero con trazos de la mano hechos con pelotas:
  - prueba: las 30 pelotas del examen (semilla 1616, mano desde 6000), rehechas igual que en examen.py;
  - entreno: 90 pelotas nuevas (semilla 2626, 18 por dirección, mano desde 9000).
Los humanos son los mismos de T15 (referencia para entrenar, control para probar).

Comando (desde proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/, donde vive juez_cpu.py):
  python -I ../../nivel_2_figuras/cpu.py ../pelota/juez_pelota.py
Salida en pelota/: juez_cpu_pelota.json, juez_cpu_pelota.pt y trazos_mano_juez_pelota.npz (caché).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import pelota_comun as pc  # noqa: E402

sys.argv = ["juez_cpu.py", "--epocas", "4", "--planeador", "v2", "--prob-repaso", "0.85", "--mano", "v14",
            "--pt", "mano_v15_c3.pt", "--sufijo", "_pelota",
            "--cache", os.path.join(AQUI, "trazos_mano_juez_pelota.npz")]
import juez_cpu as jc  # noqa: E402
import numpy as np  # noqa: E402


def generar(sem_esc, sem_mano, n_el, n_c1, n_c2, modelo_dur, fabrica=None):
    if sem_esc == 1515:      # el lugar de la "prueba" en juez_cpu -> las pelotas del examen
        escenas, sm = pc.escenas_examen(np.random.default_rng(1616)), 6000
    else:                    # el lugar del "entreno" -> pelotas nuevas
        escenas, sm = pc.escenas_examen(np.random.default_rng(2626), por_direccion=18), 9000
    hechos, _ = pc.dibujar_lista(escenas, sm, modelo_dur, fabrica(sm) if fabrica else None)
    return [d["xy_t"].copy() for r in hechos for d in r["dibujo"]]


jc.generar = generar
jc.cm.CARPETA = pc.AQUI      # para que juez_cpu guarde su .json y .pt en pelota/

if __name__ == "__main__":
    jc.main()
