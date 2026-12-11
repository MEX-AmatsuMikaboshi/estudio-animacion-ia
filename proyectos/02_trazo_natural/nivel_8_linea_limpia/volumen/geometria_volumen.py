"""Perfiles con radio y contornos visibles de las piezas de T41."""
import numpy as np

from construir_cocina import Malla
from cubiertos import cadenas
from ensambles import giro_y
from geometria import Malla as MallaIndexada, medir_malla
from profundidad import Guia
from taza.generar import Taza


RADIO_LABIO_EXTERIOR = 2.4
RADIO_LABIO_INTERIOR = 2.0
RADIO_PIE = 2.2


def filete(anterior, esquina, siguiente, radio):
    """Arco circular tangente a los dos segmentos que llegan al vértice."""
    esquina = np.asarray(esquina, dtype=float)
    a, b = anterior - esquina, siguiente - esquina
    a /= np.linalg.norm(a)
    b /= np.linalg.norm(b)
    angulo = np.arccos(np.clip(a @ b, -1, 1))
    bisectriz = (a + b) / np.linalg.norm(a + b)
    centro = esquina + radio / np.sin(angulo/2) * bisectriz
    retiro = radio / np.tan(angulo/2)
    bordes = np.array([esquina + retiro*a, esquina + retiro*b]) - centro
    fase = np.arctan2(bordes[:, 1], bordes[:, 0])
    arco = (fase[1] - fase[0] + np.pi) % (2*np.pi) - np.pi
    t = np.linspace(fase[0], fase[0]+arco, 7)
    return centro + radio * np.column_stack([np.cos(t), np.sin(t)]), centro


class TazaRedonda(Taza):
    def perfil_curvo(self):
        p = np.array([[0., 0.], [self.base_exterior, 0.], [self.radio_exterior, self.alto],
                      [self.radio_interior, self.alto], [self.base_interior, self.fondo]])
        espesor = self.radio_exterior - self.radio_interior
        # La misma receta admite las paredes más delgadas de las variantes del catálogo.
        radios = [RADIO_PIE, min(RADIO_LABIO_EXTERIOR, .42*espesor),
                 min(RADIO_LABIO_INTERIOR, .42*espesor)]
        curvas, centros = zip(*(filete(*p[i:i+3], radio) for i, radio in enumerate(radios)), strict=True)
        if curvas[1][-1, 0] <= curvas[2][0, 0]:
            raise ValueError("Los dos radios del labio se superponen.")
        return curvas, centros

    def anillos(self, n):
        curvas, _ = self.perfil_curvo()
        perfil = np.vstack((*curvas, [self.base_interior, self.fondo]))
        t = np.arange(n) * (2*np.pi/n)
        r, y = perfil.T[:, :, None]
        return np.stack((r*np.cos(t), np.broadcast_to(y, (len(r), n)), r*np.sin(t)), axis=2)

    def medir_radios(self):
        curvas, centros = self.perfil_curvo()
        return {k: dict(radio_mm=float(r.mean()), variacion_mm=float(np.ptp(r)))
                for k, r in zip(("pie", "labio_exterior", "labio_interior"),
                                (np.linalg.norm(c - o, axis=1) for c, o in zip(curvas, centros, strict=True)),
                                strict=True)}


class Silueta:
    def __init__(self, vertices, caras):
        self.vertices = vertices
        a, b, c = vertices[caras].transpose(1, 0, 2)
        self.origen = a
        self.normales = np.cross(b-a, c-a)
        lados = np.sort(np.concatenate((caras[:, [0, 1]], caras[:, [1, 2]], caras[:, [2, 0]])), axis=1)
        orden = np.lexsort((lados[:, 1], lados[:, 0]))
        pareja = lados[orden].reshape(-1, 2, 2)
        if np.any(pareja[:, 0] != pareja[:, 1]):
            raise ValueError("La malla debe estar cerrada antes de buscar sus contornos.")
        self.aristas = pareja[:, 0]
        self.caras_vecinas = (orden % len(caras)).reshape(-1, 2)

    def guias(self, vista):
        frente = np.einsum("ij,ij->i", self.normales, vista.ojo - self.origen) > 0
        a, b = self.caras_vecinas.T
        for i, cadena in enumerate(cadenas(self.aristas[frente[a] != frente[b]])):
            yield Guia(self.vertices[cadena], "silueta", f"contorno_{i}", cadena[0] == cadena[-1])


def taza_redonda(guion, nombre, xz, y, giro, escala):
    modelo = TazaRedonda.desde_guion(guion)
    asa_original = Taza.desde_guion(guion)
    rot = giro_y(giro)
    delta = np.array([xz[0], y, xz[1]])

    def mundo(p):
        return (p @ rot.T + delta) / escala

    cuerpo, asa = modelo.mallas()
    silueta = Silueta(mundo(cuerpo.vertices), cuerpo.caras)
    # Los filos internos finos señalan el cambio de curvatura cercano a la pared.
    curvas, _ = modelo.perfil_curvo()
    def guias_cuerpo(vista):
        yield from silueta.guias(vista)
        ojo = (vista.ojo * escala - delta) @ rot
        if ojo[1] > modelo.alto:
            eje = np.arctan2(ojo[2], ojo[0])
            r, h = curvas[2][2]
            t = eje + np.linspace(1.68, 4.63, 68)
            puntos = np.column_stack([r*np.cos(t), np.full_like(t, h), r*np.sin(t)])
            yield Guia(mundo(puntos), "elipse", "labio_interior", False)
            r, h = curvas[1][0]
            t = eje + np.linspace(-.84, .76, 40)
            puntos = np.column_stack([r*np.cos(t), np.full_like(t, h), r*np.sin(t)])
            yield Guia(mundo(puntos), "elipse", "labio_reflejo", False)

    def guias_asa(vista):
        ojo = (vista.ojo * escala - delta) @ rot
        for etiqueta, puntos, sub, cerrada in asa_original.guias(ojo)[1]:
            yield Guia(mundo(puntos), sub, etiqueta, cerrada)

    piezas = [Malla(nombre+"_"+parte, mundo(m.vertices), mundo(m.triangulos), guias)
              for parte, m, guias in (("cuerpo", cuerpo, guias_cuerpo), ("asa", asa, guias_asa))]
    medidas = dict(radios=modelo.medir_radios(), cuerpo=medir_malla(cuerpo), asa=medir_malla(asa))
    for k in ("cuerpo", "asa"):
        m = medidas[k]
        if m["aristas_sin_par"] or m["aristas_con_sentido_incorrecto"] or m["volumen"] <= 0:
            raise ValueError(f"La taza tiene una malla abierta en {k}.")
    return piezas, medidas


def malla_con_guia(nombre, vertices, caras):
    silueta = Silueta(vertices, caras)
    return Malla(nombre, vertices, vertices[caras], silueta.guias)


def caja_redonda(caja, radio, escala, detalles=()):
    """Redondea los doce cantos dentro de los límites de la caja original."""
    giro, centro = giro_y(caja.pieza.giro), caja.pieza.centro
    local = (caja.vertices - centro) @ giro
    mitad = local.max(axis=0)
    r = float(radio) / escala
    if not 0 < r < mitad.min():
        raise ValueError(f"Radio inválido para {caja.pieza.nombre}.")
    nucleo = mitad - r
    vertices, caras, registro = [], [], {}
    grilla = [np.r_[-m, -n-.5*r, -n, n, n+.5*r, m] for m, n in zip(mitad, nucleo, strict=True)]
    for eje in range(3):
        i, j = (eje+1) % 3, (eje+2) % 3
        for lado, val in ((-1, -mitad[eje]), (1, mitad[eje])):
            indice = np.zeros((6, 6), dtype=int)
            for a, x in enumerate(grilla[i]):
                for b, y in enumerate(grilla[j]):
                    p = np.zeros(3)
                    p[eje], p[i], p[j] = val, x, y
                    clave = tuple(p)
                    if clave not in registro:
                        base = np.clip(p, -nucleo, nucleo)
                        delta = p - base
                        registro[clave] = len(vertices)
                        vertices.append(base + r*delta/np.linalg.norm(delta))
                    indice[a, b] = registro[clave]
            for a in range(5):
                for b in range(5):
                    a0, a1, a2, a3 = indice[a, b], indice[a+1, b], indice[a+1, b+1], indice[a, b+1]
                    tira = ((a0, a1, a2), (a0, a2, a3))
                    caras.extend(tira if lado > 0 else (t[::-1] for t in tira))
    malla = MallaIndexada(np.asarray(vertices) @ giro.T + centro, np.asarray(caras))
    pieza = malla_con_guia(caja.pieza.nombre, malla.vertices, malla.caras)
    borde = pieza.guias
    pieza.guias = lambda vista: [*borde(vista), *detalles]
    pieza.ejes = giro[np.ix_([0, 2], [0, 2])].T
    return pieza
