"""Libro, cuaderno y hojas en el aula de T71. Dibujo y comprobaciones en CPU."""

import argparse
from itertools import combinations
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
sys.path[:0] = [str(PROYECTO / ruta) for ruta in ("nivel_9_fondos/salon",
                                               "nivel_12_peso_en_movimiento",
                                               "nivel_13_interacciones")]

from escena import BOARD, CUADRO, ESCALA, arquitectura, cortina, guion, pesos, piezas_de
from cocina_volumen import GuíasDeCuarto
from linea_v2 import Entintador, codificar, cocina, extraer, guardar, plano_fijo, ver_video
from muebles_salon import bloque, marca
from tela import Tela
from trazo_tinta_digital import Peso
from apoyos import claves, instantes
from apoyos_t52 import tira_guion
from libro_y_papel import mover

FPS, DIBUJOS = 12, 68
G = 9810.
ORIGEN = np.array([1880., 0., 440.])
TABLA = guion("pupitre")["parametros"]
ALTO, BORDE = TABLA["alto"], TABLA["ancho"]/2
DESPLAZAMIENTO = 134.
LIBRO_SALE, CUADERNO_SALE = .83, 1.06
TIEMPO_CAIDA = np.sqrt(2*ALTO/G)
GOLPE_LIBRO, GOLPE_CUADERNO = LIBRO_SALE+TIEMPO_CAIDA, CUADERNO_SALE+TIEMPO_CAIDA
PAPEL = [(1.57, 3.69, -117., 0.),
         (1.78, 4.34, 112., 1.8)]
LIBRO_X = claves([0, .39, .56, LIBRO_SALE, GOLPE_LIBRO, 1.46, 1.63],
                 [196, 196, 203, 290, 394, 416, 417])
CUADERNO_X = claves([0, .43, .58, CUADERNO_SALE, GOLPE_CUADERNO, 1.73, 1.95],
                    [166, 166, 173, 306, 483, 532, 536])
ABERTURA = claves([0., .035, .15, .27, TIEMPO_CAIDA, .56, .73, .88],
                  [0., 0., 25., 81., 132., 169., 158., 164.])
U, V = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(-1, 1, 7))


def suave(u):
    u = np.clip(u, 0., 1.)
    return u*u*(3.-2.*u)


def giro_z(grados):
    c, s = np.cos(np.deg2rad(grados)), np.sin(np.deg2rad(grados))
    return np.array([[c, s, 0.], [-s, c, 0.], [0., 0., 1.]])


def pupitre_x(t):
    avance = suave((t-.39)/.36)
    asiento = suave((t-.75)/.19)
    return -DESPLAZAMIENTO*avance + 7.*(avance-asiento)


def rayas(ancho, alto, largos, etiqueta):
    return [marca(ESCALA, f"{etiqueta}_{i}", [(-ancho, alto, z), (largo, alto, z)])
            for i, (z, largo) in enumerate(largos)]


def fabricar_libro():
    portada = rayas(47, 51.25, [(19, 43), (3, 21), (-12, 35)], "titulo")
    corte = [marca(ESCALA, f"paginas_{i}", [(-73, y, -94.2), (75, y+.5, -94.2)])
             for i, y in enumerate((11, 16, 24, 34, 40))]
    return [
        bloque("libro_tapa_base", (0, 3, 0), (182, 6, 205), 2, ESCALA),
        bloque("libro_bloque_paginas", (2, 25, 0), (172, 38, 188), 2, ESCALA, corte),
        bloque("libro_tapa", (0, 47.5, 0), (182, 7, 205), 2, ESCALA, portada),
        bloque("libro_lomo", (-87, 25.5, 0), (10, 49, 205), 4, ESCALA),
    ]


def fabricar_cuaderno():
    renglon = rayas(78, 9.22, [(z, 76-(i%3)*4) for i, z in enumerate(range(-63, 76, 16))],
                    "renglon")
    recuadro = marca(ESCALA, "etiqueta", [(51, 1.48, -45), (132, 1.48, -45),
                                        (132, 1.48, -11), (51, 1.48, -11)], True)
    grapas = [marca(ESCALA, f"grapa_{i}", [(-91, 9.22, z-4), (-89, 10.8, z),
                                         (-87, 9.22, z+4)]) for i, z in enumerate((-64, 57))]
    base = [
        bloque("cuaderno_base", (0, 1, 0), (188, 2, 178), 0.8, ESCALA),
        bloque("cuaderno_paginas", (2, 5.6, 0), (180, 7.2, 172), 0.8, ESCALA, renglon+grapas),
    ]
    tapa = bloque("cuaderno_tapa", (94, .72, 0), (188, 1.44, 178), .6, ESCALA, [recuadro])
    return base, tapa


def suelo_en_vuelo(t, sale):
    edad = t-sale
    return ALTO if edad <= 0 else max(0., ALTO-.5*G*edad**2)


def limites(puntos):
    planos = puntos.reshape(-1, 3)
    return np.array([planos.min(0), planos.max(0)])


def cola(arriba, y):
    return np.array([0., y-arriba[:, 1].min(), 0.])


class Caida:
    def __init__(self):
        self.pupitre = piezas_de("pupitre")
        self.libro = fabricar_libro()
        self.cuaderno, self.tapa = fabricar_cuaderno()
        self.v_pupitre = self.vertices(self.pupitre)
        self.v_libro = self.vertices(self.libro)
        self.v_cuaderno = self.vertices(self.cuaderno)
        self.v_tapa = self.tapa.vertices*ESCALA
        self.fijas = [*piezas_de("pizarron", BOARD), *cortina(-997, 495, 1),
                      *cortina(1336, 422, 2)]
        for i, (x, z) in enumerate(((-610, 440), (670, 2060), (1880, 2060))):
            self.fijas.extend(piezas_de("pupitre", (x, 0, z), f"fila_2_{i}_"))
            self.fijas.extend(piezas_de("silla_escolar", (x, 0, z-479), f"fila_2_{i}_"))
        extras = arquitectura()
        # La junta se dibuja dentro de la ranura, debajo del plano de apoyo.
        juntas = [g.puntos*ESCALA-[0., 2., 0.] for g in extras["piso"].lineas]
        self.fondo = [extras[k] for k in ("frente", "ventanas", "lateral")]
        self.fondo.append(GuíasDeCuarto("piso", juntas, ESCALA))

    @staticmethod
    def vertices(piezas):
        return np.vstack([p.vertices for p in piezas])*ESCALA

    def pose_libro(self, t):
        u = (t-LIBRO_SALE)/TIEMPO_CAIDA
        angulo = -19.*suave(u) + 19.*suave((t-GOLPE_LIBRO)/.18)
        giro = giro_z(angulo)
        edad = max(0., t-GOLPE_LIBRO)
        velocidad = .09*G*TIEMPO_CAIDA
        base_y = max(suelo_en_vuelo(t, LIBRO_SALE), velocidad*edad-.5*G*edad**2)
        pos = np.array([float(LIBRO_X(t)), 0., -117.])
        pos += cola(self.v_libro @ giro, base_y)
        return giro, pos

    def pose_cuaderno(self, t):
        edad = t-CUADERNO_SALE
        giro = giro_z(-39.*suave(edad/TIEMPO_CAIDA)+39.*suave((t-GOLPE_CUADERNO)/.32))
        abertura = float(ABERTURA(np.clip(edad, 0., .88)))
        giro_tapa = giro_z(abertura) @ giro
        bisagra = np.array([-94., 9.25, 0.]) @ giro
        puntos = np.vstack([self.v_cuaderno @ giro, self.v_tapa @ giro_tapa + bisagra])
        pos = np.array([float(CUADERNO_X(t)), 0., 112.])
        pos += cola(puntos, suelo_en_vuelo(t, CUADERNO_SALE))
        return giro, pos, giro_tapa, bisagra + pos, abertura

    def papel(self, t, i, u, v):
        sale, cae, z, fase = PAPEL[i]
        avance = float(np.clip((t-sale)/(cae-sale), 0., 1.))
        sobre_mesa = suave((t-.51-.1*i)/(sale-.51-.1*i))
        x = -147. + (443. + 9*i)*sobre_mesa
        fase += 13.9*avance
        viento = np.sin(np.pi*avance)**.85
        giro = giro_z(54*viento*np.sin(fase))
        flex = (1.5+16*viento)*(.61*np.sin(2.6*u+.4*v-fase)+.46*v**4)
        puntos = np.stack((81*u, flex, 83*v), axis=-1) @ giro
        x += (404.+54*i)*avance + 49*viento*np.sin(fase+.5)
        altura = ALTO*(1-avance)**1.09 + 45*viento*np.sin(fase-.5)
        pos = np.array([x, 0., z+17*viento*np.cos(fase)])
        return puntos, pos, max(0., altura)

    def malla_papel(self, t, i, detalle=False):
        puntos, pos, altura = self.papel(t, i, U, V)
        pos += cola(puntos.reshape(-1, 3), altura)
        marcas = []
        if detalle:
            u = np.linspace(-.72, .68, 9)
            for j, z in enumerate((-.51, -.33, .02, .22) if i == 0 else (-.48, -.19, .10)):
                linea, _, _ = self.papel(t, i, u[:7+j%3], np.full_like(u[:7+j%3], z))
                marcas.append(marca(ESCALA, f"impreso_{j}", linea+pos+[0., .24, 0.]))
        return puntos+pos, marcas

    def medir(self):
        tiempos = instantes((DIBUJOS-1)/FPS, [.39, .75, LIBRO_SALE, CUADERNO_SALE, GOLPE_LIBRO,
                                                GOLPE_CUADERNO, *(t for p in PAPEL for t in p[:2])])
        muestras = []
        menor_separacion = float("inf")
        nombres = ("libro", "cuaderno", "hoja_1", "hoja_2")
        for t in tiempos:
            caja_mesa = limites(self.v_pupitre+[pupitre_x(t), 0., 0.])
            giro, pos = self.pose_libro(t)
            a, b, c, d, abertura = self.pose_cuaderno(t)
            puntos = [self.v_libro @ giro + pos, np.vstack([self.v_cuaderno @ a+b, self.v_tapa @ c+d]),
                      *(self.malla_papel(t, i)[0] for i in range(len(PAPEL)))]
            cajas = np.array([limites(p) for p in puntos])
            holgura_mesa = np.max(np.maximum(cajas[:, 0]-caja_mesa[1], caja_mesa[0]-cajas[:, 1]), axis=1)
            for i, j in combinations(range(len(cajas)), 2):
                espacio = float(np.max(np.maximum(cajas[i, 0]-cajas[j, 1], cajas[j, 0]-cajas[i, 1])))
                menor_separacion = min(menor_separacion, espacio)
                if espacio < -1e-7:
                    raise ValueError(f"{t:.4f} s: cajas de {nombres[i]} y {nombres[j]} se solapan {abs(espacio):.3f} mm.")
            if cajas[:, 0, 1].min() < -1e-7 or holgura_mesa.min() < -1e-7:
                raise ValueError(f"{t:.4f} s: holguras del pupitre {holgura_mesa}; piso {cajas[:, 0, 1]}.")
            muestras.append([t, pupitre_x(t), abertura, *cajas[:, 0, 1], *holgura_mesa])
        tabla = np.asarray(muestras)
        impactos = [float(tabla[np.flatnonzero(tabla[:, i] < 1e-7)[0], 0]) for i in range(3, 7)]
        if not np.allclose(impactos, [GOLPE_LIBRO, GOLPE_CUADERNO, *[p[1] for p in PAPEL]]):
            raise ValueError(f"Tiempos de contacto distintos de los previstos: {impactos}.")
        return dict(instantes=len(tabla), prueba="Envolventes ortogonales de geometría renderizada",
                    cruces_piso_pupitre=0, cruces_entre_objetos=0,
                    separacion_minima_entre_objetos_mm=menor_separacion,
                    error_apoyo_piso_mm=float(abs(tabla[:, 3:7].min())),
                    desplazamiento_pupitre_mm=float(abs(tabla[:, 1]).max()),
                    abertura_maxima_cuaderno_grados=float(tabla[:, 2].max()),
                    caida_libro_s=float(GOLPE_LIBRO-LIBRO_SALE), rapidez_libro_mm_s=float(G*TIEMPO_CAIDA),
                    rebote_libro_mm=float(tabla[(tabla[:, 0] >= GOLPE_LIBRO), 3].max()),
                    primer_contacto_s=dict(zip(nombres, impactos, strict=True)),
                    columnas=["s", "pupitre_x_mm", "abertura_cuaderno_grados",
                              *(f"piso_{n}_mm" for n in nombres), *(f"mesa_{n}_mm" for n in nombres)],
                    muestras=tabla.tolist())

    def escena(self, t):
        giro, pos = self.pose_libro(t)
        a, b, c, d, _ = self.pose_cuaderno(t)
        objetos = [*self.fijas, *(mover(p, np.eye(3), ORIGEN+[pupitre_x(t), 0., 0.])
                                  for p in self.pupitre),
                   *(mover(p, giro, ORIGEN+pos) for p in self.libro),
                   *(mover(p, a, ORIGEN+b) for p in self.cuaderno), mover(self.tapa, c, ORIGEN+d)]
        for i in range(len(PAPEL)):
            hoja, detalles = self.malla_papel(t, i, True)
            marcas = [marca(ESCALA, f"renglon_{j}", g.puntos*ESCALA+ORIGEN)
                      for j, g in enumerate(detalles)]
            objetos.append(Tela(f"hoja_{i+1}", hoja+ORIGEN, marcas, ESCALA))
        return objetos


def peso_accion(nombre, linea, tamaño):
    nombre_guia = linea.extra["nombre"]
    if nombre.startswith(("libro_", "cuaderno_", "hoja_")):
        detalle = nombre_guia.startswith(("titulo", "paginas", "renglon", "etiqueta", "grapa"))
        if detalle:
            return Peso(1.08, True, .19)
        return Peso(1.95 if nombre.startswith("libro") else 1.55, False, .28)
    if nombre == "cuarto_piso":
        return Peso(.53, True, .13)
    if nombre.startswith("cuarto_"):
        return Peso(.77, True, .11)
    if nombre.startswith("fila_"):
        anterior = pesos(nombre, linea, tamaño)
        return Peso(.66*anterior.grosor, anterior.detalle, .15)
    return pesos(nombre, linea, tamaño)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    op = parser.add_mutually_exclusive_group()
    op.add_argument("--medir", action="store_true")
    op.add_argument("--prueba", action="store_true")
    args = parser.parse_args()
    caida = Caida()
    contacto = caida.medir()
    print({k: v for k, v in contacto.items() if k != "muestras"}, flush=True)
    if args.medir:
        return
    cocina.torch.set_num_threads(3)
    mano = Entintador()
    ojo = (ORIGEN+[1300, 1380, -2260]).tolist()
    mira = (ORIGEN+[293, 449, 24]).tolist()
    plano = plano_fijo(ojo, mira, 47, CUADRO)
    plano["semilla"] = 7843
    vista = cocina.Vista(plano, 0, ESCALA)
    registros = []
    quietas = {}
    fin = int(np.ceil(max(p[1] for p in PAPEL)*FPS))

    def dibujar(i):
        fija = 0 if i/FPS <= .39 else fin if i >= fin else None
        if fija in quietas:
            return quietas[fija]
        objetos = caida.escena(i/FPS)
        pieza_clave = [p.vertices for p in objetos if p.pieza.nombre.startswith(
            ("pupitre_", "libro_", "cuaderno_", "hoja_"))]
        ancho, alto = CUADRO
        xy = vista.proyectar(np.vstack(pieza_clave))*ancho/cocina.v.LADO-[0, (ancho-alto)/2]
        margen = float(min(xy.min(), (np.array([ancho, alto])-xy).min()))
        if margen < 8:
            raise ValueError(f"Dibujo {i}: el encuadre deja apenas {margen:.1f} px de margen.")
        foto, datos = mano.dibujar(objetos, plano, True, caida.fondo,
                                   escala=ESCALA, pesos=peso_accion)
        registros.append(dict(dibujo=i, margen_px=margen,
                              **{k: datos[k] for k in ("comparaciones", "desacuerdos", "guias")}))
        gris = foto.convert("L")
        if fija is not None:
            quietas[fija] = gris
        return gris

    indices = [0, 9, 13, 16, 22, 37, 46, 61]
    if args.prueba:
        tira_guion(AQUI / ".prueba.png", [dibujar(i) for i in indices], indices, FPS)
        return
    with TemporaryDirectory(dir=AQUI, prefix=".caida_") as temporal:
        salida = Path(temporal)
        datos_salida = dict(plano=plano, contacto=contacto)
        guardar(salida / "medidas.json", datos_salida)

        def reproducir(i):
            foto = dibujar(i)
            if i == 37:
                foto.save(salida / "pupitre.png")
            return foto

        ruta = salida / "pupitre.mp4"
        codificar(ruta, CUADRO, DIBUJOS, FPS, reproducir)
        video = ver_video(ruta, *CUADRO, FPS*2, DIBUJOS)
        desacuerdos = sum(r["desacuerdos"] for r in registros)
        comparaciones = sum(r["comparaciones"] for r in registros)
        if desacuerdos or not comparaciones:
            raise ValueError(f"La comprobación de visibilidad dio {desacuerdos} desacuerdos en {comparaciones} muestras.")
        tira_guion(salida / "tira.png", extraer(ruta, indices, 480, 270), indices, FPS)
        datos_salida.update(video=video, comparaciones=comparaciones, desacuerdos=desacuerdos,
                            menor_margen_px=min(r["margen_px"] for r in registros),
                            tira_dibujos=indices, dibujos=registros)
        guardar(salida / "medidas.json", datos_salida)
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)
        print(video, comparaciones, desacuerdos, flush=True)


if __name__ == "__main__":
    main()
