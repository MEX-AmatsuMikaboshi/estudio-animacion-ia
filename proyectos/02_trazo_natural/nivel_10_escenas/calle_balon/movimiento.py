"""Centro y giro de una esfera que rueda por un canto convexo y rebota."""
from math import acos, cos, sin, sqrt

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

G = 9810.0
INERCIA_RELATIVA = 2 / 3


class Movimiento:
    def __init__(self, plano, radio):
        p, calle = plano["balon"], plano["calle"]
        self.radio, self.x, self.z0 = radio, p["x"], p["z_inicial"]
        self.h, self.r = calle["peralte"], calle["radio_canto"]
        self.largo = self.r + radio
        self.v0, self.a0, self.a1 = (p[k] for k in ("velocidad_inicial", "frenado_banqueta", "frenado_arroyo"))
        self.beta = 1 / (1 + INERCIA_RELATIVA)
        self.v_canto = sqrt(self.v0**2 - 2*self.a0*(self.z0 - self.r))
        self.t_canto = 2*(self.z0-self.r)/(self.v0+self.v_canto)
        cos_suelta = (self.v_canto**2/(G*self.largo) + 2*self.beta) / (1+2*self.beta)
        if not 0 < cos_suelta < 1:
            raise ValueError("Esta velocidad abandona la banqueta antes de rodar por el canto.")
        self.theta = acos(cos_suelta)
        self.t_suelta = self.t_canto + self.tiempo_arco(self.theta)
        y, self.z_suelta = self.arco(self.theta)
        v = self.velocidad_arco(self.theta)
        self.u, self.caida = v*cos(self.theta), v*sin(self.theta)
        self.giro_suelta = (self.z0-self.r + self.largo*self.theta)/radio
        d = y - radio
        duracion = 2*d / (sqrt(self.caida**2 + 2*G*d) + self.caida)
        self.t_impacto = self.t_suelta + duracion
        self.z_impacto = self.z_suelta - self.u*duracion
        self.giro_impacto = self.giro_suelta + v*duracion/radio
        # El impulso tangencial iguala u y radio*omega al conservar el momento sobre el apoyo.
        self.u_suelo = (self.u+INERCIA_RELATIVA*v)/(1+INERCIA_RELATIVA)
        restitucion = p["restitucion"]
        subida = restitucion*(self.caida+G*duracion)
        self.rebotes = []
        t = self.t_impacto
        while subida**2/(2*G) > p["altura_asentamiento"]:
            fin = t + 2*subida/G
            self.rebotes.append((t, fin, subida, subida**2/(2*G)))
            t, subida = fin, subida*restitucion
            if len(self.rebotes) > 12:
                raise ValueError("Demasiados rebotes para la toma.")
        self.t_asienta = t
        self.t_reposo = t + self.u_suelo/self.a1

    def arco(self, theta):
        return self.h-self.r+self.largo*cos(theta), self.r-self.largo*sin(theta)

    def velocidad_arco(self, theta):
        return sqrt(self.v_canto**2 + 2*self.beta*G*self.largo*(1-cos(theta)))

    def tiempo_arco(self, theta):
        return quad(lambda q: self.largo/self.velocidad_arco(q), 0, theta, epsabs=1e-12)[0]

    def estado(self, t):
        if t <= self.t_canto:
            d = self.v0*t - self.a0*t*t/2
            y, z, giro, fase = self.h+self.radio, self.z0-d, d/self.radio, "banqueta"
            velocidad = self.v0-self.a0*t
        elif t < self.t_suelta:
            theta = brentq(lambda q: self.tiempo_arco(q) - (t-self.t_canto), 0, self.theta, xtol=1e-13)
            y, z = self.arco(theta)
            giro, fase = (self.z0-self.r+self.largo*theta)/self.radio, "canto"
            velocidad = self.velocidad_arco(theta)*cos(theta)
        elif t <= self.t_impacto:
            dt = t-self.t_suelta
            y = self.arco(self.theta)[0]-self.caida*dt-G*dt*dt/2
            z = self.z_suelta-self.u*dt
            giro, fase = self.giro_suelta+self.velocidad_arco(self.theta)*dt/self.radio, "caída"
            velocidad = self.u
        elif t < self.t_asienta:
            inicio, _, subida, _ = next(r for r in self.rebotes if r[1] > t)
            tau = t-inicio
            d = self.u_suelo*(t-self.t_impacto)
            y, z = self.radio+tau*(subida-G*tau/2), self.z_impacto-d
            giro, fase = self.giro_impacto+d/self.radio, "rebote"
            velocidad = self.u_suelo
        else:
            dt = min(t-self.t_asienta, self.u_suelo/self.a1)
            d = self.u_suelo*(self.t_asienta-self.t_impacto+dt)-self.a1*dt*dt/2
            y, z, giro = self.radio, self.z_impacto-d, self.giro_impacto+d/self.radio
            fase = "arroyo" if t < self.t_reposo else "reposo"
            velocidad = self.u_suelo-self.a1*dt if fase == "arroyo" else 0.
        return dict(t_s=t, centro_mm=[self.x, y, z], giro_rad=giro, fase=fase, velocidad_z_mm_s=velocidad)


def medir(movimiento, perfil, cajas, duracion):
    """Comprueba el perfil que realmente se triangula, incluidas sus aristas."""
    m = movimiento
    eventos = [m.t_canto, m.t_suelta, m.t_impacto, m.t_asienta, m.t_reposo]
    eventos += [t for a, b, _, _ in m.rebotes for t in (a, (a+b)/2, b)]
    if duracion < m.t_reposo + .4:
        raise ValueError("La toma necesita sostener el reposo durante al menos 0,4 s.")
    tiempos = np.unique(np.r_[np.linspace(0, duracion, int(np.ceil(duracion*480))+1), eventos])
    estados = [m.estado(t) for t in tiempos]
    centros = np.asarray([s["centro_mm"] for s in estados])
    puntos = centros[:, [2, 1]]
    a, b = perfil[:-1], perfil[1:]
    vectores = b-a
    delta = puntos[:, None, :]-a
    u = np.clip(np.sum(delta*vectores, axis=2)/np.sum(vectores**2, axis=1), 0., 1.)
    hueco = np.linalg.norm(delta-u[:, :, None]*vectores, axis=2).min(1)-m.radio
    apoyos = np.array([s["fase"] in ("banqueta", "canto", "arroyo", "reposo") for s in estados])
    holguras = {}
    for nombre, (bajo, alto) in cajas.items():
        diferencia = np.maximum(np.maximum(bajo-centros, centros-alto), 0.)
        holguras[nombre] = float(np.linalg.norm(diferencia, axis=1).min()-m.radio)
    giros = np.asarray([s["giro_rad"] for s in estados])
    errores = {}
    for fase in ("banqueta", "canto", "arroyo"):
        indices = np.flatnonzero([s["fase"] == fase for s in estados])
        q = puntos[indices]
        if fase == "canto":
            theta = np.arctan2(m.r-q[:, 0], q[:, 1]-(m.h-m.r))
            distancia = m.largo*np.diff(theta)
        else:
            distancia = -np.diff(q[:, 0])
        errores[fase] = float(np.max(abs(distancia-m.radio*np.diff(giros[indices]))))
    alturas = [alto for _, _, _, alto in m.rebotes]
    alturas_muestra = [m.estado((a+b)/2)["centro_mm"][1]-m.radio for a, b, _, _ in m.rebotes]
    if (hueco.min() < -.01 or abs(hueco[apoyos]).max() > .10 or max(errores.values()) > .01
            or min(holguras.values()) <= 0 or not np.allclose(alturas_muestra, alturas)
            or len(alturas) < 2 or not np.all(np.diff(alturas_muestra) < 0)):
        raise ValueError(dict(hueco_mm=hueco.min(), deslizamiento_mm=errores, holguras_mm=holguras, rebotes_mm=alturas))
    final = estados[-1]
    return dict(instantes=len(tiempos), penetracion_max_mm=max(0., -float(hueco.min())),
                error_apoyo_max_mm=float(abs(hueco[apoyos]).max()), holguras_min_mm=holguras,
                error_deslizamiento_mm=errores, inicio_canto_s=m.t_canto, despegue_s=m.t_suelta,
                primer_impacto_s=m.t_impacto, asienta_s=m.t_asienta, reposo_s=m.t_reposo,
                rebotes=[dict(inicio_s=a, fin_s=b, cima_s=(a+b)/2, altura_mm=h)
                         for (a,b,_,_), h in zip(m.rebotes, alturas_muestra, strict=True)],
                avance_mm=m.z0-final["centro_mm"][2], giros_totales=final["giro_rad"]/(2*np.pi),
                velocidad_final_mm_s=final["velocidad_z_mm_s"])
