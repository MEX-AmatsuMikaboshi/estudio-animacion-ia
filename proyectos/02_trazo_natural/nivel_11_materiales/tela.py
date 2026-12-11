"""Caída de tela en CPU y comprobación de contacto en la pose final."""
from collections import defaultdict

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import ConvexHull

from cubiertos import cadenas
from ensambles import curva, v
from profundidad import MallaVisible


class Obstaculo:
    def __init__(self, vertices):
        hull = ConvexHull(vertices)
        planos = np.unique(np.round(hull.equations, 9), axis=0)
        self.normal, self.offset = planos[:, :3].copy(), planos[:, 3].copy()
        self.minimo, self.maximo = vertices.min(0), vertices.max(0)

    def distancias(self, puntos):
        return puntos @ self.normal.T + self.offset

    def resolver(self, puntos, margen):
        candidatos = np.flatnonzero(
            ((puntos > self.minimo-margen) & (puntos < self.maximo+margen)).all(axis=1))
        if not len(candidatos):
            return
        distancias = self.distancias(puntos[candidatos])
        plano = distancias.argmax(axis=1)
        correccion = np.maximum(margen-distancias[np.arange(len(plano)), plano], 0)
        puntos[candidatos] += correccion[:, None]*self.normal[plano]

    def resolver_caras(self, nodos, ids, margen, vertical=False):
        caras = nodos[ids]
        cerca = ((caras.max(1) >= self.minimo-margen)
                 & (caras.min(1) <= self.maximo+margen)).all(axis=1)
        if not cerca.any():
            return
        ids = ids[cerca]
        distancia = self.distancias(caras[cerca])
        # Un mismo plano debe separar los tres nodos para que la cara quede fuera.
        menores = distancia.min(axis=1)
        if vertical:
            alza = np.divide(margen-menores, self.normal[:, 1],
                             out=np.full_like(menores, np.inf), where=self.normal[:, 1] > .07)
            alza[menores >= margen] = 0
            plano = alza.argmin(axis=1)
        else:
            plano = menores.argmax(axis=1)
        restos = distancia[np.arange(len(plano)), :, plano]
        falta = np.maximum(margen-restos, 0)
        direcciones = self.normal[plano]
        if vertical:
            falta /= np.maximum(direcciones[:, 1, None], .07)
            direcciones = np.broadcast_to([0., 1., 0.], direcciones.shape)
        correccion = np.zeros_like(nodos)
        total = np.zeros(len(nodos))
        np.add.at(correccion, ids, falta[:, :, None]*direcciones[:, None, :])
        np.add.at(total, ids, falta > 0)
        nodos += correccion/np.maximum(total[:, None], 1)

    def auditar(self, triangulos):
        """Recorta cada cara contra los semiespacios, incluyendo puntos entre nodos."""
        candidatos = triangulos[
            ((triangulos.max(1) >= self.minimo) & (triangulos.min(1) <= self.maximo)).all(axis=1)]
        intersectan = 0
        for cara in candidatos:
            poligono = cara
            distancias = self.distancias(cara) + .0001
            activos = (distancias.min(0) < 0) & (distancias.max(0) > 0)
            if (distancias.min(0) > 0).any():
                continue
            for normal, offset in zip(self.normal[activos], self.offset[activos], strict=True):
                siguiente = np.roll(poligono, -1, axis=0)
                da, db = poligono @ normal + offset + .0001, siguiente @ normal + offset + .0001
                parte = []
                for a, b, fa, fb in zip(poligono, siguiente, da, db, strict=True):
                    if fa <= 0:
                        parte.append(a)
                    if (fa <= 0) != (fb <= 0):
                        parte.append(a + fa/(fa-fb)*(b-a))
                if not parte:
                    break
                poligono = np.asarray(parte)
            else:
                intersectan += 1

        # La mayor distancia firmada a los planos es una cota inferior
        # de la holgura real al sólido cuando es positiva.
        u, w = np.triu_indices(9)
        bary = np.column_stack((u/8, (w-u)/8, (8-w)/8))
        holgura = min(float(self.distancias((bary @ lote).reshape(-1, 3)).max(axis=1).min())
                      for lote in np.array_split(triangulos, max(1, (len(triangulos)+31)//32)))
        return dict(triangulos_interiores=intersectan, candidatos=len(candidatos),
                    muestras=len(triangulos)*len(bary), holgura_muestreada_mm=holgura)


def enlaces_de_malla(xz):
    h, w = xz.shape[:2]
    ids = np.arange(h*w).reshape(h, w)
    malla = xz.reshape(-1, 2)
    configuraciones = [(0, 1, .94), (1, 0, .94), (1, 1, .63), (1, -1, .63),
                       (0, 2, 1.), (2, 0, 1.)]
    enlaces = []
    for dy, dx, rigidez in configuraciones:
        izq, der = max(0, -dx), min(w, w-dx)
        a = ids[:h-dy, izq:der]
        b = ids[dy:, izq+dx:der+dx]
        periodos = np.indices(a.shape)[0 if dy else 1] % (2*(dy or abs(dx)))
        for fase in range(2):
            mascara = (periodos < (dy or abs(dx))) == (fase == 0)
            i, j = a[mascara], b[mascara]
            reposo = np.linalg.norm(malla[j]-malla[i], axis=1)
            enlaces.append((i, j, reposo, rigidez, max(dy, abs(dx)) == 2))
    return enlaces


def suavizar_tension_vertical(p, enlaces):
    """Afloja picos de tensión levantando el punto más bajo de cada unión."""
    for i, j, largo, _, flex in enlaces:
        if flex:
            continue
        delta = p[j]-p[i]
        tramo_horizontal2 = delta[:, 0]**2+delta[:, 2]**2
        desnivel = np.sqrt(np.maximum((largo*1.22)**2-tramo_horizontal2, 0))
        p[i, 1] += np.maximum(delta[:, 1]-desnivel, 0)
        p[j, 1] += np.maximum(-delta[:, 1]-desnivel, 0)


def malla_de_tela(posiciones, reposo, fijados, obstaculos, *, flexion, margen,
                  traccion=1., gravedad=9810., guia_profundidad=0.):
    forma = posiciones.shape
    p = posiciones.reshape(-1, 3).copy()
    anterior = p.copy()
    profundidad_inicial = p[:, 2].copy()
    enlaces = enlaces_de_malla(reposo)
    rigidez_grupos = [(i, j, largo, fuerza*(flexion if flex else traccion))
                      for i, j, largo, fuerza, flex in enlaces]
    libres = (~fijados).reshape(-1).astype(float)
    grupos = [(i, j, largo, fuerza,
               libres[i]/np.maximum(libres[i]+libres[j], 1),
               libres[j]/np.maximum(libres[i]+libres[j], 1))
              for i, j, largo, fuerza in rigidez_grupos]
    dt = 1/90
    caida = np.array([0, -gravedad*dt**2, 0])
    for _ in range(216):
        velocidad = (p-anterior)*.92
        anterior[:] = p
        p += (velocidad + caida)*libres[:, None]
        p[:, 2] += (profundidad_inicial-p[:, 2])*guia_profundidad*libres
        for _ in range(6):
            for i, j, largo, fuerza, wi, wj in grupos:
                delta = p[j]-p[i]
                dist = np.linalg.norm(delta, axis=1)
                correccion = delta*(fuerza*(1-largo/np.maximum(dist, 1e-9)))[:, None]
                p[i] += correccion*wi[:, None]
                p[j] -= correccion*wj[:, None]
            for obstaculo in obstaculos.values():
                obstaculo.resolver(p, margen)
    antes_de_corregir = p.copy()
    ids = caras_de_malla(*forma[:2])
    mejores = None
    desplazamiento = (antes_de_corregir.reshape(forma)-posiciones)
    for suavidad, guia in ((0, 0), (1.2, 0), (1.2, .35), (1.2, .65), (1.2, 1.0)):
        if suavidad:
            desplazamiento_suave = gaussian_filter(desplazamiento, (suavidad, suavidad, 0), mode="nearest")
            desplazamiento_suave[:, :, [0, 2]] *= (1-guia)
            p = (posiciones + desplazamiento_suave).reshape(-1, 3)
        for _ in range(45):
            for obstaculo in obstaculos.values():
                obstaculo.resolver_caras(p, ids, 1.2, vertical=bool(guia))
        if guia:
            for _ in range(10):
                suavizar_tension_vertical(p, enlaces)
                for obstaculo in obstaculos.values():
                    obstaculo.resolver_caras(p, ids, 1.2, vertical=True)
        cruces = cruces_de_tela(p[ids])
        if mejores is None or cruces["pares_con_cruce"] < mejores[0]["pares_con_cruce"]:
            mejores = cruces, p, suavidad, guia
        if not cruces["pares_con_cruce"]:
            break
    cruces, p, suavidad, guia = mejores
    cambio_maximo = float(np.linalg.norm(antes_de_corregir-anterior, axis=1).max())
    estiramientos = np.concatenate(
        [np.linalg.norm(p[j]-p[i], axis=1)/largo-1 for i, j, largo, _, flex in enlaces if not flex])
    datos = dict(pasos=216, dt_s=dt, nodos=len(p), flexion=flexion, margen_nodos_mm=margen,
                 cambio_maximo_ultimo_paso_mm=cambio_maximo,
                 correccion_maxima_de_pose_mm=float(np.linalg.norm(p-antes_de_corregir, axis=1).max()),
                 suavizado_del_desplazamiento_en_celdas=suavidad, fraccion_de_guia_horizontal=guia,
                 cruces_propios=cruces,
                 estiramiento_p95_pct=float(np.quantile(estiramientos, .95)*100),
                 estiramiento_maximo_pct=float(estiramientos.max()*100))
    return p.reshape(forma), datos


def borde_de_malla(filas, columnas):
    ids = np.arange(filas*columnas).reshape(filas, columnas)
    return np.r_[ids[0], ids[1:, -1], ids[-1, -2::-1], ids[-2:0:-1, 0]]


def caras_de_malla(filas, columnas):
    ids = np.arange(filas*columnas).reshape(filas, columnas)
    a, b, c, d = (i.ravel() for i in (ids[:-1, :-1], ids[:-1, 1:], ids[1:, 1:], ids[1:, :-1]))
    return np.vstack((np.column_stack((a, b, c)), np.column_stack((a, c, d))))


def cruces_de_tela(caras):
    """Busca cruces propios entre caras, sin contar los bordes que se tocan."""
    minimos, maximos = caras.min(1), caras.max(1)
    orden = np.argsort(minimos[:, 0])
    cortes = np.searchsorted(minimos[orden, 0], maximos[orden, 0], side="right")
    primeras, segundas = [], []
    for pos, i in enumerate(orden):
        otros = orden[pos+1:cortes[pos]]
        cerca = ((maximos[otros, 1:] >= minimos[i, 1:])
                 & (maximos[i, 1:] >= minimos[otros, 1:])).all(axis=1)
        primeras.extend([i]*int(cerca.sum()))
        segundas.extend(otros[cerca])
    a, b = caras[primeras], caras[segundas]
    eps = 1e-7

    def corta_arista(origen, delta, otra):
        e, f = otra[:, 1]-otra[:, 0], otra[:, 2]-otra[:, 0]
        p = np.cross(delta, f)
        det = np.sum(e*p, axis=1)
        inv = np.divide(1., det, out=np.zeros_like(det), where=abs(det) > eps)
        d = origen-otra[:, 0]
        q = np.cross(d, e)
        u = np.sum(d*p, axis=1)*inv
        v = np.sum(delta*q, axis=1)*inv
        t = np.sum(f*q, axis=1)*inv
        return (t > eps) & (t < 1-eps) & (u >= -eps) & (v >= -eps) & (u+v <= 1+eps)

    cruzadas = np.zeros(len(a), dtype=bool)
    for primera, segunda in ((a, b), (b, a)):
        for edge in range(3):
            cruzadas |= corta_arista(primera[:, edge], primera[:, (edge+1)%3]-primera[:, edge], segunda)

    normal = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0])
    separacion = np.einsum("ik,ijk->ij", normal, b-a[:, :1])
    coplanares = (abs(separacion) <= eps*np.linalg.norm(normal, axis=1)[:, None]).all(axis=1)
    for i in np.flatnonzero(coplanares & ~cruzadas):
        normal_unitaria = normal[i]/max(np.linalg.norm(normal[i]), eps)
        bordes = [np.roll(c, -1, axis=0)-c for c in (a[i], b[i])]
        ejes = np.cross(np.concatenate(bordes), normal_unitaria)
        p, q = a[i]@ejes.T, b[i]@ejes.T
        cruzadas[i] = np.all(np.minimum(p.max(0), q.max(0))-np.maximum(p.min(0), q.min(0)) > eps)
    pares = [[int(primeras[i]), int(segundas[i])] for i in np.flatnonzero(cruzadas)]
    return dict(pares_candidatos=len(a), pares_con_cruce=len(pares), indices=pares)


class Tela:
    """Malla abierta de dos vistas. Sólo salen perímetro, silueta y guías elegidas."""
    def __init__(self, nombre, malla, detalles, escala):
        self.pieza = v.td.Pieza(nombre, "cilindro", 1., 1., 1.)
        self.vertices = malla.reshape(-1, 3)/escala
        self.detalles = detalles
        caras = caras_de_malla(*malla.shape[:2])
        self.triangulos = self.vertices[caras]
        a, b, c = self.triangulos.transpose(1, 0, 2)
        self.normales = np.cross(b-a, c-a)
        mapa = defaultdict(list)
        for cara, ids_cara in enumerate(caras):
            for i, j in zip(ids_cara, np.roll(ids_cara, -1), strict=True):
                mapa[tuple(sorted((i, j)))].append(cara)
        interiores = {a: f for a, f in mapa.items() if len(f) == 2}
        self.aristas = np.asarray(list(interiores))
        self.adyacentes = np.asarray(list(interiores.values()))
        self.borde = borde_de_malla(*malla.shape[:2])

    def solido(self, vista):
        return MallaVisible(self.triangulos, vista)

    def guias(self, vista):
        frente = np.einsum("ij,ij->i", self.normales, vista.ojo-self.triangulos[:, 0]) > 0
        cruza = frente[self.adyacentes[:, 0]] != frente[self.adyacentes[:, 1]]
        yield curva(self.vertices[self.borde], "borde_tela", sub="silueta")
        for i, camino in enumerate(cadenas(self.aristas[cruza])):
            puntos = self.vertices[camino]
            if np.linalg.norm(np.diff(puntos, axis=0), axis=1).sum() >= .20:
                yield curva(puntos, f"quiebre_tela_{i}", False, "silueta")
        yield from self.detalles


def dobladillo(malla, escala, ancho=.23):
    # Hilera a pocos milímetros del perímetro sobre la misma superficie.
    borde = borde_de_malla(*malla.shape[:2])
    f, c = np.unravel_index(borde, malla.shape[:2])
    vecino_f = np.clip(f, 1, malla.shape[0]-2)
    vecino_c = np.clip(c, 1, malla.shape[1]-2)
    puntos = (1-ancho)*malla[f, c] + ancho*malla[vecino_f, vecino_c]
    return curva(puntos/escala, "junta_dobladillo", sub="arista")
