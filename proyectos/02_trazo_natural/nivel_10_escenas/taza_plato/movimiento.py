"""Contacto continuo de una taza rígida con un plato bajo y el tablero, en mm."""
from dataclasses import dataclass
from math import atan, cos, pi, sin, sqrt

import numpy as np


LADOS_PLATO = 72
GRAVEDAD = 9806.65  # mm/s²
TOLERANCIA = .01


@dataclass(frozen=True)
class Pose:
    x: float
    y: float
    angulo: float
    v: float
    fase: str
    apoyo: str
    contactos: tuple

    def rotacion(self):
        c, s = cos(self.angulo), sin(self.angulo)
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

    def transformar(self, xyz):
        return xyz @ self.rotacion().T + [self.x, self.y, 0]


class Recorrido:
    def __init__(self, plano, radio_taza):
        perfil = np.asarray(plano["plato_perfil_radio_y_mm"], dtype=float)
        self.radios, self.alturas = perfil.T
        if (self.radios[0] != 0 or self.alturas[-1] != 0
                or np.any(np.diff(self.radios) <= 0) or np.any(np.diff(self.alturas) > 0)):
            raise ValueError("El plato requiere un perfil continuo de alturas decrecientes hasta el tablero.")
        self.radio = radio_taza
        self.pendiente = float(np.max(-np.diff(self.alturas) / np.diff(self.radios)))
        self.lip = self.pendiente / cos(pi/LADOS_PLATO)
        self.inicio = plano["t_inicio_empuje_s"]
        self.duracion_empuje = plano["duracion_empuje_s"]
        self.salida = self.inicio + self.duracion_empuje
        self.v_salida = plano["velocidad_salida_mm_s"]
        self.a_mesa = GRAVEDAD * plano["friccion_tablero"]
        self.a_plato = GRAVEDAD * plano["friccion_plato"]
        self.x_cambio = -float(self.radios[-1] + self.radio)
        self.v_cambio = sqrt(-2 * self.a_plato * self.x_cambio)
        if self.v_salida <= self.v_cambio or not 0 < self.a_mesa <= self.a_plato:
            raise ValueError("El empuje debe alcanzar el plato antes de agotar la velocidad.")
        self.x_salida = self.x_cambio - (self.v_salida**2 - self.v_cambio**2) / (2*self.a_mesa)
        self.x_inicio = self.x_salida - self.v_salida * self.duracion_empuje/2
        self.cambio = self.salida + (self.v_salida-self.v_cambio)/self.a_mesa
        self.fin = self.cambio + self.v_cambio/self.a_plato
        self.quiebres = np.r_[-self.radios[:0:-1], self.radios]

    def superficie(self, x):
        return np.interp(abs(np.asarray(x)), self.radios, self.alturas, right=0.)

    def avance(self, t):
        if t <= self.inicio:
            return self.x_inicio, 0., "reposo inicial"
        if t < self.salida:
            u = (t-self.inicio)/self.duracion_empuje
            x = self.x_inicio + self.v_salida*self.duracion_empuje/2 * (u-sin(pi*u)/pi)
            v = self.v_salida/2 * (1-cos(pi*u))
            return x, v, "empuje"
        if t < self.cambio:
            v = self.v_salida - self.a_mesa*(t-self.salida)
            x = self.x_cambio - (v**2-self.v_cambio**2)/(2*self.a_mesa)
            return x, v, "freno en mesa"
        if t < self.fin:
            v = self.a_plato*(self.fin-t)
            return -v**2/(2*self.a_plato), v, "freno hacia el plato"
        return 0., 0., "reposo final"

    def pose(self, t):
        x, v, fase = self.avance(t)
        r = self.radio
        ancho = r
        # Halla la secante de los dos bordes de la base ya inclinada. Equilibra ambos
        # bordes al encontrar el bisel, hasta que otro punto del perfil queda más alto.
        for _ in range(8):
            m = float((self.superficie(x+ancho) - self.superficie(x-ancho)) / (2*ancho))
            ancho = r*cos(atan(m))
        angulo = atan(m)
        extremos = (x-ancho, x+ancho)
        interior = self.quiebres[(self.quiebres > extremos[0]) & (self.quiebres < extremos[1])]
        u = np.r_[extremos[0], interior, extremos[1]]
        h = self.superficie(u)
        candidatos = h - m*(u-x)
        y = float(candidatos.max())
        tocan = np.isclose(candidatos, y, rtol=0, atol=1e-9)
        origen = set(np.where(h[tocan] > 0, "plato", "mesa"))
        apoyo = " y ".join(sorted(origen))
        return Pose(x, y, angulo, v, fase, apoyo, tuple(float(a) for a in u[tocan]))

    def margen_continuo(self, mallas, tablero, centro):
        cuerpo, asa = mallas
        # El cuerpo entero queda en la extrusión del disco poligonal que toca el piso.
        base = cuerpo.vertices[cuerpo.vertices[:, 1] == 0][:, [0, 2]]
        base = base[np.linalg.norm(base, axis=1) > 0]
        n = len(base)
        esperada = (np.arange(n) * (2*pi/n))
        if not np.allclose(base, self.radio * np.column_stack((np.cos(esperada), np.sin(esperada)))):
            raise ValueError("La prueba requiere el polígono regular de la base de catálogo.")
        angulos = esperada + pi/n
        normales_cuerpo = np.column_stack((np.cos(angulos), np.sin(angulos)))
        radio_inscrito = self.radio * cos(pi/n)
        error_disco = float(np.max(cuerpo.vertices[:, [0, 2]] @ normales_cuerpo.T - radio_inscrito))
        if error_disco > 1e-9 or cuerpo.vertices[:, 1].min() < 0 or asa.vertices[:, 0].min() < 0:
            raise ValueError("La malla cambió y ya no satisface la prueba continua.")
        theta = atan(self.pendiente)
        # En una vertical del cuerpo, elevarse h aumenta la holgura al menos por h veces esta razón.
        cota_cuerpo = cos(theta) - self.lip*sin(theta)
        cota_asa = float(asa.vertices[:, 1].min()*cos(theta) - self.alturas[0])
        xz = np.asarray(centro)[[0, 2]]
        p = np.vstack([m.vertices for m in mallas])
        derivado = float(p[:, 1].max()*sin(theta))
        taza = np.array([[self.x_inicio + p[:, 0].min()-derivado, p[:, 2].min()],
                         [p[:, 0].max(), p[:, 2].max()]]) + xz
        plato = xz + np.array([[-1.], [1.]])*self.radios[-1]
        borde = tablero[:, [0, 2]]
        margenes = [float(np.minimum(a[0]-borde[0], borde[1]-a[1]).min()) for a in (taza, plato)]
        final = float(self.radios[np.flatnonzero(self.alturas == self.alturas[0])[-1]]*cos(pi/LADOS_PLATO)
                      - self.radio)
        if min(cota_cuerpo, cota_asa, final, *margenes) <= TOLERANCIA:
            raise ValueError("No se demostró la separación continua del cuerpo, asa o bordes.")
        return dict(cuerpo_mm_de_holgura_ganados_por_mm_de_altura=cota_cuerpo,
                    asa_cota_mm=cota_asa, margen_tablero_taza_mm=margenes[0],
                    margen_tablero_plato_mm=margenes[1], margen_base_final_mm=final)

    def medir(self, mallas, tablero, centro, veces):
        cotas = self.margen_continuo(mallas, tablero, centro)
        bucles = np.arange(LADOS_PLATO)*(2*pi/LADOS_PLATO)
        normales = np.column_stack((np.cos(bucles+pi/LADOS_PLATO), np.sin(bucles+pi/LADOS_PLATO)))
        normales /= cos(pi/LADOS_PLATO)
        # Muestra las caras, no sólo los vértices. La malla del fondo es un abanico que incluye el diámetro.
        def muestras(malla):
            tr = malla.triangulos
            return np.vstack((malla.vertices, np.mean(tr, axis=1), (tr[:, 0]+tr[:, 1])/2))

        puntos_malla = np.vstack([muestras(malla) for malla in mallas])
        diametro = np.column_stack((np.linspace(-self.radio, self.radio, 257), np.zeros((257, 2))))
        puntos = np.vstack((puntos_malla, diametro))
        minimo, max_error, max_til, apoyo_malla = 0., 0., 0., set()
        for t in veces:
            p = self.pose(t)
            if t > self.cambio + 1e-5 and "plato" not in p.apoyo:
                raise ValueError(f"Freno sobre el plato sin apoyo a {t:.6f} s.")
            xyz = p.transformar(puntos)
            radios = (xyz[:, [0, 2]] @ normales.T).max(axis=1)
            diferencia = xyz[:, 1] - np.interp(radios, self.radios, self.alturas, right=0.)
            exactos = np.column_stack((p.contactos, p.y + np.tan(p.angulo)*(np.asarray(p.contactos)-p.x),
                                       np.zeros(len(p.contactos))))
            radios_contacto = (exactos[:, [0, 2]] @ normales.T).max(axis=1)
            error = abs(exactos[:, 1] - np.interp(radios_contacto, self.radios, self.alturas, right=0.)).max()
            minimo = min(minimo, float(diferencia.min()))
            max_error = max(max_error, float(error))
            max_til = max(max_til, p.angulo)
            apoyo_malla.add(p.apoyo)
        if minimo < -TOLERANCIA or max_error > TOLERANCIA or apoyo_malla != {"mesa", "mesa y plato", "plato"}:
            raise ValueError((minimo, max_error, apoyo_malla))
        x, v = np.asarray([self.avance(t)[:2] for t in veces]).T
        if (np.diff(x).min() < -1e-8 or abs(x[-1]) > 1e-8 or v[0] != 0 or v[-1] != 0
                or np.diff(v[veces >= self.salida]).max() > 1e-8):
            raise ValueError("El recorrido debe avanzar, frenar desde el fin del empuje y terminar en reposo.")
        return dict(cotas, instantes=len(veces), muestras_por_instante=len(puntos),
                    error_apoyo_max_mm=max_error, separacion_minima_mm=minimo,
                    inclinacion_max_grados=float(np.degrees(max_til)),
                    apoyos_en_muestras=sorted(apoyo_malla),
                    recorrido_mm=-self.x_inicio, primer_contacto_mm=self.x_cambio,
                    primer_contacto_s=self.cambio, reposo_final_s=self.fin,
                    velocidad_maxima_mm_s=self.v_salida,
                    desaceleraciones_mm_s2=[self.a_mesa, self.a_plato])
