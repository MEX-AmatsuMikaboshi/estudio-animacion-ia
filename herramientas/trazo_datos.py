"""trazo_datos.py — lector de Quick, Draw! (formato raw, con tiempo) para la escuela de trazo natural.

Qué hace (en sencillo):
  - Lee los archivos datos/quickdraw_raw/<categoria>.ndjson (solo dibujos con recognized=true).
  - Separa cada dibujo en trazos con (x, y, t). Quita trazos de menos de 3 puntos.
  - Normaliza el tamaño: el lado mayor de la caja del dibujo mide 1 y el centro queda en (0, 0).
    El tiempo se guarda en milisegundos desde el inicio del dibujo (así se ven las pausas entre trazos).
  - Guarda un .npz por categoría en datos/procesado/ para entrenar rápido.

Formato del .npz (todo en arreglos de numpy):
  puntos        (N, 3) float32   x, y normalizados y t en ms (desde el inicio del dibujo)
  trazo_inicio  (S+1,) int64     el trazo k va de puntos[trazo_inicio[k]] a puntos[trazo_inicio[k+1]-1]
  trazo_dibujo  (S,)  int32      a qué dibujo pertenece cada trazo
  trazo_orden   (S,)  int16      número de trazo dentro de su dibujo (0 = el primero)
  dibujo_escala (D,)  float32    cuántos píxeles de la pantalla original mide 1 unidad (para volver a píxeles)
  dibujo_pais   (D,)  <U2        código de país
  dibujo_id     (D,)  <U20       key_id de Google
  categoria     ()    str

Comando (regenera todo):
  python -I herramientas/trazo_datos.py
  python -I herramientas/trazo_datos.py --categorias circle line   (solo algunas)

Fuente de los datos: Google Creative Lab, The Quick, Draw! Dataset,
https://github.com/googlecreativelab/quickdraw-dataset (licencia CC BY 4.0).
"""
import argparse
import json
import os
import sys

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR_RAW = os.path.join(RAIZ, "proyectos", "02_trazo_natural", "datos", "quickdraw_raw")
DIR_PROC = os.path.join(RAIZ, "proyectos", "02_trazo_natural", "datos", "procesado")


def leer_dibujos(ruta, solo_reconocidos=True, limite=None):
    """Genera (pais, key_id, trazos) por dibujo. trazos = lista de arreglos (n, 3) en píxeles y ms."""
    n = 0
    with open(ruta, encoding="utf8") as fh:
        for linea in fh:
            try:
                d = json.loads(linea)
            except json.JSONDecodeError:
                continue  # el archivo se cortó a ~30 MB: el último renglón puede venir incompleto
            if solo_reconocidos and not d.get("recognized", False):
                continue
            trazos = []
            for s in d["drawing"]:
                if len(s) < 3:
                    continue
                x, y, t = s[0], s[1], s[2]
                m = min(len(x), len(y), len(t))
                if m < 3:
                    continue
                a = np.stack([np.asarray(x[:m], float), np.asarray(y[:m], float), np.asarray(t[:m], float)], 1)
                trazos.append(a)
            if not trazos:
                continue
            yield d.get("countrycode", "") or "", str(d.get("key_id", "")), trazos
            n += 1
            if limite and n >= limite:
                return


def normalizar(trazos):
    """Lado mayor de la caja = 1, centro en (0,0). Devuelve (trazos_norm, escala_px)."""
    todo = np.concatenate(trazos, 0)
    xmin, ymin = todo[:, 0].min(), todo[:, 1].min()
    xmax, ymax = todo[:, 0].max(), todo[:, 1].max()
    escala = max(xmax - xmin, ymax - ymin, 1.0)
    cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2
    t0 = todo[:, 2].min()
    out = []
    for a in trazos:
        b = a.copy()
        b[:, 0] = (a[:, 0] - cx) / escala
        b[:, 1] = (a[:, 1] - cy) / escala
        b[:, 2] = a[:, 2] - t0
        out.append(b)
    return out, escala


def procesar_categoria(cat, limite=None):
    ruta = os.path.join(DIR_RAW, cat + ".ndjson")
    puntos, inicio, t_dib, t_ord = [], [0], [], []
    escalas, paises, ids = [], [], []
    for pais, kid, trazos in leer_dibujos(ruta, limite=limite):
        norm, esc = normalizar(trazos)
        di = len(escalas)
        for k, a in enumerate(norm):
            puntos.append(a.astype(np.float32))
            inicio.append(inicio[-1] + len(a))
            t_dib.append(di)
            t_ord.append(k)
        escalas.append(esc)
        paises.append(pais[:2])
        ids.append(kid[:20])
    os.makedirs(DIR_PROC, exist_ok=True)
    salida = os.path.join(DIR_PROC, cat + ".npz")
    np.savez_compressed(
        salida,
        puntos=np.concatenate(puntos, 0),
        trazo_inicio=np.asarray(inicio, np.int64),
        trazo_dibujo=np.asarray(t_dib, np.int32),
        trazo_orden=np.asarray(t_ord, np.int16),
        dibujo_escala=np.asarray(escalas, np.float32),
        dibujo_pais=np.asarray(paises, "<U2"),
        dibujo_id=np.asarray(ids, "<U20"),
        categoria=np.asarray(cat),
    )
    return salida, len(escalas), len(t_dib), inicio[-1]


class Conjunto:
    """Abre un .npz procesado. c.trazo(k) -> (n,3); c.dibujo(d) -> lista de trazos."""

    def __init__(self, cat_o_ruta):
        ruta = cat_o_ruta if cat_o_ruta.endswith(".npz") else os.path.join(DIR_PROC, cat_o_ruta + ".npz")
        z = np.load(ruta)
        self.categoria = str(z["categoria"])
        self.puntos = z["puntos"]
        self.inicio = z["trazo_inicio"]
        self.trazo_dibujo = z["trazo_dibujo"]
        self.trazo_orden = z["trazo_orden"]
        self.escala = z["dibujo_escala"]
        self.pais = z["dibujo_pais"]
        self.ids = z["dibujo_id"]
        self.n_trazos = len(self.trazo_dibujo)
        self.n_dibujos = len(self.escala)
        # primer trazo de cada dibujo
        self.dib_inicio = np.searchsorted(self.trazo_dibujo, np.arange(self.n_dibujos + 1))

    def trazo(self, k):
        return self.puntos[self.inicio[k]:self.inicio[k + 1]]

    def dibujo(self, d):
        return [self.trazo(k) for k in range(self.dib_inicio[d], self.dib_inicio[d + 1])]


def categorias_disponibles():
    return sorted(f[:-7] for f in os.listdir(DIR_RAW) if f.endswith(".ndjson"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--categorias", nargs="*", default=None)
    ap.add_argument("--limite", type=int, default=None, help="máximo de dibujos por categoría (para pruebas)")
    a = ap.parse_args()
    cats = a.categorias or categorias_disponibles()
    for c in cats:
        salida, nd, ns, npnt = procesar_categoria(c, a.limite)
        print(f"{c:12s} dibujos={nd:6d} trazos={ns:7d} puntos={npnt:9d} -> {os.path.relpath(salida, RAIZ)}")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
