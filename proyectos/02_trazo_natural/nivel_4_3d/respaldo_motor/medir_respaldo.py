"""Reproduce T26 y registra por qué cada guía llega al respaldo."""
import argparse
from collections import Counter
from contextlib import contextmanager
import json
from pathlib import Path
import sys

import numpy as np

AQUI = Path(__file__).resolve().parent
T26 = AQUI.parent / "revolucion"
sys.path.insert(0, str(T26))
import examen as ex
from trazo_director_contorno import _arco, _en_arco


@contextmanager
def escuchar(dibujante):
    mano = dibujante.mano
    original = mano.dibujar
    llamadas = []

    def dibujar(guias, **opciones):
        resultados = original(guias, **opciones)
        llamadas.append((guias, resultados))
        return resultados

    mano.dibujar = dibujar
    try:
        yield llamadas
    finally:
        del mano.dibujar


def causas(dibujante, plan, dibujo, lado, llamadas):
    # Recorre las mismas colas de Dibujante.dibujar y verifica cada guía recibida.
    escala = dibujante.ESCALA_REL * lado
    razones, guias = {}, {}
    for i, trazo in enumerate(plan):
        if _arco(trazo.guia)[-1] / escala < dibujante.MIN_MANO:
            razones[i] = "corto"
            continue
        centro = (trazo.guia.min(0) + trazo.guia.max(0)) / 2
        g = dibujante.m1.remuestrear((trazo.guia - centro) / escala)
        if _arco(g)[-1] >= 24:
            razones[i] = "largo"
        else:
            guias[i] = g
    pendientes = sorted(guias, key=lambda i: len(guias[i]))
    lotes = iter(llamadas)
    for _ in range(dibujante.REINTENTOS + 1):
        rechazados = []
        for a in range(0, len(pendientes), dibujante.LOTE):
            grupo = pendientes[a:a + dibujante.LOTE]
            entradas, salidas = next(lotes)
            for i, g, xyz in zip(grupo, entradas, salidas, strict=True):
                np.testing.assert_array_equal(g, guias[i])
                dx = xyz[:, None, 0] - g[None, :, 0]
                dy = xyz[:, None, 1] - g[None, :, 1]
                dist = np.hypot(dx, dy)
                lejos = dist.min(1).max() * escala > dibujante.MAX_DESVIO_PX
                incompleto = dist.argmin(1).max() < .95 * (len(g) - 1)
                if lejos or incompleto:
                    razones[i] = "desvio_y_avance" if lejos and incompleto else ("desvio" if lejos else "avance")
                    rechazados.append(i)
                else:
                    razones[i] = "mano"
        pendientes = rechazados
    assert next(lotes, None) is None
    assert all((razones[i] == "mano") == d["por_la_mano"] for i, d in enumerate(dibujo))
    return razones


def tipo(trazo):
    if trazo.tipo != "contorno":
        return "construccion"
    return trazo.sub


def giro_acumulado(p, s):
    # Cambios de dirección en grados, muestreados cada 2 px de guía.
    n = int(np.clip(np.ceil(s[-1] / 2), 2, 2048))
    d = np.diff(_en_arco(p, s, np.linspace(0, s[-1], n + 1)), axis=0)
    a = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    return float(np.degrees(abs(np.diff(a)).sum()))


def inventario(nombre, taller, pincel):
    guion, piezas, _, perfiles = ex.director.leer_guion(ex.guion(nombre))
    carpeta = T26 / nombre
    filas = json.loads((carpeta / "vistas.json").read_text(encoding="utf-8"))["vistas"]
    filas += json.loads((carpeta / "vuelta.json").read_text(encoding="utf-8"))["cuadros"]
    pesos = Counter(f["altura"] for f in filas)
    por_altura, datos = {}, []
    for altura in pesos:
        camara = dict(guion["camara"], altura=altura)
        with escuchar(taller.dib) as lotes:
            r = ex.director.dibujar_vista(piezas, perfiles, camara, ex.v.LADO, taller, pincel, guion["semilla"])
        plan, dibujo, lado = r["plan"], r["dibujo"], r["ancho"]
        razones = causas(taller.dib, plan, dibujo, lado, lotes)
        por_altura[altura] = (len(plan), r["info"]["por_la_mano"])
        for i, trazo in enumerate(plan):
            s = _arco(trazo.guia)
            datos.append(dict(altura=altura, indice=i, peso=pesos[altura], tipo=tipo(trazo),
                              origen=trazo.linea.extra.get("nombre"), causa=razones[i],
                              largo_px=round(float(s[-1]), 4),
                              largo_normalizado=round(float(s[-1]) / (taller.dib.ESCALA_REL * lado), 5),
                              giro_grados=round(giro_acumulado(trazo.guia, s), 3)))
    for f in filas:
        assert por_altura[f["altura"]] == (f["trazos"], f["por_la_mano"]), (nombre, f["altura"])
    return dict(vistas=len(filas), alturas=len(pesos), trazos=sum(f["trazos"] for f in filas),
                motor=sum(f["de_un_toque"] for f in filas), guias=datos)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("objeto", nargs="?", choices=ex.OBJETOS)
    args = parser.parse_args()
    import torch
    torch.set_num_threads(4)
    taller, pincel = ex.director.td.Taller("3d"), ex.ContornoConUniones(.52)
    datos = {}
    for nombre in ((args.objeto,) if args.objeto else ex.OBJETOS):
        muestra = inventario(nombre, taller, pincel)
        datos[nombre] = muestra
        razones = Counter()
        for fila in muestra["guias"]:
            razones[fila["causa"]] += fila["peso"]
        print(nombre, muestra["vistas"], muestra["alturas"], dict(razones), flush=True)
    salida = f"diagnostico_{args.objeto}.json" if args.objeto else "diagnostico.json"
    ex.v.guardar(AQUI / salida, datos)


if __name__ == "__main__":
    main()
