"""Aula de T71, con el mobiliario del catálogo proyectado y entintado en CPU."""

from pathlib import Path
import sys

import numpy as np

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CATALOGO = PROYECTO / "catalogo_objetos"
sys.path[:0] = [str(CATALOGO), str(AQUI.parent), str(PROYECTO / "nivel_11_materiales")]

from linea_v2 import Entintador, cocina, guardar, leer, plano_fijo
from cocina_volumen import GuíasDeCuarto, trasladar
from muebles_salon import construir, marca, peso, tubo
from tela import Tela
from trazo_tinta_digital import Peso

ESCALA = 350
CUADRO = (1920, 1080)
FRENTE, ATRAS, IZQUIERDA, DERECHA, TECHO = 4800, -5120, -2990, 3420, 3075
BOARD = np.array([0, 1072, FRENTE-30])
BORRADOR_X = 935


def guion(nombre):
    return leer(CATALOGO / nombre / "guion.json")


PIZARRON = guion("pizarron")["parametros"]
NIVEL_REPISA = BOARD[1] + PIZARRON["alto_repisa"]
BORDE_REPISA = BOARD[2] - PIZARRON["espesor"]/2 - PIZARRON["fondo_repisa"] + 4
BASE_BORRADOR = np.array([BORRADOR_X, NIVEL_REPISA, BORDE_REPISA+37])


def piezas_de(nombre, lugar=(0, 0, 0), prefijo=""):
    objetos, _ = construir(guion(nombre), ESCALA)
    return [trasladar(p, np.asarray(lugar)/ESCALA, prefijo) for p in objetos]


def polilinea(lineas, puntos):
    lineas.extend(zip(puntos[:-1], puntos[1:]))


def rectangulo(lineas, puntos):
    polilinea(lineas, [*puntos, puntos[0]])


def arquitectura():
    frontal, lateral, piso, ventanas, marcas = [], [], [], [], []
    for y in (0, 91, 108, TECHO):
        frontal.append(((IZQUIERDA, y, FRENTE), (DERECHA, y, FRENTE)))
        lateral.append(((IZQUIERDA, y, ATRAS), (IZQUIERDA, y, FRENTE)))
        lateral.append(((DERECHA, y, ATRAS), (DERECHA, y, FRENTE)))
    for x in (IZQUIERDA, DERECHA):
        frontal.append(((x, 0, FRENTE), (x, TECHO, FRENTE)))
    for x in range(IZQUIERDA+257, DERECHA, 311):
        piso.append(((x, 0, ATRAS), (x, 0, FRENTE)))
    for j, x in enumerate(range(IZQUIERDA+257, DERECHA-150, 311)):
        for z in range(ATRAS+220+(j%4)*435, FRENTE-60, 1775):
            piso.append(((max(x-311, IZQUIERDA), 0, z), (x, 0, z)))

    for z0, z1 in ((-3480, -1250), (-1090, 1140), (1300, 3530)):
        for d in (0, 27, 51):
            x, a, b, y0, y1 = IZQUIERDA+d/2, z0+d, z1-d, 934+d, 2682-d
            rectangulo(ventanas, [(x, y0, a), (x, y1, a), (x, y1, b), (x, y0, b)])
        for z in (z0+743, z0+766, z1-766, z1-743):
            ventanas.append(((IZQUIERDA+27, 985, z), (IZQUIERDA+27, 2631, z)))
        for y in (1610, 1638):
            ventanas.append(((IZQUIERDA+27, y, z0+51), (IZQUIERDA+27, y, z1-51)))
        for z in (z0+288, z0+345, z1-419):
            ventanas.append(((IZQUIERDA+29, 1815, z), (IZQUIERDA+29, 2190, z+207)))
        for y, x in ((918, IZQUIERDA+109), (941, IZQUIERDA+109)):
            ventanas.append(((x, y, z0-48), (x, y, z1+48)))

    # Puerta con ventanilla, rejilla y manija cerca de la pared frontal.
    for paso in (0, 28, 63):
        a, b, y, z = 2200+paso, 3180-paso, 2300-paso, FRENTE-5-paso*.08
        polilinea(frontal, [(a, 0, z), (a, y, z), (b, y, z), (b, 0, z)])
    for d in (0, 24):
        z = FRENTE-16
        rectangulo(frontal, [(2370+d, 1360+d, z), (2370+d, 2070-d, z),
                             (2995-d, 2070-d, z), (2995-d, 1360+d, z)])
    for y in (422, 469, 516):
        frontal.append(((2390, y, FRENTE-16), (2980, y, FRENTE-16)))
    frontal.append(((2300, 1041, FRENTE-22), (2414, 1041, FRENTE-22)))
    frontal.append(((2298, 1040, FRENTE-22), (2298, 1017, FRENTE-22)))

    for x in (-1040, 1130):
        for z in (610, 2910):
            x0, x1, z0, z1 = x-115, x+115, z-670, z+670
            rectangulo(lateral, [(x0, TECHO-80, z0), (x1, TECHO-80, z0),
                                 (x1, TECHO-80, z1), (x0, TECHO-80, z1)])
            polilinea(lateral, [(x0, TECHO-80, z0), (x0, TECHO-13, z0),
                                (x1, TECHO-13, z0), (x1, TECHO-80, z0)])
            for d in (43, 81):
                lateral.append(((x0+d, TECHO-82, z0+55), (x0+d, TECHO-82, z1-55)))

    reloj_x, reloj_y, reloj_z = 690, 2540, FRENTE-35
    for r in (139, 122):
        a = np.linspace(0, 2*np.pi, 42)
        polilinea(frontal, [(reloj_x+r*np.cos(t), reloj_y+r*np.sin(t), reloj_z) for t in a])
    for t in np.arange(12)*np.pi/6:
        frontal.append(tuple((reloj_x+r*np.cos(t), reloj_y+r*np.sin(t), reloj_z-1)
                             for r in (101, 113)))
    polilinea(frontal, [(reloj_x-47, reloj_y+24, reloj_z-1),
                        (reloj_x, reloj_y, reloj_z-1), (reloj_x+43, reloj_y+76, reloj_z-1)])

    z = BOARD[2] + 8 - PIZARRON["espesor"]/2 - .2
    polilinea(marcas, [(-1250, 1440, z), (-968, 1760, z), (-758, 1440, z), (-1250, 1440, z)])
    polilinea(marcas, [(-968, 1760, z), (-968, 1440, z), (-934, 1440, z), (-934, 1472, z),
                       (-968, 1472, z)])
    for x0, x1, y in ((-610, -405, 1695), (-574, -460, 1640), (-603, -300, 1562),
                      (-618, -448, 1500), (865, 1090, 1224), (928, 1205, 1201)):
        marcas.append(((x0, y, z), (x1, y+2, z)))
    return {nombre: GuíasDeCuarto(nombre, g, ESCALA) for nombre, g in (
        ("frente", frontal), ("lateral", lateral), ("piso", piso),
        ("ventanas", ventanas), ("gis", marcas))}


def cortina(z0, ancho, numero):
    u = np.linspace(0, 1, 33)
    v = np.linspace(0, 1, 12)
    U, V = np.meshgrid(u, v)

    def superficie(u, v):
        altura = 2707 - (1564+34*np.sin(u*11.1+1.5))*v
        x = IZQUIERDA+102 + 43*np.cos(u*7*np.pi-.25)*(1+.22*v) + 27*v*v
        z = z0 + ancho*(u-.13*np.sin(np.pi*v)*u) + 19*np.sin(5*v+7*u)*v
        return np.stack([x, altura, z], axis=-1)

    rasgos = []
    for i, f in enumerate((.09, .24, .43, .61, .79, .93)):
        t = np.linspace(0 if i%2 else .045, .96 if i%3 else .85, 19)
        xyz = superficie(np.full_like(t, f), t) + [1.6, 0, 0]
        rasgos.append(marca(ESCALA, f"pliegue_{i}", xyz))
    rasgos.append(marca(ESCALA, "dobladillo", superficie(u, np.full_like(u, .978)) + [1.6, 0, 0]))
    return [
        Tela(f"cortina_{numero}", superficie(U, V), rasgos, ESCALA),
        tubo(f"riel_{numero}", (IZQUIERDA+101, 2733, z0-31),
             (IZQUIERDA+101, 2733, z0+ancho+58), 17, ESCALA),
    ]


def pesos(nombre, linea, tamaño):
    if nombre == "cuarto_gis":
        return Peso(1.19, True, .16)
    if nombre == "cuarto_piso":
        return Peso(.65, True, .12)
    if nombre == "cuarto_ventanas":
        return Peso(1.07, True, .17)
    if nombre.startswith("cuarto_"):
        return Peso(1.13, True, .16)
    if nombre.startswith("cortina_"):
        detalle = linea.extra["nombre"].startswith(("pliegue", "dobladillo"))
        return Peso(1.21 if detalle else 2.12, detalle, .30)
    if nombre.startswith("fila_"):
        nombre = nombre.split("_", 3)[3]
    return peso(nombre, linea, tamaño)


def aula():
    objetos = [*piezas_de("pizarron", BOARD), *piezas_de("borrador_gis", BASE_BORRADOR)]
    apoyos, volumenes = [], []
    for fila, z in enumerate((-2800, -1180, 440, 2060)):
        for col, x in enumerate((-1870, -610, 670, 1880)):
            for nombre, delta in (("pupitre", 0), ("silla_escolar", -479)):
                grupo = piezas_de(nombre, (x, 0, z+delta), f"fila_{fila}_{col}_")
                puntos = np.vstack([p.vertices for p in grupo])*ESCALA
                a, b = puntos.min(0), puntos.max(0)
                apoyos.append(float(a[1]))
                volumenes.append((a, b))
                objetos.extend(grupo)
    for j, (z, ancho) in enumerate(((-3452, 616), (-997, 495), (1336, 422))):
        objetos.extend(cortina(z, ancho, j))
    holguras = [max(np.maximum(a-d, c-b)[[0, 2]]) for i, (a, b) in enumerate(volumenes)
                for c, d in volumenes[i+1:]]
    if min(holguras) <= 0 or max(abs(y) for y in apoyos) > 1e-7:
        raise ValueError("Hay mobiliario que cruza otra fila o pierde contacto con el piso.")
    return objetos, dict(juegos=len(volumenes)//2, separaciones=len(holguras),
                         menor_separacion_mm=float(min(holguras)),
                         mayor_error_apoyo_mm=max(abs(y) for y in apoyos))


def main():
    cocina.torch.set_num_threads(3)
    objetos, montaje = aula()
    extras = arquitectura()
    plano = plano_fijo([570, 1560, -5090], [-245, 1250, FRENTE], 68, CUADRO)
    plano["semilla"] = 7130
    foto, datos = Entintador().dibujar(objetos, plano, True, extras.values(), escala=ESCALA, pesos=pesos)
    if datos["desacuerdos"] or not datos["comparaciones"]:
        raise ValueError("Falló la doble comprobación de visibilidad del aula.")
    esenciales = {"cuarto_ventanas", "pizarron_panel"}
    if not esenciales <= datos["guias"].keys() or not any(n.startswith("cortina_") for n in datos["guias"]):
        raise ValueError("La toma debe mostrar las ventanas, alguna cortina y el pizarrón.")
    foto.convert("L").save(AQUI / "salon.png")
    guardar(AQUI / "medidas.json", dict(plano=plano, montaje=montaje,
                                       **{k: datos[k] for k in ("comparaciones", "desacuerdos", "guias")}))
    print(montaje, datos["comparaciones"], datos["desacuerdos"], flush=True)


if __name__ == "__main__":
    main()
