"""Piezas rígidas del catálogo, con guías ancladas a sus superficies."""
from collections import defaultdict

import numpy as np
from PIL import ImageChops

from cubiertos import cadenas
from profundidad import Auditoria, CajaVisible, Guia, MallaVisible, guias_solido, pintar, vertices_caja
import vuelta as v


def giro_y(angulo):
    return v.td.e3._rot(angulo, 0, 0)


def medidas_mm(p, nombres, escala):
    valores = np.asarray([p[n] for n in nombres.split()], dtype=float) / escala
    if not np.isfinite(valores).all() or np.any((valores <= 0) | (valores > 20)):
        raise ValueError("Las medidas en milímetros deben ser positivas y acordes con la escala del director.")
    return valores


class Caja:
    def __init__(self, nombre, centro, tam, giro=0):
        base = np.asarray(centro, dtype=float) - [0, tam[1] / 2, 0]
        self.pieza = v.td.Pieza(nombre, "caja", *tam, giro=giro, base=base)
        self.vertices = vertices_caja(self.pieza)

    def solido(self, vista):
        return CajaVisible(self.pieza, vista)

    def guias(self, vista):
        return guias_solido(self.pieza, vista)


def anillo(radio, altura, lados=48):
    theta = np.arange(lados) * (2 * np.pi / lados)
    return np.column_stack((radio * np.cos(theta), np.full(lados, altura), radio * np.sin(theta)))


class Superficie:
    """Malla cerrada entre anillos. Un anillo reducido a un punto cierra un extremo."""
    def __init__(self, nombre, anillos, detalles=(), ciclo=False):
        self.pieza = v.td.Pieza(nombre, "cilindro", 1., 1., 1.)
        self.detalles = detalles
        self.vertices = np.concatenate(anillos)
        indices = np.arange(len(self.vertices)).reshape(len(anillos), -1)
        for i, a in enumerate(anillos):
            if np.all(a == a[0]):
                indices[i] = indices[i, 0]
        bandas = zip(indices, np.roll(indices, -1, axis=0), strict=True) if ciclo else zip(indices[:-1], indices[1:], strict=True)
        caras = []
        for a, b in bandas:
            for i, j, k, l in zip(a, np.roll(a, -1), np.roll(b, -1), b, strict=True):
                if i != j:
                    caras.append((i, j, k))
                if k != l:
                    caras.append((i, k, l))
        self.triangulos = self.vertices[np.asarray(caras)]
        por_arista = defaultdict(list)
        for cara, (a, b, c) in enumerate(caras):
            for i, j in ((a, b), (b, c), (c, a)):
                por_arista[tuple(sorted((i, j)))].append(cara)
        if any(len(red) != 2 for red in por_arista.values()):
            raise ValueError(f"La malla de {nombre} debe quedar cerrada.")
        self.aristas = np.array(list(por_arista))
        self.adyacentes = np.array(list(por_arista.values()))
        a, b, c = self.triangulos.transpose(1, 0, 2)
        self.normales = np.cross(b - a, c - a)

    def solido(self, vista):
        return MallaVisible(self.triangulos, vista)

    def guias(self, vista):
        lado = np.einsum("ij,ij->i", self.normales, vista.ojo - self.triangulos[:, 0]) > 1e-12
        aristas = self.aristas[lado[self.adyacentes[:, 0]] != lado[self.adyacentes[:, 1]]]
        for i, camino in enumerate(cadenas(aristas)):
            yield Guia(self.vertices[camino], "silueta", f"silueta_{i}", camino[0] == camino[-1])
        yield from self.detalles


def curva(puntos, nombre, cerrada=True, sub="elipse"):
    puntos = np.asarray(puntos, dtype=float)
    if cerrada:
        puntos = np.vstack((puntos, puntos[0]))
    return Guia(puntos, sub, nombre, cerrada)


def construir_puerta(p, escala):
    ancho, alto, grosor, jamba, fondo, holgura, piso, altura_pomo, entrada, radio = medidas_mm(
        p, "ancho_hoja alto_hoja grosor_hoja ancho_marco fondo_marco holgura holgura_piso "
           "altura_pomo entrada_pomo radio_pomo", escala)
    apertura = float(p["apertura_grados"])
    if (not 0 <= apertura <= 90 or grosor > fondo or not radio < entrada < ancho - radio
            or not piso + radio < altura_pomo < piso + alto - radio):
        raise ValueError("Revisa la apertura de 0° a 90°, el grosor de la hoja y la ubicación del pomo.")
    semivano = ancho / 2 + holgura
    dintel = piso + alto + holgura
    eje = np.array([-ancho / 2, 0., grosor / 2])
    giro = giro_y(-apertura)

    def fijado(puntos):
        return np.asarray(puntos) @ giro.T + eje

    piezas = [
        Caja("jamba_bisagra", [-semivano-jamba/2, dintel/2, 0], [jamba, dintel, fondo]),
        Caja("jamba_cierre", [semivano+jamba/2, dintel/2, 0], [jamba, dintel, fondo]),
        Caja("dintel", [0, dintel+jamba/2, 0], [2*(semivano+jamba), jamba, fondo]),
        Caja("hoja", fijado([ancho/2, piso+alto/2, -grosor/2]), [ancho, alto, grosor], -apertura),
    ]
    perfil = [(0, -.05), (.93, -.05), (.93, .16), (.42, .16), (.42, .65),
              (.82, .78), (1, 1.13), (.84, 1.55), (.46, 1.76), (0, 1.82)]
    for signo, cara in ((1, "frente"), (-1, "dorso")):
        base = 0 if signo == 1 else -grosor
        anillos = []
        for r, h in perfil:
            a = anillo(r*radio, h*radio, 24)
            anillos.append(fijado(np.column_stack((a[:, 0] + ancho - entrada, a[:, 2] + altura_pomo,
                                                   base + signo*a[:, 1]))))
        piezas.append(Superficie("pomo_" + cara, anillos))

    extremos = piezas[3].vertices
    if (extremos[:, 0].min() <= -semivano or extremos[:, 0].max() >= semivano
            or extremos[:, 1].max() >= dintel or extremos[:, 1].min() <= 0):
        raise ValueError("La hoja rebasa su holgura con el marco en el ángulo elegido.")
    return piezas, dict(apertura_grados=apertura, eje_mm=(eje*escala).tolist(),
                        vano_mm=[2*semivano*escala, dintel*escala],
                        holgura_minima_lados_mm=float((semivano - np.abs(extremos[:, 0]).max()) * escala))


class Ensamble:
    def __init__(self, nombre, parametros, escala, semilla):
        self.semilla = semilla
        self.estilo_limpio = None
        if nombre == "puerta":
            self.piezas, self.medidas = construir_puerta(parametros, escala)
        elif nombre in ("pasta_dientes", "lavabo"):
            from ensambles_bano import construir
            self.piezas, self.medidas = construir(nombre, parametros, escala)
        elif nombre in ("fregadero", "estufa", "refrigerador"):
            from ensambles_cocina import construir, estilo
            self.piezas, self.medidas = construir(nombre, parametros, escala)
            self.estilo_limpio = estilo
        else:
            from ensambles_cotidianos import construir
            self.piezas, self.medidas = construir(nombre, parametros, escala)
        self.vertices = np.vstack([p.vertices for p in self.piezas])

    def dibujar(self, giro, altura, taller, pincel, prefacio=False):
        vista = v.Vista(self.vertices, giro, altura)
        solidos = {p.pieza.nombre: p.solido(vista) for p in self.piezas}
        auditoria = Auditoria(vista, solidos)
        grupos, visibles, omisiones, colores = [], {}, {}, {}
        for p in self.piezas:
            nombre = p.pieza.nombre
            omitir_guia = (nombre,) if isinstance(p, Caja) else ()
            guias, detalle = auditoria.recortar(p.pieza, p.guias(vista), omitir_guia)
            grupos.append((p.pieza, guias))
            omisiones[nombre] = (nombre,)
            visibles[nombre] = {n: d["visibles"] for n, d in detalle.items() if not n.startswith("silueta_")}
            for d in getattr(p, "detalles", ()):
                colores[d.nombre] = (1.55, (59, 59, 62))

        plan, lado = pincel.planear_escena(taller, grupos, self.semilla)
        dibujo, cuenta = taller.dibujar(plan, lado, self.semilla + 5000)
        pincel.ajustar_dibujo(dibujo, plan, lado)
        if self.estilo_limpio:
            from profundidad import profundidad_de_guia
            from trazo_linea_limpia import pintar_tinta
            imagen, trazos = pintar_tinta(grupos, plan, dibujo, auditoria, omisiones, self.estilo_limpio,
                                          v.LADO, v.LADO, profundidad_de_guia)
            tinta = defaultdict(int)
            for nombre, *_ in trazos:
                tinta[nombre] += 1
        else:
            imagen, tinta = pintar(dibujo, plan, auditoria, omisiones, colores)
        forma = v.td.medir_forma(dibujo, [l for _, guias in grupos for l in guias], lado)
        previa = []
        if prefacio and not self.estilo_limpio:
            aud_intro = Auditoria(vista, solidos)
            total = v.td._tiempo_total(dibujo)
            previa = [pintar(dibujo, plan, aud_intro, omisiones, colores, total*(i/30))[0] for i in range(1, 31)]
            if ImageChops.difference(previa[-1], imagen).getbbox() is not None:
                raise AssertionError("La entrada trazo a trazo debe terminar en el primer dibujo de la vuelta.")
        datos = dict(**cuenta, **forma, muestras=auditoria.muestras, desacuerdos=auditoria.desacuerdos,
                     visibles=visibles, tinta=tinta, tapados=auditoria.tapados)
        firma_visible = np.array([tinta.get(p.pieza.nombre, 0) for p in self.piezas])
        return imagen, datos, previa, (vista.proyectar(self.vertices), lado, firma_visible), dict(trazos=dibujo)
