"""Poste cónico con base redondeada y luminaria de camino."""

import numpy as np

from construir_cocina import limites
from cocina_volumen import trasladar
from muebles_recamara import perfil


def construir(guion, escala, centro=(0., 0., 0.)):
    p = guion["parametros"]
    h = p["alto_poste"]
    r0, r1 = p["diametro_inferior"]/2, p["diametro_superior_poste"]/2
    base, hb = p["diametro_cubierta_base"]/2, p["alto_cubierta_base"]
    r, a = p["diametro_luminaria"]/2, p["alto_luminaria"]
    if not (h > 3*a > 0 and 0 < r1 <= r0 < base < r and h > hb > 12):
        raise ValueError("Revisa los diámetros y las alturas del poste y la luminaria.")
    piezas = [
        perfil("poste_base", [(0, 0), (base-5, 0), (base, 5), (base, 14),
                              (.81*base, .72*hb), (r0+11, hb), (0, hb)], escala,
               marcas=[(2, "aro_base")]),
        perfil("poste_fuste", [(0, hb-1), (r0, hb-1), (r1, h+2), (0, h+2)], escala),
        perfil("poste_cuerpo_luz", [(0, h), (r1+5, h), (r1+5, h+.13*a), (.60*r, h+.31*a),
                                    (.92*r, h+.78*a), (.90*r, h+.83*a), (0, h+.83*a)], escala,
               marcas=[(2, "aro_cuello"), (4, "aro_bajo_visera")]),
        perfil("poste_visera", [(0, h+.77*a), (.93*r, h+.77*a), (.99*r, h+.79*a),
                                (r, h+.82*a), (.98*r, h+.86*a), (.54*r, h+.97*a),
                                (.22*r, h+a), (0, h+a)], escala, marcas=[(4, "aro_visera")]),
    ]
    if np.any(centro):
        delta = np.asarray(centro) / escala
        piezas = [trasladar(pieza, delta, "") for pieza in piezas]
    bajo, alto = limites(piezas, escala)
    return piezas, dict(apoyo_mm=float(bajo[1]), alto_total_mm=float(alto[1]-bajo[1]),
                        diametro_cubierta_mm=float(np.ptp([bajo[0], alto[0]])))
