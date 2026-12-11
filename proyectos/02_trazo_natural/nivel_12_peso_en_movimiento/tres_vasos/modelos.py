"""Perfiles huecos y piezas grandes de vidrio para el plano de T62."""
import numpy as np

from cama import ESCALA
from ensambles import Superficie, curva
from geometria_volumen import taza_redonda


PERFILES = {
    "plastico": ((0, 38), (2, 41), (7, 42), (83, 45), (110, 45.5), (115, 46),
                 (117, 45), (117, 42.5), (112, 42), (7, 39), (5, 38)),
    "vidrio": ((0, 37), (2, 41), (8, 42), (98, 44.5), (101, 44), (101, 40),
               (96, 39.5), (12, 37), (9, 34)),
    "metal": ((0, 35), (2, 39), (9, 42), (28, 42.5), (55, 43), (81, 44),
              (84, 43.5), (84, 41), (79, 40.8), (9, 38.5), (5, 35)),
}


def vaso(material, abolladura=0):
    perfil = PERFILES[material]
    angulo = np.arange(32)*np.pi/16
    # El frente de la abolladura mira hacia la cámara.
    centro = -1.29
    d = (angulo-centro+np.pi)%(2*np.pi)-np.pi
    aros = []
    for y, r in perfil:
        golpe = abolladura*np.exp(-(d/.42)**2-((y-27)/19)**2)
        radio = r-golpe
        aros.append(np.column_stack((radio*np.cos(angulo), np.full(len(angulo), y),
                                     radio*np.sin(angulo))))
    indices = {"plastico": (2, 4, 6), "vidrio": (1, 2, 4, 5), "metal": (1, 6)}
    detalles = [curva(aros[i]/ESCALA, f"junta_{i}", sub="arista") for i in indices[material]]
    if material == "plastico":
        for j in (2, 11, 22, 26):
            detalles.append(curva(np.array([aros[2][j], aros[3][j]])/ESCALA, f"nervio_{j}", False, "arista"))
    if material == "vidrio":
        for j, u, v in ((23, .23, .83), (24, .48, .77)):
            a, b = aros[2][j], aros[3][j]
            detalles.append(curva(np.array([a+u*(b-a), a+v*(b-a)])/ESCALA,
                                  f"reflejo_vidrio_{j}", False, "arista"))
    if material == "metal":
        detalles.append(curva(aros[4][21:31]/ESCALA, "reflejo_largo", False, "arista"))
        if abolladura:
            detalles.append(curva(aros[3][22:29]/ESCALA, "pliegue_golpe", False, "arista"))
    base = np.tile([0., perfil[0][0], 0.], (len(angulo), 1))
    fondo = np.tile([0., perfil[-1][0], 0.], (len(angulo), 1))
    return Superficie(material+"_cuerpo", [a/ESCALA for a in [base, *aros, fondo]], detalles)


def asa(guion):
    piezas, _ = taza_redonda(guion, "metal", (0, 0), 0, 0, ESCALA)
    return piezas[1]


def fragmentos():
    cortes = np.array([-.30, .70, 2.03, 3.12, 4.57, 2*np.pi-.30])
    filos = [
        (10, 22, 14, 29, 9, 23), (18, 8, 28, 10, 13, 29),
        (12, 18, 10, 31, 9, 16), (29, 15, 17, 8, 19, 13), (21, 16, 30, 9, 14, 11),
    ]
    salida = []
    for i, borde in enumerate(filos):
        ts = np.linspace(cortes[i]+.028, cortes[i+1]-.028, len(borde))
        alturas = np.r_[np.full(len(ts), 101.), borde[::-1]]
        fases = np.r_[ts, ts[::-1]]
        y = alturas
        radio = 41.5+2.5*(y/101)
        externo = np.column_stack((radio*np.cos(fases), y, radio*np.sin(fases)))
        interno = externo.copy()
        interno[:, (0, 2)] *= .91
        centro = (externo.mean(0)+interno.mean(0))/2
        anillos = [np.repeat([externo.mean(0)], len(y), axis=0), externo, interno,
                   np.repeat([interno.mean(0)], len(y), axis=0)]
        filo = curva((externo-centro)/ESCALA, "junta_borde_roto", sub="arista")
        pieza = Superficie(f"vidrio_fragmento_{i}", [(r-centro)/ESCALA for r in anillos], [filo])
        salida.append((pieza, centro, (cortes[i]+cortes[i+1])/2))

    theta = np.arange(24)*np.pi/12
    borde = 36+4*np.sin(5*theta)+2*np.cos(3*theta)
    base = np.column_stack((borde*np.cos(theta), np.zeros(len(theta)), borde*np.sin(theta)))
    roto = base+np.column_stack((np.zeros(len(theta)), 11+5*np.sin(5*theta), np.zeros(len(theta))))
    extremos = [np.repeat([[0., y, 0.]], len(theta), axis=0) for y in (0., 9.)]
    fondo = Superficie("vidrio_base", [v/ESCALA for v in [extremos[0], base, roto, extremos[1]]],
                       [curva(roto/ESCALA, "junta_borde_roto", sub="arista")])
    return [*salida, (fondo, np.array([0., 7., 0.]), -.79)]
