"""Arma los objetos del catálogo y comprueba los contactos de la cocina."""
from collections import defaultdict
import importlib.util
import json
import sys

import numpy as np

from cubiertos import Cubierto, cadenas
from ensambles import Caja, Superficie, anillo, curva, giro_y
from ensambles_cocina import construir
from profundidad import Guia, MallaVisible, TRIANGULOS
from taza.generar import Taza, td

EPS = .01


def caja(nombre, centro, tam, escala, giro=0):
    return Caja(nombre, np.asarray(centro) / escala, np.asarray(tam) / escala, giro)


def triangulos(pieza):
    return pieza.vertices[TRIANGULOS] if isinstance(pieza, Caja) else pieza.triangulos


def limites(piezas, escala):
    xyz = np.vstack([pieza.vertices for pieza in piezas]) * escala
    return np.array([xyz.min(0), xyz.max(0)])


def distancia_cajas(a, b):
    return float(np.linalg.norm(np.maximum(np.maximum(a[0] - b[1], b[0] - a[1]), 0)))


def desplazar(pieza, delta, prefijo):
    pieza.pieza.nombre = prefijo + pieza.pieza.nombre
    if isinstance(pieza, Caja):
        pieza.pieza.base += delta
    else:
        pieza.triangulos += delta
        pieza.detalles = [Guia(d.puntos + delta, d.sub, d.nombre, d.cerrada) for d in pieza.detalles]
    pieza.vertices += delta
    return pieza


class Malla:
    def __init__(self, nombre, vertices, triangulos, guias):
        self.pieza = td.Pieza(nombre, "cilindro", 1, 1, 1)
        self.vertices, self.triangulos = vertices, triangulos
        self.guias = guias

    def solido(self, vista):
        return MallaVisible(self.triangulos, vista)


class Cocina:
    def __init__(self, plano, catalogo):
        self.plano, self.catalogo = plano, catalogo
        self.escala = 350
        self.piezas, self.paleta, self.grupos = [], [], {}
        tablero = self.mueble_con_tarja()
        for nombre, paleta in (("estufa", self.color_estufa), ("refrigerador", self.color_frigo)):
            p = self.cargar(nombre)["parametros"]
            piezas, _ = construir(nombre, p, self.escala)
            x, z = plano[nombre + "_xz"]
            delta = np.array([x, 0, z]) / self.escala
            colores = [paleta(a.pieza.nombre) for a in piezas]
            self.agregar(nombre, [desplazar(a, delta, nombre + "_") for a in piezas], colores, "piso")
        self.ficus()

        mesa = self.cajas_del_catalogo("mesa", "mesa", plano["mesa_xz"], 0)
        self.agregar("mesa", mesa, [(197, 145, 97), *[(159, 109, 71)]*4], "piso")
        y_mesa = float(limites([mesa[0]], self.escala)[1, 1])
        for i, lugar in enumerate(plano["sillas"], 1):
            nombre = f"silla_{i}"
            sillas = self.cajas_del_catalogo("silla_barrotes", nombre, lugar["xz"], lugar["giro"])
            self.agregar(nombre, sillas, [(191, 140, 93)]*len(sillas), "piso")

        for i, servicio in enumerate(plano["servicios"], 1):
            plato = self.plato(f"plato_{i}", servicio["plato"], y_mesa)
            self.agregar(f"plato_{i}", [plato], [(241, 232, 214)], "mesa")
            modelo = "taza_te" if i == 1 else "taza_jarro"
            taza = self.taza(modelo, f"taza_{i}", servicio["taza"], y_mesa, servicio["giro_taza"])
            color = (194, 111, 79) if i == 1 else (117, 162, 153)
            self.agregar(f"taza_{i}", taza, [color, color], "mesa")
            for cubierto in ("cuchara", "tenedor"):
                nombre = f"{cubierto}_{i}"
                pieza = self.cubierto(cubierto, nombre, servicio[cubierto], y_mesa, (i-1)*180)
                self.agregar(nombre, [pieza], [(174, 183, 180)], "mesa")
        self.contactos = self.comprobar(tablero, mesa[0])

    def cargar(self, nombre):
        return json.loads((self.catalogo / nombre / "guion.json").read_text(encoding="utf-8"))

    def agregar(self, grupo, piezas, colores, soporte):
        if grupo in self.grupos or len(piezas) != len(colores):
            raise ValueError(grupo)
        self.piezas.extend(piezas)
        self.paleta.extend(colores)
        self.grupos[grupo] = (piezas, soporte)

    def mueble_con_tarja(self):
        x, z = self.plano["mueble_xz"]
        y = self.plano["cubierta_y"]
        p = self.cargar("fregadero")["parametros"]
        nombre = "mueble"
        piezas, datos = construir("fregadero", p, self.escala)
        self.tam_hueco = np.asarray(datos["caja_empotrada_mm"])
        self.centro_hueco = np.array([x, z + datos["boca_z_mm"]])
        ancho, fondo = 1400, 650
        izq, der = self.centro_hueco[0] + self.tam_hueco[0] / 2 * np.array([-1, 1])
        frente, dorso = self.centro_hueco[1] + self.tam_hueco[1] / 2 * np.array([-1, 1])
        tapas = []
        for lado, x0, x1, z0, z1 in (
            ("izq", x-ancho/2, izq, z-fondo/2, z+fondo/2),
            ("der", der, x+ancho/2, z-fondo/2, z+fondo/2),
            ("frente", izq, der, z-fondo/2, frente),
            ("fondo", izq, der, dorso, z+fondo/2),
        ):
            tapas.append(caja("encimera_"+lado, [(x0+x1)/2, y-15, (z0+z1)/2],
                              [x1-x0, 30, z1-z0], self.escala))
        cuerpo = [caja("mueble_zoclo", [x, 52, z+20], [ancho-70, 104, fondo-85], self.escala)]
        for sufijo, xc in (("izq", x-ancho/2+14), ("der", x+ancho/2-14)):
            cuerpo.append(caja(nombre+"_costado_"+sufijo, [xc, (104+y-30)/2, z], [28, y-134, 606], self.escala))
        cuerpo.append(caja("mueble_trasera", [x, (104+y-30)/2, z+310], [ancho-56, y-134, 14], self.escala))
        for i, dx in enumerate((-ancho*.331/2, ancho*.331/2)):
            cuerpo.append(caja(f"mueble_montante_{i}", [x+dx, (104+y-30)/2, z-290],
                               [38, y-134, 18], self.escala))
        for i, pos in enumerate((-.331, 0, .331)):
            xc = x + ancho * pos
            cuerpo.append(caja(f"mueble_frente_{i}", [xc, 486, z-309], [451, 748, 20], self.escala))
            cuerpo.append(caja(f"mueble_tirador_{i}", [xc, 771, z-330], [128, 14, 23], self.escala))
        verdes = [(83, 113, 103), *[(127, 151, 135)]*5]
        verdes += [(145, 169, 151), (188, 149, 91)]*3
        self.cuerpo_mueble = cuerpo
        self.agregar("mueble", cuerpo + tapas, verdes + [(232, 219, 196)]*4, "piso")
        delta = np.array([x, y, z])/self.escala
        tarja = [desplazar(pieza, delta, "fregadero_") for pieza in piezas]
        self.agregar("fregadero", tarja, [(165, 188, 184), *[(151, 176, 172)]*3], "encimera")
        return tapas

    def cajas_del_catalogo(self, id, grupo, xz, giro):
        rot = giro_y(giro)
        base = np.array([xz[0], 0, xz[1]])
        piezas = self.cargar(id)["parametros"]["piezas"]
        return [caja(grupo+"_"+p["nombre"], (np.asarray(p["en"]) + [0, p["tam"][1]/2, 0]) @ rot.T + base,
                     p["tam"], self.escala, giro) for p in piezas]

    def plato(self, nombre, xz, y):
        p, = self.cargar("plato")["parametros"]["piezas"]
        aros = [(anillo(r, h, 40) + [xz[0], y, xz[1]]) / self.escala for r, h in p["perfil"]]
        detalles = [curva(aros[i], k) for k, i in p["anillos"].items() if k != "base"]
        return Superficie(nombre, aros, detalles)

    def taza(self, id, nombre, xz, y, giro):
        modelo = Taza.desde_guion(self.cargar(id))
        rot = giro_y(giro)
        delta = np.array([xz[0], y, xz[1]])

        def en_escena(xyz):
            return (xyz @ rot.T + delta) / self.escala

        def guias_en_escena(vista, n, modelo):
            ojo = (vista.ojo * self.escala - delta) @ rot
            return [Guia(en_escena(p), sub, etiqueta, cerrada) for etiqueta, p, sub, cerrada in modelo.guias(ojo)[n]]

        return [Malla(nombre+"_"+sufijo, en_escena(m.vertices), en_escena(m.triangulos),
                      lambda vista, i=i: guias_en_escena(vista, i, modelo))
                for i, (sufijo, m) in enumerate(zip(("cuerpo", "asa"), modelo.mallas(), strict=True))]

    def cubierto(self, id, nombre, xz, y, giro):
        guion = self.cargar(id)
        unidad = guion["mm_por_unidad"]
        cubierto = Cubierto(id, guion["parametros"], unidad, guion["semilla"])
        rot = giro_y(giro)
        xyz = cubierto.vertices * unidad
        delta = np.array([xz[0], y-xyz[:, 1].min(), xz[1]]) - [0, 0, 95] @ rot.T

        def transformar(p):
            return (p * unidad @ rot.T + delta) / self.escala

        puntos = transformar(cubierto.puntos)
        tr = transformar(cubierto.triangulos)
        a, b, c = tr.transpose(1, 0, 2)
        normales = np.cross(b-a, c-a)

        def guias(vista):
            frente = np.einsum("ij,ij->i", normales, vista.ojo - a) > 1e-12
            pares = cubierto.pares
            borde = cubierto.aristas[frente[pares[:, 0]] != frente[pares[:, 1]]]
            for i, camino in enumerate(cadenas(borde)):
                yield Guia(puntos[camino], "silueta", f"silueta_{i}", camino[0] == camino[-1])

        return Malla(nombre, transformar(cubierto.vertices), tr, guias)

    def ficus(self):
        ruta = self.catalogo.parent / "escalon_3_organico/planta_linea_limpia/modelo.py"
        spec = importlib.util.spec_from_file_location("modelo_ficus", ruta)
        raiz = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = raiz
        spec.loader.exec_module(raiz)
        tubos, hojas, _, (maceta, _), (tierra, _), aros = raiz.construir()
        x, z = self.plano["ficus_xz"]
        giro = giro_y(18)

        def mundo(p):
            return (1.14 * np.asarray(p) @ giro.T + [x, 0, z]) / self.escala

        def parte(nombre, tr, marcas):
            xyz = mundo(tr)
            guias = [Guia(mundo(m.puntos), "elipse", m.nombre, m.cerrado) for m in marcas]
            return Malla("ficus_"+nombre, xyz.reshape(-1, 3), xyz, lambda _: guias)

        arbol = [parte("maceta", maceta, aros), parte("tierra", tierra, ())]
        colores = [(182, 121, 91), (125, 97, 66)]
        for tubo in tubos:
            tr, _ = tubo.malla()
            xyz = mundo(tr)
            puntos = mundo(tubo.eje(np.linspace(0, 1, 21)))
            marca = Guia(puntos, "elipse", tubo.nombre)
            arbol.append(Malla("ficus_"+tubo.nombre, xyz.reshape(-1, 3), xyz, lambda _, m=marca: (m,)))
            colores.append((116, 133, 73))
        for i, hoja in enumerate(hojas):
            u, v = np.meshgrid(np.linspace(0, 1, 13), np.linspace(-1, 1, 5), indexing="ij")
            tr, _ = raiz.cuadricula(hoja.superficie(u, v), hoja.normales(u, v))
            # Las nervaduras laterales se reservan para el plano de detalle de T38.
            arbol.append(parte(f"hoja_{i}", tr, list(hoja.trazos())[:2]))
            colores.append(((119, 151, 100), (135, 163, 109), (99, 134, 86))[i % 3])
        self.agregar("ficus", arbol, colores, "piso")

    def comprobar(self, tapas, tablero):
        cajas = {g: limites(p, self.escala) for g, (p, _) in self.grupos.items()}
        plano = self.plano
        mesa = limites([tablero], self.escala)
        altura = {"piso": plano["piso"]["y"], "mesa": float(mesa[1, 1]), "encimera": plano["cubierta_y"]}
        contactos, sombras, holguras = {}, defaultdict(dict), {}
        for nombre, (piezas, receptor) in self.grupos.items():
            vertices = np.vstack([p.vertices for p in piezas]) * self.escala
            if receptor == "encimera":
                anillos = piezas[0].vertices.reshape(-1, 48, 3) * self.escala
                base, cuerpo = anillos[0], anillos[2:].reshape(-1, 3)
                abajo = cuerpo[cuerpo[:, 1] <= altura[receptor]+EPS]
                holguras["tarja/hueco"] = float(np.min(self.tam_hueco / 2 - abs(abajo[:, [0, 2]]-self.centro_hueco)))
                caja_tarja = np.array([abajo.min(0), abajo.max(0)])
                holguras["tarja/cuerpo_del_mueble"] = min(
                    distancia_cajas(caja_tarja, limites([pieza], self.escala)) for pieza in self.cuerpo_mueble)
                apoyo_exterior = np.any(np.any(abs(base[:, [0, 2]]-self.centro_hueco) > self.tam_hueco / 2, axis=1))
                if not apoyo_exterior:
                    raise ValueError("El canto de la tarja no alcanza la cubierta.")
                caja_apoyo = limites(tapas, self.escala)
                sombra = [base[:, [0, 2]]]
            else:
                base = vertices[abs(vertices[:, 1] - vertices[:, 1].min()) < EPS]
                if receptor == "piso":
                    x, z = plano["piso"]["x"], plano["piso"]["z"]
                    caja_apoyo = np.array([[x[0], 0, z[0]], [x[1], 0, z[1]]])
                    sombra = []
                    for pieza in piezas:
                        m = pieza.vertices * self.escala
                        aplana = m[abs(m[:, 1]-altura[receptor]) < EPS][:, [0, 2]]
                        if len(aplana):
                            sombra.append(aplana)
                    if nombre == "mueble":
                        sombra.append(vertices[:, [0, 2]])
                else:
                    caja_apoyo = mesa
                    sombra = [vertices[:, [0, 2]] if nombre.startswith(("tenedor", "cuchara")) else base[:, [0, 2]]]
                    if nombre.startswith("plato"):
                        sombra.append(vertices[:, [0, 2]])
            huella = base[:, [0, 2]]
            margen = np.minimum(huella-caja_apoyo[0, [0, 2]], caja_apoyo[1, [0, 2]]-huella)
            diferencia = float(np.max(abs(base[:, 1] - altura[receptor])))
            if diferencia > EPS or margen.min() <= 0:
                raise ValueError(f"Apoyo inválido de {nombre}: error {diferencia}, margen {margen.min()}.")
            contactos[nombre] = dict(receptor=receptor, error_mm=diferencia,
                                     margen_borde_mm=float(margen.min()), puntos_de_apoyo=len(base))
            sombras[receptor][nombre] = [(g.min(0), g.max(0)) for g in sombra]
            if receptor == "piso":
                holguras[nombre+"/pared"] = plano["pared_z"] - float(vertices[:, 2].max())

        nombres = list(cajas)
        for i, a in enumerate(nombres):
            for b in nombres[i+1:]:
                if {a, b} == {"mueble", "fregadero"}:
                    continue
                distancia = distancia_cajas(cajas[a], cajas[b])
                if a == "mesa" and self.grupos[b][1] == "mesa":
                    # Se permite el contacto superior. La base del objeto cubre su extremo inferior.
                    continue
                holguras[f"{a}/{b}"] = distancia
        if min(holguras.values()) <= EPS:
            raise ValueError(f"Holguras insuficientes: {[(k, v) for k, v in holguras.items() if v <= EPS]}")
        self.sombras = sombras
        return dict(criterio_mm=EPS, contactos=contactos, holguras_mm=holguras)

    @staticmethod
    def color_estufa(nombre):
        if nombre.startswith(("parrilla", "quemador", "reloj", "perilla", "cubierta_estufa")):
            return (76, 89, 86)
        if nombre == "horno_vidrio":
            return (99, 114, 108)
        if nombre == "horno_tirador":
            return (172, 178, 166)
        return (205, 210, 193)

    @staticmethod
    def color_frigo(nombre):
        if "asa" in nombre:
            return (176, 130, 97)
        if nombre.startswith("puerta_"):
            return (225, 190, 153)
        return (205, 177, 144)
