"""Poses de las tres pelotas, en diámetros y segundos."""
from math import expm1, sqrt

FPS = 24
CUADROS = tuple(range(0, 120, 2))
ALTURA = 49 / 72
CONTACTOS = {
    "pesada": (14, 18),
    "media": (14, 38, 56, 70),
    "ligera": (20, 56, 88, 116),
}
GOLPE = {"pesada": .99, "media": .92, "ligera": .94}
ESTIRADO = {"pesada": 1., "media": 1.08, "ligera": 1.06}


def vuelo_aire(t, inicial, k):
    factor = -expm1(-k * t)
    limite = 2 / k
    return (inicial + limite) * factor / k - limite * t


def freno():
    bajo, alto = .001, 1.
    for _ in range(48):
        k = (bajo + alto) / 2
        if ALTURA + vuelo_aire(20 / FPS, 0., k) < 0:
            bajo = k
        else:
            alto = k
    return (bajo + alto) / 2


FRENO = freno()


def altura(nombre, n):
    golpes = CONTACTOS[nombre]
    if n in golpes or n > golpes[-1]:
        return 0.
    if n < golpes[0]:
        caida = vuelo_aire(n / FPS, 0., FRENO) if nombre == "ligera" else -2 * (n / FPS) ** 2
        return ALTURA + caida
    ini, fin = next((a, b) for a, b in zip(golpes, golpes[1:]) if a < n < b)
    t, duracion = (n - ini) / FPS, (fin - ini) / FPS
    if nombre == "ligera":
        inicial = 2 * duracion / -expm1(-FRENO * duracion) - 2 / FRENO
        return vuelo_aire(t, inicial, FRENO)
    return 2 * t * (duracion - t)


def pose(nombre, n):
    golpes = CONTACTOS[nombre]
    if n in golpes:
        s = GOLPE[nombre]
    elif any(n in (g - 2, g + 2) and n < golpes[-1] for g in golpes[:-1]):
        s = ESTIRADO[nombre]
    else:
        s = 1.
    radio, vertical = .5 / sqrt(s), .5 * s
    return altura(nombre, n) + vertical, (radio, vertical, radio)
