"""Construcción del baño y comprobación de apoyos, en las unidades del lavabo."""
import json
import numpy as np

from cepillo_catalogo import CepilloCatalogo
from ensambles import Caja, Superficie, anillo, curva, giro_y
from ensambles_bano import pasta_dientes
from profundidad import MallaVisible, TRIANGULOS, Guia
from cubiertos import cadenas
from modelo_limpio import construir as lavabo_detallado


def cargar(catalogo, nombre):
    return json.loads((catalogo / nombre / "guion.json").read_text(encoding="utf-8"))


def trasladar(pieza, x, z):
    delta = [x, 0., z]
    pieza.vertices += delta
    pieza.triangulos += delta
    pieza.detalles = [Guia(d.puntos + delta, d.sub, d.nombre, d.cerrada) for d in pieza.detalles]
    return pieza


class Cepillo:
    def __init__(self, guion, escala, xz, grados, tipo):
        base = CepilloCatalogo(guion["parametros"], guion["semilla"])
        modelo = base.modelo
        self.pieza = tipo("cepillo", "cilindro", 1., 1., 1.)
        rotacion = giro_y(grados)
        cambio = np.diag([1., -1., 1.]) @ rotacion.T * (10 / escala)
        xyz = modelo.vertices @ cambio
        delta = np.array([xz[0] / escala, -xyz[:, 1].min(), xz[1] / escala])
        self.vertices = xyz + delta
        self.cerdas = base.pose.cerdas @ cambio + delta
        self.triangulos = self.vertices[modelo.caras[:, ::-1]]
        a, b, c = self.triangulos.transpose(1, 0, 2)
        self.normales = np.cross(b - a, c - a)
        self.aristas, self.adyacentes = modelo.aristas, modelo.pares

    def solido(self, vista):
        return MallaVisible(self.triangulos, vista)

    def guias(self, vista):
        for i, cerda in enumerate(self.cerdas):
            yield Guia(cerda, "elipse", f"cerda_{i}")
        yield from siluetas(self, vista)


def siluetas(pieza, vista):
    frente = np.einsum("ij,ij->i", pieza.normales, vista.ojo - pieza.triangulos[:, 0]) > 1e-12
    aristas = pieza.aristas[np.diff(frente[pieza.adyacentes], axis=1).ravel()]
    for i, indices in enumerate(cadenas(aristas)):
        yield Guia(pieza.vertices[indices], "silueta", f"silueta_{i}", indices[0] == indices[-1])


class Bano:
    def __init__(self, plano, catalogo):
        self.plano = plano
        lavabo_guion = cargar(catalogo, "lavabo")
        self.semilla = lavabo_guion["semilla"]
        self.escala = escala = lavabo_guion["mm_por_unidad"]
        self.medidas_lavabo = lavabo_guion["parametros"]
        self.lavabo, _ = lavabo_detallado(lavabo_guion)

        def caja(nombre, xyz, tam):
            return Caja(nombre, np.array(xyz) / escala, np.array(tam) / escala)

        y_piso, z_pared = plano["piso_y"], plano["pared_z"]
        self.piso, self.pared = y_piso / escala, z_pared / escala
        self.mueble = [
            caja("costado_izq", [-280, -398, 7], [18, 744, 506]),
            caja("costado_der", [280, -398, 7], [18, 744, 506]),
            caja("trasera", [0, -398, 251], [542, 744, 18]),
            caja("travesano", [0, -52, -237], [542, 52, 18]),
            caja("travesano_bajo", [0, -747, -237], [542, 46, 18]),
            caja("pie_mueble", [0, (y_piso - 770) / 2, 24], [578, -770 - y_piso, 446]),
            caja("puerta_izq", [-134, -420, -254], [262, 648, 16]),
            caja("puerta_der", [134, -420, -254], [262, 648, 16]),
            caja("tirador_izq", [-45, -182, -266], [70, 12, 8]),
            caja("tirador_der", [45, -182, -266], [70, 12, 8]),
        ]
        self.espejo = [
            caja("marco_espejo", [0, 589, z_pared - 8], [472, 466, 16]),
            caja("espejo", [0, 589, z_pared - 18], [452, 446, 4]),
        ]

        vaso_guion = cargar(catalogo, "vaso")
        perfil, = vaso_guion["parametros"]["piezas"]
        aros = [anillo(r / escala, y / escala, 40) for r, y in perfil["perfil"]]
        vaso = Superficie("vaso", aros, [curva(aros[i], k) for k, i in perfil["anillos"].items()
                                        if k != "base"])
        self.vaso = trasladar(vaso, *(np.asarray(plano["vaso_xz"]) / escala))
        tubo_guion = cargar(catalogo, "pasta_dientes")
        tubo, _ = pasta_dientes(tubo_guion["parametros"], escala)
        self.pasta = [trasladar(p, *(np.asarray(plano["pasta_xz"]) / escala)) for p in tubo]
        self.cepillo = Cepillo(cargar(catalogo, "cepillo"), escala, plano["cepillo_xz"],
                              plano["cepillo_giro"], type(self.lavabo[0].pieza))
        self.piezas = [*self.lavabo, *self.mueble, *self.espejo, self.vaso, *self.pasta, self.cepillo]
        self.contactos = self.comprobar_contactos()

    def comprobar_contactos(self):
        p = self.medidas_lavabo
        geometria = {"vaso": self.vaso.vertices, "pasta": np.vstack([x.vertices for x in self.pasta]),
                     "cepillo": np.vstack((self.cepillo.vertices, self.cepillo.cerdas.reshape(-1, 3)))}
        contactos, ocupacion = {}, {}
        for nombre, vertices in geometria.items():
            xyz = vertices * self.escala
            y = float(xyz[:, 1].min())
            apoyo = xyz[np.abs(xyz[:, 1] - y) < 1e-7][:, [0, 2]]
            ocupacion[nombre] = np.stack((xyz[:, [0, 2]].min(0), xyz[:, [0, 2]].max(0)))
            norma_taza = np.linalg.norm(apoyo / [p["ancho_taza"]/2, p["fondo_taza"]/2], axis=1)
            # También se comprueba el rectángulo de la huella, entre los puntos de apoyo.
            cercano = np.maximum(np.maximum(apoyo.min(0), -apoyo.max(0)), 0.)
            norma_rect = np.linalg.norm(cercano / [p["ancho_taza"]/2, p["fondo_taza"]/2])
            borde = float(np.min([p["ancho_cubierta"]/2, p["fondo_cubierta"]/2] - np.abs(apoyo)))
            contactos[nombre] = dict(error_apoyo_mm=abs(y), penetracion_mm=max(0., -y),
                                     margen_borde_mm=borde, margen_taza_normalizado=float(min(norma_taza.min(), norma_rect) - 1),
                                     huella_mm=apoyo.tolist())

        def margen_entre(a, b):
            return float(np.maximum(np.maximum(b[0] - a[1], a[0] - b[1]), 0.).max())

        nombres = list(ocupacion)
        holguras = {f"{a}/{b}": margen_entre(ocupacion[a], ocupacion[b])
                    for i, a in enumerate(nombres) for b in nombres[i + 1:]}
        grifo = np.concatenate([self.lavabo[i].vertices[:, [0, 2]] for i in (2, 3)]) * self.escala
        for n in nombres:
            holguras[f"{n}/grifo"] = margen_entre(ocupacion[n], [grifo.min(0), grifo.max(0)])
            holguras[f"{n}/pared"] = self.plano["pared_z"] - float(ocupacion[n][1, 1])
        mueble = {pieza.pieza.nombre: pieza.vertices * self.escala for pieza in self.mueble}
        apoyos = {k: abs(float(mueble[k][:, 1].max()) + p["grosor_cubierta"])
                  for k in ("costado_izq", "costado_der", "travesano", "trasera")}
        apoyos["pie/piso"] = abs(float(mueble["pie_mueble"][:, 1].min()) - self.plano["piso_y"])
        taza = self.lavabo[1].vertices * self.escala
        holguras["taza/lados"] = 271 - float(np.abs(taza[:, 0]).max())
        holguras["taza/frente"] = float(taza[:, 2].min()) + 228
        holguras["taza/trasera"] = 242 - float(taza[:, 2].max())
        vertices = np.vstack([pieza.vertices for pieza in self.piezas]) * self.escala
        holguras["escena/pared"] = self.plano["pared_z"] - float(vertices[:, 2].max())
        holguras["escena/piso"] = float(vertices[:, 1].min()) - self.plano["piso_y"]
        pasa = (max(apoyos.values()) < 1e-7 and min(holguras.values()) >= -1e-7
                and min(v for k, v in holguras.items() if not k.startswith("escena/")) > 0
                and all(c["error_apoyo_mm"] < 1e-7 and c["margen_borde_mm"] > 0
                        and c["margen_taza_normalizado"] > 0 for c in contactos.values()))
        if not pasa:
            raise ValueError((contactos, holguras, apoyos))
        return dict(objetos=contactos, holguras_mm=holguras, apoyo_mueble_mm=apoyos)


def triangulos(pieza):
    if isinstance(pieza, Caja):
        return pieza.vertices[np.asarray(TRIANGULOS)]
    return pieza.triangulos
