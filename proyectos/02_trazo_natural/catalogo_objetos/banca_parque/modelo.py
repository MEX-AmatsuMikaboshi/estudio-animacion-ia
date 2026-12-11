"""Banca de tablas de madera y soportes rectangulares de acero."""

import numpy as np

from construir_cocina import limites
from ensambles import curva
from muebles_recamara import bloque


def construir(guion, escala):
    p = guion["parametros"]
    largo, fondo, alto = (p[k] for k in ("largo", "fondo", "alto_asiento"))
    tabla, grosor = p["ancho_tabla"], p["grosor_tabla"]
    if not (900 <= largo <= 2600 and 3 * tabla + 12 < fondo and 350 <= alto <= 600 and 24 <= grosor <= 50):
        raise ValueError("Revisa el espacio de las tablas y las medidas de la banca.")

    piezas = []
    paso = tabla + 24
    if 2 * paso + tabla > fondo - 14:
        raise ValueError("Las tres tablas rebasan el bastidor.")
    t = np.linspace(0, 1, 31)
    for i, z in enumerate((-paso, 0, paso)):
        guias = []
        for j, (a, b, offset) in enumerate(((-.44, .12, -.23), (-.29, .46, .22), (.08, .40, -.34))):
            x = largo * (a + (b - a) * t)
            veta = z + tabla * (offset + .032 * np.sin((3 + j) * np.pi * t + i) * np.sin(np.pi * t))
            guias.append(curva(np.column_stack((x, np.full_like(x, alto), veta)) / escala,
                               f"veta_{i}_{j}", False, "arista"))
        piezas.append(bloque(f"banca_madera_{i}", [0, alto - grosor / 2, z], [largo, grosor, tabla], 5., escala, guias))

    base_madera = alto - grosor
    cara_cercana = -fondo / 2
    for i, x in enumerate((-largo * .36, largo * .36)):
        piezas.append(bloque(f"banca_acero_travesano_{i}", [x, base_madera - 15, 0], [50, 30, fondo], 3., escala))
        for j, z in enumerate((cara_cercana + 25, -cara_cercana - 25)):
            alto_pata = base_madera - 29
            detalle = [[x + 7, 150, z - 25], [x + 7, 222, z - 25], [x + 7, 320, z - 25]]
            reflejo = curva(np.array(detalle) / escala, "reflejo_canto", False, "arista")
            piezas.append(bloque(f"banca_acero_pata_{i}_{j}", [x, alto_pata / 2, z], [30, alto_pata, 50], 3., escala,
                                 [reflejo]))

    bajo, alto_total = limites(piezas, escala)
    return piezas, dict(largo_mm=float(alto_total[0] - bajo[0]), fondo_mm=float(alto_total[2] - bajo[2]),
                        alto_asiento_mm=float(alto_total[1]), apoyo_mm=float(bajo[1]), tablas=3, patas=4)
