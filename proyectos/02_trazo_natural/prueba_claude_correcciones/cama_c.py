"""Cama individual corregida (encargo 45).

Usa `prueba_claude_cuarto/cama.py` (encargo 38) tal cual, leído de su carpeta, y cambia solo
lo que toca el piso. Las funciones que cambian están copiadas aquí y marcadas con «45»:
`cubrir` (solo cuando la llama la cobija) y `cobija`. El bastidor, el colchón, la sábana, la
almohada y la cobija sobre la cama quedan iguales.

La falla (revisión del director del cuarto del hijo, punto 1): la cobija llegaba al piso
doblada en ángulo recto, como papel: bajaba derecha, daba una vuelta de 2 cm y se tendía
plana. La tela pesada no hace eso:
- Al llegar abajo da una vuelta ancha, de 7.5 cm de radio: no se quiebra.
- Lo que sobra en el piso se amontona en ondas que suben y bajan. Cada tramo de tela mide lo
  mismo que estirado (regla 14): la onda se calcula por su largo, con su ángulo.
- Las ondas no son iguales a lo largo de la orilla: su alto y su largo cambian (regla 11).
- La cobija es 12 cm más ancha (1.68 m en vez de 1.56 m, medida común de cobija individual
  [SIN VERIFICAR]) para que haya tela que amontonar.
- Los dobleces del montón son una sola línea cada uno, calculada para cada cámara (regla 20,
  `tinta_claude38.py`). La parte que cuelga y la del piso son una pieza aparte de la tela,
  sin junta visible, para que la línea por salto de profundidad no las parta en puntitos.
"""
import base45
base45.preparar('tinta_claude38.py', 'prueba_claude_cuarto')
from tinta import np, pi
O = base45.original('prueba_claude_cuarto', 'cama')

O.W1 = 1000          # 45: antes 880
RB = 75.             # 45: radio de la vuelta al llegar al piso
CORTE = 300.         # 45: a partir de aquí (a lo ancho del paño) la cobija cuelga: pieza aparte
_cubrir_original = O.cubrir


def monton(t, m, n=48):
    """45: tela que sobra en el piso. Por cada tramo de su largo `m` se decide cuánto sube
    (ondas que se apagan: la tela se junta cerca de la cama y la orilla libre queda en el
    piso) y avanza lo que le queda, así cada tramo mide lo mismo que estirado (regla 14).
    `t` es la posición a lo largo de la orilla. Devuelve cuánto avanza, cuánto sube y el
    ángulo al final.
    (Pasada 2: con ondas parejas, la orilla libre quedaba en el aire y desde los pies la
    cobija parecía una lona parada.)"""
    t, m = np.broadcast_arrays(np.asarray(t, float), np.asarray(m, float))
    H0 = 46 * (.72 + .28 * np.sin(t / 230 + .7)) * (.9 + .1 * np.sin(t / 97 + 2.3))
    lam = 200 + 60 * np.sin(t / 260 + 1.9) + 22 * np.sin(t / 97)
    s = np.linspace(0, 1, n)
    sig = m[..., None] * s
    H = H0[..., None] * np.exp(-sig / 230)
    y = H * .5 * (1 - np.cos(2 * pi * sig / lam[..., None]))
    ds = m / (n - 1)
    dy = np.diff(y, axis=-1)
    dx = np.sqrt(np.maximum(ds[..., None] ** 2 - dy ** 2, (.15 * ds[..., None]) ** 2))
    xf = dx.sum(-1)
    th = np.arctan2(dy[..., -1], dx[..., -1])
    return xf, y[..., -1], np.where(m > 0, th, 0.)


def cubrir(x, z, h=0., R=O.RC, flare=.06, cabecera=True, piso_y=4., libre=0., ondas=None):
    """Copia de `cama.cubrir`. Solo la cobija pasa `ondas`; para el colchón y la sábana se
    llama a la original sin cambios."""
    if ondas is None:
        return _cubrir_original(x, z, h, R, flare, cabecera, piso_y, libre, ondas)
    MW, MD, TOP = O.MW, O.MD, O.TOP
    x, z, h = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float), np.asarray(h, float))
    dx = O.exceso(np.abs(x) - (MW / 2 - R), 10.)
    zz = np.where(z > 0, z if cabecera else np.minimum(z, MD / 2 - R), z)
    dz = O.exceso(np.abs(zz) - (MD / 2 - R), 10.)
    d = np.hypot(dx, dz)
    co, si = dx / (d + 1e-7), dz / (d + 1e-7)
    a = np.minimum(d / R, pi / 2)
    L = np.maximum(d - R * pi / 2, 0)
    alto = TOP - R - piso_y
    # 45: cae derecho, da una vuelta ancha y lo que sobra se amontona.
    caida = alto - RB
    L1 = np.minimum(L, caida)
    phi = np.clip(L - caida, 0, pi / 2 * RB) / RB
    m = np.maximum(L - caida - pi / 2 * RB, 0)
    t = np.where(dx >= dz, zz, x)
    xf, yf, thf = monton(t, m)
    lib = libre * np.clip(L / 70, 0, 1) ** .7 * co ** 2
    fuera = R * np.sin(a) + L1 * flare + RB * (1 - np.cos(phi)) + xf + lib
    fuera = fuera + ondas(t, L, m)
    y = TOP - R * (1 - np.cos(a)) - L1 - RB * np.sin(phi) + yf
    nx = np.where(L <= 0, np.sin(a), np.where(L < caida, 1., np.where(m <= 0, np.cos(phi), -np.sin(thf))))
    ny = np.where(L <= 0, np.cos(a), np.where(L < caida, 0., np.where(m <= 0, np.sin(phi), np.cos(thf))))
    px = np.sign(x) * (np.abs(x) - dx + (fuera + h * nx) * co)
    pz = np.sign(zz) * (np.abs(zz) - dz + (fuera + h * nx) * si)
    return np.stack([px, y + h * ny, pz], axis=-1)


O.cubrir = cubrir


def cobija(o):
    """Copia de `cama.cobija` con «45»: la parte que cuelga es pieza aparte con sus dobleces
    calculados, y los pliegues de la caída terminan antes del montón."""
    W0, W1, LB, L1, LARGO = O.W0, O.W1, O.LB, O.L1, O.LARGO
    MW, ORIGEN, NV = O.MW, O.ORIGEN, O.NV
    cobija_linea, cobija_punto, lipA, rhoA, rhoB = O.cobija_linea, O.cobija_punto, O.lipA, O.rhoA, O.rhoB
    o.material = "tela"
    w = np.linspace(W0, W1, 241)          # 45: más fino a lo ancho, por el montón
    s = np.r_[np.linspace(0, LB - 60, 50), np.linspace(LB - 60, LARGO, 380)[1:]]
    W, S = np.meshgrid(w, s)
    P = cobija_punto(W, S)
    k = int(np.searchsorted(w, CORTE))
    o.superficie(P[:, :k + 1], 2.6)
    o.material = "tela_lisa"
    o.superficie(P[:, k:], 2.6)
    o.pliegue_vivo(P[:, k:], 1.35, minimo=6., largo=18, hueco=5)
    o.material = "tela"
    ww = np.linspace(W0 + 20, W1 - 20, 160)
    for s0 in (20, LARGO - 20):
        o.trazo(cobija_linea(ww, np.full(160, s0)), 1.2, (.02, .02))
    ss = np.linspace(20, LARGO - 20, 420)
    for w0 in (W0 + 20, W1 - 20):
        o.trazo(cobija_linea(np.full(420, w0), ss), 1.2, (.02, .02))
    for s0, peso in ((LARGO - 140, 1.0), (LARGO - 110, 1.35)):
        o.trazo(cobija_linea(ww, np.full(160, s0)), peso, (.01, .01))
    wd = np.linspace(W0 + 30, MW / 2 - ORIGEN[0] + 40, 120)
    sa = lipA(wd) + pi * rhoA(wd) * .5
    hacia = np.array([NV[0], 0, NV[1]])
    o.trazo(cobija_punto(wd, sa) + 4 * hacia, 1.7, (.06, .35))
    sb = lipA(wd) + pi * rhoA(wd) + L1 + 30 * np.sin(wd / 250) + pi * rhoB(wd) * .5
    # 45: esta línea salía punteada (regla 9): iba a 4 mm del rollo y su propia tela la tapaba
    # a ratos. Ahora va 4.5 mm afuera por la normal de la tela y 3 mm hacia los pies.
    o.trazo(cobija_linea(wd, sb, 4.5) - 3 * hacia, 1.55, (.08, .4))
    sB2 = LB + pi * 60 + L1 + pi * 30
    for kk, (w0, w1, s0, s1, p) in enumerate(((-420, -330, sB2 + 40, sB2 + 260, 1.5), (-80, -20, sB2 + 30, sB2 + 200, 1.35),
                                              (260, 330, sB2 + 60, sB2 + 300, 1.45), (-250, -300, 60, 420, 1.3),
                                              (40, 120, 120, 520, 1.2), (-560, -520, 300, 620, 1.25))):
        t = np.linspace(0, 1, 40)
        ww_ = w0 + (w1 - w0) * t + 18 * np.sin(t * pi)
        o.trazo(cobija_linea(ww_, s0 + (s1 - s0) * t), p, (.3, .5))
    sA0 = LB + pi * 34
    for (w0, w1, s0, s1, p_) in ((20, 150, sA0 + 90, sA0 + 330, 1.35), (-200, -90, sA0 + 60, sA0 + 250, 1.25),
                                 (-420, -330, sA0 + 120, sA0 + 380, 1.2), (110, 240, sA0 + 380, sA0 + 500, 1.15),
                                 (-60, 60, 30, 160, 1.2), (-380, -300, 40, 200, 1.15), (200, 300, 20, 140, 1.1)):
        t = np.linspace(0, 1, 40)
        ww_ = w0 + (w1 - w0) * t + 14 * np.sin(t * pi * 1.3)
        o.trazo(cobija_linea(ww_, s0 + (s1 - s0) * t), p_, (.3, .5))
    for kk, s0 in enumerate((80, 260, 430, 600, 820, 1010, 1230, 1500, 1700)):
        w0 = MW / 2 - ORIGEN[0] + 60 + 25 * (kk % 3)
        ww_ = np.linspace(w0, W1 - 40 - 30 * (kk % 2), 60)
        q = cobija_linea(ww_, np.full(60, s0) + 12 * np.sin(ww_ / 80))
        # 45: el pliegue de la caída termina donde la tela empieza a doblarse hacia el piso;
        # en el montón mandan los dobleces calculados.
        alto_fin = 95 + 30 * (kk % 3)
        dentro = np.flatnonzero(q[:, 1] < alto_fin)
        if len(dentro):
            q = q[:max(dentro[0], 4)]
        o.trazo(q, 1.2 + .2 * (kk % 2), (.35, .45))
    o.material = "madera"


O.cobija = cobija


def cama(v=3):
    return O.cama(v)
