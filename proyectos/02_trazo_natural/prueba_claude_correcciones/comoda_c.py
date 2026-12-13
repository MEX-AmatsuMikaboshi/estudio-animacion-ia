"""Cómoda con espejo, corregida (encargo 45).

Usa `prueba_astra_recamara/comoda.py` (Astra, encargo 33) tal cual, con su pluma, y solo
agrega lo que faltaba por atrás (regla 21): el espejo era un aro vacío, sin tapa.

Lo que se agrega:
- La tapa de atrás: un tablero delgado oval (6 mm) clavado sobre el marco, 11 mm más chico que
  el marco para que se vea la orilla de madera alrededor.
- Diez clavitos alrededor de la tapa, y una veta: es triplay, no lámina.
Nada más cambia: el frente, los cajones, los pivotes y los objetos encima son los de Astra.
"""
import base45
base45.preparar('prueba_astra_recamara/tinta.py', 'prueba_astra_recamara')
from tinta import np, pi, aro
O = base45.original('prueba_astra_recamara', 'comoda')
R = base45.original('prueba_astra_recamara', 'recamara')


def _oval(rx, z, t):
    return np.stack([rx * np.cos(t), O.CENTRO + (rx + 60) * np.sin(t), z + 0 * t], axis=-1)


def comoda(vestida=True, abrir=64):
    o = O.comoda(vestida, abrir)
    t = np.linspace(0, 2 * pi, 208, endpoint=False)
    o.material = 'madera'
    # Tapa: de z=163 (dentro del marco) a z=170 (2 mm fuera de la cara de atrás del marco).
    o.superficie([_oval(338, 163, t), _oval(338, 168.5, t), _oval(334, 170, t)], 2.2, True, True)
    for k in range(10):
        a = 2 * pi * (k + .5 * (k % 2) * .3) / 10 + .13
        c = _oval(326, 170.4, np.array([a]))[0]
        o.trazo(aro(c, 2.2, 'z', 14), .8, 0, (0, 0, 1))
    R.veta(o, (-150, O.CENTRO + 40, 170.3), (0, 1, 0), (1, 0, 0), 260, 1.6, 1.05)
    R.veta(o, (110, O.CENTRO - 180, 170.3), (0, 1, 0), (1, 0, 0), 180, 1.2, .95)
    return o
