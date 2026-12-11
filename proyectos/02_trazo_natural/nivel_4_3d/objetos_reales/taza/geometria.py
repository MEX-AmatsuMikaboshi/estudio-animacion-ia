"""Construcción de la taza hueca y prueba preliminar de oclusión en 3D, sin dibujar."""
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
RADIO_EXTERIOR = .55
RADIO_INTERIOR = .475
ALTURA = .9
GROSOR_FONDO = .08
RADIO_ASA = .057
CENTRO_ASA = np.array([.525, .46, 0])
RADIOS_CURVA = (.38, .27)
N_CUERPO = 96
N_TRAMOS_ASA = 64
N_CIRCULO_ASA = 24


@dataclass
class Malla:
    vertices: np.ndarray
    caras: np.ndarray

    @property
    def triangulos(self):
        return self.vertices[self.caras]


def cerrar_anillos(anillos, extremos):
    """Une anillos consecutivos y añade las caras que cierran ambos extremos."""
    cantidad, n, _ = anillos.shape
    vert = np.vstack([anillos.reshape(-1, 3), extremos])
    j = np.arange(n)
    siguiente = np.roll(j, -1)
    tiras = []
    for i in range(cantidad - 1):
        a = i * n + j
        b = (i + 1) * n + j
        c = (i + 1) * n + siguiente
        d = i * n + siguiente
        tiras.extend([np.column_stack([a, b, c]), np.column_stack([a, c, d])])
    ultimo = (cantidad - 1) * n
    tiras.extend([np.column_stack([np.full(n, cantidad * n), j, siguiente]),
                  np.column_stack([ultimo + j, np.full(n, cantidad * n + 1), ultimo + siguiente])])
    return Malla(vert, np.vstack(tiras))


def anillos_cuerpo(n=N_CUERPO):
    """Orden de fuera hacia el hueco: base, pared externa, labio y pared interna."""
    t = np.arange(n) * 2 * np.pi / n
    perfil = [(RADIO_EXTERIOR, 0), (RADIO_EXTERIOR, ALTURA),
              (RADIO_INTERIOR, ALTURA), (RADIO_INTERIOR, GROSOR_FONDO)]
    return np.array([np.column_stack([r * np.cos(t), np.full(n, y), r * np.sin(t)]) for r, y in perfil])


def eje_y_normal_asa(t):
    rx, ry = RADIOS_CURVA
    cero = np.zeros_like(t)
    centro = CENTRO_ASA + np.column_stack([rx * np.cos(t), ry * np.sin(t), cero])
    normal = np.column_stack([ry * np.cos(t), rx * np.sin(t), cero])
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    return centro, normal


def anillos_asa():
    t = np.linspace(-np.pi / 2, np.pi / 2, N_TRAMOS_ASA + 1)
    alfa = np.arange(N_CIRCULO_ASA) * 2 * np.pi / N_CIRCULO_ASA
    centro, normal = eje_y_normal_asa(t)
    binormal = np.array([0, 0, 1])
    anillos = centro[:, None, :] + RADIO_ASA * (np.cos(alfa)[None, :, None] * normal[:, None, :]
                                              + np.sin(alfa)[None, :, None] * binormal)
    return anillos, centro


def geometria():
    anillos, centros = anillos_asa()
    cuerpo = cerrar_anillos(anillos_cuerpo(), [[0, 0, 0], [0, GROSOR_FONDO, 0]])
    asa = cerrar_anillos(anillos, centros[[0, -1]])
    return cuerpo, asa


def medir_malla(malla):
    f = malla.caras
    aristas = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    sentidos = np.where(aristas[:, 0] < aristas[:, 1], 1, -1)
    unicas, grupos, usos = np.unique(np.sort(aristas, axis=1), axis=0, return_inverse=True, return_counts=True)
    a, b, c = malla.triangulos.transpose(1, 0, 2)
    vol = np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6
    return dict(vertices=len(malla.vertices), triangulos=len(f), aristas=len(unicas),
                aristas_sin_par=int(np.sum(usos != 2)),
                aristas_con_sentido_incorrecto=int(np.count_nonzero(np.bincount(grupos, weights=sentidos))),
                volumen=float(vol))


def primer_cruce(ojo, punto, triangulos):
    """Devuelve t en ojo + t (punto - ojo) del primer triángulo con el que choca el rayo."""
    a, b, c = triangulos.transpose(1, 0, 2)
    d = np.asarray(punto) - ojo
    ab, ac = b - a, c - a
    perpendicular = np.cross(d, ac)
    det = np.einsum("ij,ij->i", ab, perpendicular)
    cruza_el_plano = np.abs(det) > 1e-12
    inv = np.divide(1, det, out=np.zeros_like(det), where=cruza_el_plano)
    ao = ojo - a
    opuesta = np.cross(ao, ab)
    u = inv * np.einsum("ij,ij->i", ao, perpendicular)
    v = inv * (opuesta @ d)
    t = inv * np.einsum("ij,ij->i", ac, opuesta)
    margen = 1e-9
    validos = cruza_el_plano & (u >= -margen) & (v >= -margen) & (u + v <= 1 + margen) & (t > margen)
    return float(np.min(t[validos], initial=np.inf))


def examinar():
    cuerpo, asa = geometria()
    partes = {k: medir_malla(m) for k, m in [("cuerpo", cuerpo), ("asa", asa)]}
    vol_teorico = np.pi * (RADIO_EXTERIOR ** 2 * ALTURA - RADIO_INTERIOR ** 2 * (ALTURA - GROSOR_FONDO))
    error_vol_pct = 100 * abs(partes["cuerpo"]["volumen"] - vol_teorico) / vol_teorico
    a, centros = anillos_asa()
    anclajes = a[[0, -1]]
    radios = np.linalg.norm(anclajes[:, :, [0, 2]], axis=2)
    anclajes_en_pared = bool(np.all((radios > RADIO_INTERIOR) & (radios < RADIO_EXTERIOR))
                            and np.all((anclajes[:, :, 1] > GROSOR_FONDO) & (anclajes[:, :, 1] < ALTURA)))
    error_radio_asa = float(np.max(np.abs(np.linalg.norm(a - centros[:, None], axis=2) - RADIO_ASA)))
    triangulos = np.concatenate([cuerpo.triangulos, asa.triangulos])
    piso = [0, GROSOR_FONDO, 0]
    punta_asa = a[N_TRAMOS_ASA // 2, 3 * N_CIRCULO_ASA // 4]
    rayos = {
        "fondo_a_la_altura": primer_cruce(np.array([0, .45, -3.5]), piso, triangulos),
        "fondo_desde_arriba": primer_cruce(np.array([0, 3.55, -.9]), piso, triangulos),
        "asa_por_delante": primer_cruce(np.array([.4, .45, -3.5]), punta_asa, triangulos),
        "asa_detras_del_cuerpo": primer_cruce(np.array([-3.5, .45, 0]), punta_asa, triangulos),
    }
    pruebas = {
        "mallas_cerradas_y_orientadas": all(m["aristas_sin_par"] == m["aristas_con_sentido_incorrecto"] == 0
                                           and m["volumen"] > 0 for m in partes.values()),
        "volumen_cuerpo_error_menor_a_0_2_pct": bool(error_vol_pct < .2),
        "anclajes_en_pared": anclajes_en_pared,
        "radio_tubo_constante": error_radio_asa <= 1e-12,
        "fondo_se_esconde_y_reaparece": rayos["fondo_a_la_altura"] < 1 - 1e-6
        and abs(rayos["fondo_desde_arriba"] - 1) <= 1e-6,
        "asa_se_esconde_y_reaparece": rayos["asa_detras_del_cuerpo"] < 1 - 1e-6
        and abs(rayos["asa_por_delante"] - 1) <= 1e-6,
    }
    datos = dict(partes=partes, volumen_cuerpo_teorico=float(vol_teorico), volumen_cuerpo_error_pct=float(error_vol_pct),
                 radio_tubo_error=error_radio_asa, rayos=rayos, pruebas=pruebas)
    (AQUI / "geometria.json").write_text(json.dumps(datos, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                                        encoding="utf-8")
    print(json.dumps(datos, ensure_ascii=False))
    if not all(pruebas.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    examinar()
