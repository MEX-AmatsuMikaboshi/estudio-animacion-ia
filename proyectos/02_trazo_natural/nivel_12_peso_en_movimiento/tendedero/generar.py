"""Tendedero en línea v2. Las tres prendas reciben la misma ráfaga."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy.interpolate import PchipInterpolator

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
for carpeta in ("nivel_9_fondos", "catalogo_objetos", "nivel_13_interacciones",
                "nivel_11_materiales", "nivel_4_3d/escena_permanencia"):
    sys.path.insert(0, str(PROYECTO / carpeta))
from linea_v2 import Entintador, cocina, codificar, extraer, guardar, plano_fijo, ver_video
from cocina_volumen import GuíasDeCuarto
from apoyos_t52 import tira_guion
from ensambles import Superficie
from muebles_recamara import bloque
from muebles_salon import marca
from tela import Tela, caras_de_malla, dobladillo
from trazo_tinta_digital import Peso

ESCALA = 350
EXTREMO = 1660.
ALTURA = 1880.
RADIO_CUERDA = 4.
TENSION = 88.
PESO_TRAMO = .00045
CUADRO = (1920, 1080)
FPS = 12
DIBUJOS = 65
PLANO = plano_fijo([1090, 1370, -4165], [0, 1010, 60], 54, CUADRO)
CLAVES = (0., .35, .64, 1.06, 1.51, 1.91, 2.38, 2.77, 3.21, 3.74, 4.46)
RAFAGA = PchipInterpolator(CLAVES, (0., 0., .32, 1., .54, .27, .68, .38, .13, 0., 0.))


@dataclass(frozen=True)
class Prenda:
    nombre: str
    izquierda: float
    ancho: float
    largo: float
    pinzas: tuple
    peso: float
    avance: float
    demora: float
    onda: float
    pliegue: float

    def x(self, u):
        return self.izquierda+self.ancho*u


PRENDAS = (
    Prenda("sabana", -1455, 871, 987, (.077, .921), 4.2, 310., .21, .34, 28.),
    Prenda("toalla", -420, 692, 701, (.085, .902), 9.4, 83., .49, .62, 16.),
    Prenda("camisa", 472, 860, 692, (.247, .753), 3.8, 148., .31, .44, 14.),
)
PINZAS = [(p.x(u), p.peso/2) for p in PRENDAS for u in p.pinzas]
HOMBROS = PchipInterpolator([0, .061, .247, .339, .425, .507, .591, .664, .753, .956, 1],
                              [103, 96, 0, 8, 36, 75, 38, 8, 0, 103, 115])
BAJO_CAMISA = PchipInterpolator([0, .047, .182, .209, .228, .250, .38, .64, .751, .777, .798, .82, .956, 1],
                                 [309, 327, 342, 349, 427, 674, 692, 676, 685, 421, 356, 347, 324, 301])


def cuerda_y(x, carga=True):
    u = np.asarray(x)+EXTREMO
    largo = 2*EXTREMO
    vertical = .5*PESO_TRAMO*u*(u-largo)
    if carga:
        for posicion, peso in PINZAS:
            a = posicion+EXTREMO
            vertical = vertical+peso*(np.maximum(0., u-a)-u*(largo-a)/largo)
    return ALTURA+vertical/TENSION


def cuerda():
    x = np.unique(np.r_[np.linspace(-EXTREMO, EXTREMO, 62), [p for p, _ in PINZAS]])
    xyz = np.column_stack((x, cuerda_y(x), np.zeros_like(x)))
    tangente = np.gradient(xyz, x, axis=0)
    radial = np.cross(tangente, [0, 0, 1.])
    radial /= np.linalg.norm(radial, axis=1)[:, None]
    a = np.arange(12)*np.pi/6
    z = np.asarray([0., 0., 1.])
    aros = xyz[:, None]+RADIO_CUERDA*(radial[:, None]*np.sin(a)[None, :, None]
                                       +z*np.cos(a)[None, :, None])
    aros = np.concatenate((np.repeat(xyz[:1, None], len(a), axis=1), aros,
                           np.repeat(xyz[-1:, None], len(a), axis=1)))
    return Superficie("cuerda", aros/ESCALA)


def malla(p, t):
    u = np.unique(np.r_[np.linspace(0, 1, 25), p.pinzas])
    if p.nombre == "camisa":
        u = np.unique(np.r_[u, BAJO_CAMISA.x, HOMBROS.x])
    v = np.linspace(0, 1, 17)[:, None]
    x0 = p.x(u)
    y0 = cuerda_y(x0)-10
    fase = 2*np.pi*(2.65*u+.35*v) + .68*np.sin(5.17*u+.73)
    bajada = p.largo + 13*np.sin(5.1*u+.45) + 7*np.cos(11.3*u)
    if p.nombre == "camisa":
        hombro = HOMBROS(u)
        bajada = BAJO_CAMISA(u)-hombro
        y0 -= hombro
    # El borde sujeto conserva exactamente las coordenadas de reposo.
    tiempo = t-(p.demora+p.onda*v)
    viento = RAFAGA(np.clip(tiempo, CLAVES[0], CLAVES[-1]))
    if p.nombre == "toalla":
        viento = sum(RAFAGA(np.clip(tiempo+d, CLAVES[0], CLAVES[-1]))
                     for d in (-.16, 0., .16))/3
    vaiven = 2*np.pi*(1.7*tiempo-1.25*v-.32*u)
    a = viento*v**1.26
    deriva_lateral = {"sabana": 73, "toalla": 36, "camisa": 0}[p.nombre]
    x = x0+deriva_lateral*a*(1+.22*np.cos(vaiven))
    z = -9+v*(p.pliegue*np.cos(fase)-19)-p.avance*a*(1+.28*np.sin(vaiven))
    alza = p.avance*.47*a*(.88+.30*np.cos(vaiven+.48))
    y = y0-v*bajada+alza
    if p.nombre == "camisa":
        # Las mangas son más cortas: se reserva caída entre filas donde termina la axila.
        paso = np.maximum(-np.diff(y, axis=0), .25*np.diff(v, axis=0)*bajada)
        y = np.vstack((y[:1], y[:1]-np.cumsum(paso, axis=0)))
    return np.stack((x, y, z), axis=-1)


def guias_prenda(p, puntos):
    filas, columnas = puntos.shape[:2]

    def detalle(nombre, xyz, avanzar=.48):
        return marca(ESCALA, nombre, xyz-[0, 0, avanzar])

    guias = [dobladillo(puntos, ESCALA, .31 if p.nombre == "toalla" else .21)]
    if p.nombre == "camisa":
        centro = columnas//2
        guias.append(detalle("junta_cuello", .79*puntos[0, centro-6:centro+7]+.21*puntos[1, centro-6:centro+7]))
        guias.append(detalle("junta_botonera", puntos[2:-1, centro]))
        guias.append(detalle("junta_botonera_lateral", .74*puntos[3:-1, centro]+.26*puntos[3:-1, centro+1]))
        for f in (3, 6, 9, 12):
            x, y, z = puntos[f, centro]
            a = np.arange(9)*2*np.pi/9
            circulo = np.column_stack((x+11+4*np.cos(a), y+4*np.sin(a), np.full_like(a, z-1.8)))
            guias.append(marca(ESCALA, f"boton_{f}", circulo, True))
        for i, j in enumerate((4, columnas-5)):
            guias.append(detalle(f"junta_manga_{i}", puntos[2:-1, j]))
    else:
        centros = (.13, .29, .44, .61, .78, .91)
        for i, u in enumerate(centros):
            inicio = 2+i%3
            filas_pliegue = np.arange(inicio, 14+i%2)
            avance = np.linspace(0, 1, len(filas_pliegue))
            deriva = (1.2 if p.nombre == "sabana" else .48)*(-1)**i
            columna = (columnas-1)*u+deriva*np.sin(np.pi*avance*.71)
            abajo = columna.astype(int)
            f = (columna-abajo)[:, None]
            pliegue = (1-f)*puntos[filas_pliegue, abajo]+f*puntos[filas_pliegue, abajo+1]
            guias.append(detalle(f"pliegue_{i}", pliegue))
        if p.nombre == "toalla":
            for j in (filas-4, filas-3, filas-2):
                guias.append(detalle(f"banda_{j}", puntos[j, 1:-1]))
    return guias


def bajo_camisa(puntos, t):
    """La cara posterior cae por debajo del delantero cuando se abre el bajo."""
    frente = puntos[-4:, 8:-8]
    reves = frente.copy()
    u = np.linspace(0., 1., reves.shape[1])
    v = np.linspace(0., 1., len(reves))[:, None]
    fuerza = RAFAGA(np.clip(t-.58, CLAVES[0], CLAVES[-1]))
    centro = np.sin(np.pi*u)**2
    reves[:, :, 1] -= (5+61*fuerza)*centro*v
    # Ambas mallas comparten las columnas x. En cada columna el trasero
    # queda detrás del máximo de z de la cara delantera, incluso entre filas.
    reves[:, :, 2] = puntos[:, 8:-8, 2].max(0)+11+(6+19*fuerza)*centro*v
    return reves


def patio():
    piezas = []
    for lado in (-1, 1):
        x = lado*EXTREMO
        pistas = [marca(ESCALA, f"veta_{i}", [(x+i, 48, -39.3), (x+i+2, 801, -39.3),
                                             (x+i-1, 1596, -39.3), (x+i+1, 1919, -39.3)])
                  for i in (-12, 11)]
        piezas.append(bloque(f"poste_{lado}", (x, 979, 0), (76, 1958, 78), 8, ESCALA, pistas))
        piezas.append(bloque(f"apoyo_{lado}", (x, 30, 0), (178, 60, 189), 9, ESCALA))
    for i, (x, _) in enumerate(PINZAS):
        y = cuerda_y(x)
        for lado in (-1, 1):
            z = 8.6*lado
            veta = marca(ESCALA, "veta_pinza", [(x-3, y+3, z-4.2), (x-2, y+31, z-4.2),
                                                (x-4, y+53, z-4.2)])
            piezas.append(bloque(f"pinza_{i}_{lado}", (x, y+19, z), (21, 73, 8), 3, ESCALA, [veta]))
        piezas.append(bloque(f"pinza_resorte_{i}", (x, y+12, 0), (18, 10, 24), 3, ESCALA))
    piezas.append(cuerda())

    lineas = [
        GuíasDeCuarto("patio_juntas", [
            *[([x, .2, -1300], [x, .2, 780]) for x in np.arange(-2600, 2601, 520)],
            *[([-2700, .2, z], [2700, .2, z]) for z in (-780, -190, 415)],
        ], ESCALA),
        GuíasDeCuarto("patio_muro", [
            *[([-2900, y, 770], [2900, y, 770]) for y in (5, 69, 663, 706)],
            *[([x, 68, 770], [x, 663, 770]) for x in (-1970, -1060, -320, 394, 1130, 2050)],
        ], ESCALA),
    ]
    return piezas, lineas


def pesos(nombre, linea, tamaño):
    etiqueta = linea.extra["nombre"]
    if nombre.startswith("cuarto_"):
        return Peso(.76, True, .22)
    if nombre == "cuerda":
        return Peso(1.23, False, .08)
    if nombre.startswith("pinza_"):
        return Peso(1.55, False, .22)
    if nombre.startswith(("sabana", "toalla", "camisa")):
        if etiqueta == "borde_tela":
            grosor = {"sabana": 1.70, "toalla": 2.23, "camisa": 1.91, "camisa_reves": 1.12}[nombre]
            return Peso(grosor, nombre == "camisa_reves", .34)
        if etiqueta == "junta_dobladillo" and nombre == "sabana":
            return Peso(.79, True, .42)
        return Peso(1.24 if etiqueta.startswith(("junta_", "banda")) else .93, True, .58)
    return Peso(1.58 if etiqueta.startswith("silueta") else .83, False, .29)


def medir():
    tiempo = np.unique(np.r_[np.linspace(0, (DIBUJOS-1)/FPS, 697), CLAVES])
    k = np.linspace(-EXTREMO, EXTREMO, 5001)
    cuerda_cargada = cuerda_y(k)
    cuerda_libre = cuerda_y(k, False)
    pendiente_maxima = (PESO_TRAMO*EXTREMO+sum(peso for _, peso in PINZAS))/TENSION
    base = {p.nombre: malla(p, 0) for p in PRENDAS}
    datos = []
    for t in tiempo:
        prendas = {p.nombre: malla(p, t) for p in PRENDAS}
        reves = bajo_camisa(prendas["camisa"], t)
        filas = []
        for p in PRENDAS:
            puntos = prendas[p.nombre]
            a, b, c = puntos.reshape(-1, 3)[caras_de_malla(*puntos.shape[:2])].transpose(1, 0, 2)
            area = np.cross(b-a, c-a)[:, 2]
            borde = np.stack((a, b, c), axis=1)
            xs = borde[:, :, 0]
            min_vertical = (cuerda_y(xs)-borde[:, :, 1]).min(1)-pendiente_maxima*np.ptp(xs, axis=1)/2
            error = 0.
            for pinza in p.pinzas:
                i = np.argmin(abs(puntos[0, :, 0]-p.x(pinza)))
                anclaje = np.array([p.x(pinza), cuerda_y(p.x(pinza))-10, -9.])
                error = max(error, float(np.linalg.norm(puntos[0, i]-anclaje)))
            avance = np.max(base[p.nombre][-1, :, 2]-puntos[-1, :, 2])
            filas.append([float(puntos[:, :, 0].min()), float(puntos[:, :, 0].max()),
                          float(min_vertical.min()-RADIO_CUERDA), error, float((-area).min()),
                          float(avance), float(puntos[:, :, 1].min())])
        camisa = prendas["camisa"][:, 8:-8]
        if (not np.array_equal(reves[:, :, 0], camisa[-4:, :, 0])
                or np.min(reves[:, :, 2]-camisa[:, :, 2].max(0)) <= 0):
            raise ValueError("El revés atraviesa el bajo delantero de la camisa.")
        apertura = float((camisa[-1, :, 1]-reves[-1, :, 1]).max())
        datos.append(dict(s=float(t), prendas=filas, abertura_camisa_mm=apertura))
    valores = np.array([d["prendas"] for d in datos])
    distancias = valores[:, 1:, 0]-valores[:, :-1, 1]
    holgura_postes = min(valores[:, 0, 0].min()+EXTREMO-38, EXTREMO-38-valores[:, -1, 1].max())
    if min(distancias.min(), holgura_postes, valores[:, :, 2].min(), valores[:, :, 6].min()) <= 0:
        raise ValueError("Una tela alcanza otra prenda, la cuerda, un poste o el piso.")
    if valores[:, :, 3].max() > 1e-7 or valores[:, :, 4].min() <= 0:
        raise ValueError(f"Anclaje o proyección por prenda: {valores[:, :, 3].max(0), valores[:, :, 4].min(0)}")
    maximos = valores[:, :, 5].argmax(axis=0)
    excursion = valores[maximos, range(len(PRENDAS)), 5]
    ultimos = (valores[:, :, 5] > .10*excursion).sum(0)
    if not np.all(ultimos) or np.any(valores[-1, :, 5] > .10*excursion):
        raise ValueError("Faltan una ráfaga visible o pose de reposo al cierre.")
    regreso = [float(tiempo[np.flatnonzero(valores[:, i, 5] > .10*excursion[i])[-1]+1])
               for i in range(len(PRENDAS))]
    if not excursion[0] > excursion[1] or not regreso[0] < regreso[1]:
        raise ValueError("La toalla debe desplazarse menos y regresar más tarde que la sábana.")
    apertura = [d["abertura_camisa_mm"] for d in datos]
    return dict(instantes=len(datos), flecha_con_carga_mm=float(ALTURA-cuerda_cargada.min()),
                flecha_sola_mm=float(ALTURA-cuerda_libre.min()), separacion_entre_telas_mm=float(distancias.min()),
                holgura_horizontal_minima_tela_poste_mm=float(holgura_postes), holgura_cuerda_cota_inferior_mm=float(valores[:, :, 2].min()),
                error_maximo_pinza_mm=float(valores[:, :, 3].max()), abertura_camisa_mm=[min(apertura), max(apertura)],
                excursion_por_prenda_mm={p.nombre: float(excursion[i]) for i, p in enumerate(PRENDAS)},
                picos_por_prenda_s={p.nombre: float(tiempo[maximos[i]]) for i, p in enumerate(PRENDAS)},
                regreso_al_diez_pct_s={p.nombre: regreso[i] for i, p in enumerate(PRENDAS)},
                orden_prendas=[p.nombre for p in PRENDAS],
                columnas=["x_min_mm", "x_max_mm", "holgura_cuerda_mm", "error_anclaje_mm",
                          "area_doble_min_xy_mm2", "excursion_dobladillo_mm", "altura_minima_mm"],
                muestras=datos)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--medir", action="store_true")
    modo.add_argument("--previa", nargs="+", type=int)
    args = parser.parse_args()
    cocina.torch.set_num_threads(3)
    medidas = medir()
    print({k: v for k, v in medidas.items() if k not in ("muestras", "columnas")}, flush=True)
    if args.medir:
        return
    fijas, extras = patio()
    artista = Entintador()
    registros = []

    def dibujar(i):
        t = i/FPS
        piezas = []
        for p in PRENDAS:
            puntos = malla(p, t)
            piezas.append(Tela(p.nombre, puntos, guias_prenda(p, puntos), ESCALA))
            if p.nombre == "camisa":
                piezas.append(Tela("camisa_reves", bajo_camisa(puntos, t), [], ESCALA))
        imagen, d = artista.dibujar([*fijas, *piezas], PLANO, True, extras, escala=ESCALA, pesos=pesos)
        if d["desacuerdos"] or not all(d["guias"].get(p.nombre) for p in PRENDAS):
            raise ValueError(f"Problema de lectura o visibilidad en dibujo {i}.")
        d.pop("trazos")
        registros.append(dict(d, dibujo=i))
        return imagen

    if args.previa:
        for i in args.previa:
            dibujar(i).convert("L").save(AQUI / f"previa_{i:02d}.png")
        return
    with TemporaryDirectory(dir=AQUI, prefix=".tendedero_") as temporal:
        salida = Path(temporal)

        def guardar_foto(i):
            foto = dibujar(i)
            if i == 17:
                foto.convert("L").save(salida / "tendedero.png")
            return foto

        video = salida / "tendedero.mp4"
        codificar(video, CUADRO, DIBUJOS, FPS, guardar_foto)
        prueba = ver_video(video, *CUADRO, 2*FPS, DIBUJOS)
        indices = [0, 9, 17, 19, 25, 32, 43, 64]
        tira_guion(salida / "tira.png", extraer(video, indices, 480, 270), indices, FPS)
        guardar(salida / "medidas.json", dict(geometria=medidas, video=prueba, plano=PLANO, dibujos=registros,
                tira_indices=indices, comparaciones=sum(d["comparaciones"] for d in registros), desacuerdos=0))
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)


if __name__ == "__main__":
    main()
