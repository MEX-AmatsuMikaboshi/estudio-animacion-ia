"""Muebles y envases de la tiendita en milímetros. El frente mira hacia −Z."""

import numpy as np

from ensambles import Superficie, anillo, curva, v
from muebles_estacion import rectangulo
from muebles_recamara import bloque
from muebles_salon import marca, vetas
from trazo_tinta_digital import Peso


def niveles_anaquel(alto):
    return np.asarray([.105, .391, .648, .883]) * alto


def niveles_refrigerador(alto):
    return np.asarray([.199, .374, .554, .734]) * alto


def anaquel(p, escala):
    w, h, d = (p[k] for k in ("ancho", "alto", "fondo"))
    piezas = [bloque(f"anaquel_canto_{i}", (0, y-11, 0), (w, 22, d), 1, escala)
              for i, y in enumerate(niveles_anaquel(h))]
    for signo in (-1, 1):
        x = signo * (w/2-39)
        z = d/2-14
        frente = z-14.3
        ranuras = [marca(escala, f"ranura_{i}", [(x, y, frente), (x, y+14, frente)])
                   for i, y in enumerate(np.linspace(h*.15, h*.92, 12))]
        piezas.append(bloque(f"anaquel_pilar_{signo}", (x, h/2, z), (32, h, 28), 3, escala, ranuras))
        piezas.append(bloque(f"anaquel_pie_{signo}", (x, 13, d*.04), (39, 26, d*.9), 5, escala))
        for i, y in enumerate(niveles_anaquel(h)):
            piezas.append(bloque(f"anaquel_mensula_{signo}_{i}", (x, y-37, d*.12),
                                 (24, 30, d*.70), 3, escala))
    return piezas


class CristalPlano:
    transparente = True

    def __init__(self, ancho, abajo, arriba, z, escala):
        self.pieza = v.td.Pieza("exhibidor_vidrio", "caja", 1., 1., 1.)
        self.detalles = []
        self.triangulos = np.empty((0, 3, 3))
        self.vertices = np.asarray([(-ancho/2, abajo, z), (ancho/2, arriba, z+9)]) / escala
        for i, (margen, profundidad) in enumerate(((4, z), (13, z+9))):
            x = ancho/2-margen
            y0, y1 = abajo+margen, arriba-margen
            alto = y1-y0
            caminos = [
                [(-x, y0+alto*.70, profundidad), (-x, y0, profundidad),
                 (x, y0, profundidad), (x, y1, profundidad), (-x, y1, profundidad),
                 (-x, y0+alto*.82, profundidad)],
            ]
            for j, camino in enumerate(caminos):
                self.detalles.append(marca(escala, f"canto_vidrio_{i}_{j}", camino))
        alto = arriba-abajo
        for i, (u, v_, l) in enumerate(((.07, .84, .29), (.16, .83, .16), (.61, .25, .21))):
            x = (u-.5)*ancho
            y = abajo+v_*alto
            xyz = [(x, y, z), (x+l*ancho*.54, y-l*alto*.16, z),
                   (x+l*ancho, y-l*alto*.32, z)]
            self.detalles.append(marca(escala, f"reflejo_vidrio_{i}", xyz))

    def guias(self, vista):
        yield from self.detalles


def exhibidor(p, escala):
    w, h, d = (p[k] for k in ("ancho", "alto", "fondo"))
    marco, bajo, alto = 43, .139*h, .925*h
    frente = -d/2
    centro = (alto+bajo)/2
    ranuras = [marca(escala, f"rejilla_{i}", [(x, bajo*.48, frente-.7), (x, bajo*.68, frente-.7)])
               for i, x in enumerate(np.linspace(-w*.39, w*.39, 24))]
    piezas = [
        bloque("exhibidor_zocalo", (0, bajo/2, 0), (w, bajo, d), 7, escala, ranuras),
        bloque("exhibidor_corona", (0, (h+alto)/2, 0), (w, h-alto, d), 7, escala),
        bloque("exhibidor_respaldo", (0, centro, d/2-15), (w-2*marco, alto-bajo, 30), 4, escala),
        CristalPlano(w-2*marco, bajo, alto, frente+14, escala),
    ]
    for lado in (-1, 1):
        x = lado*(w-marco)/2
        piezas.append(bloque(f"exhibidor_lateral_{lado}", (x, centro, 9), (marco, alto-bajo, d-18),
                             4, escala))
        piezas.append(bloque(f"exhibidor_marco_{lado}", (x, centro, frente+10), (marco, alto-bajo, 20),
                             5, escala))
    x = w/2-marco/2
    piezas.append(bloque("exhibidor_tirador", (x-8, centro+65, frente-17), (18, 263, 34), 6, escala))
    for i, y in enumerate(niveles_refrigerador(h)):
        piezas.append(bloque(f"exhibidor_repisa_{i}", (0, y-8, 52), (w-2*marco-1, 16, d-154),
                             3, escala))
        piezas.append(bloque(f"exhibidor_liston_{i}", (0, y-14, 52-(d-154)/2),
                             (w-2*marco-12, 23, 17), 3, escala))
    return piezas


def mostrador(p, escala):
    w, h, d = (p[k] for k in ("ancho", "alto", "fondo"))
    cuerpo = (w, h-46, d-24)
    z = -cuerpo[2]/2-.7
    guias = [marca(escala, "panel", rectangulo(0, h*.51, w*.85, h*.64, z, 13), True)]
    for i, x in enumerate((-.26, -.085, .085, .26)):
        guias.append(marca(escala, f"junta_panel_{i}", [(w*x, h*.20, z), (w*x, h*.827, z)]))
    return [
        bloque("mostrador_frente", (0, (h-40)/2, 0), cuerpo, 4, escala, guias),
        bloque("mostrador_cubierta", (0, h-20, 0), (w+42, 40, d), 11, escala,
               list(vetas(w, h, d, escala))),
        bloque("mostrador_base", (0, 16, 0), (w-12, 32, d-38), 6, escala),
    ]


def lata(p, escala):
    r, h = p["ancho"]/2, p["alto"]
    perfil = [(0, 0), (.78, 0), (.91, .018), (.995, .065), (1, .13),
              (1, .84), (.98, .89), (.87, .961), (.87, .985), (.81, 1), (0, 1)]
    aros = [anillo(f*r, y*h, 36)/escala for f, y in perfil]
    detalles = [curva(aros[i], etiqueta) for i, etiqueta in ((1, "aro_base"), (8, "aro_superior"))]
    arriba = h+.3
    u = np.linspace(0, 2*np.pi, 25, endpoint=False)
    for etiqueta, x, z, rx, rz in (("aro_anilla", .19, .04, .30, .19),
                                   ("boca_lata", -.38, .04, .23, .31)):
        puntos = np.column_stack((r*(x+rx*np.cos(u)), np.full_like(u, arriba), r*(z+rz*np.sin(u))))
        detalles.append(marca(escala, etiqueta, puntos, True))
    for i, nivel in enumerate((.35, .43)):
        t = np.linspace(-1.34, -.18, 22)
        puntos = np.column_stack(((r+.32)*np.cos(t), h*(nivel+.07*np.sin(2*t)),
                                  (r+.32)*np.sin(t)))
        detalles.append(marca(escala, f"banda_lata_{i}", puntos))
    return [Superficie("lata_cuerpo", aros, detalles)]


class Botella(Superficie):
    transparente = True

    def __init__(self, radios, alturas, escala):
        aros = [anillo(r, y, 36)/escala for r, y in zip(radios, alturas, strict=True)]
        super().__init__("botella_cristal", aros)
        self.alturas = np.asarray(alturas)/escala
        self.radios = np.asarray(radios)/escala

    def guias(self, vista):
        suelo = self.vertices[0]
        vector = (vista.ojo-suelo)[[0, 2]]
        distancia = np.linalg.norm(vector)
        frente = np.arctan2(vector[1], vector[0])
        h = self.alturas[-1]

        def trazo(nombre, niveles, angulos, inset=0):
            r = np.interp(niveles, self.alturas, self.radios)*(1-inset)
            puntos = suelo+np.column_stack((r*np.cos(angulos), niveles, r*np.sin(angulos)))
            return curva(puntos, nombre, False, "arista")

        for lado in (-1, 1):
            intervalos = ((.011, .51), (.66, .983)) if lado == 1 else ((.011, .983),)
            for i, (a, b) in enumerate(intervalos):
                niveles = np.sort(np.r_[a*h, self.alturas[(self.alturas > a*h) & (self.alturas < b*h)], b*h])
                radio = np.interp(niveles, self.alturas, self.radios)
                angulos = frente+lado*np.arccos(np.clip(radio/distancia, 0, 1))
                yield trazo(f"silueta_botella_{lado}_{i}", niveles, angulos)
        for i, (nivel, ini, fin, inset) in enumerate(((.026, -.49, .48, 0), (.055, -.38, .43, .15),
                                                     (.064, .57, 1.41, .17), (.983, -.88, .88, 0),
                                                     (.988, .15, 1.82, .28), (.39, .51, 1.26, .12))):
            angulos = frente+np.pi*np.linspace(ini, fin, 31)
            yield trazo(f"aro_vidrio_{i}", np.full_like(angulos, nivel*h), angulos, inset)
        niveles = np.linspace(.56*h, .77*h, 17)
        yield trazo("reflejo_botella", niveles, frente+np.linspace(.80, .97, len(niveles)))


def botella(p, escala):
    r, h = p["ancho"]/2, p["alto"]
    perfil = np.array([(0, 0), (.77, 0), (.93, .019), (1, .048), (1, .584), (.98, .627),
                       (.89, .671), (.68, .711), (.48, .75), (.43, .807), (.40, .95),
                       (.52, .965), (.53, .982), (.48, 1), (0, 1)])
    aros_tapa = [anillo(f*r, y*h, 36)/escala for f, y in
                 ((0, .963), (.53, .963), (.54, .969), (.54, .991), (.49, 1), (0, 1))]
    tapa = Superficie("botella_tapa", aros_tapa, [curva(aros_tapa[2], "aro_tapa")])
    return [Botella(perfil[:, 0]*r, perfil[:, 1]*h, escala), tapa]


def caja_producto(p, escala):
    w, h, d = (p[k] for k in ("ancho", "alto", "fondo"))
    z = -d/2-.3
    guias = [
        marca(escala, "junta_tapa", [(-w*.44, h+.3, 1.3), (w*.44, h+.3, -.8)]),
        marca(escala, "junta_solapa", [(-w*.455, h*.85, z), (-w*.22, h*.817, z),
                                       (w*.39, h*.815, z), (w*.455, h*.85, z)]),
        marca(escala, "banda_caja", [(-w*.43, h*.24, z), (w*.43, h*.35, z)]),
        marca(escala, "banda_caja_inferior", [(-w*.43, h*.18, z), (w*.43, h*.29, z)]),
    ]
    for lado in (-1, 1):
        for profundidad in (-1, 1):
            x, borde = lado*(w/2-1.2), profundidad*(d/2+.3)
            guias.append(marca(escala, f"doblez_caja_{lado}_{profundidad}",
                               [(x, 4, borde), (x, h-4, borde)]))
    return [bloque("caja_producto_cuerpo", (0, h/2, 0), (w, h, d), 3, escala, guias)]


CONSTRUCTORES = {"anaquel_metal": anaquel, "refrigerador_bebidas": exhibidor, "mostrador_tienda": mostrador,
                 "lata_bebida": lata, "botella_vidrio": botella, "caja_producto": caja_producto}


def construir(guion, escala):
    parametros = guion["parametros"]
    if not all(np.isfinite(x) and 0 < x <= 5000 for x in parametros.values()):
        raise ValueError("Las dimensiones deben ser positivas y expresarse en milímetros.")
    piezas = CONSTRUCTORES[guion["id"]](parametros, escala)
    vertices = np.vstack([p.vertices for p in piezas])*escala
    return piezas, dict(parametros_mm=parametros, limites_mm=[vertices.min(0).tolist(), vertices.max(0).tolist()])


def peso(nombre, linea, tamaño):
    guia = linea.extra["nombre"]
    if guia.startswith(("reflejo_", "aro_vidrio", "ranura_", "rejilla_")):
        return Peso(.84, True, .44)
    if guia.startswith("canto_vidrio_"):
        return Peso(1.03 if "_0_" in guia else .76, True, .28)
    detalle = not (guia.startswith("silueta") or nombre.startswith(("anaquel_canto_", "exhibidor_marco_")))
    alto_envase = nombre.endswith(("lata_cuerpo", "botella_cristal", "caja_producto_cuerpo"))
    if alto_envase:
        return Peso(1.04 if detalle else 1.95, detalle, .32)
    return Peso(1.12 if detalle else 2.02, detalle, .25)
