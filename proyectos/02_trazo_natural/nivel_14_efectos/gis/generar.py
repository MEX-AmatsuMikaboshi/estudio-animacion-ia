"""Caída y rebote de un borrador. Geometría, tinta y exportación en CPU."""

import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy.spatial.transform import Rotation

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
sys.path[:0] = [str(PROYECTO / ruta) for ruta in ("nivel_9_fondos/salon", "nivel_14_efectos",
                                               "nivel_12_peso_en_movimiento", "nivel_13_interacciones")]

from escena import (BASE_BORRADOR, BOARD, BORDE_REPISA, BORRADOR_X, CUADRO, ESCALA,
                    NIVEL_REPISA, arquitectura, guion, pesos, piezas_de)
from escenas import Lineas
from linea_v2 import Entintador, codificar, cocina, extraer, guardar, plano_fijo, ver_video
from libro_y_papel import mover
from muebles_salon import marca
from apoyos_t52 import tira_guion
from trazo_tinta_digital import Peso

FPS, DIBUJOS = 12, 37
INICIO_DESLIZ = .33
PIVOTE = .60
SUELTA = .78
G = 9810.
RAPIDEZ_Z = 448.
RESTITUCION = .25
VIDA_POLVO = 1.0


def giro(grados):
    return Rotation.from_euler("x", grados, degrees=True).as_matrix().T


def suave(u):
    u = np.clip(u, 0., 1.)
    return u*u*(3.-2.*u)


def interseccion_yz(poligono, minimo, maximo):
    """Prueba por ejes separadores entre la caja girada y la repisa."""
    aristas = np.roll(poligono, -1, axis=0)-poligono
    ejes = np.vstack((np.eye(2), aristas[:2, ::-1]*[-1, 1]))
    esquinas = np.array([minimo, [maximo[0], minimo[1]], maximo, [minimo[0], maximo[1]]])
    a, b = poligono @ ejes.T, esquinas @ ejes.T
    solape = np.minimum(a.max(0), b.max(0))-np.maximum(a.min(0), b.min(0))
    return bool((solape > 1e-6).all())


class Caida:
    def __init__(self):
        self.fijas = piezas_de("pizarron", BOARD)
        self.borrador = piezas_de("borrador_gis")
        self.vertices = np.vstack([p.vertices for p in self.borrador])*ESCALA
        caja = guion("borrador_gis")["parametros"]
        d, h = caja["fondo"]/2, caja["alto"]
        self.rectangulo = np.array([[0, y, z] for y, z in ((0, -d), (h, -d), (h, d), (0, d))])
        self.eje = np.array([BORRADOR_X, NIVEL_REPISA, BORDE_REPISA])
        self.desfase = np.array([0., 0., 4.])
        self.giro_salida, self.origen_salida = self.volcar(SUELTA)
        h0 = (self.vertices @ self.giro_salida + self.origen_salida)[:, 1].min()
        self.h0, self.v0 = float(h0), -125.
        dt = (self.v0+np.sqrt(self.v0**2+2*G*self.h0))/G
        self.impacto = SUELTA + dt
        self.vel_impacto = G*dt-self.v0
        self.vel_rebote = RESTITUCION*self.vel_impacto
        self.rebote_fin = self.impacto+2*self.vel_rebote/G
        self.z_impacto = self.origen_salida[2]-RAPIDEZ_Z*dt
        self.z_rebote = self.z_impacto-232*(self.rebote_fin-self.impacto)
        self.golpe_angulo = -55.-485.*dt
        repisa = next(p for p in self.fijas if p.pieza.nombre == "pizarron_repisa")
        self.repisa = np.array([repisa.vertices.min(0), repisa.vertices.max(0)])*ESCALA
        detalles = arquitectura()
        self.fondo = [detalles[k] for k in ("frente", "piso", "gis")]

    def volcar(self, t):
        u = (t-PIVOTE)/(SUELTA-PIVOTE)
        matriz = giro(-55.*np.clip(u, 0, 1)**1.58)
        return matriz, self.eje + self.desfase @ matriz

    def pose(self, t):
        if t <= PIVOTE:
            u = suave((t-INICIO_DESLIZ)/(PIVOTE-INICIO_DESLIZ))
            return np.eye(3), (1-u)*BASE_BORRADOR+u*(self.eje+self.desfase)
        if t <= SUELTA:
            return self.volcar(t)
        if t < self.impacto:
            edad = t-SUELTA
            y = self.h0+self.v0*edad-.5*G*edad**2
            return self.en_aire(-55.-485.*edad, y, self.origen_salida[2]-RAPIDEZ_Z*edad)
        if t < self.rebote_fin:
            edad = t-self.impacto
            y = self.vel_rebote*edad-.5*G*edad**2
            return self.en_aire(self.golpe_angulo-285.*edad, y, self.z_impacto-232*edad)
        u = suave((t-self.rebote_fin)/.25)
        angulo_fin_rebote = self.golpe_angulo-285.*(self.rebote_fin-self.impacto)
        return self.en_aire((1-u)*angulo_fin_rebote-360.*u, 0., self.z_rebote-54*u)

    def en_aire(self, angulo, y, z):
        matriz = giro(angulo)
        return matriz, np.array([BORRADOR_X, y-(self.vertices @ matriz)[:, 1].min(), z])

    def polvo(self, t):
        edad = t-self.impacto
        guias = []
        for i, demora in enumerate((0., .014, .034, .064, .092, .125, .148)):
            u = (edad-demora)/(VIDA_POLVO-demora)
            if not .015 < u < 1.:
                continue
            signo = (-1)**i
            ancho = (15+42*suave(u/.58)) * (1-.68*suave((u-.67)/.33))
            alto = 4+54*suave(u/.46)+28*u
            a = np.linspace(.16+(.46 if i%3 else 0.)+.65*u, 2.65-1.19*u+(i%3)*.2, 22)
            avance = (22+14*i)*suave(u/.60)+28*(u*u)
            x = BORRADOR_X+signo*avance + ancho*np.cos(a)
            y = alto+.86*ancho*np.sin(a)*(1+.16*np.sin(3*a+1.7*i))
            z = self.z_impacto-25-46*u+19*i+8*np.cos(a)
            guias.append(marca(ESCALA, f"polvo_{i}", np.column_stack([x, y, z])))
        return guias

    def medir(self):
        tiempos = np.unique(np.r_[np.linspace(0, (DIBUJOS-1)/FPS, 721), self.impacto,
                                   PIVOTE, SUELTA, self.rebote_fin,
                                   self.impacto+self.vel_rebote/G])
        tabla, polvos = [], []
        for t in tiempos:
            matriz, traslacion = self.pose(t)
            puntos = self.vertices @ matriz + traslacion
            caja_yz = (self.rectangulo @ matriz + traslacion)[:, 1:]
            bajo = puntos[:, 1].min()
            if bajo < -1e-7 or interseccion_yz(caja_yz, self.repisa[0, 1:], self.repisa[1, 1:]):
                raise ValueError(f"Penetración del piso o repisa en {t:.5f} s.")
            tabla.append([float(t), float(bajo), float(puntos[:, 2].max()-BORDE_REPISA)])
            polvos.extend(g.puntos[:, 1].min()*ESCALA for g in self.polvo(t))
        a = np.asarray(tabla)
        vuelo = a[(a[:, 0] >= self.impacto) & (a[:, 0] <= self.rebote_fin)]
        if len(vuelo) < 2 or min(polvos) <= 0:
            raise ValueError("No se probó el rebote o el polvo se dibujó debajo del piso.")
        return dict(verificaciones=len(a), cruces_piso_repisa=0, suelta_s=SUELTA,
                    altura_al_soltar_mm=self.h0, impacto_s=self.impacto,
                    rapidez_vertical_impacto_mm_s=float(self.vel_impacto), restitucion=RESTITUCION,
                    altura_rebote_mm=float(vuelo[:, 1].max()), fin_rebote_s=self.rebote_fin,
                    menor_altura_polvo_mm=float(min(polvos)), duracion_polvo_s=VIDA_POLVO,
                    columnas=["s", "base_borrador_mm", "extremo_borrador_menos_borde_repisa_mm"],
                    muestras=tabla)

    def escena(self, t):
        matriz, traslacion = self.pose(t)
        polvo = self.polvo(t)
        objetos = [*self.fijas, *(mover(p, matriz, traslacion) for p in self.borrador)]
        extras = [*self.fondo, Lineas("efecto_gis", polvo)] if polvo else self.fondo
        return objetos, extras


def peso_accion(nombre, linea, tamaño):
    if nombre == "efecto_gis":
        return Peso(1.21, True, .31)
    return pesos(nombre, linea, tamaño)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--medir", action="store_true")
    args = parser.parse_args()
    caida = Caida()
    medidas = caida.medir()
    print({k: v for k, v in medidas.items() if k != "muestras"}, flush=True)
    if args.medir:
        return
    cocina.torch.set_num_threads(2)
    mano = Entintador()
    plano = plano_fijo([1665, 873, 2510], [940, 602, 4590], 60, CUADRO)
    plano["semilla"] = 7141
    registros = []

    def dibujar(i):
        piezas, extras = caida.escena(i/FPS)
        foto, registro = mano.dibujar(piezas, plano, True, extras, escala=ESCALA, pesos=peso_accion)
        registros.append({k: registro[k] for k in ("comparaciones", "desacuerdos", "guias")})
        return foto

    with TemporaryDirectory(dir=AQUI, prefix=".gis_") as temporal:
        salida = Path(temporal)
        ruta = salida / "borrador_gis.mp4"
        codificar(ruta, CUADRO, DIBUJOS, FPS, dibujar)
        video = ver_video(ruta, *CUADRO, 2*FPS, DIBUJOS)
        desacuerdos = sum(r["desacuerdos"] for r in registros)
        visibles = [i for i, r in enumerate(registros) if r["guias"].get("efecto_gis")]
        if desacuerdos or not visibles or visibles[0] <= caida.impacto*FPS or visibles[-1] == DIBUJOS-1:
            raise ValueError("Falló la prueba de visibilidad o la progresión del polvo.")
        indices = sorted({0, 7, 10, round(caida.impacto*FPS)-1, visibles[0],
                         round((caida.impacto+caida.vel_rebote/G)*FPS),
                         round((caida.impacto+.43*VIDA_POLVO)*FPS), 34})
        tira_guion(salida / "tira.png", extraer(ruta, indices, 480, 270), indices, FPS)
        guardar(salida / "medidas.json", dict(plano=plano, video=video, contacto=medidas,
                                              comparaciones=sum(r["comparaciones"] for r in registros),
                                              desacuerdos=desacuerdos, polvo_visible=visibles,
                                              tira_dibujos=indices, dibujos=registros))
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)


if __name__ == "__main__":
    main()
