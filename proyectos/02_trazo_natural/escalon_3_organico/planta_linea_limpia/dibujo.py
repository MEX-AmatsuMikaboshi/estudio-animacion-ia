"""Proyecta la planta e imprime su tinta por encima de las superficies visibles."""
import os
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import minimum_filter, map_coordinates

os.environ["CUDA_VISIBLE_DEVICES"] = ""
AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
sys.path[:0] = [str(AQUI), str(PROYECTO / "nivel_6_color"), str(AQUI.parents[3] / "herramientas")]
import pintar_color as color
import trazo_director_v6 as director
import torch
from modelo import HOJA_PRUEBA, MACETA, MADERA, PRIMERA_HOJA, TIERRA, construir, unitario
from trazo_espacio3d import Linea
from trazo_linea_limpia import Estilo, agrupar_boceto, arco, pasar_en_limpio, remuestrear


LADO, ANCHO = 1080, 1920
MARGEN = (ANCHO - LADO) // 2
SEMILLA = 3805
LUZ = unitario(np.array([-.43, .81, -.40]))
PALETA = np.array([(148, 147, 80), (206, 131, 98), (115, 94, 66), (125, 159, 99), (116, 146, 90),
                   (107, 146, 102), (134, 167, 109), (114, 154, 110), (116, 148, 95), (100, 141, 107),
                   (156, 177, 107), (132, 155, 102), (145, 173, 118)], dtype=float)


class Vista:
    def __init__(self, ojo, centro, escala, arriba=(0, 1, 0)):
        self.ojo = np.asarray(ojo)
        frente = unitario(centro - self.ojo)
        derecha = unitario(np.cross(arriba, frente))
        self.giro = np.stack((derecha, np.cross(frente, derecha), frente))
        self.escala = escala

    @classmethod
    def orbital(cls, grado, altura):
        a, b = np.radians((grado % 360, altura))
        centro = np.array((-15., 342., 8.))
        rumbo = np.array([np.sin(a) * np.cos(b), np.sin(b), -np.cos(a) * np.cos(b)])
        return cls(centro + 1450 * rumbo, centro, 1835)

    @classmethod
    def acercamiento(cls, hoja):
        centro = hoja.superficie(.52, 0)
        normal = unitario(hoja.normal + .14 * hoja.lado + .06 * hoja.eje)
        return cls(centro + 830 * normal, centro, 2850, .57 * hoja.eje + .82 * hoja.lado)

    def a_camara(self, puntos):
        return (puntos - self.ojo) @ self.giro.T

    def proyectar(self, puntos):
        q = self.a_camara(puntos)
        return LADO / 2 + self.escala * q[:, :2] / q[:, 2:3] * [1, -1]


def fondo(vista, cerca):
    x, y = np.meshgrid(np.arange(ANCHO, dtype=np.float32), np.arange(LADO, dtype=np.float32))
    luz = np.exp(-((x - 794) / 910)**2 - ((y - 300) / 870)**2)
    rgb = np.array([236., 230., 213.]) + luz[..., None] * [14., 15., 18.]
    if not cerca:
        px, py = vista.proyectar(np.array([[0., 0., 0.]]))[0] + [MARGEN, 0]
        sombra = np.exp(-((x - px - 29) / 139)**2 - ((y - py + 4) / 18)**2)
        borde = np.exp(-((x - px) / 94)**4 - ((y - py + 2) / 5.2)**2)
        rgb -= (sombra * 22 + borde * 26)[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


def pintar_superficies(vista, malla, cerca):
    caras, normales, piezas = malla
    inv, ids, regiones = color.rasterizar(vista, caras, piezas, LADO)
    y, x = np.nonzero(ids >= 0)
    i = ids[y, x]
    pieza = regiones[y, x]
    ss = color.MUESTRAS
    px, py = (x + .5) / ss, (y + .5) / ss
    mundo = color.posiciones(vista, px, py, 1 / inv[y, x], LADO)
    proyectados = vista.proyectar(caras.reshape(-1, 3)).reshape(-1, 3, 2)[i]
    ab, ac = proyectados[:, 1] - proyectados[:, 0], proyectados[:, 2] - proyectados[:, 0]
    d = np.column_stack((px, py)) - proyectados[:, 0]
    area = color.cruz(ab, ac)
    u, v = color.cruz(d, ac) / area, color.cruz(ab, d) / area
    pesos = np.column_stack((1 - u - v, u, v))
    profundidades = vista.a_camara(caras.reshape(-1, 3))[:, 2].reshape(-1, 3)[i]
    normales = unitario(np.einsum("ij,ijk->ik", pesos / profundidades, normales[i]))
    hoja = pieza >= PRIMERA_HOJA
    reverso = hoja & (np.einsum("ij,ij->i", normales, vista.ojo - mundo) < 0)
    normales[reverso] *= -1
    incide = normales @ LUZ
    base = PALETA[pieza].copy()
    base[reverso] = .52 * base[reverso] + [72, 83, 53]
    tono = .79 + .22 * np.clip((incide + .27) / .49, 0, 1) + .14 * np.clip((incide - .42) / .54, 0, 1)
    rgb = base * tono[:, None]
    # Las pequeñas diferencias de esmalte siguen la altura de la maceta.
    barro = pieza == MACETA
    rgb[barro] += (3.5 * np.sin(mundo[barro, 1] * .16))[:, None]
    # La misma máscara une el tallo, la rama y los pecíolos antes de entintar su perfil.
    for r, radio, tinta in ((MADERA, 3, (83, 91, 53)), (MACETA, 5, (115, 73, 55))):
        mascara = regiones == r
        borde = (pieza == r) & ~minimum_filter(mascara, size=radio)[y, x]
        rgb[borde] = tinta

    # La curva exterior de una hoja alabeada puede quedar detrás de su propio pliegue.
    # Se entinta ese perfil aparente desde la máscara y se deja intacta la pieza delante.
    desplazamiento = ((-2, 0), (2, 0), (0, -2), (0, 2))
    silueta = np.zeros(len(x), dtype=bool)
    for dx, dy in desplazamiento:
        xn, yn = np.clip(x + dx, 0, inv.shape[1] - 1), np.clip(y + dy, 0, inv.shape[0] - 1)
        silueta |= (regiones[yn, xn] != pieza) & (inv[yn, xn] < inv[y, x] - 2e-6)
    sombra_borde = hoja & silueta
    rgb[sombra_borde] = .50 * (rgb[sombra_borde] + [40, 60, 47])

    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    crema = fondo(vista, cerca)
    recorte = crema.crop((MARGEN, 0, MARGEN + LADO, LADO))
    capa = np.array(recorte.resize((LADO * ss, LADO * ss), Image.Resampling.NEAREST))
    capa[y, x] = rgb
    return color.reducir(capa, LADO), crema, inv, regiones


def profundidades(xy, inv, regiones):
    sub = (xy * color.MUESTRAS).astype(int).clip(0, inv.shape[0] - 1)
    x, y = sub.T
    return inv[y, x], regiones[y, x]


def visible(xy, z, inv, regiones, trazo):
    depth, pieza = profundidades(xy, inv, regiones)
    margen = 2.4 if trazo.tipo == "borde" else 1.25
    in_frame = ((xy >= 0) & (xy < LADO)).all(axis=1)
    libre = (depth <= 1 / np.maximum(z - margen, 1)) & in_frame
    if trazo.tipo in ("central", "lateral"):
        libre &= pieza == trazo.pieza
    return libre


def tinta(imagen, trazo, xy, grosores, z, inv, regiones):
    """Estampa cobertura suavizada y recorta cada píxel por la profundidad de la guía."""
    minimo = np.maximum(0, np.floor(xy.min(0) - 4)).astype(int)
    maximo = np.minimum(LADO, np.ceil(xy.max(0) + 4)).astype(int)
    ancho, alto = maximo - minimo
    if min(ancho, alto) <= 0:
        return np.zeros((0, 0)), minimo
    offsets = np.stack(np.meshgrid(np.arange(-2, 3), np.arange(-2, 3)), axis=-1).reshape(-1, 2)
    pix = np.floor(xy).astype(int)[:, None] + offsets
    d = np.linalg.norm(pix + .5 - xy[:, None], axis=2)
    alpha = np.clip(grosores[:, None] / 2 + .54 - d, 0, 1)
    j, k = np.nonzero((alpha > 0) & ((pix >= minimo) & (pix < maximo)).all(axis=2))
    p = pix[j, k]
    # La línea no cubre una pieza cercana cuando se cruza con ella.
    libres = visible(p + .5, z[j], inv, regiones, trazo)
    ix, iy = (p[libres] - minimo).T
    mascara = np.zeros((alto, ancho), dtype=np.float32)
    np.maximum.at(mascara, (iy, ix), alpha[j[libres], k[libres]])
    imagen.paste(trazo.color, tuple(minimo), Image.fromarray(np.rint(mascara * 255).astype(np.uint8)))
    return mascara, minimo


def valores(imagen, xy):
    return map_coordinates(imagen, (xy[..., 1] - .5, xy[..., 0] - .5), order=1, prefilter=False, cval=0)


def longitud_huecos(muestras, paso, cerrado=False):
    if cerrado and muestras.any() and not muestras.all():
        muestras = np.roll(muestras, -np.flatnonzero(~muestras)[0])
    bordes = np.flatnonzero(np.diff(np.r_[False, muestras, False]))
    return ((bordes[1::2] - bordes[::2]) * paso).tolist()


def comprobar_borde(xy, libres, mascara, origen):
    largo = arco(xy)
    if not mascara.size:
        return [float(largo[-1])] if libres.any() else []
    centro = xy - origen
    # Varios puntos alrededor del centro toleran el desplazamiento de la mano y el antialias.
    puntos = centro[:, None] + np.array([[0, 0], [.55, 0], [-.55, 0], [0, .55], [0, -.55]])
    sin_tinta = valores(mascara, puntos).max(1) < .14
    segmentos = longitud_huecos((libres & sin_tinta)[:-1], largo[-1] / (len(xy) - 1), cerrado=True)
    return [float(s) for s in segmentos if s > 2]


def puntos_de_detalle(trazo, vista, inv, regiones):
    p = trazo.puntos
    xy = vista.proyectar(p)
    s = arco(xy)
    longitud = s[-1]
    marcas = np.linspace(.15, .85, 49) * longitud
    xyz = np.column_stack([np.interp(marcas, s, eje) for eje in p.T])
    centros = vista.proyectar(xyz)
    t = unitario(np.gradient(centros, axis=0))
    n = t[:, [1, 0]] * [1., -1.]
    z = vista.a_camara(xyz)[:, 2]
    sin_tapado = visible(centros, z, inv, regiones, trazo)
    libres = sin_tapado.copy()
    # Ambos flancos pertenecen a la misma hoja. Así no se confunde un borde con una nervadura.
    for lado in (-1, 1):
        _, piezas = profundidades(centros + lado * n * 3, inv, regiones)
        libres &= piezas == trazo.pieza
    centros[:, 0] += MARGEN
    return centros, n, libres, float(longitud), sin_tapado


def medir_detalle(gris, muestra):
    centros, normales, libres, largo, sin_tapado = muestra
    posiciones = np.linspace(-3, 3, 25)
    perfil = valores(gris, centros[:, None] + posiciones[None, :, None] * normales[:, None])
    central = perfil[:, 10:15].min(axis=1)
    contraste = np.minimum(perfil[:, 0], perfil[:, -1]) - central
    superan = (contraste >= 12) & libres
    proporcion = float(superan.sum() / max(1, libres.sum()))
    # Ancho a media altura del surco de gris, medido entre flancos separados 6 px.
    limite = (perfil[:, 0] + perfil[:, -1] + 2 * central) / 4
    oscuro = perfil <= limite[:, None]
    # Un segundo trazo cercano no ensancha la nervadura medida.
    pico = perfil[:, 10:15].argmin(axis=1) + 10
    ancho = []
    for f in np.flatnonzero(superan):
        izq = np.flatnonzero(~oscuro[f, :pico[f]])
        der = np.flatnonzero(~oscuro[f, pico[f] + 1:])
        if len(izq) and len(der):
            a, b = izq[-1], pico[f] + 1 + der[0]
            izquierda = np.interp(limite[f], perfil[f, a:a+2][::-1], posiciones[a:a+2][::-1])
            derecha = np.interp(limite[f], perfil[f, b-1:b+1], posiciones[b-1:b+1])
            ancho.append(derecha - izquierda)
    return dict(visible=round(float(libres.mean()), 4), sin_tapado=round(float(sin_tapado.mean()), 4),
                largo_px=round(largo, 3),
                proporcion_con_contraste=round(proporcion, 4),
                contraste_mediano=round(float(np.median(contraste[libres])), 2) if libres.any() else None,
                ancho_aparente_px=round(float(np.median(ancho)), 3) if ancho else None,
                legible=bool(largo >= 12 and libres.mean() >= .70 and proporcion >= .70))


class Dibujante:
    def __init__(self):
        torch.set_num_threads(3)
        self.taller, self.pincel = director.Taller(), director.Pincel()
        tubos, self.hojas, self.uniones, maceta, tierra, aros = construir()
        self.tubos = tubos
        self.trazos = aros + [g for h in self.hojas for g in h.trazos()]
        partes = [(MADERA, t.malla()) for t in tubos] + [(MACETA, maceta), (TIERRA, tierra)]
        mallas_hojas = [(h.pieza, h.malla()) for h in self.hojas]
        self.malla = self.dos_caras(partes + mallas_hojas)
        self.cerca = self.hojas[HOJA_PRUEBA]
        self.malla_cerca = self.dos_caras([partes[2 + HOJA_PRUEBA], mallas_hojas[HOJA_PRUEBA]])
        self.anclajes = np.vstack([t.eje(np.array([0, 1])) for t in tubos])

    @staticmethod
    def dos_caras(partes):
        xyz, normales, piezas = [], [], []
        for pieza, (tri, n) in partes:
            xyz.extend((tri, tri[:, ::-1]))
            normales.extend((n, n[:, ::-1]))
            piezas.extend(np.full(2 * len(tri), pieza))
        return np.concatenate(xyz), np.concatenate(normales), np.array(piezas)

    def pinceladas(self, trazos, vista, inv, regiones):
        piezas, lineas = {}, {}
        for trazo in trazos:
            puntos = vista.proyectar(trazo.puntos)
            z = vista.a_camara(trazo.puntos)[:, 2]
            if arco(puntos)[-1] < 2.:
                continue
            if not visible(puntos, z, inv, regiones, trazo).any():
                continue
            linea = Linea("contorno", "silueta", puntos, trazo.puntos, cerrada=trazo.cerrado,
                          extra={"nombre": trazo.nombre})
            lineas[trazo.nombre] = linea
            piezas.setdefault(trazo.pieza, []).append(linea)
        grupos = [(director.td.Pieza(str(pieza), "cilindro", 1., 1., 1.), guias) for pieza, guias in piezas.items()]
        plan, lado = self.pincel.planear_escena(self.taller, grupos, SEMILLA)
        gestos, cuenta = self.taller.dibujar(plan, lado, SEMILLA + 5000)
        self.pincel.ajustar_dibujo(gestos, plan, lado)
        return lineas, agrupar_boceto(plan, gestos), cuenta

    def geometria(self):
        por_pieza = {h.pieza: h for h in self.hojas}
        ejes = {t.pieza: t.puntos for t in self.trazos if t.tipo == "central"}
        nervaduras = [t for t in self.trazos if t.tipo == "lateral"]
        errores = []
        for t in nervaduras:
            # Recupera u con la proyección sobre el eje largo. La torsión es perpendicular a ese eje.
            h = por_pieza[t.pieza]
            u = float((t.puntos[0] - h.base) @ h.eje / h.largo)
            errores.append(np.linalg.norm(t.puntos[0] - h.superficie(u, 0)))
        uniones = [dict(padre=p.nombre, hija=t.nombre, holgura_mm=float(p.radio(u) -
                        np.linalg.norm(p.eje(u) - t.eje(0)))) for p, u, t in self.uniones]
        bases = [float(np.linalg.norm(p.eje(2 / 3) - h.base)) for p, h in zip(self.tubos[2:], self.hojas, strict=True)]
        return dict(hojas=len(self.hojas), uniones=uniones, errores_bases_mm=bases,
                    laterales=len(nervaduras), centradas=len(ejes), max_error_lateral_mm=float(max(errores)))

    def comprobar_uniones(self, vista, inv, regiones, cerca):
        tramos = []
        if not cerca:
            for _, _, hija in self.uniones:
                tramos.append((hija.nombre, hija.eje(np.linspace(0, .24, 33)), (MADERA,)))
        for p, h in zip(self.tubos[2:], self.hojas, strict=True):
            if not cerca or h is self.cerca:
                puntos = np.vstack((p.eje(np.linspace(.43, 2 / 3, 20)),
                                    h.superficie(np.linspace(.002, .065, 17), 0)))
                tramos.append((p.nombre + ".hoja", puntos, (MADERA, h.pieza)))
        huecos, controles, ocultas = [], 0, 0
        for nombre, puntos, permitidas in tramos:
            xy = vista.proyectar(puntos)
            camino, s = remuestrear(xy, .35)
            z = np.interp(s, arco(xy), vista.a_camara(puntos)[:, 2])
            offsets = np.array([[0, 0], [.40, 0], [-.40, 0], [0, .40], [0, -.40]])
            puntos_de_mascara = camino[:, None] + offsets
            profundidad, pieza = (v.reshape(len(camino), len(offsets)) for v in
                                  profundidades(puntos_de_mascara.reshape(-1, 2), inv, regiones))
            # El centro geométrico pasa por dentro de la madera. Se mira la máscara de esa unión.
            cubierta = (np.isin(pieza, permitidas) & (profundidad >= 1 / (z[:, None] + 2.4))).any(axis=1)
            oculta = ~cubierta & (profundidad[:, 0] > 1 / np.maximum(z - 1.25, 1))
            cortes = longitud_huecos(~(cubierta | oculta), s[-1] / (len(s) - 1))
            huecos.extend((nombre, float(h)) for h in cortes if h > 2)
            controles += len(s)
            ocultas += int(oculta.sum())
        return dict(huecos=huecos, muestras=controles, ocultas=ocultas)

    def cuadro(self, vista, cerca=False):
        base, papel, inv, regiones = pintar_superficies(vista, self.malla_cerca if cerca else self.malla, cerca)
        trazos = [t for t in self.trazos if not cerca or t.pieza == self.cerca.pieza]
        lineas, grupos, cuenta = self.pinceladas(trazos, vista, inv, regiones)
        huecos, muestras = {}, {}
        orden = {"lateral": 0, "central": 1, "aro": 2, "borde": 3}
        for t in sorted(trazos, key=lambda t: orden[t.tipo]):
            if t.prueba:
                muestras[t.nombre] = puntos_de_detalle(t, vista, inv, regiones)
            if t.nombre not in lineas:
                continue
            linea = lineas[t.nombre]
            gesto = grupos[str(t.pieza), t.nombre]
            estilo = Estilo(t.ancho, t.color, curva=True, afinar=t.tipo != "aro" and not t.cerrado)
            xy, ancho = pasar_en_limpio(linea, gesto, estilo, 1.)
            s = np.linspace(0, arco(linea.P)[-1], len(xy))
            z = np.interp(s, arco(linea.P), vista.a_camara(t.puntos)[:, 2])
            mascara, origen = tinta(base, t, xy, ancho, z, inv, regiones)
            if t.tipo == "borde":
                cortes = comprobar_borde(xy, visible(xy, z, inv, regiones, t), mascara, origen)
                if cortes:
                    huecos[t.nombre] = cortes
        papel.paste(base, (MARGEN, 0))
        gris = np.asarray(papel.convert("L"), dtype=np.float32)
        medidas = dict(bordes_con_cortes=huecos, uniones=self.comprobar_uniones(vista, inv, regiones, cerca),
                       mano={k: cuenta[k] for k in ("trazos", "por_la_mano")},
                       detalle={k: medir_detalle(gris, m) for k, m in muestras.items()})
        return papel, medidas, muestras
