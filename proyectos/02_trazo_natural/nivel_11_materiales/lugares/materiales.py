"""Guías de madera, metal y vidrio sobre la geometría existente."""
import numpy as np

from ensambles import curva
from trazo_tinta_digital import Peso


def añadir(pieza, detalles):
    anterior = pieza.guias
    pieza.guias = lambda vista: [*anterior(vista), *detalles]


def cara(pieza, eje, signo, direcciones):
    centro = pieza.vertices.mean(0)
    base = np.eye(3)
    if hasattr(pieza, "ejes"):
        base[np.ix_([0, 2], [0, 2])] = pieza.ejes
    local = (pieza.vertices-centro) @ base.T
    medio = np.ptp(local, axis=0)/2
    centro += (local.min(0)+medio) @ base

    def puntos(s, t):
        q = np.zeros((len(s), 3))
        q[:, eje] = signo*(medio[eje]+.0015)
        q[:, direcciones[0]] = medio[direcciones[0]]*s
        q[:, direcciones[1]] = medio[direcciones[1]]*t
        return q @ base + centro

    return puntos


def madera(pieza, eje, signo, direcciones, vetas):
    puntos = cara(pieza, eje, signo, direcciones)
    detalles = []
    for i, (transversal, inicio, fin) in enumerate(vetas):
        s = np.linspace(inicio, fin, 27)
        t = transversal + .046*np.sin(4.7*s+i*1.7) + (.116-.016*i)*np.exp(-((s+.27)/.23)**2)
        detalles.append(curva(puntos(s, t), f"veta_material_{i}", False, "arista"))
    añadir(pieza, detalles)


def boton_metal(pieza):
    puntos = cara(pieza, 2, -1, (1, 0))
    s = np.linspace(-.64, .69, 13)
    añadir(pieza, [curva(puntos(s, -.27+.08*np.sin(np.pi*s)), "brillo_metal_jaladera", False, "arista"),
                   curva(puntos(s[7:], .26-.07*s[7:]), "brillo_metal_respiro", False, "arista")])


def tubo_metal(pieza, lados, intervalos, escala):
    aros = pieza.vertices.reshape(-1, lados, 3)
    detalles = []
    for i, (inicio, fin, x, z) in enumerate(intervalos):
        banda = aros[inicio:fin]
        radio = banda - banda.mean(axis=1, keepdims=True)
        objetivo = np.array([x, .04, z])
        indices = (radio @ objetivo).argmax(axis=1)
        f = np.arange(len(banda))
        p = banda[f, indices]
        normal = radio[f, indices]
        p = p + normal * (.38/escala/np.linalg.norm(normal, axis=1)[:, None])
        detalles.append(curva(p, f"brillo_metal_curvo_{i}", False, "arista"))
    añadir(pieza, detalles)


def vidrio_vaso(pieza, escala):
    aros = pieza.vertices.reshape(-1, 40, 3)
    indices = np.arange(26, 42) % 40
    frente = aros[3, indices]
    corto = np.array([aros[i, j] for i, j in zip([5, 6, 7, 8, 9, 10, 11],
                                                 [30, 30, 31, 31, 31, 32, 32], strict=True)])
    lado = np.array([aros[i, j] for i, j in zip([8, 9, 10, 11, 12, 13],
                                                [33, 33, 34, 34, 34, 35], strict=True)])
    offset = np.array([.23, 0, -.29])/escala
    añadir(pieza, [curva(p+offset, f"canto_vidrio_{i}" if i == 0 else f"brillo_vidrio_{i}",
                         False, "arista") for i, p in enumerate((frente, corto, lado))])


def peso_material(base):
    def peso(nombre, linea, tamaño):
        guia = linea.extra['nombre']
        if guia.startswith("veta_material"):
            return Peso(.79, True, .25)
        if guia.startswith(("brillo_metal", "brillo_vidrio", "canto_vidrio_")):
            return Peso(.83 if tamaño < 110 else 1.03, True, .21)
        if nombre in ("mantel", "toalla", "cortina"):
            if guia.startswith(("pliegue", "presilla", "junta_dobladillo")):
                return Peso(.88 if nombre == "mantel" else 1.03, True, .25)
            return Peso(1.88, False, .27)
        return base(nombre, linea, tamaño)
    return peso
