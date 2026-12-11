"""Balón de fútbol: costuras de un icosaedro truncado dibujadas sobre una esfera."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI.parents[4] / "herramientas")]
import vuelta as v

td = v.td
SEMILLA = 2223
RADIO = .58
PASOS_ARISTA = 73


def unitario(p):
    return p / np.linalg.norm(p, axis=-1, keepdims=True)


def construir():
    """Trunca en los tercios de las 30 aristas del icosaedro regular [CÁLCULO]."""
    oro = (1 + np.sqrt(5)) / 2
    pares = [(s, t * oro) for s in (-1, 1) for t in (-1, 1)]
    vertices = np.array([(0, x, y) for x, y in pares] + [(x, y, 0) for x, y in pares]
                        + [(y, 0, x) for x, y in pares])
    caras = sorted(tuple(sorted(f)) for f in ConvexHull(vertices).simplices)
    ids = {}
    puntos = []
    vecinos = {i: set() for i in range(len(vertices))}
    hexagonos = []
    for a, b, c in caras:
        panel = []
        for i, j in ((a, b), (b, c), (c, a)):
            vecinos[i].add(j)
            vecinos[j].add(i)
            for x, y in ((i, j), (j, i)):
                if (x, y) not in ids:
                    ids[x, y] = len(puntos)
                    puntos.append((2 * vertices[x] + vertices[y]) / 3)
                panel.append(ids[x, y])
        hexagonos.append(panel)
    pentagonos = []
    for i, vecinos_de_i in vecinos.items():
        orden = sorted(vecinos_de_i)
        normal = unitario(vertices[i])
        x = vertices[orden[0]] - vertices[i]
        x = unitario(x - (x @ normal) * normal)
        y = np.cross(normal, x)
        pts = vertices[orden]
        por_angulo = np.argsort(np.arctan2(pts @ y, pts @ x))
        pentagonos.append([ids[i, orden[j]] for j in por_angulo])
    aristas = {}
    for i, panel in enumerate(pentagonos + hexagonos):
        for a, b in zip(panel, panel[1:] + panel[:1]):
            aristas.setdefault(tuple(sorted((a, b))), []).append(i)
    assert len(puntos) == 60 and len(pentagonos) == 12 and len(hexagonos) == 20
    assert len(aristas) == 90 and all(len(ids) == 2 for ids in aristas.values())
    assert all(np.isclose(np.linalg.norm(np.asarray(puntos[a]) - puntos[b]), 2 / 3) for a, b in aristas)
    return RADIO * unitario(np.array(puntos)), pentagonos + hexagonos, sorted(aristas)


def muestrear(arista):
    t = np.linspace(0, 1, PASOS_ARISTA)
    return RADIO * unitario(arista[0] + t[:, None] * (arista[1] - arista[0]))


def libre(p, ojo):
    """La normal radial del panel mira hacia la cámara."""
    return np.einsum("...j,j->...", p, ojo) >= RADIO ** 2 - 1e-10


def referencia(p, ojo):
    """Control independiente: la raíz menor de la intersección rayo-esfera."""
    d = p - ojo
    a = np.sum(d * d, axis=-1)
    b = 2 * np.einsum("...j,j->...", d, ojo)
    c = ojo @ ojo - RADIO ** 2
    raiz = 2 * c / (-b + np.sqrt(np.maximum(b * b - 4 * a * c, 0)))
    return raiz >= 1 - 5e-8


def silueta(vista):
    n = unitario(vista.ojo)
    c = RADIO ** 2 / np.linalg.norm(vista.ojo)
    r = np.sqrt(RADIO ** 2 - c ** 2)
    t = np.linspace(0, 2 * np.pi, 181)
    u, w = vista.giro.T[:, :2].T
    return c * n + r * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * w)


def calcomanias(taller, aristas):
    """Reusa las calcomanías de T21. Aquí las coordenadas locales se pegan al balón."""
    guias = [[[-.5, 0], [.5, 0]] for _ in aristas]
    marca = dict(pieza="balon", cara="costuras", centro=[0, 0], tam=[1, .65], trazos=guias)
    tintas = td.preparar_calcomanias([marca], taller, SEMILLA)[0]["trazos"]
    salida = []
    for (a, b), t in zip(aristas, tintas):
        centro, eje = (a + b) / 2, b - a
        transversal = np.cross(unitario(centro), eje)
        p = t["curva"]
        # Los extremos se fijan al vértice compartido. El resto conserva el trazo de la mano.
        corregido = p - np.linspace(0, 1, len(p))[:, None] * (p[-1] - [.5, 0])
        corregido -= np.linspace(1, 0, len(p))[:, None] * (p[0] - [-.5, 0])
        curva = RADIO * unitario(centro + corregido[:, :1] * eje + corregido[:, 1:] * transversal)
        salida.append((curva, t["presion"], t["tiempo"], t["pausa_ms"]))
    return salida


def coser(vista, tinta, hasta_ms=None):
    """Recorta sobre la esfera cada costura antes de pintarla."""
    visibles, t0, discrepancias, muestras, cortes = [], 0.0, 0, 0, 0
    for p, presion, tiempo, pausa in tinta:
        t0 += pausa
        cuantos = len(tiempo) if hasta_ms is None else np.searchsorted(tiempo + t0, hasta_ms, side="right")
        t0 += float(tiempo[-1])
        if cuantos < 2:
            continue
        p = p[:cuantos]
        # Las muestras originales se guardan en la esfera y nunca se regeneran por vista.
        mascara = libre(p, vista.ojo)
        discrepancias += int(np.count_nonzero(mascara != referencia(p, vista.ojo)))
        muestras += len(p)
        cortes += int(np.count_nonzero(mascara[1:] != mascara[:-1]))
        xy = vista.proyectar(p)
        for a, b in td._corridas(mascara):
            tramo = xy[a:b + 1]
            if a > 0:
                tramo = np.vstack([corte_esfera(p[a], p[a - 1], vista), tramo])
            if b < len(p) - 1:
                tramo = np.vstack([tramo, corte_esfera(p[b], p[b + 1], vista)])
            if len(tramo) > 1:
                visibles.append((tramo, presion))
    return visibles, dict(muestras=muestras, desacuerdos=discrepancias, cortes=cortes)


def corte_esfera(a, b, vista):
    for _ in range(18):
        medio = RADIO * unitario((a + b) / 2)
        if libre(medio, vista.ojo):
            a = medio
        else:
            b = medio
    return vista.proyectar(a[None])[0]


def pintar(balon, vistas, trazo_circulo, origen, hasta_ms=None):
    lateral, _ = v.pintar(trazo_circulo, origen, hasta_ms)
    escala = v.SS
    capa = Image.new("L", (v.LADO * escala, v.LADO * escala))
    dr = ImageDraw.Draw(capa)
    for xy, presion in vistas:
        ancho = max(1, round(escala * 1.55 * presion / td.e3.HABITOS["presion_contorno"]))
        dr.line([tuple(p) for p in xy * escala], fill=255, width=ancho, joint="curve")
    # El pincel de una costura tampoco puede colgar fuera de la silueta exacta.
    mascara = Image.new("L", capa.size)
    ImageDraw.Draw(mascara).polygon([tuple(p) for p in balon * escala], fill=255)
    alpha = np.minimum(np.asarray(capa), np.asarray(mascara))
    lateral.paste((48, 49, 54), mask=Image.fromarray(alpha).resize(lateral.size, Image.Resampling.LANCZOS))
    return lateral


class Balon:
    def __init__(self, taller):
        posiciones, self.paneles, ids = construir()
        aristas = posiciones[np.asarray(ids)]
        self.nominales = np.array([muestrear(a) for a in aristas])
        self.tinta = calcomanias(taller, aristas)
        self.encuadre = np.vstack([np.eye(3), -np.eye(3)]) * RADIO
        self.taller = taller
        v.guardar(AQUI / "paneles.json", dict(pentagonos=12, hexagonos=20, nodos=posiciones.tolist(),
                                              paneles=self.paneles, aristas=ids))

    def imagen(self, giro, altura, prefacio=False):
        vista = v.Vista(self.encuadre, giro, altura)
        p = silueta(vista)
        P = vista.proyectar(p)
        polo = td.Pieza("balon", "pelota", 1, 1, 1)
        linea = td.e3.Linea("contorno", "silueta", P, p, cerrada=True)
        plan, lado = v.planear(self.taller, [(polo, [linea])], SEMILLA, .15)
        circulo, cuenta = self.taller.dibujar(plan, lado, SEMILLA + 5000)
        origen = [t.linea for t in plan]
        vistas, oclusion = coser(vista, self.tinta)
        imagen = pintar(P, vistas, circulo, origen)
        nominal = self.nominales
        control = libre(nominal, vista.ojo)
        oclusion["muestras"] += control.size
        oclusion["desacuerdos"] += int(np.count_nonzero(control != referencia(nominal, vista.ojo)))
        oclusion["aristas_visibles"] = int(np.count_nonzero(control.any(axis=1)))
        oclusion["aristas_parciales"] = int(np.count_nonzero(control.any(axis=1) & ~control.all(axis=1)))
        medidas = td.medir_forma(circulo, [linea], lado)
        suma, muestras = 0.0, 0
        for fila, (puntos, _, _, _) in enumerate(self.tinta):
            puntos = puntos[libre(puntos, vista.ojo)]
            if len(puntos):
                q = vista.proyectar(nominal[fila])
                d = td._dist2d(vista.proyectar(puntos), q[:-1], q[1:])
                suma += d.sum()
                muestras += len(d)
        error = 100 * suma / muestras / lado
        medidas["forma_silueta_pct"] = medidas["forma_media_pct"]
        medidas["forma_costuras_pct"] = round(float(error), 4)
        medidas["forma_media_pct"] = max(medidas["forma_silueta_pct"], medidas["forma_costuras_pct"])
        cuenta["trazos"] += len(vistas)
        cuenta["por_la_mano"] += len(vistas)
        previa = []
        if prefacio:
            duracion_circulo = td._tiempo_total(circulo)
            duracion_costuras = sum(float(t[-1]) + pausa for _, _, t, pausa in self.tinta)
            for i in range(1, 31):
                if i <= 10:
                    previa.append(pintar(P, [], circulo, origen, i / 10 * duracion_circulo))
                else:
                    parcial, _ = coser(vista, self.tinta, (i - 10) / 20 * duracion_costuras)
                    previa.append(pintar(P, parcial, circulo, origen))
        datos = dict(**cuenta, **medidas, **oclusion)
        retorno = vista.proyectar(np.concatenate([p for p, _, _, _ in self.tinta]))
        return imagen, datos, previa, (retorno, lado, control)


def main():
    import argparse
    import torch

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--solo-hoja", action="store_true")
    args = ap.parse_args()
    torch.set_num_threads(5)
    taller = td.Taller("3d")
    balon = Balon(taller)
    imagenes, filas, nombres = [], [], []
    for altura in v.ALTURAS:
        for giro in range(v.GIRO_INICIAL, v.GIRO_INICIAL + 360, 45):
            im, datos, _, _ = balon.imagen(giro, altura)
            imagenes.append(im)
            filas.append(dict(vuelta=giro, altura=altura, **datos))
            nombres.append(f"Giro {giro}°  ·  Altura {altura}°")
    v.hoja(AQUI / "hoja_vistas.png", imagenes, nombres, 8, 236)
    v.guardar(AQUI / "vistas.json", filas)
    if args.solo_hoja:
        print(json.dumps(v.resumen(filas), ensure_ascii=False))
        return
    imagenes, giros, nombres, inicio, retornos = [], [], [], {}, {}
    for i, (fase, giro, altura) in enumerate(v.camino()):
        im, datos, prefacio, regreso = balon.imagen(giro, altura, prefacio=i == 0)
        if prefacio:
            intro = prefacio
        if fase in ("vuelta a la altura", "vuelta desde arriba") and altura not in inicio:
            inicio[altura] = regreso
        if fase.startswith("regreso"):
            antes, lado, vis = inicio[altura]
            despues, _, vis2 = regreso
            assert np.array_equal(vis, vis2)
            retornos[fase] = float(100 * np.linalg.norm(antes - despues, axis=1).max() / lado)
        imagenes.append(im)
        giros.append(dict(cuadro=i, fase=fase, vuelta=giro, altura=altura, **datos))
        nombres.append(f"Giro {giro % 360:.0f}°  ·  Altura {altura:.0f}°")
        if i % 24 == 0:
            print(json.dumps(giros[-1], ensure_ascii=False), flush=True)
    indices = (0, 17, 35, 54, 72, 84, 97, 114, 133, 151, 169, 189)
    v.hoja(AQUI / "tira.png", [imagenes[i] for i in indices], [nombres[i] for i in indices], 4, 245)
    formatos = v.exportar(AQUI, intro + imagenes + [imagenes[-1]] * 12)
    resumen = dict(hoja=v.resumen(filas), giro=v.resumen(giros), retorno_pct=retornos, formatos=formatos,
                   mano=taller.mano, pentagonos=12, hexagonos=20, aristas=90)
    v.guardar(AQUI / "vuelta.json", dict(resumen=resumen, cuadros=giros))
    print(json.dumps(resumen, ensure_ascii=False), flush=True)
    assert all(f["forma_media_pct"] <= 2 and f["desacuerdos"] == 0 for f in filas + giros)
    assert all(0 < f["aristas_visibles"] < 90 and f["aristas_parciales"] > 0 for f in filas + giros)
    assert all(x <= 1 for x in retornos.values())


if __name__ == "__main__":
    main()
