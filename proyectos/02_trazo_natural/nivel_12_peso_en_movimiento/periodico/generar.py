"""Dibuja un periódico plegado en la calle de T44 y comprueba sus apoyos."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CALLE = PROYECTO / "nivel_10_escenas/calle_balon"
spec = spec_from_file_location("calle_t44", CALLE / "generar.py")
calle = module_from_spec(spec)
spec.loader.exec_module(calle)
sys.path[:0] = [str(CALLE), str(PROYECTO / "nivel_11_materiales")]

from linea_v2 import codificar, plano_fijo, ver_video
from renderizar import tira
from tela import Tela, caras_de_malla

ESCALA = calle.ESCALA
CUADRO = (1920, 1080)
FPS = 12
DIBUJOS = 49
POSES = np.asarray([
    # s, x relativo al bote, aire al piso, separación del bote, giro, guiñada, abertura
    (0.00, -850,   0,  44,   0, -30, 138),
    (0.42, -850,   0,  44,   0, -30, 138),
    (0.58, -825,   0,  39, -14, -26, 119),
    (0.75, -733,  54,  19, -39, -18,  73),
    (0.95, -600, 118,  64,  72, -10,  52),
    (1.15, -463, 189, 107, 215,  13,  69),
    (1.38, -320, 214,  96, 370,  19,  82),
    (1.62, -159, 180,  54, 547,   9, 105),
    (1.83,    0, 123,   0, 631,   0, 159),
    (1.97,    0, 109,   0, 631,   0, 168),
    (2.15,    0,  85,   0, 633,   0, 158),
    (2.38,    0,  36,   0, 640,   0, 143),
    (2.55,    0,   0,   0, 654,   0, 133),
    (2.78,  -19,   0,   4, 692,  -6, 147),
    (3.00,  -28,   0,   6, 720,  -2, 175),
    (3.22,  -30,   0,   6, 720,  -2, 168),
    (4.00,  -30,   0,   6, 720,  -2, 168),
])
CURVAS = PchipInterpolator(POSES[:, 0], POSES[:, 1:], axis=0)
U, V = np.meshgrid(np.linspace(-1., 1., 7), np.linspace(-1., 1., 7))
CARAS = caras_de_malla(*U.shape)
ARISTAS = np.unique(np.sort(np.concatenate((CARAS[:, [0, 1]], CARAS[:, [1, 2]],
                                             CARAS[:, [2, 0]])), axis=1), axis=0)


def portada():
    """La mancha de imprenta: cabecera, columnas, grabado y raya del doblez."""
    yield "doblez", [(0, -.98), (0, .98)]
    for cara in (-1, 1):
        def trazo(nombre, puntos):
            return nombre, [(cara*u, v) for u, v in puntos]

        yield trazo(f"cabecera_{cara}", [(.13, -.78), (.78, -.78)])
        yield trazo(f"filete_{cara}", [(.10, -.64), (.89, -.64)])
        for i, v in enumerate((-.51, -.37, -.23, -.09, .05, .19, .34, .49, .64, .77)):
            extremo = .42 - .07*(i in (3, 6, 9))
            yield trazo(f"texto_{cara}_a{i}", [(.12, v), (extremo, v)])
            if cara < 0 or v > .32:
                yield trazo(f"texto_{cara}_b{i}", [(.53, v), (.88-.07*(i in (4, 7, 9)), v)])
        if cara > 0:
            yield trazo("grabado", [(.54, -.50), (.88, -.50), (.88, .19), (.54, .19), (.54, -.50)])
            yield trazo("grabado_trazo", [(.56, .10), (.66, -.18), (.72, -.06), (.77, -.26), (.86, .03)])


MARCAS = tuple(portada())


def plegar(u, v, abertura, flexion):
    medio = np.deg2rad(abertura/2)
    ancho = np.where(u < 0, 170., 160.)
    z = 87*v + 4*.5*(v+1)*u**2 + 2*u
    return np.stack((ancho*u*np.sin(medio), ancho*abs(u)*np.cos(medio) +
                     flexion*u**2*v, z), axis=-1)


def peso(nombre, linea, tamanio):
    if nombre != "periodico":
        return calle.peso(nombre, linea, tamanio)
    etiqueta = linea.extra["nombre"]
    if etiqueta.startswith(("borde_", "quiebre")):
        return calle.Peso(2.7, False, .26)
    if etiqueta.startswith("cabecera"):
        return calle.Peso(2.55, True, .15)
    if etiqueta == "doblez":
        return calle.Peso(1.45, True, .10)
    return calle.Peso(1.15, True, .09)


class Periodico:
    def __init__(self):
        plano = calle.leer(CALLE / "plano.json")
        self.piezas, self.extras, _, _, _ = calle.armar(plano)
        self.suelo = plano["calle"]["peralte"]
        self.bote_x = plano["calle"]["bote_xz"][0]
        bote = next(p for p in self.piezas if p.pieza.nombre == "bote_cuerpo")
        vertices = np.asarray(bote.vertices)*ESCALA
        self.alturas = np.unique(vertices[:, 1].round(6))
        bordes = [vertices[np.isclose(vertices[:, 1], y, atol=1e-7, rtol=0)] for y in self.alturas]
        frente = np.asarray([v[np.argmin(v[:, 2])] for v in bordes])
        self.frente_x, self.frente_z = frente[:, 0], frente[:, 2]
        otras_piezas = [p.vertices[:, 1].min()*ESCALA for p in self.piezas
                        if p.pieza.nombre.startswith("bote_") and p is not bote]
        self.techo = min(*otras_piezas, self.alturas[-1])
        self.bote_min_x = vertices[:, 0].min()
        self.extremos_x = plano["calle"]["extremos_x"]
        self.redondeo = plano["calle"]["radio_canto"]
        self.orilla_arroyo = plano["calle"]["arroyo_desde_z"]
        self.plano = plano_fijo([1310, 1240, -4580], [1190, 420, 295], 22, CUADRO)
        self.plano["semilla"] = 6301
        self.registros = []

    def franjas(self, vertices):
        """Candidatos a la distancia mínima en cada franja horizontal del bote."""
        a, b = vertices[ARISTAS].transpose(1, 0, 2)
        d = b-a
        f = np.divide(self.alturas[:, None]-a[:, 1], d[:, 1],
                      out=np.full((len(self.alturas), len(d)), -1.), where=abs(d[:, 1]) > 1e-9)
        nivel, borde = np.where((f > 0.) & (f < 1.))
        return np.vstack((vertices, a[borde] + d[borde]*f[nivel, borde, None]))

    def holguras(self, puntos):
        return np.interp(puntos[:, 1], self.alturas, self.frente_z)-puntos[:, 2]

    def pose(self, t):
        x, aire, distancia, giro, rumbo, abertura = CURVAS(t)
        fuerza = np.clip(aire/55, 0., 1.)
        flexion = 4.1*fuerza*np.sin(9*t-.3)
        matriz = Rotation.from_euler("xy", [giro, rumbo], degrees=True)
        libres = matriz.apply(plegar(U, V, abertura, flexion).reshape(-1, 3))
        subida = self.suelo+aire-libres[:, 1].min()
        libres[:, 1] += subida
        puntos = self.franjas(libres)
        holguras = self.holguras(puntos)
        contacto = puntos[holguras.argmin()]
        eje_contacto = np.interp(contacto[1], self.alturas, self.frente_x)
        ajuste = np.clip((t-1.66)/.17, 0, 1)*np.clip((2.90-t)/.35, 0, 1)
        avance = np.clip((t-.78)/.48, 0., 1.)
        avance = avance**2*(3-2*avance)
        z = (1-avance)*427. + avance*(holguras.min()-distancia)
        traslado = np.array([self.bote_x+x + ajuste*(eje_contacto-self.bote_x-contacto[0]), 0., z])
        libres += traslado
        transformacion = traslado + [0., subida, 0.]
        toca = contacto + traslado
        error_eje = float(toca[0]-eje_contacto)
        return libres, matriz, transformacion, abertura, flexion, toca, error_eje

    def medir(self):
        tiempos = np.unique(np.round(np.r_[np.arange(4*240+1)/240, POSES[:, 0]], 9))
        muestras = []
        for t in tiempos:
            vertices, _, _, abertura, flexion, toca, error_eje = self.pose(t)
            holgura_bote = self.holguras(self.franjas(vertices)).min()
            minimos, maximos = vertices.min(0), vertices.max(0)
            holgura_lateral = self.bote_min_x-maximos[0]
            margen = min(self.techo-maximos[1], minimos[2]-self.orilla_arroyo, minimos[0]-self.extremos_x[0],
                         self.extremos_x[1]-maximos[0], 2200.-maximos[2])
            if min(max(holgura_bote, holgura_lateral), minimos[1]-self.suelo) < -1e-7 or margen <= 0 or abertura <= 0:
                raise ValueError(f"Se perdió una separación a {t:.3f} s: {holgura_bote=}, {minimos=}, {margen=}")
            if minimos[1]-self.suelo < 1e-7:
                apoyos = vertices[abs(vertices[:, 1]-self.suelo) < 1e-7]
                if apoyos[:, 2].max() < self.redondeo:
                    raise ValueError(f"El periódico quedó suspendido más allá de la banqueta a {t:.3f} s.")
            muestras.append([float(v) for v in (t, minimos[1]-self.suelo, holgura_bote, toca[1]-self.suelo,
                                                 abertura, abs(flexion), margen, error_eje, holgura_lateral)])
        a = np.asarray(muestras)
        contacto = a[(a[:, 0] > 1.5) & (abs(a[:, 2]) < 1e-7) & (abs(a[:, 7]) < 1e-7)]
        deslice = contacto[contacto[:, 0] <= 2.55]
        if len(deslice) < 2 or np.ptp(deslice[:, 3]) <= 50 or abs(deslice[:, 7]).max() > 1e-7:
            raise ValueError("La pose de deslizamiento no apoya en el frente del bote.")
        rotacion = float(CURVAS(deslice[0, 0])[3]-CURVAS(.75)[3])
        return dict(frecuencia_hz=240, instantes=len(a), penetraciones=0, giro_en_vuelo_grados=rotacion,
                    altura_max_borde_inferior_mm=float(a[:, 1].max()), flexion_max_mm=float(a[:, 5].max()),
                    apertura_min_max_grados=[float(a[:, 4].min()), float(a[:, 4].max())],
                    contacto_bote_s=contacto[[0, -1], 0].tolist(),
                    descenso_contacto_mm=float(deslice[0, 3]-deslice[-1, 3]),
                    contacto_final_piso_s=float(a[(a[:, 0] > 2) & (a[:, 1] < 1e-7), 0][0]),
                    margen_minimo_otros_limites_mm=float(a[:, 6].min()),
                    columnas=["s", "aire_banqueta_mm", "holgura_bote_mm", "altura_contacto_mm",
                              "abertura_grados", "flexion_mm", "margen_otros_limites_mm", "error_eje_mm",
                              "holgura_lateral_bote_mm"],
                    muestras=muestras)

    def dibujar(self, i, mano):
        vertices, matriz, traslado, abertura, flexion, _, _ = self.pose(i/FPS)
        detalles = []
        for nombre, uv in MARCAS:
            u, v = np.asarray(uv).T
            local = plegar(u, v, abertura, flexion)
            detalles.append(calle.curva((matriz.apply(local)+traslado)/ESCALA, nombre, False, "arista"))
        papel = Tela("periodico", vertices.reshape(*U.shape, 3), detalles, ESCALA)
        img, datos = mano.dibujar([*self.piezas, papel], self.plano, True, self.extras, escala=ESCALA, pesos=peso)
        vista = calle.cocina.Vista(self.plano, 0, ESCALA)
        ancho, alto = CUADRO
        xy = vista.proyectar(papel.vertices)*ancho/calle.cocina.v.LADO - [0, (ancho-alto)/2]
        datos["margen_periodico_px"] = float(np.min([xy.min(0), [ancho, alto]-xy.max(0)]))
        datos.pop("trazos")
        self.registros.append(datos)
        return img


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modo = cli.add_mutually_exclusive_group()
    modo.add_argument("--medir", action="store_true")
    modo.add_argument("--previa", nargs="+", type=int)
    args = cli.parse_args()
    calle.cocina.torch.set_num_threads(2)
    escena = Periodico()
    datos = escena.medir()
    resumen = {k: v for k, v in datos.items() if k not in ("muestras", "columnas")}
    print(resumen, flush=True)
    if args.medir:
        return
    mano = calle.Entintador()
    if args.previa:
        for i in args.previa:
            escena.dibujar(i, mano).save(AQUI / f".previa_{i:02}.png")
        return
    with TemporaryDirectory(dir=AQUI, prefix=".render_") as temporal:
        salida = Path(temporal)
        video = salida / "periodico.mp4"
        codificar(video, CUADRO, DIBUJOS, FPS, lambda i: escena.dibujar(i, mano))
        registros = escena.registros
        desacuerdos = sum(d["desacuerdos"] for d in registros)
        margen = min(d["margen_periodico_px"] for d in registros)
        vistos = sum(d["guias"].get("periodico", 0) > 0 for d in registros)
        if desacuerdos or margen <= 0 or vistos != DIBUJOS:
            raise ValueError(f"Encuadre y visibilidad: {desacuerdos=}, {margen=}, {vistos=}.")
        datos.update(video=ver_video(video, *CUADRO, 2*FPS, DIBUJOS), plano=escena.plano,
                     margen_minimo_periodico_px=margen, dibujos_con_periodico=vistos, desacuerdos=desacuerdos,
                     comparaciones=sum(d["comparaciones"] for d in registros), cuadros=registros)
        tira(salida / "tira.png", video, [3, 8, 12, 16, 22, 27, 32, 48], FPS)
        calle.guardar(salida / "medidas.json", datos)
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)
    print(f"{vistos} dibujos, {datos['comparaciones']} comparaciones, margen {margen:.1f} px.", flush=True)


if __name__ == "__main__":
    main()
