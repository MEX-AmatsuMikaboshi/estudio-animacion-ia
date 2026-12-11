"""T61. Caída del libro y arrastre de la mesa en dos planos fijos."""
import argparse
from functools import lru_cache
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "nivel_9_fondos/sala"))
from escena import ALFOMBRA, CUADRO, ESCALA, MESA, SOFA, Entintador, Sala, camara, cocina, guardar, pesos
from apoyos import claves, instantes
from apoyos_t52 import medir_margenes, tira_guion
from linea_v2 import codificar, extraer
from muebles_sala import cojin_asiento, malla_alfombra, patas, ubicacion_asientos
from tela import caras_de_malla
from video_linea import ver_video

FPS = 12
DIBUJOS = 65
CORTE = 31
CAIDA = .75
G = 9810.
ALTURA = 245.
IMPACTO = CAIDA+np.sqrt(2*ALTURA/G)
COMPRESION = claves((0., .08, .24, .40, .57, .79, 1.05), (0., 66., 40., 54., 46., 49., 48.))
T_MESA = (0., .42, .62, .92, 1.24, 1.59, 1.86, 2.10, 2.40)
ARRASTRE = claves(T_MESA, [(0, 0), (0, 0), (34, 0), (151, 42), (316, 110), (392, 125),
                           (412, 111), (412, 99), (412, 101)])
TIRA = (4, 10, 13, 28, 35, 42, 49, 64)


def estado(t):
    aire = max(0., ALTURA-G*max(t-CAIDA, 0.)**2/2)
    baja = float(COMPRESION(t-IMPACTO))
    arrastre, cresta = (float(x) for x in ARRASTRE(t-CORTE/FPS))
    return aire, baja, arrastre, cresta


def altura_en(caras, puntos):
    """Intersección vertical con las caras dibujadas, independiente de la fórmula de altura."""
    a, b, c = caras.transpose(1, 0, 2)
    v, w = (b-a)[:, (0, 2)], (c-a)[:, (0, 2)]
    det = v[:, 0]*w[:, 1]-v[:, 1]*w[:, 0]
    inv = np.divide(1., det, out=np.zeros_like(det), where=abs(det) > 1e-10)
    s = puntos[:, None, :]-a[:, (0, 2)][None, :, :]
    u = (s[:, :, 0]*w[:, 1]-s[:, :, 1]*w[:, 0])*inv
    r = (v[:, 0]*s[:, :, 1]-v[:, 1]*s[:, :, 0])*inv
    dentro = (u >= -1e-9) & (r >= -1e-9) & (u+r <= 1+1e-9) & (abs(det) > 1e-10)
    if not dentro.any(axis=1).all():
        raise ValueError("La huella sale de la malla.")
    y = a[:, 1]+u*(b-a)[:, 1]+r*(c-a)[:, 1]
    return np.where(dentro, y, -np.inf).max(axis=1)


def huella(centro, rx, rz):
    x, z = centro
    return np.array([(x+i, z+j) for i in (-rx, 0, rx) for j in (-rz, 0, rz)])


def medir(sala):
    _, _, w, d = ubicacion_asientos(sala.sofa)
    x, z = sala.libro_xz
    vertices = sala.vertices_libro
    apoyos_libro = huella((x, z), np.ptp(vertices[:, 0])/2, np.ptp(vertices[:, 2])/2)
    r = sala.mesa["pata"]/2
    esp = sala.alfombra["espesor"]

    @lru_cache(maxsize=16)
    def apoyo_libro(baja):
        a = cojin_asiento(x, z, w, d, sala.sofa["nivel_bastidor"], baja, ESCALA, 0)
        return altura_en(a.triangulos*ESCALA, apoyos_libro).max()

    @lru_cache(maxsize=16)
    def apoyo_mesa(arrastre, cresta):
        centros = patas(sala.mesa, (MESA[0]+arrastre, MESA[1]))
        pie = (*centros[2], r) if cresta else None
        malla = malla_alfombra(sala.alfombra, ALFOMBRA, pie, cresta)
        caras = malla.reshape(-1, 3)[caras_de_malla(*malla.shape[:2])]
        # La huella es rectangular. Se incluyen todos los vértices de tela
        # sobre su interior, además de cara, aristas y centro de cada pata.
        niveles = []
        m_x, m_y, m_z = malla.reshape(-1, 3).T
        for px, pz in centros:
            mascara = (abs(m_x-px) <= r+1e-7) & (abs(m_z-pz) <= r+1e-7)
            muestras = altura_en(caras, huella((px, pz), r, r))
            niveles.append(max(float(muestras.max()), float(m_y[mascara].max()) if mascara.any() else 0.))
        return min(esp-np.array(niveles)), float(m_y.min()), float(m_y.max()-esp)

    datos, alturas, bajas, contactos = [], [], [], []
    llaves = (CAIDA, IMPACTO, *[IMPACTO+t for t in (.08, .24, .40, .57, .79, 1.05)],
              *[CORTE/FPS+t for t in T_MESA])
    for t in instantes((DIBUJOS-1)/FPS, llaves):
        aire, baja, arrastre, cresta = estado(t)
        margen = sala.asiento-baja+aire-apoyo_libro(baja)
        margen_patas, margen_piso, altura = apoyo_mesa(arrastre, cresta)
        datos.append([t, margen, margen_patas, margen_piso])
        if t >= IMPACTO:
            contactos.append(abs(margen))
        alturas.append(altura)
        bajas.append(baja)
    frente_sofa = SOFA[1]-sala.sofa["fondo"]/2
    return medir_margenes(datos, ["tiempo_s", "libro_cojin_mm", "pata_alfombra_mm", "alfombra_piso_mm"],
                          dict(impacto_s=IMPACTO, caida_libro_mm=ALTURA,
                               hundimiento_max_mm=max(bajas), hundimiento_final_mm=bajas[-1],
                               error_libro_apoyado_mm=max(contactos),
                               arrastre_final_mm=estado((DIBUJOS-1)/FPS)[2],
                               pliegue_max_mm=max(alturas), pliegue_final_mm=alturas[-1],
                               holgura_sofa_alfombra_mm=frente_sofa-(ALFOMBRA[1]+sala.alfombra["fondo"]/2),
                               transcurso_s=DIBUJOS/FPS))


def dibujar(sala, mano, i, cuadro=CUADRO):
    plano = "libro" if i < CORTE else "alfombra"
    imagen, datos = mano.dibujar(sala.geometria(*estado(i/FPS)), camara(plano, cuadro),
                                 True, sala.extras, pesos=pesos)
    return imagen, {k: datos[k] for k in ("comparaciones", "desacuerdos", "guias")}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    modos = ap.add_mutually_exclusive_group()
    modos.add_argument("--medir", action="store_true")
    modos.add_argument("--previas", action="store_true")
    args = ap.parse_args()
    cocina.torch.set_num_threads(2)
    sala = Sala()
    if args.previas:
        mano = Entintador()
        fotos = [dibujar(sala, mano, i, (1280, 720))[0] for i in TIRA]
        tira_guion(AQUI / "previas.png", fotos, TIRA, FPS)
        return
    medidas = medir(sala)
    print({k: v for k, v in medidas.items() if k != "datos"}, flush=True)
    if medidas["penetraciones"] or medidas["error_libro_apoyado_mm"] > 1e-5:
        raise ValueError("Falló una prueba de apoyo.")
    if args.medir:
        return
    mano, registros = Entintador(), []

    def fotograma(i):
        imagen, datos = dibujar(sala, mano, i)
        registros.append(datos)
        return imagen

    with TemporaryDirectory(dir=AQUI, prefix=".sala_") as tmp:
        carpeta = Path(tmp)
        video = carpeta / "sala_interacciones.mp4"
        codificar(video, CUADRO, DIBUJOS, FPS, fotograma)
        medidas["video"] = ver_video(video, *CUADRO, 2*FPS, DIBUJOS)
        medidas["visibilidad"] = {k: sum(d[k] for d in registros) for k in ("comparaciones", "desacuerdos")}
        medidas["dibujos"] = registros
        medidas["tira_dibujos"] = TIRA
        tira_guion(carpeta / "tira.png", extraer(video, TIRA), TIRA, FPS)
        guardar(carpeta / "medidas.json", medidas)
        for archivo in carpeta.iterdir():
            archivo.replace(AQUI / archivo.name)
    print(medidas["video"], medidas["visibilidad"], flush=True)


if __name__ == "__main__":
    main()
