"""Modelos 3D del árbol piloto y el ejercicio de flor radial."""
from dataclasses import dataclass
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

from planta_linea_limpia.modelo import Hoja, cuadricula, unitario


@dataclass
class Detalle:
    pieza: int
    puntos: np.ndarray
    grosor: float
    tinta: tuple


@dataclass
class Superficie:
    nombre: str
    familia: str
    malla: tuple
    base: tuple
    borde: tuple


@dataclass
class Figura:
    superficies: list
    detalles: list
    conexiones: list
    anclajes: np.ndarray
    geometria: dict
    centro: tuple
    distancia: float
    focal: float


class Madera:
    def __init__(self, nombre, puntos, radios):
        marcas = np.linspace(0, 1, len(puntos))
        self.nombre = nombre
        self.eje = CubicSpline(marcas, puntos)
        self.radio = PchipInterpolator(marcas, radios)

    def punto(self, u, angulo):
        tangente = unitario(self.eje(u, 1))
        lateral = unitario(np.cross(tangente, [0., 0., 1.]))
        normal = np.cos(angulo)[..., None] * lateral + np.sin(angulo)[..., None] * np.cross(tangente, lateral)
        return self.eje(u) + self.radio(u)[..., None] * normal, normal

    def malla(self):
        u, a = np.meshgrid(np.linspace(0, 1, 22), np.linspace(0, 2 * np.pi, 25), indexing="ij")
        puntos, normales = self.punto(u, a)
        caras, n = cuadricula(puntos, normales)
        tapas, hacia = [], []
        for i, signo in ((0, -1), (-1, 1)):
            aro = puntos[i]
            centro = np.broadcast_to(self.eje(u[i, 0]), aro[:-1].shape)
            tapa = np.stack((centro, aro[:-1], aro[1:]), axis=1)
            tapas.append(tapa)
            hacia.append(np.broadcast_to(signo * unitario(self.eje(u[i, 0], 1)), tapa.shape))
        return np.concatenate((caras, *tapas)), np.concatenate((n, *hacia))

    def superficie(self, color, tinta):
        return Superficie(self.nombre, "madera", self.malla(), color, tinta)

    def corteza(self, id_pieza, rng, cantidad):
        t = np.linspace(0, 1, 26)
        for i in range(cantidad):
            u = rng.uniform(.025, .73) + rng.uniform(.11, .26) * t
            a = 2 * np.pi * i / cantidad + rng.uniform(-.22, .22)
            a = a + .11 * np.sin(4 * t + rng.uniform(0, 6.28)) + rng.uniform(-.20, .20) * t
            puntos, _ = self.punto(u, a)
            tinta = (105, 79, 57) if i % 3 else (219, 186, 141)
            yield Detalle(id_pieza, puntos, (1.05, 1.35, 1.65)[i % 3], tinta)


class Follaje:
    def __init__(self, nombre, centro, radios, giro, semilla):
        self.nombre = nombre
        self.centro = np.array(centro)
        self.radios = np.array(radios)
        c, s = np.cos(np.radians(giro)), np.sin(np.radians(giro))
        self.rotacion = np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))
        rng = np.random.default_rng(semilla)
        self.ejes = unitario(rng.normal(size=(7, 3)))
        self.fase = rng.uniform(0, 2 * np.pi, len(self.ejes))

    def radio(self, direccion):
        ondas = (direccion @ self.ejes.T) * (3.4, 5.2, 7.1, 11.8, 17, 23, 36) + self.fase
        return 1 + np.sin(ondas) @ (.16, .10, .08, .046, .040, .024, .014)

    def punto(self, d):
        local = self.radio(d)[..., None] * d * self.radios
        return self.centro + local @ self.rotacion.T

    def margen(self, punto):
        local = ((punto - self.centro) @ self.rotacion) / self.radios
        return float(self.radio(unitario(local)) - np.linalg.norm(local))

    def superficie(self, rgb):
        a, b = np.meshgrid(np.linspace(0, np.pi, 37), np.linspace(0, 2 * np.pi, 65), indexing="ij")
        d = np.stack((np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)), axis=-1)
        # La normal general de la copa suaviza las lomas pequeñas de su borde.
        normales = unitario(d / self.radios) @ self.rotacion.T
        return Superficie(self.nombre, "follaje", cuadricula(self.punto(d), normales), rgb, (51, 71, 51))

    def hojas(self, id_pieza, rng, cantidad):
        t = np.linspace(0, 1, 21)
        for i in range(cantidad):
            normal = unitario(rng.normal(size=3) + [0., .22, 0.])
            eje = unitario(np.cross(normal, rng.normal(size=3)))
            otro = np.cross(normal, eje)
            trazo = rng.uniform(.09, .235)
            amplitud = rng.uniform(.017, .060)
            cantidad_curvas = int(rng.choice([1, 1, 2, 2, 3]))
            giro = rng.choice([-1, 1])
            for j in range(cantidad_curvas):
                atraso = j * rng.uniform(.07, .115)
                arco = amplitud * np.sin(np.pi * t) ** 1.35 + giro * .044 * t**2
                curva = unitario(normal + (trazo * giro * (t - .50) - atraso)[:, None] * eje
                                 + (j * .060 + arco)[:, None] * otro)
                tinta = (60, 89, 58) if (i + j) % 5 else (221, 220, 157)
                yield Detalle(id_pieza, self.punto(curva), (.72, .90, 1.15, 1.45)[(i + j) % 4], tinta)


def arbol():
    semilla = 3817
    rng = np.random.default_rng(semilla)
    tronco = Madera("tronco", [(0, .034, 0), (-.061, .56, -.018), (.046, 1.14, .04), (.084, 1.73, .09),
                              (.075, 2.24, .04)], [.222, .129, .116, .087, .049])
    ramales = [
        ("rama izquierda", tronco, .49, [(-.40, 1.54, -.095), (-.79, 2.02, -.12)], [.093, .073, .025]),
        ("rama derecha", tronco, .59, [(.43, 1.56, .15), (.70, 2., .16)], [.092, .064, .029]),
        ("rama frontal", tronco, .70, [(.16, 1.78, -.274), (.20, 2.02, -.66)], [.070, .054, .024]),
        ("rama trasera", tronco, .65, [(-.15, 1.68, .35), (-.26, 2.10, .67)], [.075, .057, .022]),
    ]
    madera, uniones = [tronco], []

    def unir(nombre, madre, u, curva, radios):
        rama = Madera(nombre, [madre.eje(u), *curva], radios)
        madera.append(rama)
        uniones.append((madre, u, rama))

    for especificacion in ramales:
        unir(*especificacion)
    unir("horqueta izquierda", madera[1], .60, [(-.54, 1.87, .23), (-.68, 2.36, .32)], [.042, .030, .012])
    unir("horqueta derecha", madera[2], .54, [(.57, 1.86, -.17), (.86, 2.26, -.24)], [.044, .027, .014])
    unir("raíz izquierda", tronco, .10, [(-.20, .099, -.065), (-.37, .025, -.16)], [.095, .067, .018])
    unir("raíz derecha", tronco, .087, [(.18, .112, .055), (.37, .025, .18)], [.085, .062, .016])
    unir("raíz delantera", tronco, .061, [(.056, .12, -.14), (.085, .025, -.29)], [.078, .061, .014])
    copas = [
        ("copa alta", (.015, 2.58, .045), (.79, .57, .60), -15, (149, 173, 105)),
        ("copa izquierda", (-.84, 2.12, -.08), (.53, .29, .42), 12, (119, 157, 105)),
        ("copa derecha", (.72, 2.12, .19), (.55, .39, .46), 15, (115, 151, 92)),
        ("copa frontal", (.22, 2.20, -.67), (.55, .34, .33), -12, (130, 159, 91)),
        ("copa trasera", (-.28, 2.34, .66), (.54, .37, .42), -12, (114, 148, 104)),
        ("copa lateral alta", (-.65, 2.43, .31), (.54, .33, .36), -19, (137, 170, 106)),
        ("copa lateral baja", (.91, 2.32, -.24), (.43, .27, .34), 14, (161, 179, 105)),
    ]
    superficies = [m.superficie((166, 130, 92), (81, 63, 50)) for m in madera]
    detalles = [d for i, m in enumerate(madera) for d in m.corteza(i, rng, (24 if i == 0 else 8))]
    soportes = []
    for i, (datos, soporte) in enumerate(zip(copas, madera[:7], strict=True), start=len(madera)):
        nombre, centro, radios, giro, paleta = datos
        hojas = Follaje(nombre, centro, radios, giro, semilla + i)
        soportes.append(dict(masa=nombre, soporte=soporte.nombre, margen_radial=hojas.margen(soporte.eje(1.))))
        detalles.extend(hojas.hojas(i, rng, 28 if i == len(madera) else 21))
        superficies.append(hojas.superficie(paleta))
    conexiones, margen = [], []
    for madre, u, rama in uniones:
        distancia = float(np.linalg.norm(rama.eje(0.) - madre.eje(u)))
        margen.append(dict(rama=rama.nombre, madre=madre.nombre, margen=float(madre.radio(u) - distancia)))
        conexiones.append((rama.nombre, rama.eje(np.linspace(0, .28, 37))))
    anclajes = np.vstack([m.eje(np.array([0, 1])) for m in madera])
    geometria = dict(semilla=semilla, ramas_y_raices=margen, masas=soportes,
                     radios_masas=[list(datos[2]) for datos in copas])
    return Figura(superficies, detalles, conexiones, anclajes, geometria, (.015, 1.54, .02), 7.5, 1990.)


class Petalo:
    def __init__(self, centro, normal, radial, dimensiones, sector=None):
        self.centro = centro
        self.normal = normal
        self.radial = radial
        self.lado = np.cross(normal, radial)
        self.largo, self.ancho, self.curva, self.balanceo = dimensiones
        self.sector = sector

    def punto(self, u, v):
        campana = np.maximum(0, np.sin(np.pi * u)) ** .58
        campana = np.where((u == 0) | (u == 1), 0, campana)
        avance = .133 + self.largo * u
        lateral = campana * (self.ancho * v * (1 + .13 * u) + self.balanceo * u)
        if self.sector is not None:
            # Acota los hombros antes de que se crucen físicamente con el vecino.
            limite = avance * np.where(lateral >= 0, self.sector[1], self.sector[0])
            libre = .88 * limite
            exceso = np.maximum(0, abs(lateral) - libre)
            cola = limite - libre
            lateral = np.sign(lateral) * (np.minimum(abs(lateral), libre) - cola * np.expm1(-exceso / cola))
        alabeo = self.curva * np.sin(np.pi * u) - .105 * u**2
        alabeo += campana * (.047 * v**2 + self.balanceo * v * (u - .38))
        return (self.centro + avance[..., None] * self.radial + lateral[..., None] * self.lado
                + alabeo[..., None] * self.normal)

    def malla(self):
        rejilla = (1 - np.cos(np.linspace(0, np.pi, 31))) / 2
        u, v = np.meshgrid(rejilla, np.linspace(-1, 1, 11), indexing="ij")
        forma = self.punto(u, v)
        u = np.clip(u, .001, .999)
        a = self.punto(u + .001, v) - self.punto(u - .001, v)
        b = self.punto(u, v + .001) - self.punto(u, v - .001)
        return cuadricula(forma, unitario(np.cross(a, b)))


def flor():
    semilla = 3839
    rng = np.random.default_rng(semilla)
    centro = np.array([.065, 1.47, .045])
    normal = unitario(np.array([.18, 1., -.21]))
    eje = unitario(np.cross(normal, [0., 0., 1.]))
    transversal = np.cross(normal, eje)
    tallo = Madera("tallo", [(0, .027, 0), (-.073, .41, -.046), (-.083, .91, .025), centro],
                    [.029, .022, .019, .028])
    fuente = (76, 102, 65)
    superficies = [tallo.superficie((119, 151, 95), fuente)]
    detalles = list(tallo.corteza(0, rng, 5))
    for i, (fraccion, rumbo, largo, ancho) in enumerate(((.31, [-1., .34, -.32], .48, .17),
                                                        (.47, [1., .29, .24], .56, .18),
                                                        (.61, [-.78, .51, .38], .33, .12)), 1):
        direccion = unitario(np.array(rumbo))
        lado = unitario(np.cross(direccion, [0., 1., 0.]))
        base = tallo.eje(fraccion)
        # Hoja.superficie está expresada en milímetros en la prueba del ficus.
        # Aquí se reutiliza su forma en una escala de mil unidades por metro.
        hoja_mm = Hoja(i, 1000 * base, direccion, lado, np.cross(lado, direccion), 1000 * largo,
                       1000 * ancho, 80., 35., .8 * i)
        malla, normales = hoja_mm.malla()
        superficies.append(Superficie(f"hoja {i}", "hoja", (malla / 1000, -normales), (121, 156, 98), fuente))
        for d in hoja_mm.trazos():
            if d.tipo != "borde" and (d.tipo == "central" or rng.random() < .65):
                detalles.append(Detalle(i, d.puntos / 1000, d.ancho, d.color))

    disco = centro + .041 * normal
    # Esfera aplanada con el color diferencial del disco y el receptáculo.
    a, b = np.meshgrid(np.linspace(0, np.pi, 17), np.linspace(0, 2 * np.pi, 39), indexing="ij")
    xyz = np.stack((np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)), axis=-1)
    base = np.stack((eje, normal, transversal))
    radios = np.array([.188, .073, .183])
    cabeza = cuadricula(disco + (xyz * radios) @ base, unitario(xyz / radios) @ base)
    id_disco = len(superficies)
    superficies.append(Superficie("disco floral", "disco", cabeza, (228, 174, 70), (139, 105, 53)))
    for i in range(53):
        radio = .83 * np.sqrt((.5 + i) / 53)
        giro = i * 2.39996
        t = np.linspace(0, 1, 9)
        x = radio * np.cos(giro) + rng.uniform(.024, .061) * (t - .5)
        z = radio * np.sin(giro) + .015 * np.sin(np.pi * t)
        y = np.sqrt(1 - x*x - z*z)
        puntos = disco + (np.column_stack((x, y, z)) * radios) @ base
        detalles.append(Detalle(id_disco, puntos, .78 + .11 * (i % 4), (164, 111, 48)))

    # Los sépalos son lengüetas curvadas que nacen bajo el disco.
    for i in range(6):
        angulo = .16 + 2 * np.pi * i / 6
        r = np.cos(angulo) * eje + np.sin(angulo) * transversal
        sepalo = Petalo(centro - .025 * normal - .114 * r, normal, r, (.239, .047, .024, .014))
        superficies.append(Superficie(f"sépalo {i+1}", "hoja", sepalo.malla(), (117, 146, 90), fuente))

    bases, puntas, petalos = [], [], []
    angulos = 2 * np.pi * np.arange(14) / 14 + rng.uniform(-.060, .060, 14)
    separaciones = np.diff(np.r_[angulos, angulos[0] + 2 * np.pi])
    for i, giro in enumerate(angulos):
        r = np.cos(giro) * eje + np.sin(giro) * transversal
        dimensiones = (rng.uniform(.52, .67), rng.uniform(.080, .110), rng.uniform(.040, .096), rng.uniform(-.080, .080))
        sector = np.tan(.485 * separaciones[[i - 1, i]])
        petalo = Petalo(disco + (.008 if i % 2 else -.008) * normal, normal, r, dimensiones, sector)
        nombre = f"pétalo {i+1:02d}"
        malla = petalo.malla()
        id_pieza = len(superficies)
        paleta = ((247, 239, 209), (243, 234, 209), (252, 245, 223), (240, 234, 215))
        superficies.append(Superficie(nombre, "pétalo", malla, paleta[i % 4], (143, 117, 104)))
        bases.append(petalo.punto(np.array(0.), np.array(0.)))
        puntas.append(petalo.punto(np.array(1.), np.array(0.)))
        petalos.append(id_pieza)
        for j, v in enumerate((-.41, .04, .43)):
            u = np.linspace(.15 + .08 * j, .68 + .091 * (i % 3), 29)
            xy = petalo.punto(u, v * np.sin(2.25 * u))
            detalles.append(Detalle(id_pieza, xy, (.70, .99, .76)[j], (174, 150, 136)))

    bases, puntas = np.array(bases), np.array(puntas)
    local = (bases - disco) @ base.T
    radio_base_normalizado = np.linalg.norm(local / radios, axis=1)
    angulo = lambda p: np.arctan2((p - disco) @ transversal, (p - disco) @ eje)
    error_angular = np.abs(np.angle(np.exp(1j * (angulo(bases) - angulo(puntas)))))
    geometria = dict(semilla=semilla, ids_petalos=petalos, bases=bases.tolist(), puntas=puntas.tolist(),
                     radio_base_max=float(radio_base_normalizado.max()),
                     desvio_angular_grados=float(np.degrees(error_angular.max())), normal_flor=normal.tolist(),
                     mismo_orden=bool(np.array_equal(np.argsort(angulo(bases)), np.argsort(angulo(puntas)))))
    return Figura(superficies, detalles, [], np.vstack((bases, puntas)), geometria, (.01, .98, .015), 4.65, 1840.)
