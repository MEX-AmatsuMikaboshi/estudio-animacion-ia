"""Diagnóstico espacial de las elipses de la escena frente al control humano de OpenSketch."""
import sys
from unittest.mock import patch

import numpy as np


def medida(xy):
    ancho = np.linalg.norm(np.ptp(xy, axis=0))
    if len(xy) < 8 or ancho <= 0:
        return None
    hueco = np.linalg.norm(xy[-1]-xy[0])/ancho
    if hueco > .1:
        return None
    arco = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    marcas = np.linspace(0, arco[-1], 160)
    puntos = (np.column_stack([np.interp(marcas, arco, eje) for eje in xy.T])-xy.mean(0))/ancho
    x, y = puntos.T
    terminos = np.column_stack((x*x, 2*x*y, y*y, x, y))
    a, b, c, d, e = np.linalg.lstsq(terminos, np.ones(len(x)), rcond=None)[0]
    figura = np.array([[a, b], [b, c]])
    autovalores = np.linalg.eigvalsh(figura)
    if autovalores[0] <= 0 or autovalores[0] < .03*autovalores[1]:
        return None
    centro = -.5*np.linalg.solve(figura, [d, e])
    p = puntos - centro
    radios = np.sqrt(np.sum((p @ figura)*p, axis=1)/(1 + centro @ figura @ centro))
    error = float(np.sqrt(np.mean((radios-1)**2)))
    if error > .12:
        return None
    return (100*float(hueco), 100*error)


def resumen(filas):
    v = np.asarray(filas, dtype=float)
    if not len(v):
        raise ValueError("No hubo elipses completas comparables.")
    hueco, error = np.median(v, axis=0)
    return dict(trazos=len(v), hueco_mediano_pct_diagonal=float(hueco),
                error_radial_mediano_pct_radio=float(error))


def comparar(escena, cocina, proyecto, fps):
    sys.path.insert(0, str(proyecto / "nivel_4_3d/elipse_caja"))
    import comun as cm

    humanos, personas, objetos = [], set(), set()
    for b in cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True):
        if b["vista"] != "presentation":
            continue
        for trazo, etiqueta in zip(b["trazos"], b["etiquetas"], strict=True):
            if etiqueta in (0, 24) and (s := medida(trazo[:, :2])) is not None:
                humanos.append(s)
                personas.add(b["persona"])
                objetos.add(b["objeto"])

    mano, grupos = [], {}
    pintar_original = cocina.pintar_tinta

    def capturar(*args, **kwargs):
        imagen, trazos = pintar_original(*args, **kwargs)
        for pieza, linea, xy, _, _ in trazos:
            if (pieza in ("plato_accion", "taza_accion_cuerpo") and linea.cerrada
                    and (s := medida(xy)) is not None):
                mano.append(s)
                grupos[pieza] = grupos.get(pieza, 0) + 1
        return imagen, trazos

    dibujos = [0, 15, 22]
    with patch.object(cocina, "pintar_tinta", capturar):
        for i in dibujos:
            escena.cuadro(escena.recorrido.pose(i/fps))
    return dict(humano=resumen(humanos), mano=resumen(mano), grupos=grupos,
                personas=sorted(personas), objetos=sorted(objetos), dibujos=dibujos,
                fuente="https://repo-sam.inria.fr/d3/OpenSketch/")
