"""Compara la geometría de elipses entintadas con bocetos humanos de OpenSketch."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from unittest.mock import patch

import demostracion
import trazo_tinta_digital as tinta

PROYECTO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROYECTO / "nivel_4_3d/elipse_caja"))
import comun as cm

spec = spec_from_file_location("comparacion_elipses_t40", Path(__file__).resolve().parents[1] / "taza_plato/comparar.py")
metricas = module_from_spec(spec)
spec.loader.exec_module(metricas)


def medir_escena(dibujar, indices):
    humanos, personas, objetos = [], set(), set()
    for boceto in cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True):
        if boceto["vista"] == "presentation":
            for puntos, etiqueta in zip(boceto["trazos"], boceto["etiquetas"], strict=True):
                if etiqueta in (0, 24) and (dato := metricas.medida(puntos[:, :2])) is not None:
                    humanos.append(dato)
                    personas.add(boceto["persona"])
                    objetos.add(boceto["objeto"])

    trazos = {"balon": [], "tapa_tapa": []}
    perfilar = tinta.perfilar

    def pintar(grupos, *args, **kwargs):
        dueños = {id(linea): pieza.nombre for pieza, lineas in grupos if pieza.nombre in trazos
                  for linea in lineas if linea.cerrada}

        def capturar(linea, *args, **kwargs):
            xy, grosor = perfilar(linea, *args, **kwargs)
            nombre = dueños.get(id(linea))
            if nombre and (dato := metricas.medida(xy)) is not None:
                trazos[nombre].append(dato)
            return xy, grosor

        with patch.object(tinta, "perfilar", capturar):
            return tinta.pintar(grupos, *args, **kwargs)

    with patch.object(demostracion, "pintar", pintar):
        for i in indices:
            dibujar(i)

    return dict(humano=metricas.resumen(humanos), personas=sorted(personas), objetos=sorted(objetos),
                entintado={n: metricas.resumen(d) for n, d in trazos.items() if d}, dibujos=indices,
                fuente="https://repo-sam.inria.fr/d3/OpenSketch/",
                alcance="Geometría 2D de elipses antes del recorte final de los píxeles. Sin prueba de movimiento.")
