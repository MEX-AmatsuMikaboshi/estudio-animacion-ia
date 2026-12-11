"""trazo_mano_v3.py — LA MANO v3 (T06, intento 3): misma red y mismo ritmo que la v2, otros DATOS de entrenamiento.

Por qué, en sencillo:
  - Los trazos de Quick, Draw! vienen en píxeles enteros: escalones. Para que la red no aprendiera escalones,
    la v1 movía cada punto humano al azar ±0,5 píxel antes de entrenar. [MEDIDO en el intento 2] la mano
    tiembla de dirección más que una persona (giro mediano entre pasos 0,142 contra 0,095 rad) y da el doble
    de pasitos cortos; al ponerle ese mismo ruido a trazos humanos su giro sube a 0,124. La sospecha: la red
    aprendió ese ruido como si fuera temblor de verdad (ver nivel_1_mano/examen_intento2/hipotesis_ruido.json).
  - La v3 quita el ruido al azar. En su lugar SUAVIZA un poquito el camino humano (filtro gaussiano de
    0,8 puntos de ancho) solo para borrar los escalones de píxel, y al final la salida se vuelve a pasar a
    píxeles (a_pixeles), como hace la pantalla con la persona. [DECISIÓN DE DISEÑO]
  - Todo lo demás es igual a la v1 (mismos trazos, misma guía, misma red, mismo entrenamiento) y al dibujar se
    usa el ritmo de la v2 (plantilla humana de entrada y salida, freno de seguridad).

Comandos (desde la raíz; el entrenamiento SIEMPRE con el vigilante):
  python -I herramientas/trazo_mano_v3.py preparar
  python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/gpu_entreno_v3.csv
         -- python -I herramientas/trazo_mano_v3.py entrenar --minutos 15 [--continuar]
Archivos: nivel_1_mano/datos_mano_v3.npz y nivel_1_mano/mano_v3.pt (no toca los de la v1).
Uso: import trazo_mano_v3 as m3; mano = m3.ManoV3(); trazos = mano.dibujar(guias, semilla=0)

Datos: Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0.
"""
import argparse
import os
import sys
import time

import numpy as np
from scipy.ndimage import gaussian_filter1d

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_datos  # noqa: E402
import trazo_mano as m1  # noqa: E402
import trazo_mano_v2 as m2  # noqa: E402
import trazo_medidas as tm  # noqa: E402

DATOS3 = os.path.join(m1.DIR_M, "datos_mano_v3.npz")
PT3 = os.path.join(m1.DIR_M, "mano_v3.pt")
SIGMA = 0.8


def usar_v3():
    """Hace que las funciones de trazo_mano (entrenar, cargar_datos) usen los archivos de la v3."""
    m1.DATOS = DATOS3
    m1.PT = PT3


def suavizar(a):
    """Camino humano sin escalones de píxel; el primer y el último punto quedan donde estaban."""
    if len(a) < 3:
        return a[:, :2].copy()
    p = np.stack([gaussian_filter1d(a[:, k], SIGMA, mode="nearest") for k in range(2)], 1)
    p[0], p[-1] = a[0, :2], a[-1, :2]
    return p


def preparar(por_cat=12000, prueba_cat=600, semilla=0):
    """Copia de trazo_mano.preparar con un solo cambio: Pq = suavizar(trazo) en vez de ±0,5 píxel al azar."""
    rng = np.random.default_rng(semilla)
    t0 = time.time()
    trazos, guias, parte, cat_de, escalas = [], [], [], [], []
    for ci, cat in enumerate(m1.CATS):
        c = trazo_datos.Conjunto(cat)
        idx_d = rng.permutation(c.n_dibujos)
        corte = int(0.9 * c.n_dibujos)
        for nombre, ds, meta in [("entreno", idx_d[:corte], por_cat), ("prueba", idx_d[corte:], prueba_cat)]:
            n = 0
            for d in ds:
                for k in range(c.dib_inicio[d], c.dib_inicio[d + 1]):
                    a = tm.limpiar(c.trazo(k)).astype(float)
                    if len(a) < 4 or len(a) > m1.MAX_PUNTOS or tm.largo(a) < 0.03:
                        continue
                    a[:, 2] -= a[0, 2]
                    trazos.append(a)
                    guias.append(m1.guia_de(a))
                    parte.append(nombre)
                    cat_de.append(ci)
                    escalas.append(float(c.escala[d]))
                    n += 1
                if n >= meta:
                    break
        print(f"  {cat:9s} listo: {len(trazos)} trazos en total ({time.time() - t0:.0f} s)", flush=True)
    S = len(trazos)
    Pq = [suavizar(a) for a in trazos]                       # <- el único cambio respecto a la v1
    lon = np.asarray([len(a) for a in trazos])
    mlen = np.asarray([len(g) for g in guias])
    Gp = m1.rellenar(guias)
    Pp = m1.rellenar(Pq)
    J = np.zeros((S, Pp.shape[1]), np.int64)
    j = np.zeros(S, np.int64)
    for t in range(Pp.shape[1]):
        j = m1.avanzar(Gp, mlen, Pp[:, t].astype(float), j)
        J[:, t] = j
    print(f"  avance calculado ({time.time() - t0:.0f} s)", flush=True)
    X, Y = [], []
    for s in range(S):
        a, p, n = trazos[s], Pq[s], lon[s]
        d = np.diff(p, axis=0)
        dt = np.maximum(np.diff(a[:, 2]), 1.0)
        prev_d = np.vstack([[0, 0], d[:-1]])
        prev_dt = np.concatenate([[0.0], dt[:-1]])
        primero = np.zeros(n - 1)
        primero[0] = 1
        Gs = Gp[s:s + 1]
        x = m1.rasgos(np.broadcast_to(Gs, (n - 1,) + Gs.shape[1:]), np.full(n - 1, mlen[s]), p[:-1], J[s, :n - 1],
                      prev_d, prev_dt, dt, a[:-1, 2], primero)
        fin = np.zeros(n - 1)
        fin[-1] = 1
        X.append(x)
        Y.append(np.column_stack([d * m1.ESC, fin]).astype(np.float32))
    Xp, ini = m1.empacar(X)
    Yp, _ = m1.empacar(Y)
    Tp, ini_t = m1.empacar([a.astype(np.float32) for a in trazos])
    Gq, ini_g = m1.empacar([g.astype(np.float32) for g in guias])
    dts = np.concatenate([np.diff(trazos[s][:, 2]) for s in range(S) if parte[s] == "entreno"])
    np.savez_compressed(DATOS3, X=Xp, Y=Yp, inicio=ini, trazos=Tp, inicio_trazo=ini_t, guias=Gq, inicio_guia=ini_g,
                        parte=np.asarray(parte), categoria=np.asarray(cat_de, np.int16),
                        escala=np.asarray(escalas, np.float32), dts=dts.astype(np.float32), categorias=np.asarray(m1.CATS))
    print(f"guardado {os.path.relpath(DATOS3, m1.RAIZ)}: {S} trazos, {len(Xp)} pasos ({time.time() - t0:.0f} s)", flush=True)


class ManoV3(m2.ManoV2):
    def __init__(self, dev=None):
        usar_v3()
        super().__init__(dev, PT3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["preparar", "entrenar"])
    ap.add_argument("--minutos", type=float, default=15)
    ap.add_argument("--continuar", action="store_true")
    a = ap.parse_args()
    usar_v3()
    if a.accion == "preparar":
        preparar()
    else:
        m1.entrenar(a.minutos, a.continuar)
        sys.stdout.flush()
        os._exit(0)


if __name__ == "__main__":
    main()
