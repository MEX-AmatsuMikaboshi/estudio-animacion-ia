"""T82. Entinta cuatro respuestas a la lluvia y comprueba el plano exportado."""
from dataclasses import dataclass
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.dont_write_bytecode = True

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
RAIZ = AQUI.parents[3]
sys.path[:0] = [str(PROYECTO / "nivel_8_linea_limpia/volumen"), str(RAIZ / "herramientas")]
from trazo_espacio3d import Linea
from trazo_linea_limpia import arco
from trazo_tinta_digital import Peso, perfilar
from video_linea import ver_video


FPS, DIBUJOS, IMPACTO = 12, 60, .75
ANCHO, ALTO = 1920, 1080
PANEL = (880, 402)
SS = 2
ORIGENES = ((62, 144), (978, 144), (62, 619), (978, 619))
MATERIALES = ("Lata de metal", "Toalla de algodón", "Tabla encerada", "Vidrio")
RESPUESTAS = ("Salpica", "Absorbe", "Retiene y escurre", "Deja un rastro")
INDICES_TIRA = (7, 12, 19, 29, 43)
INDICES_LAMINA = (12, 24, 27, 25)
LATA = np.array([394., 201.])
TOALLA = np.array([440., 231.])
VIDRIO = np.array([414., 124.])


def curva(puntos):
    xy = np.asarray(puntos, dtype=float)
    s = arco(xy)
    if len(xy) == 2:
        return xy
    return PchipInterpolator(s, xy)(np.linspace(0, s[-1], max(16, 5 * len(xy))))


def elipse(x, y, rx, ry, a=0, b=360, giro=0):
    t = np.linspace(np.deg2rad(a), np.deg2rad(b), max(15, int(abs(b-a)/4) + 1))
    fase = np.deg2rad(giro)
    matriz = np.array([[np.cos(fase), np.sin(fase)], [-np.sin(fase), np.cos(fase)]])
    ondulacion = 1 + .010 * np.sin(3*t+.3) + .005 * np.cos(5*t)
    xy = np.column_stack((rx*np.cos(t)*ondulacion, ry*np.sin(t)*ondulacion)) @ matriz + [x, y]
    if abs(b - a) == 360:
        xy[-1] = xy[0]
    return xy


@dataclass
class Trazo:
    xy: np.ndarray
    ancho: float
    gris: int
    ocultar: bool

    def guia(self):
        xyz = np.column_stack(((self.xy - [440, 201]) / [440, 201], np.zeros(len(self.xy))))
        cerrada = np.array_equal(self.xy[0], self.xy[-1])
        return Linea("contorno", "elipse" if cerrada else "silueta", self.xy, xyz, cerrada)


class Dibujo:
    def __init__(self):
        self.trazos = []

    def ruta(self, xy, ancho=1.5, gris=46, *, ocultar=False):
        self.trazos.append(Trazo(np.asarray(xy, dtype=float), ancho, int(gris), ocultar))

    def linea(self, puntos, ancho=1.5, gris=46, **estilo):
        self.ruta(curva(puntos), ancho, gris, **estilo)

    def arco(self, x, y, rx, ry, a=0, b=360, *, giro=0, ancho=1.3, gris=62, **estilo):
        self.ruta(elipse(x, y, rx, ry, a, b, giro), ancho, gris, **estilo)

    def pintar(self, fondo=None):
        imagen = fondo.copy() if fondo is not None else Image.new(
            "L", tuple(SS*n for n in PANEL), 255)
        pincel = ImageDraw.Draw(imagen)
        for trazo in self.trazos:
            guia = trazo.guia()
            if trazo.ocultar:
                pincel.polygon([tuple(p) for p in np.rint(trazo.xy * SS)], fill=255)
            xy, ancho = perfilar(
                guia, (), Peso(trazo.ancho, not guia.cerrada, .24), 1.,
                (np.zeros(3), np.ones(3)), np.array([.61, -.56, 0.]))
            tangente = np.gradient(xy, axis=0)
            normal = tangente[:, [1, 0]] * [-1, 1]
            normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
            borde = normal * ancho[:, None] / 2
            perfil = np.vstack((xy + borde, (xy - borde)[::-1]))
            pincel.polygon([tuple(p) for p in np.rint(perfil * SS)], fill=trazo.gris)
        return imagen


def apoyo(d, x1, x2, y, semilla):
    rng = np.random.default_rng(semilla)
    for i in range(43):
        x = rng.uniform(x1, x2)
        z = rng.uniform(-1, 1)
        yy = y + 15*z
        largo = rng.uniform(4, 28) * (1-.48*abs(z))
        d.linea([(x, yy), (x+largo, yy-2.7)], .95, int(rng.uniform(132, 212)))


def dibujar_lata():
    d = Dibujo()
    d.linea([(14, 326), (221, 321), (483, 316), (838, 308)], 1.2, 175)
    d.linea([(37, 336), (235, 332)], .85, 204)
    d.linea([(623, 322), (852, 318)], .9, 197)
    apoyo(d, 228, 674, 364, 8201)
    d.linea([(230, 212), (238, 271), (251, 334), (272, 354), (350, 373), (451, 378),
             (541, 365), (597, 344), (617, 265), (617, 208), (230, 212)],
            3.0, 34, ocultar=True)
    d.linea([(261, 337), (309, 357), (396, 367), (491, 367), (554, 355), (586, 342)], 2.05, 71)
    d.linea([(255, 318), (303, 340), (384, 351), (472, 353), (554, 342), (601, 324)], 1.25, 106)
    d.linea([(260, 326), (316, 349), (363, 354)], 1.1, 120)
    d.linea([(271, 257), (278, 280), (283, 298), (287, 311)], 1.8, 93)
    d.linea([(293, 266), (299, 291), (310, 322), (320, 335)], 1.15, 113)
    d.linea([(565, 247), (566, 281), (560, 316), (553, 340)], 1.7, 107)
    d.linea([(578, 247), (577, 281), (573, 307)], .9, 147)
    for i in range(14):
        y = 263 + 5.4*i
        x = 602 - .085*(y-264) - .0029*(y-264)**2
        d.linea([(x-10-(i % 3), y+4), (x, y)], 1.0, 132+i % 4*10)
    d.arco(423, 210, 196, 68, giro=-2, ancho=3.1, gris=32, ocultar=True)
    d.arco(423, 207, 183, 58, 9, 175, giro=-2, ancho=2.1, gris=58)
    d.arco(424, 206, 177, 53, 185, 350, giro=-2, ancho=1.45, gris=76)
    d.arco(426, 207, 165, 48, 29, 141, giro=-2, ancho=1.15, gris=111)
    d.arco(426, 207, 165, 48, 194, 307, giro=-2, ancho=1.1, gris=125)
    d.arco(505, 209, 55, 22, 0, 360, giro=-13, ancho=1.7, gris=67)
    d.arco(531, 202, 23, 8, 28, 338, giro=-13, ancho=2.1, gris=50)
    d.linea([(469, 218), (480, 216), (489, 207), (505, 197)], 1.45, 92)
    d.arco(476, 215, 6.3, 3.1, ancho=1.1, gris=87)
    d.arco(571, 229, 9, 3.5, 20, 333, giro=-14, gris=94)
    d.arco(300, 188, 8, 3.4, 25, 326, giro=-16, gris=105)
    return d


def bucle(d, x, y, largo, alto, gris, ancho=1.15):
    d.linea([(x-largo/2, y+alto*.3), (x-largo*.22, y-alto*.42),
             (x+largo*.16, y-alto*.55), (x+largo*.42, y+.03),
             (x+largo*.28, y+alto*.43)], ancho, gris)


def dibujar_toalla():
    d = Dibujo()
    d.linea([(77, 310), (205, 299), (477, 303), (744, 319), (820, 335)], 1.45, 111)
    d.linea([(76, 323), (269, 314), (466, 316), (741, 330), (827, 345)], 1.1, 150)
    d.linea([(98, 352), (306, 347), (519, 349), (726, 359), (809, 369)], 1.25, 146)
    apoyo(d, 145, 730, 360, 8202)
    d.linea([(167, 256), (186, 227), (248, 193), (344, 165), (439, 169),
             (565, 185), (682, 195), (722, 208), (709, 232), (669, 255), (620, 277),
             (592, 301), (587, 334), (596, 357), (590, 376), (561, 384),
             (517, 377), (478, 370), (425, 377), (371, 371), (325, 359), (275, 355),
             (227, 346), (206, 330), (203, 294), (173, 279), (167, 256)],
            3.0, 37, ocultar=True)
    d.linea([(169, 258), (223, 271), (286, 274), (342, 285), (427, 285), (494, 294),
             (548, 292), (592, 299)], 1.85, 73)
    d.linea([(211, 330), (262, 340), (333, 343), (395, 357), (448, 357), (489, 351),
             (542, 366), (590, 367)], 1.45, 67)
    d.linea([(218, 321), (263, 331), (334, 334), (396, 348), (450, 347), (489, 342),
             (539, 356), (582, 358)], 1.15, 95)
    d.linea([(553, 296), (545, 313), (545, 334), (558, 349)], 1.75, 88)
    d.linea([(473, 302), (469, 322), (465, 336)], 1.55, 104)
    d.linea([(265, 282), (276, 301), (282, 320)], 1.2, 116)
    d.linea([(249, 275), (263, 293), (265, 308)], 1.5, 111)
    d.linea([(329, 295), (327, 313), (338, 334)], 1.35, 122)
    d.linea([(498, 310), (501, 323), (508, 334), (522, 344)], 1.25, 118)
    d.linea([(575, 191), (627, 195), (695, 206), (704, 213), (693, 222), (650, 243),
             (624, 256)], 1.65, 84)
    d.linea([(575, 197), (643, 205), (681, 212), (680, 216), (632, 240)], 1.25, 105)
    rng = np.random.default_rng(8203)
    for i in range(410):
        x, y = rng.uniform(178, 698), rng.uniform(175, 365)
        if y < 274:
            minimo = max(174, 339-2.24*(y-174))
            maximo = min(691, 430+8*(y-175), 685-1.32*(y-227))
        else:
            minimo, maximo = 224+(y-334)*2 if y > 337 else 215, 575
        if not minimo < x < maximo or (y > 335 and x < 358 and y > 338+.11*(x-224)):
            continue
        bucle(d, x, y, rng.uniform(3, 8), rng.uniform(1.6, 4.6), rng.integers(122, 187))
    for x in range(230, 572, 6):
        t = (x-230)/342
        y = 325 + 33*t + 4*np.sin(13*t)
        d.linea([(x, y), (x+1.8, y+3.8)], .9, 111)
    return d


def tabla_xy(u, v):
    izquierda = (1-v)*np.array([148, 155]) + v*np.array([201, 273])
    derecha = (1-v)*np.array([677, 211]) + v*np.array([752, 318])
    return izquierda + (derecha - izquierda)*u


def dibujar_tabla():
    d = Dibujo()
    d.linea([(81, 349), (268, 341), (525, 346), (817, 365)], 1.25, 166)
    apoyo(d, 175, 765, 362, 8206)
    d.linea([(220, 271), (298, 268), (321, 344), (294, 356), (212, 343), (220, 271)],
            1.9, 99, ocultar=True)
    d.linea([(587, 302), (660, 298), (673, 347), (653, 362), (586, 354), (587, 302)],
            1.9, 92, ocultar=True)
    d.linea([(198, 266), (205, 290), (399, 307), (603, 324), (741, 337),
             (750, 332), (749, 311), (198, 266)], 2.6, 45, ocultar=True)
    d.linea([(148, 155), (271, 165), (431, 184), (571, 195), (675, 210),
             (696, 235), (724, 273), (750, 315), (747, 319), (625, 308),
             (400, 291), (204, 275), (198, 269), (169, 203), (148, 155)],
            2.75, 45, ocultar=True)
    d.linea([(208, 281), (426, 300), (631, 315), (723, 325)], 1.3, 100)
    d.linea([(703, 258), (727, 295), (743, 313)], .95, 133)
    rng = np.random.default_rng(8207)
    for _ in range(42):
        inicio = rng.uniform(.012, .89)
        fin = min(.979, inicio+rng.uniform(.045, .57))
        u = np.linspace(inicio, fin, 17)
        v = rng.uniform(.048, .948)
        nudo = np.exp(-((u-.20)/.105)**2)
        v_ruta = v + .033*np.sin(10*u+2*v) + .072*nudo*np.tanh((v-.66)*13)
        puntos = np.array([tabla_xy(a, b) for a, b in zip(u, np.clip(v_ruta, .038, .95))])
        d.ruta(puntos, rng.uniform(.83, 1.5), int(rng.uniform(107, 171)))
    x, y = tabla_xy(.20, .66)
    for escala, gris in ((1, 77), (1.48, 112), (2.02, 137)):
        d.arco(x, y, 16*escala, 5*escala, 14, 340, giro=9, ancho=1.25, gris=gris)
    for x in range(226, 737, 13):
        y = 286 + .082*(x-226)
        d.linea([(x, y), (x+(x % 17)+2, y+1.4)], .86, 128)
    for u, v, escala in ((.18, .26, .42), (.63, .23, .47), (.71, .82, .32)):
        x, y = tabla_xy(u, v)
        gota(d, (x, y), 15*escala, 11*escala, 109, tapar=True)
    return d


def dibujar_vidrio():
    d = Dibujo()
    d.linea([(88, 305), (112, 103), (728, 44), (753, 60), (746, 337), (113, 368),
             (88, 350), (88, 305)], 3.05, 35, ocultar=True)
    d.linea([(113, 122), (133, 113), (716, 59), (732, 62), (728, 321), (108, 350),
             (106, 342), (113, 122)], 2.25, 55)
    d.linea([(124, 128), (715, 73), (717, 311), (121, 338), (124, 128)], 1.4, 112)
    d.linea([(72, 357), (110, 369), (745, 338), (808, 354), (172, 392), (70, 375),
             (72, 357)], 2.4, 55, ocultar=True)
    d.linea([(81, 372), (171, 386), (763, 352)], 1.1, 117)
    d.linea([(124, 310), (276, 295), (403, 300), (548, 284), (716, 287)], 1.05, 177)
    d.linea([(124, 247), (212, 218), (307, 246), (310, 297)], 1.3, 158)
    d.linea([(130, 257), (212, 228), (296, 252)], 1.02, 181)
    d.linea([(178, 306), (179, 252), (215, 245), (216, 299)], 1.0, 182)
    d.linea([(579, 281), (586, 244), (534, 215), (502, 211)], 1.14, 174)
    d.linea([(586, 244), (630, 189), (670, 178), (703, 157)], 1.45, 153)
    d.linea([(628, 194), (617, 169), (590, 149)], 1.05, 182)
    d.linea([(660, 182), (653, 159), (665, 136)], 1.1, 168)
    rng = np.random.default_rng(8209)
    for i in range(54):
        x = rng.uniform(492, 709)
        y = 237-(x-510)*.36 + rng.normal(0, 27)
        d.arco(x, y, rng.uniform(4, 13), rng.uniform(2.5, 7), 197, 342,
               giro=rng.uniform(-25, 30), ancho=.85, gris=int(rng.uniform(157, 206)))
    for x, y, longitud in ((186, 182, 97), (198, 197, 46), (337, 260, 57),
                            (520, 147, 74), (647, 285, 54)):
        d.linea([(x, y), (x+longitud, y-longitud*.45)], 1.55, 159)
        d.linea([(x+length, y-length*.45+7) for length in (longitud*.45, longitud*.78)],
                .9, 186)
    for x, y, r in ((160, 173, 5), (256, 151, 8), (327, 201, 4.3), (541, 116, 6),
                    (575, 182, 8), (488, 273, 4.5), (680, 247, 5), (351, 300, 4.8)):
        gota(d, (x, y), r, r*1.27, 129, tapar=True)
    return d


def gota(d, centro, rx, ry, gris=42, *, vertical=False, tapar=True, giro=0):
    x, y = centro
    if vertical:
        forma = [(-.15, -1.2), (.31, -.61), (.72, -.26), (.98, .36), (.64, .85),
                 (.08, .98), (-.64, .76), (-.94, .26), (-.70, -.37), (-.15, -1.2)]
    else:
        forma = [(-.99, .36), (-.86, -.20), (-.48, -.72), (.05, -.91), (.57, -.73),
                 (.99, -.14), (.94, .42), (.49, .70), (-.11, .75), (-.67, .66), (-.99, .36)]
    fase = np.deg2rad(giro)
    matriz = np.array([[np.cos(fase), np.sin(fase)], [-np.sin(fase), np.cos(fase)]])
    d.linea((np.asarray(forma)*[rx, ry]) @ matriz + [x, y],
            1.7 if rx > 8 else 1.05, gris, ocultar=tapar)
    glint = np.array([-rx*.20, -ry*.10]) @ matriz + [x, y]
    d.arco(*glint, rx*.52, ry*.55, 197, 278, giro=giro-9,
           ancho=1.35 if rx > 8 else .9, gris=min(gris+31, 170))
    if rx > 12:
        d.arco(x+rx*.14, y+ry*.18, rx*.61, ry*.42, 31, 115, ancho=1.15, gris=93)


def lluvia(d, i, t, centro):
    # Mismas edades de las rayas con leves diferencias de encuadre entre paneles.
    for j, (x, fase, velocidad, largo) in enumerate((
            (107, .24, 372, 32), (181, .55, 319, 23), (302, .74, 487, 38),
            (497, .37, 381, 26), (590, .12, 304, 27), (684, .50, 407, 35),
            (777, .04, 574, 50), (804, .69, 256, 22), (235, .02, 513, 46))):
        y = ((t+fase)*velocidad) % 387 - 32
        x += i*8 - (j % 3)*i*9
        limite = centro[1] - 42
        if x < 205 or x > 744 or y < limite:
            d.linea([(x+7, y-largo), (x+2, y-largo*.43), (x, y)], 1.3, 179 + j % 4 * 9)
    if .26 <= t < IMPACTO:
        resta = IMPACTO-t
        x = centro[0] + resta*37
        y = centro[1] - 224*resta - 535*resta**2
        gota(d, (x, y-10), 9, 13, 64, vertical=True)
        d.linea([(x+7, y-59), (x+6, y-41), (x+3, y-28)], 1.2, 147)


SATELITES = ((-150, -12, 50, .00, 5.4), (-116, -27, 89, .04, 4.1),
             (-74, 15, 58, .012, 5.7), (-35, -38, 102, .085, 4.2),
             (25, -19, 67, .033, 3.6), (78, 7, 100, .032, 6.4),
             (107, -29, 51, .069, 4.4), (151, 21, 47, .025, 4.8))


def metal(d, dt):
    if dt < 0:
        return dict(satelites=[], radio_huella_px=0.)
    x, y = LATA
    radio = 12+74*(1-np.exp(-dt*3.1))
    if dt < 1.19:
        gris = round(75+104*min(1., dt/1.19))
        d.arco(x, y+3, radio, radio*.29, 16, 148, ancho=1.55, gris=gris)
        d.arco(x, y+3, radio, radio*.29, 189, 331, ancho=1.35, gris=gris+10)
    if dt < .35:
        amplitud = np.sin(np.pi*min(.99, (dt+.05)/.41))
        rx = 30+75*dt
        silueta = [(-1.18, .19), (-.87, -.04), (-.94, -.36), (-1.19, -.62),
                   (-1.37, -.86), (-1.11, -.85), (-.86, -.64), (-.61, -.24),
                   (-.41, -.2), (-.33, -.66), (-.39, -1.17), (-.25, -1.03),
                   (-.14, -.65), (-.03, -.30), (.25, -.26), (.42, -.46),
                   (.58, -.89), (.87, -1.16), (.90, -1.01), (.71, -.71), (.56, -.28),
                   (.83, -.26), (1.28, -.54), (1.06, -.21), (.96, .12), (.56, .29),
                   (.13, .32), (-.49, .29), (-1.18, .19)]
        d.linea(np.asarray(silueta)*[rx, amplitud*45]+LATA, 1.85, 49, ocultar=True)
        d.linea([(x-rx*.68, y-5), (x-rx*.36, y+3), (x+rx*.03, y+7),
                 (x+rx*.49, y+4)], 1.15, 96)
    satelites = []
    for vx, dy, altura, inicio, radio_gota in SATELITES:
        u = (dt-.075-inicio)/.48
        if 0 < u < 1:
            xy = (x+vx*(.34+u), y+dy*(.40+u)-altura*4*u*(1-u))
            giro = np.rad2deg(np.arctan2(vx, altura*4*(1-2*u)))
            gota(d, xy, radio_gota, radio_gota*(1.02+.48*abs(2*u-1)), 63,
                 vertical=True, giro=giro)
            satelites.append(xy)
    if dt > .42:
        gota(d, LATA+[26, 12], 6.2, 4.1, 99)
        gota(d, LATA+[-33, 8], 4.3, 3.4, 111)
    return dict(satelites=satelites, radio_huella_px=radio if dt < 1.19 else 0.)


def semillas_mancha():
    rng = np.random.default_rng(8210)
    angulo = rng.uniform(0, 2*np.pi, 235)
    radio = np.sqrt(rng.uniform(0, 1, len(angulo)))
    x = 79*radio*np.cos(angulo)
    y = 34*radio*np.sin(angulo)
    irregular = 1+.087*np.cos(5*angulo)+.064*np.sin(3*angulo)
    return sorted(zip(radio, x*irregular+.29*y, y*irregular+.13*x,
                      rng.uniform(3.4, 8.4, len(x)), rng.uniform(2.2, 4.4, len(x)),
                      rng.integers(49, 116, len(x))), key=lambda dato: dato[0])


MANCHA = semillas_mancha()


def algodon(d, dt):
    if dt < 0:
        return dict(trama=0, gota_visible=False)
    escala = .13 + .87*(1-np.exp(-dt*1.78))
    trama = 0
    for r, x, y, largo, alto, gris in MANCHA:
        if r > escala:
            break
        bucle(d, TOALLA[0]+x, TOALLA[1]+y, largo, alto, int(gris + 65*(r/escala)**4), 1.4)
        trama += 1
    visible = dt < .27
    if visible:
        resto = max(.15, 1-dt/.27)
        gota(d, TOALLA-[0, 5*resto], 15*resto**.65, 8.5*resto, 70)
    return dict(trama=trama, gota_visible=visible)


def madera(d, dt):
    inicio = tabla_xy(.47, .52)
    if dt < 0:
        return dict(fase="aire", centro=None)
    salida = 2.14
    avance = np.clip((dt-1.00)/(salida-1.00), 0, 1)
    u = .47 + .53*avance**1.62
    v = .52 + .036*np.sin(np.pi*avance)
    xy = tabla_xy(u, v)
    vel = avance**.55
    if dt <= salida:
        y = xy[1] - 9
        gota(d, (xy[0], y), 18+4*vel, 15-4*vel, 49)
        d.arco(xy[0]+2, xy[1]+1, 22, 5.5, 17, 155, giro=8, ancho=1.15, gris=121)
        if dt < .23:
            d.arco(*inicio, 24+56*dt, 7+16*dt, 201, 331, giro=9, gris=137)
        return dict(fase="retenida" if avance == 0 else "escurre por la tabla",
                    centro=[float(xy[0]), float(y)])
    caida = dt-salida
    xy += [57*caida, 33*caida+193*caida**2]
    if xy[1] > PANEL[1]+18:
        return dict(fase="fuera del cuadro", centro=None)
    gota(d, xy-[0, 8], 13, 17+3*caida, 56, vertical=True)
    return dict(fase="cae del borde", centro=(xy-[0, 8]).tolist())


def camino_vidrio(y):
    dy = y-VIDRIO[1]
    x = VIDRIO[0] + .122*dy + 4.0*np.sin(dy/19) + 2.4*np.sin(dy/9.4)
    return np.column_stack((x, y))


def vidrio(d, dt):
    if dt < 0:
        return dict(largo_rastro_px=0., cabeza=None)
    avance = np.clip((dt-.15)/2.55, 0, 1)
    y = VIDRIO[1]+183*(.38*avance+.62*avance**1.35)
    ruta = camino_vidrio(np.linspace(VIDRIO[1], y, 100))
    largo = float(arco(ruta)[-1])
    if largo > 3:
        for lado, ancho, gris in ((-1, 1.6, 76), (1, 1.2, 130)):
            u = np.linspace(0, 1, len(ruta))
            margen = 1.0+2.2*u+.55*np.sin(11*u)
            d.ruta(ruta + np.column_stack((lado*margen, np.zeros(len(u)))), ancho, gris)
        d.ruta(ruta[4:-9], .88, 255)
        for j in (22, 51, 71, 83):
            if largo > j*1.8:
                gota(d, ruta[j]+[1.2, 0], 2.7, 3.4, 111, tapar=False)
    x, y = ruta[-1]
    reposo = float(np.clip((dt-2.8)/.52, 0, 1))
    gota(d, (x, y+5), (1-reposo)*(10+4*avance)+7*reposo,
         (1-reposo)*(13+7*avance)+9*reposo, round(48+31*reposo), vertical=True)
    return dict(largo_rastro_px=largo, cabeza=[float(x), float(y+5)])


def fuente(tamano, estilo=""):
    return ImageFont.truetype(f"segoeui{estilo}.ttf", tamano)


def plantilla(momento=False):
    foto = Image.new("L", (ANCHO, ALTO), 255)
    d = ImageDraw.Draw(foto)
    d.text((62, 37), "La lluvia sobre cuatro materiales", font=fuente(55, "b"),
           fill=31, anchor="lt")
    nota = "Momentos de cada respuesta" if momento else "Las cuatro gotas llegan a la vez"
    d.text((1858, 71), nota, font=fuente(23), fill=100, anchor="ra")
    d.line((62, 103, 1857, 103), fill=54, width=2)
    for (x, y), materia, respuesta in zip(ORIGENES, MATERIALES, RESPUESTAS, strict=True):
        d.text((x, y-9), materia, font=fuente(25, "b"), fill=34, anchor="lb")
        d.text((x+PANEL[0], y-9), respuesta, font=fuente(21), fill=95, anchor="rb")
    return foto


def componer(base, paneles):
    foto = base.copy()
    for ubicacion, panel in zip(ORIGENES, paneles, strict=True):
        foto.paste(panel, ubicacion)
        x, y = ubicacion
        ImageDraw.Draw(foto).rectangle((x, y, x+PANEL[0]-1, y+PANEL[1]-1), outline=195)
    return foto


def tira(fotos):
    ancho, alto, espacio = 355, 162, 14
    hoja = Image.new("L", (1920, 884), 255)
    d = ImageDraw.Draw(hoja)
    d.text((43, 24), "Antes, durante y después del impacto", font=fuente(33, "b"),
           fill=31, anchor="lt")
    for j, (momento, foto) in enumerate(zip(INDICES_TIRA, fotos, strict=True)):
        x = 43+j*(ancho+espacio)
        d.text((x+ancho/2, 83), f"{momento/FPS:.2f} s".replace(".", ","),
               font=fuente(21, "b"), fill=65, anchor="ms")
        for i, (ox, oy) in enumerate(ORIGENES):
            y = 123+i*(alto+31)
            if j == 0:
                d.text((43, y-5), MATERIALES[i], font=fuente(18, "b"), fill=50, anchor="lb")
            art = foto.crop((ox, oy, ox+PANEL[0], oy+PANEL[1])).resize((ancho, alto), Image.Resampling.LANCZOS)
            hoja.paste(art.convert("L"), (x, y))
    return hoja


def comprobar(datos):
    metal, toalla, madera, vidrio = ([dato[i] for dato in datos] for i in range(4))
    salpicadura = max(len(d["satelites"]) for d in metal)
    altura = float(max(LATA[1]-p[1] for d in metal for p in d["satelites"]))
    fases = [d["fase"] for d in madera]
    desplazamiento = np.ptp([d["centro"][0] for d in madera
                             if d["fase"] in ("retenida", "escurre por la tabla")])
    rastro = [d["largo_rastro_px"] for d in vidrio]
    if not (salpicadura > 1 and altura > 0 and metal[-1]["satelites"] == []):
        raise ValueError("La lata debe expulsar gotas y dejar de salpicar.")
    if not (toalla[-1]["trama"] > toalla[12]["trama"] > 0 and not toalla[-1]["gota_visible"]
            and toalla[-1]["oscurecimiento_px"] > 2*toalla[12]["oscurecimiento_px"]):
        raise ValueError("La trama de la toalla debe crecer cuando se pierde el brillo.")
    if list(dict.fromkeys(fases)) != ["aire", "retenida", "escurre por la tabla",
                                     "cae del borde", "fuera del cuadro"]:
        raise ValueError(f"Etapas inesperadas de la gota de madera: {fases}")
    if min(np.diff(rastro)) < -1e-6 or rastro[-1] < 120:
        raise ValueError("El extremo del rastro debe avanzar por el vidrio.")
    return dict(
        metal=dict(max_satelites=salpicadura, altura_max_satelite_px=altura),
        toalla=dict(trama_final=toalla[-1]["trama"],
                    oscurecimiento_final_px=toalla[-1]["oscurecimiento_px"],
                    primer_dibujo_sin_gota=next(i for i in range(9, DIBUJOS) if not toalla[i]["gota_visible"])),
        madera=dict(fases_s={fase: fases.index(fase)/FPS for fase in dict.fromkeys(fases)},
                    desplazamiento_visible_en_tabla_px=float(desplazamiento)),
        vidrio=dict(largo_final_px=rastro[-1]))


def codificar(ruta, cuadro):
    # Se envía un solo canal y se verifica el vídeo después de cerrar el codificador.
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "gray", "-video_size",
           f"{ANCHO}x{ALTO}", "-framerate", str(FPS), "-i", "pipe:0", "-an", "-filter_threads", "1",
           "-vf", f"fps={2*FPS}", "-c:v", "libx264", "-threads", "2", "-pix_fmt", "yuv420p",
           "-qp", "17", "-g", "1", "-movflags", "+faststart", str(ruta)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as video:
        try:
            for i in range(DIBUJOS):
                video.stdin.write(cuadro(i).tobytes())
                if i % 8 == 0 or i == DIBUJOS-1:
                    print(f"{ruta.stem}: dibujo {i+1}/{DIBUJOS}", flush=True)
        finally:
            video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg no pudo escribir el vídeo de T82.")


def extraer(ruta, indices):
    filtro = "+".join(f"eq(n,{2*i})" for i in indices)
    cmd = ["ffmpeg", "-v", "error", "-threads", "2", "-i", str(ruta), "-filter_threads", "1",
           "-vf", f"select='{filtro}'", "-fps_mode", "passthrough", "-pix_fmt", "gray",
           "-threads", "1", "-f", "rawvideo", "-"]
    datos = subprocess.check_output(cmd)
    tamano = ANCHO*ALTO
    if len(datos) != tamano*len(indices):
        raise ValueError("Faltan cuadros de la lámina o de la tira.")
    return {i: Image.frombytes("L", (ANCHO, ALTO), datos[n*tamano:(n+1)*tamano])
            for n, i in enumerate(indices)}


def exportar(salida):
    dibujos = (dibujar_lata(), dibujar_toalla(), dibujar_tabla(), dibujar_vidrio())
    fondos = [dibujo.pintar() for dibujo in dibujos]
    trazos = [len(dibujo.trazos) for dibujo in dibujos]
    base = plantilla()
    origenes_gotas = (LATA, TOALLA, tabla_xy(.47, .52), VIDRIO)
    funciones = (metal, algodon, madera, vidrio)
    registros = []

    def cuadro(i):
        t = i/FPS
        paneles, detalle = [], []
        for j, (fn, fondo, origen) in enumerate(zip(funciones, fondos, origenes_gotas, strict=True)):
            dibujo = Dibujo()
            lluvia(dibujo, j, t, origen)
            medidas = fn(dibujo, t-IMPACTO)
            foto = dibujo.pintar(fondo)
            if j == 1:
                x, y = TOALLA.astype(int)
                caja = ((x-88)*SS, (y-52)*SS, (x+88)*SS, (y+52)*SS)
                diferencia = ImageChops.subtract(fondo.crop(caja), foto.crop(caja))
                medidas["oscurecimiento_px"] = sum(diferencia.histogram()[27:]) / SS**2
            detalle.append(medidas)
            paneles.append(foto.resize(PANEL, Image.Resampling.LANCZOS))
        registros.append(detalle)
        return componer(base, paneles)

    video = salida / "lluvia_materiales.mp4"
    codificar(video, cuadro)
    datos_video = ver_video(video, ANCHO, ALTO, FPS*2, DIBUJOS)
    fotos = extraer(video, sorted(set(INDICES_TIRA + INDICES_LAMINA)))
    momentos = [fotos[i].crop((x, y, x+PANEL[0], y+PANEL[1]))
                for (x, y), i in zip(ORIGENES, INDICES_LAMINA, strict=True)]
    componer(plantilla(momento=True), momentos).save(salida / "lluvia_materiales.png")
    tira([fotos[i] for i in INDICES_TIRA]).save(salida / "tira.png")
    datos = dict(video=datos_video, impacto_s=IMPACTO, dibujos_por_segundo=FPS,
                 nombres=MATERIALES, trazos_estaticos=trazos,
                 instantes_lamina_s=[i/FPS for i in INDICES_LAMINA],
                 instantes_tira_s=[i/FPS for i in INDICES_TIRA],
                 resumen=comprobar(registros), dibujos=registros)
    (salida / "medidas.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2),
                                        encoding="utf-8")
    for nombre in ("lluvia_materiales.png", "lluvia_materiales.mp4", "tira.png", "medidas.json"):
        (salida / nombre).replace(AQUI / nombre)
    print(json.dumps(datos["resumen"], ensure_ascii=True), flush=True)


def main():
    with TemporaryDirectory(dir=AQUI, prefix=".t82_") as temporal:
        exportar(Path(temporal))


if __name__ == "__main__":
    main()
