"""Riego de dos margaritas en línea v2. Construcción, agua y comprobaciones en CPU."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
from scipy.interpolate import CubicSpline

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
for carpeta in ("escalon_3_organico", "nivel_9_fondos", "catalogo_objetos", "nivel_13_interacciones"):
    sys.path.insert(0, str(PROYECTO / carpeta))

from apoyos_t52 import tira_guion
from construir_cocina import Malla
from cubiertos import cadenas
from ensambles import Superficie, anillo, curva
from formas_linea_limpia import flor
from linea_v2 import Entintador, cocina, codificar, extraer, guardar, plano_fijo, ver_video
from muebles_recamara import bloque
from peso.movimiento import altura_superior
from trazo_tinta_digital import Peso

ESCALA = 350.
CUADRO = (1920, 1080)
FPS, DIBUJOS = 12, 64
CAMARA = plano_fijo([174, 765, -1460], [-48, 340, 6], 53, CUADRO)
POT = np.array([144., 0., 0.])
TIERRA = 231.
RADIO_TIERRA = 121.
EJE_DESAGUE = -1.22
RADIO_PLATO = 171.
NIVEL_PLATO = 11.
PIVOTE = np.array([-226., 493., 8.])
BOCA = np.array([157., 116., 0.])
GRAVEDAD = np.array([0., -9810., 0.])
PASO_EMISION = .060
INDICES_TIRA = [0, 10, 16, 22, 29, 33, 46, 63]
PERFIL_REGADERA = np.array([(0, 0), (62, 0), (73, 4), (75, 11), (75, 111),
                          (73, 128), (64, 141), (54, 146), (39, 146), (35, 142),
                          (34, 134), (34, 112), (0, 111)])


def suave(t):
    u = np.clip(t, 0., 1.)
    return u*u*(3-2*u)


def marca(puntos, nombre, cerrada=False):
    return curva(np.asarray(puntos)/ESCALA, nombre, cerrada, "arista")


def aro(centro, radio, inicio=0., fin=2*np.pi):
    a = np.linspace(inicio, fin, 57)
    return np.asarray(centro)+radio*np.column_stack((np.cos(a), 0*a, np.sin(a)))


def torno(nombre, perfil, centro, detalles=()):
    anillos = [(anillo(r, y, 64)+centro)/ESCALA for r, y in perfil]
    return Superficie(nombre, anillos, detalles)


def tubo(nombre, eje, radios, detalle=None):
    eje = np.asarray(eje)
    tangentes = np.gradient(eje, axis=0)
    tangentes /= np.linalg.norm(tangentes, axis=1)[:, None]
    lado = np.cross(tangentes, [0., 0., 1.])
    a = np.arange(32)*2*np.pi/32
    red = eje[:, None, :] + np.asarray(radios)[:, None, None]*(
        lado[:, None, :]*np.cos(a)[None, :, None]+[0., 0., 1.]*np.sin(a)[None, :, None])
    marcas = [] if detalle is None else [marca(red[-1], detalle, True)]
    return Superficie(nombre, np.concatenate((np.tile(eje[0], (1, 32, 1)), red,
                                             np.tile(eje[-1], (1, 32, 1))))/ESCALA, marcas)


class Trazos:
    def __init__(self, nombre, lineas):
        self.pieza = cocina.director.td.Pieza(nombre, "cilindro", 1, 1, 1)
        self.lineas = lineas
        self.vertices = np.vstack([linea.puntos for linea in lineas])

    def guias(self, vista):
        return iter(self.lineas)


def pose_regadera(t):
    angulo = np.deg2rad(31*suave((t-.36)/.69)*(1-suave((t-3.57)/.77)))
    c, s = np.cos(angulo), np.sin(angulo)
    r, y = PERFIL_REGADERA.T
    apoyo = np.min(c*y-s*(r-75))
    return np.array([[c, -s, 0.], [s, c, 0.], [0., 0., 1.]]), PIVOTE-[0., apoyo, 0.]


def regadera():
    centro = np.array([-75., 0., 0.])
    cuerpo = torno("regadera_cuerpo", PERFIL_REGADERA, centro,
                  [marca(aro(centro+[0, 18, 0], 75, 3.15, 6.05), "canto_base"),
                   marca(aro(centro+[0, 145.6, 0], 42), "boca_llenado"),
                   marca([[-108, 111, -75.1], [-109, 88, -75.2], [-108, 66, -75.1]], "reflejo")])
    u = np.linspace(0, 1, 31)
    eje = CubicSpline([0., .32, .68, 1.], [[-126, 26, 0], [-203, 47, 0],
                                           [-203, 127, 0], [-127, 126, 0]])(u)
    asa = tubo("regadera_asa", eje, 8.+1.7*np.sin(np.pi*u))
    eje = CubicSpline([0., .37, .81, 1.], [[-8, 37, 0], [52, 56, 0], [123, 96, 0], [145, 109, 0]])(u)
    cuello = tubo("regadera_pico", eje, np.interp(u, [0, .16, .78, 1], [23, 19, 9, 8]))
    roseta = tubo("regadera_roseta", [[137, 103, 0], [145, 109, 0], [155, 115, 0], BOCA],
                  [8, 13, 22, 22], "canto_roseta")
    return cuerpo, asa, cuello, roseta


def mover_regadera(pieza, rot, tras):
    tras = tras/ESCALA
    def mover(puntos):
        return puntos @ rot + tras
    def guias(vista):
        ojo_local = (vista.ojo-tras) @ rot.T
        for guia in pieza.guias(SimpleNamespace(ojo=ojo_local)):
            yield curva(mover(guia.puntos[:-1] if guia.cerrada else guia.puntos),
                        guia.nombre, guia.cerrada, guia.sub)
    return Malla(pieza.pieza.nombre, mover(pieza.vertices), mover(pieza.triangulos), guias)


def maceta():
    """Pared con un hueco bajo abierto en ambos lados y cuatro caras de canto."""
    perfil = [(84, 25), (88, 35), (90, 46), (93, 63), (129, 234),
              (135, 238), (138, 243), (138, 251), (133, 256), (126, 256),
              (120, 249), (120, 235), (83, 63), (80, 46), (78, 35), (76, 25)]
    n = 80
    a = EJE_DESAGUE + (np.arange(n)-1)*2*np.pi/n
    radial = np.column_stack((np.cos(a), 0*a, np.sin(a)))
    bandas = np.array([POT+r*radial+[0, y, 0] for r, y in perfil])
    for fuera, dentro in ((2, 13), (3, 12)):
        signo = -1 if fuera == 2 else 1
        bandas[[fuera, dentro], 1, 1] += 3.1*signo
        bandas[[fuera, dentro], (0, 2), 1] -= 2.8*signo
    caras = []
    for fila in range(len(bandas)):
        otra = (fila+1) % len(bandas)
        for i in range(n):
            j = (i+1) % n
            if fila in (2, 12) and i in (0, 1):
                continue
            caras.extend([(bandas[fila, i], bandas[otra, i], bandas[otra, j]),
                          (bandas[fila, i], bandas[otra, j], bandas[fila, j])])
    frente = [(2, 0), (2, 1), (2, 2), (3, 2), (3, 1), (3, 0)]
    dentro = [(13 if k == 2 else 12, i) for k, i in frente]
    for (f, d), (g, e) in zip(zip(frente, dentro), np.roll(list(zip(frente, dentro)), -1, axis=0), strict=True):
        caras.extend([(bandas[f], bandas[tuple(g)], bandas[tuple(e)]),
                      (bandas[f], bandas[tuple(e)], bandas[d])])
    detalles = [marca(bandas[k], nombre, True) for k, nombre in
                ((4, "filo_labio"), (8, "canto_exterior"), (10, "canto_interior"))]
    detalles.append(marca(np.array([bandas[f] for f in frente]), "agujero_desague", True))
    for i, (altura, inicio, longitud) in enumerate(((109., -2.31, .39), (117., -2.23, .47),
                                                   (124., -2.12, .38), (161., -.96, .33))):
        radio = 93+36*(altura-63)/171+.5
        detalles.append(marca(aro(POT+[0, altura, 0], radio, inicio, inicio+longitud), f"acanalado_{i}"))
    return superficie("maceta_barro", np.asarray(caras), detalles)


def superficie(nombre, triangulos, detalles, topologia=None):
    """Extrae contornos de mallas abiertas y cerradas con el mismo recorte de v2."""
    if topologia is None:
        topologia = caras_y_aristas(triangulos)
    indices, aristas, vecinos = topologia
    vertices = triangulos.reshape(-1, 3)[indices]/ESCALA
    malla = triangulos/ESCALA
    a, b, c = malla.transpose(1, 0, 2)
    normales = np.cross(b-a, c-a)

    def guias(vista):
        frente = np.sum(normales*(vista.ojo-a), axis=1) > 1e-12
        primero, segundo = vecinos.T
        visible = (segundo == -1) | (frente[primero] != frente[segundo])
        for i, trazo in enumerate(cadenas(aristas[visible])):
            cerrada = trazo[0] == trazo[-1]
            yield curva(vertices[trazo[:-1] if cerrada else trazo], f"silueta_{i}", cerrada, "silueta")
        yield from detalles

    return Malla(nombre, vertices, malla, guias)


def caras_y_aristas(triangulos):
    _, indices, caras = np.unique(np.round(triangulos.reshape(-1, 3), 7), axis=0,
                                  return_index=True, return_inverse=True)
    ady = defaultdict(list)
    for i, (a, b, c) in enumerate(caras.reshape(-1, 3)):
        if len({a, b, c}) == 3:
            for p, q in ((a, b), (b, c), (c, a)):
                ady[min(p, q), max(p, q)].append(i)
    return indices, np.array(list(ady)), np.array([(c[0], c[1] if len(c) > 1 else -1) for c in ady.values()])


@dataclass
class PiezaPlanta:
    nombre: str
    familia: str
    malla: np.ndarray
    detalles: list
    base: np.ndarray
    punta: np.ndarray
    topologia: tuple


def jardin():
    modelo = flor()
    piezas = []
    for planta, tamaño, origen, inclinacion in (
            ("principal", 222., POT+[15., TIERRA-4, 21.], -.13),
            ("menor", 143., POT+[-52., TIERRA-4, -53.], .14)):
        def puntos(p):
            p = p*tamaño
            p = p.copy()
            p[..., 0] += inclinacion*p[..., 1]
            return p+origen
        for i, s in enumerate(modelo.superficies):
            if s.nombre.startswith("sépalo") and not i % 2:
                continue
            malla = s.malla[0].copy()
            normales = s.malla[1].mean(axis=1)
            a, b, c = malla.transpose(1, 0, 2)
            invertir = np.sum(np.cross(b-a, c-a)*normales, axis=1) < 0
            malla[invertir] = malla[invertir, ::-1]
            malla = puntos(malla)
            detalles = [puntos(d.puntos) for j, d in enumerate(modelo.detalles) if d.pieza == i
                        and (s.familia != "disco" or j % 3 == 0)]
            if i in modelo.geometria["ids_petalos"]:
                indice = modelo.geometria["ids_petalos"].index(i)
                base = puntos(np.asarray(modelo.geometria["bases"][indice]))
                punta = puntos(np.asarray(modelo.geometria["puntas"][indice]))
            elif s.nombre.startswith("hoja"):
                base, punta = detalles[0][[0, -1]]
            else:
                base = punta = origen
            piezas.append(PiezaPlanta(f"{planta}_{s.nombre}", s.familia, malla, detalles,
                                     base, punta, caras_y_aristas(malla)))
    return piezas


def soporte():
    # Riego desde el estante del banco. La regadera gira sobre su canto delantero.
    veta = [marca([[-500+55*i, 471, -134.3], [-474+51*i, 471.6, -134.3],
                   [-440+47*i, 471, -134.3]], f"veta_{i}") for i in range(5)]
    mesa = [
        bloque("mesa_tablero", (0, -13, 65), (1380, 26, 684), 4, ESCALA),
        bloque("banco_tabla", (-412, 482, 31), (390, 22, 330), 4, ESCALA, veta),
        bloque("banco_pata", (-483, 231, 53), (56, 462, 220), 5, ESCALA),
        tubo("banco_refuerzo", [[-468, 310, 43], [-388, 400, 43], [-324, 472, 43]], [8., 8., 8.]),
    ]
    plato = torno("plato", [(0, 0), (121, 0), (149, 3), (164, 12), (170, 23), (170, 28),
                            (165, 33), (159, 30), (153, 18), (143, 10), (0, 10)], POT,
                  [marca(aro(POT+[0, 31.5, 0], 163), "canto_plato", True)])
    fondo = torno("base_maceta", [(0, 10), (69, 10), (76, 12), (84, 23), (84, 28), (0, 28)], POT)
    tierra = torno("tierra", [(0, TIERRA-5), (118, TIERRA-5), (RADIO_TIERRA, TIERRA),
                             (0, TIERRA)], POT)
    fondo_leve = Trazos("fondo_banco", [
        marca([[-655, 77, 282], [609, 77, 282]], "junta_muro"),
        marca([[-656, 116, 303], [617, 116, 303]], "junta_muro_alta"),
        marca([[-662,   .3, -105], [575, .3, -105]], "junta_tabla"),
        marca([[-612,   .3, 162], [620, .3, 162]], "junta_tabla_2"),
    ])
    return [*mesa, plato, fondo, maceta(), tierra], fondo_leve


def respuesta(t, golpes):
    edad = np.maximum(0., t-np.asarray(golpes))
    return min(1.6, float(np.sum(np.exp(-9.2*edad)*np.sin(2*np.pi*2.65*edad))))


def doblar(puntos, pieza, t, golpes):
    eje = pieza.punta-pieza.base
    if not golpes or not np.any(eje):
        return puntos
    u = np.clip(((puntos-pieza.base) @ eje)/(eje @ eje), 0., 1.)
    excursion = 35. if pieza.familia == "hoja" else 27.
    return puntos+u[..., None]**1.8*respuesta(t, golpes)*[0., -excursion, 0.]


def pose(piezas, t, impactos):
    return [doblar(p.malla, p, t, impactos.get(i, ())) for i, p in enumerate(piezas)]


def punto_balistico(origen, velocidad, edad):
    edad = np.asarray(edad)[..., None]
    return origen+velocidad*edad+.5*GRAVEDAD*edad**2


def corte_arco(origen, velocidad, malla, duracion):
    """Primera raíz de la parábola en cada plano, comprobada dentro del triángulo."""
    a, b, c = malla.transpose(1, 0, 2)
    u, v = b-a, c-a
    n = np.cross(u, v)
    alfa, beta, gamma = n @ (.5*GRAVEDAD), n @ velocidad, np.sum(n*(origen-a), axis=1)
    d = beta**2-4*alfa*gamma
    cuadratica = (d >= 0) & (abs(alfa) > 1e-8)
    lineal = (abs(alfa) <= 1e-8) & (abs(beta) > 1e-8)
    aa = np.where(cuadratica, alfa, 1.)
    bb = np.where(lineal, beta, 1.)
    raiz = np.sqrt(np.maximum(0., d))
    alternativas = (
        np.where(cuadratica, (-beta-raiz)/(2*aa), np.inf),
        np.where(cuadratica, (-beta+raiz)/(2*aa), np.inf),
        np.where(lineal, -gamma/bb, np.inf),
    )
    tiempo, cara = duracion, -1
    for ts in alternativas:
        inds = np.flatnonzero((ts > 1e-8) & (ts <= tiempo))
        if not len(inds):
            continue
        p = punto_balistico(origen, velocidad, ts[inds])-a[inds]
        uu, uv, vv, pu, pv = (np.sum(x*y, axis=1) for x, y in
                              ((u[inds], u[inds]), (u[inds], v[inds]), (v[inds], v[inds]),
                               (p, u[inds]), (p, v[inds])))
        det = np.maximum(uu*vv-uv**2, 1e-18)
        s, w = (vv*pu-uv*pv)/det, (uu*pv-uv*pu)/det
        validos = inds[(s >= -1e-7) & (w >= -1e-7) & (s+w <= 1+1e-7)]
        if len(validos):
            cara = int(validos[np.argmin(ts[validos])])
            tiempo = float(ts[cara])
    return tiempo, cara


@dataclass
class Gota:
    carril: int
    salida: float
    origen: np.ndarray
    velocidad: np.ndarray
    llegada: float
    pieza: int
    punto: np.ndarray
    ingreso: float


def blancos(piezas):
    resultados = []
    selecciones = (("menor_pétalo", .66, 1.5), ("principal_hoja", .69, .35))
    for prefijo, u, peso_z in selecciones:
        opciones = []
        for i, p in enumerate(piezas):
            if not p.nombre.startswith(prefijo):
                continue
            centro = (1-u)*p.base+u*p.punta
            y, _ = altura_superior(p.malla, centro)
            if np.isfinite(y):
                centro[1] = y
                opciones.append((centro[0]+peso_z*abs(centro[2]), i, centro))
        _, i, centro = min(opciones, key=lambda p: p[0])
        resultados.append((i, centro))
    resultados.append((-1, POT+[-27., TIERRA, -91.]))
    return resultados


def simular(piezas, fijas):
    metas = blancos(piezas)
    impactos = defaultdict(list)
    gotas = []
    maceta_malla = next(p.triangulos*ESCALA for p in fijas if p.pieza.nombre == "maceta_barro")
    ids = np.repeat(np.arange(len(piezas)+1), [len(p.malla) for p in piezas]+[len(maceta_malla)])
    # Cada carril sale de un grupo distinto de perforaciones de la roseta.
    emisiones = [(t, k) for k, (inicio, fin) in enumerate(((1.09, 2.07), (1.44, 2.63), (1.97, 3.52)))
                 for t in np.arange(inicio, fin, PASO_EMISION)]
    for t, k in sorted(emisiones):
        i, blanco = metas[k]
        rot, tras = pose_regadera(t)
        origen = (BOCA+[0., 2.-2*k, (k-1)*8.]) @ rot+tras
        p = doblar(blanco, piezas[i], t+.16, impactos[i]) if i >= 0 else blanco
        p = p+np.array([1.7*np.sin(29*t+k), -3., 1.5*np.sin(23*t+2*k)])
        edad = (.117, .178, .229)[k]
        velocidad = (p-origen-.5*GRAVEDAD*edad**2)/edad
        suelo = float(np.roots([.5*GRAVEDAD[1], velocidad[1], origen[1]-TIERRA]).max())
        if suelo <= 0. or velocidad[0] <= 0.:
            raise ValueError("La regadera debe regar hacia la maceta.")
        choque, cara = suelo, -1
        for _ in range(3):
            malla = np.concatenate([*pose(piezas, t+choque, impactos), maceta_malla])
            choque, cara = corte_arco(origen, velocidad, malla, suelo)
        llegada = float(t+choque)
        punto = punto_balistico(origen, velocidad, choque)
        pieza = int(ids[cara]) if cara >= 0 else -1
        if pieza == len(piezas):
            raise ValueError(f"El chorro golpea el barro a {llegada:.3f} s, carril {k}.")
        radio = np.linalg.norm((punto-POT)[[0, 2]])
        if pieza < 0 and radio >= RADIO_TIERRA:
            raise ValueError(f"El chorro cae fuera de la tierra: {radio:.2f} mm.")
        if pieza >= 0 and np.any(piezas[pieza].base != piezas[pieza].punta):
            impactos[pieza].append(llegada)
        demora = .32 if pieza >= 0 else 0.
        gotas.append(Gota(k, float(t), origen, velocidad, llegada, pieza, punto, llegada+demora))
    return gotas, impactos


def drenaje(gotas):
    paso = 1/240
    tiempo = np.arange(0, DIBUJOS/FPS, paso)
    llegadas = np.sort([g.ingreso for g in gotas])
    litros = np.searchsorted(llegadas, tiempo, side="right")*.0018
    retenida, descargada, caudal = np.zeros((3, len(tiempo)))
    for i in range(1, len(tiempo)):
        disponible = retenida[i-1]+litros[i]-litros[i-1]
        caudal[i] = min(max(0., disponible-.054)/paso, .058)
        retenida[i] = disponible-caudal[i]*paso
        descargada[i] = descargada[i-1]+caudal[i]*paso
    return tiempo, litros, retenida, descargada, caudal


def tierra_humeda(gotas, t):
    llegadas = [g.punto[[0, 2]] for g in gotas if g.pieza < 0 and g.llegada <= t]
    hm = []
    rng = np.random.default_rng(7605)
    cantidad = len(llegadas)
    centro = np.mean(llegadas, axis=0) if cantidad else POT[[0, 2]]+[-24., -89.]
    expansion = np.clip(cantidad/17, 0., 1.)
    centro = (1-.40*expansion)*centro+.40*expansion*POT[[0, 2]]
    for i in range(155):
        a, d, largo = rng.uniform(0, 2*np.pi), rng.uniform(0, 106), rng.uniform(5, 19)
        p = centro+d*np.array([np.cos(a), np.sin(a)])
        radio_humedo = np.linalg.norm(p-centro)
        if np.linalg.norm(p-POT[[0, 2]]) > RADIO_TIERRA-11 or radio_humedo > 12+77*expansion:
            continue
        q = p+[.54*largo, .83*largo]
        if np.linalg.norm(q-POT[[0, 2]]) < RADIO_TIERRA-4 and cantidad:
            hm.append(marca([[p[0], TIERRA+1.1, p[1]], [q[0], TIERRA+1.1, q[1]]], f"húmeda_{i}"))
    for i, (ox, oz, largo) in enumerate(((49, -31, 6), (35, -63, 7), (-50, -53, 6),
                                         (-47, 37, 9), (68, 8, 7), (37, 45, 6), (-77, -28, 7))):
        p = POT + [ox, TIERRA+1.1, oz]
        hm.append(marca([p, p+[.5*largo, 0, -.3*largo], p+[largo, 0, .3*largo]], f"grano_{i}"))
    return hm


def salida_desague(lado=0):
    eje = np.array([np.cos(EJE_DESAGUE), 0., np.sin(EJE_DESAGUE)])
    normal = np.array([-eje[2], 0., eje[0]])
    duracion = float(np.sqrt(2*(54-NIVEL_PLATO)/-GRAVEDAD[1]))
    return POT+83*eje+[0., 54., 0.]+lado*2*normal, (38*eje-lado*.76*normal)/duracion, duracion


def agua_visible(gotas, desague, t):
    lineas = []
    for carril in range(3):
        activas = [g for g in gotas if g.carril == carril and g.salida <= t <= g.llegada]
        if not activas:
            continue
        reciente = activas[-1]
        previas = [g for g in gotas if g.carril == carril and 0 <= t-g.llegada <= PASO_EMISION*1.3]
        inicio = 0. if t-reciente.salida < PASO_EMISION else t-reciente.salida
        muestra = previas[-1] if previas else activas[0]
        fin = muestra.llegada-muestra.salida if previas else t-muestra.salida
        if fin-inicio < .004:
            continue
        q = np.linspace(0, 1, 30)
        guia = punto_balistico(muestra.origen, muestra.velocidad, inicio+(fin-inicio)*q)
        ancho = (2.8-1.6*q+.51*np.sin(11*q-24*t))*(1 if carril < 2 else 1.24)
        for lado in (-1, 1):
            exterior = guia+(lado*ancho)[:, None]*[.1, .31, .95]
            lineas.append(marca(exterior, f"chorro_{carril}_{lado}"))
    recientes = [g for g in gotas if 0 <= t-g.llegada < .17]
    for g in recientes[-4:]:
        edad = t-g.llegada
        for lado in (-1, 1):
            s = np.linspace(max(0., edad-.038), edad, 9)
            p = g.punto+np.column_stack((115*lado*s, 310*s-1400*s**2+.8, s*(210-75*lado)))
            lineas.append(marca(p, f"salpica_{g.carril}_{g.salida:.2f}_{lado}"))
    tiempo, _, _, descargada, caudal = desague
    i = min(int(t*240), len(tiempo)-1)
    eje = np.array([np.cos(EJE_DESAGUE), 0., np.sin(EJE_DESAGUE)])
    if caudal[i] > .0001:
        for lado in (-1, 1):
            origen, velocidad, duracion = salida_desague(lado)
            p = punto_balistico(origen, velocidad, np.linspace(0, duracion, 31))
            lineas.append(marca(p, f"desague_{lado}"))
    if descargada[i] > 0.:
        centro = POT+121*eje+[0, NIVEL_PLATO+.55, 0]
        radio = min(23., 5+250*descargada[i])
        lineas.append(marca(aro(centro, radio, .16, 5.96), "poza_plato"))
        if caudal[i] > .0001:
            fase = (t*3.25) % 1.
            lineas.append(marca(aro(centro, 3+fase*(radio-3), .60, 4.75), "onda_plato"))
    return lineas


def pesos(nombre, linea, tamaño):
    etiqueta = linea.extra["nombre"]
    if nombre == "tinta_agua":
        return Peso(1.73 if etiqueta.startswith(("chorro", "desague")) else 1.34, True, .50)
    if nombre == "tinta_tierra":
        return Peso(.98 if etiqueta.startswith("húmeda") else .72, True, .32)
    if nombre == "fondo_banco":
        return Peso(.71, True, .16)
    borde = etiqueta.startswith("silueta")
    if nombre == "banco_refuerzo":
        return Peso(1.18, False, .24)
    if nombre.startswith(("principal", "menor")):
        return Peso(1.85 if borde else .86, not borde, .29)
    return Peso(2.30 if borde else 1.26, not borde, .38)


def medir(piezas, fijas, gotas, impactos, desague):
    t, agua, retenida, descargada, caudal = desague
    rangos = {}
    anclaje = 0.
    for i, golpes in impactos.items():
        if not golpes:
            continue
        p = piezas[i]
        desplazamiento = np.array([doblar(np.stack((p.base, p.punta)), p, ti, golpes)
                                   - np.stack((p.base, p.punta)) for ti in t])
        anclaje = max(anclaje, float(abs(desplazamiento[:, 0]).max()))
        rangos[p.nombre] = dict(golpes=len(golpes), flexion_mm=float(-desplazamiento[:, 1, 1].min()),
                                retorno_mm=float(abs(desplazamiento[-1, 1, 1])))
    impacto_residual = 0.
    for g in gotas:
        if g.pieza >= 0:
            i = g.pieza
            malla = doblar(piezas[i].malla, piezas[i], g.llegada, impactos[i])
            aproximado, cara = corte_arco(g.origen, g.velocidad, malla, g.llegada-g.salida+.004)
            if cara < 0:
                raise ValueError("Un impacto quedó sin contacto con su pieza.")
            p = punto_balistico(g.origen, g.velocidad, aproximado)
            impacto_residual = max(impacto_residual, float(np.linalg.norm(p-g.punto)))
    diferencia = float(np.max(abs(agua-retenida-descargada)))
    sin_desague = np.flatnonzero(caudal > .0001)
    maceta_malla = next(p.triangulos*ESCALA for p in fijas if p.pieza.nombre == "maceta_barro")
    plato = next(p.triangulos*ESCALA for p in fijas if p.pieza.nombre == "plato")
    distancias = []
    for lado in (-1, 0, 1):
        origen, velocidad, duracion = salida_desague(lado)
        if corte_arco(origen, velocidad, maceta_malla, duracion)[1] >= 0:
            raise ValueError("El desagüe toca la pared de la maceta.")
        fin = punto_balistico(origen, velocidad, duracion)
        altura, _ = altura_superior(plato, fin)
        distancias.append(float(fin[1]-altura))
    if not all(0. <= d <= 1.1 for d in distancias):
        raise ValueError("El desagüe debe terminar en el plato.")
    if (not any("pétalo" in n for n in rangos) or not any("hoja" in n for n in rangos)
            or anclaje > 1e-8 or impacto_residual > 4. or diferencia > 1e-10
            or not len(sin_desague) or not any(g.pieza < 0 for g in gotas)
            or 121+23 >= RADIO_PLATO-8):
        raise ValueError(dict(piezas=rangos, anclaje=anclaje, residual=impacto_residual, balance=diferencia))
    contactos = [dict(carril=g.carril, salida_s=g.salida, impacto_s=g.llegada, punto_mm=g.punto.tolist(),
                      pieza=piezas[g.pieza].nombre if g.pieza >= 0 else "tierra") for g in gotas]
    return dict(instantes_drenaje=len(t), gotas=len(gotas), contactos=contactos, flexiones=rangos,
                movimiento_anclaje_mm=anclaje, error_contacto_max_mm=impacto_residual,
                entrada_ml=float(1000*agua[-1]), retenida_ml=float(1000*retenida[-1]),
                salida_ml=float(1000*descargada[-1]), error_balance_ml=1000*diferencia,
                desague_inicio_s=float(t[sin_desague[0]]), desague_fin_s=float(t[sin_desague[-1]]),
                holgura_poza_labio_mm=RADIO_PLATO-(121+23), rayos_desague_libres=len(distancias),
                margen_agua_fondo_plato_mm=max(distancias))


def escribir_tira(video, salida):
    tira_guion(salida, extraer(video, INDICES_TIRA, 480, 270), INDICES_TIRA, FPS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--medir", action="store_true")
    modo.add_argument("--previa", nargs="+", type=int)
    args = parser.parse_args()
    cocina.torch.set_num_threads(3)
    planta = jardin()
    fijas, fondo = soporte()
    gotas, impactos = simular(planta, fijas)
    desague = drenaje(gotas)
    datos = medir(planta, fijas, gotas, impactos, desague)
    print({k: v for k, v in datos.items() if k != "contactos"}, flush=True)
    if args.medir:
        return
    can = regadera()
    artista = Entintador()
    auditoria = []

    def dibujar(i):
        t = i/FPS
        vegetacion = []
        for j, (p, malla) in enumerate(zip(planta, pose(planta, t, impactos), strict=True)):
            trazos = [marca(doblar(guia, p, t, impactos[j]), f"detalle_{k}") for k, guia in enumerate(p.detalles)]
            vegetacion.append(superficie(p.nombre, malla, trazos, p.topologia))
        extras = [fondo]
        for nombre, lineas in (("tinta_agua", agua_visible(gotas, desague, t)),
                               ("tinta_tierra", tierra_humeda(gotas, t))):
            if lineas:
                extras.append(Trazos(nombre, lineas))
        rot, tras = pose_regadera(t)
        piezas = [*fijas, *vegetacion, *(mover_regadera(p, rot, tras) for p in can)]
        imagen, registro = artista.dibujar(piezas, CAMARA, True, extras, escala=ESCALA, pesos=pesos)
        if registro["desacuerdos"] or not {"maceta_barro", "regadera_cuerpo"} <= registro["guias"].keys():
            raise ValueError(f"Problema de visibilidad en el dibujo {i}.")
        auditoria.append(dict(dibujo=i, comparaciones=registro["comparaciones"],
                              tinta_agua=registro["guias"].get("tinta_agua", 0),
                              tinta_tierra=registro["guias"].get("tinta_tierra", 0)))
        return imagen

    if args.previa:
        for i in args.previa:
            dibujar(i).convert("L").save(AQUI/f"previa_{i:02}.png")
        return
    with TemporaryDirectory(dir=AQUI, prefix=".render_") as ruta:
        salida = Path(ruta)
        def dibujar_con_foto(i):
            imagen = dibujar(i)
            if i == 33:
                imagen.convert("L").save(salida/"regadera.png")
            return imagen

        video = salida/"regadera.mp4"
        codificar(video, CUADRO, DIBUJOS, FPS, dibujar_con_foto)
        datos["video"] = ver_video(video, *CUADRO, 2*FPS, DIBUJOS)
        escribir_tira(video, salida/"tira.png")
        datos["tira_indices"] = INDICES_TIRA
        datos["comparaciones_visibilidad"] = sum(r["comparaciones"] for r in auditoria)
        datos["desacuerdos_visibilidad"] = 0
        datos["dibujos"] = auditoria
        guardar(salida/"medidas.json", datos)
        for archivo in salida.iterdir():
            archivo.replace(AQUI/archivo.name)


if __name__ == "__main__":
    main()
