"""Dibuja el antes y después de tres materiales con la misma cámara."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CATALOGO = PROYECTO / "catalogo_objetos"
sys.path[:0] = [str(PROYECTO / "nivel_8_linea_limpia/volumen"), str(CATALOGO)]
from demostracion import Entintador, cocina, guardar, leer, plano_fijo
from materiales import CONSTRUCTORES, peso

CUADRO = (680, 413)
CASOS = [
    ("caja_carton", "Cartón", "Caja vacía y con un libro encima", [590, 485, -795], [0, 126, 0], 44),
    ("canasta_mimbre", "Mimbre", "El tejido alterna de una fila a otra", [465, 380, -665], [0, 99, 0], 43),
    ("bolsa_cuero", "Cuero", "Arrugas anchas y puntadas en el borde", [405, 343, -675], [0, 151, 0], 45),
]


def medir_contacto_carton(p, escala):
    descar, _ = CONSTRUCTORES["caja_carton"](p, escala, carga=False)
    datos = []
    for fraccion in np.linspace(0, 1, 41):
        con_carga = dict(p, descenso_bajo_carga=p["descenso_bajo_carga"]*fraccion)
        piezas, _ = CONSTRUCTORES["caja_carton"](con_carga, escala, carga=True)
        xz_caja = piezas[0].vertices[:, [0, 2]]*escala
        caja_y = piezas[0].vertices[:, 1]*escala
        base_libro = piezas[1].vertices
        bordes_libro = np.vstack([a.vertices for a in piezas[1:]])[:, [0, 2]]*escala
        altura = caja_y.max()
        base_y = base_libro[:, 1].min()*escala
        limites_tapa = xz_caja[np.isclose(caja_y, altura)]
        margen = min(np.min(bordes_libro.min(0)-limites_tapa.min(0)),
                      np.min(limites_tapa.max(0)-bordes_libro.max(0)))
        datos.append((float(base_y-altura), float(margen), float(caja_y.min())))
    error = max(abs(d[0]) for d in datos)
    margen = min(d[1] for d in datos)
    piso = max(abs(d[2]) for d in datos)
    if error > 1e-7 or margen <= 0 or piso > 1e-7:
        raise ValueError("La caja o la carga perdieron el apoyo.")
    return dict(muestras=len(datos), error_contacto_mm=error, margen_libro_mm=margen,
                error_piso_mm=piso, altura_sin_carga_mm=float(descar[0].vertices[:, 1].max()*escala),
                altura_con_carga_mm=altura, descenso_mm=p["descenso_bajo_carga"])


def main():
    cocina.torch.set_num_threads(2)
    mano = Entintador()
    alto_fila = CUADRO[1]+62
    hoja = Image.new("L", (2*CUADRO[0]+60, 96+3*alto_fila), 255)
    dibujo = ImageDraw.Draw(hoja)
    titulo = ImageFont.truetype("arial.ttf", 31)
    texto = ImageFont.truetype("arial.ttf", 22)
    dibujo.text((28, 19), "Cartón, mimbre y cuero", font=titulo, fill=0)
    dibujo.text((28, 62), "Antes", font=texto, fill=48)
    dibujo.text((728, 62), "Con material", font=texto, fill=48)
    resultados = {}
    for i, (clave, material, leyenda, ojo, mira, campo) in enumerate(CASOS):
        guion = leer(CATALOGO/clave/"guion.json")
        escala, p = guion["mm_por_unidad"], guion["parametros"]
        plano = plano_fijo(ojo, mira, campo, CUADRO)
        plano["semilla"] = guion["semilla"]
        tomas, registros = [], []
        for nueva in (False, True):
            extras = {"carga": nueva} if clave == "caja_carton" else {}
            piezas, geometria = CONSTRUCTORES[clave](p, escala, material=nueva, **extras)
            imagen, datos = mano.dibujar(piezas, plano, True, escala=escala, pesos=peso)
            if not datos["comparaciones"] or datos["desacuerdos"]:
                raise ValueError((clave, datos["comparaciones"], datos["desacuerdos"]))
            trazos = [t for t in datos["trazos"] if t["guia"].startswith("material_")]
            if nueva and not trazos:
                raise ValueError(f"No se ve el material de {clave}.")
            registros.append(dict(geometria=geometria, comparaciones=datos["comparaciones"],
                                  desacuerdos=datos["desacuerdos"], trazos_material=len(trazos)))
            tomas.append(imagen.convert("L"))
        pixeles = int((abs(np.asarray(tomas[1], dtype=np.int16)-np.asarray(tomas[0], dtype=np.int16)) > 12).sum())
        if not pixeles:
            raise ValueError(f"Los paneles de {clave} son iguales.")
        y = 98+i*alto_fila
        dibujo.line((28, y, hoja.width-28, y), fill=166)
        dibujo.text((28, y+12), f"{material} · {leyenda}", font=texto, fill=0)
        for j, toma in enumerate(tomas):
            hoja.paste(toma, (28+j*700, y+48))
        resultados[clave] = dict(antes=registros[0], despues=registros[1], pixeles_distintos=pixeles)
        if clave == "caja_carton":
            resultados[clave]["apoyo"] = medir_contacto_carton(p, escala)
        print(clave, resultados[clave], flush=True)
    hoja.save(AQUI/"antes_y_despues.png")
    guardar(AQUI/"medidas.json", resultados)


if __name__ == "__main__":
    main()
