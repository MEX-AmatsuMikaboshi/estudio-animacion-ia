"""Construye elementos del mobiliario de calle y parque."""
import numpy as np

from construir_cocina import limites
from muebles_recamara import bloque, perfil


def construir(guion, escala):
    if guion.get("id") == "banca_parque":
        from banca_parque.modelo import construir as banca
        return banca(guion, escala)
    if guion.get("id") == "columpio":
        from columpio.modelo import construir as columpio
        return columpio(guion, escala)
    if guion.get("id") == "poste_luz":
        from poste_luz.modelo import construir as poste
        return poste(guion, escala)
    p = guion["parametros"]
    h, boca, pie, tapa, ht, ancho = (p[k] for k in
        ("alto", "diametro_boca", "diametro_base", "diametro_tapa", "alto_tapa", "ancho_con_asas"))
    R, r, rt, extremo = boca/2, pie/2, tapa/2, ancho/2
    if not (0 < .60*R < r < .90*R and R+3 <= rt <= 1.15*R and rt+18 <= extremo
            and 350 <= h <= 1000 and 24 <= ht <= 65):
        raise ValueError("Revisa la base cónica, la tapa y el espacio para las asas.")
    cuerpo = perfil("bote_cuerpo", [(0, 0), (r-8, 0), (r-2, 2), (r, 8),
                   (r-1, 19), (r+2, 26), (.922*R, h-79), (.935*R, h-61),
                   (.981*R, h-53), (R, h-45), (R, h-25), (.991*R, h-15), (0, h-15)],
                   escala, marcas=[(1, "junta_apoyo"), (5, "aro_pie"), (8, "aro_boca")])
    cubierta = perfil("bote_tapa", [(0, h-15), (.971*rt, h-15), (rt-3, h-12), (rt, h-7),
                      (rt-1, h+1), (rt-4, h+6), (.89*rt, h+11), (.78*rt, h+ht-10),
                      (.73*rt, h+ht-6), (.40*rt, h+ht-2), (0, h+ht-1)],
                      escala, marcas=[(3, "aro_tapa"), (7, "aro_modelado_tapa")])
    asa_tapa = bloque("bote_asa_tapa", [0, h+ht-5., 0], [116, 12, 31], 5., escala)
    asas = []
    altura = h-64
    arranque, largo = .89*R, extremo-.89*R
    for s in (-1, 1):
        for z in (-47, 47):
            asas.append(bloque(f"bote_soporte_{s}_{z}", [s*(arranque+largo/2), altura, z],
                               [largo, 20, 20], 7, escala))
        asas.append(bloque(f"bote_asa_{s}", [s*(extremo-10), altura, 0],
                           [20, 19, 108], 7, escala))
    piezas = [cuerpo, cubierta, asa_tapa, *asas]
    bajo, alto = limites(piezas, escala)
    return piezas, dict(alto_con_tapa_mm=float(alto[1]-bajo[1]), ancho_mm=float(alto[0]-bajo[0]),
                        fondo_mm=float(np.ptp([bajo[2], alto[2]])), apoyo_mm=float(bajo[1]),
                        asas_laterales=2)
