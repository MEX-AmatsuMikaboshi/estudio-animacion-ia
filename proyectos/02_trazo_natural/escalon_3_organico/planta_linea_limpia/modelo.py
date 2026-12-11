"""Construcción de una planta inspirada en el ficus. Coordenadas en milímetros."""
from dataclasses import dataclass

import numpy as np
from scipy.interpolate import CubicSpline


MADERA, MACETA, TIERRA, PRIMERA_HOJA = range(4)
GROSORES = (.45, .60, .75, .90, 1.15, 1.40)
HOJA_PRUEBA = 3


def unitario(vector):
    return vector / np.maximum(np.linalg.norm(vector, axis=-1, keepdims=True), 1e-12)


@dataclass(frozen=True)
class Trazo:
    nombre: str
    pieza: int
    tipo: str
    puntos: np.ndarray
    ancho: float
    color: tuple
    cerrado: bool = False
    prueba: bool = False


@dataclass(frozen=True)
class Tubo:
    nombre: str
    eje: CubicSpline
    radio_inicio: float
    radio_fin: float

    @classmethod
    def crear(cls, nombre, puntos, radios):
        return cls(nombre, CubicSpline(np.linspace(0, 1, len(puntos)), puntos), *radios)

    def radio(self, u):
        return self.radio_inicio * (1 - u) + self.radio_fin * u

    def malla(self):
        u = np.linspace(0, 1, 19)
        tangente = unitario(self.eje(u, 1))
        referencia = np.eye(3)[np.argmin(abs(tangente.mean(0)))]
        a = unitario(np.cross(tangente, referencia))
        b = np.cross(tangente, a)
        t = np.linspace(0, 2 * np.pi, 21)
        n = a[:, None] * np.cos(t)[None, :, None] + b[:, None] * np.sin(t)[None, :, None]
        centro = self.eje(u)
        anillos = centro[:, None] + n * self.radio(u)[:, None, None]
        caras, normales = cuadricula(anillos, n)
        # En los extremos queda un cierre, incluso si otra pieza cubre la unión.
        tapas = []
        for k in (0, -1):
            aro = anillos[k]
            c = np.repeat(centro[k][None], len(aro) - 1, axis=0)
            tapas.append(np.stack((c, aro[:-1], aro[1:]), axis=1))
        return (np.concatenate((caras, *tapas)),
                np.concatenate((normales, np.broadcast_to(-tangente[0], tapas[0].shape),
                                np.broadcast_to(tangente[-1], tapas[1].shape))))


@dataclass(frozen=True)
class Hoja:
    pieza: int
    base: np.ndarray
    eje: np.ndarray
    lado: np.ndarray
    normal: np.ndarray
    largo: float
    ancho: float
    arco: float
    caida: float
    fase: float

    def superficie(self, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        campana = np.maximum(0, np.sin(np.pi * u)) ** .83
        campana = np.where((u == 0) | (u == 1), 0, campana)
        curvatura = self.arco * np.sin(np.pi * u) - self.caida * u**2
        desvio = 4.1 * np.sin(np.pi * u) * np.sin(self.fase + 4.5 * u)
        ancho = (self.ancho / 2 * campana * (1.12 - .38 * u) *
                 (1 + .065 * v * np.cos(5 * u + self.fase) + .035 * np.sin(17 * u + v)))
        alabeo = (-.084 * self.ancho * campana * v**2 +
                  2.7 * campana * v**3 * np.sin(15 * u + self.fase + v))
        return (self.base + (self.largo * u)[..., None] * self.eje +
                (desvio + v * ancho)[..., None] * self.lado + (curvatura + alabeo)[..., None] * self.normal)

    def normales(self, u, v):
        u = np.clip(u, .0001, .9999)
        du = self.superficie(u + .0001, v) - self.superficie(u - .0001, v)
        dv = self.superficie(u, v + .0001) - self.superficie(u, v - .0001)
        return unitario(np.cross(du, dv))

    def malla(self):
        # La separación angular concentra vértices en las puntas redondeadas.
        u = (1 - np.cos(np.linspace(0, np.pi, 41))) / 2
        u, v = np.meshgrid(u, np.linspace(-1, 1, 11), indexing="ij")
        return cuadricula(self.superficie(u, v), self.normales(u, v))

    def trazos(self):
        nombre = f"hoja_{self.pieza - PRIMERA_HOJA + 1:02}"
        t = (1 - np.cos(np.linspace(0, np.pi, 81))) / 2
        borde = np.vstack((self.superficie(t, 1), self.superficie(t[-2::-1], -1)))
        yield Trazo(nombre + ".borde", self.pieza, "borde", borde, 2.25, (40, 60, 47), True)
        yield Trazo(nombre + ".central", self.pieza, "central", self.superficie(t, 0), 1.80, (64, 88, 54))
        rng = np.random.default_rng(3800 + self.pieza)
        for i, base in enumerate((.14, .25, .36, .47, .58, .69)):
            for lado in (-1, 1):
                u0 = base + rng.uniform(-.017, .017)
                u = u0 + rng.uniform(.095, .161) * (.42 * t + .58 * t**2)
                v = lado * rng.uniform(.80, .94) * np.sin(t * (np.pi / 2)) ** 1.06
                prueba = self.pieza == PRIMERA_HOJA + HOJA_PRUEBA
                ancho = GROSORES[i if lado == 1 else (i + 3) % len(GROSORES)] if prueba else rng.uniform(.68, 1.14)
                yield Trazo(f"{nombre}.lateral_{i + 1}_{'a' if lado == 1 else 'b'}", self.pieza, "lateral",
                            self.superficie(u, v), ancho, (66, 91, 58), prueba=prueba)


def cuadricula(puntos, normales):
    def triangulos(m):
        a, b, c, d = m[:-1, :-1], m[1:, :-1], m[1:, 1:], m[:-1, 1:]
        return np.stack((np.stack((a, b, d), axis=-2), np.stack((b, c, d), axis=-2)), axis=-3).reshape(-1, 3, 3)

    caras, n = triangulos(puntos), triangulos(normales)
    validas = np.linalg.norm(np.cross(caras[:, 1] - caras[:, 0], caras[:, 2] - caras[:, 0]), axis=1) > 1e-9
    return caras[validas], n[validas]


def aro(radio, y, t):
    return np.stack((radio * np.cos(t), np.broadcast_to(y, t.shape), radio * np.sin(t)), axis=-1)


def revolucion(perfil, normales):
    t = np.linspace(0, 2 * np.pi, 121)[None, :]
    radio, y = np.asarray(perfil, float).T[:, :, None]
    t = np.broadcast_to(t, (len(radio), t.shape[-1]))
    puntos = aro(radio, y, t)
    n, ny = np.asarray(normales, float).T[:, :, None]
    return cuadricula(puntos, unitario(aro(n, ny, t)))


def construir():
    tallo = Tubo.crear("tallo", [(2, 124, -2), (-5, 235, 7), (8, 353, 3), (2, 470, -11),
                                (27, 593, 10)], (12.4, 3.0))
    nacimiento = tallo.eje(.41)
    rama = Tubo.crear("rama", [nacimiento, nacimiento + [-46, 43, 22], (-103, 397, 45)], (7.1, 2.0))
    tubos = [tallo, rama]
    uniones = [(tallo, .41, rama)]
    hojitas = []
    # Cada fila fija la altura, dirección, inclinación, giro, largo y ancho de una hoja.
    disposicion = [
        (tallo, .19,   19, -16,  20, 206,  99),
        (tallo, .29,  202, -19, -24, 214, 107),
        (tallo, .39,  306,  -3,  17, 181,  95),
        (tallo, .53,  153,  11, -21, 226, 116),
        (tallo, .63,   36,   7,  28, 207,  97),
        (tallo, .74,  229,  13,  20, 191,  84),
        (tallo, .84,  333,  23, -22, 185,  88),
        (tallo, .94,  105,  39,  23, 162,  71),
        (rama,  .59,  178, -10,  16, 187,  89),
        (rama,  .90,  105,  16, -15, 152,  76),
    ]
    for i, (soporte, u, giro, alza, torsion, largo, ancho) in enumerate(disposicion):
        g, a, t = np.radians((giro, alza, torsion))
        horizontal = np.array([np.cos(g), 0, np.sin(g)])
        eje = np.cos(a) * horizontal + [0, np.sin(a), 0]
        lateral = np.cross([0, 1, 0], horizontal)
        arriba = np.cross(eje, lateral)
        lado = lateral * np.cos(t) + arriba * np.sin(t)
        normal = np.cross(eje, lado)
        anclaje = soporte.eje(u)
        base = anclaje + horizontal * (34 + 3 * (i % 4)) + [0, 8 + 4 * (i % 3), 0]
        hoja = Hoja(PRIMERA_HOJA + i, base, eje, lado, normal, largo, ancho,
                    12 + 2 * (i % 3), 11 + 5 * ((i + 2) % 4), i * 2.39996)
        # El pecíolo entra en la lámina. El penúltimo punto pasa por su base.
        final = hoja.superficie(.025, 0) - normal * .45
        peciolo = Tubo.crear(f"peciolo_{i + 1:02}", [anclaje, (anclaje + base) / 2 + [0, 4.2, 0], base, final],
                             (3.5 - .10 * i, .80))
        tubos.append(peciolo)
        uniones.append((soporte, u, peciolo))
        hojitas.append(hoja)

    perfil = [(0, 0), (72, 0), (77, 4), (81, 14), (96, 119), (101, 123), (104, 130), (104, 140),
              (101, 145), (96, 147), (90, 146), (87, 142), (87, 130), (70, 22), (0, 20)]
    normales = [(0, -1), (0, -1), (.6, -.8), (1, -.2), (1, -.15), (.9, -.4), (1, 0), (1, .1),
                (.7, .65), (.1, 1), (-.6, .8), (-1, .15), (-1, -.16), (-.9, .3), (0, 1)]
    recipiente = revolucion(perfil, normales)
    tierra = revolucion([(0, 133), (52, 132), (87.7, 131)], [(0, 1)] * 3)
    t = np.linspace(0, 2 * np.pi, 230)
    aros = [Trazo("maceta.labio", MACETA, "aro", aro(96, 147, t), 2.40, (115, 69, 51), True),
            Trazo("maceta.escalon", MACETA, "aro", aro(101, 123, t), 1.50, (136, 79, 57), True)]
    return tubos, hojitas, uniones, recipiente, tierra, aros
