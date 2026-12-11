"""Cesta perforada y lavadora de carga frontal, construidas en milímetros."""

import numpy as np

from ensambles import Superficie
from geometria_volumen import malla_con_guia
from materiales import superficie, trazo
from muebles_recamara import bloque
from profundidad import mallas
from trazo_tinta_digital import Peso


def seccion(angulo, exponente):
    coseno, seno = np.cos(angulo), np.sin(angulo)
    magnitud = (abs(coseno)**exponente + abs(seno)**exponente)**(1/exponente)
    return coseno / magnitud, seno / magnitud


def cesta(p, escala):
    ancho, fondo, alto, espesor = (p[k] for k in ("ancho", "fondo", "alto", "espesor"))
    if not 0 < espesor < min(ancho, fondo, alto) / 30:
        raise ValueError("La pared de la cesta debe ser delgada respecto al tamaño de la pieza.")

    alturas = (0, .065, .185, .425, .665, .875, .963, .992, 1)
    perfil = (.697, .735, .796, .853, .906, .957, .989, 1, .986)
    columnas = 16
    paso = 2*np.pi/columnas
    marco_base = np.array([[-1, -1], [0, -1], [1, -1], [1, 0],
                           [1, 1], [0, 1], [-1, 1], [-1, 0]])
    borde = np.empty((2*len(marco_base), 2))
    borde[::2] = marco_base
    borde[1::2] = (marco_base+np.roll(marco_base, -1, axis=0))/2
    angulos = np.arctan2(borde[:, 1], borde[:, 0])
    ovalo = np.column_stack(seccion(angulos, 2.7))
    vertices, caras, indice, rayos = [], [], {}, []

    def pared(t, y, lado):
        t = (t + np.pi) % (2*np.pi) - np.pi
        x, z = seccion(t, 4.5)
        radio = np.interp(y, alturas, perfil)
        return np.stack((x*(ancho*radio/2-lado*espesor), y*alto, z*(fondo*radio/2-lado*espesor)), axis=-1)

    def registrar(puntos):
        ids = []
        for punto in np.asarray(puntos):
            clave = tuple(np.round(punto, 8))
            if clave not in indice:
                indice[clave] = len(vertices)
                vertices.append(punto / escala)
            ids.append(indice[clave])
        return np.asarray(ids)

    def unir(a, b, invertir=False):
        for i, j in enumerate(np.roll(np.arange(len(a)), -1)):
            for tri in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                if len(set(tri)) == 3:
                    caras.append(tri[::-1] if invertir else tri)

    for fila, (y0, y1) in enumerate(zip(alturas[:-1], alturas[1:])):
        for columna in range(columnas):
            t0, yc = columna*paso, (y0+y1)/2
            semialto = (y1-y0)/2
            asa = fila == 4 and columna in (0, columnas//2)
            ranura = fila in (2, 3)
            t = t0 + borde[:, 0]*paso/2
            y = yc + borde[:, 1]*semialto
            if fila == 0:
                exterior = registrar(pared(t, y, 0))
                centro = registrar(pared(np.array([t0]), np.array([yc]), 0))
                unir(exterior, np.repeat(centro, len(borde)))
                continue
            if not (asa or ranura):
                for lado in (0, 1):
                    marco = registrar(pared(t, y, lado))
                    centro = registrar(pared(np.array([t0]), np.array([yc]), lado))
                    unir(marco, np.repeat(centro, len(borde)), invertir=bool(lado))
                continue

            # El borde interior de cada hueco comparte sus vértices con el canto.
            medio_t, medio_y = (.90, .59) if asa else (.43, .68)
            giro = (0 if asa else (-.085 if fila == 2 else .085))*paso
            u = t0 + giro + ovalo[:, 0]*paso/2*medio_t
            v = yc + ovalo[:, 1]*semialto*medio_y
            abierto = []
            for lado in (0, 1):
                marco = registrar(pared(t, y, lado))
                corte = registrar(pared(u, v, lado))
                unir(marco, corte, invertir=bool(lado))
                abierto.append(corte)
            unir(*abierto)
            for angulo, nivel, libre in ((t0+giro, yc, True), (t0-.47*paso, yc+.80*semialto, False)):
                ext, interior = pared(angulo, nivel, 0), pared(angulo, nivel, 1)
                normal = (ext-interior)/espesor
                rayos.append(((ext+18*normal)/escala, (interior-18*normal)/escala, libre))

    aro = np.arange(4*columnas)*paso/4

    def anillo(y, lado):
        return pared(aro, np.full_like(aro, y), lado)

    for y, lado in ((0, 0), (alturas[1], 1)):
        superficie_fondo = registrar(anillo(y, lado))
        centro = registrar([[0, y*alto, 0]])
        unir(superficie_fondo, np.repeat(centro, len(aro)), invertir=not lado)
    unir(registrar(anillo(1, 0)), registrar(anillo(1, 1)))

    malla = malla_con_guia("cesta_plastico", np.asarray(vertices), np.asarray(caras))
    contorno = malla.guias
    detalles = [trazo(anillo(y, lado), nombre, escala, True) for y, lado, nombre in (
        (.963, 0, "canto_aro"), (1, .77, "canto_interior"), (.065, 0, "canto_pie"))]
    malla.guias = lambda vista: [*contorno(vista), *detalles]
    verdaderos = [bool(mallas.Rayos(malla.triangulos, ojo).libres(np.array([destino]))[0]) == esperado
                  for ojo, destino, esperado in rayos]
    if not all(verdaderos):
        raise ValueError(f"Fallaron {len(verdaderos)-sum(verdaderos)} rayos en los huecos de la cesta.")
    return [malla], dict(ranuras=2*columnas, agarraderas=2, rayos_de_hueco_y_pared=len(rayos),
                         profundidad_util_mm=alto*(1-alturas[1]))


def lavadora(p, escala):
    ancho, fondo, alto, diametro, saliente = (p[k] for k in (
        "ancho", "fondo", "alto", "diametro_puerta", "saliente_puerta"))
    if not .58*ancho < diametro < .88*min(ancho, alto) or not .03*fondo < saliente < .18*fondo:
        raise ValueError("La puerta circular debe caber en el frente y sobresalir de la carcasa.")
    a = np.arange(64)*2*np.pi/64
    frente = fondo/2
    radio, centro = diametro/2, .470*alto

    def marco(z, retiro=0):
        x, y = seccion(a, 12)
        return np.column_stack(((ancho/2-retiro)*x, ((alto-22)/2-retiro)*y+(alto+22)/2,
                                np.full_like(a, z)))

    def aro(r, z, t=a, x=0., y=centro):
        return np.column_stack((x+r*np.cos(t), y+r*np.sin(t), np.full_like(t, z)))

    def punto(x, y, z):
        return np.tile([x, y, z], (len(a), 1))

    def rectangulo(x, y, w, h, z):
        q, r = seccion(a, 8)
        return np.column_stack((x+w*q/2, y+h*r/2, np.full_like(a, z)))

    anillos = [punto(0, alto*.51, -frente), marco(-frente, 16), marco(-frente+14, 3),
               marco(-frente+29), marco(frente-25), marco(frente-7, 3), marco(frente, 12),
               aro(radio*.96, frente), aro(radio*.86, frente-7), aro(radio*.72, frente-32),
               aro(radio*.70, frente-83), aro(radio*.68, -frente*.45), aro(radio*.59, -frente*.52),
               punto(0, centro, -frente*.52)]
    guias = [trazo(marco(-frente-.45, 30), "junta_trasera", escala, True),
             trazo(rectangulo(-ancho*.289, alto*.247, ancho*.17, alto*.115, -frente-.7),
                   "tapa_servicio_trasera", escala, True)]
    for x in (-1, 1):
        z = np.linspace(-frente+49, frente-66, 40)
        for i, nivel in enumerate((.69, .73)):
            y = alto*nivel + 8*np.sin(np.linspace(0, np.pi, len(z)))
            guias.append(trazo(np.column_stack((np.full_like(z, x*(ancho/2+.6)), y, z)),
                               f"junta_lateral_{x}_{i}", escala))
    for i, (y, retiro) in enumerate(((.833, .036), (.112, .048))):
        x = np.linspace(-ancho*(.5-retiro), ancho*(.5-retiro), 22)
        guias.append(trazo(np.column_stack((x, np.full_like(x, y*alto), np.full_like(x, frente+.7))),
                           f"junta_frente_{i}", escala))
    for nombre, x, y, w, h in (("cajetin", -.294, .904, .322, .090), ("pantalla", .278, .916, .305, .066),
                               ("filtro", .307, .070, .195, .056), ("agarre_cajetin", -.294, .889, .230, .018)):
        guias.append(trazo(rectangulo(x*ancho, y*alto, w*ancho, h*alto, frente+1.1), nombre, escala, True))
    for i, x in enumerate((.172, .229, .291, .356, .411)):
        guias.append(trazo(rectangulo(x*ancho, .865*alto, ancho*.025, alto*.011, frente+1.1),
                           f"boton_{i}", escala, True))
    for i, (r, z) in enumerate(((.673, -.527), (.535, -.527), (.275, -.527))):
        # El círculo posterior está ligeramente hacia la cámara respecto a la pared del tambor.
        guias.append(trazo(aro(radio*r, z*frente+4.7), f"tambor_aro_{i}", escala, True))
    for i, theta in enumerate(a[::4]):
        z = np.linspace(-frente*.31, frente-98, 14)
        rr = np.linspace(radio*.660, radio*.676, len(z))
        guias.append(trazo(np.column_stack((rr*np.cos(theta), centro+rr*np.sin(theta), z)),
                           f"tambor_ranura_{i}", escala))
    carcasa = superficie("lavadora_carcasa", anillos, escala, guias)

    # Los dos cantos circulares forman una sola pieza con hueco central.
    perfil = ((.91, -6), (.982, 0), (1, .22*saliente), (.991, .73*saliente),
              (.968, saliente), (.766, saliente), (.716, .79*saliente),
              (.704, .41*saliente), (.753, .19*saliente), (.787, -7))
    aros = [aro(radio*r, frente+z) for r, z in perfil]
    guias = [trazo(aro(radio*r, frente+z), nombre, escala, True) for r, z, nombre in (
        (.928, saliente+.55, "canto_puerta"), (.768, saliente+.55, "canto_vidrio"))]
    guias.append(trazo(aro(radio*.864, frente+saliente+.7, np.linspace(-.245, .255, 28)),
                       "tirador_curvo", escala))
    for i, (r, desde, hasta) in enumerate(((.65, 1.80, 2.54), (.586, 1.98, 2.43), (.638, 4.75, 5.52))):
        guias.append(trazo(aro(radio*r, frente+.34*saliente, np.linspace(desde, hasta, 26)),
                           f"reflejo_vidrio_{i}", escala))
    puerta = Superficie("lavadora_puerta", [r/escala for r in aros], guias, ciclo=True)

    cx, cy, rd = 0., alto*.911, ancho*.058
    dial = superficie("lavadora_dial", [punto(cx, cy, frente-2), aro(rd, frente+2, x=cx, y=cy),
                                         aro(rd*.92, frente+18, x=cx, y=cy), punto(cx, cy, frente+18)], escala,
                      [trazo([[cx, cy+rd*.43, frente+19], [cx, cy+rd*.84, frente+19]], "marca_dial", escala)])
    patas = [bloque(f"lavadora_pata_{i}", (x, 11, z), (48, 22, 45), 7, escala)
             for i, (x, z) in enumerate((x, z) for x in (-.384*ancho, .384*ancho)
                                        for z in (-.375*fondo, .375*fondo))]
    rayos = mallas.Rayos(carcasa.triangulos, np.array([0, centro, frente+250])/escala)
    objetivos = np.array([[0, centro, -frente*.48], [0, centro, -frente*.58]]) / escala
    panel = mallas.Rayos(carcasa.triangulos, np.array([0, alto*.78, frente+250])/escala)
    resultados = rayos.libres(objetivos).tolist() + panel.libres(np.array([[0, alto*.78, frente-35]])/escala).tolist()
    if resultados != [True, False, False]:
        raise ValueError(f"No se distingue la cavidad del tambor y la carcasa con los rayos: {resultados}")
    return [carcasa, puerta, dial, *patas], dict(rayos_tambor=resultados, patas=len(patas),
                                               profundidad_puerta_cerrada_mm=fondo+saliente)


def construir(guion, escala):
    p = guion["parametros"]
    if not all(np.isfinite(valor) and 0 < valor <= 5000 for valor in p.values()):
        raise ValueError("El guion requiere medidas positivas en milímetros.")
    constructor = {"cesta_ropa": cesta, "lavadora_frontal": lavadora}[guion["id"]]
    piezas, medidas = constructor(p, escala)
    vertices = np.vstack([pieza.vertices for pieza in piezas])*escala
    return piezas, dict(parametros_mm=p, limites_mm=[vertices.min(0).tolist(), vertices.max(0).tolist()], **medidas)


def peso(nombre, linea, tamaño):
    guia = linea.extra["nombre"]
    if guia.startswith(("contorno", "silueta")):
        corto = nombre == "cesta_plastico" and np.ptp(linea.P, axis=0).max() < 43
        return Peso(.99 if corto else 2.20, corto, .32)
    if guia.startswith(("reflejo", "tambor_ranura", "boton")):
        return Peso(.75, True, .34)
    return Peso(1.16, True, .27)
