"""La misma caída en tres planos, con una taza abollada y vidrio en seis piezas."""
import argparse
from functools import lru_cache
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
sys.path[:0] = [str(AQUI), str(AQUI.parent), str(PROYECTO / "nivel_11_materiales")]

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial.transform import Rotation

from apoyos import instantes
from cama import ESCALA, Entintador, bloque, cocina, guardar, leer, plano_fijo
from cocina_volumen import GuíasDeCuarto
from libro_y_papel import mover
from linea_v2 import codificar, extraer
from modelos import asa, fragmentos, vaso
from trazo_tinta_digital import Peso
from video_linea import ver_video

FPS = 12
CUADRO = (1920, 1080)
N = 50
MESA_Y = 730.
MESA_X = -148.
G = 9810.
T_GOLPE = 1.25
T_CAER = T_GOLPE-np.sqrt(2*MESA_Y/G)
X_LIBRE = -52.
X_GOLPE = X_LIBRE+265*(T_GOLPE-T_CAER)
NOMBRES = {"plastico": "Plástico", "vidrio": "Vidrio", "metal": "Metal"}
RESTITUCION = {"plastico": (.48, .56), "metal": (.22, .43)}
T_MUESTRA = (5, 14, 16, 18, 24, N-1)
GIRO_PLASTICO_RADIO = 46.
PLASTICO_RUEDA_S = 1.24
PLASTICO_AVANZA_MM = 151.


def giro(eje, angulo):
    return Rotation.from_euler(eje, angulo).as_matrix().T


def parabola(t, v):
    return max(0., t*(v-G*t/2))


def rebotes(material):
    v, t = np.sqrt(2*G*MESA_Y), 0.
    arcos = []
    for e in RESTITUCION[material]:
        v *= e
        arcos.append((t, v, t+2*v/G))
        t += 2*v/G
    return arcos


def descenso(t):
    if t < T_CAER:
        u = np.clip((t-.25)/(T_CAER-.25), 0, 1)
        return -257+205*u**1.48, MESA_Y
    d = min(t-T_CAER, T_GOLPE-T_CAER)
    return X_LIBRE+265*d, max(0., MESA_Y-G*d*d/2)


def pose(piezas, matriz, x, z, apoyo):
    vertices = [p.vertices @ matriz*ESCALA for p in piezas]
    y = apoyo-min(v[:, 1].min() for v in vertices)
    return [(p, matriz, (x, y, z), v+np.array([x, y, z])) for p, v in zip(piezas, vertices, strict=True)]


def cocina_reducida():
    z = 35.
    muebles = [bloque("cocina_tablero", [MESA_X-381, MESA_Y-18, z], [762, 36, 610], 9, ESCALA)]
    for i, (x, zz) in enumerate(((-198, -210), (-198, 294), (-816, -210), (-816, 294))):
        muebles.append(bloque(f"cocina_pata_{i}", [x, 347, zz], [48, 694, 51], 5, ESCALA))
    lado = 780
    guias = [[(-1300, y, lado), (1600, y, lado)] for y in (0, 85, 106)]
    for zz in (-950, -600, -250, 100, 450):
        guias.append([(-1400, 0, zz), (1400, 0, zz)])
    for x in range(-1460, 1760, 302):
        guias.append([(x, 0, -1150), (x, 0, lado)])
    guias += [[(x, 106, lado), (x, 490, lado)] for x in range(-1330, 1670, 280)]
    guias += [[(-1300, 340, lado), (1650, 340, lado)]]
    return muebles, [GuíasDeCuarto("cocina", guias, ESCALA)]


def encuadre(cuadro=CUADRO):
    return dict(plano_fijo([490, 870, -1745], [25, 389, 22], 55, cuadro), semilla=6269)


class Prueba:
    def __init__(self):
        self.objetos = {m: [vaso(m)] for m in NOMBRES}
        self.telones, self.guias = cocina_reducida()
        guion = leer(PROYECTO / "catalogo_objetos/taza/guion.json")
        self.objetos["metal"].append(asa(guion))
        self.vidrios = fragmentos()

    @lru_cache(maxsize=24)
    def lata(self, golpe):
        return [vaso("metal", golpe), self.objetos["metal"][1]]

    def figura(self, material, t):
        tiempo = t-T_GOLPE
        if material == "vidrio" and tiempo >= 0:
            piezas = []
            for i, (p, centro, direccion) in enumerate(self.vidrios):
                amplitud = (85, 124, 159, 93, 173, 48)[i]
                fraccion = np.clip(tiempo/(.49+.07*i), 0, 1)
                avance = amplitud*np.sin(fraccion*np.pi/2)
                x, z = centro[[0, 2]]+(avance+14)*np.array([np.cos(direccion), np.sin(direccion)])
                v = (640, 530, 830, 440, 745, 289)[i]
                y = max(centro[1]-25, 0)*max(0, 1-tiempo/.14)+parabola(tiempo, v)
                siguiente = tiempo-2*v/G
                if siguiente >= 0:
                    y += parabola(siguiente, .33*v)
                if i < 5:
                    normal = np.array([np.cos(direccion), 0., np.sin(direccion)])
                    eje = np.cross(normal, [0., 1., 0.])
                    vuelco = Rotation.from_rotvec(eje*(fraccion*np.pi/2)).as_matrix().T
                    matriz = vuelco @ giro("y", (i-2)*.25*fraccion)
                else:
                    matriz = giro("y", -.2*fraccion) @ giro("x", .35*np.sin(np.pi*fraccion))
                piezas.extend(pose([p], matriz, X_GOLPE+x, z, y))
            return piezas, 0.

        x, y = descenso(t)
        angulo = np.clip((t-T_CAER)/(T_GOLPE-T_CAER), 0, 1)
        if material == "plastico":
            cabeceo = .46*angulo**1.5
        else:
            cabeceo = .13*angulo
        matriz = giro("x", cabeceo)
        piezas = self.objetos[material]
        if tiempo >= 0:
            curvas = rebotes(material)
            y = sum(parabola(tiempo-inicio, v) for inicio, v, _ in curvas if tiempo >= inicio)
            asentado = curvas[-1][-1]
            if material == "plastico":
                hasta_rodar = min(tiempo, asentado)
                u = np.clip((tiempo-asentado)/PLASTICO_RUEDA_S, 0, 1)
                rodado = PLASTICO_AVANZA_MM*(1-(1-u)**2)
                x = X_GOLPE+2*PLASTICO_AVANZA_MM/PLASTICO_RUEDA_S*hasta_rodar+rodado
                angulo = np.clip(tiempo/asentado, 0, 1)
                matriz = giro("y", -rodado/GIRO_PLASTICO_RADIO) @ giro("x", .46+(np.pi/2-.50)*angulo**1.2)
            else:
                u = np.clip(tiempo/.53, 0, 1)
                x = X_GOLPE+65*(1-(1-u)**2)
                matriz = giro("x", .13*(1-u)) @ giro("y", -.15*u)
                piezas = self.lata(float(min(1., tiempo/.07)*11))
        return pose(piezas, matriz, x, 0., y), y

    def medir(self):
        muestras = {}
        muebles = [(p.vertices.min(0)*ESCALA, p.vertices.max(0)*ESCALA) for p in self.telones]
        vista = cocina.Vista(encuadre(), 0, ESCALA)
        ancho, alto = CUADRO
        banda = (ancho-alto)/2
        for m in NOMBRES:
            extra = [T_CAER, T_GOLPE]
            if m in RESTITUCION:
                extra += [T_GOLPE+inicio+v/G for inicio, v, _ in rebotes(m)]
            filas = []
            for t in instantes((N-1)/FPS, extra):
                ps, _ = self.figura(m, t)
                vertices = np.vstack([p[3] for p in ps])
                menor = float(vertices[:, 1].min())
                limites = [(v.min(0), v.max(0)) for _, _, _, v in ps]
                margen_mesa = min(float(np.maximum(a-d, c-b).max())
                                  for a, b in limites for c, d in muebles)
                px = vista.proyectar(vertices/ESCALA)*ancho/cocina.v.LADO-[0, banda]
                margen_cuadro = min(float(px.min()), float((np.array([ancho, alto])-px).min()))
                filas.append([t, menor, margen_mesa, margen_cuadro])
            a = np.asarray(filas)
            alzas = [float(min(p[3][:, 1].min() for p in self.figura(m, T_GOLPE+inicio+v/G)[0]))
                     for inicio, v, _ in rebotes(m)] if m in RESTITUCION else []
            salida = dict(instantes=len(filas), bajo_piso=int((a[:, 1] < -1e-7).sum()),
                          cruce_con_tablero=int((a[:, 2] < -1e-7).sum()), rebotes_mm=alzas,
                          margen_cuadro_min_px=float(a[:, 3].min()),
                          columnas=["tiempo_s", "margen_piso_mm", "margen_mesa_mm", "margen_cuadro_px"],
                          datos=filas)
            muestras[m] = salida
        muestras["vidrio"]["piezas_sobre_el_piso_al_final"] = len(self.figura("vidrio", (N-1)/FPS)[0])
        muestras["vidrio"]["alturas_max_piezas_mm"] = [
            float(max(self.figura("vidrio", T_GOLPE+t)[0][i][3][:, 1].min() for t in np.arange(121)/240))
            for i in range(len(self.vidrios))]
        normal = self.objetos["metal"][0].vertices
        abollado = self.lata(11.)[0].vertices
        muestras["metal"]["abolladura_max_mm"] = float(np.linalg.norm((normal-abollado)*ESCALA, axis=1).max())
        muestras["plastico"]["rodado_mm"] = PLASTICO_AVANZA_MM
        muestras["plastico"]["rodado_giro_grados"] = np.degrees(PLASTICO_AVANZA_MM/GIRO_PLASTICO_RADIO)
        return muestras


def pesos(nombre, linea, tamaño):
    g = linea.extra["nombre"]
    if nombre.startswith("cuarto_"):
        return Peso(.64, True, .12)
    if g.startswith(("junta", "reflejo", "nervio", "pliegue")):
        return Peso(1.30 if g.startswith(("junta_borde_roto", "pliegue_golpe")) else .93, True, .22)
    if nombre.startswith("vidrio_"):
        return Peso(1.81, False, .27)
    return Peso(1.80 if nombre.startswith("cocina_") else 2.31, False, .27)


def tira(ruta, fotos):
    w, h, separacion = 400, 225, 9
    columnas = len(T_MUESTRA)
    hoja = Image.new("RGB", (w*columnas+separacion*(columnas-1), len(NOMBRES)*(h+45)), "white")
    draw = ImageDraw.Draw(hoja)
    fuente = ImageFont.truetype("arial.ttf", 20)
    for fila, nombre in enumerate(NOMBRES.values()):
        for c, t in enumerate(T_MUESTRA):
            x, y = c*(w+separacion), fila*(h+45)
            hoja.paste(fotos[fila*columnas+c].resize((w, h), Image.Resampling.LANCZOS), (x, y+28))
            draw.text((x+8, y+3), f"{nombre} · {t/FPS:.2f} s", font=fuente, fill="#292929")
    hoja.save(ruta)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    opciones = ap.add_mutually_exclusive_group()
    opciones.add_argument("--previa", action="store_true")
    opciones.add_argument("--medir", action="store_true")
    args = ap.parse_args()
    cocina.torch.set_num_threads(2)
    prueba = Prueba()
    medidas = prueba.medir()
    print({k: {a: b for a, b in m.items() if a != "datos"} for k, m in medidas.items()}, flush=True)
    if any(m["bajo_piso"] or m["cruce_con_tablero"] for m in medidas.values()):
        raise ValueError("Una forma cruza el piso o la zona del tablero.")
    if min(m["margen_cuadro_min_px"] for m in medidas.values()) < 16:
        raise ValueError("Una forma queda demasiado cerca del borde de la cámara.")
    if args.medir:
        return
    mano = Entintador()
    cuadro = (1280, 720) if args.previa else CUADRO
    camara = encuadre(cuadro)
    indices = tuple(j*N+i for j in range(len(NOMBRES)) for i in T_MUESTRA)
    registros = []

    @lru_cache(maxsize=3)
    def dibujar(material, t):
        partes, _ = prueba.figura(material, t)
        piezas = [mover(p, m, np.array(traslado)) for p, m, traslado, _ in partes]
        imagen, registro = mano.dibujar([*prueba.telones, *piezas], camara, True, prueba.guias, pesos=pesos)
        return imagen, (registro["comparaciones"], registro["desacuerdos"])

    def foto(i):
        j, i = divmod(i, N)
        t = 0. if i/FPS <= .25 else min(i/FPS, 3.17)
        imagen, registro = dibujar(tuple(NOMBRES)[j], t)
        registros.append(registro)
        return imagen

    if args.previa:
        tira(AQUI / "previa.png", [foto(i) for i in indices])
        return
    with TemporaryDirectory(dir=AQUI, prefix=".vasos_") as temp:
        tmp = Path(temp)
        ruta = tmp / "tres_vasos.mp4"
        codificar(ruta, CUADRO, N*len(NOMBRES), FPS, foto)
        metadatos = ver_video(ruta, *CUADRO, 2*FPS, N*len(NOMBRES))
        comparaciones, desacuerdos = map(sum, zip(*registros))
        guardar(tmp / "medidas.json", dict(contactos=medidas, video=metadatos, comparaciones=comparaciones,
                                           desacuerdos=desacuerdos, impacto_s=T_GOLPE, tira_dibujos=indices))
        tira(tmp / "tira.png", extraer(ruta, indices, 380, 214))
        for archivo in tmp.iterdir():
            archivo.replace(AQUI / archivo.name)
    print(metadatos, comparaciones, desacuerdos, flush=True)


if __name__ == "__main__":
    main()
