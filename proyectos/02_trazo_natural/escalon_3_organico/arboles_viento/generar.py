"""T81. Compara tres copas de árbol bajo la ráfaga de T59."""
from dataclasses import dataclass
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
import torch

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
RAIZ = AQUI.parents[3]
sys.path[:0] = [str(AQUI.parent / "peso"), str(PROYECTO / "nivel_9_fondos"),
                str(PROYECTO / "nivel_13_interacciones"), str(RAIZ / "herramientas")]
from apoyos_t52 import tira_guion
from linea_v2 import codificar, extraer, guardar, ver_video
from movimiento import rafaga
from trazo_director_v6 import Pincel, Taller, td
from trazo_espacio3d import Linea
from trazo_linea_limpia import agrupar_boceto, arco
from trazo_tinta_digital import Peso, perfilar


FPS, DIBUJOS = 12, 49
PANEL, ANCHO, ALTO, SUELO = 640, 1920, 1080, 845
ESCALA_TINTA = 2
ORIGEN_ANCHO = AQUI.parent / "peso/arbol.mp4"
RECORTE_ANCHO = (960, 934, 466, 50)
DESTINO_ANCHO = (580, 564, 30, 305)
TONO_ANCHO = [max(0, round(255 - 1.35 * (255 - p))) for p in range(256)]


@dataclass
class Guia:
    puntos: np.ndarray
    ancho: float
    gris: int
    cerrada: bool = False
    cortina: tuple[float, float, float] | None = None
    aguja: float = 0.0
    cortes: tuple[tuple[float, float], ...] = ()


def curva(puntos, muestras=36):
    puntos = np.asarray(puntos, dtype=float)
    s = arco(puntos)
    return PchipInterpolator(s, puntos)(np.linspace(0, s[-1], muestras))


def normal(puntos):
    tangente = np.gradient(puntos, axis=0)
    return tangente[:, [1, 0]] * [-1, 1] / np.maximum(
        np.linalg.norm(tangente, axis=1, keepdims=True), 1e-9
    )


def madera(puntos, radios, grosor=1.7, gris=52):
    ruta = curva(puntos)
    ancho = np.interp(np.linspace(0, 1, len(ruta)), np.linspace(0, 1, len(radios)), radios)
    borde = normal(ruta) * ancho[:, None]
    contorno = np.vstack((ruta + borde, (ruta - borde)[::-1], ruta[:1] + borde[:1]))
    if ruta[0, 1] == SUELO:
        x = ruta[0, 0]
        contorno[0, 1] = SUELO - 8
        contorno[-2, 1] = SUELO - 10
        raíz = curva([(contorno[-2, 0], SUELO - 10), (x - radios[0] - 12, SUELO),
                      (x - 27, SUELO - 2), (x - 9, SUELO),
                      (x + 7, SUELO - 4), (x + 37, SUELO - 2),
                      (x + radios[0] + 12, SUELO), contorno[0]], 43)
        raíz[raíz[:, 1] >= SUELO - .35, 1] = SUELO
        contorno = np.vstack((contorno[:-2], raíz))
    return Guia(contorno, grosor, gris, True), ruta


def veta(puntos, gris=116, ancho=1.1):
    return Guia(curva(puntos, 20), ancho, gris)


def masa_pino(centro, ancho, alto, lado, rng):
    pasos = 61
    angulo = np.linspace(0, 2 * np.pi, pasos)
    diente = rng.uniform(-.09, .09, pasos)
    diente[1::2] += .09
    radio = 1 + .16 * np.sin(3 * angulo + rng.uniform(0, 5)) + diente
    x = ancho * radio * np.cos(angulo)
    y = alto * radio * np.sin(angulo) + .16 * lado * x
    borde = np.asarray(centro) + np.column_stack((x, y))
    borde[-1] = borde[0]
    inicio = rng.uniform(.61, .70)
    fin = rng.uniform(.80, .90)
    salida = [Guia(borde, 1.4, 82, True, cortes=((inicio, inicio + .045), (fin, fin + .035)))]
    for _ in range(12):
        u, v = rng.uniform(-.70, .70), rng.uniform(-.38, .40)
        pie = np.asarray(centro) + [ancho * u, alto * v]
        largo = rng.uniform(7, 22)
        rumbo = np.array([lado * rng.uniform(.30, .86), rng.uniform(-.89, -.35)])
        for desvio in (-.18, .19):
            punta = pie + largo * (rumbo + [desvio, .35 * desvio])
            salida.append(Guia(curva([pie, (pie + punta) / 2 + [0, -2], punta], 12),
                               1.02, int(rng.integers(86, 152)),
                               aguja=rng.uniform(.7, 1.45)))
    return salida


def construir_pino():
    rng = np.random.default_rng(8105)
    ramas = (
        (635, -171, 47), (607, 145, 63), (570, -127, 46), (555, 211, 63),
        (507, -187, 50), (469, 163, 44), (408, -156, 54), (388, 130, 32),
        (319, -97, 31), (309, 112, 23), (254, -70, 17), (232, 51, 9),
    )
    leña, agujas = [], []
    for y, dx, caída in ramas:
        lado = np.sign(dx)
        grosor = 11 if y > 500 else 7
        rama, ruta = madera([(320, y), (320 + .30 * dx, y + .28 * caída),
                             (320 + .65 * dx, y + .91 * caída),
                             (320 + .83 * dx, y + 1.03 * caída),
                             (320 + dx, y + .93 * caída)], (grosor, grosor * .48, 3, .4), 1.38)
        leña.append(rama)
        punta = ruta[-2] - [0, 10]
        agujas.extend(masa_pino(punta, max(20, abs(dx) * rng.uniform(.24, .32)),
                                rng.uniform(13, 27), lado, rng))
        pie = ruta[rng.integers(16, 23)]
        extremo = pie + [dx * rng.uniform(.13, .22), -rng.uniform(13, 37)]
        leña.append(veta([pie, (pie + extremo) / 2 + [dx * .04, 0], extremo], 88, 1.22))
        agujas.extend(masa_pino(extremo, max(12, abs(dx) * rng.uniform(.12, .21)),
                                rng.uniform(9, 17), lado, rng))

    tronco, _ = madera([(320, SUELO), (326, 820), (328, 730), (325, 665), (323, 553),
                        (316, 454), (320, 362), (317, 273), (325, 200)],
                       (38, 23, 17, 13, 8, 4, 1), 2.05, 48)
    vetas = [
        veta([(304, 833), (314, 807), (316, 762), (314, 723)]),
        veta([(328, 812), (336, 789), (336, 753), (333, 683)]),
        veta([(326, 759), (328, 740), (325, 705)], 91),
        veta([(320, 690), (325, 673), (322, 637)], 128),
        veta([(314, 574), (321, 559), (316, 528), (316, 499)], 126),
    ]
    corona = masa_pino((325, 208), 29, 27, 1, rng)
    apoyos = tronco.puntos[tronco.puntos[:, 1] == SUELO]
    return leña + [tronco] + vetas + agujas + corona, apoyos


def hoja_sauce(pie, rumbo, largo):
    x = np.array([np.cos(rumbo), np.sin(rumbo)]) * largo
    y = x[[1, 0]] * [-1, 1] * .12
    return curva([pie, pie + .30 * x + y, pie + .63 * x + .64 * y, pie + x,
                  pie + .59 * x - .62 * y, pie + .27 * x - .78 * y, pie], 25)


def construir_sauce():
    rng = np.random.default_rng(8121)
    ramas = (
        (530, (107, 455), 17), (508, (169, 351), 20), (475, (239, 282), 21),
        (489, (354, 257), 20), (530, (445, 330), 22), (551, (515, 416), 17),
    )
    leña, cortinas, puntas = [], [], []
    for y, (x, altura), radio in ramas:
        dx = x - 321
        estructura, eje = madera([(321, y), (321 + .31 * dx, y - .52 * (y - altura)),
                                   (321 + .72 * dx, altura + 12), (x, altura)],
                                  (radio, .67 * radio, .28 * radio, .4), 1.5)
        leña.append(estructura)
        for i in range(4):
            pie = eje[16 + i * 6]
            largo = min(SUELO - 56 - pie[1], rng.uniform(245, 480) + i * 14)
            lado = np.sign(dx)
            alcance = lado * rng.uniform(17, 56)
            u = np.linspace(0, 1, 56)
            columna = pie[1], largo, rng.uniform(.02, .30)
            x_rama = pie[0] + alcance * (1 - np.exp(-4.4 * u)) + 9 * np.sin(6 * u + i) * u
            y_rama = pie[1] + largo * (.30 * u + .70 * u ** 1.55)
            guía = np.column_stack((x_rama, y_rama))
            puntas.append((guía[-1], columna))
            gris = int(rng.integers(70, 137))
            cortinas.append(Guia(guía, rng.uniform(1.05, 1.75), gris, cortina=columna))
            posiciones = np.linspace(2, 53, 17) + rng.uniform(-1.7, 1.7, 17)
            for j, n in enumerate(posiciones.astype(int)):
                signo = (-1) ** (i + j)
                rumbo = np.pi / 2 + signo * rng.uniform(.35, 1.34)
                longitud = rng.uniform(12, 30) * (1 - .24 * n / 55)
                hoja = hoja_sauce(guía[n], rumbo, longitud)
                cortinas.append(Guia(hoja, rng.uniform(.82, 1.27), gris + 11,
                                     True, cortina=columna))

    tronco, _ = madera([(321, SUELO), (318, 816), (327, 732), (313, 670),
                        (307, 601), (319, 541), (321, 465), (325, 433)],
                       (45, 38, 30, 27, 23, 11, 2), 2.15, 43)
    vetas = [
        veta([(313, 831), (306, 796), (310, 755), (306, 710), (296, 671)], 91, 1.65),
        veta([(333, 824), (328, 805), (335, 759), (335, 734), (331, 693)], 85, 1.45),
        veta([(287, 827), (289, 803), (284, 779), (292, 738)], 108, 1.25),
        veta([(314, 690), (308, 663), (316, 615), (326, 582), (328, 546)], 97, 1.27),
        veta([(319, 639), (327, 620), (331, 592)], 122),
    ]
    apoyos = tronco.puntos[tronco.puntos[:, 1] == SUELO]
    return leña + [tronco] + vetas + cortinas, apoyos, puntas


def preparar(guias, taller, semilla):
    lineas = []
    for i, guia in enumerate(guias):
        xy = guia.puntos
        xyz = np.column_stack(((xy - [320, SUELO]) / [320, SUELO], np.zeros(len(xy))))
        # Las curvas cerradas conservan un solo perfil de tinta en la unión.
        lineas.append(Linea("contorno", "elipse" if guia.cerrada else "silueta", xy,
                            xyz, guia.cerrada, extra={"nombre": str(i)}))
    pincel = Pincel()
    pieza = td.Pieza("arbol", "cilindro", 1., 1., 1.)
    plan, lado = pincel.planear_escena(taller, [(pieza, lineas)], semilla)
    boceto, cuenta = taller.dibujar(plan, lado, semilla + 5000)
    pincel.ajustar_dibujo(boceto, plan, lado)
    gestos = agrupar_boceto(plan, boceto)
    preparados = []
    for guia, linea in zip(guias, lineas, strict=True):
        curva_tinta, ancho = perfilar(linea, gestos[pieza.nombre, linea.extra["nombre"]],
                                    Peso(guia.ancho, not guia.cerrada, .14), 1.,
                                    (np.zeros(3), np.ones(3)), np.array([.65, -.45, 0.]))
        # La pincelada se prepara una vez. El viento mueve la misma tinta en todos los cuadros.
        xy = curva_tinta[::2]
        radios = ancho[::2] / 2
        if len(curva_tinta) % 2 == 0:
            xy = np.vstack((xy, curva_tinta[-1]))
            radios = np.r_[radios, ancho[-1] / 2]
        preparados.append((guia, xy, radios, arco(xy) / arco(xy)[-1]))
    return preparados, {k: int(cuenta[k]) for k in ("trazos", "por_la_mano")}


def mover(xy, t, especie, cortina=None):
    x, y = xy.T
    h = np.clip((SUELO - y) / 660, 0, 1.2)
    if especie == "pino":
        dx = 7 * h ** 1.8 * rafaga(t - .08)
        dx += 4 * h * np.abs(x - 320) / 230 * rafaga(t - .19)
        return xy + np.column_stack((dx, -.15 * dx))

    dx = 16 * h ** 1.65 * rafaga(t - .11)
    dy = -.16 * dx
    if cortina is not None:
        origen, largo, demora = cortina
        u = np.clip((y - origen) / largo, 0, 1.12)
        cola = (34 + .066 * largo) * u ** 1.45 * rafaga(t - demora - .48 * u)
        cola += 9 * u ** 2 * rafaga(t - demora - .53 * u) * np.sin(2 * np.pi * (1.4 * t - .58 * u))
        dx, dy = dx + cola, dy - .16 * np.abs(cola)
    return xy + np.column_stack((dx, dy))


def temblor_aguja(t, marca, u):
    return 6.6 * marca * u ** 1.6 * rafaga(t - .20) * np.sin(2 * np.pi * (3.5 * t + marca))


def pintar(guias, especie, t):
    ss = ESCALA_TINTA
    lienzo = Image.new("L", (PANEL * ss, ALTO * ss), 255)
    tinta = ImageDraw.Draw(lienzo)
    for guia, xy, radios, u in guias:
        pts = mover(xy, t, especie, guia.cortina)
        if guia.aguja:
            pulso = temblor_aguja(t, guia.aguja, u)
            pts += np.column_stack((pulso, -.42 * pulso))
        lado = normal(pts) * radios[:, None]
        if guia.cerrada:
            tinta.polygon(list(map(tuple, pts * ss)), fill=255)
        intervalos = tuple(np.searchsorted(u, guia.cortes).ravel())
        limites = (0, *intervalos, len(pts))
        for inicio, fin in zip(limites[::2], limites[1::2], strict=True):
            r = slice(inicio, fin)
            borde = np.vstack((pts[r] + lado[r], (pts[r] - lado[r])[::-1])) * ss
            tinta.polygon(list(map(tuple, borde)), fill=guia.gris)
    return lienzo.resize((PANEL, ALTO), Image.Resampling.LANCZOS)


def poses_hoja_ancha():
    w, h, *_ = DESTINO_ANCHO
    filtro = rf"select=not(mod(n\,2)),crop={':'.join(map(str, RECORTE_ANCHO))},scale={w}:{h}:flags=lanczos"
    bruto = subprocess.check_output(["ffmpeg", "-v", "error", "-threads", "2", "-i",
                                    str(ORIGEN_ANCHO), "-vf", filtro, "-fps_mode", "passthrough",
                                    "-pix_fmt", "gray", "-threads", "1", "-f", "rawvideo", "-"])
    if len(bruto) != DIBUJOS * w * h:
        raise ValueError("El árbol de T59 debe tener 49 dibujos.")
    return np.frombuffer(bruto, dtype=np.uint8).reshape(DIBUJOS, h, w)


def tarjeta():
    foto = Image.new("L", (ANCHO, ALTO), 255)
    tinta = ImageDraw.Draw(foto)
    tinta.text((960, 143), "La misma ráfaga", fill=48, font=ImageFont.truetype("arial.ttf", 46), anchor="mm")
    for j, texto in enumerate(("Pino", "Árbol de hoja ancha", "Sauce")):
        x = PANEL * j
        tinta.text((x + PANEL // 2, 944), texto, fill=57,
                   font=ImageFont.truetype("arial.ttf", 27), anchor="mm")
        for puntos in (((108, 849), (176, 845), (211, 846)), ((396, 846), (444, 841), (507, 843)),
                       ((218, 860), (272, 859)), ((381, 861), (407, 860))):
            tinta.line([(x + a, b) for a, b in puntos], fill=181, width=2)
    return foto


def componer(plantilla, paneles):
    cuadro = plantilla.copy()
    for j, panel in enumerate(paneles):
        recorte = panel.crop((0, 172, PANEL, 892))
        máscara = recorte.point(lambda gris: 255 - gris)
        cuadro.paste(0, (j * PANEL, 172), máscara)
    return cuadro


def centro_x(panel):
    # Se pesa la tinta por oscuridad en la parte superior, fuera del piso y los rótulos.
    tinta = 255 - np.asarray(panel, dtype=np.float64)[172:650]
    return float(tinta.sum(axis=0) @ np.arange(panel.width) / tinta.sum())


def explorar(pino, apoyos_pino, sauce, apoyos_sauce, puntas):
    tiempos = np.linspace(0, (DIBUJOS-1)/FPS, 193)
    pino_puntas = [guia.aguja for guia in pino if guia.aguja]
    cuantificar = {especie: [] for especie in ("pino", "sauce")}
    for t in tiempos:
        desplazamientos = [abs(temblor_aguja(t, marca, 1.)) for marca in pino_puntas]
        extremos = [mover(punto[None, :], t, "sauce", cortina)[0] - punto
                    for punto, cortina in puntas]
        cuantificar["pino"].append(float(max(desplazamientos)))
        cuantificar["sauce"].append(float(max(abs(delta[0]) for delta in extremos)))
    suelo = {}
    for especie, guias, apoyos in (("pino", pino, apoyos_pino), ("sauce", sauce, apoyos_sauce)):
        deriva = max(np.abs(mover(apoyos, t, especie) - apoyos).max() for t in tiempos)
        madera_y_follaje = max(mover(g.puntos, t, especie, g.cortina)[:, 1].max()
                               for t in tiempos for g in guias)
        suelo[especie] = dict(deriva_apoyos_px=float(deriva),
                             mayor_y_guia_px=float(madera_y_follaje))
        if deriva != 0 or madera_y_follaje > SUELO + 3:
            raise ValueError(f"Se desplazó el apoyo o se cruzó el suelo de {especie}.")
    return dict(instantes=len(tiempos), suelo_y_px=SUELO, apoyos=suelo,
                temblor_local_pino_px=max(cuantificar["pino"]),
                desplazamiento_punta_sauce_px=max(cuantificar["sauce"]))


def main():
    torch.set_num_threads(3)
    pino, apoyos_pino = construir_pino()
    sauce, apoyos_sauce, puntas = construir_sauce()
    medidas = explorar(pino, apoyos_pino, sauce, apoyos_sauce, puntas)
    taller = Taller()
    tinta_pino, trazos_pino = preparar(pino, taller, 8105)
    tinta_sauce, trazos_sauce = preparar(sauce, taller, 8121)
    ancha = poses_hoja_ancha()
    plantilla = tarjeta()
    centros = []
    _, _, x, y = DESTINO_ANCHO

    def fotograma(i):
        t = i / FPS
        centro = Image.new("L", (PANEL, ALTO), 255)
        centro.paste(Image.fromarray(ancha[i]).point(TONO_ANCHO), (x, y))
        paneles = (pintar(tinta_pino, "pino", t), centro, pintar(tinta_sauce, "sauce", t))
        centros.append([centro_x(panel) for panel in paneles])
        return componer(plantilla, paneles)

    with TemporaryDirectory(prefix=".t81_", dir=AQUI) as temporal:
        salida = Path(temporal)
        video = salida / "arboles_viento.mp4"
        codificar(video, (ANCHO, ALTO), DIBUJOS, FPS, fotograma)
        verificacion = ver_video(video, ANCHO, ALTO, FPS * 2, DIBUJOS)
        indices = [0, 9, 14, 19, 23, 27, 34, 48]
        fotos = extraer(video, indices, ANCHO, ALTO)
        fotos[3].convert("L").save(salida / "arboles_viento.png")
        tira_guion(salida / "tira.png", fotos, indices, FPS)
        delta = np.asarray(centros) - centros[0]
        nombres = ("pino", "hoja_ancha", "sauce")
        movimiento = {nombre: dict(max_abs_px=float(np.abs(col).max()),
                                  pico_s=int(np.argmax(np.abs(col))) / FPS,
                                  residuo_final_px=float(col[-1]))
                      for nombre, col in zip(nombres, delta.T, strict=True)}
        if movimiento["pino"]["max_abs_px"] >= min(movimiento[n]["max_abs_px"] for n in nombres[1:]):
            raise ValueError(f"El pino debe ser el más firme: {movimiento}")
        guardar(salida / "medidas.json", dict(
            video=verificacion, viento=T59_RAFAGA, tiempos_dibujo_s=[i/FPS for i in range(DIBUJOS)],
            mano=taller.mano, trazos={"pino": trazos_pino, "sauce": trazos_sauce},
            controles=medidas, centros_superiores=movimiento, centro_x_px=centros,
            arbol_hoja_ancha=dict(recorte=RECORTE_ANCHO, destino=DESTINO_ANCHO)))
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)


T59_RAFAGA = "peso/movimiento.py::rafaga(t), la misma entrada de viento en los tres dibujos."


if __name__ == "__main__":
    main()
