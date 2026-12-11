"""Tercera caja de metal, con una pestaña doblada en volumen y tornillos."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
MATERIALES = AQUI.parent / "nivel_11_materiales"
sys.path.insert(0, str(MATERIALES))

from cama import ESCALA, Entintador, Superficie, bloque, cocina, curva, guardar, plano_fijo
from geometria_volumen import malla_con_guia
from muestrario import trazo, peso_material
from trazo_tinta_digital import Peso


def pliegue():
    arco = np.linspace(0, np.pi/2, 10)
    perfiles = []
    for radio in (10., 7.3):
        perfiles.append(np.vstack(([192+radio, 130], np.column_stack((192+radio*np.cos(arco),
                                                                     -124-radio*np.sin(arco))),
                                   [160, -124-radio])))
    vertices = np.array([[x, y, z] for p in perfiles for x in (-159, 159) for y, z in p])/ESCALA
    n = len(perfiles[0])
    caras = []

    def cuadrado(a, b, c, d):
        caras.extend(((a, b, c), (a, c, d)))

    for i in range(n-1):
        j = i+1
        cuadrado(i, j, n+j, n+i)
        cuadrado(2*n+i, 3*n+i, 3*n+j, 2*n+j)
        cuadrado(i, 2*n+i, 2*n+j, j)
        cuadrado(n+i, n+j, 3*n+j, 3*n+i)
    cuadrado(0, n, 3*n, 2*n)
    cuadrado(n-1, 3*n-1, 4*n-1, 2*n-1)
    tapa = malla_con_guia("metal_pestana", vertices, np.array(caras))
    borde = tapa.guias
    guias = [trazo("junta_doblez", [(-155, 199.6, -130.5), (155, 199.6, -130.5)])]
    for i, (x, z, b) in enumerate(((-128, -94, 69), (-115, -82, 78), (-83, -61, 94))):
        guias.append(trazo(f"reflejo_tapa_{i}", [(x, 202.2, z), (b, 202.2, z+128)]))
    tapa.guias = lambda vista: [*borde(vista), *guias]
    return tapa


def tornillo(i, x, y, z):
    t = np.linspace(0, 2*np.pi, 28, endpoint=False)
    aros = [np.column_stack((x+r*np.cos(t), y+r*np.sin(t), np.full(len(t), z-d)))/ESCALA
            for r, d in ((0, 0), (7.0, 0), (6.7, 1.5), (5.8, 3.2), (0, 3.2))]
    ranuras = []
    for j, a in enumerate((.4+.53*i, .4+.53*i+np.pi/2)):
        d = np.array([np.cos(a), np.sin(a), 0.])*3.9
        centro = np.array([x, y, z-3.29])
        ranuras.append(curva(np.array([centro-d, centro+d])/ESCALA, f"junta_ranura_{i}_{j}", False, "arista"))
    return Superficie(f"metal_tornillo_{i}", aros, ranuras)


def piezas():
    perfiles = [(-142, 42, -45, 115), (-129, 43, -32, 116), (-104, 45, -7, 118),
                (19, 49, 105, 114), (36, 49, 122, 114)]
    trazos = [trazo(f"reflejo_frente_{i}", [(x, y, -129.2), (u, v, -129.2)])
              for i, (x, y, u, v) in enumerate(perfiles)]
    trazos += [trazo(f"reflejo_costado_{i}", [(160.2, 32, z), (160.2, 133, z+128)])
               for i, z in enumerate((-86, -72, -48))]
    caja = bloque("metal", [0, 98.5, .5], [320, 197, 259], 3.4, ESCALA, trazos)
    fijaciones = [tornillo(i, x, y, z) for i, (x, y, z) in enumerate(((-121, 176, -134), (121, 176, -134),
                                                                    (-121, 22, -129), (121, 22, -129)))]
    return [caja, pliegue(), *fijaciones]


def pesos(nombre, linea, tamaño):
    guia = linea.extra["nombre"]
    if guia.startswith("reflejo"):
        return Peso(1.22 if guia.endswith("0") else .83, True, .17)
    if nombre.startswith("metal_tornillo"):
        return Peso(1.4, True, .12)
    return peso_material(nombre, linea, tamaño)


def main():
    salida = AQUI / "metal"
    salida.mkdir(exist_ok=True)
    cocina.torch.set_num_threads(2)
    vista = plano_fijo([481, 403, -619], [0, 95, 0], 38, (540, 458))
    foto, datos = Entintador().dibujar(piezas(), vista, True, pesos=pesos)
    if datos["desacuerdos"]:
        raise ValueError(datos["desacuerdos"])
    foto.thumbnail((480, 407), Image.Resampling.LANCZOS)
    recorte = Image.new("RGB", (480, 404), "white")
    recorte.paste(foto, (0, -10))
    recorte.save(salida / "caja_sin_rotulo.png")
    hoja = Image.new("RGB", (960, 449), "white")
    ruta = MATERIALES / "lugares/a_ciegas/muestra_r2.png"
    with Image.open(ruta) as antes:
        hoja.paste(antes, (0, 45))
    hoja.paste(recorte, (480, 45))
    texto = ImageDraw.Draw(hoja)
    letra = ImageFont.truetype("arial.ttf", 24)
    texto.text((20, 10), "Pestaña dibujada · T46", font=letra, fill="black")
    texto.text((500, 10), "Pestaña doblada y tornillos · T47", font=letra, fill="black")
    hoja.save(salida / "antes_y_despues.png")
    guardar(salida / "tinta.json", datos)


if __name__ == "__main__":
    main()
