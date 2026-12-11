"""Geometría en centímetros y poses de un cepillo con cerdas flexibles."""
from collections import defaultdict
from dataclasses import dataclass

import numpy as np
from scipy.interpolate import PchipInterpolator


PASOS = 48
NODOS, PESOS = np.polynomial.legendre.leggauss(32)
NODOS, PESOS = (NODOS + 1) / 2, PESOS / 2
FINAL = 4.25
BAJA, IDA, GIRO, VUELTA, SUBE, REPOSO = .25, .83, 1.92, 3.00, 3.62, 3.54
ALTURA_BAJA, ALTURA_ALTA = 1.21, 2.75
RECORRIDO = (-2.8, 2.8)


def suavizar(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def perfil_angular(u):
    return u * (2 - u)


def descenso(largo, angulo):
    return largo * (np.cos(angulo[..., None] * perfil_angular(NODOS)) @ PESOS)


def angulo_de_contacto(largo, altura, radio):
    necesita = altura < largo + radio
    menor, mayor = np.zeros_like(largo), np.full_like(largo, np.pi / 2)
    if np.any(descenso(largo, mayor) > altura - radio):
        raise ValueError("El cepillo baja demasiado para el arco de las cerdas.")
    for _ in range(46):
        medio = (menor + mayor) / 2
        falta = descenso(largo, medio) > altura - radio
        menor = np.where(falta, medio, menor)
        mayor = np.where(falta, mayor, medio)
    return np.where(necesita, (menor + mayor) / 2, 0.)


@dataclass(frozen=True)
class Pose:
    x: float
    altura: float
    cerdas: np.ndarray
    angulo: np.ndarray
    fase: str


class Cepillo:
    def __init__(self, guion):
        p = guion["parametros"]
        perfil = np.asarray(p["perfil_longitudinal"], dtype=float)
        self.raices = np.asarray(p["raices"], dtype=float)
        self.largos = np.asarray(p["largos"], dtype=float)
        self.radio = float(p["radio_cerda"])
        if (perfil.ndim != 2 or perfil.shape[1] != 4 or not 4 <= len(perfil) <= 30
                or not np.isfinite(perfil).all() or np.any(np.diff(perfil[:, 0]) <= 0)
                or np.any(perfil[:, 2:] <= 0) or np.max(np.abs(perfil)) > 30
                or len(self.largos) < 2 or len(self.largos) > 36
                or self.raices.shape != (len(self.largos), 2) or not np.isfinite(self.raices).all()
                or not np.isfinite(self.largos).all() or np.any(self.largos <= 0)
                or not 0 < self.radio < .1):
            raise ValueError("Revisa el perfil, las raíces, el largo y el radio de las cerdas.")
        self.anclas = np.column_stack((self.raices[:, 0], np.zeros(len(self.raices)), self.raices[:, 1]))
        self.vertices, self.caras = self.malla(perfil)
        asociadas = defaultdict(list)
        for i, (a, b, c) in enumerate(self.caras):
            for p, q in ((a, b), (b, c), (c, a)):
                asociadas[tuple(sorted((p, q)))].append(i)
        self.aristas = np.array(sorted(asociadas))
        if any(len(v) != 2 for v in asociadas.values()):
            raise ValueError("La malla rígida del cepillo debe estar cerrada.")
        self.pares = np.array([asociadas[tuple(a)] for a in self.aristas])
        a, b, c = self.vertices[self.caras].transpose(1, 0, 2)
        self.normales = np.cross(b - a, c - a)

    @staticmethod
    def malla(perfil):
        x = np.sort(np.r_[perfil[:, 0], np.linspace(perfil[0, 0], perfil[-1, 0], 47)])
        x = x[np.r_[True, np.diff(x) > 1e-10]]
        altura, vertical, ancho = PchipInterpolator(perfil[:, 0], perfil[:, 1:])(x).T
        lado = 24
        vuelta = np.arange(lado) * 2 * np.pi / lado
        seno, coseno = np.sin(vuelta), np.cos(vuelta)
        y = altura[:, None] + vertical[:, None] * np.sign(coseno) * np.abs(coseno) ** .56
        z = ancho[:, None] * np.sign(seno) * np.abs(seno) ** .56
        vertices = np.stack((np.broadcast_to(x[:, None], y.shape), y, z), axis=-1).reshape(-1, 3)
        vertices = np.vstack((vertices, [x[0], altura[0], 0], [x[-1], altura[-1], 0]))
        caras = []
        for i in range(len(x) - 1):
            for j in range(lado):
                a, b = i * lado + j, i * lado + (j + 1) % lado
                caras.extend(((a, b, b + lado), (a, b + lado, a + lado)))
        base = (len(x) - 1) * lado
        for j in range(lado):
            k = (j + 1) % lado
            caras.extend(((len(vertices) - 2, k, j), (len(vertices) - 1, base + j, base + k)))
        return vertices, np.asarray(caras)

    def curvas(self, alpha, rumbo):
        # Cuadratura por segmento sobre tangentes de largo unitario.
        u = (np.arange(PASOS)[:, None] + NODOS) / PASOS
        theta = alpha[:, None, None] * perfil_angular(u)
        avance = (np.sin(theta) @ PESOS) * self.largos[:, None] / PASOS
        baja = (np.cos(theta) @ PESOS) * self.largos[:, None] / PASOS
        deltas = np.stack((avance * np.cos(rumbo[:, None]), -baja,
                           avance * np.sin(rumbo[:, None])), axis=-1)
        puntos = np.concatenate((np.zeros((len(alpha), 1, 3)), np.cumsum(deltas, axis=1)), axis=1)
        return self.anclas[:, None, :] + puntos

    def pose(self, t):
        inicio, fin = RECORRIDO
        x = inicio + (fin - inicio) * (suavizar((t - IDA) / (GIRO - IDA)) - suavizar((t - GIRO) / (VUELTA - GIRO)))
        altura = ALTURA_ALTA - (ALTURA_ALTA - ALTURA_BAJA) * (
            suavizar((t - BAJA) / (IDA - BAJA)) - suavizar((t - VUELTA) / (SUBE - VUELTA)))
        contacto = angulo_de_contacto(self.largos, altura, self.radio)
        tope = angulo_de_contacto(self.largos, ALTURA_BAJA, self.radio)
        relaja = 1 - suavizar((t - VUELTA) / (REPOSO - VUELTA))
        alpha = np.maximum(contacto, tope * relaja) if t >= VUELTA else contacto
        # Cada fila gira hacia su lado. La curva tarda un poco en seguir al mango.
        cambio = suavizar((t - GIRO + .03 - .012 * self.raices[:, 0]) / .31)
        rumbo = np.sign(self.raices[:, 1]) * ((np.pi - .08) * (1 - cambio) + .08 * cambio)
        fase = next((nombre for limite, nombre in ((BAJA, "Suspendido"), (IDA, "Bajada"),
                      (GIRO, "Ida"), (GIRO + .34, "Cambio de sentido"), (VUELTA, "Vuelta"),
                      (SUBE, "Despegue")) if t < limite), "Reposo")
        cerdas = self.curvas(alpha, rumbo) + [x, altura, 0]
        return Pose(float(x), float(altura), cerdas, alpha, fase)

    def recto(self):
        angulos = np.zeros_like(self.largos)
        return Pose(0., 0., self.curvas(angulos, angulos), angulos, "Cepillo en reposo")
