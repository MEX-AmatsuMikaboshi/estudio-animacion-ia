"""Rincón de lavandería en línea v2. Utiliza los guiones del catálogo en CPU."""

from pathlib import Path
import sys

import numpy as np

AQUI = Path(__file__).resolve().parent
CATALOGO = AQUI.parents[1] / "catalogo_objetos"
sys.path[:0] = [str(CATALOGO), str(AQUI.parent)]

from linea_v2 import Entintador, cocina, guardar, leer, plano_fijo
from cocina_volumen import GuíasDeCuarto, trasladar
from lavanderia import construir, peso
from materiales import trazo
from muebles_recamara import bloque
from trazo_tinta_digital import Peso


ESCALA = 350
CUADRO = (1920, 1080)
PARED, IZQUIERDA, DERECHA = -710, -1120, 1130


def arquitectura():
    muro, suelo, ventana, contacto = [], [], [], []

    def forma(lineas, puntos, cierra=False):
        vuelta = [*puntos, puntos[0]] if cierra else puntos
        lineas.extend(zip(vuelta[:-1], vuelta[1:]))

    for y in (0, 70, 83):
        forma(muro, [(IZQUIERDA, y, 1500), (IZQUIERDA, y, PARED),
                     (DERECHA, y, PARED), (DERECHA, y, 900)])
    for x in (IZQUIERDA, DERECHA):
        muro.append(((x, 83, PARED), (x, 2300, PARED)))
    for y in (410, 735, 1060):
        muro.append(((IZQUIERDA, y, PARED), (DERECHA, y, PARED)))
    for fila, y in enumerate((83, 410, 735)):
        for x in range(IZQUIERDA+245+(fila % 2)*191, DERECHA, 415):
            muro.append(((x, y, PARED), (x, (410, 735, 1060)[fila], PARED)))

    for x in (-820, -430, -40, 350, 740):
        suelo.append(((x, 0, PARED), (x, 0, 1250)))
    for z in (-365, 15, 395, 775, 1155):
        suelo.append(((IZQUIERDA, 0, z), (DERECHA, 0, z)))

    for d, z in ((0, PARED+4), (21, PARED+13), (49, PARED+17)):
        forma(ventana, [(-937+d, 1180+d, z), (-231-d, 1180+d, z),
                        (-231-d, 1685-d, z), (-937+d, 1685-d, z)], True)
    for x in (-590, -571):
        ventana.append(((x, 1229, PARED+17), (x, 1636, PARED+17)))
    for x, y, lon in ((-833, 1348, 119), (-805, 1327, 73), (-491, 1460, 86)):
        ventana.append(((x, y, PARED+14), (x+lon*.47, y+lon, PARED+14)))

    for x, z, n in ((-563, -90, 5), (-109, -90, 4), (-558, -512, 3), (375, 124, 11)):
        for i in range(n):
            dx = (i-(n-1)/2)*19
            largo = 27 + 13*np.sin(np.pi*(i+.5)/n)
            contacto.append(((x+dx-largo, .09, z-8), (x+dx, .09, z+11)))

    return [GuíasDeCuarto(nombre, lineas, ESCALA) for nombre, lineas in (
        ("muro", muro), ("piso", suelo), ("ventana", ventana), ("contacto", contacto))]


def repisa():
    guias = []
    for i, (a, b, z) in enumerate(((86, 333, -506), (239, 599, -482),
                                  (502, 721, -513), (449, 661, -558))):
        x = np.linspace(a, b, 34)
        guias.append(trazo(np.column_stack((x, np.full_like(x, 1040.6), z+5*np.sin(x/63+i))),
                           f"veta_madera_{i}", ESCALA))
    piezas = [bloque("repisa_madera", (401, 1023, -591), (730, 34, 238), 8, ESCALA, guias)]
    for x in (131, 665):
        piezas.append(bloque(f"soporte_repisa_{x}", (x, 958, -641), (24, 96, 138), 4, ESCALA))
    piezas.append(bloque("alféizar", (-584, 1173, -667), (760, 26, 86), 5, ESCALA))

    for i, (x, y, z, w, h, d) in enumerate(((352, 1066, -579, 324, 52, 210),
                                            (367, 1113, -583, 287, 42, 194),
                                            (342, 1151, -576, 224, 34, 174))):
        detalles = []
        for j, dy in enumerate((-.17, .10)):
            u = np.linspace(0, 1, 43)
            detalles.append(trazo(np.column_stack((x+w*(-.43+.86*u), y+h*dy+1.6*np.sin(4.5*u+i+j),
                                                  z+d/2+.55+.22*np.sin(6*u))),
                                  f"dobladillo_{i}_{j}", ESCALA))
        piezas.append(bloque(f"toalla_doblada_{i}", (x, y, z), (w, h, d), h*.36, ESCALA, detalles))
    return piezas


def pesos(nombre, linea, tamaño):
    if nombre.startswith("cuarto_"):
        grosor = {"cuarto_muro": .67, "cuarto_piso": .60,
                  "cuarto_ventana": 1.07, "cuarto_contacto": 1.34}[nombre]
        return Peso(grosor, True, .18)
    if nombre.startswith("toalla_"):
        detalle = linea.extra["nombre"].startswith("dobladillo")
        return Peso(.89 if detalle else 1.88, detalle, .33)
    return peso(nombre, linea, tamaño)


def main():
    cocina.torch.set_num_threads(3)
    piezas, limites, grupos = [], {}, {}
    for nombre, origen in (("lavadora_frontal", (-350, 0, -305)), ("cesta_ropa", (390, 0, -5))):
        partes, _ = construir(leer(CATALOGO / nombre / "guion.json"), ESCALA)
        situadas = [trasladar(parte, np.asarray(origen)/ESCALA, "") for parte in partes]
        vertices = np.vstack([parte.vertices for parte in situadas])*ESCALA
        limites[nombre] = np.array([vertices.min(0), vertices.max(0)])
        grupos[nombre] = vertices/ESCALA
        piezas.extend(situadas)
    apoyos = {nombre: float(caja[0, 1]) for nombre, caja in limites.items()}
    separacion = float(limites["cesta_ropa"][0, 0]-limites["lavadora_frontal"][1, 0])
    holguras = {nombre: float(caja[0, 2]-PARED) for nombre, caja in limites.items()}
    if max(map(abs, apoyos.values())) > 1e-7 or min(separacion, *holguras.values()) <= 0:
        raise ValueError("Los dos objetos deben tocar el piso y caber entre sí y la pared.")

    plano = plano_fijo([1100, 1300, 2220], [5, 675, -270], 68, CUADRO)
    plano["semilla"] = 31063
    vista = cocina.Vista(plano, 0, ESCALA)
    factor = CUADRO[0]/cocina.v.LADO
    desplazamiento = np.array([0, (CUADRO[0]-CUADRO[1])/2])
    margenes = {}
    for nombre, vertices in grupos.items():
        proy = vista.proyectar(vertices)*factor-desplazamiento
        margenes[nombre] = float(min(proy.min(), (np.asarray(CUADRO)-proy.max(axis=0)).min()))
    if min(margenes.values()) < 25:
        raise ValueError(f"El encuadre debe mostrar los objetos completos: {margenes}")
    foto, datos = Entintador().dibujar([*piezas, *repisa()], plano, True,
                                      arquitectura(), escala=ESCALA, pesos=pesos)
    esenciales = {"lavadora_puerta", "cesta_plastico", "cuarto_ventana", "cuarto_piso", "repisa_madera"}
    if datos["desacuerdos"] or not datos["comparaciones"] or not esenciales <= datos["guias"].keys():
        raise ValueError("Falló la visibilidad del fondo o falta una pieza esencial de la composición.")
    foto.convert("L").save(AQUI / "lavanderia.png")
    control = dict(plano=plano, apoyo_en_piso_mm=apoyos, separacion_lateral_mm=separacion,
                   margen_minimo_en_cuadro_px=margenes,
                   holgura_a_pared_mm=holguras, **{k: datos[k] for k in ("comparaciones", "desacuerdos", "guias")})
    guardar(AQUI / "medidas.json", control)
    print(control, flush=True)


if __name__ == "__main__":
    main()
