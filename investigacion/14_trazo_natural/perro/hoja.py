"""Dibuja dos vistas del mismo maniquí canino y esquemas de apoyo."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import CubicSpline


DESTINO = Path(__file__).with_name("construccion_perro.png")
TAMANO = 1840, 1010
FONDO, TINTA, GRIS, TENUE, REGLA = "#faf9f6", "#191919", "#5c5c5c", "#aaa9a5", "#dad8d2"
CAVIDAD = np.array([.17, .739, 0.])
RADIOS = np.array([.355, .255, .224])
TRASERA = np.array([[-.58, .76, .143], [-.39, .48, .163], [-.66, .22, .17], [-.565, .038, .177],
                    [-.50, 0., .185]])
DELANTERA = np.array([[.05, .93, .179], [.40, .70, .198], [.27, .48, .207], [.34, .18, .197],
                      [.365, .037, .202], [.439, 0., .209]])
ACCION = np.array([[-1.12, .42, .025], [-.90, .56, .025], [-.66, .80, .022], [-.36, .88, 0.],
                   [-.05, .96, 0.], [.24, .99, 0.], [.48, 1.08, 0.], [.71, 1.23, 0.]])


def texto(lienzo, xy, palabras, tam, negrita=False, tinta=TINTA, anchor=None):
    fuente = "arialbd.ttf" if negrita else "arial.ttf"
    lienzo.text(xy, palabras, font=ImageFont.truetype(fuente, tam), fill=tinta, anchor=anchor)


def linea(lienzo, p, tono, grosor=2):
    lienzo.line([tuple(v) for v in p], fill=tono, width=grosor, joint="curve")


def punto(lienzo, p, r, tono, relleno=FONDO):
    x, y = p
    lienzo.ellipse((x-r, y-r, x+r, y+r), outline=tono, fill=relleno, width=2)


def elipsoide(lienzo, proyectar, centro, radios, matriz):
    radios = np.asarray(radios)
    borde = matriz @ np.diag(radios)
    autovalores, ejes = np.linalg.eigh(borde @ borde.T)
    u = np.linspace(0, 2*np.pi, 130)
    onda = np.stack((np.cos(u), np.sin(u)), axis=-1)
    perimetro = onda @ (ejes * np.sqrt(autovalores)).T
    linea(lienzo, proyectar(centro) + perimetro, TINTA, 3)
    for plano in ((0, 2), (1, 2)):
        puntos = np.tile(centro, (len(u), 1)).astype(float)
        puntos[:, plano] += onda * radios[list(plano)]
        linea(lienzo, proyectar(puntos), TENUE)


def caja(lienzo, proyectar, centro, semiejes, giro=0.):
    signos = np.array([(a, b, c) for a in (-1., 1.) for b in (-1., 1.) for c in (-1., 1.)])
    angulo = np.deg2rad(giro)
    c, s = np.cos(angulo), np.sin(angulo)
    rotacion = np.array([[c, -s, 0.], [s, c, 0.], [0., 0., 1.]])
    verts = proyectar(signos * semiejes @ rotacion.T + centro)
    for j in range(8):
        for k in range(j+1, 8):
            if (j ^ k) in (1, 2, 4):
                linea(lienzo, verts[[j, k]], TINTA if j % 2 and k % 2 else TENUE)


def patas(lienzo, proyectar, z):
    for i, puntos in enumerate((TRASERA, DELANTERA)):
        p = puntos.copy()
        p[:, 2] *= z
        if z < 0:
            p[:, 0] -= .075
        xy = proyectar(p)
        tinta = GRIS if z > 0 else TENUE
        linea(lienzo, xy, tinta, 4 if z > 0 else 2)
        for pos in xy[:-1]:
            punto(lienzo, pos, 5 if z > 0 else 3, tinta)
        linea(lienzo, xy[-1] + [[-13, 0], [13, 0]], tinta)


def vista(lienzo, izquierda, nombre, angulo, altura):
    suelo, ancho = 549, 850
    a, b = np.deg2rad([angulo, altura])
    matriz = 260 * np.array([[np.cos(a), 0., -np.sin(a)],
                             [np.sin(a)*np.sin(b), -np.cos(b), np.cos(a)*np.sin(b)]])

    def proyectar(p):
        return np.asarray(p) @ matriz.T + [izquierda+ancho*.51, suelo]

    texto(lienzo, (izquierda, 161), nombre, 27, True)
    linea(lienzo, [(izquierda, 202), (izquierda+ancho, 202)], REGLA)
    for z in (-.19, .19) if angulo else (0.,):
        linea(lienzo, proyectar([[-1.2, 0., z], [1.11, 0., z]]), REGLA)
    patas(lienzo, proyectar, -1)
    for z in (-.112, .112):
        linea(lienzo, proyectar([[-.47, .87, z], [-.22, .91, z], [.02, .95, z]]), TENUE)
        linea(lienzo, proyectar([[-.47, .63, z], [-.21, .65, z], [.04, .53, z]]), TENUE)
    caja(lienzo, proyectar, (-.54, .76, 0.), (.174, .162, .176), 16.)
    elipsoide(lienzo, proyectar, CAVIDAD, RADIOS, matriz)
    linea(lienzo, proyectar([[.28, .93, 0.], [.52, 1.20, 0.]]), GRIS, 3)
    linea(lienzo, proyectar([[.43, .73, 0.], [.61, 1.04, 0.]]), GRIS, 3)
    elipsoide(lienzo, proyectar, np.array([.641, 1.167, 0.]), (.168, .147, .130), matriz)
    caja(lienzo, proyectar, (.831, 1.105, 0.), (.135, .068, .094), -8.)
    patas(lienzo, proyectar, 1)
    curva = CubicSpline(np.arange(len(ACCION)), ACCION, axis=0)(np.linspace(0, len(ACCION)-1, 150))
    muestras = proyectar(curva)
    for i in range(0, len(muestras)-6, 8):
        linea(lienzo, muestras[i:i+6], "#424242", 3)
    punta, mango = muestras[-1], muestras[-7]
    rumbo = (punta-mango) / np.linalg.norm(punta-mango)
    transversal = rumbo[[1, 0]] * [-1, 1]
    linea(lienzo, [punta-rumbo*14+transversal*5, punta, punta-rumbo*14-transversal*5], GRIS, 3)
    linea(lienzo, [(izquierda, 600), (izquierda+ancho, 600)], REGLA)


def detalle(lienzo):
    texto(lienzo, (40, 622), "Pata trasera", 29, True)
    texto(lienzo, (40, 663), "La rodilla queda arriba. El corvejón es el ángulo bajo.", 22, tinta=GRIS)
    p = TRASERA[:, :2] * [282, -225] + [351, 932]
    linea(lienzo, p, TINTA, 4)
    for pos, etiqueta in zip(p[[0, 1, 2, 4]], ("Cadera", "Rodilla", "Corvejón", "Apoyo de los dedos"), strict=True):
        punto(lienzo, pos, 6, GRIS)
        x, y = pos
        linea(lienzo, [(x+10, y), (299, y)], REGLA)
        texto(lienzo, (311, y-12), etiqueta, 23)


def apoyos(lienzo):
    x = 690
    texto(lienzo, (x, 622), "Orden de apoyo", 29, True)
    texto(lienzo, (x, 663), "Izq. y der. son los lados del perro.", 22, tinta=GRIS)
    fases = ((("Trasera izq.",), ("Delantera izq.",), ("Trasera der.",), ("Delantera der.",)),
             (("Trasera izq.", "Delantera der."), ("Trasera der.", "Delantera izq.")))
    for fila, (nombre, fases_fila) in enumerate(zip(("Caminata", "Trote"), fases, strict=True)):
        y = 731 + fila*121
        texto(lienzo, (x, y-16), nombre, 24, True)
        inicio = x + 300
        paso = 191 if fila == 0 else 382
        linea(lienzo, [(inicio, y), (inicio+3*191, y)], REGLA)
        for j, etiquetas in enumerate(fases_fila):
            pos = inicio+j*paso+(95 if fila else 0)
            punto(lienzo, (pos, y), 6, TINTA, TINTA)
            for k, etiqueta in enumerate(etiquetas):
                texto(lienzo, (pos, y+16+26*k), etiqueta, 20, tinta=GRIS, anchor="ma")


def main():
    imagen = Image.new("RGB", TAMANO, FONDO)
    lienzo = ImageDraw.Draw(imagen)
    texto(lienzo, (40, 28), "Construcción de un perro", 57, True)
    texto(lienzo, (42, 102), "La línea punteada sigue el gesto de la cola al cuello. Las patas del fondo van en gris tenue.", 24, tinta=GRIS)
    vista(lienzo, 40, "Perfil", 0., 0.)
    vista(lienzo, 950, "Tres cuartos", 37., 14.)
    detalle(lienzo)
    apoyos(lienzo)
    imagen.save(DESTINO)


if __name__ == "__main__":
    main()
