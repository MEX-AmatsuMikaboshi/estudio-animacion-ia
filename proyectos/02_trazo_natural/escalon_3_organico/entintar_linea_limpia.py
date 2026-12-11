"""Entinta superficies orgánicas en CPU y mide sus uniones, solapes y detalles."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

from formas_linea_limpia import unitario

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parents[2] / "herramientas"), str(AQUI.parent / "nivel_6_color"),
                str(AQUI.parent / "nivel_4_3d" / "objetos_reales")]
import pintar_color as color
import trazo_director_v6 as director
from mallas import CarasProyectadas, Rayos
from trazo_espacio3d import Linea
from trazo_linea_limpia import Estilo, agrupar_boceto, arco, pasar_en_limpio, remuestrear

ANCHO, ALTO, LADO = 1920, 1080, 972
MARGEN = np.array(((ANCHO - LADO) // 2, (ALTO - LADO) // 2))
LUZ = unitario(np.array([-.55, .76, -.35]))


class Vista:
    def __init__(self, figura, giro, altura):
        a, b = np.radians((giro % 360, altura))
        rumbo = np.array([np.sin(a) * np.cos(b), np.sin(b), -np.cos(a) * np.cos(b)])
        self.ojo = figura.centro + figura.distancia * rumbo
        frente = -rumbo
        derecha = unitario(np.cross([0., 1., 0.], frente))
        self.giro = np.stack((derecha, np.cross(frente, derecha), frente))
        self.escala = figura.focal

    def a_camara(self, puntos):
        return (puntos - self.ojo) @ self.giro.T

    def proyectar(self, puntos):
        q = self.a_camara(puntos)
        return LADO / 2 + self.escala * q[:, :2] / q[:, 2:3] * [1, -1]


def papel_base(vista, arbol):
    x = np.arange(ANCHO, dtype=np.float32)[None]
    y = np.arange(ALTO, dtype=np.float32)[:, None]
    luz = np.exp(-((x - 815) / 1150)**2 - ((y - 300) / 930)**2)
    px, py = vista.proyectar(np.zeros((1, 3)))[0] + MARGEN
    radio = 131 if arbol else 58
    sombra = np.exp(-((x - px - 12) / radio)**2 - ((y - py + 2) / 13)**2)
    contacto = np.exp(-((x - px) / (.47 * radio))**2 - ((y - py + 1) / 4.2)**2)
    canales = [c + luz * l - sombra * s - contacto * f for c, l, s, f in
               ((235, 15, 20, 34), (231, 16, 17, 31), (215, 24, 13, 25))]
    return Image.fromarray(np.stack(canales, axis=-1).clip(0, 255).astype(np.uint8))


def perfiles(regiones, profundidad, x, y, grupo):
    """La tinta de un límite la pone la pieza visible más cercana al borde."""
    centro = profundidad[y, x]
    claves = grupo[regiones + 1]
    clave = claves[y, x]
    bordes = np.zeros(len(x), dtype=np.float32)
    for r, opacidad in ((3, .90), (4, .24)):
        for dx, dy in ((-r, 0), (0, -r), (r, 0), (0, r), (-r+1, -r+1), (r-1, r-1),
                       (-r+1, r-1), (r-1, -r+1)):
            xn = np.clip(x + dx, 0, regiones.shape[1] - 1)
            yn = np.clip(y + dy, 0, regiones.shape[0] - 1)
            limite = (claves[yn, xn] != clave) & (profundidad[yn, xn] <= centro + .00026)
            bordes[limite] = np.maximum(opacidad, bordes[limite])
    return bordes


def profundidad_en(xy, profundidad, regiones):
    x, y = (xy * color.MUESTRAS).astype(int).clip(0, len(regiones) - 1).T
    return profundidad[y, x], regiones[y, x]


def contrastes(gris, muestras):
    legibles = {}
    for grosor, centros, normales in muestras:
        xy = centros[:, None] + np.linspace(-3., 3., 13)[None, :, None] * normales[:, None]
        perfil = map_coordinates(gris, (xy[..., 1] - .5, xy[..., 0] - .5), order=1, prefilter=False)
        valle = perfil[:, 5:8].min(axis=1)
        contraste = np.minimum(perfil[:, 0], perfil[:, -1]) - valle
        clave = f"{grosor:.2f}"
        med = legibles.setdefault(clave, [0, 0])
        med[0] += 1
        med[1] += int(np.mean(contraste >= 12) >= .70)
    return legibles


class Dibujante:
    def __init__(self, figura, arbol):
        self.figura, self.arbol = figura, arbol
        sup = figura.superficies
        mallas, normales = zip(*(s.malla for s in sup))
        self.malla = np.concatenate(mallas)
        self.normales = np.concatenate(normales)
        self.ids = np.concatenate([np.full(len(m), i, dtype=np.int32) for i, m in enumerate(mallas)])
        self.doble = np.concatenate((self.malla, self.malla[:, ::-1]))
        self.doble_id = np.tile(self.ids, 2)
        self.madera = np.array([s.familia == "madera" for s in sup])
        self.copas = np.flatnonzero([s.familia == "follaje" for s in sup])
        self.disco = np.flatnonzero([s.familia == "disco" for s in sup])
        self.familia = np.where(self.madera, 0, 1 + np.arange(len(sup)))
        self.grupo = np.r_[-1, self.familia]
        self.rgb = np.array([s.base for s in sup], dtype=np.float32)
        self.tinta = np.array([s.borde for s in sup], dtype=np.float32)
        self.petalos = figura.geometria.get("ids_petalos", [])
        self.taller, self.pincel = director.Taller(), director.Pincel()

    def relleno(self, vista, profundidad, triangulo, regiones):
        papel = papel_base(vista, self.arbol)
        y, x = np.nonzero(regiones >= 0)
        pz = profundidad[y, x]
        xy = (np.column_stack((x, y)) + .5) / color.MUESTRAS
        mundo = color.posiciones(vista, xy[:, 0], xy[:, 1], 1 / pz, LADO)
        caras = self.malla
        proyectados = vista.proyectar(caras.reshape(-1, 3)).reshape(-1, 3, 2)
        za = vista.a_camara(caras.reshape(-1, 3))[:, 2].reshape(-1, 3)
        hit = triangulo[y, x] % len(caras)
        q = proyectados[hit]
        ab, ac, d = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0], xy - q[:, 0]
        area = color.cruz(ab, ac)
        u, v = color.cruz(d, ac) / area, color.cruz(ab, d) / area
        pesos = np.column_stack((1 - u - v, u, v)) / za[hit]
        normales = unitario(np.einsum("ij,ijk->ik", pesos, self.normales[hit]))
        reverso = np.einsum("ij,ij->i", normales, vista.ojo - mundo) < 0
        piezas = regiones[y, x]
        rgb = self.rgb[piezas].copy()
        if len(self.disco):
            disco = piezas == self.disco[0]
            abajo = np.einsum("ij,j->i", normales[disco], self.figura.geometria["normal_flor"])
            mezcla = np.clip(-4 * abajo, 0, 1)
            rgb[disco] += mezcla[:, None] * (np.array((136, 148, 77)) - rgb[disco])
        normales[reverso] *= -1
        petalos = np.isin(piezas, self.petalos)
        caras_flor = {self.figura.superficies[p].nombre: [int(np.count_nonzero((piezas == p) & ~reverso)),
                                                         int(np.count_nonzero((piezas == p) & reverso))]
                      for p in self.petalos}
        rgb[petalos & reverso] = .64 * rgb[petalos & reverso] + [64, 57, 64]
        iluminacion = np.einsum("ij,j->i", normales, LUZ)
        tono = .83 + .15 * np.clip((iluminacion + .18) / .48, 0, 1) + .08 * np.clip((iluminacion - .38) / .50, 0, 1)
        tono[petalos] = .91 + .095 * np.clip((iluminacion + .2) / .7, 0, 1)[petalos]
        rgb *= tono[:, None]
        borde = perfiles(regiones, profundidad, x, y, self.grupo)
        rgb += borde[:, None] * (self.tinta[piezas] - rgb)
        # Una cobertura de 2× permite perfilar las capas sin quiebres de píxel.
        r = (*MARGEN, *(MARGEN + LADO))
        sub = LADO * color.MUESTRAS
        capa = np.array(papel.crop(r).resize((sub, sub), Image.Resampling.BILINEAR))
        capa[y, x] = rgb.clip(0, 255).astype(np.uint8)
        return color.reducir(capa, LADO), papel, caras_flor

    def visible(self, xy, z, pieza, profundidad, regiones):
        d, ids = profundidad_en(xy, profundidad, regiones)
        misma = self.grupo[ids + 1] == self.familia[pieza]
        return misma & (d <= 1 / (z - .016))

    def lineas(self, vista, profundidad, regiones):
        grupos, detalles = {}, []
        for i, detalle in enumerate(self.figura.detalles):
            pts = detalle.puntos
            xy = vista.proyectar(pts)
            if arco(xy)[-1] < 2.8:
                continue
            xy, dist = remuestrear(xy, .9)
            origen = arco(vista.proyectar(pts))
            xyz = np.column_stack([np.interp(dist, origen, eje) for eje in pts.T])
            z = vista.a_camara(xyz)[:, 2]
            libres = self.visible(xy, z, detalle.pieza, profundidad, regiones)
            limites = np.flatnonzero(np.diff(np.r_[False, libres, False]))
            for desde, hasta in limites.reshape(-1, 2):
                if hasta - desde < 4:
                    continue
                # El planeador de cilindros toma las curvas abiertas como siluetas.
                linea = Linea("contorno", "silueta", xy[desde:hasta], xyz[desde:hasta], extra={"nombre": f"{i}.{desde}"})
                grupos.setdefault(detalle.pieza, []).append(linea)
                detalles.append((detalle, linea, z[desde:hasta]))
        piezas = [(director.td.Pieza(str(p), "cilindro", 1., 1., 1.), ls) for p, ls in grupos.items()]
        return piezas, detalles

    def entintar(self, lienzo, vista, profundidad, regiones):
        piezas, detalles = self.lineas(vista, profundidad, regiones)
        semilla = self.figura.geometria["semilla"]
        plan, lado = self.pincel.planear_escena(self.taller, piezas, semilla)
        boceto, cuenta = self.taller.dibujar(plan, lado, semilla + 5000)
        self.pincel.ajustar_dibujo(boceto, plan, lado)
        gestos = agrupar_boceto(plan, boceto)
        muestras = []
        for detalle, linea, z in detalles:
            curva, grosores = pasar_en_limpio(linea, gestos[str(detalle.pieza), linea.extra["nombre"]],
                                               Estilo(detalle.grosor, detalle.tinta, afinar=True), 1.)
            dist = arco(linea.P)
            z = np.interp(np.linspace(0, dist[-1], len(curva)), dist, z)
            self.estampar(lienzo, detalle, curva, grosores, z, profundidad, regiones)
            if dist[-1] < 8 or np.mean(detalle.tinta) > 150:
                continue
            indices = np.round(np.linspace(.18, .82, 15) * (len(curva) - 1)).astype(int)
            centro = curva[indices]
            t = unitario(np.gradient(curva, axis=0)[indices])
            normal = t[:, [1, 0]] * (1, -1)
            if all(self.visible(centro + n * normal, z[indices], detalle.pieza, profundidad, regiones).mean() >= .90
                   for n in (-3., 0., 3.)):
                muestras.append((detalle.grosor, centro + MARGEN, normal))
        return {k: int(cuenta.get(k, 0)) for k in ("trazos", "por_la_mano")}, muestras

    def estampar(self, lienzo, detalle, xy, grosores, z, profundidad, regiones):
        minimo = np.maximum(0, np.floor(xy.min(0) - 3)).astype(int)
        maximo = np.minimum(LADO, np.ceil(xy.max(0) + 3)).astype(int)
        ancho, alto = maximo - minimo
        vecindad = np.stack(np.meshgrid(np.arange(-2, 3), np.arange(-2, 3)), axis=-1).reshape(-1, 2)
        pixeles = np.floor(xy).astype(int)[:, None] + vecindad
        distancia = np.linalg.norm(pixeles + .5 - xy[:, None], axis=2)
        alpha = np.clip(grosores[:, None] / 2 + .53 - distancia, 0, 1)
        i, j = np.nonzero((alpha > 0) & ((pixeles >= minimo) & (pixeles < maximo)).all(axis=2))
        pix = pixeles[i, j]
        libre = self.visible(pix + .5, z[i], detalle.pieza, profundidad, regiones)
        x, y = (pix[libre] - minimo).T
        mascara = np.zeros((alto, ancho), dtype=np.uint8)
        np.maximum.at(mascara, (y, x), np.round(alpha[i[libre], j[libre]] * 255).astype(np.uint8))
        lienzo.paste(detalle.tinta, tuple(minimo), Image.fromarray(mascara))

    def uniones(self, vista, profundidad, regiones):
        datos = {}
        for nombre, puntos in self.figura.conexiones:
            xy = vista.proyectar(puntos)
            camino, s = remuestrear(xy, .4)
            z = np.interp(s, arco(xy), vista.a_camara(puntos)[:, 2])
            d, pieza = profundidad_en(camino, profundidad, regiones)
            madera = (self.grupo[pieza + 1] == 0) & (d >= 1 / (z + .010))
            tapado = ~madera & (d > 1 / (z - .010))
            limites = np.flatnonzero(np.diff(np.r_[False, ~(madera | tapado), False]))
            largos = (limites[1::2] - limites[::2]) * s[1]
            datos[nombre] = dict(muestras=len(s), madera=int(madera.sum()), tapadas=int(tapado.sum()),
                                 hueco_max_px=float(largos.max(initial=0.)))
        return datos

    def visibilidad(self, vista, medir_solapes):
        guias = self.figura.detalles
        muestra = np.concatenate([guias[i].puntos[[4, len(guias[i].puntos) // 2, -4]]
                                  for i in np.linspace(0, len(guias) - 1, 24, dtype=int)])
        rayos = Rayos(self.malla, vista.ojo).libres(muestra)
        pantalla = CarasProyectadas(self.malla, vista).libres(muestra)
        solapes = {}
        if medir_solapes:
            solo_copa = np.isin(self.ids, self.copas)
            for pieza in self.copas:
                propia = self.ids == pieza
                caras = self.malla[propia]
                puntos = caras[np.linspace(0, len(caras) - 1, 72, dtype=int)].mean(axis=1)
                despejados = Rayos(caras, vista.ojo).libres(puntos)
                cubiertos = ~Rayos(self.malla[solo_copa & ~propia], vista.ojo).libres(puntos)
                solapes[self.figura.superficies[pieza].nombre] = [int(despejados.sum()), int((despejados & cubiertos).sum())]
        return len(muestra), int(np.count_nonzero(rayos != pantalla)), solapes

    def cuadro(self, giro, altura, medir_solapes=False):
        vista = Vista(self.figura, giro, altura)
        profundidad, triangulo, regiones = color.rasterizar(vista, self.doble, self.doble_id, LADO)
        lienzo, papel, petalos = self.relleno(vista, profundidad, triangulo, regiones)
        mano, detalles = self.entintar(lienzo, vista, profundidad, regiones)
        papel.paste(lienzo, tuple(MARGEN))
        muestras, desacuerdos, solapes = self.visibilidad(vista, medir_solapes)
        datos = dict(giro=giro, altura=altura, mano=mano, muestras=muestras, desacuerdos=desacuerdos,
                     uniones=self.uniones(vista, profundidad, regiones), solapes=solapes, petalos=petalos,
                     detalle=contrastes(np.asarray(papel.convert("L"), dtype=np.float32), detalles))
        return papel, datos, detalles
