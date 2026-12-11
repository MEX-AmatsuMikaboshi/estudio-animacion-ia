"""Medidas comunes para trazos humanos y entintados."""
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

PROYECTO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROYECTO / "nivel_4_3d/uniones"))
from medir_opensketch_uniones import medir_boceto


def arco(xy):
    return np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]


def posiciones(xy, s, marcas):
    return np.column_stack([np.interp(marcas, s, eje) for eje in xy.T])


def cuantiles(datos):
    return np.round(np.quantile(datos, [.25, .50, .75]), 6).tolist() if len(datos) else None


def anchos_visibles(tinta, trazos, interferencias=()):
    """Integra la oscuridad perpendicular al trazo, en píxeles de tinta negra equivalente."""
    muestras, indices = [], []
    for i, xy in enumerate([*trazos, *interferencias]):
        s = arco(xy)
        if s[-1] > 0:
            cantidad = min(2000, int(np.ceil(s[-1]/1.4))+1)
            muestras.append(posiciones(xy, s, np.linspace(0, s[-1], cantidad)))
            indices.extend([i]*cantidad)
    if not muestras:
        return [], [], []
    arbol = cKDTree(np.vstack(muestras))
    indices = np.asarray(indices)
    franjas = np.linspace(-4, 4, 33)
    fracciones = np.linspace(.025, .975, 39)
    variacion, entrada, salida = [], [], []
    altura, ancho = tinta.shape
    for i, xy in enumerate(trazos):
        s = arco(xy)
        if s[-1] < 28:
            continue
        marcas = fracciones*s[-1]
        puntos = posiciones(xy, s, marcas)
        tangentes = posiciones(xy, s, np.minimum(s[-1], marcas+1.6)) - posiciones(xy, s, np.maximum(0, marcas-1.6))
        norma = np.linalg.norm(tangentes, axis=1)
        normal = tangentes[:, ::-1]*[-1, 1] / np.maximum(norma[:, None], 1e-9)
        libres = np.array([np.all(indices[a] == i) for a in arbol.query_ball_point(puntos, 3.7)])
        libres &= (puntos[:, 0] > 4) & (puntos[:, 0] < ancho-5) & (puntos[:, 1] > 4) & (puntos[:, 1] < altura-5)
        libres &= norma > .25
        perpendicular = puntos[:, None, :]+normal[:, None, :]*franjas[None, :, None]
        perfil = map_coordinates(tinta, perpendicular[..., ::-1].transpose(2, 0, 1),
                                  order=1, mode="constant", cval=0)
        # Los contactos fuera del centro de la ventana también pueden contaminar la anchura.
        libres &= np.maximum(perfil[:, :2].max(1), perfil[:, -2:].max(1)) < .16
        ancho_integrado = np.trapezoid(perfil, franjas, axis=-1)
        medio = libres & (fracciones >= .23) & (fracciones <= .77)
        if np.count_nonzero(medio) < 10:
            continue
        centro = float(np.median(ancho_integrado[medio]))
        if centro < .18:
            continue
        bajo, alto = np.quantile(ancho_integrado[medio], [.10, .90])
        variacion.append(float((alto-bajo)/centro))
        if np.linalg.norm(xy[-1]-xy[0])/s[-1] < .10:
            continue
        for zona, cocientes in ((fracciones <= .11, entrada), (fracciones >= .89, salida)):
            validas = zona & libres
            if np.count_nonzero(validas) >= 2:
                cocientes.append(float(np.median(ancho_integrado[validas])/centro))
    return variacion, entrada, salida


def segmentos(trazos, limites=None):
    puntos = np.vstack([xy for xy, _, _ in trazos])
    if limites is None:
        limites = np.stack((puntos.min(0), puntos.max(0)))
    bajo, alto = limites
    esc = float((alto-bajo).max())
    posiciones_xy, largos, detalles, profundidades = [], [], [], []
    for xy, detalle, z in trazos:
        posiciones_xy.extend((xy[:-1]+xy[1:])/2)
        largos.extend(np.linalg.norm(np.diff(xy, axis=0), axis=1))
        detalles.extend([detalle]*(len(xy)-1))
        profundidades.extend((z[1:]+z[:-1])/2)
    return (np.asarray(posiciones_xy), np.asarray(largos), np.asarray(detalles),
            np.asarray(profundidades), limites, esc)


def profundidad_por_zonas(z, largos, detalles, umbrales):
    if umbrales is None:
        return None
    a, b = umbrales
    zonas = []
    for mascara in (z <= a, z >= b):
        total = float(largos[mascara].sum())
        secundario = float(largos[mascara & detalles].sum())
        zonas.append(dict(largo=total, detalle=secundario, fraccion=secundario/total if total else None))
    p, f = (zona["fraccion"] for zona in zonas)
    return dict(cerca=zonas[0], lejos=zonas[1], lejos_sobre_cerca=f/p if p and f is not None else None)


def conservar_detalle(antes, despues, umbrales):
    """Compara la longitud de detalle que conserva un compañero cercano en el segundo dibujo."""
    _, _, _, _, _, lado = segmentos(antes)
    paso, tolerancia = .0025*lado, .006*lado

    def puntos_de_detalle(trazos):
        coords, profundidad, pesos = [], [], []
        for xy, detalle, z in trazos:
            if not detalle:
                continue
            s = arco(xy)
            if s[-1] <= 0:
                continue
            n = min(2400, max(1, int(np.ceil(s[-1]/paso))))
            marcas = s[-1] * (np.arange(n)+.5)/n
            coords.extend(posiciones(xy, s, marcas))
            profundidad.extend(np.interp(marcas, s, z))
            pesos.extend(np.full(n, s[-1]/n))
        return np.asarray(coords), np.asarray(profundidad), np.asarray(pesos)

    xy, z, pesos = puntos_de_detalle(antes)
    actual, _, _ = puntos_de_detalle(despues)
    coincide = cKDTree(actual).query(xy)[0] <= tolerancia if len(actual) and len(xy) else np.zeros(len(xy), bool)
    medidas = {}
    for nombre, banda in (("cerca", z <= umbrales[0]), ("lejos", z >= umbrales[1])):
        disponible = float(pesos[banda].sum())
        conservado = float(pesos[banda & coincide].sum())
        medidas[nombre] = dict(disponible=disponible, conservado=conservado,
                               omitido=1-conservado/disponible if disponible else None)
    return medidas


def medir(imagen, trazos, todos=None, limites=None, umbrales=None):
    xy, largo, detalle, z, limites, esc = segmentos(trazos, limites)
    bajo, alto = limites
    caja = np.maximum(alto-bajo, 1.)
    celdas = np.clip(np.floor(3*(xy-bajo)/caja).astype(int), 0, 2)
    densidad = np.zeros((3, 3))
    np.add.at(densidad, (celdas[:, 1], celdas[:, 0]), largo/esc)
    centro = [t[0] for t in trazos]
    raster = 1-np.asarray(imagen.convert("L"), dtype=np.float32)/255.
    # Se conservan las líneas descartadas al medir el ancho de las líneas de interés.
    ancho = anchos_visibles(raster, centro, interferencias=() if todos is None else todos)
    candidatas = [np.column_stack((t[0], np.ones(len(t[0])))) for t in trazos if not t[1]]
    uniones = dict(medir_boceto(candidatas, esc))["0.012"]
    desvios = np.array([u["desvio"] for u in uniones]).reshape(-1, 2)
    margen = .001
    return (dict(variacion=ancho[0], entrada=ancho[1], salida=ancho[2],
                 uniones=len(uniones), huecos=int((desvios.min(axis=1) < -margen).sum()),
                 ambos_cortos=int(np.all(desvios < -margen, axis=1).sum()),
                 solapes=int((desvios.max(axis=1) > margen).sum()),
                 distancia_extremos=[u["hueco"] for u in uniones],
                 densidad=densidad.tolist(), longitud_relativa=float(densidad.sum()),
                 profundidad=profundidad_por_zonas(z, largo, detalle, umbrales)),
            limites, (z, largo))


def resumen(dibujos):
    conjuntos = list(dibujos)
    def reunir(clave):
        return [x for d in conjuntos for x in d[clave]]

    return dict(dibujos=len(conjuntos), trazos_grosor=len(reunir("variacion")), trazos_puntas_entrada=len(reunir("entrada")),
                trazos_puntas_salida=len(reunir("salida")), variacion=cuantiles(reunir("variacion")),
                entrada=cuantiles(reunir("entrada")), salida=cuantiles(reunir("salida")),
                uniones=sum(d["uniones"] for d in conjuntos), huecos=sum(d["huecos"] for d in conjuntos),
                ambos_cortos=sum(d["ambos_cortos"] for d in conjuntos), solapes=sum(d["solapes"] for d in conjuntos),
                distancia_extremos=cuantiles(reunir("distancia_extremos")),
                densidad_mediana=np.around(np.median([d["densidad"] for d in conjuntos], axis=0), 4).tolist(),
                longitud_relativa=cuantiles([d["longitud_relativa"] for d in conjuntos]))
