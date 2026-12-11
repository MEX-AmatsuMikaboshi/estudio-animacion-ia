"""Mobiliario del andén en milímetros, con las caras principales hacia −Z."""

import numpy as np

from muebles_recamara import bloque
from muebles_salon import marca, tubo
from trazo_tinta_digital import Peso


def rectangulo(x, y, ancho, alto, z, radio=0):
    if not radio:
        return [(x-ancho/2, y-alto/2, z), (x+ancho/2, y-alto/2, z),
                (x+ancho/2, y+alto/2, z), (x-ancho/2, y+alto/2, z)]
    puntos = []
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        angulo = np.linspace(i*np.pi/2, (i+1)*np.pi/2, 5)
        puntos.extend(zip(x+sx*(ancho/2-radio)+radio*np.cos(angulo),
                          y+sy*(alto/2-radio)+radio*np.sin(angulo),
                          np.full_like(angulo, z)))
    return puntos


def expendedora(p, escala):
    w, h, d = (p[k] for k in ("ancho", "alto", "fondo"))
    z = -d/2-.9
    formas = []

    def recuadro(nombre, x, y, ancho, alto, radio):
        formas.append(marca(escala, nombre, rectangulo(x, y, ancho, alto, z, radio), True))

    recuadro("vidriera", -.11*w, .68*h, .65*w, .46*h, 15)
    recuadro("ventanilla", -.09*w, .215*h, .58*w, .105*h, 12)
    recuadro("bisel_retiro", -.09*w, .215*h, .53*w, .082*h, 9)
    recuadro("panel_pago", .326*w, .585*h, .153*w, .275*h, 11)
    recuadro("pantalla", .326*w, .662*h, .105*w, .043*h, 4)
    recuadro("ranura", .326*w, .586*h, .078*w, .006*h, 2)
    recuadro("boton_devolucion", .326*w, .526*h, .053*w, .024*h, 6)
    for fila, altura in enumerate((.50, .637, .774)):
        y = altura*h
        formas.append(marca(escala, f"estante_{fila}", [(-.42*w, y, z), (.20*w, y, z)]))
        for i, fraccion in enumerate((-.36, -.25, -.14, -.03, .08, .18)):
            x = fraccion*w
            bw = .046*w
            bh = (.069 if (i+2*fila)%4 != 0 else .091)*h
            if (i+fila)%3 == 0:
                recuadro(f"lata_{fila}_{i}", x, y+12+bh/2, bw, bh, 6)
            else:
                botella = [(-.5, 0), (.5, 0), (.52, .67), (.27, .83), (.27, 1),
                           (-.27, 1), (-.27, .83), (-.52, .67)]
                formas.append(marca(escala, f"botella_{fila}_{i}",
                                    [(x+a*bw, y+12+b*bh, z) for a, b in botella], True))
            formas.append(marca(escala, f"etiqueta_{fila}_{i}",
                                [(x-bw*.29, y+12+bh*.48, z), (x+bw*.33, y+12+bh*.48, z)]))
    formas.append(marca(escala, "reflejo", [(-.35*w, .875*h, z), (-.27*w, .818*h, z)]))
    return [
        bloque("expendedora_cuerpo", (0, h/2+17, 0), (w, h-34, d), 19, escala, formas),
        bloque("expendedora_zocalo", (0, 17, 15), (w-52, 34, d-74), 8, escala),
    ]


def banca(p, escala):
    w, h, d, y = (p[k] for k in ("ancho", "alto", "fondo", "alto_asiento"))
    partes = [bloque(f"banca_asiento_{i}", (0, y-15, z*d), (w, 30, d*.189), 9, escala)
              for i, z in enumerate((-.40, -.194, .012, .218))]
    for i, (alto, z) in enumerate(((h-103, .407), (h-29, .451))):
        vetas = [marca(escala, "veta", [(-w*.39, alto-4, d*z-14.5),
                                         (-w*.10, alto-3, d*z-14.5), (w*.24, alto-5, d*z-14.5)])]
        partes.append(bloque(f"banca_respaldo_{i}", (0, alto, d*z),
                             (w, 58, d*.098), 9, escala, vetas))
    for lado in (-1, 1):
        x = lado*(w/2-212)
        partes.append(bloque(f"banca_apoyo_{lado}", (x, 9, 0), (86, 18, d*.89), 6, escala))
        for z in (-.33, .35):
            partes.append(tubo(f"banca_pata_{lado}_{z}", (x, 18, z*d), (x, y-30, z*d*.77), 42, escala))
        partes.append(tubo(f"banca_soporte_{lado}", (x, y-41, d*.29), (x, h-16, d*.452), 30, escala))
        partes.append(tubo(f"banca_bastidor_{lado}", (x, y-43, -d*.42), (x, y-43, d*.36), 31, escala))
    return partes


def letrero(p, escala):
    w, h, d = (p[k] for k in ("ancho", "alto", "fondo"))
    z = -d/2-1.
    cara = [
        marca(escala, "marco", rectangulo(0, h*.50, w*.93, h*.83, z, 17), True),
        marca(escala, "separador", [(-w*.175, h*.19, z), (-w*.175, h*.81, z)]),
        marca(escala, "numero_1", [(-w*.375, h*.61, z), (-w*.305, h*.73, z),
                                     (-w*.305, h*.285, z)]),
        marca(escala, "pie_numero", [(-w*.367, h*.285, z), (-w*.244, h*.285, z)]),
        marca(escala, "flecha", [(w*.015, h*.50, z), (w*.37, h*.50, z)]),
        marca(escala, "punta_flecha", [(w*.29, h*.68, z), (w*.37, h*.50, z), (w*.29, h*.32, z)]),
    ]
    piezas = [bloque("letrero_caja", (0, h/2, 0), (w, h, d), 16, escala, cara)]
    for lado in (-1, 1):
        x = lado*w*.32
        piezas.append(bloque(f"letrero_colgante_{lado}", (x, h+92, 0), (34, 184, 37), 5, escala))
    return piezas


CONSTRUCTORES = {"expendedora_bebidas": expendedora, "banca_anden": banca, "letrero_anden": letrero}


def construir(guion, escala):
    parametros = guion["parametros"]
    piezas = CONSTRUCTORES[guion["id"]](parametros, escala)
    vertices = np.vstack([pieza.vertices for pieza in piezas])*escala
    return piezas, dict(parametros_mm=parametros, limites_mm=[vertices.min(0).tolist(), vertices.max(0).tolist()])


def peso(nombre, linea, tamaño):
    etiqueta = linea.extra["nombre"]
    if etiqueta.startswith(("numero_", "pie_numero", "flecha", "punta_flecha", "ventanilla")):
        return Peso(2.0, False, .22)
    if etiqueta.startswith(("lata", "botella", "etiqueta", "reflejo", "veta", "estante")):
        return Peso(.86, True, .25)
    detalle = not etiqueta.startswith("silueta")
    return Peso(1.10 if detalle else 2.02, detalle, .23)
