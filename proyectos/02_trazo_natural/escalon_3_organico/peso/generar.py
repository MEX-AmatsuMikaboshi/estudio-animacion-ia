"""T59. Exporta el árbol con viento y el impacto de una gota en CPU."""
import argparse
from dataclasses import replace
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
from PIL import Image, ImageDraw
import torch

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parents[1]
sys.path[:0] = [str(AQUI), str(AQUI.parent), str(BASE / "nivel_9_fondos"), str(BASE / "nivel_13_interacciones")]
from apoyos_t52 import tira_guion
from entintar_linea_limpia import ALTO, ANCHO, LADO, MARGEN, Dibujante, Vista, color, perfiles
from formas_linea_limpia import arbol, flor
from linea_v2 import codificar, extraer, guardar, ver_video
from movimiento import FLEXION_VERTICAL_TALLO, LONGITUD_TALLO, Golpe, IMPACTO, altura_superior, respuesta_tallo, viento


FPS = 12
CUADRO = ANCHO, ALTO
DIBUJOS = 49
MUESTRAS = {
    "arbol": [0, 9, 14, 19, 23, 27, 34, 48],
    "margarita": [0, 11, 14, 15, 17, 19, 23, 42],
}


class Tinta(Dibujante):
    def __init__(self, figura, es_arbol):
        detalles = []
        for d in figura.detalles:
            gris = {"madera": 110, "follaje": 92, "hoja": 104, "disco": 80, "pétalo": 113}[figura.superficies[d.pieza].familia]
            detalles.append(replace(d, tinta=(gris,) * 3, grosor=d.grosor * 1.1))
        self.reposo = replace(figura, detalles=detalles)
        super().__init__(self.reposo, es_arbol)
        self.vista = Vista(figura, 26 if es_arbol else 27, 12 if es_arbol else 32)
        self.mallas_base = [s.malla[0] for s in figura.superficies]
        self.golpe = None if es_arbol else Golpe(figura, self.vista)
        tallo = self.mallas_base[0].reshape(-1, 3)
        self.apoyo_tallo = tallo[np.argmin(tallo[:, 1])]
        self.agua_visible = []
        self.controles = []
        self.rastros = []

    def posando(self, t):
        if self.arbol:
            def deformar(puntos, _pieza=-1):
                return viento(puntos, t)
        else:
            def deformar(puntos, pieza=-1):
                return self.golpe.deformar(puntos, t, pieza)
        return deformar

    def suelo(self, papel):
        tinta = ImageDraw.Draw(papel)
        if self.arbol:
            origen = np.zeros(3)
            tramos = ((-.68, -.27, -.28), (-.20, .13, -.38), (.26, .68, -.13), (-.54, -.43, .28))
        else:
            origen = self.apoyo_tallo
            tramos = ((-.31, -.17, -.09), (-.068, .114, 0.), (.19, .35, -.077), (-.26, -.16, .14))
        for izquierda, derecha, z in tramos:
            x = np.linspace(izquierda, derecha, 22)
            contacto = not self.arbol and z == 0.
            profundidad = np.full_like(x, z) if contacto else z + .01 * np.sin(9 * x)
            trazo = self.vista.proyectar(origen + np.column_stack((x, 0 * x, profundidad))) + MARGEN
            tinta.line([tuple(p) for p in trazo], fill="#777777" if contacto else "#a3a3a3", width=2 if contacto else 1)

    def dibujar_agua(self, papel, profundidad, t):
        tinta = ImageDraw.Draw(papel)
        cantidad = 0
        for puntos, grosor in self.golpe.agua(t):
            xy = self.vista.proyectar(puntos)
            x, y = (xy * color.MUESTRAS).astype(int).clip(0, len(profundidad) - 1).T
            z = self.vista.a_camara(puntos)[:, 2]
            visibles = profundidad[y, x] <= 1 / (z - .002)
            for j, (a, b) in enumerate(zip(xy[:-1] + MARGEN, xy[1:] + MARGEN, strict=True)):
                if visibles[j] and visibles[j + 1]:
                    ancho = max(1, round(grosor * (1 - .57 * j / (len(xy) - 1))))
                    tinta.line((tuple(a), tuple(b)), fill="#414141", width=ancho)
                    cantidad += 1
        return cantidad

    def dibujo(self, i):
        t = i / FPS
        deformar = self.posando(t)
        self.malla = np.concatenate([deformar(m, j) for j, m in enumerate(self.mallas_base)])
        self.figura = replace(self.reposo, detalles=[replace(d, puntos=deformar(d.puntos, d.pieza))
                                                     for d in self.reposo.detalles],
                              conexiones=[(n, deformar(p)) for n, p in self.reposo.conexiones])
        doble = np.concatenate((self.malla, self.malla[:, ::-1]))
        profundidad, _, regiones = color.rasterizar(self.vista, doble, self.doble_id, LADO)
        y, x = np.nonzero(regiones >= 0)
        opacidad = perfiles(regiones, profundidad, x, y, self.grupo)
        gris = np.full(regiones.shape, 255, np.uint8)
        gris[y, x] = np.round(255 - 247 * opacidad).clip(0, 255).astype(np.uint8)
        lienzo = Image.fromarray(gris).resize((LADO, LADO), Image.Resampling.LANCZOS).convert("RGB")
        mano, _ = self.entintar(lienzo, self.vista, profundidad, regiones)
        self.rastros.append(mano)
        papel = Image.new("RGB", CUADRO, "white")
        papel.paste(lienzo, tuple(MARGEN))
        self.suelo(papel)
        if self.arbol:
            self.controles.append(self.uniones(self.vista, profundidad, regiones))
        else:
            self.agua_visible.append(self.dibujar_agua(papel, profundidad, t))
        return papel

    def medir(self):
        tiempos = np.linspace(0, (DIBUJOS - 1) / FPS, 193)
        if self.arbol:
            return self.medir_arbol(tiempos)
        return self.medir_flor(tiempos)

    def medir_arbol(self, tiempos):
        puntos = self.reposo.anclajes
        delta = np.array([viento(puntos, t) - puntos for t in tiempos])[..., 0]
        nombres = [s.nombre for s in self.reposo.superficies[:len(puntos) // 2]]
        ramas = {}
        for j, nombre in enumerate(nombres):
            cambio = delta[:, 2 * j + 1] - delta[:, 2 * j]
            pico = int(np.argmax(cambio))
            ramas[nombre] = dict(flexion_max_mm=float(1000 * abs(cambio).max()), pico_derecha_s=tiempos[pico],
                                 desplazamiento_punta_mm=float(1000 * abs(delta[:, 2*j+1]).max()))
        copas = np.array([m.reshape(-1, 3).mean(axis=0) for m in self.mallas_base[len(nombres):]])
        posturas = np.array([viento(copas, t) for t in tiempos])
        copas_delta = posturas[..., 0] - copas[:, 0]
        x, y, z = np.meshgrid(np.linspace(-1.75, 1.75, 29), np.linspace(0, 3.30, 27), np.linspace(-1.1, 1.1, 15))
        sonda = np.stack((x, y, z), axis=-1)
        paso = np.array([.0001, 0., 0.])
        derivada_min = min(float(np.min((viento(sonda + paso, t) - viento(sonda - paso, t))[..., 0] / (2 * paso[0])))
                           for t in tiempos)
        hueco_max = max(u["hueco_max_px"] for f in self.controles for u in f.values())
        raiz = float(1000 * abs(delta[:, 0]).max())
        if raiz > 1e-8 or derivada_min <= 0. or hueco_max > 2.:
            raise ValueError((raiz, derivada_min, hueco_max))
        return dict(instantes=len(tiempos), ramas_y_raices=ramas, hueco_max_px=hueco_max, raiz_base_mm=raiz,
                    jacobiano_min_muestreado=derivada_min,
                    copas={s.nombre: dict(max_mm=float(1000 * abs(copas_delta[:, j]).max()),
                                          pico_derecha_s=tiempos[copas_delta[:, j].argmax()])
                           for j, s in enumerate(self.reposo.superficies[len(nombres):])})

    def medir_flor(self, tiempos):
        golpe = self.golpe
        petalo = golpe.id_petalo
        orientacion = np.array([golpe.deformar(golpe.punta, t, petalo) - golpe.deformar(golpe.base, t, petalo)
                                for t in tiempos])
        angulos = np.degrees(np.arctan2(orientacion @ golpe.normal, orientacion @ golpe.eje))
        tallo = self.mallas_base[0].reshape(-1, 3)
        apoyo = self.apoyo_tallo
        cabeza = np.mean(tallo[tallo[:, 1] > tallo[:, 1].max() - .03], axis=0)
        pos_tallo = np.array([golpe.deformar(np.stack((apoyo, cabeza)), t) for t in tiempos])
        baja = angulos[0] - angulos
        flexion_max = float(baja.max())
        rebote = float(-baja[baja.argmax():].min())
        # La altura del tallo mantiene el orden. La corrección local del pétalo
        # conserva su sector angular al proyectar sobre el plano de la flor.
        jacobiano_min = float(1 - 2 * FLEXION_VERTICAL_TALLO * max(respuesta_tallo(tiempos)) / LONGITUD_TALLO)
        vertices = self.mallas_base[petalo].reshape(-1, 3)
        transversal = np.cross(golpe.normal, golpe.eje)
        base_plano = np.stack((golpe.eje, transversal), axis=1)
        error_sector = max(float(np.linalg.norm((golpe.deformar_petalo(vertices, t) - vertices) @ base_plano,
                                                axis=1).max()) for t in tiempos)
        contacto_y, cara = altura_superior(np.concatenate(self.mallas_base), golpe.contacto)
        error_contacto = abs(contacto_y - golpe.contacto[1])
        antes, despues = [], []
        for t in np.linspace(IMPACTO - .45, IMPACTO + .25, 85):
            caminos = golpe.agua(t)
            if not caminos:
                continue
            malla = np.concatenate([golpe.deformar(m, t, i) for i, m in enumerate(self.mallas_base)])
            alturas = antes if t < IMPACTO else despues
            for puntos, _ in caminos:
                for p in puntos:
                    y, _ = altura_superior(malla, p)
                    if np.isfinite(y):
                        alturas.append(float(p[1] - y))
        visibles = sum(n > 0 for n in self.agua_visible)
        if (error_contacto > 1e-8 or self.ids[cara] != petalo or min(antes + despues) < -1e-6
                or error_sector > 1e-8 or jacobiano_min <= 0. or min(flexion_max, rebote, visibles) <= 0.):
            raise ValueError(dict(error_contacto=error_contacto, antes=min(antes), despues=min(despues),
                                  error_sector=error_sector, jacobiano=jacobiano_min, visibles=visibles))
        return dict(instantes=len(tiempos), petalo=self.reposo.superficies[petalo].nombre, impacto_s=IMPACTO,
                    error_contacto_mm=1000 * error_contacto, margen_previo_mm=1000 * min(antes),
                    margen_salpicadura_mm=1000 * min(despues), muestras_agua=[len(antes), len(despues)],
                    flexion_petalo_grados=flexion_max, rebote_petalo_grados=rebote,
                    desplazamiento_cabeza_tallo_mm=float(1000 * np.linalg.norm(pos_tallo[:, 1] - cabeza, axis=1).max()),
                    movimiento_base_tallo_mm=float(1000 * np.linalg.norm(pos_tallo[:, 0] - apoyo, axis=1).max()),
                    jacobiano_global_min=jacobiano_min, error_sector_mm=1000 * error_sector,
                    dibujos_agua_visible=visibles)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figura", choices=MUESTRAS)
    parser.add_argument("--previa", nargs="+", type=int)
    args = parser.parse_args()
    torch.set_num_threads(2)
    es_arbol = args.figura == "arbol"
    figura = arbol() if es_arbol else replace(flor(), centro=(.04, 1.12, .015), focal=2100.)
    cine = Tinta(figura, es_arbol)
    if args.previa:
        tira_guion(AQUI / f"{args.figura}_previa.png", [cine.dibujo(i) for i in args.previa], args.previa, FPS)
        return
    with TemporaryDirectory(dir=AQUI, prefix=".render_") as carpeta:
        temporal = Path(carpeta)
        video = temporal / f"{args.figura}.mp4"
        codificar(video, CUADRO, DIBUJOS, FPS, cine.dibujo)
        datos = cine.medir()
        datos["video"] = ver_video(video, *CUADRO, 2 * FPS, DIBUJOS)
        datos["mano"] = {k: sum(r[k] for r in cine.rastros) for k in ("trazos", "por_la_mano")}
        tira = temporal / f"{args.figura}_tira.png"
        indices = MUESTRAS[args.figura]
        tira_guion(tira, extraer(video, indices, 480, 270), indices, FPS)
        medidas = temporal / f"{args.figura}_medidas.json"
        guardar(medidas, datos)
        for archivo in (video, tira, medidas):
            archivo.replace(AQUI / archivo.name)


if __name__ == "__main__":
    main()
