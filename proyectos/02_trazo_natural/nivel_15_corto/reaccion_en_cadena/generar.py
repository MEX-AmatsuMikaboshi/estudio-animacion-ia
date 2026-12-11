"""Guion gráfico, contacto y rodaje de Reacción en cadena en la cocina."""
import argparse
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parents[1]
CATALOGO = BASE / "catalogo_objetos"
sys.path[:0] = [str(BASE / "nivel_9_fondos"), str(BASE / "nivel_12_peso_en_movimiento/tres_vasos"),
                str(BASE / "nivel_12_peso_en_movimiento"), str(BASE / "nivel_11_materiales")]

from linea_v2 import Entintador, codificar, cocina, extraer, guardar, leer, plano_fijo, tira, ver_video
from actualizar_fondos import peso_fondo
from cocina_volumen import GuíasDeCuarto, caja_redonda, cocina_nueva, cuarto
from construir_cocina import Cocina, limites
from libro_y_papel import mover
from modelos import vaso
from trazo_tinta_digital import Peso


def importar(nombre, ruta):
    spec = spec_from_file_location(nombre, BASE / ruta)
    modulo = module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


calle = importar("calle_t44", "nivel_10_escenas/calle_balon/generar.py")

ESCALA = 350
CUADRO = (1920, 1080)
FPS = 12
GOLPE_BALON = 4.
GOLPE_VASO = 4.50
CAIDA = 5.18
GOLPE_REFRI = 11.50
REPOSO = 12.08
RECORRIDO_SILLA = 170.
TIEMPO_SILLA = 1.
GRAVEDAD = 9810.

PLANOS = (
    ("pasillo", "El pasillo de la cocina", "El balón entra a la izquierda.", 0, 42, 27,
     ([-150, 1510, -3650], [-405, 545, 240], 54)),
    ("golpe", "El golpe", "El balón toca la pata y retrocede.", 42, 54, 48,
     ([-820, 470, -1260], [-530, 215, -5], 46)),
    ("vuelco", "El vuelco", "La silla alcanza el vaso y el vaso cae.", 54, 93, 59,
     ([-60, 400, -1290], [100, 211, 45], 43)),
    ("rueda", "Hacia el refrigerador", "El vaso rueda y toca el costado.", 93, 147, 138,
     ([295, 475, -1510], [525, 255, 5], 44)),
    ("silencio", "Silencio", "Todo queda quieto.", 147, 189, 163,
     ([55, 1040, -2970], [-38, 470, 175], 54)),
)


def limitar(t):
    return float(np.clip(t, 0., 1.))


def silla_mm(t):
    u = limitar((t-GOLPE_BALON)/TIEMPO_SILLA)
    return RECORRIDO_SILLA * u*(2-u)


def giro_vaso(t):
    vuelco = limitar((t-GOLPE_VASO)/(CAIDA-GOLPE_VASO))
    giro = limitar((t-CAIDA)/(GOLPE_REFRI-CAIDA))
    retroceso = limitar((t-GOLPE_REFRI)/(REPOSO-GOLPE_REFRI))
    guiñada = -51 + 51 * limitar(vuelco + (t-CAIDA)*1.15)
    inclinacion = -89.5*vuelco**1.43
    rotacion = 15.7*giro*(2-giro)-.39*retroceso*(2-retroceso)
    r = Rotation.from_euler("y", guiñada, degrees=True) * Rotation.from_euler("x", inclinacion, degrees=True)
    return (r * Rotation.from_euler("y", rotacion)).as_matrix().T


def peso(nombre, linea, tam):
    if nombre.startswith("silla_accion"):
        return Peso(2.05, False, .15)
    if nombre.startswith("plastico"):
        es_detalle = linea.extra["nombre"].startswith(("junta_", "nervio_"))
        return Peso(1.65 if es_detalle else 2.7, es_detalle, .18)
    if nombre == "balon":
        return calle.peso(nombre, linea, tam)
    return peso_fondo(nombre, linea, tam)


class Rodaje:
    def __init__(self):
        def catalogo(nombre):
            return leer(CATALOGO / nombre / "guion.json")

        plano = leer(BASE / "nivel_9_fondos/cocina/plano.json")
        plano.update(refrigerador_xz=[1190, 110], ficus_xz=[-2140, 830], sillas=[])
        self.mueble_xz = plano["mueble_xz"]
        cocina_fija = cocina_nueva(plano, CATALOGO)
        grupos = ("refrigerador", "estufa", "mueble", "fregadero", "ficus")
        self.fijas = [p for grupo in grupos for p in cocina_fija.grupos[grupo][0]]
        self.fondo = [cuarto(plano, ESCALA)]
        # Juntas a la misma escala y sobre el mismo suelo de la cocina.
        juntas = [[(-2900, 0, z), (2200, 0, z)] for z in (-1050, -630, -210, 210, 630)]
        self.fondo.append(GuíasDeCuarto("piso_cocina", juntas, ESCALA))

        silla_raw = Cocina.cajas_del_catalogo(cocina_fija, "silla_barrotes", "silla_accion", (-335, 130), 0.)
        self.cajas_silla = np.asarray([limites([p], ESCALA) for p in silla_raw])
        self.silla = [caja_redonda(p, 3, ESCALA) for p in silla_raw]
        id_patas = [i for i, p in enumerate(silla_raw) if p.pieza.nombre.endswith(("pata_frente_i", "pata_frente_d"))]
        izq, der = self.cajas_silla[id_patas]
        self.z = float(izq[:, 2].mean())
        self.radio = catalogo("balon")["parametros"]["radio"]
        self.balon = calle.Balon(self.radio)
        self.entrada = -1920.
        self.x_golpe = float(izq[0, 0]-self.radio)

        self.vaso = vaso("plastico")
        self.vaso_local = self.vaso.vertices*ESCALA
        self.x_vaso = float(der[1, 0]+silla_mm(GOLPE_VASO)-min((self.vaso_local @ giro_vaso(GOLPE_VASO))[:, 0]))
        soporte, = [p for p in self.fijas if p.pieza.nombre == "refrigerador_frigo_lado_izq"]
        self.refri = limites([soporte], ESCALA)
        self.x_fin = float(self.refri[0, 0])
        self.pata_derecha = der
        self.cajas_fijas = [(p.pieza.nombre, limites([p], ESCALA)) for p in self.fijas]
        self.mano = None

    def centro_balon(self, t):
        antes = limitar((t-.70)/(GOLPE_BALON-.70))
        retroceso = limitar((t-GOLPE_BALON)/.64)
        if t <= GOLPE_BALON:
            x = self.entrada + (self.x_golpe-self.entrada)*antes*(1.13-.13*antes)
        else:
            x = self.x_golpe - 84*retroceso*(2-retroceso)
        return np.array([x, self.radio, self.z])

    def pose_vaso(self, t):
        giro = giro_vaso(t)
        forma = self.vaso_local @ giro
        u = limitar((t-GOLPE_VASO)/(CAIDA-GOLPE_VASO))
        avance = limitar((t-CAIDA)/(GOLPE_REFRI-CAIDA))
        retroceso = limitar((t-GOLPE_REFRI)/(REPOSO-GOLPE_REFRI))
        if t < CAIDA:
            x = self.x_vaso + 183*u
        else:
            llegada = self.x_fin - forma[:, 0].max()
            x = self.x_vaso + 183 + (llegada-self.x_vaso-183)*avance*(1.62-.62*avance)
            x -= 19*retroceso*(2-retroceso)
        dt = t-CAIDA
        vuelo = max(0., dt*(775-GRAVEDAD*dt/2)) if dt >= 0 else 0.
        delta = np.array([x, vuelo-forma[:, 1].min(), self.z-48*u])
        return giro, delta, forma+delta, vuelo

    def medir(self):
        tiempos = np.unique(np.r_[np.linspace(0, PLANOS[-1][4]/FPS, 12*PLANOS[-1][4]+1),
                                 GOLPE_BALON, GOLPE_VASO, CAIDA, GOLPE_REFRI, REPOSO])
        distancias = []
        min_fijas = float("inf")
        for t in tiempos:
            balon = self.centro_balon(t)
            silla = self.cajas_silla+[silla_mm(t), 0., 0.]
            _, _, puntos, aire = self.pose_vaso(t)
            vaso_caja = np.array([puntos.min(0), puntos.max(0)])
            cerca = np.clip(balon, silla[:, 0], silla[:, 1])
            d_bs = np.linalg.norm(cerca-balon, axis=1).min()-self.radio
            # Cotas conservadoras con separación comprobada hacia el pasillo.
            d_sv = vaso_caja[0, 0]-(self.pata_derecha[1, 0]+silla_mm(t))
            d_vr = self.x_fin-vaso_caja[1, 0]
            distancias.append([d_bs, d_sv, d_vr, balon[1]-self.radio, silla[:, 0, 1].min(),
                               vaso_caja[0, 1], aire])
            envolventes = [np.stack((balon-self.radio, balon+self.radio)), *silla, vaso_caja]
            for nombre, caja_fija in self.cajas_fijas:
                if nombre == "refrigerador_frigo_lado_izq":
                    continue
                for caja in envolventes:
                    margen = np.maximum(caja_fija[0]-caja[1], caja[0]-caja_fija[1]).max()
                    min_fijas = min(min_fijas, float(margen))
        d = np.asarray(distancias)
        contactos = {}
        for j, (nombre, t) in enumerate((("balón_silla", GOLPE_BALON), ("silla_vaso", GOLPE_VASO),
                                         ("vaso_refrigerador", GOLPE_REFRI))):
            contactos[nombre] = dict(tiempo_s=t, distancia_mm=float(d[tiempos == t, j][0]),
                                      menor_mm=float(d[:, j].min()))
        if d[:, :6].min() < -1e-6 or min_fijas < -1e-6 or any(abs(c["distancia_mm"]) > 1e-6 for c in contactos.values()):
            raise ValueError(dict(contactos=contactos, apoyos=d[:, 3:6].min(axis=0), margen_fijas=min_fijas))
        _, _, vaso_con_silla, _ = self.pose_vaso(GOLPE_VASO)
        punto_silla = min(vaso_con_silla, key=lambda q: q[0])
        if not np.all((punto_silla[1:] >= self.pata_derecha[0, 1:]+3)
                      & (punto_silla[1:] <= self.pata_derecha[1, 1:]-3)):
            raise ValueError("El vaso debe contactar la zona plana de la pata.")
        _, _, impacto, _ = self.pose_vaso(GOLPE_REFRI)
        punto = max(impacto, key=lambda q: q[0])
        if not np.all((punto[1:] >= self.refri[0, 1:]) & (punto[1:] <= self.refri[1, 1:])):
            raise ValueError("El vaso debe contactar la cara del refrigerador dentro de sus bordes.")
        return dict(instantes=len(tiempos), contactos=contactos, deslizamiento_silla_mm=RECORRIDO_SILLA,
                    retroceso_balon_mm=84., retroceso_vaso_mm=19., vaso_rebote_mm=float(d[:, 6].max()),
                    menor_separacion_fondo_mm=min_fijas, menor_apoyo_mm=d[:, 3:6].min(axis=0).tolist(),
                    punto_silla_vaso_mm=punto_silla.tolist(), punto_vaso_refrigerador_mm=punto.tolist())

    def dibujar(self, toma, i, cuadro):
        if self.mano is None:
            self.mano = Entintador()
        t = i/FPS
        ojo, mira, campo = PLANOS[toma][-1]
        plano = dict(plano_fijo(ojo, mira, campo, cuadro), semilla=6800+toma, mueble_xz=self.mueble_xz)
        centro = self.centro_balon(t)
        distancia = centro[0]-self.entrada
        self.balon.posar(dict(centro_mm=centro, giro_rad=distancia/self.radio))
        # En la cocina el balón avanza sobre X, así que el giro se hace alrededor de Z.
        costuras = np.asarray(self.balon.costuras)
        eje = Rotation.from_rotvec([0., 0., -distancia/self.radio])
        self.balon.aristas = eje.apply(costuras.reshape(-1, 3)).reshape(costuras.shape)+centro/ESCALA
        silla = [mover(p, np.eye(3), np.array([silla_mm(t), 0., 0.])) for p in self.silla]
        giro, delta, _, vuelo = self.pose_vaso(t)
        recipiente = mover(self.vaso, giro, delta)
        x, _, z = centro
        apoyos = [[(x-48, 0, z-33), (x+42, 0, z-39)], [(x-24, 0, z-49), (x+28, 0, z-52)]]
        x, _, z = delta
        if vuelo < 8:
            apoyos += [[(x-24, 0, z-24), (x+43, 0, z-30)]]
        extras = [*self.fondo, GuíasDeCuarto("apoyos_cocina", apoyos, ESCALA)]
        return self.mano.dibujar([*self.fijas, *silla, self.balon, recipiente], plano, True, extras, pesos=peso)


def guion(rodaje):
    w, h = 600, 337
    papel = Image.new("RGB", (1880, 891), "white")
    d = ImageDraw.Draw(papel)
    fuente = cocina.v.td._fuente
    d.text((24, 20), "Reacción en cadena en la cocina", fill="#151515", font=fuente(34))
    for j, (_, titulo, accion, inicio, fin, testigo, _) in enumerate(PLANOS):
        x, y = 24+(j % 3)*620, 77+(j//3)*403
        foto, datos = rodaje.dibujar(j, testigo, (960, 540))
        if datos["desacuerdos"]:
            raise ValueError(datos["desacuerdos"])
        papel.paste(foto.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        d.rectangle((x, y, x+w-1, y+h-1), outline="#999")
        d.text((x+1, y+h+6), titulo, fill="#212121", font=fuente(22))
        d.text((x+w-2, y+h+9), f"{inicio/FPS:g}–{fin/FPS:g} s", anchor="rt", fill="#444", font=fuente(17))
        d.text((x+1, y+h+36), accion, fill="#404040", font=fuente(17))
    papel.save(AQUI / "guion_grafico.png")


def exposicion(toma, i):
    if toma == 4:
        return PLANOS[toma][3]
    if toma == 0 and i < 9:
        return 0
    if 44 <= i <= 68 or 135 <= i <= 145:
        return i
    return i - ((i-PLANOS[toma][3]) % 2)


def rodar_plano(rodaje, toma, carpeta):
    nombre, _, _, inicio, fin, _, _ = PLANOS[toma]
    ruta = carpeta / f"{nombre}.mp4"
    informe = carpeta / f"{nombre}.json"
    if ruta.is_file() and informe.is_file():
        return ruta, leer(informe)
    ultima, foto, registros = None, None, []

    def dibujar(j):
        nonlocal ultima, foto
        i = exposicion(toma, j+inicio)
        if i != ultima:
            foto, datos = rodaje.dibujar(toma, i, CUADRO)
            registros.append(datos["comparaciones"])
            if datos["desacuerdos"]:
                raise ValueError(f"Desacuerdo de visibilidad en el dibujo {i}.")
            ultima = i
        return foto

    with TemporaryDirectory(dir=carpeta, prefix=".render_") as temporal:
        provisional = Path(temporal) / ruta.name
        codificar(provisional, CUADRO, fin-inicio, FPS, dibujar)
        video = ver_video(provisional, *CUADRO, 2*FPS, fin-inicio)
        provisional.replace(ruta)
    resumen = dict(planos=nombre, dibujos_distintos=len(registros), comparaciones=sum(registros), video=video)
    guardar(informe, resumen)
    return ruta, resumen


def hacer_tiras(video_final, salida):
    for nombre, titulo, _, inicio, fin, testigo, _ in PLANOS:
        if nombre == "vuelco":
            # El apoyo y el punto alto del rebote caben entre dos muestras regulares.
            indices = [inicio, testigo, round(CAIDA*FPS), round((CAIDA+775/GRAVEDAD)*FPS), 78, fin-1]
        else:
            indices = sorted({inicio, testigo, fin-1, *np.linspace(inicio+1, fin-2, 4).round().astype(int)})
        fotos = extraer(video_final, indices, ancho=310, alto=174)
        tira(salida / f"tira_{nombre}.png", [(titulo, fotos)], indices, FPS)


def video(rodaje, medidas):
    version = sha256(Path(__file__).read_bytes()).hexdigest()[:12]
    carpeta = AQUI / f".planos_{version}"
    carpeta.mkdir(exist_ok=True)
    archivos, resumen = zip(*(rodar_plano(rodaje, j, carpeta) for j in range(len(PLANOS))), strict=True)
    lista = carpeta / "orden.txt"
    lista.write_text("".join(f"file '{p.name}'\n" for p in archivos), encoding="utf-8")
    with TemporaryDirectory(dir=AQUI, prefix=".montaje_") as temporal:
        tmp = Path(temporal)
        final = tmp / "reaccion_en_cadena.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(lista),
                        "-c:v", "copy", "-movflags", "+faststart", str(final)], check=True)
        medidas.update(planos=resumen, video=ver_video(final, *CUADRO, 2*FPS, PLANOS[-1][4]))
        hacer_tiras(final, tmp)
        guardar(tmp / "medidas.json", medidas)
        for p in tmp.iterdir():
            p.replace(AQUI / p.name)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--guion", action="store_true", help="Guarda el guion gráfico sin rodar el corto.")
    cli.add_argument("--medidas", action="store_true", help="Comprueba la coreografía sin dibujar.")
    args = cli.parse_args()
    cocina.torch.set_num_threads(2)
    rodaje = Rodaje()
    medidas = rodaje.medir()
    print(medidas, flush=True)
    guardar(AQUI / "contactos.json", medidas)
    if not args.medidas:
        guion(rodaje)
    if not args.guion and not args.medidas:
        video(rodaje, medidas)


if __name__ == "__main__":
    main()
