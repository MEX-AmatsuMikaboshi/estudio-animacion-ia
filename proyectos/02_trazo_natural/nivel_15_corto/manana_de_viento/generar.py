"""Guion gráfico y montaje en línea v2 de Mañana de viento en el parque."""

import argparse
from dataclasses import replace
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parents[1]


def cargar(nombre, ruta):
    spec = spec_from_file_location(nombre, BASE / ruta)
    modulo = module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


columpio = cargar("columpio_t54", "nivel_10_escenas/parque_columpio/generar.py")
plantas = cargar("plantas_t59", "escalon_3_organico/peso/movimiento.py")
parque = columpio.parque
calle = parque.calle
from formas_linea_limpia import flor
from geometria_volumen import cadenas
from linea_v2 import codificar, extraer, ver_video
from viento import Hoja, Rodamiento

CUADRO = parque.CUADRO
ESCALA = parque.ESCALA
FPS = 12
RAIZ_FLOR = np.array([2310., 0., 150.])


class Planta:
    def __init__(self, nombre, triangulos, detalles):
        self.nombre = nombre
        vertices, indices = np.unique(triangulos.reshape(-1, 3).round(9), return_inverse=True, axis=0)
        caras = indices.reshape(-1, 3)
        a, b, c = caras.T
        self.vertices = vertices
        self.caras = caras[(a != b) & (b != c) & (a != c)]
        lados = np.sort(np.concatenate((self.caras[:, [0, 1]], self.caras[:, [1, 2]],
                                       self.caras[:, [2, 0]])), axis=1)
        self.bordes, grupos, self.usos = np.unique(lados, axis=0, return_inverse=True, return_counts=True)
        self.orden = np.argsort(grupos)
        self.inicios = np.r_[0, np.cumsum(self.usos[:-1])]
        self.detalles = tuple(detalles)
        self.fija = self.posar(lambda p: p)

    def posar(self, mover):
        vertices = mover(self.vertices)
        triangulos = vertices[self.caras]
        a, b, c = triangulos.transpose(1, 0, 2)
        normales = np.cross(b-a, c-a)
        detalles = tuple(replace(guia, puntos=mover(guia.puntos)) for guia in self.detalles)

        def guias(vista):
            frente = np.einsum("ij,ij->i", normales, vista.ojo-a) > 0
            caras_frente = frente[self.orden % len(triangulos)]
            visible = (self.usos == 1) | (np.logical_or.reduceat(caras_frente, self.inicios) !=
                                         np.logical_and.reduceat(caras_frente, self.inicios))
            for i, cadena in enumerate(cadenas(self.bordes[visible])):
                yield calle.curva(vertices[cadena], f"contorno_{i}", cadena[0] == cadena[-1], "silueta")
            yield from detalles

        return calle.Malla(self.nombre, vertices, triangulos, guias)


def margarita():
    figura = flor()
    y0 = min(s.malla[0][..., 1].min() for s in figura.superficies)

    def escala(puntos):
        return ((puntos-[0, y0, 0])*307. + RAIZ_FLOR)/ESCALA

    return [Planta(f"flor_{superficie.familia}_{i}", escala(superficie.malla[0]),
                   (calle.curva(escala(d.puntos), f"detalle_{j}", False, "arista")
                    for j, d in enumerate(figura.detalles) if d.pieza == i and j % 2 == 0))
            for i, superficie in enumerate(figura.superficies)]


class HojaDelCorto(Hoja):
    def __init__(self, arbol):
        super().__init__("hoja_viajera", arbol, 1.12, 3.20, 11.78, 184., 250.)
        x, y, z = self.anclaje
        tiempos = [0., 3.20, 4.4, 6.5, 8.0, 10.0, 12.0, 13., 14., 14.98, 22.5]
        self.viaje = PchipInterpolator(tiempos, [(x, y, z), (x, y, z), (x+290, y-105, z-100),
                (158., 1330., 1020.), (585., 983., 1120.), (974., 795., 1270.),
                (1580., 565., 1220.), (1990., 500., 1080.), (2140., 170., 445.),
                (2170., 0., 160.), (2170., 0., 160.)])
        self.salida = mover_arbol(self.anclaje/ESCALA, self.inicio)*ESCALA-self.anclaje

    def pose(self, t):
        malla = super().pose(t)
        forma = malla-malla[0, 1]
        # Al tocar suelo, el papel vegetal gira hacia su cara ancha y conserva su volumen.
        if t > 14.92:
            asiento = np.clip((t-14.92)/.36, 0., 1.)
            normal = np.cross(forma[-1, 1], forma[9, 2]-forma[9, 0])
            normal *= np.sign(normal[1])/np.linalg.norm(normal)
            reposo = np.array([0., 1., -.18])
            reposo /= np.linalg.norm(reposo)
            eje = np.cross(normal, reposo)
            largo = np.linalg.norm(eje)
            if largo > 1e-8:
                giro = Rotation.from_rotvec(eje/largo*np.arctan2(largo, normal@reposo)*asiento**2*(3.-2.*asiento))
                forma = giro.apply(forma.reshape(-1, 3)).reshape(forma.shape)
        lugar = self.viaje(t)
        if t <= self.inicio:
            lugar = mover_arbol(lugar/ESCALA, t)*ESCALA
        else:
            lugar += self.salida*max(0., (4.4-t)/(4.4-self.inicio))**2
        lugar[1] = max(lugar[1], -forma[..., 1].min())
        return forma+lugar


def mover_arbol(puntos, t):
    origen = np.asarray(parque.ARBOL)/ESCALA
    factor = 865./ESCALA
    return origen+plantas.viento((puntos-origen)/factor, t-.76)*factor


def vaiven_flor(puntos, t):
    altura = np.clip((puntos[..., 1]*ESCALA-3.)/445., 0., 1.2)
    edad = max(t-14.35, 0.)
    pulso = np.exp(-1.52*edad)*np.sin(4.65*edad)
    desplazamiento = altura**2*58.*pulso/ESCALA
    return puntos + desplazamiento[..., None]*[1., -.22, 0.]


def peso(nombre, linea, tamanio):
    if nombre.startswith("flor_"):
        detalle = linea.extra["nombre"].startswith("detalle_")
        return calle.Peso(.82 if detalle else 2.06, detalle, .20)
    return columpio.peso(nombre, linea, tamanio)


class Rodaje:
    def __init__(self, planos):
        self.planos = [dict(parque.plano_fijo(p["ojo"], p["mira"], p["campo"], CUADRO), semilla=6401)
                       for p in planos]
        self.mano = calle.Entintador()
        escena = columpio.Escena()
        self.fijas = [p for p in escena.fijas if not p.pieza.nombre.startswith("arbol_")]
        self.extras = escena.extras
        self.columpio = escena.columpio
        self.vaiven = escena.vaiven
        vista = calle.cocina.Vista(self.planos[0], 0, ESCALA)
        arbol = [p for p in escena.fijas if p.pieza.nombre.startswith("arbol_")]
        self.arbol = [Planta(p.pieza.nombre, p.triangulos,
                            (g for g in p.guias(vista) if g.nombre.startswith("detalle_"))) for p in arbol]
        self.flor = margarita()
        self.hoja = HojaDelCorto(np.vstack([p.vertices for p in arbol])*ESCALA)
        pata = next(p for p in self.fijas if p.pieza.nombre == "banca_acero_pata_0_0")
        bajo, alto = calle.limites([pata], ESCALA)
        radio = calle.leer(calle.cocina.CATALOGO / "balon/guion.json")["parametros"]["radio"]
        self.rodamiento = Rodamiento(radio, (bajo[0]+alto[0])/2, -2050., bajo[2])
        self.balon = calle.Balon(radio)
        self.reposo = {}

    def angulo(self, t):
        fase = np.clip(t-6.05, 0., 6.5)
        angulo = self.vaiven.estado(fase)[0]
        return float(angulo*min(1., (6.5-fase)/.65))

    def estado_balon(self, t):
        return self.rodamiento.estado(t-10.55)

    def medir(self, planos):
        # La proyección de un desplazamiento hacia +X debe avanzar a la derecha en cada cámara.
        eje = [[150, 550, 900], [350, 550, 900]]
        proyecciones = []
        for plano in self.planos:
            xy = calle.cocina.Vista(plano, 0, ESCALA).proyectar(np.asarray(eje)/ESCALA)
            proyecciones.append(float(xy[1, 0]-xy[0, 0]))
        base_flor = np.vstack([p.vertices for p in self.flor])*ESCALA
        apoyos = np.asarray([self.hoja.pose(t).min(axis=(0, 1))[1] for t in np.linspace(3.20, 22.5, 1073)])
        centro_final = self.estado_balon(22.5)["centro_mm"]
        error_final = float(self.rodamiento.z_cara_pata-centro_final[2]-self.rodamiento.radio)
        if min(proyecciones) <= 0 or abs(error_final) > 1e-8 or apoyos.min() < -1e-8 or apoyos[-1] > 1e-8:
            raise ValueError(dict(proyecciones=proyecciones, error_balon=error_final, y_hoja=apoyos.min()))
        for a, b in zip(planos[:-1], planos[1:], strict=True):
            if a["hasta"] != b["desde"]:
                raise ValueError("Los cortes deben continuar con el siguiente dibujo del tiempo global.")
        return dict(duracion_s=planos[-1]["hasta"]/FPS, planos=len(planos),
                    viento_hacia_derecha_proyeccion_px=proyecciones, altura_base_flor_mm=float(base_flor[:, 1].min()),
                    muestras_apoyo_hoja=len(apoyos), altura_min_hoja_mm=float(apoyos.min()),
                    error_contacto_final_balon_mm=error_final)

    def dibujar(self, toma, i):
        t = i/FPS
        # Los últimos momentos conservan el dibujo de reposo, con las hojas ya en el suelo.
        if t >= 18.5 and toma in self.reposo:
            return self.reposo[toma]
        arbol = [p.posar(lambda q: mover_arbol(q, t)) if 1. <= t <= 4.5 else p.fija for p in self.arbol]
        flor_dibujo = [p.posar(lambda q: vaiven_flor(q, t)) if 14.35 < t < 18.5 else p.fija for p in self.flor]
        piezas = [*self.fijas, *arbol, *flor_dibujo, *self.columpio.movil(self.angulo(t))]
        self.balon.posar(self.estado_balon(t))
        piezas.append(self.balon)
        if t >= 2.75:
            piezas.append(parque.hoja_entintada(self.hoja, t))
        foto, medidas = self.mano.dibujar(piezas, self.planos[toma], True, self.extras, escala=ESCALA, pesos=peso)
        datos = {k: medidas[k] for k in ("comparaciones", "desacuerdos", "guias")}
        if datos["desacuerdos"] or not datos["comparaciones"]:
            raise ValueError(f"Visibilidad fuera de criterio en el dibujo {i}, plano {toma+1}.")
        if t >= 18.5:
            self.reposo[toma] = foto, datos
        return foto, datos


def tablero(ruta, planos, fotos):
    w, h = 600, 337
    papel = Image.new("RGB", (1890, 886), "white")
    d = ImageDraw.Draw(papel)
    grande = ImageFont.truetype("arialbd.ttf", 31)
    titulo = ImageFont.truetype("arialbd.ttf", 21)
    nota = ImageFont.truetype("arial.ttf", 17)
    d.text((22, 19), "Mañana de viento en el parque", fill="#191919", font=grande)
    for j, (p, imagen) in enumerate(zip(planos, fotos, strict=True)):
        x, y = 22 + (j % 3)*622, 69 + (j // 3)*402
        papel.paste(imagen.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        d.rectangle((x, y, x+w-1, y+h-1), outline="#aaa")
        d.text((x, y+h+8), p["titulo"], font=titulo, fill="#202020")
        d.text((x+w, y+h+11), f'{p["desde"]/FPS:g}–{p["hasta"]/FPS:g} s', anchor="rt", font=nota, fill="#404040")
        d.text((x, y+h+35), p["accion"], fill="#303030", font=nota)
    papel.save(ruta)


def pose_del_plano(toma, inicio, i):
    # Dos exposiciones por dibujo durante los gestos y sostenidos más largos al calmarse.
    i = inicio + 2*((i-inicio)//2)
    if toma == 0 and i <= 12:
        return inicio
    if toma == 3 and i >= 159:
        return 159
    if toma == 4 and i >= 214:
        return 214
    return inicio if toma == 5 else i


def preparar_plano(rodaje, toma, p, cache):
    clip = cache / f'{p["id"]}.mp4'
    archivo = clip.with_suffix(".json")
    if clip.is_file() and archivo.is_file():
        return clip, calle.leer(archivo)
    inicio, fin = p["desde"], p["hasta"]
    print(f'Plano {toma + 1}: {p["titulo"]}', flush=True)
    usados = set()
    registros = []
    imagen = ultima_pose = None
    with TemporaryDirectory(dir=cache, prefix=".plano_") as carpeta:
        temporal = Path(carpeta) / clip.name

        def cuadro(i):
            nonlocal imagen, ultima_pose
            pose = pose_del_plano(toma, inicio, i+inicio)
            if pose != ultima_pose:
                imagen, registro = rodaje.dibujar(toma, pose)
                registros.append(registro)
                ultima_pose = pose
                usados.add(pose)
            return imagen

        codificar(temporal, CUADRO, fin-inicio, FPS, cuadro)
        video = ver_video(temporal, *CUADRO, FPS*2, fin-inicio)
        resumen = dict(plano=p["id"], dibujos=len(usados), comparaciones=sum(d["comparaciones"] for d in registros),
                       desacuerdos=sum(d["desacuerdos"] for d in registros), video=video)
        temporal.replace(clip)
        calle.guardar(archivo, resumen)
    return clip, resumen


def rodar(rodaje, planos, datos, solo_plano):
    version = sha256(Path(__file__).read_bytes()+(AQUI / "planos.json").read_bytes()).hexdigest()[:12]
    cache = AQUI / f".planos_{version}"
    cache.mkdir(exist_ok=True)
    indice = list(range(len(planos))) if solo_plano is None else [solo_plano-1]
    clips = [preparar_plano(rodaje, i, planos[i], cache) for i in indice]
    if solo_plano is not None:
        print(clips[0][0], clips[0][1], flush=True)
        return
    total = planos[-1]["hasta"]
    with TemporaryDirectory(dir=AQUI, prefix=".render_") as carpeta:
        tmp = Path(carpeta)
        video = tmp / "manana_de_viento.mp4"
        lista = cache / "orden.txt"
        lista.write_text("".join(f"file '{clip.name}'\n" for clip, _ in clips), encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(lista), "-an", "-c:v", "copy",
                        "-movflags", "+faststart", str(video)], check=True)
        datos["comparaciones"] = sum(r["comparaciones"] for _, r in clips)
        datos["desacuerdos"] = sum(r["desacuerdos"] for _, r in clips)
        datos["tomas"] = [r for _, r in clips]
        datos["video"] = ver_video(video, *CUADRO, FPS*2, total)
        tablero(tmp / "guion_grafico.png", planos, extraer(video, [p["testigo"] for p in planos], 600, 337))
        for p in planos:
            i, f = p["desde"], p["hasta"]-1
            seleccion = sorted({i, round(i+(f-i)*.16), round(i+(f-i)*.30), round(i+(f-i)*.43),
                                round(i+(f-i)*.57), round(i+(f-i)*.70), round(i+(f-i)*.85), f})
            parque.tira(tmp / f'tira_{p["id"]}.png', video, seleccion, FPS)
        calle.guardar(tmp / "medidas.json", datos)
        for archivo in tmp.iterdir():
            archivo.replace(AQUI / archivo.name)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modo = cli.add_mutually_exclusive_group()
    modo.add_argument("--guion", action="store_true", help="Dibuja y guarda un fotograma de referencia por plano.")
    modo.add_argument("--plano", type=int, choices=range(1, 7), help="Exporta un plano para reanudar el montaje.")
    args = cli.parse_args()
    calle.cocina.torch.set_num_threads(2)
    planos = calle.leer(AQUI / "planos.json")
    rodaje = Rodaje(planos)
    datos = rodaje.medir(planos)
    print(datos, flush=True)
    if args.guion:
        fotos = []
        for j, p in enumerate(planos):
            foto, medidas = rodaje.dibujar(j, p["testigo"])
            fotos.append(foto)
            print(p["id"], medidas["comparaciones"], flush=True)
        tablero(AQUI / "guion_grafico.png", planos, fotos)
    else:
        rodar(rodaje, planos, datos, args.plano)


if __name__ == "__main__":
    main()
