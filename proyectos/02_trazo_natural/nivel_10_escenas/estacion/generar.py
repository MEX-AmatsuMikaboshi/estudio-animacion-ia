"""Andén en línea v2. Proyecta un vagón y reutiliza el periódico plegado de T63."""

import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CATALOGO = PROYECTO / "catalogo_objetos"
sys.path[:0] = [str(CATALOGO), *(str(PROYECTO / p) for p in ("nivel_9_fondos", "nivel_11_materiales",
                                                             "nivel_13_interacciones", "nivel_14_efectos"))]

from generar import cargar_modulo
from linea_v2 import Entintador, codificar, cocina, extraer, guardar, leer, plano_fijo, ver_video
from cocina_volumen import GuíasDeCuarto, trasladar
from apoyos_t52 import tira_guion
from ensambles import Caja
from escenas import Lineas
from muebles_estacion import construir, peso as peso_mobiliario, rectangulo
from muebles_recamara import bloque
from muebles_salon import marca
from tela import Tela
from trazo_tinta_digital import Peso

periodico = cargar_modulo("periodico_t63", PROYECTO / "nivel_12_peso_en_movimiento/periodico/generar.py")

ESCALA = 350
CUADRO = (1920, 1080)
FPS, DIBUJOS = 12, 67
PLANO = plano_fijo([-4480, 1650, -950], [-2370, 1110, 10750], 66, CUADRO)
PLANO["semilla"] = 7241
BORDE_ANDEN, FONDO_ANDEN = 0., -6260.
Z_INICIO, Z_FIN = 150., 30000.
VIA_X, RIEL_Y, VIA_ANCHO = 1740., -1110., 1067.
LARGO_VAGON, ANCHO_VAGON, BASE_VAGON, TECHO_VAGON = 16400., 2760., -340., 2510.
CORTE_VAGON = 840.
VELOCIDAD_VAGON, EXPO_VAGON = 20500., 2

# Tiempo, x y z del doblez, aire bajo el papel, giro, guiñada, abertura y flexión.
POSES_PAPEL = np.array([
    (0., -2180, 4640, 0, 0, -22, 174, 0),
    (2.08, -2180, 4640, 0, 0, -22, 174, 0),
    (2.21, -2171, 4530, 9, 26, -21, 146, 7),
    (2.37, -2183, 4310, 142, 94, -26, 103, 11),
    (2.55, -2510, 4040, 375, 217, -39, 84, -9),
    (2.75, -2660, 3850, 573, 352, -58, 107, 9),
    (2.93, -2675, 3650, 481, 461, -47, 89, -14),
    (3.12, -2630, 3480, 325, 600, -22, 115, 8),
    (3.29, -2530, 3330, 138, 699, 4, 122, -7),
    (3.42, -2485, 3230, 0, 724, 15, 159, 2),
    (3.61, -2450, 3160, 0, 724, 22, 169, 0),
    (3.87, -2430, 3090, 0, 721, 25, 175, 0),
    (4.13, -2430, 3050, 0, 720, 25, 176, 0),
    ((DIBUJOS-1)/FPS, -2430, 3050, 0, 720, 25, 176, 0),
])
CURVA_PAPEL = PchipInterpolator(POSES_PAPEL[:, 0], POSES_PAPEL[:, 1:], axis=0)
POSE_FINAL = 4.13
MUEBLES = {
    "expendedora_bebidas": (-5630., 0., 3180.),
    "banca_anden": (-4000., 0., 5270.),
    "letrero_anden": (-3330., 2465., 6160.),
}


def caja(nombre, centro, tamaño):
    return Caja(nombre, np.array(centro)/ESCALA, np.array(tamaño)/ESCALA)


def limites(piezas):
    vertices = np.vstack([p.vertices for p in piezas])*ESCALA
    return np.array([vertices.min(0), vertices.max(0)])


def guia(nombre, caminos):
    segmentos = [par for camino in caminos for par in zip(camino[:-1], camino[1:])]
    return GuíasDeCuarto(nombre, segmentos, ESCALA)


def arquitectura():
    largo = Z_FIN-Z_INICIO
    centro = (Z_FIN+Z_INICIO)/2
    fijas = [
        caja("anden_canto", (-75, -130, centro), (150, 260, largo)),
        caja("anden_muro_bajo", (-120, -686, centro), (190, 852, largo)),
        caja("anden_cubierta", (-3350, 3166, centro), (5450, 105, largo)),
        caja("anden_pared", (FONDO_ANDEN-75, 1510, centro), (150, 3020, largo)),
    ]
    for i, z in enumerate((2150, 6160, 10200, 14240, 18280, 22320, 26360)):
        fijas.extend((
            caja(f"anden_viga_{i}", (-3440, 3048, z), (5480, 156, 155)),
            bloque(f"anden_columna_{i}", (-1305, 1490, z), (176, 2980, 182), 9, ESCALA),
            bloque(f"anden_zapata_{i}", (-1305, 64, z), (264, 128, 266), 9, ESCALA),
            caja(f"anden_luminaria_{i}", (-3550, 2944, z), (1130, 55, 126)),
        ))
    piso = [[(x, .4, Z_INICIO), (x, .4, Z_FIN)] for x in (-5400, -4210, -2970, -1750)]
    for z in np.arange(1330, Z_FIN, 1130):
        piso.append([(FONDO_ANDEN, .35, z), (-1110, .35, z)])
    franja = [[(x, 1.25, Z_INICIO), (x, 1.25, Z_FIN)] for x in (-1070, -1005, -725)]
    relieves = []
    for z in np.arange(650, 23000, 445):
        franja.append([(-1070, 1.3, z), (-725, 1.3, z)])
        for x, dz in ((-953, 72), (-835, 72), (-953, 248), (-835, 248)):
            relieves.append([(x-12, 2, z+dz-9), (x+12, 2, z+dz+7)])
    vias, durmientes = [], []
    for centro_via in (VIA_X, 4810.):
        for carril in (-VIA_ANCHO/2, VIA_ANCHO/2):
            for dx, y in ((-31, 0), (31, 0), (31, -37)):
                x = centro_via+carril+dx
                vias.append([(x, RIEL_Y+y, Z_INICIO), (x, RIEL_Y+y, 46000)])
        for z in np.arange(750, Z_FIN, 790):
            durmientes.append([(centro_via-940, RIEL_Y-56, z), (centro_via+940, RIEL_Y-56, z)])
            durmientes.append([(centro_via-920, RIEL_Y-56, z+165), (centro_via+920, RIEL_Y-56, z+165)])
    pared = [[(FONDO_ANDEN+.8, y, Z_INICIO), (FONDO_ANDEN+.8, y, Z_FIN)]
             for y in (152, 1030, 2180, 2820)]
    for z in (3900, 7990, 11970, 15980, 19980, 23910, 27990):
        pared.append([(FONDO_ANDEN+.9, 153, z), (FONDO_ANDEN+.9, 2819, z)])
    techo = [[(x, 3112.9, Z_INICIO), (x, 3112.9, Z_FIN)] for x in (-5450, -4020, -2610, -1150)]
    cerca = [[(6670, y, 3800), (6670, y, Z_FIN+6000)] for y in (-340, 360, 925)]
    for z in np.arange(5100, Z_FIN+5300, 2020):
        cerca.append([(6670, -360, z), (6670, 945, z)])
    catenaria = [[(VIA_X, 4070, 1400), (VIA_X, 4070, 40000)]]
    for z in (9930, 20500, 32000):
        catenaria.extend(([(5190, -915, z), (5190, 4760, z)],
                          [(5190, 4760, z), (VIA_X-1090, 4220, z)],
                          [(VIA_X, 4070, z), (VIA_X, 4370, z)]))
    horizonte = [[(-6690, 1720, 38000), (-5720, 1720, 38000), (-4900, 2190, 38000),
                  (-3280, 2160, 38000), (-2440, 1620, 38000), (-860, 1620, 38000)],
                 [(-860, 1620, 38000), (-860, 1140, 38000), (6270, 1140, 38000),
                  (6270, 1920, 38000), (8900, 1920, 38000), (10250, 1370, 38000)]]
    extras = [guia(nombre, lineas) for nombre, lineas in (
        ("piso_estacion", piso), ("franja", franja), ("puntos_tactiles", relieves),
        ("rieles", vias), ("durmientes", durmientes), ("lateral", pared),
        ("juntas_techo", techo), ("cerca", cerca), ("catenaria", catenaria), ("horizonte", horizonte))]
    return fijas, extras


def vagon(t):
    frente = 26200.-VELOCIDAD_VAGON*(t-1.)
    cola = frente+LARGO_VAGON
    inicio = max(frente, CORTE_VAGON)
    if cola-inicio < 80.:
        return [], [], frente, False

    ancho = ANCHO_VAGON
    x_lado = VIA_X-ancho/2-.9
    alta = TECHO_VAGON-BASE_VAGON
    detalles = []
    if frente >= CORTE_VAGON:
        z = frente-.9
        for lado in (-1, 1):
            detalles.append(marca(ESCALA, f"faro_{lado}",
                                  rectangulo(VIA_X+lado*906, 509, 255, 167, z, 52), True))
            detalles.append(marca(ESCALA, f"parabrisas_{lado}",
                                  rectangulo(VIA_X+lado*529, 1660, 920, 710, z, 95), True))
        detalles.append(marca(ESCALA, "indicador", rectangulo(VIA_X, 2220, 582, 136, z, 35), True))
        detalles.append(marca(ESCALA, "junquillo", [(VIA_X-1100, 333, z), (VIA_X+1100, 333, z)]))
        detalles.append(marca(ESCALA, "canto_cabina",
                              [(x_lado, 96, frente+174), (x_lado, 2270, frente+174)]))

    # Ventanas y puertas montadas en la misma caja 3D. Se simplifican cerca del paso.
    def lateral(nombre, z, y, w, h, radio):
        puntos = [(x_lado, py, pz) for pz, py, _ in rectangulo(z, y, w, h, 0., radio)]
        detalles.append(marca(ESCALA, nombre, puntos, True))

    termina = cola-180
    for i, delta in enumerate((1410, 4710, 8190, 11620, 15030)):
        z = frente+delta
        if z-640 <= inicio:
            continue
        lateral(f"puerta_{i}", z, 1100, 1215, 2140, 105)
        detalles.append(marca(ESCALA, f"junta_puerta_{i}", [(x_lado, 46, z), (x_lado, 2154, z)]))
        if frente > 3350:
            for lado in (-1, 1):
                lateral(f"vidrio_puerta_{i}_{lado}", z+lado*290, 1490, 379, 653, 65)
    for i, delta in enumerate((3020, 6460, 9910, 13310)):
        z = frente+delta
        if z-858 > inicio:
            lateral(f"ventana_{i}", z, 1530, 1650, 810, 111)
    for i, y in enumerate((127, 236, 986)):
        detalles.append(marca(ESCALA, f"filete_{i}", [(x_lado, y, inicio+135), (x_lado, y, termina)]))
    piezas = [bloque("vagon_casco", (VIA_X, BASE_VAGON+alta/2, (inicio+cola)/2),
                      (ancho, alta, cola-inicio), min(138, (cola-inicio)*.22), ESCALA, detalles)]
    extras = []
    if .98 < t < 3.03:
        rng = np.random.default_rng(7262+round(t*FPS))
        tramos = []
        for i, y in enumerate((-65, 102, 336, 592, 759, 1185, 1945, 2203, 2415, 2542, 2605)):
            z = np.clip(frente+1150+i*1060+rng.uniform(-610, 1100), inicio+380, cola-40)
            largo = rng.uniform(680, 3200)
            tramos.append([(x_lado-25, y, z), (x_lado-25, y, min(z+largo, cola+2380))])
        extras.append(guia("velocidad", tramos))
    return piezas, extras, frente, frente < CORTE_VAGON


def puntos_papel(t):
    x, z, altura, giro, inclinacion, abierta, flexion = CURVA_PAPEL(t)
    matriz = Rotation.from_euler("xy", [giro, inclinacion], degrees=True)
    puntos = matriz.apply(periodico.plegar(periodico.U, periodico.V, abierta, flexion).reshape(-1, 3))
    traslado = np.array([x, altura-puntos[:, 1].min(), z])
    return puntos+traslado, matriz, traslado, abierta, flexion


def papel(t):
    puntos, giro, traslado, abertura, flexion = puntos_papel(t)
    detalles = []
    for nombre, uv in periodico.MARCAS:
        u, v = np.asarray(uv).T
        local = periodico.plegar(u, v, abertura, flexion)
        detalles.append(marca(ESCALA, nombre, giro.apply(local)+traslado))
    pieza = Tela("periodico", puntos.reshape(*periodico.U.shape, 3), detalles, ESCALA)
    aire = []
    if 2.19 < t < 3.35:
        f = np.clip((t-2.19)/1.16, 0, 1)
        u = np.linspace(0, 1, 13)
        for i, (x, y, z) in enumerate(((250, 194, 30), (-242, 155, 190),
                                       (224, 113, 410), (448, 206, 355), (-358, 276, 580))):
            largo = (280+72*i)*np.sin(np.pi*f)**.57
            curva = np.column_stack((x+u*(45-18*i), y+60*f-29*np.sin(np.pi*u), z+largo*u))
            aire.append(marca(ESCALA, f"rafaga_{i}", curva+traslado*np.array([1., .24, 1.])))
    return pieza, [Lineas("cuarto_rafaga", aire)] if aire else []


def peso(nombre, linea, tamaño):
    if nombre.startswith(("expendedora_", "banca_", "letrero_")):
        return peso_mobiliario(nombre, linea, tamaño)
    if nombre == "periodico":
        return periodico.peso(nombre, linea, tamaño)
    if nombre == "vagon_casco":
        etiqueta = linea.extra["nombre"]
        silueta = etiqueta.startswith("silueta")
        primario = silueta or etiqueta.startswith(("puerta_", "parabrisas"))
        return Peso(3.05 if silueta else 1.88 if primario else 1.19, not primario, .30)
    perfiles = {"cuarto_velocidad": (2.8, .74), "cuarto_rafaga": (1.73, .52),
                "cuarto_franja": (1.08, .06), "cuarto_puntos_tactiles": (.81, .17),
                "cuarto_rieles": (1.28, .10), "cuarto_durmientes": (.91, .07),
                "cuarto_piso_estacion": (.75, .09), "cuarto_cerca": (.8, .08)}
    grosor, afinado = perfiles.get(nombre, (1.26, .13))
    return Peso(grosor, nombre.startswith("cuarto_") or tamaño < 150, afinado)


class Estacion:
    def __init__(self):
        self.fijas, self.extras = arquitectura()
        self.mobiliario = {}
        for nombre, lugar in MUEBLES.items():
            guion = leer(CATALOGO / nombre / "guion.json")
            piezas, _ = construir(guion, ESCALA)
            piezas = [trasladar(p, np.array(lugar)/ESCALA, "") for p in piezas]
            self.fijas.extend(piezas)
            self.mobiliario[nombre] = limites(piezas)
        obstaculos = [limites([p]) for p in self.fijas
                      if p.pieza.nombre.startswith(("anden_columna_", "anden_zapata_"))]
        self.obstaculos = np.array([*self.mobiliario.values(), *obstaculos])
        self.vista = cocina.Vista(PLANO, 0, ESCALA)

    def proyectar(self, mm):
        ancho, alto = CUADRO
        return self.vista.proyectar(np.asarray(mm)/ESCALA)*ancho/cocina.v.LADO-[0, (ancho-alto)/2]

    def medir(self):
        tiempos = np.unique(np.r_[np.linspace(0, (DIBUJOS-1)/FPS, (DIBUJOS-1)*20+1), POSES_PAPEL[:, 0]])
        if (np.diff(CURVA_PAPEL(tiempos)[:, 1]) > 1e-7).any():
            raise ValueError("El periódico retrocede a contraviento en el eje de las vías.")
        minimo_ancho_tren = VIA_X-ANCHO_VAGON/2
        cortes = [(x, y, CORTE_VAGON) for x in (minimo_ancho_tren, VIA_X+ANCHO_VAGON/2)
                  for y in (BASE_VAGON, TECHO_VAGON)]
        margen_corte = self.proyectar(cortes)[:, 0].min()-CUADRO[0]
        if minimo_ancho_tren <= BORDE_ANDEN or margen_corte <= 0:
            raise ValueError("El vagón invade el andén o se ve su corte detrás del encuadre.")
        mesa = []
        for t in tiempos:
            puntos, _, _, _, _ = puntos_papel(t)
            bajo, alto = puntos.min(0), puntos.max(0)
            separacion = np.maximum(self.obstaculos[:, 0]-alto, bajo-self.obstaculos[:, 1]).max(1).min()
            margen_papel = min(bajo[0]-FONDO_ANDEN, BORDE_ANDEN-alto[0], bajo[2]-Z_INICIO, Z_FIN-alto[2])
            pantalla = self.proyectar(puntos)
            borde = np.min([pantalla.min(0), np.array(CUADRO)-pantalla.max(0)])
            if min(separacion, margen_papel, borde) <= 0 or bajo[1] < -1e-7:
                raise ValueError(f"Periódico en {t:.3f} s: piso {bajo[1]:.1f} mm, obstáculos {separacion:.1f} mm, "
                                 f"borde del andén {margen_papel:.1f} mm, encuadre {borde:.1f} px.")
            mesa.append([float(k) for k in (t, bajo[1], BORDE_ANDEN-alto[0], separacion, borde)])
        puntos_inicio, _, traslado_inicio, _, _ = puntos_papel(0.)
        puntos_fin, _, traslado_fin, _, _ = puntos_papel(POSE_FINAL)
        grosor_apoyado = [float(np.ptp(puntos[:, 1])) for puntos in (puntos_inicio, puntos_fin)]
        if max(grosor_apoyado) > 26.:
            raise ValueError("El periódico debe empezar y quedar tendido.")
        piso = {nombre: float(caja[0, 1]) for nombre, caja in self.mobiliario.items()
                if nombre != "letrero_anden"}
        if max(abs(y) for y in piso.values()) > 1e-7:
            raise ValueError("Un mueble no apoya en el andén.")
        y_colgante = float(self.mobiliario["letrero_anden"][1, 1])
        if not 2970. <= y_colgante <= 3126.:
            raise ValueError("El letrero queda separado de su viga.")
        datos = np.array(mesa)
        return dict(instantes=len(mesa), cruces=0, holgura_tren_anden_mm=minimo_ancho_tren,
                    corte_de_vagon_fuera_del_visor_px=float(margen_corte), rapidez_tren_mm_s=VELOCIDAD_VAGON,
                    altura_borde_inferior_papel_mm=float(datos[:, 1].max()),
                    separacion_minima_papel_franja_mm=float(datos[:, 2].min()-1070),
                    holgura_minima_obstaculos_mm=float(datos[:, 3].min()),
                    margen_minimo_papel_encuadre_px=float(datos[:, 4].min()),
                    recorrido_papel_z_mm=float(traslado_inicio[2]-traslado_fin[2]),
                    alto_papel_apoyado_mm=grosor_apoyado,
                    papel_apoyo_inicial_y_final_mm=[float(puntos_inicio[:, 1].min()),
                                                    float(puntos_fin[:, 1].min())],
                    alturas_apoyos_muebles_mm=piso, altura_colgantes_mm=y_colgante,
                    columnas=["s", "altura_minima_papel_mm", "borde_anden_mm", "obstaculos_mm", "encuadre_px"],
                    muestras=mesa)

    def dibujar(self, mano, i=None):
        if i is None:
            foto, r = mano.dibujar(self.fijas, PLANO, True, self.extras, escala=ESCALA, pesos=peso)
        else:
            t = i/FPS
            t_vagon = (i//EXPO_VAGON*EXPO_VAGON)/FPS
            tren, velocidad, frente, recorte = vagon(t_vagon)
            hoja, aire = papel(t)
            foto, r = mano.dibujar([*self.fijas, *tren, hoja], PLANO, True,
                                   [*self.extras, *velocidad, *aire], escala=ESCALA, pesos=peso)
            r.update(t=t, pose_vagon=t_vagon, frente_vagon_mm=frente, recorte=recorte)
        r.pop("trazos")
        if r["desacuerdos"] or not r["comparaciones"]:
            raise ValueError(f"Falló la comprobación de visibilidad en el dibujo {i}.")
        return foto, r


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modos = cli.add_mutually_exclusive_group()
    modos.add_argument("--medir", action="store_true")
    modos.add_argument("--fondo", action="store_true")
    modos.add_argument("--previa", nargs="+", type=int)
    args = cli.parse_args()
    cocina.torch.set_num_threads(3)
    estacion = Estacion()
    contacto = estacion.medir()
    print({k: v for k, v in contacto.items() if k not in ("muestras", "columnas")}, flush=True)
    if args.medir:
        return

    mano = Entintador()
    if args.previa:
        for i in args.previa:
            foto, datos = estacion.dibujar(mano, i)
            foto.save(AQUI / f".previa_{i:02}.png")
            print(i, datos, flush=True)
        return

    fondo, datos_fondo = estacion.dibujar(mano)
    esenciales = {"expendedora_cuerpo", "banca_respaldo_0", "letrero_caja", "cuarto_franja", "cuarto_rieles"}
    if not esenciales <= datos_fondo["guias"].keys():
        raise ValueError(f"Faltan en el encuadre {esenciales-datos_fondo['guias'].keys()}.")
    if args.fondo:
        fondo.convert("L").save(AQUI / "anden.png")
        print(datos_fondo, flush=True)
        return

    registros = []
    ultimo = None
    ultima_clave = None
    indices = [0, 18, 24, 28, 32, 36, 41, 63]
    with TemporaryDirectory(prefix=".estacion_", dir=AQUI) as tmp:
        salida = Path(tmp)
        fondo.convert("L").save(salida / "anden.png")

        def dibujar(i):
            nonlocal ultimo, ultima_clave
            t = i/FPS
            t_vagon = (i//EXPO_VAGON*EXPO_VAGON)/FPS
            sale = 1.+(26200.+LARGO_VAGON-CORTE_VAGON+80.)/VELOCIDAD_VAGON
            clave = (t_vagon if t_vagon < sale else None, float(np.clip(t, 2.08, POSE_FINAL)))
            nuevo = clave != ultima_clave
            if nuevo:
                ultimo = estacion.dibujar(mano, i)
                ultima_clave = clave
            foto, r = ultimo
            registros.append(dict(r, t=t, dibujo=i, comparaciones=r["comparaciones"] if nuevo else 0))
            return foto

        video = salida / "estacion.mp4"
        codificar(video, CUADRO, DIBUJOS, FPS, dibujar)
        prueba = ver_video(video, *CUADRO, 2*FPS, DIBUJOS)
        visibles = [r for r in registros if r["guias"].get("vagon_casco")]
        velocidad = [r["dibujo"] for r in registros if r["guias"].get("cuarto_velocidad")]
        rafagas = [r["dibujo"] for r in registros if r["guias"].get("cuarto_rafaga")]
        poses = sorted({r["pose_vagon"] for r in visibles})
        if (not 3 <= len(poses) < len(visibles) or not velocidad or not rafagas
                or not all(r["guias"].get("periodico") for r in registros)
                or not registros[0]["guias"].get("cuarto_rieles")
                or visibles[-1]["dibujo"] >= DIBUJOS-1
                or contacto["separacion_minima_papel_franja_mm"] <= 0):
            raise ValueError("No se lee la secuencia completa del paso, la ráfaga y el apoyo final.")
        tira_guion(salida / "tira.png", extraer(video, indices, 480, 270), indices, FPS)
        datos = dict(plano=PLANO, fondo=datos_fondo, video=prueba, contacto=contacto,
                     poses_tren_s=poses, dibujos_tren_visible=len(visibles), dibujos_velocidad=velocidad,
                     dibujos_rafaga=rafagas, dibujos_periodico=len(registros),
                     dibujos_entintados=sum(r["comparaciones"] > 0 for r in registros),
                     comparaciones=sum(r["comparaciones"] for r in registros), desacuerdos=0,
                     tira_indices=indices, dibujos=registros)
        guardar(salida / "medidas.json", datos)
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)
    print({k: datos[k] for k in ("poses_tren_s", "dibujos_tren_visible", "comparaciones", "desacuerdos")},
          flush=True)


if __name__ == "__main__":
    main()
