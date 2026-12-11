"""Construcción parametrizada de la taza hueca de T22."""
from dataclasses import dataclass

import numpy as np

from geometria import N_CIRCULO_ASA, N_CUERPO, N_TRAMOS_ASA, cerrar_anillos, medir_malla


@dataclass(frozen=True)
class Asa:
    centro_x: float
    centro_y: float
    radio_horizontal: float
    radio_vertical: float
    radio_tubo: float
    inclinacion_x: float = 0.0

    def eje_y_normal(self, t):
        rx, ry = self.radio_horizontal, self.radio_vertical
        cos, sen = np.cos(t), np.sin(t)
        cero = np.zeros_like(t)
        centros = np.column_stack((self.centro_x + rx * cos + self.inclinacion_x * sen,
                                    self.centro_y + ry * sen, cero))
        normales = np.column_stack((ry * cos, rx * sen - self.inclinacion_x * cos, cero))
        normales /= np.linalg.norm(normales, axis=1, keepdims=True)
        return centros, normales


@dataclass(frozen=True)
class Taza:
    alto: float
    radio_exterior: float
    radio_interior: float
    fondo: float
    asa: Asa
    radio_base_exterior: float | None = None
    radio_base_interior: float | None = None

    @property
    def base_exterior(self):
        return self.radio_exterior if self.radio_base_exterior is None else self.radio_base_exterior

    @property
    def base_interior(self):
        return self.radio_interior if self.radio_base_interior is None else self.radio_base_interior

    def radio_en_altura(self, y, interior=False):
        if interior:
            avance = (y - self.fondo) / (self.alto - self.fondo)
            return self.base_interior + (self.radio_interior - self.base_interior) * avance
        return self.base_exterior + (self.radio_exterior - self.base_exterior) * y / self.alto

    @classmethod
    def desde_guion(cls, guion):
        if (guion["version"] != 1 or guion["unidad"] != "mm"
                or guion["constructor"] not in ("taza_cilindrica_asa_eliptica", "taza_perfil_asa_eliptica")):
            raise ValueError("El guion debe describir una taza con asa elíptica en milímetros.")
        parametros = dict(guion["parametros"])
        asa = Asa(**parametros.pop("asa"))
        taza = cls(**parametros, asa=asa)
        valores = [*parametros.values(), asa.centro_x, asa.centro_y, asa.radio_horizontal,
                   asa.radio_vertical, asa.radio_tubo]
        if not all(type(v) in (int, float) and np.isfinite(v) and 0 < v <= 1000 for v in valores):
            raise ValueError("Usa medidas positivas de hasta 1000 mm.")
        if (type(asa.inclinacion_x) not in (int, float) or not np.isfinite(asa.inclinacion_x)
                or abs(asa.inclinacion_x) > 1000):
            raise ValueError("La inclinación del asa debe estar entre −1000 y 1000 mm.")
        if (taza.radio_interior >= taza.radio_exterior or taza.fondo >= taza.alto
                or taza.base_interior >= taza.radio_en_altura(taza.fondo)):
            raise ValueError("El hueco debe caber dentro del cuerpo.")
        for extremo in (-1, 1):
            x = asa.centro_x + extremo * asa.inclinacion_x
            y = asa.centro_y + extremo * asa.radio_vertical
            bajo, alto = y - asa.radio_tubo, y + asa.radio_tubo
            interior = max(taza.radio_en_altura(h, interior=True) for h in (bajo, alto))
            exterior = min(taza.radio_en_altura(h) for h in (bajo, alto))
            if (not taza.fondo < bajo < alto < taza.alto
                    or x <= interior or np.hypot(x, asa.radio_tubo) >= exterior):
                raise ValueError("Los anclajes del asa deben quedar dentro de la pared.")
        mayor, menor = np.linalg.svd([[asa.radio_horizontal, asa.inclinacion_x], [0., asa.radio_vertical]],
                                     compute_uv=False)
        if (asa.radio_tubo >= menor ** 2 / mayor
                or asa.centro_x + asa.radio_horizontal <= taza.radio_en_altura(asa.centro_y)):
            raise ValueError("El asa debe asomar por fuera y conservar un radio de tubo menor a su curvatura.")
        return taza

    def anillos(self, n):
        t = np.arange(n) * (2 * np.pi / n)
        perfil = ((self.base_exterior, 0), (self.radio_exterior, self.alto),
                  (self.radio_interior, self.alto), (self.base_interior, self.fondo))
        return np.array([np.column_stack((r * np.cos(t), np.full(n, y), r * np.sin(t))) for r, y in perfil])

    def mallas(self):
        asa = self.asa
        centros, normales = asa.eje_y_normal(np.linspace(-np.pi / 2, np.pi / 2, N_TRAMOS_ASA + 1))
        alfa = np.arange(N_CIRCULO_ASA) * (2 * np.pi / N_CIRCULO_ASA)
        tubo = centros[:, None, :] + asa.radio_tubo * (
            np.cos(alfa)[None, :, None] * normales[:, None, :] + np.sin(alfa)[None, :, None] * [0, 0, 1]
        )
        return (cerrar_anillos(self.anillos(N_CUERPO), [[0, 0, 0], [0, self.fondo, 0]]),
                cerrar_anillos(tubo, centros[[0, -1]]))

    def examinar_malla(self, mallas):
        cuerpo, asa = (medir_malla(malla) for malla in mallas)
        def volumen_tronco(base, borde, alto):
            return np.pi * alto * (base ** 2 + base * borde + borde ** 2) / 3

        volumen_hueco = volumen_tronco(self.base_interior, self.radio_interior, self.alto - self.fondo)
        volumen_cuerpo = volumen_tronco(self.base_exterior, self.radio_exterior, self.alto) - volumen_hueco
        error = 100 * abs(cuerpo["volumen"] - volumen_cuerpo) / volumen_cuerpo
        cerradas = all(m["aristas_sin_par"] == m["aristas_con_sentido_incorrecto"] == 0
                       and m["volumen"] > 0 for m in (cuerpo, asa))
        return dict(cuerpo=cuerpo, asa=asa, mallas_cerradas_y_orientadas=cerradas,
                    volumen_hueco_ml=volumen_hueco / 1000, error_volumen_cuerpo_pct=error)

    def guias(self, ojo):
        cuerpo = []
        for nombre, p in zip(("base", "borde_exterior", "borde_interior", "fondo"), self.anillos(144), strict=True):
            if nombre != "fondo" or ojo[1] > self.alto:
                cuerpo.append((nombre, np.vstack((p, p[:1])), "elipse", True))
        distancia = np.hypot(ojo[0], ojo[2])
        # El radio del perfil a la altura del ojo determina la tangencia del cono truncado.
        radio_tangente = self.radio_en_altura(ojo[1])
        if distancia > abs(radio_tangente):
            eje = np.arctan2(ojo[2], ojo[0])
            apertura = np.arccos(radio_tangente / distancia)
            for j, t in enumerate((eje + apertura, eje - apertura), 1):
                x, z = np.cos(t), np.sin(t)
                extremos = np.array([[self.base_exterior * x, 0, self.base_exterior * z],
                                     [self.radio_exterior * x, self.alto, self.radio_exterior * z]])
                cuerpo.append((f"lado_{j}", extremos, "silueta", False))

        asa = self.asa
        centros, normales = asa.eje_y_normal(np.linspace(-np.pi / 2, np.pi / 2, 145))
        hacia_ojo = ojo - centros
        n = np.einsum("ij,ij->i", hacia_ojo, normales)
        z = hacia_ojo[:, 2]
        fase = np.arctan2(z, n)
        largo = np.hypot(n, z)
        apertura = np.arccos(asa.radio_tubo / np.maximum(largo, asa.radio_tubo))
        # Los puntos sin tangente aparecen si el ojo entra en el radio de la sección.
        validos = np.flatnonzero(np.diff(np.r_[False, largo > asa.radio_tubo, False])).reshape(-1, 2)
        curvas = []
        for j, q in enumerate((fase + apertura, fase - apertura), 1):
            p = centros + asa.radio_tubo * (np.cos(q)[:, None] * normales + np.sin(q)[:, None] * [0, 0, 1])
            for k, (a, b) in enumerate(validos, 1):
                if b - a >= 2:
                    curvas.append((f"asa_{j}_{k}", p[a:b], "silueta", False))
        return cuerpo, curvas
