"""Entinta el árbol piloto con y sin surcos de corteza."""
from dataclasses import replace
import json
import os
from pathlib import Path
import sys

os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ["OMP_NUM_THREADS"] = "2"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np
from PIL import Image
import torch

PROYECTO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROYECTO / "escalon_3_organico"))

from entintar_linea_limpia import ALTO, ANCHO, LADO, Dibujante, MARGEN, color, perfiles
from formas_linea_limpia import arbol


class ArbolEnLinea(Dibujante):
    def relleno(self, vista, profundidad, triangulo, regiones):
        y, x = np.nonzero(regiones >= 0)
        borde = perfiles(regiones, profundidad, x, y, self.grupo)
        lado = LADO*color.MUESTRAS
        capa = np.full((lado, lado, 3), 255, dtype=np.uint8)
        capa[y, x] = (255-(207*borde).astype(np.uint8))[:, None]
        return color.reducir(capa, LADO), Image.new("RGB", (ANCHO, ALTO), "white"), {}


def main(salida):
    torch.set_num_threads(2)
    figura = arbol()
    figura.focal = 1840.
    detalle = [d for d in figura.detalles if figura.superficies[d.pieza].familia != "madera"]
    corteza = [replace(d, grosor=1.13 if i % 3 else 1.7) for i, d in enumerate(figura.detalles)
               if figura.superficies[d.pieza].familia == "madera" and (d.pieza <= 6 or i % 3 == 0)]
    registros = []
    for i, d in enumerate((detalle, [*detalle, *corteza])):
        figura.detalles = [replace(k, tinta=(38, 38, 38)) for k in d]
        artista = ArbolEnLinea(figura, True)
        imagen, registro, _ = artista.cuadro(29., 8.)
        recorte = (int(MARGEN[0])+21, 60, int(MARGEN[0])+951, 1030)
        imagen.crop(recorte).save(salida / f"{i}.png")
        registros.append(dict(comparaciones=registro["muestras"], desacuerdos=registro["desacuerdos"],
                               tinta=registro["mano"]))
    (salida / "tinta.json").write_text(json.dumps(registros, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
