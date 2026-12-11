"""Comprobaciones por rayo y por proyección para las escenas de T24."""
from dataclasses import dataclass
from itertools import compress

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

from fija import TRIANGULOS, VERTICES, a_escena, figura, mallas, td, v


def vertices_caja(pieza):
    giro = td.e3._rot(pieza.giro, 0, 0)
    return pieza.centro + (VERTICES * np.asarray(td._tam_e3(pieza)) / 2) @ giro.T


def finamente(puntos, vista):
    """Muestrea todos los tramos con menos de un píxel entre muestras."""
    xy = vista.proyectar(puntos)
    pasos = np.maximum(1, np.ceil(np.linalg.norm(np.diff(xy, axis=0), axis=1) / .6)).astype(int)
    if pasos.sum() > 16 * v.LADO:
        raise ValueError("La guía supera el límite de muestras por línea.")
    inicios = np.r_[0, np.cumsum(pasos[:-1])]
    i = np.repeat(np.arange(len(pasos)), pasos)
    u = (np.arange(len(i)) - inicios[i]) / pasos[i]
    return np.vstack((puntos[i] + u[:, None] * (puntos[i + 1] - puntos[i]), puntos[-1]))


class MallaVisible:
    def __init__(self, triangulos, vista):
        self.vista = vista
        self.caras = mallas.CarasProyectadas(triangulos, vista)
        self.triangulos = triangulos
        self.minimo = self.caras.minimo.min(0)
        self.maximo = self.caras.maximo.max(0)
        self.por_bloque = {}

    def rayos(self, puntos, xy):
        """Descarta triángulos ajenos al bloque, luego cruza los rayos en 3D."""
        visibles = np.ones(len(puntos), bool)
        bloques = np.floor(xy / 24).astype(int)
        for b in np.unique(bloques, axis=0):
            clave = tuple(b)
            if clave not in self.por_bloque:
                lo, hi = b * 24 - 1e-8, (b + 1) * 24 + 1e-8
                candidatas = np.all(self.caras.minimo <= hi, axis=1) & np.all(self.caras.maximo >= lo, axis=1)
                self.por_bloque[clave] = (mallas.Rayos(self.triangulos[candidatas], self.vista.ojo)
                                         if candidatas.any() else None)
            rayos = self.por_bloque[clave]
            if rayos is not None:
                indices = np.flatnonzero(np.all(bloques == b, axis=1))
                visibles[indices] = rayos.libres(puntos[indices])
        return visibles


class CajaVisible(MallaVisible):
    def __init__(self, pieza, vista):
        super().__init__(vertices_caja(pieza)[TRIANGULOS], vista)
        self.fig = figura(pieza, vista)

    def rayos(self, puntos, xy):
        cam = self.vista.cam
        q = (puntos - self.vista.pivote) @ self.vista.giro.T
        a, b = td.intervalo(self.fig, cam.posicion, q - cam.posicion)
        return ~((b >= a - 1e-12) & (a > 1e-9) & (a < 1 - mallas.MARGEN))


class EsferaVisible:
    def __init__(self, pieza, vista):
        self.vista = vista
        self.fig = figura(pieza, vista)
        self.radio = pieza.ancho / 2
        self.centro = vista.a_camara(pieza.centro[None])[0]
        self.caras = self

    def rayos(self, puntos, xy):
        cam = self.vista.cam
        q = (puntos - self.vista.pivote) @ self.vista.giro.T
        a, b = td.intervalo(self.fig, cam.posicion, q - cam.posicion)
        return ~((b >= a) & (a > 1e-9) & (a < 1 - mallas.MARGEN))

    def libres(self, puntos):
        """Sobre el papel, limita cada rayo a la profundidad del punto y mide su distancia al centro."""
        q = self.vista.a_camara(puntos)
        direccion = q / q[:, 2:3]
        fondo = (direccion @ self.centro) / np.sum(direccion ** 2, axis=1)
        cercano = np.clip(fondo, 0, q[:, 2] * (1 - mallas.MARGEN))
        delta = direccion * cercano[:, None] - self.centro
        return np.sum(delta ** 2, axis=1) >= self.radio ** 2 - 1e-13


@dataclass
class Guia:
    puntos: np.ndarray
    sub: str
    nombre: str
    cerrada: bool = False


def guias_solido(pieza, vista):
    lineas = td.e3.lineas_de(figura(pieza, vista), vista.cam, n_curva=721)
    for l in lineas:
        if l.tipo == "contorno":
            nombre = str(l.extra.get("vertices", l.sub))
            yield Guia(a_escena(l.P3, vista), l.sub, nombre, l.cerrada)


class Auditoria:
    def __init__(self, vista, solidos):
        self.vista = vista
        self.solidos = solidos
        self.muestras = {"guias": 0, "tinta": 0}
        self.desacuerdos = {"guias": 0, "tinta": 0}
        self.tapados = {"guias": {}, "tinta": {}}
        self.limites = None
        if len(solidos) >= 12:
            # Una guía corta sólo puede quedar tapada por las piezas cuya proyección
            # alcanza su rectángulo. La comparación por punto se conserva dentro de él.
            self.limites = (
                np.asarray([getattr(s, "minimo", [-np.inf, -np.inf]) for s in solidos.values()]) - 1e-8,
                np.asarray([getattr(s, "maximo", [np.inf, np.inf]) for s in solidos.values()]) + 1e-8,
            )

    def libres(self, puntos, origen, dominio, omitir=()):
        xy = self.vista.proyectar(puntos)
        libre = np.ones(len(puntos), bool)
        solidos = self.solidos.items()
        if self.limites is not None and len(xy):
            bajo, alto = self.limites
            cercanos = np.all((bajo <= xy.max(axis=0)) & (alto >= xy.min(axis=0)), axis=1)
            solidos = compress(solidos, cercanos)
        for nombre, solido in solidos:
            if nombre in omitir:
                continue
            candidatos = np.ones(len(puntos), bool)
            if isinstance(solido, MallaVisible):
                candidatos = np.all((xy >= solido.minimo - 1e-8) & (xy <= solido.maximo + 1e-8), axis=1)
            if not candidatos.any():
                continue
            rayos = solido.rayos(puntos[candidatos], xy[candidatos])
            control = solido.caras.libres(puntos[candidatos])
            diferencias = int(np.count_nonzero(rayos != control))
            self.muestras[dominio] += len(rayos)
            self.desacuerdos[dominio] += diferencias
            if diferencias:
                raise AssertionError((dominio, origen, nombre, diferencias, puntos[candidatos][rayos != control][:3]))
            n = np.count_nonzero(~rayos)
            if n:
                par = f"{nombre}>{origen}"
                self.tapados[dominio][par] = self.tapados[dominio].get(par, 0) + int(n)
            libre[candidatos] &= rayos
        return libre

    def recortar(self, pieza, guias, omisiones=()):
        lineas, cuenta = [], {}
        for guia in guias:
            puntos = finamente(guia.puntos, self.vista)
            libre = self.libres(puntos, pieza.nombre, "guias", omisiones)
            cuenta[guia.nombre] = dict(muestras=len(libre), visibles=int(libre.sum()))
            lineas.extend(v.fragmentos(puntos, libre, self.vista, guia.sub, guia.cerrada, guia.nombre))
        return lineas, cuenta


def profundidad_de_guia(xy, linea, vista):
    """Asigna a la tinta la profundidad proyectada del tramo de guía más cercano."""
    guia = linea.P
    _, i = cKDTree(guia).query(xy)
    indices = np.column_stack((np.maximum(i - 1, 0), np.minimum(i, len(guia) - 2)))
    a = guia[indices]
    d = guia[indices + 1] - a
    u = np.sum((xy[:, None] - a) * d, axis=2) / np.maximum(np.sum(d ** 2, axis=2), 1e-18)
    u = np.clip(u, 0, 1)
    mas_cerca = np.argmin(np.sum((xy[:, None] - a - u[..., None] * d) ** 2, axis=2), axis=1)
    fila = np.arange(len(xy))
    j, t = indices[fila, mas_cerca], u[fila, mas_cerca]
    z = vista.a_camara(linea.P3)[:, 2]
    profundidad = 1 / ((1 - t) / z[j] + t / z[j + 1])
    q = np.column_stack(((xy - v.LADO / 2) * [1, -1] / vista.escala, np.ones(len(xy))))
    return a_escena(q * profundidad[:, None] + vista.cam.posicion, vista)


def pintar(dibujo, plan, auditoria, omisiones, colores, hasta_ms=None):
    """Recorta también el grosor y los desvíos del pincel en cada píxel con tinta."""
    imagen = Image.new("RGB", (v.LADO, v.LADO), "white")
    pixeles = {}
    tiempo = 0
    for trazo, t in zip(dibujo, plan, strict=True):
        pausa = trazo["pausa_ms"]
        if hasta_ms is not None and hasta_ms < tiempo + pausa:
            break
        fin = tiempo + (pausa + float(trazo["xy_t"][-1, 2]))
        # El corte global y la suma por trazo pueden redondear distinto al llegar al mismo instante.
        limite = hasta_ms - tiempo if hasta_ms is not None and hasta_ms < fin - 1e-7 else None
        tiempo = fin
        xy = trazo["xy_t"][:, :2]
        lo = np.maximum(0, np.floor(xy.min(0) - 8)).astype(int)
        hi = np.minimum(v.LADO, np.ceil(xy.max(0) + 8)).astype(int)
        tam = tuple(hi - lo)
        capa = Image.new("L", tuple(n * v.SS for n in tam))
        grosor, color = colores.get(t.linea.extra["nombre"], (v.GROSOR, (25, 25, 30)))
        td.e3.pintar(ImageDraw.Draw(capa), [trazo], desp=-lo, zoom=v.SS, grosor=grosor,
                     colores={"contorno": 255}, hasta_ms=limite)
        alpha = np.array(capa.resize(tam, Image.Resampling.LANCZOS))
        y, x = np.nonzero(alpha)
        centros = np.column_stack((x, y)) + lo + .5
        puntos = profundidad_de_guia(centros, t.linea, auditoria.vista)
        libres = auditoria.libres(puntos, t.pieza, "tinta", omisiones[t.pieza])
        for punto, direccion in t.linea.extra["cortes"]:
            delta = centros - punto
            libres &= ~((delta @ direccion > 0) & (np.sum(delta ** 2, axis=1) < 12 ** 2))
        alpha[y[~libres], x[~libres]] = 0
        assert not alpha[y[~libres], x[~libres]].any()
        pixeles[t.pieza] = pixeles.get(t.pieza, 0) + int(np.count_nonzero(alpha >= 45))
        imagen.paste(color, tuple(lo), Image.fromarray(alpha))
    return imagen, pixeles


def dibujar(taller, perfil, grupos, auditoria, semilla, omisiones, colores=None):
    plan, lado = perfil.planear_escena(taller, grupos, semilla)
    dibujo, cuenta = taller.dibujar(plan, lado, semilla + 5000)
    perfil.ajustar_dibujo(dibujo, plan, lado)
    imagen, pixeles = pintar(dibujo, plan, auditoria, omisiones, colores or {})
    lineas = [l for _, grupo in grupos for l in grupo]
    medidas = td.medir_forma(dibujo, lineas, lado)
    repasos = sum(d["repaso"] for d in dibujo)
    assert repasos <= int(perfil.limite * (len(dibujo) - repasos))
    return imagen, dict(**cuenta, **medidas, repasos=repasos, pixeles=pixeles,
                        muestras=auditoria.muestras, desacuerdos=auditoria.desacuerdos, tapados=auditoria.tapados)
