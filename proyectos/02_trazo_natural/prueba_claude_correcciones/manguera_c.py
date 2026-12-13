"""Manguera con su llave, corregida (encargo 45).

Usa `prueba_astra_patio/manguera.py` (Astra, encargo 42) con su pluma. Cambia solo:
1. El chapetón de la llave estaba pegado a nada. Ahora la llave sale de un tramo de muro de
   patio (80 cm de ancho, 1 m de alto, 14 cm de grueso, con su remate arriba) y la ficha debe
   decir que la llave va en un muro (regla 21). El muro lleva dos marcas con causa (regla
   23): la orilla de la humedad bajo la llave, que gotea, y una grieta chica en la esquina.
2. La bajada al piso hacía un quiebre en pico (regla 22): el camino se cortaba de golpe a la
   altura del piso (`max`) y otra vez a partir de z = −410. Aquí `camino` es copia de la de
   Astra con esos dos cortes cambiados por transiciones suaves, y la bajada lleva un punto más
   para doblar con radio de unos 12 cm. Lo demás del camino (las vueltas en el piso y cómo se
   levanta donde se cruza) es igual.
"""
import base45
base45.preparar('prueba_astra_patio/tinta.py', 'prueba_astra_patio')
from tinta import np
O = base45.original('prueba_astra_patio', 'manguera')
PAPEL = O.PAPEL


def camino():
    R, BOCA, curva = O.R, O.BOCA, O.curva
    suelo = [(-614, -408), (-571, -622), (-352, -810), (-38, -882), (281, -823),
             (493, -639), (421, -355), (134, -194), (-183, -204), (-425, -410),
             (-353, -671), (-100, -800), (263, -740), (469, -455), (352, -194),
             (165, -243), (-101, -318), (-305, -405), (-326, -563), (-207, -692),
             (16, -723), (249, -663), (307, -493), (184, -361), (-65, -371),
             (-222, -482), (-141, -615), (21, -638), (205, -855), (441, -857), (603, -842), (674, -935)]
    # 45: la bajada dobla en curva: un punto más a media vuelta.
    p = curva([BOCA, (-513, 570, -153), (-523, 374, -167), (-547, 205, -210),
               (-575, 92, -262), (-597, 38, -318), (-609, 17, -362), *[(x, R, z) for x, z in suelo]], 8000)
    # 45: transición suave en vez de max(R, y) y del corte a partir de z = −410.
    a = p[:, 1] - R
    p[:, 1] = R + .5 * (a + np.sqrt(a * a + 6. ** 2)) - 3.
    w = np.clip((p[:, 2] + 460) / 70, 0, 1)
    w = w * w * (3 - 2 * w)
    p[:, 1] = R + (p[:, 1] - R) * w
    largo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = np.arange(0, largo[-1], 3.)
    q = np.column_stack([np.interp(s, largo, v) for v in p.T])
    pares = O.cKDTree(q[:, [0, 2]]).query_pairs(R * 2, output_type='ndarray')
    i, j = pares[(pares[:, 1] - pares[:, 0] > 50) & (pares[:, 0] > 240)].T
    altura = np.sqrt((R * 2) ** 2 - np.linalg.norm((q[j] - q[i])[:, [0, 2]], axis=1) ** 2)
    k = np.arange(-45, 46)
    for _ in range(12):
        antes = q[:, 1].copy()
        ajustados = antes.copy()
        for a_, b, h in zip(i, j, altura):
            if antes[b] + 1e-6 < antes[a_] + h:
                l = b + k
                ajustados[l] = np.maximum(ajustados[l], antes[a_] + h - (k * 3) ** 2 / 652)
        q[:, 1] += O.gaussian_filter1d(ajustados - antes, 6)
    for a_, b, h in sorted(zip(i, j, altura), key=lambda t: t[1]):
        q[b, 1] = max(q[b, 1], q[a_, 1] + h)
    q[-37:, 1] += 3 * (.5 - .5 * np.cos(np.linspace(0, np.pi, 37)))
    q[-4:, 1] = 15
    return q


O.camino = camino


def muro(o):
    o.material = 'muro'
    # La cara del muro es el plano z = 0, donde se apoya el chapetón (mira a −z).
    o.caja((-512, 500, 70.5), (800, 1000, 140), 3, 2.5, 0, bisel=2)
    o.caja((-512, 1012, 70.5), (830, 24, 170), 3, 2.2, 0, bisel=2)      # remate
    # Regla 23: pocas marcas con causa. La llave gotea: abajo queda la orilla de la humedad,
    # ondulada y más alta justo bajo la llave. Y una grieta chica que baja de la esquina.
    x = np.linspace(-760, -250, 60)
    # (Pasada 2: con 95 mm de pico bajo la llave parecía el dibujo de un cerro.)
    y = 150 + 45 * np.exp(-((x + 512) / 150) ** 2) + 6 * np.sin(x / 23) + 3 * np.sin(x / 9.5)
    o.trazo(np.c_[x, y, np.full(60, -.2)], .75, (.35, .35), (0, 0, -1))
    o.trazo(O.curva([(-905, 985, -.2), (-872, 930, -.2), (-878, 872, -.2), (-850, 815, -.2)], 30), .85, (.05, .6), (0, 0, -1))
    o.material = 'metal'


def modelo():
    o = O.modelo()
    muro(o)
    return o
