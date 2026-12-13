"""Juguetes del cuarto del hijo, corregidos (encargo 45). Parten de
`prueba_claude_cuarto/juguetes.py` (encargo 38): mismas medidas y mismas costuras del balón.

La falla (revisión del director): el trompo casi no se reconoce; el balón y la camioneta se
ven simples junto a los objetos de Astra. Se agregan piezas reales, material y uso:

Trompo
- Quieto, un trompo no se para en su punta: se acuesta y se apoya en la punta y en el hombro
  (regla 1). Así lo deja el niño en el piso, y así sale en el cuarto.
- Piezas: cuerpo torneado con dos ranuras arriba, botón con su cuello, púa de metal con su
  casquillo. El cordón da tres vueltas en la parte de abajo y la cola queda en el piso; en la
  punta lleva su ficha (corcholata aplastada), como se juega en México [SIN VERIFICAR: uso
  común, no hay fuente escrita].
- Uso: tres quiñas (los golpes que dejan las púas de otros trompos) en el cuerpo.

Balón
- Los gajos se inflan entre costura y costura: la costura queda hundida 1.5 mm y la silueta
  deja de ser un círculo de compás.
- Se apoya en el piso: abajo se aplana 3 mm por su peso.
- Válvula en un gajo y dos raspones en otro (lo patean contra la banqueta).

Camioneta de lámina
- El frente mira hacia la cámara de 0° como todo el catálogo (antes miraba de lado).
- Salpicaderas sobre las cuatro ruedas, estribos, ejes, defensa de atrás, orilla enrollada de
  la caja (así se dobla la lámina para que no corte), parrilla estampada, raya del cofre,
  puertas con su manija y pestañas dobladas donde la cabina se ensambla al chasis.
- Uso: una abolladura en la caja y la llanta chueca que ya tenía.
"""
import base45
base45.preparar('tinta_claude38.py', 'prueba_claude_cuarto')
from tinta import Dibujo, curva, aro, np, pi
from blandos import gauss
from piezas import poner, rx, ry, rz
J = base45.original('prueba_claude_cuarto', 'juguetes')


def tira(o, camino, ancho, grueso, lateral, peso=2.2):
    """Lámina o cinta: sección de rectángulo redondo a lo largo de un camino."""
    c = np.asarray(camino, float)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    l = np.broadcast_to(np.asarray(lateral, float), c.shape).copy()
    l = l - t * (t * l).sum(1)[:, None]
    l /= np.linalg.norm(l, axis=1, keepdims=True)
    n = np.cross(t, l)
    k = np.linspace(0, 2 * pi, 24, endpoint=False)
    cx = np.clip(np.cos(k) * 1.25, -1, 1) * ancho / 2
    cy = np.clip(np.sin(k) * 1.6, -1, 1) * grueso / 2
    pts = c[:, None, :] + cx[None, :, None] * l[:, None, :] + cy[None, :, None] * n[:, None, :]
    o.superficie(pts, peso, True, True)


# --- Balón ---------------------------------------------------------------------------

def balon(v=3, r=102):
    o = Dibujo()
    R = rz(17) @ rx(31) @ ry(9)
    arcos = J.costuras()
    t = np.linspace(0, 1, 14)[:, None]
    muestras = np.vstack([(a * (1 - t) + b * t) for a, b in arcos])
    muestras /= np.linalg.norm(muestras, axis=1, keepdims=True)
    muestras = muestras @ R.T
    # Esfera con los gajos inflados: hundida en las costuras.
    th = np.linspace(0, pi, 121)
    ph = np.linspace(0, 2 * pi, 181)
    T, P = np.meshgrid(th, ph, indexing='ij')
    d = np.stack([np.sin(T) * np.cos(P), -np.cos(T), np.sin(T) * np.sin(P)], axis=-1)

    def radio(dirs):
        D = np.asarray(dirs, float).reshape(-1, 3)
        cosmax = np.full(len(D), -1.)
        for k in range(0, len(muestras), 300):
            cosmax = np.maximum(cosmax, (D @ muestras[k:k + 300].T).max(1))
        cosmax = cosmax.reshape(np.shape(dirs)[:-1])
        ang = np.arccos(np.clip(cosmax, -1, 1)) * r          # mm hasta la costura más cercana
        return r - 1.5 * np.exp(-(ang / 3.2) ** 2) + .8 * (1 - np.exp(-(ang / 14) ** 2))

    def apoyar(p):
        # Se aplana abajo por su peso (3 mm), con transición suave.
        y = p[..., 1]
        a = y - 3.
        p[..., 1] = 3. + .5 * (a + np.sqrt(a * a + 6. ** 2)) - 3
        return p

    S = apoyar(d * radio(d)[..., None] + [0, r, 0])
    o.material = "plastico"
    o.superficie(S, 2.5)
    o.material = "madera"
    for a, b in arcos:
        q = a * (1 - t) + b * t
        q /= np.linalg.norm(q, axis=1, keepdims=True)
        q = q @ R.T
        rr = radio(q) + .6
        p = apoyar(q * rr[:, None] + [0, r, 0])
        o.trazo(p, 1.1, (.02, .02), q.mean(0))
    # Válvula: un aro chico en un gajo de arriba.
    c = np.array([.35, .78, -.52])
    c /= np.linalg.norm(c)
    u = np.cross(c, [0, 0, 1.])
    u /= np.linalg.norm(u)
    w = np.cross(c, u)
    a = np.linspace(0, 2 * pi, 30)
    q = c + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * (3.2 / r)
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    o.trazo(q * (radio(q) + .5)[:, None] + [0, r, 0], 1.0, 0, c)
    # Raspones: dos rayas cortas y curvas en un gajo del frente.
    for k, (c0, giro_, largo) in enumerate((((-.2, .1, -1.), 20, .2), ((-.12, .18, -1.), 32, .14))):
        c = np.array(c0) / np.linalg.norm(c0)
        u = np.cross(c, [0, 1., 0])
        u /= np.linalg.norm(u)
        w = np.cross(c, u)
        s = np.linspace(-1, 1, 16)
        g = np.radians(giro_)
        q = c + largo * (s[:, None] * (np.cos(g) * u + np.sin(g) * w)) + .02 * (s ** 2)[:, None] * w
        q /= np.linalg.norm(q, axis=1, keepdims=True)
        o.trazo(apoyar(q * (radio(q) + .5)[:, None] + [0, r, 0]), .8 - .1 * k, (.4, .4), c)
    return o


# --- Camioneta -----------------------------------------------------------------------

def camioneta(v=3):
    """Camioneta de lámina de 18 cm. Se arma con el frente hacia -X (como la original) y al
    final se gira para que mire a -Z, como el resto del catálogo."""
    o = Dibujo()
    o.material = "metal"
    yb = 22
    o.caja((10, yb + 14, 0), (176, 20, 78), 4, 2.4, 1.1, bisel=2.5)
    for z in (-36, 36):
        o.caja((57, yb + 36, z), (80, 26, 4), 1.5, 2.2, 0, bisel=1)
    o.caja((97, yb + 36, 0), (4, 26, 76), 1.5, 2.2, 0, bisel=1)
    o.caja((-58, yb + 34, 0), (52, 20, 74), 8, 2.4, 1.1, bisel=6)
    o.caja((-10, yb + 52, 0), (50, 56, 74), 9, 2.5, 1.2, bisel=7)
    for z in (-37.6, 37.6):
        q = np.array([(-30, yb + 46, z), (-30, yb + 72, z), (8, yb + 72, z), (14, yb + 60, z), (14, yb + 46, z), (-30, yb + 46, z)])
        o.trazo(curva(q, 40), 1.1, 0, (0, 0, np.sign(z)))
        # Puerta: su orilla de atrás y la de abajo, y la manija.
        o.trazo([(16.5, yb + 70, z * 1.002), (16.5, yb + 30, z * 1.002), (-28, yb + 30, z * 1.002)], .9, (.1, .1), (0, 0, np.sign(z)))
        o.trazo([(4, yb + 41, z * 1.004), (11, yb + 41, z * 1.004)], 1.3, .2, (0, 0, np.sign(z)))
        # Pestañas dobladas: la cabina se ensambla al chasis con dos lengüetas por lado.
        for x in (-26, 6):
            o.caja((x, yb + 26, z * 1.015), (6, 5, 1.2), .8, 1.4, 0, bisel=.3)
    q = np.array([(-35.6, yb + 48, -26), (-35.6, yb + 72, -26), (-35.6, yb + 72, 26), (-35.6, yb + 48, 26), (-35.6, yb + 48, -26)])
    o.trazo(q, 1.1, 0, (-1, 0, 0))
    for z in (-24, 24):
        o.trazo(aro((-84.6, yb + 36, z), 5, 'x', 20), 1.1, 0, (-1, 0, 0))
    # Parrilla estampada: cinco rayas cortas entre los faros.
    for z in np.linspace(-12, 12, 5):
        o.trazo([(-84.4, yb + 30, z), (-84.4, yb + 41, z)], .85, .2, (-1, 0, 0))
    # Raya del cofre (la lámina se dobla en medio).
    o.trazo(curva([(-82, yb + 44.4, 0), (-58, yb + 44.6, 0), (-36, yb + 44.4, 0)], 20), .9, (.15, .15), (0, 1, 0))
    o.caja((-86, yb + 18, 0), (6, 8, 80), 2, 2.2, 0, bisel=1.5)
    o.caja((100, yb + 14, 0), (5, 7, 72), 2, 2.1, 0, bisel=1.5)        # defensa de atrás
    # Orilla enrollada arriba de las paredes de la caja.
    for z in (-36, 36):
        o.tubo(np.linspace((17, yb + 49.5, z), (97, yb + 49.5, z), 20), 2.3, 1.8, 12, eje=(0, 1, 0))
    o.tubo(np.linspace((97, yb + 49.5, -36), (97, yb + 49.5, 36), 20), 2.3, 1.8, 12, eje=(0, 1, 0))
    # Abolladura en la pared izquierda de la caja: dos líneas curvas cortas.
    for k, (a, b) in enumerate((((60, yb + 31), (74, yb + 38)), ((63, yb + 28), (70, yb + 31)))):
        q = curva([(a[0], a[1], -38.3), ((a[0] + b[0]) / 2 + 2, (a[1] + b[1]) / 2 - 2.5, -38.6), (b[0], b[1], -38.3)], 16)
        o.trazo(q, .95 - .15 * k, (.35, .35), (0, 0, -1))
    # Salpicaderas sobre las ruedas y estribos entre ellas.
    for x in (-52, 62):
        a = np.linspace(pi * .04, pi * .96, 30)
        for z in (-42, 42):
            cam = np.c_[x + 27 * np.cos(a), yb + 2 + 26 * np.sin(a), np.full(30, z)]
            tira(o, cam, 20, 2, (0, 0, 1), 2.1)
    for z in (-42, 42):
        o.caja((5, yb + 6, z), (60, 3, 12), 1.2, 1.9, 0, bisel=.6)
    # Ejes y ruedas.
    o.material = "metal"
    for x in (-52, 62):
        o.tubo(np.linspace((x, yb, -40), (x, yb, 40), 12), 2.4, 1.6, 12, eje=(1, 0, 0))
    for k, (x, z) in enumerate(((-52, -42), (-52, 42), (62, -42), (62, 42))):
        w = Dibujo()
        w.torno(0, 0, [(-9, 14), (-8, 19), (-4, 22), (4, 22), (8, 19), (9, 14), (9, 0)], 2.3, n=96)
        w.torno(0, 0, [(9, 9), (11, 8), (12, 0)], 1.8, n=48)
        R = rx(90 * np.sign(z)) @ (rz(7) if k == 3 else np.eye(3))
        poner(o, w, R, (x, yb, z))
    o.material = "madera"
    f = Dibujo()
    poner(f, o, ry(-90))
    return f


# --- Trompo --------------------------------------------------------------------------

def trompo(v=3, acostado=True):
    """Trompo de madera de 10 cm, quieto, acostado en el piso con su cordón."""
    o = Dibujo()
    k = 1.28
    perfil = [(y * k, r * k) for y, r in ((0, 0), (4, 2.2), (10, 2.4), (14, 7), (24, 17), (36, 26), (48, 31), (56, 32), (62, 29),
                                          (66, 18), (68, 8), (72, 6), (76, 5), (78, 0))]
    P = np.array(perfil)
    o.torno(0, 0, perfil[2:11], 2.4, suave=True, n=120)            # cuerpo
    o.torno(0, 0, perfil[10:], 2.3, suave=True, n=96)              # botón, pieza aparte
    o.material = "metal"
    o.torno(0, 0, [(0, 0), (1.3, 2), (7.7, 2.8), (12.8, 3.1), (18.6, 3.1)], 1.9, n=48)
    o.torno(0, 0, [(9.0, 3.3), (9.8, 4.2), (12.8, 4.4), (13.8, 3.9)], 1.6, n=48)   # casquillo
    o.material = "madera"
    for y in (46 * k, 54 * k):
        r = np.interp(y, *P.T) + .6
        o.trazo(aro((0, y, 0), r, 'y', 96), 1.1, 0)
    # Ranuras del torno arriba, alrededor del botón.
    for y, w in ((60.5 * k, 1.0), (64 * k, .85)):
        r = np.interp(y, *P.T) + .4
        o.trazo(aro((0, y, 0), r, 'y', 96), w, 0)
    # Quiñas: golpes chicos en forma de media luna.
    for a, y, g in ((.6, 40 * k, 20), (2.4, 50 * k, -30), (4.1, 33 * k, 0)):
        r = np.interp(y, *P.T) + .5
        t = np.linspace(-.09, .09, 10)
        q = np.c_[r * np.cos(a + t), y + 3.5 * np.sin(np.radians(g)) * t / .09 + 1.6 * (1 - (t / .09) ** 2), r * np.sin(a + t)]
        o.trazo(q, .9, (.3, .3), (np.cos(a), .3, np.sin(a)))
    # Cordón: tres vueltas en la parte de abajo.
    t = np.linspace(0, 3 * 2 * pi, 200)
    y = 18 * k + t * (16 * k) / (6 * pi)
    r = np.interp(y, *P.T) + 2.2
    esp = np.c_[r * np.cos(t), y, r * np.sin(t)]
    o.tubo(esp, 2, 1.6, 8, eje=(0, 1, 0))
    # Se acuesta: se apoya en la púa y en el hombro.
    alto, R = 56 * k, 32 * k
    caida = 90 - np.degrees(np.arctan2(R, alto))
    G = rz(-caida)
    f = Dibujo()
    poner(f, o, G)
    piso = min(p[:, 1].min() for p, _, _ in f.formas)
    for i, (p, c, w) in enumerate(f.formas):
        f.formas[i] = (p - [0, piso, 0], c, w)
    f.lineas = [(p - [0, piso, 0], w, pu, n) for p, w, pu, n in f.lineas]
    # Cola del cordón, de la última vuelta al piso, y la ficha en la punta.
    fin = esp[-1] @ G.T - [0, piso, 0]
    pts = [fin, fin + [14, -6, -10], (fin[0] + 40, 2.2, fin[2] - 34), (fin[0] + 95, 2.2, fin[2] - 30),
           (fin[0] + 140, 2.2, fin[2] + 6), (fin[0] + 168, 2.2, fin[2] + 30)]
    cola = curva(pts, 70)
    cola[:, 1] = np.maximum(cola[:, 1], 2.2)
    f.tubo(cola, 2, 1.6, 8, eje=(0, 1, 0))
    c = cola[-1] + [12, 0, 6]
    f.material = "metal"
    a = np.linspace(0, 2 * pi, 64, endpoint=False)
    borde = 13.5 + .9 * np.sin(a * 21)
    f.superficie([np.c_[c[0] + borde * np.cos(a), np.full(64, .2), c[2] + borde * np.sin(a)],
                  np.c_[c[0] + borde * np.cos(a), np.full(64, 2.2), c[2] + borde * np.sin(a)],
                  np.c_[c[0] + 11.5 * np.cos(a), np.full(64, 3.0), c[2] + 11.5 * np.sin(a)]], 1.9, True, True)
    f.trazo(aro((c[0], 3.2, c[2]), 3.2, 'y', 30), .8, 0, (0, 1, 0))      # el agujero del cordón
    f.material = "madera"
    return f
