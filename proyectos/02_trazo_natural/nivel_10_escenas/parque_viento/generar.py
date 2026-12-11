"""Dibuja el parque y verifica el contacto de la acción en CPU."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from math import ceil
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np


AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CALLE = AQUI.parent / "calle_balon"
sys.path[:0] = [str(AQUI), str(AQUI.parent), str(PROYECTO / "escalon_3_organico"),
                str(PROYECTO / "nivel_11_materiales")]
spec = spec_from_file_location("escena_de_calle", CALLE / "generar.py")
calle = module_from_spec(spec)
spec.loader.exec_module(calle)

from calle_balon.renderizar import tira
from cocina_volumen import GuíasDeCuarto
from demostracion import plano_fijo
from formas_linea_limpia import arbol
from geometria_volumen import malla_con_guia
from linea_v2 import codificar
from tela import Tela
from video_linea import ver_video
from viento import GOLPE, Hoja, Rodamiento, medir


ESCALA = calle.ESCALA
CUADRO = (1920, 1080)
FPS = 12
DIBUJOS = 45
BANCA = (1120., 0., 630.)
BOTE = (2490., 0., 900.)
ARBOL = (-1660., 0., 1300.)


def arbol_entintado():
    figura = arbol()
    origen_y = min(s.malla[0][:, :, 1].min() for s in figura.superficies)
    factor = 865.
    delta = np.array(ARBOL) - [0., origen_y * factor, 0.]
    piezas = []
    for i, s in enumerate(figura.superficies):
        triangulos, normales = s.malla
        vertices, mapa = np.unique(np.round(triangulos.reshape(-1, 3), decimals=9), return_inverse=True, axis=0)
        caras = mapa.reshape(-1, 3)
        a, b, c = caras.T
        validas = (a != b) & (a != c) & (b != c)
        caras = caras[validas]
        a, b, c = vertices[caras].transpose(1, 0, 2)
        inversas = np.einsum("ij,ij->i", np.cross(b-a, c-a), normales[validas].mean(1)) < 0
        caras[inversas] = caras[inversas, ::-1]
        pieza = malla_con_guia(f"arbol_{s.familia}_{i}", (vertices * factor + delta) / ESCALA, caras)
        borde = pieza.guias
        detalles = [d for d in figura.detalles if d.pieza == i]
        paso = 2 if s.familia == "follaje" else 1
        marcas = tuple(calle.curva((d.puntos * factor + delta) / ESCALA, f"detalle_{j}", False, "arista")
                       for j, d in enumerate(detalles[::paso]))

        def guias(vista, borde=borde, marcas=marcas):
            yield from borde(vista)
            yield from marcas

        pieza.guias = guias
        piezas.append(pieza)
    return piezas


def entorno():
    limite, x0, x1 = 1120., -4950., 4950.
    suelo = calle.malla("suelo", [calle.tablero(-3900., 3550., 0, -2600., 3600.)])
    juntas = [[[x0, 0, limite], [x1, 0, limite]], [[x0, 0, -840], [x1, 0, -840]]]
    for j, (z0, z1) in enumerate(((-4400, -840), (-840, limite))):
        juntas.extend([[x, 0, z0], [x, 0, z1]] for x in range(-4200 + 480 * j, 4600, 1060))

    rng = np.random.default_rng(5121)
    pasto = []
    for x, z in zip(rng.uniform(-4000, 3900, 27), rng.uniform(1160, 2850, 27), strict=True):
        for ancho in (-34., 13., 36.):
            alto = rng.uniform(22, 65)
            pasto.append([[x, 0., z], [x + ancho * .46, alto * .73, z + 7.], [x + ancho, alto, z + 22.]])
    poros = []
    for x, z in zip(rng.uniform(-2600, 3100, 15), rng.uniform(-2350, 1050, 15), strict=True):
        poros.append([[x, 0., z], [x+20., 0., z-13.], [x+37., 0., z-11.]])
    piso = [GuíasDeCuarto(nombre, [segmento for linea in lineas for segmento in zip(linea[:-1], linea[1:], strict=True)], ESCALA)
            for nombre, lineas in (("juntas", juntas), ("pasto", pasto), ("concreto", poros))]
    return suelo, piso


def construir_escena():
    catalogo = calle.cocina.CATALOGO
    banca = calle.leer(catalogo / "banca_parque/guion.json")
    bote = calle.leer(catalogo / "bote_basura/guion.json")
    metal_y_madera = calle.colocar(calle.construir_bote(banca, ESCALA)[0], *BANCA, "")
    bote = calle.colocar(calle.construir_bote(bote, ESCALA)[0], *BOTE, "")
    madera_y_copa = arbol_entintado()
    suelo, extras = entorno()
    cuerpos = {p.pieza.nombre: calle.limites([p], ESCALA) for p in [*metal_y_madera, *bote]}
    pata = "banca_acero_pata_0_0"
    bajo, alto = cuerpos[pata]
    radio = calle.leer(catalogo / "balon/guion.json")["parametros"]["radio"]
    x = (bajo[0] + alto[0]) / 2
    if not np.all([radio - bajo[1] > 3, alto[1] - radio > 3, (alto[0] - bajo[0]) / 2 > 3]):
        raise ValueError("El punto de impacto queda fuera del rectángulo plano de la pata.")
    balon = Rodamiento(radio, x, -2050., bajo[2])
    arbol_vertices = np.vstack([p.vertices for p in madera_y_copa]) * ESCALA
    hojas = (Hoja("hoja_1", arbol_vertices, -.68, .42, 2.28, 166., 190.),
             Hoja("hoja_2", arbol_vertices, .73, .71, 2.34, 148., 320.))
    caja_arbol = (arbol_vertices.min(0), arbol_vertices.max(0))
    datos = medir(balon, hojas, cuerpos, pata, caja_arbol, (DIBUJOS-1)/FPS)
    datos.update(apoyos_mm={"banca": float(calle.limites(metal_y_madera, ESCALA)[0][1]),
                            "bote": float(calle.limites(bote, ESCALA)[0][1]),
                            "arbol": float(arbol_vertices[:, 1].min())},
                 triangulos_arbol=sum(len(p.triangulos) for p in madera_y_copa), pata=pata)
    return [suelo, *madera_y_copa, *metal_y_madera, *bote], extras, balon, hojas, datos


def hoja_entintada(hoja, t):
    malla = hoja.pose(t)
    nervios = [calle.curva(malla[:, 1] / ESCALA, "nervadura", False, "arista")]
    for i in (5, 9, 13):
        for j in (0, 2):
            nervios.append(calle.curva(malla[[i, i+2], [1, j]] / ESCALA, f"nervio_{i}_{j}", False, "arista"))
    return Tela(hoja.nombre, malla, nervios, ESCALA)


def peso(nombre, linea, tamanio):
    guia = linea.extra["nombre"]
    P = calle.Peso
    if nombre.startswith("cuarto_"):
        grosor = {"cuarto_juntas": 1.07, "cuarto_pasto": .91, "cuarto_concreto": .66, "cuarto_apoyo": 1.72}[nombre]
        return P(grosor, True, .12)
    if nombre.startswith("arbol_"):
        detalle = guia.startswith("detalle")
        grosor = .82 if detalle else 2.27 if "madera" in nombre else 1.58
        return P(grosor, detalle, .23)
    if nombre.startswith("hoja_"):
        detalle = guia.startswith("nerv")
        return P(.63 if detalle else 1.64, detalle, .25)
    if guia.startswith(("veta_", "reflejo_")):
        return P(.91, True, .24)
    return calle.peso(nombre, linea, tamanio)


class Parque:
    def __init__(self):
        self.piezas, self.extras, self.rodamiento, self.hojas, self.medidas = construir_escena()
        self.entintador = calle.Entintador()
        self.balon = calle.Balon(self.rodamiento.radio)
        self.planos = (
            plano_fijo([2200, 1300, -6500], [20, 1160, 550], 53, CUADRO),
            plano_fijo([3020, 1190, -4850], [-390, 710, 430], 51, CUADRO),
        )
        self.datos = []

    def dibujar(self, i):
        t = i/FPS
        toma = int(i >= 22)
        plano = dict(self.planos[toma], semilla=5101)
        estado = self.rodamiento.estado(t)
        self.balon.posar(estado)
        x, _, z = estado["centro_mm"]
        junta = GuíasDeCuarto("apoyo", [[[x-72, 0, z-29], [x+50, 0, z-34]],
                                         [[x-47, 0, z-40], [x+38, 0, z-44]]], ESCALA)
        hojas = [hoja_entintada(h, t) for h in self.hojas]
        imagen, datos = self.entintador.dibujar([*self.piezas, self.balon, *hojas], plano, True,
                                               [*self.extras, junta], escala=ESCALA, pesos=peso)
        if not datos["comparaciones"] or datos["desacuerdos"]:
            raise ValueError(f"El cuadro {i} tiene discrepancias de visibilidad: {datos['desacuerdos']}.")
        if not datos["guias"].get("balon"):
            raise ValueError(f"El cuadro {i} perdió el balón en el encuadre o por oclusión.")
        datos.pop("trazos")
        self.datos.append(dict(dibujo=i, toma=toma, **datos))
        return imagen


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modos = cli.add_mutually_exclusive_group()
    modos.add_argument("--previa", nargs="+", type=int)
    modos.add_argument("--medir", action="store_true")
    args = cli.parse_args()
    calle.cocina.torch.set_num_threads(2)
    if args.medir:
        medidas = construir_escena()[-1]
        calle.guardar(AQUI / "contactos.json", medidas)
        print(medidas)
        return

    parque = Parque()
    if args.previa:
        for i in args.previa:
            if not 0 <= i < DIBUJOS:
                raise ValueError(f"Cuadro fuera de rango: {i}")
            parque.dibujar(i).save(AQUI / f".previa_{i:02}.png")
            print(i, parque.datos[-1]["guias"].get("hoja_1"), parque.datos[-1]["guias"].get("hoja_2"), flush=True)
        return

    reposo = ceil(max(h.aterrizaje for h in parque.hojas) * FPS)
    imagen_quieta = None

    def cuadro(i):
        nonlocal imagen_quieta
        if i > reposo:
            parque.datos.append(dict(parque.datos[-1], dibujo=i))
            return imagen_quieta
        imagen = parque.dibujar(i)
        if i == 20:
            imagen.save(salida / "parque.png")
        if i == reposo:
            imagen_quieta = imagen
        return imagen

    with TemporaryDirectory(dir=AQUI, prefix=".render_") as temporal:
        salida = Path(temporal)
        ruta = salida / "parque_viento.mp4"
        codificar(ruta, CUADRO, DIBUJOS, FPS, cuadro)
        auditados = parque.datos[:reposo + 1]
        parque.medidas.update(video=ver_video(ruta, *CUADRO, FPS*2, DIBUJOS), cuadros=parque.datos,
                              dibujos_auditados=len(auditados), cuadros_reutilizados=DIBUJOS-reposo-1,
                              comparaciones=sum(d["comparaciones"] for d in auditados),
                              desacuerdos=sum(d["desacuerdos"] for d in auditados))
        fotogramas = [0, 8, 14, 20, 23, round(GOLPE*FPS), 37, 44]
        tira(salida / "tira.png", ruta, fotogramas, FPS)
        calle.guardar(salida / "medidas.json", parque.medidas)
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)
    print(parque.medidas["comparaciones"], parque.medidas["desacuerdos"], flush=True)


if __name__ == "__main__":
    main()
