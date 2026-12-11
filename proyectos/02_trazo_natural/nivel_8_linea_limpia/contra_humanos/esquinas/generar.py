"""Compara variaciones en el remate de las esquinas en tres vistas estáticas."""
from functools import partial
from pathlib import Path
import sys
from unittest.mock import patch
from zlib import crc32

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import generar as t70
import trazo_tinta_digital_v2 as tinta
from medir import medir, resumen, segmentos
from medir_opensketch_uniones import extremos, parejas

AJUSTES_T70 = tinta.ajustes_de_union


def ajustes(grupos, pesos, escala, factor, registro):
    """Respeta el remate del recorte por profundidad y el apoyo de los objetos."""
    movimientos = AJUSTES_T70(grupos, pesos, escala)
    contornos = [(pieza.nombre, linea) for pieza, lineas in grupos for linea in lineas
                 if not linea.cerrada and not pesos(pieza.nombre, linea).detalle]
    if not contornos:
        return movimientos
    trazos = [np.column_stack((l.P*escala, np.ones(len(l.P)))) for _, l in contornos]
    lado = float(np.ptp(np.vstack([l.P for _, l in contornos]), axis=0).max()*escala)
    puntas = list(extremos(trazos, lado))
    candidatos = parejas(puntas)
    usados = set()
    for _, i, j, distancia, desvios in candidatos:
        if i in usados or j in usados or distancia > .010:
            continue
        nombres, protegidas = [], []
        for q in (i, j):
            indice, salida, xy, *_ = puntas[q]
            nombre, linea = contornos[indice]
            etiqueta = linea.extra["nombre"]
            nombres.append((nombre, etiqueta, salida))
            cerca_ocultacion = any(np.linalg.norm(p*escala-xy*lado) < 5.5
                                   for p, _ in linea.extra.get("cortes", ()))
            protegidas.append(cerca_ocultacion or etiqueta.startswith(("junta_apoyo", "unión")))
        if all(protegidas):
            continue
        clave = crc32(repr(nombres).encode("utf-8"))
        if clave % 8 == 0:
            continue
        largo = [tinta.arco(contornos[puntas[q][0]][1].P)[-1]*escala for q in (i, j)]
        limite = np.minimum(.12*np.array(largo), 8.5)
        eleccion = int(clave % 2)
        if protegidas[eleccion]:
            eleccion = 1-eleccion
        # Una punta se pasa del vértice y la otra suele parar antes. Hay un tercer remate neutro.
        objetivo = np.full(2, -.00065 if clave % 3 == 1 else -.0032)
        objetivo[eleccion] = .0051 if clave % 6 else -.0007
        objetivo *= factor
        cambios = np.clip((desvios-objetivo)*lado, -limite, limite)
        for k, (identificador, protegida) in enumerate(zip(nombres, protegidas, strict=True)):
            anterior = movimientos.get(identificador, 0.)
            if protegida or abs(cambios[k]-anterior) < .33:
                continue
            movimientos[identificador] = float(cambios[k])
            registro.append(dict(pieza=identificador[0], guia=identificador[1], extremo=identificador[2],
                                 cambio_px=float(cambios[k]-anterior),
                                 punto=(puntas[(i, j)[k]][2]*lado).tolist()))
        usados.update((i, j))
    return movimientos


def dibujar(mano, caso, factor):
    nombre, piezas, plano, extras, pesos = caso
    captura = {"trazos": [], "omitidos": [], "puntas_modificadas": []}
    intentos = []
    pintor = partial(tinta.pintar, ajuste=True, escena=nombre == "Sala", captura=captura)
    if factor is None:
        imagen, control = mano.dibujar(piezas, plano, True, extras, pesos=pesos, pintor=pintor)
    else:
        variante = partial(ajustes, factor=factor, registro=intentos)
        with patch.object(tinta, "ajustes_de_union", variante):
            imagen, control = mano.dibujar(piezas, plano, True, extras, pesos=pesos, pintor=pintor)
    if control["desacuerdos"] or not control["comparaciones"]:
        raise ValueError(f"Falló el recorte por profundidad de {nombre}.")
    if caso[0] == "Sala" and not captura["omitidos"]:
        raise ValueError("La simplificación de la sala de T70 debe seguir en la comparación.")
    return imagen, captura, intentos, control["comparaciones"]


def lamina(filas, ruta):
    ancho, alto = 810, 486
    margen = 34
    espacios = [695 if foco is not None else 565 for _, _, _, foco in filas]
    papel = Image.new("L", (2*ancho+3*margen, 126+sum(espacios)), 255)
    pluma = ImageDraw.Draw(papel)
    titulo = ImageFont.truetype("arial.ttf", 34)
    columna = ImageFont.truetype("arial.ttf", 24)
    cuerpo = ImageFont.truetype("arial.ttf", 20)
    pluma.text((margen, 25), "Cómo rematan las esquinas", fill=0, font=titulo)
    for i, etiqueta in enumerate(("Antes · propuesta T70", "Después · propuesta T77")):
        pluma.text((margen+i*(ancho+margen), 84), etiqueta, fill=40, font=columna)
    y = 126
    for (nombre, antes, despues, foco), espacio in zip(filas, espacios, strict=True):
        pluma.line((margen, y, papel.width-margen, y), fill=160)
        pluma.text((margen, y+12), nombre, fill=0, font=columna)
        for j, imagen in enumerate((antes, despues)):
            x = margen+j*(ancho+margen)
            papel.paste(imagen.convert("L").resize((ancho, alto), Image.Resampling.LANCZOS), (x, y+43))
            if foco is not None:
                x0, y0, x1, y1 = foco
                sx, sy = ancho/imagen.width, alto/imagen.height
                pluma.rectangle((x+sx*x0, y+43+sy*y0, x+sx*x1, y+43+sy*y1), outline=135, width=1)
                copia = imagen.convert("L").crop(foco).resize((370, 148), Image.Resampling.LANCZOS)
                papel.paste(copia, (x+12, y+538))
                pluma.rectangle((x+12, y+538, x+382, y+686), outline=156, width=1)
        if foco is None:
            pluma.text((margen, y+530), "Control de contornos curvos", fill=68, font=cuerpo)
        y += espacio
    papel.save(ruta)


def region_visible(antes, despues):
    delta = np.abs(np.asarray(antes.convert("L"), dtype=np.int16)-np.asarray(despues.convert("L"), dtype=np.int16))
    activo = delta >= 55
    if not activo.any():
        return None
    # Encuentra la región que concentra el mayor cambio de tinta visible.
    k = 48
    filas, columnas = np.where(activo)
    reticula = np.zeros((antes.height//k+1, antes.width//k+1), int)
    np.add.at(reticula, (filas//k, columnas//k), 1)
    y, x = np.unravel_index(reticula.argmax(), reticula.shape)
    cx, cy = int(x*k+k/2), int(y*k+k/2)
    x0 = min(max(cx-70, 0), antes.width-140)
    y0 = min(max(cy-28, 0), antes.height-56)
    return x0, y0, x0+140, y0+56


def main():
    t70.cocina.torch.set_num_threads(2)
    referencias = t70.leer(AQUI.parent/"referencias.json")
    manifiesto = referencias["medidas"]
    if (len(manifiesto) != 30 or
            not all((t70.PROYECTO/d["referencia"]).is_file() and
                    (t70.PROYECTO/d["imagen"]).is_file() for d in manifiesto.values()) or
            resumen(manifiesto.values()) != referencias["total"]):
        raise ValueError("Se requieren las mismas 30 referencias previamente medidas en T70.")
    mano = t70.Entintador()
    datos_t70 = t70.leer(AQUI.parent/"medidas.json")
    casos, filas = {}, []
    for caso in t70.casos():
        nombre = caso[0]
        previa = datos_t70["casos"][nombre]
        _, _, datos_vigentes = t70.dibujar(mano, caso, False)
        _, _, _, _, limites, _ = segmentos(datos_vigentes["trazos"])
        a, datos_a, _, control_a = dibujar(mano, caso, None)
        b, datos_b, movimientos, control_b = dibujar(mano, caso, 1.)
        base, _, _ = medir(a, datos_a["trazos"], limites=limites, umbrales=previa["umbrales_profundidad"])
        nueva, _, _ = medir(b, datos_b["trazos"], limites=limites, umbrales=previa["umbrales_profundidad"])
        if base != previa["despues"]:
            raise ValueError(f"Cambió la base publicada de T70 en {nombre}.")
        if datos_a["omitidos"] != datos_b["omitidos"]:
            raise ValueError(f"El ajuste modificó el detalle de T70 en {nombre}.")
        diferencia = ImageChops.difference(a, b).getbbox()
        casos[nombre] = dict(antes=base, despues=nueva, movimientos=movimientos,
                             remates_entintados=datos_b["puntas_modificadas"],
                             comparaciones_antes=control_a, comparaciones_despues=control_b,
                             cambia_tinta=bool(diferencia))
        filas.append((nombre, a, b, region_visible(a, b)))
        print(nombre, len(movimientos), base["solapes"], nueva["solapes"], flush=True)
    antes = resumen(d["antes"] for d in casos.values())
    despues = resumen(d["despues"] for d in casos.values())
    lamina(filas, AQUI/"antes_y_despues.png")
    t70.guardar(AQUI/"medidas.json",
                dict(opensketch=referencias["total"], muestra_primera_mitad=referencias["ajuste"],
                     muestra_segunda_mitad=referencias["contraste"], identificadores=list(manifiesto),
                     antes=antes, despues=despues, casos=casos, desacuerdos_visibilidad=0))
    resumen_uniones = ("uniones", "huecos", "solapes", "distancia_extremos")
    for grupo in (referencias["total"], antes, despues):
        print({k: grupo[k] for k in resumen_uniones}, flush=True)


if __name__ == "__main__":
    main()
