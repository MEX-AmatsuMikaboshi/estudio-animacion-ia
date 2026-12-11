"""T09 · El puente, paso 3: rearmar los PEDAZOS del calco en TRAZOS como los haría una persona.

En sencillo:
  El calco (esqueleto) corta cada línea en todos los cruces: una línea que una persona haría de un jalón llega en 3 o 4
  pedazos. Aquí se vuelven a pegar:
  - Cada pedazo tiene dos puntas; en cada punta se mide hacia dónde va la línea (la dirección de sus últimos
    PUNTA_PX px).
  - Dos puntas de pedazos distintos se pueden unir si están a menos de MAX_HUECO px y la línea SIGUE DERECHO al pasar
    de una a otra (el giro es de menos de MAX_GIRO grados) [DECISIÓN DE DISEÑO: es la "buena continuación" de la
    Gestalt: en un cruce, una línea sigue por el camino que menos la tuerce. Fuente: Wertheimer (1923) [SIN VERIFICAR
    página]; se marca como decisión nuestra].
  - Se unen primero las parejas que menos giran (y menos hueco tienen); cada punta se usa una sola vez y un trazo no se
    une consigo mismo (no se cierran lazos: un óvalo queda abierto donde lo cortó el calco).
  - Huecos de más de HUECO_CORTO px solo se saltan si los dos pedazos miden LARGO_MIN px o más: así las pecas y
    rayitas sueltas no se encadenan en garabatos [DECISIÓN DE DISEÑO, probado: con hueco 8 y sin esta regla las
    pecas se volvían cadenas; ver rearmado_u01_h8.png].
  - Tope: como mucho MAX_PIEZAS pedazos por trazo (para no hacer serpientes que recorren media cara).
Comando (desde la raíz; no usa la gráfica):
  python -I proyectos/02_trazo_natural/puente_anime/rearmar.py [--calco ruta.json] [--nombre u01] [--hueco 8] [--giro 40]
Salida (en esta carpeta): rearmado_<nombre>.json (los trazos rearmados, con puntos_px, anchos_px y de qué pedazos
  salen), rearmado_<nombre>.png (antes: cada pedazo de un color; después: cada trazo de un color) y lo que imprime.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
CALCO = RAIZ / "pruebas/calco_trazos/U01_v4_1/trazos_v4.json"
PUNTA_PX = 6.0
MAX_HUECO = 8.0
MAX_GIRO = 40.0
HUECO_CORTO = 4.0      # huecos de más de esto solo se saltan entre pedazos de LARGO_MIN px o más
LARGO_MIN = 15.0
MAX_PIEZAS = 8


def largo(P):
    return float(np.sum(np.hypot(*np.diff(P, axis=0).T))) if len(P) > 1 else 0.0


def dir_punta(P, cual):
    """Dirección unitaria con la que la línea SALE por esa punta (hacia afuera del pedazo)."""
    Q = P if cual == 1 else P[::-1]          # Q termina en la punta
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q[::-1], axis=0).T))])
    j = int(np.searchsorted(s, PUNTA_PX))
    j = min(max(j, 1), len(Q) - 1)
    v = Q[-1] - Q[::-1][j]
    n = np.hypot(*v)
    return v / n if n > 1e-9 else None


class Conjuntos:
    def __init__(self, n):
        self.p = list(range(n))

    def raiz(self, a):
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a


def rearmar(trazos):
    P = [np.asarray(t["puntos_px"], float) for t in trazos]
    W = [np.asarray(t.get("anchos_px", [1.0] * len(t["puntos_px"])), float) for t in trazos]
    n = len(P)
    largos = [largo(Q) for Q in P]
    puntas = []                           # (pedazo, cual 0=inicio 1=final, punto, dirección hacia afuera)
    for i in range(n):
        if len(P[i]) < 2 or largo(P[i]) < 1.0:
            continue
        for cual in (0, 1):
            d = dir_punta(P[i], cual)
            if d is not None:
                puntas.append((i, cual, P[i][-1 if cual else 0], d))
    xy = np.array([p[2] for p in puntas])
    parejas = []
    for a in range(len(puntas)):
        dist = np.hypot(*(xy - xy[a]).T)
        for b in np.nonzero(dist <= MAX_HUECO)[0]:
            if b <= a or puntas[b][0] == puntas[a][0]:
                continue
            # al pasar de a a b, la línea sale de a con dirección da y entra a b con dirección -db
            giro = np.degrees(np.arccos(np.clip(np.dot(puntas[a][3], -puntas[b][3]), -1, 1)))
            if dist[b] > HUECO_CORTO and min(largos[puntas[a][0]], largos[puntas[b][0]]) < LARGO_MIN:
                continue
            if giro <= MAX_GIRO:
                parejas.append((giro + 5.0 * dist[b], a, b, giro, float(dist[b])))
    parejas.sort()
    usada = set()
    conj = Conjuntos(n)
    piezas = {i: 1 for i in range(n)}
    union = {}                            # (pedazo, cual) -> (pedazo, cual)
    for _, a, b, giro, d in parejas:
        if a in usada or b in usada:
            continue
        i, j = puntas[a][0], puntas[b][0]
        ri, rj = conj.raiz(i), conj.raiz(j)
        if ri == rj or piezas[ri] + piezas[rj] > MAX_PIEZAS:
            continue
        conj.p[rj] = ri
        piezas[ri] += piezas[rj]
        usada |= {a, b}
        union[(i, puntas[a][1])] = (j, puntas[b][1])
        union[(j, puntas[b][1])] = (i, puntas[a][1])
    # recorrer las cadenas: empezar en un pedazo con una punta libre
    hecho = set()
    salida = []
    for i in range(n):
        if i in hecho:
            continue
        # buscar el extremo de la cadena caminando hacia atrás desde la punta 0
        cur, entra = i, 0
        visto = {i}
        while (cur, entra) in union:
            nj, nc = union[(cur, entra)]
            if nj in visto:
                break
            visto.add(nj)
            cur, entra = nj, 1 - nc   # en el siguiente pedazo seguimos hacia su otra punta
        # ahora cur es un extremo; la cadena empieza por la punta 'entra' de cur
        orden = []
        a, desde = cur, entra
        while a is not None and a not in hecho:
            hecho.add(a)
            orden.append((a, desde))
            sale = 1 - desde
            if (a, sale) in union:
                b, cb = union[(a, sale)]
                a, desde = (b, cb) if b not in hecho else (None, None)
            else:
                a = None
        pts, anc = [], []
        for k, desde in orden:
            Q, A = (P[k], W[k]) if desde == 0 else (P[k][::-1], W[k][::-1])
            if pts and np.hypot(*(pts[-1][-1] - Q[0])) < 1e-6:
                Q, A = Q[1:], A[1:]
            pts.append(Q)
            anc.append(A)
        Pt = np.concatenate(pts) if pts else P[i]
        At = np.concatenate(anc) if anc else W[i]
        salida.append(dict(puntos_px=np.round(Pt, 2).tolist(), anchos_px=np.round(At, 2).tolist(),
                           largo_px=round(largo(Pt), 1), pedazos=[int(k) for k, _ in orden]))
    return salida, len(parejas)


def colores(n, semilla=3):
    rng = np.random.default_rng(semilla)
    return [tuple(int(v) for v in rng.integers(30, 220, 3)) for _ in range(n)]


def pintar(lista, tam, cab, titulo, fuente, zoom):
    im = Image.new("RGB", (tam[0], tam[1] + cab), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((8, 5), titulo, fill=(0, 0, 0), font=fuente)
    for P, col in lista:
        if len(P) < 2:
            continue
        d.line([(x * zoom, y * zoom + cab) for x, y in P], fill=col, width=2)
    return im


def main():
    global MAX_HUECO, MAX_GIRO
    ap = argparse.ArgumentParser()
    ap.add_argument("--calco", default=str(CALCO))
    ap.add_argument("--nombre", default="u01")
    ap.add_argument("--hueco", type=float, default=MAX_HUECO)
    ap.add_argument("--giro", type=float, default=MAX_GIRO)
    a = ap.parse_args()
    MAX_HUECO, MAX_GIRO = a.hueco, a.giro
    ruta = Path(a.calco)
    d = json.loads(ruta.read_text(encoding="utf-8"))
    trazos = d["trazos"]
    salida, n_parejas = rearmar(trazos)
    antes = [largo(np.asarray(t["puntos_px"], float)) for t in trazos]
    despues = [t["largo_px"] for t in salida]
    res = dict(calco=str(ruta.relative_to(RAIZ)) if ruta.is_relative_to(RAIZ) else str(ruta),
               max_hueco_px=MAX_HUECO, max_giro_grados=MAX_GIRO, max_piezas=MAX_PIEZAS,
               pedazos=len(trazos), trazos=len(salida), parejas_posibles=n_parejas,
               pedazos_de_20px_o_mas=int(sum(L >= 20 for L in antes)),
               trazos_de_20px_o_mas=int(sum(L >= 20 for L in despues)),
               largo_mediano_antes_20px=round(float(np.median([L for L in antes if L >= 20])), 1),
               largo_mediano_despues_20px=round(float(np.median([L for L in despues if L >= 20])), 1),
               piezas_por_trazo=dict(zip(*[v.tolist() for v in np.unique([len(t["pedazos"]) for t in salida],
                                                                           return_counts=True)])))
    res["piezas_por_trazo"] = {str(k): v for k, v in res["piezas_por_trazo"].items()}
    out = dict(resumen=res, tamano_px=d.get("tamano_px"), trazos=salida)
    (CARPETA / f"rearmado_{a.nombre}.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")

    try:
        fuente = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        fuente = ImageFont.load_default()
    lado = d.get("tamano_px", [480, 480])
    zoom = 1.6
    tam = (int(lado[0] * zoom), int(lado[1] * zoom))
    c1 = colores(len(trazos))
    c2 = colores(len(salida), 5)
    im1 = pintar([(np.asarray(t["puntos_px"], float), c) for t, c in zip(trazos, c1)], tam, 26,
                 f"Antes: {len(trazos)} pedazos (cada uno de un color)", fuente, zoom)
    im2 = pintar([(np.asarray(t["puntos_px"], float), c) for t, c in zip(salida, c2)], tam, 26,
                 f"Después: {len(salida)} trazos rearmados (cada uno de un color)", fuente, zoom)
    hoja = Image.new("RGB", (tam[0] * 2, tam[1] + 26), (255, 255, 255))
    hoja.paste(im1, (0, 0))
    hoja.paste(im2, (tam[0], 0))
    hoja.save(CARPETA / f"rearmado_{a.nombre}.png")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
    sys.stdout.flush()
