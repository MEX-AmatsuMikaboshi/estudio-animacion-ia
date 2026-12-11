"""trazo_mano_v8.py — LA MANO v8 (T08, intento 2): la mano v7 que además practicó con RASGOS (ojo, nariz, boca...).

Por qué, en sencillo:
  - En el examen 1 del nivel 3 la mano v7 (que nunca vio rasgos) dibujó nariz, oreja, boca, hoja y luna
    30–55 % más rápido que las personas y con menos temblor. [MEDIDO: nivel_3_rasgos/medicion.json, RESULTADO.md]
  - La v8 es la MISMA red y el MISMO arreglo de los pasos quietos que la v7, que sigue aprendiendo con los datos de la
    v5 (líneas, garabatos, zigzags, círculos y figuras) MÁS trazos humanos de los 8 rasgos. [DECISIÓN DE DISEÑO]
  - Quién se usa (para no hacer trampa en el examen) [DECISIÓN DE DISEÑO]:
      * se quitan TODAS las personas del examen 1 (origen "persona" en nivel_3_rasgos/dibujos.npz);
      * lo que queda se reparte con una regla fija por el número de dibujo (md5 del id): cubetas 0–5 = "practica"
        (de ahí salen los trazos de la v8), cubetas 6–9 = "reserva" (NUNCA se usa para entrenar: de ahí salen las
        personas y los modelos del examen 2). La regla no depende de ningún sorteo, así que se reproduce siempre.
      * De la "practica": 90 % para aprender y 10 % para vigilar.

Comandos (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py herramientas/trazo_mano_v8.py preparar
         (CPU; escribe nivel_3_rasgos/datos_mano_v8.npz)
  python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_3_rasgos/gpu_entreno_v8.csv
         -- python -I herramientas/trazo_mano_v8.py entrenar --minutos 4.3 --continuar
Archivo: proyectos/02_trazo_natural/nivel_3_rasgos/mano_v8.pt (arranca copiando nivel_2_figuras/mano_v7.pt; no la toca).
Uso: import trazo_mano_v8 as m8; mano = m8.ManoV8(); trazos = mano.dibujar(guias, semilla=0)
     m8.cubeta(id) -> 0..9 ; m8.es_reserva(cat, id) -> True si ese dibujo se puede usar en el examen 2.

Datos: Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0,
https://github.com/googlecreativelab/quickdraw-dataset
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_mano as m1  # noqa: E402
import trazo_mano_v4 as m4  # noqa: E402
import trazo_mano_v5 as m5  # noqa: E402
import trazo_mano_v7 as m7  # noqa: E402
import trazo_datos  # noqa: E402
import trazo_medidas as tm  # noqa: E402

DIR8 = os.path.join(m1.RAIZ, "proyectos", "02_trazo_natural", "nivel_3_rasgos")
DATOS8 = os.path.join(DIR8, "datos_mano_v8.npz")
PT8 = os.path.join(DIR8, "mano_v8.pt")
EXAMEN1 = os.path.join(DIR8, "dibujos.npz")
CATS_RASGO = ["eye", "nose", "ear", "mouth", "face", "leaf", "cup", "moon"]
POR_CAT = 5000          # trazos para aprender por rasgo
PRUEBA_CAT = 300        # trazos para vigilar por rasgo
MAX_DIBUJOS = 12000     # tope de dibujos revisados por categoría


def cubeta(kid):
    return int(hashlib.md5(str(kid).encode()).hexdigest(), 16) % 10


def personas_examen1():
    with np.load(EXAMEN1) as z:
        meta = json.loads(str(z["meta"]))
    return {(m["categoria"], m["id"]) for m in meta["dibujos"] if m["origen"] == "persona"}


def es_reserva(cat, kid, _p1=[]):
    if not _p1:
        _p1.append(personas_examen1())
    return (cat, str(kid)) not in _p1[0] and cubeta(kid) >= 6


def _trazos_rasgos(rng):
    p1 = personas_examen1()
    trazos, guias, parte, cat_de, escalas = [], [], [], [], []
    base = len(m1.CATS) + len(m5.CATS_FIG)
    t0 = time.time()
    for ci, cat in enumerate(CATS_RASGO):
        c = trazo_datos.Conjunto(cat)
        practica = np.asarray([d for d in range(c.n_dibujos)
                               if (cat, str(c.ids[d])) not in p1 and cubeta(c.ids[d]) < 6])
        practica = rng.permutation(practica)[:MAX_DIBUJOS]
        corte = int(0.9 * len(practica))
        for nombre, ds, meta in [("entreno", practica[:corte], POR_CAT), ("prueba", practica[corte:], PRUEBA_CAT)]:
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
                    cat_de.append(base + ci)
                    escalas.append(float(c.escala[d]))
                    n += 1
                if n >= meta:
                    break
        print(f"  {cat:6s} listo: {len(trazos)} trazos de rasgos ({len(practica)} dibujos de práctica; "
              f"{time.time() - t0:.0f} s)", flush=True)
    return trazos, guias, parte, cat_de, escalas


def preparar(semilla=8):
    """Igual que trazo_mano_v5.preparar, con los rasgos, y luego se junta con los datos de la v5."""
    rng = np.random.default_rng(semilla)
    t0 = time.time()
    trazos, guias, parte, cat_de, escalas = _trazos_rasgos(rng)
    S = len(trazos)
    Pq = [a[:, :2] + rng.uniform(-0.5, 0.5, (len(a), 2)) / e for a, e in zip(trazos, escalas)]   # igual que la v1/v5
    Pq = [np.vstack([a[:1, :2], p[1:]]) for a, p in zip(trazos, Pq)]
    lon = np.asarray([len(a) for a in trazos])
    mlen = np.asarray([len(g) for g in guias])
    X, Y = [], []
    # el avance se calcula por tandas de 5000 para que la memoria no crezca (rellenar hace matrices S x L)
    for b in range(0, S, 5000):
        sl = slice(b, min(b + 5000, S))
        Gp = m1.rellenar(guias[sl])
        Pp = m1.rellenar(Pq[sl])
        ml = mlen[sl]
        J = np.zeros((len(ml), Pp.shape[1]), np.int64)
        j = np.zeros(len(ml), np.int64)
        for t in range(Pp.shape[1]):
            j = m1.avanzar(Gp, ml, Pp[:, t].astype(float), j)
            J[:, t] = j
        for q, s in enumerate(range(sl.start, sl.stop)):
            a, p, n = trazos[s], Pq[s], lon[s]
            d = np.diff(p, axis=0)
            dt = np.maximum(np.diff(a[:, 2]), 1.0)
            prev_d = np.vstack([[0, 0], d[:-1]])
            prev_dt = np.concatenate([[0.0], dt[:-1]])
            primero = np.zeros(n - 1)
            primero[0] = 1
            Gs = Gp[q:q + 1]
            x = m1.rasgos(np.broadcast_to(Gs, (n - 1,) + Gs.shape[1:]), np.full(n - 1, ml[q]), p[:-1], J[q, :n - 1],
                          prev_d, prev_dt, dt, a[:-1, 2], primero)
            fin = np.zeros(n - 1)
            fin[-1] = 1
            X.append(x.astype(np.float32))
            Y.append(np.column_stack([d * m1.ESC, fin]).astype(np.float32))
        del Gp, Pp, J
        print(f"  rasgos de entrada {min(b + 5000, S)}/{S} ({time.time() - t0:.0f} s)", flush=True)
    z = np.load(m5.DATOS5)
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
    out["categorias"] = np.asarray(list(z["categorias"]) + CATS_RASGO)
    os.makedirs(DIR8, exist_ok=True)
    np.savez_compressed(DATOS8, **out)
    n_ent = int((out["parte"] == "entreno").sum())
    print(f"guardado {os.path.relpath(DATOS8, m1.RAIZ)}: {len(out['parte'])} trazos ({n_ent} para aprender; "
          f"{S} nuevos de rasgos), {len(out['X'])} pasos ({time.time() - t0:.0f} s)", flush=True)


def entrenar(minutos=4.3, continuar=False):
    import torch
    m1.DATOS = DATOS8
    m4.PT4 = PT8
    m1.cargar_datos = m7.cargar_sin_ruido_en_quietos       # usa m1.DATOS (= DATOS8) por dentro
    if not continuar or not os.path.exists(PT8):
        shutil.copyfile(m7.PT7, PT8)
        ck = torch.load(PT8, map_location="cpu")
        ck["historia"] = [dict(h, de=h.get("de", "v7")) for h in ck["historia"]]
        ck["inicio_v8"] = ck["paso"]
        torch.save(ck, PT8)
        print(f"mano_v8.pt creada desde mano_v7.pt (paso {ck['paso']}); con rasgos", flush=True)
    m4.entrenar(minutos, continuar=True)


class ManoV8(m5.ManoV5):
    """Misma forma de dibujar que la v4/v5/v7; red de la v8; plantillas del freno con los rasgos incluidos."""

    def __init__(self, dev=None, ruta=PT8):
        viejo = m1.DATOS
        m1.DATOS = DATOS8
        try:
            m4.ManoV4.__init__(self, dev=dev, ruta=ruta)
        finally:
            m1.DATOS = viejo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["preparar", "entrenar"])
    ap.add_argument("--minutos", type=float, default=4.3)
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
