"""trazo_mano_v5.py — LA MANO v5 (T07): la mano v4 que además practicó con FIGURAS (esquinas).

Por qué, en sencillo:
  - La mano v4 solo vio líneas, garabatos, zigzags y círculos. En la primera hoja del nivel 2 se descarriló en
    4 de 50 figuras (esquinas agudas o figuras chicas) y en la hoja con lambda=1 otra vez en una estrella.
    [MEDIDO a ojo: nivel_2_figuras/hoja_mano.png y hoja_a_ciegas_lam1.png, celda 7]
  - La v5 es la MISMA red que la v4 (mismo código de dibujar), que sigue aprendiendo con los datos de la v1
    MÁS trazos humanos de square, triangle, hexagon, star y octagon. [DECISIÓN DE DISEÑO]
  - Los trazos de figuras salen SOLO de la parte "entreno" de trazo_figuras.particion (60 % de cada categoría).
    La "reserva" (40 %) no se toca: de ahí salen los humanos de las hojas y del examen del nivel 2.
    De la parte "entreno", el 90 % es para aprender y el 10 % para vigilar.

Comandos (desde la raíz):
  python -I herramientas/trazo_mano_v5.py preparar           (CPU, ~2 min; escribe nivel_2_figuras/datos_mano_v5.npz)
  python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_2_figuras/gpu_entreno_v5.csv
         -- python -I herramientas/trazo_mano_v5.py entrenar --minutos 15 [--continuar]
Archivo: nivel_2_figuras/mano_v5.pt (arranca copiando mano_v4.pt; no toca la v4).
Uso: import trazo_mano_v5 as m5; mano = m5.ManoV5(); trazos = mano.dibujar(guias, semilla=0)

Datos: Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0,
https://github.com/googlecreativelab/quickdraw-dataset
"""
import argparse
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_mano as m1  # noqa: E402
import trazo_mano_v4 as m4  # noqa: E402
import trazo_figuras as tf  # noqa: E402
import trazo_medidas as tm  # noqa: E402

DIR5 = tf.DIR_N2
DATOS5 = os.path.join(DIR5, "datos_mano_v5.npz")
PT5 = os.path.join(DIR5, "mano_v5.pt")
CATS_FIG = ["square", "triangle", "hexagon", "star", "octagon"]
POR_CAT = 8000          # trazos para aprender por figura (los de la v1 son 12 000 por categoría)
PRUEBA_CAT = 400        # trazos para vigilar por figura
MAX_DIBUJOS = 20000     # tope de dibujos revisados por categoría (para que nada crezca sin control)


def _trazos_figuras(rng):
    trazos, guias, parte, cat_de, escalas = [], [], [], [], []
    t0 = time.time()
    for ci, cat in enumerate(CATS_FIG):
        c, ent, _reserva = tf.particion(cat)          # la reserva NO se usa
        ent = rng.permutation(ent)[:MAX_DIBUJOS]
        corte = int(0.9 * len(ent))
        for nombre, ds, meta in [("entreno", ent[:corte], POR_CAT), ("prueba", ent[corte:], PRUEBA_CAT)]:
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
                    cat_de.append(len(m1.CATS) + ci)
                    escalas.append(float(c.escala[d]))
                    n += 1
                if n >= meta:
                    break
        print(f"  {cat:9s} listo: {len(trazos)} trazos de figuras ({time.time() - t0:.0f} s)", flush=True)
    return trazos, guias, parte, cat_de, escalas


def preparar(semilla=5):
    """Igual que trazo_mano.preparar, pero con las figuras, y luego se junta con los datos de la v1."""
    rng = np.random.default_rng(semilla)
    t0 = time.time()
    trazos, guias, parte, cat_de, escalas = _trazos_figuras(rng)
    S = len(trazos)
    Pq = [a[:, :2] + rng.uniform(-0.5, 0.5, (len(a), 2)) / e for a, e in zip(trazos, escalas)]   # igual que la v1
    Pq = [np.vstack([a[:1, :2], p[1:]]) for a, p in zip(trazos, Pq)]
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
        X.append(x.astype(np.float32))
        Y.append(np.column_stack([d * m1.ESC, fin]).astype(np.float32))
    del Gp, Pp, J
    # juntar con los datos de la v1
    z = np.load(m1.DATOS)
    out = {}
    for clave, lista in [("X", X), ("Y", Y), ("trazos", [a.astype(np.float32) for a in trazos]),
                         ("guias", [g.astype(np.float32) for g in guias])]:
        nuevo, ini = m1.empacar(lista)
        ini_v1 = {"X": "inicio", "Y": "inicio", "trazos": "inicio_trazo", "guias": "inicio_guia"}[clave]
        viejo = z[clave]
        out[clave] = np.concatenate([viejo, nuevo.astype(viejo.dtype)], 0)
        if clave != "Y":
            out[ini_v1] = np.concatenate([z[ini_v1], z[ini_v1][-1] + ini[1:]])
    out["parte"] = np.concatenate([z["parte"], np.asarray(parte)])
    out["categoria"] = np.concatenate([z["categoria"], np.asarray(cat_de, np.int16)])
    out["escala"] = np.concatenate([z["escala"], np.asarray(escalas, np.float32)])
    dts = np.concatenate([np.diff(trazos[s][:, 2]) for s in range(S) if parte[s] == "entreno"])
    out["dts"] = np.concatenate([z["dts"], dts.astype(np.float32)])
    out["categorias"] = np.asarray(list(m1.CATS) + CATS_FIG)
    np.savez_compressed(DATOS5, **out)
    n_ent = int((out["parte"] == "entreno").sum())
    print(f"guardado {os.path.relpath(DATOS5, m1.RAIZ)}: {len(out['parte'])} trazos ({n_ent} para aprender; "
          f"{S} nuevos de figuras), {len(out['X'])} pasos ({time.time() - t0:.0f} s)", flush=True)


def entrenar(minutos=15.0, continuar=False):
    """Usa el mismo bucle de la v4, con los datos y el archivo de la v5. Arranca desde mano_v4.pt."""
    import torch
    m1.DATOS = DATOS5
    m4.PT4 = PT5
    if not continuar or not os.path.exists(PT5):
        ck = torch.load(os.path.join(m1.DIR_M, "mano_v4.pt"), map_location="cpu")
        for g in ck["opt"]["param_groups"]:
            g["lr"] = 3e-4                         # ajuste fino: más suave que el 1e-3 de inicio [DECISIÓN DE DISEÑO]
        ck["historia"] = [dict(h, de="v4") for h in ck["historia"]]
        torch.save(ck, PT5)
        print(f"mano_v5.pt creada desde mano_v4.pt (paso {ck['paso']}); tasa de aprendizaje 3e-4", flush=True)
    m4.entrenar(minutos, continuar=True)


class ManoV5(m4.ManoV4):
    """Misma forma de dibujar que la v4; red de la v5; plantillas del freno con las figuras incluidas."""

    def __init__(self, dev=None, ruta=PT5):
        viejo = m1.DATOS
        m1.DATOS = DATOS5
        try:
            super().__init__(dev=dev, ruta=ruta)
        finally:
            m1.DATOS = viejo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["preparar", "entrenar"])
    ap.add_argument("--minutos", type=float, default=15)
    ap.add_argument("--continuar", action="store_true")
    a = ap.parse_args()
    if a.accion == "preparar":
        preparar()
    else:
        entrenar(a.minutos, a.continuar)
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
