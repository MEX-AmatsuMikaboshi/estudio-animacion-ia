"""Compara la tinta de tres escenas con dibujos de presentación de OpenSketch."""
import argparse
from functools import partial
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CATALOGO = PROYECTO / "catalogo_objetos"
DATOS = PROYECTO / "datos/opensketch"
sys.path.insert(0, str(PROYECTO / "nivel_8_linea_limpia/volumen"))
from demostracion import Entintador, ESCALA, cocina, guardar, leer, plano_fijo, peso
from construir_cocina import Cocina
from geometria_volumen import taza_redonda, caja_redonda
from trazo_tinta_digital_v2 import pintar

sys.path.insert(0, str(AQUI))
from medir import conservar_detalle, medir, resumen, segmentos
from medir_opensketch import trazos_de

OBJETOS = ("house", "mouse", "shampoo_bottle", "tubes", "waffle_iron")
DESCRIPTIVAS = {0, 1, 2, 5, 11, 20, 21, 24}
DETALLES = {2, 5, 11, 20, 21}
CUADRO = (1120, 672)
# Extremos del tubo inferior o del eje que va del borde frontal hacia la bisagra.
EJES = {
    "Professional1/tubes": ([206, 403], [452, 324]),
    "Professional2/tubes": ([558, 536], [217, 383]),
    "Professional3/tubes": ([303, 603], [668, 426]),
    "Professional4/tubes": ([346, 851], [762, 726]),
    "Professional6/tubes": ([194, 713], [597, 521]),
    "Professional4/waffle_iron": ([636, 1186], [1014, 781]),
    "Professional5/waffle_iron": ([405, 837], [782, 580]),
    "Professional6/waffle_iron": ([420, 805], [580, 440]),
}
FUENTE = "https://repo-sam.inria.fr/d3/OpenSketch/Data/sketches/all_sketches_grouped_object.html"


def referencias():
    origen = DATOS/"sketches_json_first_viewpoint"
    etiquetas = DATOS/"sketches_labeling_first_viewpoint"
    dibujos = {}
    for i in range(1, 7):
        persona = f"Professional{i}"
        for objeto in OBJETOS:
            identificador = f"{persona}/{objeto}"
            prefijo = origen/identificador
            archivo = prefijo/"view1_presentation.json"
            png = prefijo/"view1_presentation_opaque.png"
            etiquetas_archivo = etiquetas/identificador/"strokes_lines_types_view1_presentation.json"
            if not (archivo.is_file() and png.is_file() and etiquetas_archivo.is_file()):
                continue
            entradas, datos = trazos_de(archivo, etiquetas_archivo)
            if not entradas:
                raise ValueError(f"Sin trazos concordantes en {archivo}")
            trazos, otros = preparar(entradas, identificador)
            with Image.open(png) as imagen:
                esperado = (datos["canvas"]["width"], datos["canvas"]["height"])
                if imagen.size != esperado:
                    raise ValueError(f"El lienzo y PNG de {identificador} tienen tamaños distintos.")
                bandas = (.30, .70) if identificador in EJES else None
                medidas, _, _ = medir(imagen, trazos, otros, umbrales=bandas)
            conservacion = None
            if bandas is not None:
                concepto = prefijo/"view1_concept.json"
                tipos_concepto = etiquetas/identificador/"strokes_lines_types_view1_concept.json"
                entradas_concepto, datos_concepto = trazos_de(concepto, tipos_concepto)
                if not entradas_concepto or datos_concepto["canvas"] != datos["canvas"]:
                    raise ValueError(f"El concepto y la presentación de {identificador} no se pueden alinear.")
                base, _ = preparar(entradas_concepto, identificador)
                conservacion = conservar_detalle(base, trazos, bandas)
            dibujos[identificador] = dict(medidas, autor=persona, objeto=objeto, origen=FUENTE,
                                         licencia="CC0", eje_profundidad=EJES.get(identificador),
                                         concepto_a_presentacion=conservacion,
                                         referencia=archivo.relative_to(PROYECTO).as_posix(),
                                         imagen=png.relative_to(PROYECTO).as_posix())
    if len({d["autor"] for d in dibujos.values()}) != 6:
        raise ValueError("La comparación requiere los seis diseñadores profesionales.")
    return dict(medidas=dibujos, ajuste=resumen(d for d in dibujos.values() if d["autor"][-1] in "123"),
                contraste=resumen(d for d in dibujos.values() if d["autor"][-1] in "456"),
                total=resumen(dibujos.values()))


def preparar(entradas, identificador):
    trazos, otros = [], []
    for tipo, muestras in entradas:
        xy = muestras[:, :2]
        if not np.isfinite(xy).all():
            continue
        if tipo not in DESCRIPTIVAS:
            otros.append(xy)
            continue
        z = np.zeros(len(xy))
        if identificador in EJES:
            cerca, lejos = np.asarray(EJES[identificador])
            eje = lejos-cerca
            z = (xy-cerca)@eje/(eje@eje)
        trazos.append((xy, tipo in DETALLES, z))
    return trazos, otros


def casos():
    sala_path = PROYECTO/"nivel_9_fondos/sala/escena.py"
    spec = spec_from_file_location("sala_t70", sala_path)
    sala = module_from_spec(spec)
    spec.loader.exec_module(sala)
    carga = lambda nombre: leer(CATALOGO / nombre / "guion.json")
    taza, _ = taza_redonda(carga("taza_te"), "taza_te", (0, 0), 0, 22, ESCALA)
    plano_taza = plano_fijo([-130, 132, -277], [11, 38, 0], 36, CUADRO)
    yield "Taza", taza, plano_taza, (), peso
    contexto = SimpleNamespace(cargar=carga, escala=ESCALA)
    partes = Cocina.cajas_del_catalogo(contexto, "silla_barrotes", "silla", (-180, 120), -12)
    silla = [caja_redonda(p, 3., ESCALA) for p in partes]
    plano_silla = plano_fijo([1080, 1250, -1700], [0, 415, 65], 46, CUADRO)
    yield "Silla", silla, plano_silla, (), sala.pesos
    lugar = sala.Sala()
    yield "Sala", lugar.geometria(mostrar_libro=False), sala.camara("sala", CUADRO), lugar.extras, sala.pesos


def dibujar(mano, caso, ajustar):
    nombre, piezas, plano, extras, pesos = caso
    registro = {"trazos": [], "omitidos": [], "puntas_modificadas": []}
    modo = partial(pintar, ajuste=ajustar, escena=nombre == "Sala", captura=registro)
    imagen, datos = mano.dibujar(piezas, plano, True, extras, pesos=pesos, pintor=modo)
    if not datos["comparaciones"] or datos["desacuerdos"]:
        raise ValueError(f'Visibilidad de {nombre} con ajuste={ajustar}: {datos["desacuerdos"]}')
    return imagen, {k: datos[k] for k in ("comparaciones", "desacuerdos")}, registro


def lamina(filas):
    w, h = 700, 420
    papel = Image.new("L", (2*w+62, 113+len(filas)*(h+54)), 255)
    lapiz = ImageDraw.Draw(papel)
    titulo = ImageFont.truetype("arial.ttf", 30)
    rotulo = ImageFont.truetype("arial.ttf", 21)
    lapiz.text((30, 21), "Línea digital · Comparación después de medir trazos humanos", font=titulo, fill=0)
    lapiz.text((30, 68), "Línea v2 original", font=rotulo, fill=45)
    lapiz.text((w+35, 68), "Línea v2 ajustada", font=rotulo, fill=45)
    for i, (nombre, a, b) in enumerate(filas):
        y = 109+i*(h+54)
        lapiz.line((30, y, papel.width-27, y), fill=171)
        lapiz.text((30, y+9), nombre, font=rotulo, fill=0)
        for j, imagen in enumerate((a, b)):
            x = 30+j*(w+5)
            papel.paste(imagen.convert("L").resize((w, h), Image.Resampling.LANCZOS), (x, y+35))
    papel.save(AQUI/"antes_y_despues.png")


def generar():
    cocina.torch.set_num_threads(2)
    mano = Entintador()
    filas, renders = [], {}
    for caso in casos():
        nombre, piezas, plano, extras, pesos = caso
        a, control_a, datos_a = dibujar(mano, caso, False)
        b, control_b, datos_b = dibujar(mano, caso, True)
        original, _ = mano.dibujar(piezas, plano, True, extras, pesos=pesos)
        if ImageChops.difference(a, original).getbbox() is not None:
            raise ValueError(f"La captura alteró la línea v2 original en {nombre}.")
        if ImageChops.difference(a, b).getbbox() is None:
            raise ValueError(f"El ajuste no produjo cambios en {nombre}.")
        trazos_a, trazos_b = datos_a["trazos"], datos_b["trazos"]
        _, largo, _, z, _, _ = segmentos(trazos_a)
        orden = np.argsort(z)
        acumulado = np.cumsum(largo[orden])
        umbrales = np.interp([.33, .67], acumulado/acumulado[-1], z[orden]).tolist()
        base, limites, _ = medir(a, trazos_a, umbrales=umbrales)
        ajuste, _, _ = medir(b, trazos_b, limites=limites, umbrales=umbrales)
        renders[nombre] = dict(antes=base, despues=ajuste, visibilidad_antes=control_a,
                               visibilidad_despues=control_b, captura_original_identica=True,
                               umbrales_profundidad=umbrales, omitidos=datos_b["omitidos"],
                               puntas_modificadas=datos_b["puntas_modificadas"],
                               conservacion_detalle=conservar_detalle(trazos_a, trazos_b, umbrales))
        filas.append((nombre, a, b))
        print(nombre, "captura original idéntica", "detalles omitidos:", len(datos_b["omitidos"]),
              "trazos con ajuste de una esquina:", len(datos_b["puntas_modificadas"]), flush=True)
    lamina(filas)
    return dict(casos=renders, antes=resumen(d["antes"] for d in renders.values()),
                despues=resumen(d["despues"] for d in renders.values()))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--solo-humanos", action="store_true")
    args = ap.parse_args()
    humanos = referencias()
    guardar(AQUI/"referencias.json", humanos)
    print("OpenSketch:", humanos["total"], flush=True)
    if args.solo_humanos:
        return
    estudio = generar()
    guardar(AQUI/"medidas.json", estudio)
    print("Estudio:", estudio["antes"], estudio["despues"], flush=True)


if __name__ == "__main__":
    main()
