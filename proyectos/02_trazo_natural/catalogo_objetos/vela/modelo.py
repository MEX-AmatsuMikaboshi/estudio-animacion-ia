"""Geometría fija de la vela. La mecha y las piezas comparten sus apoyos."""
import numpy as np

from ensambles import curva
from muebles_recamara import perfil
from cocina_volumen import trasladar


def construir(p, escala, centro=(0., 0., 0.)):
    r = p['diametro_cera']/2
    cera, plato = p['alto_cera'], p['alto_plato']
    r_plato, apoyo, mecha = p['diametro_plato']/2, p['superficie_apoyo'], p['alto_mecha']
    if not (10 < r < r_plato-15 and 5 < apoyo < plato-3 and 12 < plato < 40
            and cera > 15 and 2 <= mecha <= 10):
        raise ValueError('La vela debe caber dentro del platito y quedar sobre su fondo.')
    tapa = apoyo+cera
    plato_ceramico = perfil('vela_plato', [(0, 0), (.62*r_plato, 0), (.66*r_plato, 2),
                             (.67*r_plato, 5), (.87*r_plato, plato-7),
                             (r_plato, plato-4), (r_plato, plato-1), (.97*r_plato, plato),
                             (.91*r_plato, plato-1), (.82*r_plato, apoyo+3),
                             (.72*r_plato, apoyo), (0, apoyo)], escala,
                            marcas=[(7, 'aro_borde_ceramica'), (10, 'aro_cuenco')])
    cuerpo = perfil('vela_cera', [(0, apoyo), (.91*r, apoyo), (.98*r, apoyo+1.2),
                   (r, apoyo+3.1), (r, tapa-3), (.97*r, tapa-1), (.91*r, tapa),
                   (.78*r, tapa-.7), (.36*r, tapa-3.2), (0, tapa-4)], escala,
                   marcas=[(1, 'junta_apoyo_cera'), (6, 'aro_canto_cera')])
    # Una mecha fina se lee con su eje y conserva la misma raíz al apagarse.
    origen = np.array([0., tapa-4, 0.])
    punta = origen + [1.8, mecha, -.7]
    hilo = perfil('vela_mecha', [(0, tapa-4), (.48, tapa-4), (.47, tapa-2),
                                (.36, punta[1]-.2), (0, punta[1]-.2)], escala)
    hilo.vertices[:, 0] += 1.8*np.clip((hilo.vertices[:, 1]*escala-origen[1])/mecha, 0, 1)**1.5/escala
    hilo.vertices[:, 2] -= .7*np.clip((hilo.vertices[:, 1]*escala-origen[1])/mecha, 0, 1)/escala
    hilo.detalles.append(curva(np.vstack((origen, origen+[.2, mecha*.49, -.24], punta))/escala,
                               'eje_mecha', False, 'arista'))
    centro = np.asarray(centro, dtype=float)
    piezas = [plato_ceramico, cuerpo, hilo]
    if np.any(centro):
        piezas = [trasladar(pieza, centro/escala, '') for pieza in piezas]
    alturas = [p.vertices[:, 1]*escala for p in piezas]
    return piezas, dict(apoyo_plato_mm=float(alturas[0].min()),
                        apoyo_cera_mm=float(alturas[1].min()),
                        error_cera_plato_mm=float(abs(alturas[1].min()-centro[1]-apoyo)),
                        holgura_radial_fondo_mm=.72*r_plato-r,
                        punta_mecha_mm=(punta+centro).tolist())
