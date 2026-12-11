"""Deformaciones en tres dimensiones sobre el árbol y la margarita del escalón 3."""
import numpy as np


IMPACTO = 1.25
FLEXION_VERTICAL_TALLO = .079
LONGITUD_TALLO = 1.44


def rafaga(t):
    fase = np.clip((t - .24) / 2.50, 0., 1.)
    return np.sin(np.pi * fase) ** 2 * (np.sin(2 * np.pi * fase) + .38)


def viento(puntos, t):
    x, y, z = np.moveaxis(puntos, -1, 0)
    altura = np.clip((y - .13) / 2.35, 0., 1.45)
    exterior = 1 - np.exp(-((x - .042) ** 2 + z ** 2) / .42)
    ramas = rafaga(t - .22 - .34 * exterior - .24 * altura)
    alto = np.clip((y - 2.24) / .73, 0., 1.45)
    desplazamiento = .052 * altura ** 1.7 * rafaga(t)
    desplazamiento += .27 * altura ** 2.3 * exterior * ramas
    desplazamiento += .21 * alto ** 1.35 * rafaga(t - .56)
    return puntos + desplazamiento[..., None] * [1., 0., 0.]


def respuesta(t, demora, frecuencia, amortiguacion):
    edad = np.maximum(0., t - IMPACTO - demora)
    return np.exp(-amortiguacion * edad) * np.sin(2 * np.pi * frecuencia * edad)


def respuesta_tallo(t):
    return respuesta(t, .075, 1.48, 3.85)


def altura_superior(triangulos, punto):
    """Intersección vertical más alta y pieza que la produce."""
    base, lado, borde = triangulos.transpose(1, 0, 2)
    u, v = (lado - base)[:, [0, 2]], (borde - base)[:, [0, 2]]
    dx, dz = (punto[[0, 2]] - base[:, [0, 2]]).T
    det = u[:, 0] * v[:, 1] - v[:, 0] * u[:, 1]
    valido = np.flatnonzero(abs(det) > 1e-12)
    s = (dx[valido] * v[valido, 1] - dz[valido] * v[valido, 0]) / det[valido]
    t = (u[valido, 0] * dz[valido] - u[valido, 1] * dx[valido]) / det[valido]
    toca = (s >= -1e-9) & (t >= -1e-9) & (s + t <= 1 + 1e-9)
    if not toca.any():
        return -np.inf, -1
    ids = valido[toca]
    y = base[ids, 1] + s[toca] * (lado[ids, 1] - base[ids, 1]) + t[toca] * (borde[ids, 1] - base[ids, 1])
    mejor = int(y.argmax())
    return float(y[mejor]), int(ids[mejor])


class Golpe:
    def __init__(self, figura, vista):
        self.normal = np.asarray(figura.geometria["normal_flor"])
        self.ids = figura.geometria["ids_petalos"]
        bases = np.asarray(figura.geometria["bases"])
        puntas = np.asarray(figura.geometria["puntas"])
        candidatos = .28 * bases + .72 * puntas
        # La gota debe alcanzar la cara de un pétalo visible a la derecha.
        orden = np.argsort(vista.proyectar(candidatos)[:, 0])[::-1]
        mallas = [s.malla[0] for s in figura.superficies]
        malla = np.concatenate(mallas)
        ids = np.repeat(np.arange(len(mallas)), [len(x) for x in mallas])
        for indice in orden:
            punto = candidatos[indice].copy()
            y, cara = altura_superior(malla, punto)
            if cara >= 0 and ids[cara] == self.ids[indice]:
                punto[1] = y
                self.contacto = punto
                self.indice = int(indice)
                break
        else:
            raise ValueError("No se encontró un pétalo visible para el impacto.")
        self.id_petalo = self.ids[self.indice]
        self.base, self.punta = bases[self.indice], puntas[self.indice]
        eje = self.punta - self.base
        plano_flor = eje - (eje @ self.normal) * self.normal
        self.largo = np.linalg.norm(plano_flor)
        self.eje = plano_flor / self.largo

    def deformar_petalo(self, puntos, t):
        u = np.clip(((puntos - self.base) @ self.eje) / self.largo, 0., 1.08)
        return puntos - .39 * respuesta(t, 0., 1.84, 4.25) * u[..., None] ** 1.8 * self.normal

    def deformar(self, puntos, t, pieza=-1):
        q = self.deformar_petalo(puntos, t) if pieza == self.id_petalo else np.array(puntos, dtype=float, copy=True)
        corte = np.clip((q[..., 1] - .05) / LONGITUD_TALLO, 0., 1.)
        rama = respuesta_tallo(t)
        q[..., 0] += .19 * rama * corte ** 2.2
        q[..., 1] -= FLEXION_VERTICAL_TALLO * rama * corte ** 2
        return q

    def agua(self, t):
        """Trazos del agua en el mundo, con salida hacia arriba desde el contacto."""
        edad = t - IMPACTO
        if -.45 <= edad < 0.:
            u = -edad / .45
            cola = np.linspace(0, 1, 12)
            y = (.71 * u - .30 * u ** 2) + .104 * cola
            puntos = self.contacto + np.column_stack((-.022 * u - .008 * cola, y, .010 * cola))
            return [(puntos, 3.6)]
        if not 0. <= edad <= .25:
            return []
        salidas = []
        for lado, rumbo, alto in ((-1., -.21, .24), (1., .12, .19), (.42, .32, .29)):
            s = np.linspace(max(0., edad * 4 - .11), edad * 4, 12)
            puntos = self.contacto + np.column_stack((lado * (.015 + .19 * s),
                                                      .011 + alto * (1.9 * s - 1.23 * s ** 2),
                                                      rumbo * (.02 + .48 * s)))
            if edad == 0:
                puntos = np.vstack((self.contacto, puntos[:1]))
            salidas.append((puntos, 2.8))
        return salidas
