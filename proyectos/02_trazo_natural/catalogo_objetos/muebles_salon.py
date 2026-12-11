"""Modelos en milímetros para T71. Los frentes del pizarrón y del pupitre miran a −Z."""

import numpy as np

from ensambles import Superficie, curva
from muebles_recamara import bloque
from trazo_tinta_digital import Peso


def marca(escala, nombre, puntos, cerrada=False):
    return curva(np.asarray(puntos, dtype=float) / escala, nombre, cerrada, "arista")


def tubo(nombre, a, b, diametro, escala, tapas=False):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    eje = (b - a) / np.linalg.norm(b - a)
    auxiliar = np.eye(3)[np.argmin(abs(eje))]
    u = np.cross(eje, auxiliar)
    u /= np.linalg.norm(u)
    v = np.cross(eje, u)
    angulos = np.linspace(0, 2*np.pi, 16, endpoint=False)
    circulo = diametro/2 * (np.outer(np.cos(angulos), u) + np.outer(np.sin(angulos), v))
    mitad = np.broadcast_to(a, circulo.shape)
    punta = np.broadcast_to(b, circulo.shape)
    anillos = np.array([mitad, a+circulo, b+circulo, punta]) / escala
    detalles = [curva(anillos[1], "junta_tubo")] if tapas else []
    return Superficie(nombre, anillos, detalles)


def vetas(ancho, alto, fondo, escala):
    for i, (z, paso, largo) in enumerate(((-.31, -.36, .48), (-.26, -.29, .62),
                                           (.05, -.43, .43), (.10, .05, .33),
                                           (.30, -.26, .57))):
        u = np.linspace(0, 1, 18)
        x = ancho*(paso+largo*u)
        y = np.full_like(x, alto+.18)
        profundidad = fondo*(z+.011*np.sin(1+i+5*u)+.007*u*u)
        yield marca(escala, f"veta_{i}", np.column_stack([x, y, profundidad]))


def pupitre(p, escala):
    w, h, d, diam = (p[c] for c in ("ancho", "alto", "fondo", "diametro_tubo"))
    piezas = [bloque("pupitre_tablero", (0, h-10, 0), (w, 20, d), 8, escala,
                     list(vetas(w, h, d, escala)))]
    hueco, largo, fondo = h-118, w-105, d-119
    piezas.append(bloque("pupitre_cajon_base", (0, hueco, 23), (largo, 9, fondo), 3, escala))
    piezas.append(bloque("pupitre_cajon_fondo", (0, hueco+47, 23+fondo/2-5),
                         (largo, 96, 10), 3, escala))
    for lado in (-1, 1):
        x = lado*(largo/2-5)
        piezas.append(bloque(f"pupitre_cajon_lado_{lado}", (x, hueco+47, 23),
                             (10, 96, fondo), 3, escala))
        for pie in (-1, 1):
            z = pie*(d/2-54)
            a, b = (lado*(w/2-34), 12, z+pie*18), (x, h-20, z)
            nombre = f"pupitre_tubo_{lado}_{pie}"
            piezas.append(tubo(nombre, a, b, diam, escala, True))
            piezas.append(bloque(nombre+"_tapon", (a[0], 7, a[2]), (diam+6, 14, diam+8), 4, escala))
        piezas.append(tubo(f"pupitre_travesano_{lado}", (lado*(w/2-50), 156, -d/2+42),
                           (lado*(w/2-50), 156, d/2-42), diam*.76, escala))
    return piezas


def silla(p, escala):
    w, d, y, h, diam = (p[c] for c in ("ancho_asiento", "fondo_asiento", "alto_asiento",
                                      "alto", "diametro_tubo"))
    respaldo_z = -d/2+16
    tornillos = []
    for i, x in enumerate((-w*.36, w*.36)):
        a = np.linspace(0, 2*np.pi, 12, endpoint=False)
        tornillos.append(marca(escala, f"tornillo_{i}",
                               [(x+4*np.cos(t), h-62+4*np.sin(t), respaldo_z+8.2) for t in a], True))
    piezas = [
        bloque("silla_asiento", (0, y-8, 0), (w, 16, d), 7, escala, list(vetas(w, y, d, escala))[1:4]),
        bloque("silla_respaldo", (0, h-62, respaldo_z), (w+23, 124, 16), 7, escala, tornillos),
    ]
    for lado in (-1, 1):
        x = lado*(w/2-27)
        for extremo in (-1, 1):
            z = extremo*(d/2-38)
            a, b = (x+lado*18, 10, z+extremo*26), (x, y-13, z)
            nombre = f"silla_tubo_{lado}_{extremo}"
            piezas.append(tubo(nombre, a, b, diam, escala, True))
            piezas.append(bloque(nombre+"_tapon", (a[0], 5, a[2]), (diam+4, 10, diam+6), 4, escala))
        piezas.append(tubo(f"silla_respaldo_soporte_{lado}", (x, y-16, respaldo_z+22),
                           (x, h-44, respaldo_z-8), diam, escala))
        piezas.append(tubo(f"silla_travesano_{lado}", (x+lado*10, 184, -d/2+22),
                           (x+lado*10, 184, d/2-22), diam*.75, escala))
    return piezas


def pizarron(p, escala):
    w, h, d, repisa = (p[c] for c in ("ancho", "alto", "espesor", "fondo_repisa"))
    marco, altura_repisa = p["ancho_marco"], p["alto_repisa"]
    panel = [
        bloque("pizarron_panel", (0, h/2, 4), (w-2*marco+3, h-2*marco+3, d-8), 2, escala),
        bloque("pizarron_repisa", (0, altura_repisa-9, -d/2-repisa/2+4),
               (w, 18, repisa), 4, escala),
    ]
    for i, x in enumerate((-w/2+marco/2, w/2-marco/2)):
        panel.append(bloque(f"pizarron_marco_vertical_{i}", (x, h/2, 0),
                           (marco, h-2*marco, d), 3, escala))
    for i, y in enumerate((marco/2, h-marco/2)):
        panel.append(bloque(f"pizarron_marco_horizontal_{i}", (0, y, 0), (w, marco, d), 4, escala))
    return panel


def borrador(p, escala):
    w, h, d = (p[c] for c in ("ancho", "alto", "fondo"))
    juntura = h*.64
    marcas = [marca(escala, f"fieltro_{i}", [(x, .25, -d/2-.15), (x-2, juntura*.67, -d/2-.15)])
              for i, x in enumerate(np.linspace(-w*.35, w*.35, 5))]
    return [
        bloque("borrador_fieltro", (0, juntura/2, 0), (w-1, juntura, d-1), 5, escala, marcas),
        bloque("borrador_lomo", (0, (h+juntura)/2, 0), (w, h-juntura, d), 4, escala),
    ]


CONSTRUCTORES = {"pupitre": pupitre, "silla_escolar": silla, "pizarron": pizarron, "borrador_gis": borrador}


def construir(guion, escala):
    p = guion["parametros"]
    piezas = CONSTRUCTORES[guion["id"]](p, escala)
    vertices = np.vstack([objeto.vertices for objeto in piezas])*escala
    medidas = dict(parametros_mm=p, limites_mm=[vertices.min(0).tolist(), vertices.max(0).tolist()])
    return piezas, medidas


def peso(nombre, linea, tamaño):
    etiqueta = linea.extra["nombre"]
    if etiqueta.startswith(("veta_", "tornillo_", "junta_tubo", "fieltro_")):
        return Peso(.89 if tamaño < 165 else 1.10, True, .23)
    if nombre.startswith("pizarron_"):
        return Peso(1.77, False, .16)
    if nombre.startswith("borrador_"):
        return Peso(1.94, False, .28)
    return Peso(1.54 if tamaño < 140 else 2.18, False, .26)
