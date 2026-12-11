"""Movimiento de dos hojas y un balón, en milímetros y segundos."""

from dataclasses import dataclass

import numpy as np
from scipy.spatial.transform import Rotation


GOLPE = 2.5
FRECUENCIA_AUDITORIA = 240


@dataclass
class Rodamiento:
    radio: float
    x: float
    z_inicio: float
    z_cara_pata: float

    def estado(self, t):
        u = np.clip(t / GOLPE, 0., 1.)
        distancia = self.z_cara_pata - self.radio - self.z_inicio
        avance = distancia * (1.26 * u - .26 * u**2)
        return dict(centro_mm=np.array([self.x, self.radio, self.z_inicio + avance]),
                    giro_rad=-avance / self.radio)


class Hoja:
    def __init__(self, nombre, vertices_arbol, rumbo, inicio, duracion, largo, deriva):
        self.nombre, self.inicio, self.duracion = nombre, inicio, duracion
        self.normal = np.array([np.sin(rumbo), 0., -np.cos(rumbo)])
        self.lateral = np.cross(self.normal, [0., 1., 0.])
        planos = vertices_arbol @ self.normal
        candidato = np.flatnonzero(planos == planos.max())
        self.anclaje = vertices_arbol[candidato[len(candidato) // 2]]
        self.plano = planos.max()
        self.largo, self.deriva = largo, deriva

    def pose(self, t):
        u = np.clip((t - self.inicio) / self.duracion, 0., 1.)
        s = np.linspace(0, 1, 19)
        ancho = .26 * self.largo * np.sin(np.pi * s) ** .85
        fase = 4.7 * np.pi * u
        pulso = np.sin(np.pi * u) ** 1.15
        x = self.largo * (s - .06 * np.sin(2 * np.pi * s) * pulso)
        y = .08 * self.largo * (np.sin(np.pi * s) + .6 * np.sin(2.4 * np.pi * s + fase) * pulso * s)
        radial = (.19 * np.sin(np.pi * s) + .075 * s)
        eje = np.column_stack((x, y, self.largo * radial))
        eje[0] = 0.
        # Tres columnas recorren un lado, la nervadura y el otro lado de la hoja.
        alas = np.stack((0 * ancho, ancho, .20 * ancho), axis=1)
        malla = eje[:, None] + alas[:, None] * np.array([-1., 0., 1.])[None, :, None]
        inclinacion = 52 * pulso * np.sin(fase) + 30 * u
        vuelta = 22 * pulso * np.sin(.76 * fase)
        cabeceo = 20 * pulso * np.cos(fase) - 58 * u**4
        giro = Rotation.from_euler("xyz", [inclinacion, vuelta, cabeceo], degrees=True)
        malla = giro.apply(malla.reshape(-1, 3)).reshape(malla.shape)
        base = np.stack((self.lateral, [0., 1., 0.], self.normal))
        malla = malla @ base
        deriva = self.deriva * u + 150 * pulso * np.sin(fase)
        vuelo = self.anclaje[1] * (1 - u**1.18) + 80 * pulso * np.sin(fase + .5)
        salida = max(-float((malla @ self.normal).min()), 0.) + 930 * u + 370 * u**2
        centro = self.anclaje + deriva * self.lateral + salida * self.normal
        centro[1] = max(vuelo, -malla[:, :, 1].min())
        return malla + centro

    @property
    def aterrizaje(self):
        return self.inicio + self.duracion


def separacion_cajas(a, b):
    return float(np.linalg.norm(np.maximum(0., np.maximum(a[0] - b[1], b[0] - a[1]))))


def medir(balon, hojas, cuerpos, pata, caja_arbol, fin):
    tiempos = np.unique(np.r_[np.arange(round(fin * FRECUENCIA_AUDITORIA) + 1) / FRECUENCIA_AUDITORIA,
                              GOLPE, [h.inicio for h in hojas], [h.aterrizaje for h in hojas]])
    contactos = []
    minima_balon_otro = float("inf")
    minima_hoja_objetos = float("inf")
    minima_entre_hojas = float("inf")
    minima_fuera_copa = float("inf")
    minima_al_suelo = float("inf")
    error_rodadura = 0.
    for t in tiempos:
        estado = balon.estado(t)
        centro, giro = estado["centro_mm"], estado["giro_rad"]
        error_rodadura = max(error_rodadura, abs(centro[2] - balon.z_inicio + giro * balon.radio))
        for nombre, (bajo, alto) in {**cuerpos, "arbol": caja_arbol}.items():
            cerca = np.clip(centro, bajo, alto)
            distancia = np.linalg.norm(centro - cerca) - balon.radio
            if nombre == pata:
                contactos.append(float(distancia))
                if cerca[2] != balon.z_cara_pata or np.linalg.norm(cerca[:2] - centro[:2]) > 1e-9:
                    raise ValueError("El contacto debe estar en el centro de la cara plana de la pata.")
            else:
                minima_balon_otro = min(minima_balon_otro, float(distancia))
        cajas_hojas = []
        for hoja in hojas:
            malla = hoja.pose(t).reshape(-1, 3)
            caja = (malla.min(0), malla.max(0))
            cajas_hojas.append(caja)
            minima_fuera_copa = min(minima_fuera_copa, float((malla @ hoja.normal - hoja.plano).min()))
            minima_al_suelo = min(minima_al_suelo, float(caja[0][1]))
            minima_hoja_objetos = min(minima_hoja_objetos, *(separacion_cajas(caja, otro) for otro in cuerpos.values()),
                                     separacion_cajas(caja, (centro - balon.radio, centro + balon.radio)))
        minima_entre_hojas = min(minima_entre_hojas, separacion_cajas(*cajas_hojas))
    error_apoyo_balon = float(abs(balon.estado(0)["centro_mm"][1] - balon.radio))
    if (min(contactos) < -1e-7 or abs(contactos[-1]) > 1e-7 or minima_balon_otro <= 0
            or minima_hoja_objetos <= 0 or minima_entre_hojas <= 0 or minima_fuera_copa < -1e-7
            or minima_al_suelo < -1e-7 or error_rodadura > 1e-8 or error_apoyo_balon > 1e-8
            or any(abs(h.pose(h.aterrizaje)[:, :, 1].min()) > 1e-7 for h in hojas)):
        raise ValueError(f"Contacto o separación fuera de criterio: {min(contactos), minima_balon_otro, minima_hoja_objetos, minima_entre_hojas, minima_fuera_copa, minima_al_suelo}.")
    return dict(instantes=len(tiempos), frecuencia_hz=FRECUENCIA_AUDITORIA, penetraciones=0,
                golpe_s=GOLPE, rodadura_mm=float(balon.z_cara_pata - balon.radio - balon.z_inicio),
                error_rodadura_mm=float(error_rodadura), error_apoyo_balon_mm=error_apoyo_balon,
                separacion_final_pata_mm=contactos[-1], separacion_min_balon_otros_mm=minima_balon_otro,
                separacion_min_hoja_objetos_mm=minima_hoja_objetos, separacion_min_entre_hojas_mm=minima_entre_hojas,
                separacion_min_copa_mm=minima_fuera_copa, suelo_min_mm=minima_al_suelo,
                hojas=[dict(nombre=h.nombre, despegue_s=h.inicio, aterrizaje_s=h.aterrizaje,
                             altura_rama_mm=float(h.anclaje[1]), puntos_malla=int(h.pose(0).size // 3)) for h in hojas])
