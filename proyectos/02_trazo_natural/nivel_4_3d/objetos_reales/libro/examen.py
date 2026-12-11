"""Libro de tapa dura. Reusa las cajas y calcomanías del director y audita su profundidad."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI.parents[4] / "herramientas")]
import mallas
import vuelta as v

td = v.td
ESQUINAS = np.array([[-1,-1,-1], [1,-1,-1], [1,1,-1], [-1,1,-1],
                     [-1,-1,1], [1,-1,1], [1,1,1], [-1,1,1]])
CARAS = ((0,3,2,1), (4,5,6,7), (0,4,7,3), (1,2,6,5), (3,7,6,2), (0,1,5,4))
TRIANGULOS = np.array([(a, b, c) for i, j, k, l in CARAS for a, b, c in [(i, j, k), (i, k, l)]])


class Proyeccion:
    """Adapta la cámara del director a la prueba por caras proyectadas."""

    def __init__(self, vista):
        self.vista = vista

    def a_camara(self, puntos):
        return self.vista.cam.a_camara(puntos)

    def proyectar(self, puntos):
        return self.vista.cam.proyectar(puntos) * self.vista.esc + self.vista.desp


def recortar(vista, iniciales, triangulos, control):
    rayos = mallas.Rayos(triangulos, vista.vista.cam.posicion)
    grupos = []
    muestras = desacuerdos = cortes = 0
    for pieza, lineas in iniciales:
        firmas = []
        for l in lineas:
            if l.tipo != "contorno":
                continue
            largo = np.linalg.norm(l.P[-1] - l.P[0])
            puntos = np.linspace(l.P3[0], l.P3[-1], max(3, int(np.ceil(largo / .75)) + 1))
            pasa = rayos.libres(puntos)
            desacuerdos += int(np.count_nonzero(pasa != control.libres(puntos)))
            cortes += int(np.count_nonzero(pasa[1:] != pasa[:-1]))
            muestras += len(puntos)
            firmas.extend(v.fragmentos(puntos, pasa, vista, l.sub))
        grupos.append((pieza, firmas))
    return grupos, dict(muestras=muestras, desacuerdos=desacuerdos, cortes=cortes)


def medir_marcas(marcas, control, transformacion, guias, lado):
    libres, muestras, cortes, tapados = [], 0, 0, 0
    retorno = []
    suma_error = 0.0
    for marca, guia in zip(marcas, guias, strict=True):
        n = 0
        for t, ideal in zip(marca.trazos, guia["trazos"], strict=True):
            p = marca.cara.puntos(t["curva"])
            xy = transformacion.proyectar(p)
            _, visible = marca.clasificar(xy)
            referencia = control.libres(p)
            tapados += int(np.count_nonzero(visible != referencia))
            muestras += len(p)
            cortes += int(np.count_nonzero(visible[1:] != visible[:-1]))
            n += int(visible.sum())
            retorno.append(xy)
            if visible.any():
                uv = guia["centro"] + np.asarray(ideal) * guia["tam"]
                q = transformacion.proyectar(marca.cara.puntos(uv))
                suma_error += td._dist2d(xy[visible], q[:-1], q[1:]).sum()
        libres.append(n)
    forma = round(float(100 * suma_error / max(1, sum(libres)) / lado), 4)
    return (dict(muestras=muestras, desacuerdos=tapados, cortes=cortes, marcas_visibles=libres,
                 forma_marcas_pct=forma), np.concatenate(retorno))


def pintar(dibujo, origen, marcas, hasta_ms=None):
    imagen, cortados = v.pintar(dibujo, origen, hasta_ms)
    if hasta_ms is not None:
        hasta_ms -= td._tiempo_total(dibujo)
    paleta = ((120, 105, 82), (120, 105, 82), (120, 105, 82), (117, 80, 50), (84, 68, 59))
    for marca, color in zip(marcas, paleta, strict=True):
        mascara, _ = td.pintar_calcomanias([marca], v.LADO, v.SS, 1.6, hasta_ms)
        imagen.paste(color, mask=mascara)
    return imagen, cortados


class Libro:
    def __init__(self, taller):
        self.guion, self.piezas, _ = td.leer_guion(json.loads((AQUI / "guion.json").read_text(encoding="utf-8")))
        self.taller = taller
        self.semilla = self.guion["semilla"]
        self.marcas = td.preparar_calcomanias(self.guion["calcomanias"], taller, self.semilla)

    def imagen(self, giro, altura, prefacio=False):
        vista = td.mirar(self.piezas, dict(self.guion["camara"], vuelta=giro, altura=altura), v.LADO)
        iniciales = td.lineas_escena(self.piezas, vista)
        transformacion = Proyeccion(vista)
        triangulos = np.concatenate([f.mundo(ESQUINAS * np.asarray(f.tam) / 2)[TRIANGULOS] for f in vista.figs])
        control = mallas.CarasProyectadas(triangulos, transformacion)
        grupos, contorno = recortar(transformacion, iniciales, triangulos, control)
        plan, lado = v.planear(self.taller, grupos, self.semilla, .15)
        dibujo, cuenta = self.taller.dibujar(plan, lado, self.semilla + 5000)
        origen = [t.linea for t in plan]
        marcas = td.situar_calcomanias(self.marcas, self.piezas, vista)
        imagen, _ = pintar(dibujo, origen, marcas)
        lineas = [l for _, grupo in grupos for l in grupo]
        tapado, retorno = medir_marcas(marcas, control, transformacion, self.guion["calcomanias"], lado)
        for clave in ("muestras", "desacuerdos", "cortes"):
            tapado[clave] += contorno[clave]
        medidas = td.medir_forma(dibujo, lineas, lado)
        medidas["forma_contorno_pct"] = medidas["forma_media_pct"]
        medidas["forma_media_pct"] = max(medidas["forma_contorno_pct"], tapado["forma_marcas_pct"])
        cuenta["trazos"] += sum(len(m.trazos) for m, n in zip(marcas, tapado["marcas_visibles"]) if n)
        cuenta["por_la_mano"] = cuenta["trazos"] - cuenta["de_un_toque"]
        previa = []
        if prefacio:
            total = td._tiempo_total(dibujo) + max(td._tiempo_total(m.trazos) for m in marcas)
            previa = [pintar(dibujo, origen, marcas, total * j / 30)[0] for j in range(1, 31)]
        return imagen, dict(**cuenta, **medidas, **tapado), previa, (retorno, lado, tapado["marcas_visibles"])


def main():
    import torch

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--solo-hoja", action="store_true")
    args = ap.parse_args()
    torch.set_num_threads(5)
    taller = td.Taller("3d")
    libro = Libro(taller)
    imagenes, filas, nombres = [], [], []
    for altura in v.ALTURAS:
        for giro in range(v.GIRO_INICIAL, v.GIRO_INICIAL + 360, 45):
            im, datos, _, _ = libro.imagen(giro, altura)
            imagenes.append(im)
            filas.append(dict(vuelta=giro, altura=altura, **datos))
            nombres.append(f"Giro {giro}°  ·  Altura {altura}°")
    v.hoja(AQUI / "hoja_vistas.png", imagenes, nombres, 8, 236)
    v.guardar(AQUI / "vistas.json", filas)
    print(json.dumps(v.resumen(filas), ensure_ascii=False), flush=True)
    if args.solo_hoja:
        return
    imagenes, giros, nombres, inicio, retornos = [], [], [], {}, {}
    for i, (fase, giro, altura) in enumerate(v.camino()):
        im, datos, prefacio, regreso = libro.imagen(giro, altura, prefacio=i == 0)
        if prefacio:
            intro = prefacio
        if fase in ("vuelta a la altura", "vuelta desde arriba") and altura not in inicio:
            inicio[altura] = regreso
        if fase.startswith("regreso"):
            antes, lado, vis = inicio[altura]
            despues, _, vis2 = regreso
            assert vis == vis2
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
                   mano=taller.mano)
    v.guardar(AQUI / "vuelta.json", dict(resumen=resumen, cuadros=giros))
    print(json.dumps(resumen, ensure_ascii=False), flush=True)
    assert all(f["forma_media_pct"] <= 2 and f["desacuerdos"] == 0 for f in filas + giros)
    assert all(x <= 1 for x in retornos.values())
    assert all(any(f["marcas_visibles"][i] == 0 for f in filas) for i in range(len(libro.marcas)))
    assert all(any(f["marcas_visibles"][i] > 0 for f in filas) for i in range(len(libro.marcas)))


if __name__ == "__main__":
    main()
