"""Poses rígidas de T30, desde la mesa hasta el reposo sobre el costado."""
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation

AQUI = Path(__file__).resolve().parent
NIVEL_4 = AQUI.parents[1] / "nivel_4_3d"
sys.path.insert(0, str(NIVEL_4 / "objetos_reales" / "taza"))
import geometria as taza

ESCALA = .30
RADIO = ESCALA * taza.RADIO_EXTERIOR
CENTRO_LOCAL = np.array([0., taza.ALTURA / 2, 0.])
GRAVEDAD = 19.61330
Z = .57
INICIO = .70
DESLIZA = .25
AL_BORDE = 1.
SUELTA = 1.5
GIRO_SALIDA = .65
GIRO_VELOCIDAD = 3.1
REBOTE_DURACION = .17
RUEDA_DURACION = .66
RUEDA_ANGULO = .89
CUADROS = range(0, 82, 2)
MALLAS = taza.geometria()
VERTICES = tuple(ESCALA * (m.vertices - CENTRO_LOCAL) for m in MALLAS)
TODOS = np.vstack(VERTICES)


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def guardar(ruta, datos):
    temporal = ruta.with_suffix(ruta.suffix + ".tmp")
    temporal.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporal.replace(ruta)


def escena():
    mesa = leer(NIVEL_4 / "escena_permanencia" / "mesa.json")
    libro = leer(NIVEL_4 / "objetos_reales" / "libro" / "guion.json")
    tablero = mesa["piezas"][0]
    dx, dz = mesa["libro_x_z"]
    dy = tablero["en"][1] + tablero["tam"][1]
    for pieza in libro["piezas"]:
        x, y, z = pieza["en"]
        pieza["en"] = [x + dx, y + dy, z + dz]
    return dict(nombre="La taza cae de la mesa", modo="3d", semilla=302227, camara=mesa["camara"],
                piezas=mesa["piezas"] + libro["piezas"], calcomanias=libro["calcomanias"])


@dataclass
class Pose:
    centro: np.ndarray
    giro: np.ndarray
    fase: str
    vuelco: float
    rollo: float = 0.

    def transformar(self, puntos):
        return self.centro + puntos @ self.giro.T

    def desde_taza(self, puntos):
        return self.transformar(ESCALA * (puntos - CENTRO_LOCAL))

    def hacia_taza(self, punto):
        return (punto - self.centro) @ self.giro / ESCALA + CENTRO_LOCAL


def suave(t):
    return t * t * (3. - 2. * t)


def giro(vuelco, rollo=0.):
    tumbada = Rotation.from_euler("z", -vuelco)
    alrededor_del_eje = Rotation.from_euler("y", np.pi + rollo)
    return (tumbada * alrededor_del_eje).as_matrix()


def altura_de_apoyo(rotacion):
    return -float((TODOS @ rotacion[1]).min())


class Movimiento:
    def __init__(self):
        tablero = escena()["piezas"][0]
        x, y, _ = tablero["en"]
        ancho, grosor, _ = tablero["tam"]
        self.borde = np.array([x + ancho / 2, y + grosor, Z])
        self.salida = self.apoyo(GIRO_SALIDA, 2 * RADIO).centro
        delta = self.salida - self.borde
        velocidad_de_base = 4 * RADIO / (SUELTA - AL_BORDE)
        adentro = giro(GIRO_SALIDA)[:, 0]
        self.velocidad_salida = GIRO_VELOCIDAD * np.array([delta[1], -delta[0], 0.]) - velocidad_de_base * adentro
        self.golpe = brentq(self.distancia_al_piso_en_caida, SUELTA, SUELTA + .8, xtol=1e-13)
        impacto = self.caida(self.golpe)
        self.centro_golpe, self.giro_golpe = impacto.centro, impacto.vuelco
        self.lado = self.golpe + REBOTE_DURACION
        self.reposo = self.lado + RUEDA_DURACION
        # Segundo contacto: el eje queda horizontal y la velocidad vertical se pierde.
        self.rebote_v = (RADIO - self.centro_golpe[1]) / REBOTE_DURACION + GRAVEDAD * REBOTE_DURACION / 2
        self.x_lado = self.centro_golpe[0] + self.velocidad_salida[0] * REBOTE_DURACION / 2

    def punto_de_apoyo(self, t):
        u = np.clip((t - AL_BORDE) / (SUELTA - AL_BORDE), 0., 1.)
        return np.array([RADIO * (2 * u * u - 1), -ESCALA * CENTRO_LOCAL[1], 0.])

    def apoyo(self, angulo, avance):
        # El canto pasa desde el extremo delantero al trasero de la base al deslizar.
        contacto = np.array([avance - RADIO, -ESCALA * CENTRO_LOCAL[1], 0.])
        r = giro(angulo)
        return Pose(self.borde - r @ contacto, r, "borde", angulo)

    def caida(self, t):
        dt = t - SUELTA
        angulo = GIRO_SALIDA + GIRO_VELOCIDAD * dt
        centro = self.salida + self.velocidad_salida * dt - [0, GRAVEDAD * dt * dt / 2, 0]
        return Pose(centro, giro(angulo), "caída", angulo)

    def distancia_al_piso_en_caida(self, t):
        p = self.caida(t)
        return p.centro[1] - altura_de_apoyo(p.giro)

    def pose(self, t):
        if t <= AL_BORDE:
            u = np.clip((t - DESLIZA) / (AL_BORDE - DESLIZA), 0., 1.)
            x = INICIO + (self.borde[0] - RADIO - INICIO) * suave(u)
            return Pose(np.array([x, self.borde[1] + ESCALA * CENTRO_LOCAL[1], Z]),
                        giro(0.), "deslizamiento" if t >= DESLIZA else "inicio", 0.)
        if t <= SUELTA:
            d = SUELTA - AL_BORDE
            u = (t - AL_BORDE) / d
            return self.apoyo(GIRO_SALIDA * suave(u) + d * GIRO_VELOCIDAD * (u - 1) * u ** 2, 2 * RADIO * u * u)
        if t <= self.golpe:
            p = self.caida(t)
            if t == self.golpe:
                p.fase = "primer golpe"
            return p
        if t < self.lado:
            dt = t - self.golpe
            u = dt / REBOTE_DURACION
            a = self.giro_golpe + (np.pi / 2 - self.giro_golpe) * suave(u)
            x = self.centro_golpe[0] + self.velocidad_salida[0] * dt * (1 - u / 2)
            y = self.centro_golpe[1] + dt * (self.rebote_v - GRAVEDAD * dt / 2)
            return Pose(np.array([x, y, Z]), giro(a), "rebote", a)
        u = min(1., (t - self.lado) / RUEDA_DURACION)
        rollo = RUEDA_ANGULO * (2 * u - u * u)
        r = giro(np.pi / 2, rollo)
        centro = np.array([self.x_lado, altura_de_apoyo(r), Z + RADIO * rollo])
        return Pose(centro, r, "lado" if t == self.lado else "rueda" if u < 1. else "reposo", np.pi / 2, rollo)

    def exposiciones(self):
        eventos = {round(12 * t) * 2: t for t in (self.golpe, self.lado)}
        for n in CUADROS:
            t = eventos.get(n, n / 24)
            yield n, t, self.pose(t)


def main():
    m = Movimiento()
    filas = [dict(cuadro=n, tiempo_video_s=n / 24, tiempo_pose_s=t, fase=p.fase, centro=p.centro.tolist(),
                  giro=p.giro.tolist(), vuelco_rad=p.vuelco, rollo_rad=p.rollo)
             for n, t, p in m.exposiciones()]
    eventos = dict(borde_s=AL_BORDE, suelta_s=SUELTA, primer_golpe_s=m.golpe,
                   cima_rebote_s=m.golpe + m.rebote_v / GRAVEDAD, lado_s=m.lado, reposo_s=m.reposo)
    guardar(AQUI / "poses.json", dict(eventos=eventos, poses=filas))
    print(json.dumps(eventos, indent=2))


if __name__ == "__main__":
    main()
