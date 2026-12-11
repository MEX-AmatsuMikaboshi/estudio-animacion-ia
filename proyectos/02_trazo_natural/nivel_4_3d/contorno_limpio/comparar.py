"""Compara el contorno de T22 con la opción de tinta limpia, y exporta las vueltas en CPU."""
import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np
import torch
from PIL import Image
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parent / "objetos_reales"
sys.path[:0] = [str(AQUI), str(BASE), str(AQUI.parents[3] / "herramientas")]
import vuelta as v
from trazo_director_contorno import ContornoLimpio
from medir_repasos import muestrear

td = v.td
NOMBRES = {"taza": "Taza", "balon": "Balón", "libro": "Libro"}


def cargar(nombre):
    spec = importlib.util.spec_from_file_location("t22_" + nombre, BASE / nombre / "examen.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tinta(dibujo, origen, grupos):
    imagen, _ = v.pintar(dibujo, origen)
    oscuro = np.asarray(imagen)[:, :, 0] < 140
    lineas = [l for _, ls in grupos for l in ls if l.tipo == "contorno"]
    centros, tangentes, ids = [], [], []
    for i, l in enumerate(lineas):
        p, t, _ = muestrear(l.P, .5)
        centros.append(p)
        tangentes.append(t)
        ids.append(np.full(len(p), i))
    centros, tangentes, ids = map(np.concatenate, (centros, tangentes, ids))
    x, y = np.rint(centros).astype(int).T
    mascara = np.zeros_like(oscuro)
    mascara[y, x] = True
    lejos = int(np.count_nonzero(oscuro & (distance_transform_edt(~mascara) > 2)))

    # El cálculo de dobles ignora cortes que también pasan junto a otra arista prevista.
    normal = tangentes[:, [1, 0]] * [-1, 1]
    offsets = np.arange(-6., 6.01, .25)
    cortes = centros[:, None, :] + offsets[None, :, None] * normal[:, None, :]
    canal = np.asarray(imagen)[:, :, 0].astype(float)
    valores = map_coordinates(canal, [cortes[..., 1], cortes[..., 0]], order=1, cval=255)
    bandas = valores < 140
    segunda = np.zeros(len(centros), bool)
    for i in range(len(lineas)):
        propias = ids == i
        otros = centros[~propias]
        if len(otros):
            ds, _ = cKDTree(otros).query(cortes[propias][:, 4:-4].reshape(-1, 2))
            segunda[propias] = (ds.reshape(np.count_nonzero(propias), -1) < 1.25).any(1)
    # Un hueco de al menos .75 px separa dos bandas de al menos .5 px.
    empieza = bandas[:, :-1] & bandas[:, 1:]
    hueco = ~bandas[:, :-2] & ~bandas[:, 1:-1] & ~bandas[:, 2:]
    anterior = np.maximum.accumulate(empieza, axis=1)
    posterior = np.maximum.accumulate(empieza[:, ::-1], axis=1)[:, ::-1]
    dobles = (hueco[:, 2:-2] & anterior[:, :-5] & posterior[:, 5:]).any(1)
    en_guia = bandas[:, np.abs(offsets) <= 3].any(1)
    return dict(oscuros=int(oscuro.sum()), lejos=lejos, cortes=len(centros),
                cortes_aislados=int((~segunda).sum()), dobles_aislados=int((dobles & ~segunda).sum()),
                dobles_todos=int(dobles.sum()), sin_tinta=int((~en_guia).sum()))


def normalizar(dibujo, lado):
    # Tiempo absoluto para medir pausas, posición normalizada por el mismo tamaño de guía.
    trazos, instante = [], 0.
    for d in dibujo:
        xy_t = d["xy_t"].astype(float, copy=True)
        xy_t[:, :2] /= lado
        xy_t[:, 2] += instante + d["pausa_ms"]
        instante = xy_t[-1, 2]
        trazos.append(xy_t)
    return trazos


def dibujar_taza(mod, piezas, taller, giro, altura, prefacio):
    grupos, datos = mod.preparar(piezas, giro, altura)
    im, med, dibujo, origen = mod.dibujar(taller, grupos, .15)
    intro = []
    if prefacio:
        total = td._tiempo_total(dibujo)
        intro = [v.pintar(dibujo, origen, total * j / 30)[0] for j in range(1, 31)]
    return im, dict(**datos, **med), intro, grupos


def preparar(nombre, taller):
    mod = cargar(nombre)
    if nombre == "taza":
        piezas = mod.g.geometria()

        def escena(giro, altura, prefacio=False):
            return dibujar_taza(mod, piezas, taller, giro, altura, prefacio)

        return mod, escena, mod.ALTURA_VUELTA_ALTA
    if nombre == "balon":
        with patch.object(v, "guardar"):
            objeto = mod.Balon(taller)
    else:
        objeto = mod.Libro(taller)
    return mod, objeto.imagen, v.ALTURAS[-1]


def fotograma(escena, taller, ajuste, giro, altura, prefacio=False, medir=False):
    original = v.planear
    dibujar = taller.dibujar
    captura = {}

    def planear(taller, grupos, semilla, prob):
        if ajuste is None:
            plan, lado = original(taller, grupos, semilla, prob)
        else:
            plan, lado = ajuste.planear_escena(taller, grupos, semilla)
        captura.update(plan=plan, lado=lado, grupos=grupos)
        return plan, lado

    def con_repasos(plan, lado, semilla):
        dibujo, datos = dibujar(plan, lado, semilla)
        if ajuste is not None:
            ajuste.ajustar_dibujo(dibujo, plan, lado)
        captura["dibujo"] = dibujo
        return dibujo, datos

    with patch.object(v, "planear", planear), patch.object(taller, "dibujar", con_repasos):
        im, datos, intro, regreso = escena(giro, altura, prefacio)
    assert datos["desacuerdos"] == 0 and datos["forma_media_pct"] <= 2, (giro, altura, datos)
    if not medir:
        return im, datos, intro, regreso
    plan, dibujo, lado = (captura[k] for k in ("plan", "dibujo", "lado"))
    contorno = [d for d in dibujo if d["tipo"] == "contorno"]
    origen = [t.linea for t in plan if t.tipo == "contorno"]
    m = tinta(contorno, origen, captura["grupos"])
    if ajuste is None:
        # En v2 solo el repaso conserva la velocidad exacta del trazo anterior de la misma línea.
        repasos = sum(b.tipo == "contorno" and b.linea is a.linea and b.velocidad_px_s == a.velocidad_px_s
                      for a, b in zip(plan, plan[1:]))
    else:
        repasos = sum(d["repaso"] for d in contorno)
    m.update(forma_pct=datos["forma_media_pct"], trazos=len(contorno),
             de_la_mano=sum(d["por_la_mano"] for d in contorno),
             repasos=repasos)
    return im, m, normalizar(contorno, lado)


def totales(filas):
    claves = ("oscuros", "lejos", "cortes", "cortes_aislados", "dobles_aislados", "dobles_todos",
              "sin_tinta", "trazos", "de_la_mano", "repasos")
    r = {k: sum(f[k] for f in filas) for k in claves}
    r.update(dobles_pct=100 * r["dobles_aislados"] / r["cortes_aislados"],
             sin_tinta_pct=100 * r["sin_tinta"] / r["cortes"],
             peor_forma_pct=max(f["forma_pct"] for f in filas))
    return r


def comparar(taller, ajuste, escenas):
    cm = taller.cm
    bocetos = cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True)
    ref = cm.RefOS([[p for p, e in zip(b["trazos"], b["etiquetas"]) if e in cm.GRUPO_CONTORNO]
                   for b in bocetos])
    imagenes, titulos, comparacion, completos = [], [], {}, [[], []]
    for nombre, (_, escena, altura_alta) in escenas.items():
        resultados, naturales = [[], []], [[], []]
        for altura in (*v.ALTURAS[:2], altura_alta):
            for giro in range(v.GIRO_INICIAL, v.GIRO_INICIAL + 360, 45):
                for i, perfil in enumerate((None, ajuste)):
                    im, fila, trazos = fotograma(escena, taller, perfil, giro, altura, medir=True)
                    resultados[i].append(dict(giro=giro, altura=altura, **fila))
                    naturales[i].append(trazos)
                    if (giro, altura) in ((24, 0), (69, altura_alta)):
                        imagenes.append(im)
                        titulos.append(f"{NOMBRES[nombre]} · {'T22' if i == 0 else 'T23'} · {giro}° / {altura}°")
        controles = []
        for i, filas in enumerate(resultados):
            completos[i].extend(naturales[i])
            nota = cm.tn.calificar(naturales[i], ref)
            controles.append(dict(totales=totales(filas), naturalidad=nota, vistas=filas))
        comparacion[nombre] = dict(zip(("antes", "despues"), controles))
        print(nombre, [(c["totales"], c["naturalidad"]["total"]) for c in controles], flush=True)
    globales = {}
    for i, variante in enumerate(("antes", "despues")):
        filas = [f for obj in comparacion.values() for f in obj[variante]["vistas"]]
        globales[variante] = dict(totales=totales(filas), naturalidad=cm.tn.calificar(completos[i], ref))
    archivo = "comparacion_sin_tope.json" if ajuste.limite is None else "comparacion.json"
    if ajuste.limite is not None:
        v.hoja(AQUI / "antes_y_despues.png", imagenes, titulos, 4, 355)
    v.guardar(AQUI / archivo, dict(limite_repasos=ajuste.limite, objetos=comparacion, globales=globales))
    print("total", [(c["totales"], c["naturalidad"]["total"]) for c in globales.values()], flush=True)


def exportar(nombre, taller, ajuste, escena, mod, altura_alta):
    carpeta = AQUI / nombre
    carpeta.mkdir(exist_ok=True)
    imagenes, filas, titulos, retornos, inicio = [], [], [], {}, {}
    for i, (fase, giro, altura) in enumerate(v.camino(altura_alta)):
        im, m, intro, regreso = fotograma(escena, taller, ajuste, giro, altura, prefacio=i == 0)
        if i == 0:
            prefacio = intro
        if fase in ("vuelta a la altura", "vuelta desde arriba") and altura not in inicio:
            inicio[altura] = regreso
        if fase.startswith("regreso"):
            if nombre == "taza":
                error = mod.regreso(inicio[altura], regreso)
            else:
                p, lado, vis = inicio[altura]
                q, _, vis2 = regreso
                assert np.array_equal(vis, vis2)
                error = float(100 * np.linalg.norm(p - q, axis=1).max() / lado)
            assert error <= 1.
            retornos[fase] = error
        imagenes.append(im)
        filas.append(dict(cuadro=i, fase=fase, vuelta=giro, altura=altura, **m))
        titulos.append(f"Giro {giro % 360:.0f}°  ·  Altura {altura:.0f}°")
        if i % 48 == 0:
            print(f"{nombre} cuadro {i}", flush=True)
    indices = (0, 17, 35, 54, 72, 84, 97, 114, 133, 151, 169, 189)
    v.hoja(carpeta / "tira.png", [imagenes[i] for i in indices], [titulos[i] for i in indices], 4, 245)
    formatos = v.exportar(carpeta, prefacio + imagenes + [imagenes[-1]] * 12)
    resumen = dict(vistas=v.resumen(filas), formatos=formatos, retorno_pct=retornos)
    v.guardar(carpeta / "vuelta.json", dict(resumen=resumen, cuadros=filas))
    print(nombre, json.dumps(resumen, ensure_ascii=False), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--videos", action="store_true")
    ap.add_argument("--sin-tope", action="store_true", help="Mide la alternativa sin límite de frecuencia")
    ap.add_argument("--objeto", choices=NOMBRES, help="Regenera un solo video")
    args = ap.parse_args()
    if args.videos and args.sin_tope:
        ap.error("--sin-tope se usa solo para la comparación")
    if args.objeto and not args.videos:
        ap.error("--objeto se usa con --videos")
    torch.set_num_threads(5)
    taller = td.Taller("3d")
    ajuste = ContornoLimpio(limite=None) if args.sin_tope else ContornoLimpio()
    nombres = [args.objeto] if args.objeto else list(NOMBRES)
    escenas = {nombre: preparar(nombre, taller) for nombre in nombres}
    if not args.videos:
        comparar(taller, ajuste, escenas)
    else:
        for nombre, (mod, escena, altura) in escenas.items():
            exportar(nombre, taller, ajuste, escena, mod, altura)


if __name__ == "__main__":
    main()
