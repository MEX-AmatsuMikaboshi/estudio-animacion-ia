"""Marco tubular y asiento suspendido alrededor de un eje fijo."""

import numpy as np

from construir_cocina import limites
from ensambles import curva
from geometria_volumen import malla_con_guia


def caras_tubo(n):
    i = np.arange(n)
    j = (i + 1) % n
    return np.concatenate([
        np.column_stack((i, j, j + n)), np.column_stack((i, j + n, i + n)),
        np.column_stack((j, i, np.full(n, 2*n))),
        np.column_stack((i + n, j + n, np.full(n, 2*n + 1))),
    ])


def tubo(nombre, inicio, fin, radio, escala, ras_de_suelo=False):
    inicio, fin = np.array(inicio), np.array(fin)
    eje = (fin - inicio) / np.linalg.norm(fin - inicio)
    auxiliar = [0., 0., 1.] if abs(eje[2]) < .85 else [1., 0., 0.]
    u = np.cross(auxiliar, eje)
    u /= np.linalg.norm(u)
    v = np.cross(eje, u)
    angulo = np.arange(24) * (2*np.pi/24)
    aro = radio * (np.cos(angulo)[:, None]*u + np.sin(angulo)[:, None]*v)
    pie = inicio + aro
    if ras_de_suelo:
        pie -= (pie[:, 1:2] / eje[1]) * eje
    vertices = np.vstack((pie, fin + aro, inicio, fin))
    return malla_con_guia(nombre, vertices / escala, caras_tubo(len(angulo)))


class Columpio:
    def __init__(self, parametros, escala, centro=(0., 0., 0.)):
        self.p = parametros
        self.escala, self.centro = escala, np.asarray(centro)
        self.x = parametros["distancia_patas_x"]/2
        self.z = parametros["distancia_patas_z"]/2
        self.radio_viga = parametros["diametro_viga"]/2
        self.radio_pata = parametros["diametro_pata"]/2
        self.y_viga = parametros["alto_viga"]
        self.y_pivote = self.y_viga - self.radio_viga - 22
        self.y_asiento = parametros["altura_union_asiento"]
        self.largo = parametros["largo_asiento"]
        self.fondo = parametros["fondo_asiento"]
        self.grosor = parametros["grosor_asiento"]
        self.flecha = parametros["flecha_asiento"]
        self.x_pivote = self.largo*.55
        self.x_union = self.largo*.485
        self.radio_giro = self.y_pivote-self.y_asiento
        if not (self.x > self.x_pivote + 300 and self.z > self.fondo and self.radio_giro > 500
                and self.y_asiento > self.flecha + self.grosor > 0
                and 0 < self.grosor < self.fondo < self.largo):
            raise ValueError("Revisa las medidas del marco y el asiento del columpio.")

    def tubo(self, nombre, a, b, radio, suelo=False):
        return tubo(nombre, self.centro+a, self.centro+b, radio, self.escala, suelo)

    def marco(self):
        extremo = self.x + 74
        piezas = [self.tubo("columpio_viga", [-extremo, self.y_viga, 0], [extremo, self.y_viga, 0], self.radio_viga)]
        for i, signo in enumerate((-1, 1)):
            x = signo*self.x
            for j, z in enumerate((-self.z, self.z)):
                piezas.append(self.tubo(f"columpio_pata_{i}_{j}", [x, 0, z],
                                        [x, self.y_viga, 0], self.radio_pata, True))
            x = signo*self.x_pivote
            piezas.append(self.tubo(f"columpio_anclaje_{i}", [x, self.y_pivote-5, 0],
                                    [x, self.y_viga, 0], 19.))
        return piezas

    def girar(self, puntos, angulo):
        x, y, z = np.asarray(puntos).T
        dy = y - self.y_pivote
        c, s = np.cos(angulo), np.sin(angulo)
        return np.column_stack((x, self.y_pivote + c*dy + s*z, -s*dy + c*z)) + self.centro

    def uniones(self, angulo):
        arriba = [[s*self.x_pivote, self.y_pivote, 0.] for s in (-1, 1)]
        abajo = [[s*self.x_union, self.y_asiento, 0.] for s in (-1, 1)]
        return self.girar(arriba, angulo), self.girar(abajo, angulo)

    def asiento(self, angulo):
        u = np.sort(np.r_[np.linspace(-1., 1., 13), -.97, .97])
        y = self.y_asiento - self.flecha*np.maximum(1-(u/.97)**2, 0.)
        z = self.fondo/2 * (1 - .16*np.abs(u)**8)
        x = self.largo/2*u
        anillos = np.stack([np.column_stack((x, y+dy, lado*z))
                            for dy, lado in ((0, -1), (-self.grosor, -1),
                                             (-self.grosor, 1), (0, 1))], axis=1)
        caras = []
        for i in range(len(u)-1):
            for j in range(4):
                k = (j+1) % 4
                a, b, c, d = 4*i+j, 4*i+k, 4*(i+1)+k, 4*(i+1)+j
                caras.extend(((a, b, c), (a, c, d)))
        extremo = 4*(len(u)-1)
        caras.extend(((0, 3, 2), (0, 2, 1), (extremo, extremo+1, extremo+2), (extremo, extremo+2, extremo+3)))
        vertices = self.girar(anillos.reshape(-1, 3), angulo) / self.escala
        pieza = malla_con_guia("columpio_asiento", vertices, np.asarray(caras)[:, ::-1])
        borde = pieza.guias
        filete = self.girar(np.column_stack((x[1:-1], y[1:-1], -.78*z[1:-1])), angulo) / self.escala
        pieza.guias = lambda vista: [*borde(vista), curva(filete, "borde_asiento", False, "arista")]
        return pieza

    def cadena(self, i, a, b):
        nombre = f"columpio_cadena_{i}"
        eje = b-a
        largo = np.linalg.norm(eje)
        eje /= largo
        pieza = tubo(nombre, a, b, 3.5, self.escala)
        lado = np.cross(eje, [1., 0., 0.])
        lado /= np.linalg.norm(lado)
        transversal = np.cross(lado, eje)
        lazo = np.linspace(0., 2*np.pi, 13)
        marcas = []
        for j, t in enumerate(np.linspace(35., largo-35., 27)):
            ancho = (transversal + lado)/np.sqrt(2) if j % 2 else (transversal-lado)/np.sqrt(2)
            anillo = a + (t + 28*np.sin(lazo))[:, None]*eje + (10*np.cos(lazo))[:, None]*ancho
            marcas.append(curva(anillo / self.escala, f"eslabon_{j}", True, "arista"))
        borde = pieza.guias
        pieza.guias = lambda vista: [*borde(vista), *marcas]
        return pieza

    def movil(self, angulo):
        arriba, abajo = self.uniones(angulo)
        return [self.asiento(angulo), *(self.cadena(i, a, b) for i, (a, b) in enumerate(zip(arriba, abajo, strict=True)))]


def construir(guion, escala):
    modelo = Columpio(guion["parametros"], escala)
    piezas = [*modelo.marco(), *modelo.movil(0.)]
    bajo, alto = limites(piezas, escala)
    arriba, abajo = modelo.uniones(0.)
    return piezas, dict(apoyo_mm=float(bajo[1]), alto_total_mm=float(alto[1]),
                        ancho_total_mm=float(alto[0]-bajo[0]),
                        altura_min_asiento_reposo_mm=float(limites([piezas[-3]], escala)[0][1]),
                        largo_cadenas_mm=np.linalg.norm(arriba-abajo, axis=1).tolist())
