"""Mide la visibilidad, las guías y la tinta en cinco cuadros del cubo v4."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
import torch

AQUI = Path(__file__).resolve().parent
NIVEL = AQUI.parent
sys.path.insert(0, str(AQUI.parents[3] / "herramientas"))
import trazo_director_v4 as v4

CUADROS = (20, 17, 46, 28, 6)
PASO = .1  # píxeles del cuadro original
RADIO = 2.
OSCURO = 150


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def escribir(ruta, datos):
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def ocultacion(vista, figura, linea, xy):
    """Compara la profundidad de la arista con el primer plano del cubo que cruza el rayo."""
    cam = vista.cam
    uv = (xy - vista.desp) / (vista.esc * cam.focal)
    direccion = np.column_stack((uv[:, 0], -uv[:, 1], np.ones(len(uv)))) @ cam.R @ figura.R
    origen = (cam.posicion - figura.c) @ figura.R
    mitad = np.asarray(figura.tam) / 2
    primero = np.full(len(xy), np.inf)
    for eje, limite in enumerate(mitad):
        for plano in (-limite, limite):
            d = direccion[:, eje]
            t = np.divide(plano - origen[eje], d, out=np.full(len(d), np.inf), where=abs(d) > 1e-12)
            finitos = np.isfinite(t) & (t > 0)
            punto = origen + t[finitos, None] * direccion[finitos]
            dentro = (abs(punto) <= mitad + 1e-9).all(axis=1)
            primero[finitos] = np.minimum(primero[finitos], np.where(dentro, t[finitos], np.inf))
    assert np.isfinite(primero).all()
    # En perspectiva se interpola la inversa de la profundidad sobre la arista proyectada.
    z = cam.a_camara(linea.P3)[:, 2]
    u = np.linalg.norm(xy - linea.P[0], axis=1) / np.linalg.norm(linea.P[1] - linea.P[0])
    z_arista = 1 / ((1 - u) / z[0] + u / z[1])
    return primero < z_arista - 1e-8


def huecos(mascara, limites, inicio, eje):
    cambios = np.flatnonzero(np.diff(np.r_[False, mascara, False]))
    return [
        dict(desde_px=round(float(limites[a]), 2), hasta_px=round(float(limites[b]), 2),
             largo_px=round(float(limites[b] - limites[a]), 2),
             xy_inicio=np.round(inicio + limites[a] * eje, 2).tolist(),
             xy_fin=np.round(inicio + limites[b] * eje, 2).tolist(),
             ubicacion="inicio" if a == 0 else "final" if b == len(mascara) else "interior")
        for a, b in cambios.reshape(-1, 2)
    ]


def intervalos(trazos, inicio, eje):
    proyecciones = [(t[:, :2] - inicio) @ eje for t in trazos if len(t) >= 2]
    return [(float(p.min()), float(p.max())) for p in proyecciones]


def cubierto(marcas, tramos):
    dentro = np.zeros(len(marcas), bool)
    for a, b in tramos:
        dentro |= (marcas >= a) & (marcas <= b)
    return dentro


def agrupar(resultado):
    trazos = {}
    for t, d in zip(resultado["plan"], resultado["dibujo"], strict=True):
        trazos.setdefault(id(t.linea), []).append((t, d))
    return trazos


def medir(resultado, exam):
    vista = resultado["vista"]
    imagen = v4.pintar(resultado, ss=exam.SS, grosor=exam.GROSOR, color_calcomania=exam.TINTA_MARCA)
    grupos = agrupar(resultado)
    filas, muestras = [], 0
    for linea in (l for _, ls in resultado["grupos"] for l in ls if l.sub == "arista"):
        inicio, fin = linea.P
        largo = np.linalg.norm(fin - inicio)
        eje = (fin - inicio) / largo
        limites = np.linspace(0, largo, int(np.ceil(largo / PASO)) + 1)
        marcas = (limites[:-1] + limites[1:]) / 2
        xy = inicio + marcas[:, None] * eje
        oculta = ocultacion(vista, vista.figs[0], linea, xy)
        muestras += len(oculta)
        assert (oculta == (linea.tipo == "oculta")).all(), linea.extra
        pares = grupos.get(id(linea), [])
        guias = intervalos([t.guia for t, _ in pares], inicio, eje)
        centros = intervalos([v4.td.e3.curva(d["xy_t"][:, :2], sub=4) for _, d in pares], inicio, eje)
        aislada = v4.pintar(dict(resultado, dibujo=[d for _, d in pares], marcas=[]),
                           ss=exam.SS, grosor=exam.GROSOR)
        y, x = np.where(np.asarray(aislada).mean(2) < OSCURO)
        dist = cKDTree(np.column_stack((x, y))).query(xy)[0] if len(x) else np.full(len(xy), np.inf)
        falta_guia = ~oculta & ~cubierto(marcas, guias)
        falta_centro = ~oculta & ~cubierto(marcas, centros)
        filas.append(dict(vertices=linea.extra["vertices"], largo_px=round(float(largo), 2),
                          inicio=np.round(inicio, 2).tolist(), fin=np.round(fin, 2).tolist(),
                          ocultacion=huecos(oculta, limites, inicio, eje),
                          sin_guia=huecos(falta_guia, limites, inicio, eje),
                          sin_centro=huecos(falta_centro, limites, inicio, eje),
                          sin_tinta=huecos(~oculta & (dist > RADIO), limites, inicio, eje),
                          sin_tinta_radio_3=huecos(~oculta & (dist > 3.), limites, inicio, eje)))
    return imagen, filas, muestras


def firme_normalizado(resultado):
    salida, tiempo = [], 0.
    for d in resultado["dibujo"]:
        if d["tipo"] != "contorno":
            continue
        puntos = d["xy_t"].copy()
        puntos[:, :2] /= resultado["ancho"]
        puntos[:, 2] += tiempo + d["pausa_ms"]
        tiempo = float(puntos[-1, 2])
        salida.append(puntos)
    return salida


def fuente(tam):
    return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", tam)


def hoja(ruta, imagenes, nombres):
    tam, ancho, alto, margen = 360, 372, 400, 6
    panel = Image.new("RGB", (ancho * len(CUADROS), alto * len(imagenes)), (235, 238, 242))
    dr = ImageDraw.Draw(panel)
    for f, (fila, nombre) in enumerate(zip(imagenes, nombres, strict=True)):
        for c, (numero, im) in enumerate(zip(CUADROS, fila, strict=True)):
            x, y = c * ancho + margen, f * alto
            dr.text((x + 8, y + 6), f"Cuadro {numero} · {nombre}", font=fuente(18), fill=(26, 35, 44))
            panel.paste(im.resize((tam, tam), Image.Resampling.LANCZOS), (x, y + 31))
    panel.save(ruta)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", action="store_true", help="mide solo la versión v4")
    args = ap.parse_args()
    torch.set_num_threads(1)
    exam = cargar("examen_cubo", NIVEL / "lo_que_no_se_ve" / "examen.py")
    datos = leer(NIVEL / "version_noche_1dic" / "cubo_subiendo" / "mediciones.json")
    guion = leer(NIVEL / "lo_que_no_se_ve" / "cubo.json")
    taller = v4.Taller()
    versiones = [("v4", v4.Pincel())]
    if not args.base:
        from trazo_aristas_cubo import PincelAristas
        versiones.append(("prueba", PincelAristas()))
    resultado = dict(cuadros=[], umbral_oscuro=OSCURO, radio_px=RADIO, paso_max_px=PASO)
    imagenes = [[] for _ in versiones]
    movimiento = {nombre: [] for nombre, _ in versiones}
    for numero in CUADROS:
        previo = datos["cuadros"][numero - 1]
        assert previo["cuadro"] == numero
        fila = dict(cuadro=numero, camara=previo["camara"])
        for imgs, (nombre, pincel) in zip(imagenes, versiones, strict=True):
            r = v4.dibujar_guion(guion, 480, previo["camara"], taller, pincel)
            im, aristas, muestras = medir(r, exam)
            lista = [l for _, ls in r["grupos"] for l in ls]
            forma = v4.td.medir_forma(r["dibujo"], lista, r["ancho"])
            ref = exam.referencia(r["vista"])
            marca, = r["marcas"]
            estado, _ = exam.examinar(marca, ref)
            tinta = exam.comprobar_tinta(r["marcas"], ref)
            assert estado["estado"] == previo["v4"]["estado"] and tinta == previo["v4"]["tinta"]
            assert sum(t["desacuerdos"] for t in estado["trazos"]) == 0
            if nombre == "v4":
                base = r
                for clave in ("trazos", "por_la_mano", "de_un_toque"):
                    assert r["info"][clave] == previo["v4"][clave], (numero, clave)
                assert forma["forma_media_pct"] == previo["v4"]["forma_media_pct"]
            else:
                originales = [l for _, ls in base["grupos"] for l in ls]
                for antes, despues in zip(originales, lista, strict=True):
                    assert (antes.tipo, antes.sub) == (despues.tipo, despues.sub)
                    np.testing.assert_array_equal(antes.P, despues.P)
                for a, b in zip(base["dibujo"], r["dibujo"], strict=True):
                    assert (a["tipo"], a["sub"]) == (b["tipo"], b["sub"])
                    assert a["pausa_ms"] == b["pausa_ms"]
                    np.testing.assert_array_equal(a["xy_t"][:, 2], b["xy_t"][:, 2])
                    if a["tipo"] != "contorno":
                        np.testing.assert_array_equal(a["xy_t"], b["xy_t"])
                assert [a["ocultacion"] for a in aristas] == [a["ocultacion"] for a in fila["v4"]["aristas"]]
            fila[nombre] = dict(aristas=aristas, muestras_visibilidad=muestras,
                                forma=forma, mano=r["info"]["por_la_mano"], motor=r["info"]["de_un_toque"],
                                calcomania=estado["estado"])
            imgs.append(im)
            movimiento[nombre].append(firme_normalizado(r))
        resultado["cuadros"].append(fila)
        print(f"Cuadro {numero}: {muestras} muestras por variante", flush=True)
    cm = taller.cm
    control = cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True)
    referencia = cm.RefOS([[p for p, e in zip(b["trazos"], b["etiquetas"], strict=True)
                           if e in cm.GRUPO_CONTORNO] for b in control])
    resultado["naturalidad"] = {nombre: cm.tn.calificar(trazos, referencia)
                               for nombre, trazos in movimiento.items()}
    escribir(AQUI / "mediciones.json", resultado)
    hoja(AQUI / "aristas_cubo.png", imagenes, ["V4 actual", "Puntas ajustadas"][:len(versiones)])


if __name__ == "__main__":
    main()
