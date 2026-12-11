"""Escenario 3D de la sala y cámaras de trabajo para T61."""
from pathlib import Path
import sys

import numpy as np

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CATALOGO = PROYECTO / "catalogo_objetos"
sys.path[:0] = [str(CATALOGO), str(PROYECTO / "nivel_13_interacciones")]
from apoyos_t52 import ESCALA, celular, libro, traslado
from cama import Entintador, cocina, guardar, leer, plano_fijo
from cocina_volumen import GuíasDeCuarto, trasladar
from muebles_recamara import construir
from muebles_sala import alfombra, mesa, patas, sofa, ubicacion_asientos
from trazo_tinta_digital import Peso

SOFA = (-390, 790)
MESA = (340, -520)
ALFOMBRA = (250, -665)
BURO = (880, 918)
PARED = 1340
LATERAL = -1550
CUADRO = (1920, 1080)


def guion(nombre):
    return leer(CATALOGO / nombre / "guion.json")


def fondo():
    alto = 2470
    esquinas = [(LATERAL, PARED), (3400, PARED), (LATERAL, -2800)]
    lineas = [[(x, y, z), (a, y, b)]
              for y in (0, 75, 88, alto) for (x, z), (a, b) in
              [(esquinas[0], esquinas[1]), (esquinas[0], esquinas[2])]]
    lineas += [[(LATERAL, 0, PARED), (LATERAL, alto, PARED)]]
    for i, x in enumerate(range(LATERAL+240, 3000, 268)):
        lineas.append([(x, 0, -2800), (x, 0, PARED)])
        for z in range(-2810+(i%3)*380, PARED-100, 1140):
            lineas.append([(max(x-268, LATERAL), 0, z), (x, 0, z)])
    # Ventana con marco interior, montantes y un par de líneas de vidrio.
    x0, x1, y0, y1 = -1325, 319, 1027, 2060
    for d in (0, 27, 54):
        rect = [(x0+d, y0+d, PARED), (x1-d, y0+d, PARED),
                (x1-d, y1-d, PARED), (x0+d, y1-d, PARED)]
        lineas.extend((a, b) for a, b in zip(rect, rect[1:]+rect[:1]))
    for x in (-514, -491):
        lineas.append([(x, y0+54, PARED), (x, y1-54, PARED)])
    for y in (1408, 1432):
        lineas.append([(x0+54, y, PARED), (x1-54, y, PARED)])
    for x in (-1150, -1095, -271, -233):
        lineas.append([(x, 1700, PARED), (x+119, 1879, PARED)])
    return [GuíasDeCuarto("sala", lineas, ESCALA)]


def pesos(nombre, linea, tamaño):
    etiqueta = linea.extra["nombre"]
    if nombre.startswith("cuarto_"):
        return Peso(.70, True, .13)
    if etiqueta == "junta_apoyo":
        return Peso(2.20, True, .19)
    if etiqueta.startswith("pliegue_alfombra"):
        return Peso(2.25, False, .28)
    if etiqueta.startswith(("junta", "pliegue", "veta", "pantalla")):
        return Peso(1.10 if tamaño < 250 else 1.28, True, .26)
    if nombre.startswith(("sofa_asiento", "sofa_respaldo", "libro")):
        return Peso(2.48, False, .34)
    return Peso(1.55 if tamaño < 100 else 2.14, False, .24)


class Sala:
    def __init__(self):
        self.sofa = guion("sofa")["parametros"]
        self.mesa = guion("mesa_centro")["parametros"]
        self.alfombra = guion("alfombra")["parametros"]
        x, z, _, _ = ubicacion_asientos(self.sofa)
        self.libro_xz = (SOFA[0]-x, SOFA[1]+z)
        self.asiento = self.sofa["nivel_bastidor"]+125
        self.libro, self.vertices_libro = libro()
        self.cel, _ = celular()
        self.extras = fondo()
        buro = guion("buro")
        buro["parametros"]["apertura_cajon_mm"] = 0
        alto = buro["parametros"]["alto"]
        self.fijos = [trasladar(p, np.asarray(pos)/ESCALA, "")
                      for g, pos in [(buro, (BURO[0], 0, BURO[1])),
                                     (guion("lampara_buro"), (BURO[0]-42, alto, BURO[1]+24))]
                      for p in construir(g, ESCALA)[0]]

    def geometria(self, aire=0, baja=0, arrastre=0, cresta=0, mostrar_libro=True):
        mm = (MESA[0]+arrastre, MESA[1])
        pie = (*patas(self.mesa, mm)[2], self.mesa["pata"]/2)
        mobiliario = [
            *self.fijos,
            *sofa(self.sofa, ESCALA, SOFA, baja),
            *mesa(self.mesa, ESCALA, mm, self.alfombra["espesor"]),
            *alfombra(self.alfombra, ESCALA, ALFOMBRA, pie if cresta else None, cresta),
            *traslado(self.cel, (mm[0]-116, self.mesa["alto"]+self.alfombra["espesor"], mm[1]+36)),
        ]
        if mostrar_libro:
            x, z = self.libro_xz
            mobiliario.extend(traslado(self.libro, (x, self.asiento-baja+aire, z)))
        return mobiliario


def camara(nombre, cuadro=CUADRO):
    ojos = {
        "sala": ([1540, 1900, -3820], [-80, 775, 305], 57),
        "libro": ([100, 1285, -775], [-705, 565, 630], 38),
        "alfombra": ([1610, 718, -1830], [970, 118, -815], 46),
    }
    ojo, mira, campo = ojos[nombre]
    return dict(plano_fijo(ojo, mira, campo, cuadro), semilla=6170)


def main():
    cocina.torch.set_num_threads(2)
    escena = Sala()
    imagen, registro = Entintador().dibujar(escena.geometria(mostrar_libro=False),
                                           camara("sala"), True, escena.extras, pesos=pesos)
    if registro["desacuerdos"]:
        print(f"Visibilidad: {registro['desacuerdos']} desacuerdos.")
    imagen.save(AQUI / "sala.png")
    guardar(AQUI / "medidas.json", {k: registro[k] for k in ("comparaciones", "desacuerdos", "guias")})


if __name__ == "__main__":
    main()
