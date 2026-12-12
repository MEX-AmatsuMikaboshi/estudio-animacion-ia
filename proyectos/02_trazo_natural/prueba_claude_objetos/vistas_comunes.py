"""Las tres cámaras de cada objeto, iguales a columnas de la hoja del catálogo.

Se usan los mismos giros y alturas que la hoja vieja para poder comparar antes y después
con el mismo ángulo y el mismo tamaño. La cámara copia la del catálogo
(nivel_4_3d/objetos_reales/vuelta.py, clase Vista): distancia de 4.4 radios y el objeto
ocupando 0.42 del lado del cuadro.
"""
import numpy as np

# clave: (giro en grados, altura de la cámara en grados)
VISTAS = {
    "sofa": {"ojos_34": (24, 12), "otro_34": (339, 12), "arriba": (24, 53)},
    "mesa_centro": {"ojos_34": (24, 12), "otro_34": (339, 12), "arriba": (24, 53)},
    "mesa": {"ojos_34": (24, 10), "otro_34": (339, 10), "arriba": (24, 55)},
    "estufa": {"ojos_34": (25, 14), "otro_34": (340, 14), "arriba": (25, 51)},
}

NOMBRES_VISTA = {
    "ojos_34": "3/4 a la altura de los ojos",
    "otro_34": "3/4 del otro lado",
    "arriba": "desde arriba",
}


def _rot(yaw, pitch):
    a, b = np.radians([yaw, pitch])
    ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    return ry @ rx


class Camara:
    """Misma convención que el catálogo: y hacia arriba, el frente del mueble mira a -z."""

    def __init__(self, pivote, radio, giro, altura, lado, alto=None, mover=(0.0, 0.0)):
        self.pivote = np.asarray(pivote, float)
        self.radio = float(radio)
        self.distancia = 4.4 * self.radio
        self.giro = _rot(0, -altura) @ _rot(giro, 0)
        self.escala = .42 * lado * np.sqrt(self.distancia**2 - self.radio**2) / self.radio
        self.ancho = lado
        self.alto = alto or lado
        self.centro = np.array([self.ancho / 2 + mover[0], self.alto / 2 + mover[1]])
        self.ojo = self.pivote + self.giro.T @ np.array([0, 0, -self.distancia])

    def a_camara(self, p):
        q = (np.asarray(p, float) - self.pivote) @ self.giro.T
        q[..., 2] += self.distancia
        return q

    def proyectar(self, p):
        q = self.a_camara(p)
        z = np.maximum(q[..., 2:3], 1e-6)
        xy = q[..., :2] / z * self.escala
        xy[..., 1] *= -1
        return xy + self.centro, q[..., 2]
