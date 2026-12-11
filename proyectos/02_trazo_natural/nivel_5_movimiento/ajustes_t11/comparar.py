"""Compara la v5 y los cambios de T11 en los 144 dibujos de T27 y los 74 de T28."""
import argparse
import json
import os
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
PELOTA = AQUI.parent / "pelota_rebota"
CUBO = AQUI.parent / "cubo_rueda"
sys.path[:0] = [str(PELOTA), str(CUBO)]

import numpy as np
import torch
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

import animar as pelota
import diagnostico
import examen
import medir_rueda
import rodar as cubo
import trazo_director_v6 as v6
from trazo_director_contorno import _arco, _en_arco
from trazo_uniones import pintar

CAMARAS = ("fija", "orbita")


def guardar(ruta, datos):
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def abrir(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


class ArcosSinAcotar(v6.Pincel):
    def _acotar_arcos(self, dibujo, plan):
        pass


class ArcosPrimerAjuste(v6.Pincel):
    desvio_arco_libre = .0045
    desvio_arco_suave = .0035


def tinta_cerca(dibujo, puntos, grosor):
    # Recorte local sin cambiar la cuadrícula del lienzo ni el pincel.
    xy = np.concatenate([puntos, *(d["xy_t"][:, :2] for d in dibujo)])
    origen = np.floor(xy.min(0) - 6).astype(int)
    ancho, alto = np.ceil(xy.max(0) + 7).astype(int) - origen
    im = Image.new("L", (3 * ancho, 3 * alto), 255)
    pintar(ImageDraw.Draw(im), dibujo, desp=-origen, zoom=3, grosor=grosor, colores={"contorno": 38})
    tinta = np.asarray(im.resize((ancho, alto), Image.Resampling.LANCZOS)) < 100
    y, x = np.nonzero(tinta)
    if not len(x):
        return np.full(len(puntos), 1000.)
    return cKDTree(np.column_stack((x, y)) + origen).query(puntos)[0]


def medir_cierre(linea, dibujo):
    s = _arco(linea.P)
    cantidad = int(np.ceil(s[-1] / .25))
    marcas = np.linspace(0, s[-1], cantidad, endpoint=False)
    xy = _en_arco(linea.P, s, marcas)
    dist = tinta_cerca(dibujo, xy, 2.6)
    falta = dist > 2.5
    if falta.all():
        hueco = cantidad
    else:
        rotada = np.roll(falta, -int(np.flatnonzero(~falta)[0]))
        cambios = np.flatnonzero(np.diff(np.r_[False, rotada, False]))
        hueco = int(max(np.diff(cambios.reshape(-1, 2)).ravel(), default=0))
    curva = np.abs(marcas[:, None] - [0., s[len(s) // 2]])
    curva = np.minimum(curva, s[-1] - curva)
    return dict(hueco_px=float(hueco * s[-1] / cantidad),
                punto_peor_px=float(dist.max()), cobertura_pct=float(100 * np.mean(~falta)),
                empalmes_px=[float(dist[cerca].max()) for cerca in (curva < 4.).T])


def preparar_pelota(taller):
    plantillas, _ = pelota.dibujar_plantillas(taller)
    piso, sombra, _ = pelota.preparar_piso(taller)
    return plantillas, piso, sombra


def cuadro_pelota(n, variante, camara, taller, pincel, preparadas):
    vista = pelota.Vista(360 * n / 70 if camara == "orbita" else 0.)
    pieza, radios, giro = pelota.pose(n, variante)
    linea = pelota.silueta(pieza.centro, radios, vista)
    dibujo, info, ancho = pelota.dibujar_contorno(taller, pincel, pieza, linea, pelota.SEMILLA)
    plantillas, piso, sombra = preparadas
    marcas, muestras = pelota.marca_visible(plantillas, pieza.centro, radios, giro, vista)
    im = pelota.render(vista, linea, dibujo, marcas, piso, sombra, pieza)
    fila = examen.medir(n, variante, pieza, radios, giro, vista, linea, dibujo, ancho, info, muestras, im)
    fila["cierre"] = medir_cierre(linea, dibujo)
    return fila, dibujo, im


def medir_puntas(plan, dibujo):
    por_arista = {}
    for linea, d in v6._aristas_visibles(plan, dibujo):
        por_arista.setdefault(id(linea), (linea, []))[1].append(d)
    filas = []
    for linea, trazos in por_arista.values():
        inicio, fin = linea.P
        largo = np.linalg.norm(fin - inicio)
        if largo < 1e-8:
            continue
        eje = (fin - inicio) / largo
        curvas = np.concatenate([cubo.e3.curva(d["xy_t"][:, :2]) for d in trazos])
        s = (curvas - inicio) @ eje
        excesos = np.maximum(0., [-s.min(), s.max() - largo])
        margen = np.linspace(0, min(6., largo / 2), 25)
        puntos = np.vstack((inicio + margen[:, None] * eje, fin - margen[:, None] * eje))
        distancias = tinta_cerca(trazos, puntos, 2.9).reshape(2, -1)
        filas.append(dict(vertices=list(linea.extra["vertices"]), extremos_px=linea.P.tolist(),
                          exceso_px=excesos.tolist(), distancia_tinta_px=distancias[:, 0].tolist(),
                          muestras_punta_sin_tinta=(distancias > 3.).sum(1).tolist()))
    return filas


def cuadro_cubo(n, camara, taller, pincel, preparadas):
    piezas, sello, piso, sombra = preparadas
    figura, angulo = cubo.pose(n)
    azimut = 38. + (360. * n / cubo.FUENTE[-1] if camara == "orbita" else 0.)
    vista, giro = cubo.vista_de(figura, azimut)
    marcas = cubo.td.situar_calcomanias(sello, piezas, vista)
    grupos = cubo.td.lineas_escena(piezas, vista)
    plan, ancho = pincel.planear_escena(taller, grupos, cubo.SEMILLA)
    completo, _ = taller.dibujar(plan, ancho, cubo.SEMILLA + 5000)
    pincel.ajustar_dibujo(completo, plan, ancho)
    dibujo = [d for d in completo if d["tipo"] == "contorno"]
    esquinas = vista.figs[0].mundo(medir_rueda.ESQUINAS)
    im, mascara, silueta = cubo.pintar(vista, giro, dibujo, marcas, piso, sombra, figura.c, esquinas)
    fila = medir_rueda.examinar_cuadro(n, angulo, azimut, figura, vista, giro, marcas[0], mascara,
                                      silueta, grupos, dibujo)
    fila["puntas"] = medir_puntas(plan, completo)
    return fila, dibujo, im, figura, silueta


def resumen_pelota(filas):
    return dict(forma_media_pct=float(np.mean([f["forma_media_pct"] for f in filas])),
                peor_forma_media_pct=max(f["forma_media_pct"] for f in filas),
                peor_forma_p95_pct=max(f["forma_p95_pct"] for f in filas),
                hueco_max_px=max(f["cierre"]["hueco_px"] for f in filas),
                punto_peor_px=max(f["cierre"]["punto_peor_px"] for f in filas),
                empalme_peor_px=max(max(f["cierre"]["empalmes_px"]) for f in filas),
                cobertura_min_pct=min(f["cierre"]["cobertura_pct"] for f in filas),
                muestras=sum(f["muestras"] for f in filas), desacuerdos=sum(f["desacuerdos"] for f in filas),
                trazos=sum(f["trazos"] for f in filas), de_la_mano=sum(f["de_la_mano"] for f in filas))


def resumen_cubo(filas):
    puntas = [p for f in filas for p in f["puntas"]]
    excesos = np.asarray([p["exceso_px"] for p in puntas])
    return dict(puntas=excesos.size, exceso_max_px=float(excesos.max()), exceso_p95_px=float(np.percentile(excesos, 95)),
                exceso_mayor_2_px=int((excesos > 2).sum()),
                muestras_punta_sin_tinta=sum(sum(p["muestras_punta_sin_tinta"]) for p in puntas),
                extremos_sin_tinta=sum(sum(x > 3. for x in p["distancia_tinta_px"]) for p in puntas),
                forma_media_pct=float(np.mean([f["error_medio_forma_pct"] for f in filas])),
                peor_forma_media_pct=max(f["error_medio_forma_pct"] for f in filas),
                muestras=sum(f["muestras"] for f in filas), desacuerdos=sum(f["desacuerdos"] for f in filas))


def calificar(taller, dibujos, referencia):
    normalizados = [taller.cm.normalizar(taller.cm.a_tiempo(d)) for d in dibujos]
    return diagnostico.cm.tn.calificar(normalizados, referencia, "contorno")


def comparar(tipo, variante_arcos):
    taller = pelota.director.Taller()
    cm = diagnostico.cm
    ref = cm.RefOS(diagnostico.contornos(cm.REFERENCIA))
    salida = {}
    base = pelota.director.Pincel()
    candidatos = {"v6": (v6.Pincel, ""), "sin-acotar": (ArcosSinAcotar, "_arcos_sin_acotar"),
                  "primer-ajuste": (ArcosPrimerAjuste, "_arcos_primer_ajuste")}
    clase, sufijo = candidatos[variante_arcos]
    candidato = clase()
    if tipo == "pelota":
        preparadas = preparar_pelota(taller)
        combinaciones = [(c, v) for c in CAMARAS for v in "AB"]
    else:
        preparadas = (*cubo.escena(taller), *cubo.preparar_piso(taller))
        combinaciones = [(c, None) for c in CAMARAS]
    for camara, variante in combinaciones:
        nombre = "_".join(x for x in (camara, variante) if x)
        salida[nombre] = {}
        for marca, pincel in (("v5", base), ("candidato", candidato)):
            if variante:
                registros = [cuadro_pelota(int(n), variante, camara, taller, pincel, preparadas)
                             for n in pelota.FUENTE]
                resumen = resumen_pelota
            else:
                registros = [cuadro_cubo(n, camara, taller, pincel, preparadas) for n in cubo.FUENTE]
                resumen = resumen_cubo
            filas, dibujos = [r[0] for r in registros], [r[1] for r in registros]
            salida[nombre][marca] = dict(resumen=resumen(filas), naturalidad=calificar(taller, dibujos, ref), filas=filas)
            print(nombre, marca, salida[nombre][marca]["naturalidad"]["total"],
                  salida[nombre][marca]["resumen"], flush=True)
        campos = ("muestras", "visibles", "cruces") if variante else (
            "muestras", "muestras_visibles", "pixeles_marca", "pixeles_marca_fuera", "orientacion")
        for a, b in zip(*(v["filas"] for v in salida[nombre].values()), strict=True):
            assert all(a[k] == b[k] for k in campos), (nombre, a["cuadro"])
            assert a["desacuerdos"] == b["desacuerdos"] == 0, (nombre, a["cuadro"])
            if variante:
                assert bool(a["pixeles_marca"]) == bool(b["pixeles_marca"]), (nombre, a["cuadro"])
        guardar(AQUI / f"comparacion_{tipo}{sufijo}.json", salida)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("tipo", choices=["pelota", "cubo"])
    ap.add_argument("--arcos", choices=["v6", "sin-acotar", "primer-ajuste"], default="v6")
    args = ap.parse_args()
    if args.arcos != "v6" and args.tipo != "pelota":
        ap.error("--arcos se aplica a la pelota")
    torch.set_num_threads(3)
    comparar(args.tipo, args.arcos)
