"""Máscara de superficie y color de cel en CPU para la prueba T33."""
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage

MUESTRAS = 2
FONDO = (250, 246, 236)
TINTA = (34, 50, 54)
LUZ = np.array([-.56, .76, -.53])
LUZ /= np.linalg.norm(LUZ)
UMBRAL_SOMBRA = .20
UMBRAL_BRILLO = .945
# Una fila por superficie: base, sombra, brillo.
CERAMICA = np.array([
    [(129, 178, 178), (70, 115, 123), (212, 232, 216)],  # pared de fuera
    [(170, 202, 193), (100, 150, 153), (224, 236, 212)],  # labio
    [(142, 186, 185), (75, 123, 133), (210, 230, 215)],   # pared de dentro
    [(112, 157, 159), (62, 104, 112), (202, 225, 208)],   # base exterior
    [(147, 187, 182), (80, 126, 134), (213, 230, 216)],   # piso del hueco
    [(126, 173, 173), (70, 115, 123), (210, 228, 212)],   # asa
], dtype=np.uint8)
EXTERIOR, LABIO, INTERIOR, BASE, PISO, ASA = range(len(CERAMICA))
NOMBRES = ("pared_exterior", "labio", "pared_interior", "base", "fondo_interior", "asa")


def unitarios(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def cruz(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def rasterizar(vista, triangulos, superficies, lado):
    """Devuelve profundidad inversa e id del triángulo que gana cada subpíxel."""
    ancho = lado * MUESTRAS
    profundidad = np.zeros((ancho, ancho))
    ids = np.full((ancho, ancho), -1, dtype=np.int32)
    vertices = triangulos.reshape(-1, 3)
    camara = vista.a_camara(vertices)
    if np.any(camara[:, 2] <= 0):
        raise ValueError("La prueba requiere toda la malla delante de la cámara.")
    xy = vista.proyectar(vertices).reshape(-1, 3, 2) * MUESTRAS
    inv = (1 / camara[:, 2]).reshape(-1, 3)
    ab, ac = xy[:, 1] - xy[:, 0], xy[:, 2] - xy[:, 0]
    area = cruz(ab, ac)
    # La pantalla tiene Y hacia abajo. La malla cerrada se orienta hacia fuera.
    for i in np.flatnonzero(area > 1e-9):
        vert = xy[i]
        a = vert[0]
        y0 = max(0, int(np.ceil(vert[:, 1].min() - .5)))
        y1 = min(ancho, int(np.floor(vert[:, 1].max() - .5)) + 1)
        ys = np.arange(y0, y1)
        if not len(ys):
            continue
        # En cada fila muestrea sólo entre las dos aristas que cruza el triángulo.
        inicio, fin = vert, np.roll(vert, -1, axis=0)
        dy = fin[:, 1] - inicio[:, 1]
        fraccion = (ys[:, None] + .5 - inicio[:, 1]) / np.where(dy != 0, dy, 1.)
        validos = (dy != 0) & (fraccion >= -1e-9) & (fraccion <= 1 + 1e-9)
        xx = inicio[:, 0] + fraccion * (fin[:, 0] - inicio[:, 0])
        hay = validos.any(axis=1)
        if not hay.any():
            continue
        ys, validos, xx = ys[hay], validos[hay], xx[hay]
        izq = np.maximum(0, np.ceil(np.min(np.where(validos, xx, np.inf), axis=1) - .5 - 1e-8)).astype(int)
        der = np.minimum(ancho - 1, np.floor(np.max(np.where(validos, xx, -np.inf), axis=1) - .5 + 1e-8)).astype(int)
        largos = np.maximum(0, der - izq + 1)
        offsets = np.cumsum(largos) - largos
        y = np.repeat(ys, largos)
        x = np.repeat(izq - offsets, largos) + np.arange(len(y))
        dx, dy = x + .5 - a[0], y + .5 - a[1]
        u = (dx * ac[i, 1] - dy * ac[i, 0]) / area[i]
        w = (ab[i, 0] * dy - ab[i, 1] * dx) / area[i]
        cerca = inv[i, 0] + u * (inv[i, 1] - inv[i, 0]) + w * (inv[i, 2] - inv[i, 0])
        mejor = cerca > profundidad[y, x]
        x, y = x[mejor], y[mejor]
        profundidad[y, x] = cerca[mejor]
        ids[y, x] = i
    regiones = np.where(ids >= 0, superficies[ids], -1)
    return profundidad, ids, regiones


def posiciones(vista, x, y, z, lado):
    """Invierte la proyección (ejes y escala de la misma cámara) en coordenadas del objeto."""
    q = np.column_stack(((x - lado / 2) / vista.escala, (lado / 2 - y) / vista.escala, np.ones(len(x))))
    return vista.ojo + (q * np.asarray(z).reshape(-1, 1)) @ vista.giro


def superficies_taza(cuerpo, asa):
    n = (len(cuerpo.vertices) - 2) // 4
    return np.repeat([EXTERIOR, LABIO, INTERIOR, BASE, PISO, ASA],
                     [2 * n, 2 * n, 2 * n, n, n, len(asa.caras)])


def normales_taza(taza, p, regiones):
    n = np.zeros_like(p)
    for region, signo in ((EXTERIOR, 1), (INTERIOR, -1)):
        m = regiones == region
        n[m] = signo * unitarios(p[m] * [1, 0, 1])
    n[(regiones == LABIO) | (regiones == PISO), 1] = 1
    n[regiones == BASE, 1] = -1
    m = regiones == ASA
    q = p[m]
    asa = taza.asa
    x, y = (q[:, :2] - [asa.centro_x, asa.centro_y]).T
    rx, ry = asa.radio_horizontal, asa.radio_vertical
    t = np.arctan2(y / ry, x / rx).clip(-np.pi / 2, np.pi / 2)
    # Busca el punto más cercano de la elipse del asa. El radio del tubo es
    # menor al radio mínimo de curvatura, como exige el modelo del catálogo.
    for _ in range(4):
        seno, coseno = np.sin(t), np.cos(t)
        dx, dy = rx * coseno - x, ry * seno - y
        pendiente = -dx * rx * seno + dy * ry * coseno
        curvatura = (rx * seno) ** 2 + (ry * coseno) ** 2 - dx * rx * coseno - dy * ry * seno
        t = (t - pendiente / np.maximum(curvatura, 1e-4)).clip(-np.pi / 2, np.pi / 2)
    centros, _ = asa.eje_y_normal(t)
    n[m] = unitarios(q - centros)
    return n


def tono(normales, puntos, ojo, llega):
    directa = (np.einsum("ij,j->i", normales, LUZ) >= UMBRAL_SOMBRA) & llega
    mitad = unitarios(unitarios(ojo - puntos) + LUZ)
    brillo = np.einsum("ij,ij->i", normales, mitad) >= UMBRAL_BRILLO
    return np.where(directa, np.where(brillo, 2, 0), 1)


def capa_taza(taza, vista, triangulos, superficies, lado):
    inv, _, regiones = rasterizar(vista, triangulos, superficies, lado)
    y, x = np.nonzero(regiones >= 0)
    p = posiciones(vista, (x + .5) / MUESTRAS, (y + .5) / MUESTRAS, 1 / inv[y, x], lado)
    region = regiones[y, x]
    n = normales_taza(taza, p, region)
    llega = np.ones(len(p), dtype=bool)
    dentro = (region == INTERIOR) | (region == PISO)
    boca = p[dentro] + (taza.alto - p[dentro, 1:2]) * (LUZ / LUZ[1])
    # [CÁLCULO] La sección horizontal del hueco es un disco convexo.
    # El tramo desde el interior llega a la boca si su extremo cae en ese disco.
    llega[dentro] = np.hypot(boca[:, 0], boca[:, 2]) <= taza.radio_interior
    tonos = tono(n, p, vista.ojo, llega)
    capa = np.empty((*inv.shape, 3), dtype=np.uint8)
    capa[:] = FONDO
    capa[y, x] = CERAMICA[region, tonos]
    return reducir(capa, lado), regiones, np.bincount(tonos, minlength=3)


def reducir(capa, lado):
    return Image.fromarray(capa).resize((lado, lado), Image.Resampling.BOX)


def componer(capa, dibujo, tinta=TINTA):
    # El dibujo fuente es tinta oscura sobre blanco. Su oscuridad se usa
    # como cobertura, conservando el recorte y el afinado del catálogo.
    alpha = ImageOps.invert(dibujo.convert("L"))
    return Image.composite(Image.new("RGB", capa.size, tinta), capa, alpha)


def medir_mascara(vista, regiones, rayos, lado):
    """Contrasta pintura y rayos en una cuadrícula de centros de subpíxel."""
    sub = np.arange(8, lado, 16) * MUESTRAS + 1
    y, x = np.meshgrid(sub, sub, indexing="ij")
    y, x = y.ravel(), x.ravel()
    p = posiciones(vista, (x + .5) / MUESTRAS, (y + .5) / MUESTRAS,
                   4 * np.linalg.norm(vista.ojo - vista.pivote), lado)
    desacuerdos = np.count_nonzero((regiones[y, x] >= 0) == rayos.libres(p))
    return len(p), int(desacuerdos)


def huecos(regiones):
    fondo = regiones < 0
    encerrado = ndimage.binary_fill_holes(~fondo) & fondo
    etiquetas, _ = ndimage.label(encerrado)
    cuenta = np.bincount(etiquetas.ravel())[1:]
    # Las grietas de antialias no deben contarse como huecos del objeto.
    return sorted((cuenta[cuenta >= 64] / MUESTRAS ** 2).tolist(), reverse=True)
