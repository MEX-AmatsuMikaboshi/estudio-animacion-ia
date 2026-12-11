"""Construcción de cubiertos de una pieza, con espesor y oclusión en 3D."""
from collections import Counter, defaultdict

import numpy as np
from scipy.interpolate import PchipInterpolator

from profundidad import finamente, mallas
import vuelta as v


def cadenas(aristas):
    """Agrupa aristas contiguas sin repetir ninguna, incluso si forman un ciclo."""
    vecinos = defaultdict(list)
    for a, b in aristas:
        vecinos[a].append(b)
        vecinos[b].append(a)
    pendientes = {tuple(e) for e in aristas}
    comienzos = sorted(k for k, red in vecinos.items() if len(red) != 2)
    comienzos += sorted(k for k, red in vecinos.items() if len(red) == 2)
    for a in comienzos:
        for b in vecinos[a]:
            arista = tuple(sorted((a, b)))
            if arista not in pendientes:
                continue
            pendientes.remove(arista)
            paso = [a, b]
            while len(vecinos[paso[-1]]) == 2 and paso[-1] != a:
                previo, ultimo = paso[-2:]
                c = next(x for x in vecinos[ultimo] if x != previo)
                arista = tuple(sorted((ultimo, c)))
                if arista not in pendientes:
                    break
                pendientes.remove(arista)
                paso.append(c)
            yield paso


class Cubierto:
    def __init__(self, nombre, parametros, escala, semilla):
        self.nombre = nombre
        self.semilla = semilla
        perfil = np.asarray(parametros["perfil_longitudinal"], dtype=float) / escala
        espesor = float(parametros["espesor"]) / escala
        if (perfil.ndim != 2 or perfil.shape[1] != 3 or not 4 <= len(perfil) <= 24
                or not np.isfinite(perfil).all() or np.any(perfil[:, 1] <= 0)
                or perfil[0, 0] != 0 or np.any(np.diff(perfil[:, 0]) <= 0)
                or not .001 <= espesor <= .2 or not .1 <= perfil[-1, 0] <= 15
                or np.abs(perfil).max() > 15):
            raise ValueError("Usa entre 4 y 24 secciones ordenadas [posición, semiancho, altura], con espesor positivo.")
        largo = perfil[-1, 0]
        intervalos = [0., largo]
        if "inicio_puas" in parametros:
            inicio = float(parametros["inicio_puas"]) / escala
            if not 0 < inicio < largo:
                raise ValueError("Las púas deben empezar antes del extremo del tenedor.")
            intervalos.append(inicio)
        else:
            inicio = None
        z = np.unique(np.r_[perfil[:, 0], np.linspace(0, largo, 31), intervalos])
        # Una estación de la rejilla puede coincidir con un control salvo por redondeo.
        conservar = np.r_[True, np.diff(z) > 1e-12]
        estaciones_unificadas = (z[~conservar] * escala).round(6).tolist()
        z = z[conservar]
        ancho, alto = PchipInterpolator(perfil[:, 0], perfil[:, 1:])(z).T
        nx = 15 if inicio is not None else 9
        s = np.linspace(-1., 1., nx)
        x = ancho[:, None] * s
        y = np.broadcast_to(alto[:, None], x.shape).copy()
        if inicio is not None:
            grupos = np.arange(nx) // 4
            centros = s[1 + 4 * grupos]
            progresion = np.clip((z - inicio) / (largo - inicio), 0., 1.)
            x -= (s - centros) * ancho[:, None] * .45 * progresion[:, None] ** 3
        else:
            entrada, fondo, salida = np.asarray(parametros["cazo"], float) / escala
            if not 0 < entrada < salida <= largo or not 0 < fondo <= .2:
                raise ValueError("El cazo lleva posición inicial, profundidad y posición final, en milímetros.")
            reloj = np.clip((z - entrada) / (salida - entrada), 0., 1.)
            hueco = fondo * np.sin(np.pi * reloj) ** 1.2
            y -= hueco[:, None] * (1 - s ** 2)

        z_ajustado = np.broadcast_to(z[:, None], x.shape)
        arriba = np.stack((x, y, z_ajustado), axis=-1).reshape(-1, 3)
        abajo = arriba - [0, espesor, 0]
        vertices = np.vstack((arriba, abajo))
        n = len(arriba)
        indice = np.arange(n).reshape(len(z), nx)
        quads = []
        for i, pos in enumerate(z[:-1]):
            for j in range(nx - 1):
                if inicio is not None and pos >= inicio - 1e-12 and j % 4 >= 2:
                    continue
                a, b, c, d = (indice[i, j], indice[i, j + 1], indice[i + 1, j + 1], indice[i + 1, j])
                quads.append((a, d, c, b))
        aristas = Counter((a, b) for q in quads for a, b in zip(q, q[1:] + q[:1]))
        borde = {a: b for a, b in aristas if (b, a) not in aristas}
        primero = min(borde)
        camino = [primero]
        for _ in borde:
            camino.append(borde[camino[-1]])
        if camino[-1] != primero or len(set(camino[:-1])) != len(borde):
            raise ValueError("El borde del cubierto debe formar un solo contorno cerrado.")

        caras = (quads + [tuple(a + n for a in q[::-1]) for q in quads]
                 + [(b, a, a + n, b + n) for a, b in borde.items()])
        triangulos = [(a, b, c) for p, q, r, s in caras for a, b, c in ((p, q, r), (p, r, s))]
        conteo = Counter((a, b) for a, b, c in triangulos for a, b in ((a, b), (b, c), (c, a)))
        if any(n != 1 or (b, a) not in conteo for (a, b), n in conteo.items()):
            raise ValueError("La malla del cubierto debe quedar cerrada y orientada.")
        ids = np.asarray(triangulos)
        self.vertices = vertices[np.unique(ids)]
        self.triangulos = vertices[ids]
        self.puntos = vertices
        caras_por_arista = defaultdict(list)
        for i, (a, b, c) in enumerate(triangulos):
            for p, q in ((a, b), (b, c), (c, a)):
                caras_por_arista[tuple(sorted((p, q)))].append(i)
        self.aristas = np.array(sorted(caras_por_arista))
        self.pares = np.array([caras_por_arista[tuple(e)] for e in self.aristas])
        a, b, c = self.triangulos.transpose(1, 0, 2)
        self.normales = np.cross(b - a, c - a)
        self.medidas = dict(largo_mm=float(largo * escala), ancho_mm=float(np.ptp(self.vertices[:, 0]) * escala),
                            espesor_mm=float(espesor * escala), puas=4 if inicio is not None else 0,
                            triangulos=len(ids), malla_cerrada=True,
                            estaciones_unificadas_mm=estaciones_unificadas)

    def dibujar(self, giro, altura, taller, pincel, prefacio=False):
        vista = v.Vista(self.vertices, giro, altura)
        rayos = mallas.Rayos(self.triangulos, vista.ojo)
        caras = mallas.CarasProyectadas(self.triangulos, vista)
        guias, detalle = [], {}
        frente = np.einsum("ij,ij->i", self.normales, vista.ojo - self.triangulos[:, 0]) > 1e-12
        limite = frente[self.pares[:, 0]] != frente[self.pares[:, 1]]
        for i, camino in enumerate(cadenas(self.aristas[limite])):
            nombre = f"silueta_{i}"
            contorno = self.puntos[camino]
            puntos = finamente(contorno, vista)
            libres = rayos.libres(puntos)
            referencia = caras.libres(puntos)
            detalle[nombre] = dict(muestras=len(puntos), a_la_vista=int(libres.sum()),
                                   desacuerdos=int(np.count_nonzero(libres != referencia)))
            guias.extend(v.fragmentos(puntos, libres, vista, "silueta", cerrada=camino[0] == camino[-1], nombre=nombre))
        # El planeador de cilindro conoce la categoría de siluetas curvas.
        pieza = v.td.Pieza(self.nombre, "cilindro", 1, 1, 1)
        plan, lado = pincel.planear_escena(taller, [(pieza, guias)], self.semilla)
        dibujo, cuenta = taller.dibujar(plan, lado, self.semilla + 5000)
        pincel.ajustar_dibujo(dibujo, plan, lado)
        origen = [t.linea for t in plan]
        imagen, cortados = v.pintar(dibujo, origen)
        forma = v.td.medir_forma(dibujo, guias, lado)
        datos = dict(**cuenta, **forma, guias=detalle, pixeles_recortados_3x=cortados,
                     muestras=sum(d["muestras"] for d in detalle.values()),
                     desacuerdos=sum(d["desacuerdos"] for d in detalle.values()))
        total = v.td._tiempo_total(dibujo)
        previa = [v.pintar(dibujo, origen, total * i / 30)[0] for i in range(1, 31)] if prefacio else []
        return imagen, datos, previa, (vista.proyectar(self.vertices), lado, None), dict(trazos=dibujo)
