"""Motor de dibujo en línea de la prueba de Claude (encargo 34).

Cada línea sale de este código: un modelo 3D propio -> mapa de profundidad -> líneas visibles
-> trazos con grosor según su función. Solo numpy, scipy y PIL, en procesador.

Clases de línea (de más gruesa a más fina):
  contorno  silueta del objeto o de una pieza sobre otra
  pliegue   arista entre dos caras que se ven (canto de una tabla)
  borde     orilla de una tela delgada
  costura   vivo o costura de la tapicería, junta entre tablas, puerta del horno
  detalle   arrugas, veta, marcas de uso (afinadas en las dos puntas)
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

# Grosores en píxeles para un cuadro de 1600 px [DECISIÓN DE DISEÑO]
GROSOR = {"exterior": 3.4, "contorno": 2.4, "pliegue": 1.75, "borde": 2.0,
          "costura": 1.35, "detalle": 1.05}
ORDEN = ("contorno", "pliegue", "borde", "costura", "detalle")
TINTA = 22  # gris casi negro de la línea


# ----------------------------------------------------------------------------- giros

def rot_y(g):
    a = np.radians(g)
    return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])


def rot_x(g):
    a = np.radians(g)
    return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])


def rot_z(g):
    a = np.radians(g)
    return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


# ----------------------------------------------------------------------------- piezas

class Linea:
    """Curva 3D que se dibuja si se ve. N1/N2: normales de las dos caras de una arista."""

    def __init__(self, P, tipo, peso=1.0, afinar=None, N1=None, N2=None, cerrada=False, suavizar=0.0):
        self.P = np.asarray(P, float)
        self.tipo = tipo
        self.peso = peso
        self.afinar = tipo in ("detalle", "costura") if afinar is None else afinar
        self.N1 = None if N1 is None else np.broadcast_to(np.asarray(N1, float), self.P.shape).copy()
        self.N2 = None if N2 is None else np.broadcast_to(np.asarray(N2, float), self.P.shape).copy()
        self.cerrada = cerrada
        self.suavizar = suavizar


class Parte:
    def __init__(self, nombre, V, F, suave=True, N=None, lineas=(), transparente=False, fondo=False,
                 dos_caras=False):
        self.nombre = nombre
        self.V = np.asarray(V, float)
        self.F = np.asarray(F, int).reshape(-1, 3)
        self.suave = suave            # se buscan siluetas en la malla
        self.N = None if N is None else np.asarray(N, float)
        self.lineas = list(lineas)
        self.transparente = transparente
        self.fondo = fondo            # cuarto: no cuenta como objeto para el contorno exterior
        self.dos_caras = dos_caras    # tela: sus líneas se ven de los dos lados

    def transformar(self, R=None, t=(0, 0, 0)):
        R = np.eye(3) if R is None else np.asarray(R, float)
        t = np.asarray(t, float)
        self.V = self.V @ R.T + t
        if self.N is not None:
            self.N = self.N @ R.T
        for l in self.lineas:
            l.P = l.P @ R.T + t
            if l.N1 is not None:
                l.N1 = l.N1 @ R.T
            if l.N2 is not None:
                l.N2 = l.N2 @ R.T
        return self

    def deformar(self, f):
        """f: puntos (K,3) -> puntos (K,3). Se aplica igual a la malla y a sus líneas."""
        self.V = f(self.V)
        self.N = None
        for l in self.lineas:
            l.P = f(l.P)
        return self

    def normales(self):
        if self.N is None:
            V, F = self.V, self.F
            fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
            n = np.zeros_like(V)
            for k in range(3):
                np.add.at(n, F[:, k], fn)
            self.N = unit(n)
        return self.N


def soldar(V, F, tol=1e-6):
    clave = np.round(V / tol).astype(np.int64)
    _, idx, inv = np.unique(clave, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    return V[idx], inv[F]


def rejilla(nu, nv, cerrar_u=False):
    """Triángulos de una rejilla nu x nv (índice = i*nv + j)."""
    F = []
    iu = range(nu if cerrar_u else nu - 1)
    for i in iu:
        i2 = (i + 1) % nu
        for j in range(nv - 1):
            a, b, c, d = i * nv + j, i2 * nv + j, i2 * nv + j + 1, i * nv + j + 1
            F += [(a, b, c), (a, c, d)]
    return np.array(F, int)


# ----------------------------------------------------------------------------- constructores

def caja(nombre, lo, hi, lineas=True, peso=1.0, sin_base=False, **kw):
    """Caja de cantos vivos (madera, lámina). sin_base: cosa delgada acostada (mantel): sus
    cantos de abajo se juntan con los de arriba y no se dibujan."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    c = np.array([[lo[0], lo[1], lo[2]], [hi[0], lo[1], lo[2]], [hi[0], hi[1], lo[2]], [lo[0], hi[1], lo[2]],
                  [lo[0], lo[1], hi[2]], [hi[0], lo[1], hi[2]], [hi[0], hi[1], hi[2]], [lo[0], hi[1], hi[2]]])
    caras = {(0, -1): [0, 3, 7, 4], (0, 1): [1, 5, 6, 2], (1, -1): [0, 4, 5, 1], (1, 1): [3, 2, 6, 7],
             (2, -1): [0, 1, 2, 3], (2, 1): [4, 7, 6, 5]}
    V, F = [], []
    for q in caras.values():
        b = len(V)
        V += [c[i] for i in q]
        F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    L = []
    if lineas:
        def n(eje, s):
            v = np.zeros(3)
            v[eje] = s
            return v
        aristas = [(0, 1, (1, -1), (2, -1)), (1, 2, (0, 1), (2, -1)), (2, 3, (1, 1), (2, -1)), (3, 0, (0, -1), (2, -1)),
                   (4, 5, (1, -1), (2, 1)), (5, 6, (0, 1), (2, 1)), (6, 7, (1, 1), (2, 1)), (7, 4, (0, -1), (2, 1)),
                   (0, 4, (0, -1), (1, -1)), (1, 5, (0, 1), (1, -1)), (2, 6, (0, 1), (1, 1)), (3, 7, (0, -1), (1, 1))]
        for a, b, f1, f2 in aristas:
            if sin_base and c[a][1] == lo[1] and c[b][1] == lo[1]:
                continue
            P = np.linspace(c[a], c[b], 2)
            L.append(Linea(P, "arista", peso, False, n(*f1), n(*f2)))
    return Parte(nombre, V, F, suave=False, lineas=L, **kw)


def poliedro(nombre, verts, caras, peso=1.0, **kw):
    """Sólido convexo de caras planas y cantos vivos (patas, cuñas)."""
    verts = np.asarray(verts, float)
    centro = verts.mean(0)
    V, F, nc = [], [], []
    for cara in caras:
        pts = verts[cara]
        n = unit(np.cross(pts[1] - pts[0], pts[2] - pts[0]))
        orden = list(cara)
        if np.dot(n, pts.mean(0) - centro) < 0:
            n, orden = -n, orden[::-1]
        b = len(V)
        V += list(verts[orden])
        for k in range(1, len(orden) - 1):
            F.append((b, b + k, b + k + 1))
        nc.append(n)
    aristas = {}
    for fi, cara in enumerate(caras):
        for a, b in zip(cara, list(cara[1:]) + [cara[0]]):
            aristas.setdefault(tuple(sorted((a, b))), []).append(fi)
    L = [Linea(verts[[a, b]], "arista", peso, False, nc[f[0]], nc[f[1]])
         for (a, b), f in aristas.items() if len(f) == 2]
    return Parte(nombre, V, F, suave=False, lineas=L, **kw)


def tronco(nombre, abajo, arriba, y0, y1, cx=0.0, cz=0.0, corrida=(0.0, 0.0), **kw):
    """Pata de sección cuadrada que se adelgaza. `corrida`: cuánto se abre la punta de abajo (x, z)."""
    ax, az = (abajo, abajo) if np.isscalar(abajo) else abajo
    bx, bz = (arriba, arriba) if np.isscalar(arriba) else arriba
    dx, dz = corrida
    v = [(cx + dx - ax / 2, y0, cz + dz - az / 2), (cx + dx + ax / 2, y0, cz + dz - az / 2),
         (cx + dx + ax / 2, y0, cz + dz + az / 2), (cx + dx - ax / 2, y0, cz + dz + az / 2),
         (cx - bx / 2, y1, cz - bz / 2), (cx + bx / 2, y1, cz - bz / 2),
         (cx + bx / 2, y1, cz + bz / 2), (cx - bx / 2, y1, cz + bz / 2)]
    caras = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return poliedro(nombre, v, caras, **kw)


def prisma(nombre, contorno, y0, y1, esquina=35.0, peso=1.0, tapa_abajo=True, filas=2, **kw):
    """Extrusión vertical de un contorno convexo en xz (antihorario visto desde arriba).
    Las esquinas de más de `esquina` grados quedan vivas; las curvas, lisas."""
    C = np.asarray(contorno, float)
    K = len(C)
    seg = np.roll(C, -1, 0) - C
    nseg = unit(np.stack([seg[:, 1], -seg[:, 0]], 1))       # normal hacia afuera (contorno antihorario en x,z)
    # comprobar orientación: el área con signo
    area = np.sum(C[:, 0] * np.roll(C[:, 1], -1) - np.roll(C[:, 0], -1) * C[:, 1])
    if area < 0:
        nseg = -nseg
    nprev = np.roll(nseg, 1, 0)
    giro = np.degrees(np.arccos(np.clip(np.sum(nseg * nprev, 1), -1, 1)))
    viva = giro > esquina
    nprom = unit(nseg + nprev)
    ys = np.linspace(y0, y1, filas)
    V, N, F = [], [], []
    for k in range(K):
        k2 = (k + 1) % K
        na = nseg[k] if viva[k] else nprom[k]
        nb = nseg[k] if viva[k2] else nprom[k2]
        b = len(V)
        for y in ys:
            V += [(C[k, 0], y, C[k, 1]), (C[k2, 0], y, C[k2, 1])]
            N += [(na[0], 0, na[1]), (nb[0], 0, nb[1])]
        for r in range(filas - 1):
            a0, a1, c0, c1 = b + 2 * r, b + 2 * r + 1, b + 2 * r + 2, b + 2 * r + 3
            F += [(a0, a1, c1), (a0, c1, c0)]
    # tapas en abanico
    centro = C.mean(0)
    for y, s in ((y1, 1), (y0, -1)):
        if s < 0 and not tapa_abajo:
            continue
        b = len(V)
        V.append((centro[0], y, centro[1]))
        N.append((0, s, 0))
        for k in range(K):
            V.append((C[k, 0], y, C[k, 1]))
            N.append((0, s, 0))
        for k in range(K):
            F.append((b, b + 1 + k, b + 1 + (k + 1) % K))
    L = []
    nl = np.array([nprom[k] if not viva[k] else unit(nseg[k] + nprev[k]) for k in range(K)])
    for y, s in ((y1, 1), (y0, -1)):
        if s < 0 and not tapa_abajo:
            continue
        P = np.array([(C[k, 0], y, C[k, 1]) for k in list(range(K)) + [0]])
        lados = np.array([(nl[k % K, 0], 0, nl[k % K, 1]) for k in list(range(K)) + [0]])
        L.append(Linea(P, "arista", peso, False, lados, (0, s, 0), cerrada=True))
    for k in np.nonzero(viva)[0]:
        P = np.array([(C[k, 0], y0, C[k, 1]), (C[k, 0], y1, C[k, 1])])
        L.append(Linea(P, "arista", peso, False, (nprev[k, 0], 0, nprev[k, 1]), (nseg[k, 0], 0, nseg[k, 1])))
    return Parte(nombre, V, F, suave=True, N=N, lineas=L, **kw)


def rect_redondo(ancho, fondo, r, n=6, cx=0.0, cz=0.0, radios=None):
    """Contorno xz de un rectángulo con esquinas redondeadas (antihorario visto desde arriba)."""
    hx, hz = ancho / 2, fondo / 2
    radios = radios or [r] * 4
    puntos = []
    esquinas = [(hx, hz, 0), (-hx, hz, 90), (-hx, -hz, 180), (hx, -hz, 270)]
    for (sx, sz, a0), rr in zip(esquinas, radios):
        ccx = sx - np.sign(sx) * rr
        ccz = sz - np.sign(sz) * rr
        if rr <= 0.01:
            puntos.append((sx, sz))
            continue
        for a in np.radians(np.linspace(a0, a0 + 90, n)):
            puntos.append((ccx + rr * np.cos(a), ccz + rr * np.sin(a)))
    P = np.array(puntos) + (cx, cz)
    return P[::-1]


def revolucion(nombre, perfil, n=48, vivas=(), peso=1.0, lineas_vivas=True, **kw):
    """Superficie de revolución sobre el eje y. perfil: [(radio, y), ...] de abajo hacia arriba.
    Los índices en `vivas` son esquinas del perfil: se duplican y llevan su línea."""
    Pf = np.asarray(perfil, float)
    t = np.diff(Pf, axis=0)
    ns = unit(np.stack([t[:, 1], -t[:, 0]], 1))   # normal (r, y) de cada tramo
    filas, normales, marcas = [], [], []
    for i in range(len(Pf)):
        antes = ns[i - 1] if i > 0 else ns[0]
        despues = ns[i] if i < len(ns) else ns[-1]
        if i in vivas and 0 < i < len(Pf) - 1:
            filas += [Pf[i], Pf[i]]
            normales += [antes, despues]
            marcas.append((len(filas) - 2, antes, despues))
        else:
            filas.append(Pf[i])
            normales.append(unit(antes + despues))
    filas, normales = np.array(filas), np.array(normales)
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ca, sa = np.cos(ang), np.sin(ang)
    V = np.zeros((n, len(filas), 3))
    N = np.zeros_like(V)
    V[..., 0] = ca[:, None] * filas[None, :, 0]
    V[..., 1] = filas[None, :, 1]
    V[..., 2] = sa[:, None] * filas[None, :, 0]
    N[..., 0] = ca[:, None] * normales[None, :, 0]
    N[..., 1] = normales[None, :, 1]
    N[..., 2] = sa[:, None] * normales[None, :, 0]
    m = len(filas)
    F = []
    for i in range(n):
        i2 = (i + 1) % n
        for j in range(m - 1):
            if j in [k for k, _, _ in marcas]:
                continue  # fila duplicada: sin cara entre las dos copias
            a, b, c, d = i * m + j, i2 * m + j, i2 * m + j + 1, i * m + j + 1
            F += [(a, b, c), (a, c, d)]
    L = []
    if lineas_vivas:
        cang = np.linspace(0, 2 * np.pi, n * 2 + 1)
        for k, na, nb in marcas:
            r, y = filas[k]
            if r < 1e-6:
                continue
            P = np.stack([np.cos(cang) * r, np.full_like(cang, y), np.sin(cang) * r], 1)
            N1 = np.stack([np.cos(cang) * na[0], np.full_like(cang, na[1]), np.sin(cang) * na[0]], 1)
            N2 = np.stack([np.cos(cang) * nb[0], np.full_like(cang, nb[1]), np.sin(cang) * nb[0]], 1)
            L.append(Linea(P, "arista", peso, False, N1, N2, cerrada=True))
    return Parte(nombre, V.reshape(-1, 3), F, suave=True, N=N.reshape(-1, 3), lineas=L, **kw)


def marcos(camino):
    """Marcos de transporte paralelo a lo largo de una curva."""
    P = np.asarray(camino, float)
    T = unit(np.gradient(P, axis=0))
    a = np.array([0, 1, 0]) if abs(T[0, 1]) < .9 else np.array([1, 0, 0])
    U = [unit(np.cross(T[0], a))]
    for i in range(1, len(P)):
        u = U[-1] - T[i] * np.dot(U[-1], T[i])
        U.append(unit(u))
    U = np.array(U)
    W = np.cross(T, U)
    return T, U, W


def tubo(nombre, camino, radio, n=12, tapas=True, peso=1.0, **kw):
    P = np.asarray(camino, float)
    T, U, W = marcos(P)
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rr = np.broadcast_to(np.asarray(radio, float), (len(P),))
    D = np.cos(ang)[None, :, None] * U[:, None, :] + np.sin(ang)[None, :, None] * W[:, None, :]
    V = P[:, None, :] + rr[:, None, None] * D
    F = []
    for i in range(len(P) - 1):
        for j in range(n):
            j2 = (j + 1) % n
            a, b, c, d = i * n + j, (i + 1) * n + j, (i + 1) * n + j2, i * n + j2
            F += [(a, b, c), (a, c, d)]
    V = V.reshape(-1, 3)
    N = D.reshape(-1, 3)
    L = []
    F = list(F)
    V, N = list(V), list(N)
    if tapas:
        for extremo, s in ((0, -1), (len(P) - 1, 1)):
            b = len(V)
            V.append(P[extremo])
            N.append(T[extremo] * s)
            for j in range(n):
                V.append(P[extremo] + rr[extremo] * D[extremo, j])
                N.append(T[extremo] * s)
            for j in range(n):
                F.append((b, b + 1 + j, b + 1 + (j + 1) % n))
            cang = np.linspace(0, 2 * np.pi, 2 * n + 1)
            anillo = P[extremo] + rr[extremo] * (np.cos(cang)[:, None] * U[extremo] + np.sin(cang)[:, None] * W[extremo])
            lados = np.cos(cang)[:, None] * U[extremo] + np.sin(cang)[:, None] * W[extremo]
            L.append(Linea(anillo, "arista", peso, False, lados, T[extremo] * s, cerrada=True))
    return Parte(nombre, V, F, suave=True, N=N, lineas=L, **kw)


def lamina(nombre, G, bordes=("u0", "u1", "v0", "v1"), peso=1.0, **kw):
    """Tela delgada: G es una rejilla (nu, nv, 3). Las orillas pedidas se dibujan como 'borde'."""
    G = np.asarray(G, float)
    nu, nv, _ = G.shape
    F = rejilla(nu, nv)
    L = []
    for b in bordes:
        P = {"u0": G[0], "u1": G[-1], "v0": G[:, 0], "v1": G[:, -1]}[b]
        L.append(Linea(P, "borde", peso, False))
    return Parte(nombre, G.reshape(-1, 3), F, suave=True, lineas=L, **kw)


# --------------------------------------------------------- caja blanda (cojines, brazos, respaldo)

def _ejes(h, r, k=6, paso=45.0):
    m = max(2, int(np.ceil(2 * (h - r) / paso)))
    dentro = np.linspace(-(h - r), h - r, m + 1)
    filete = (h - r) + r * np.tan(np.linspace(0, np.pi / 4, k + 1))[1:]
    return np.concatenate([-filete[::-1], dentro, filete])


class CajaBlanda:
    """Caja de cantos redondos (tapicería). Se construye centrada en el origen; luego se deforma
    y se coloca. Las costuras (vivos) se generan sobre la superficie exacta, antes de deformar."""

    def __init__(self, tam, r, paso=45.0, k=6):
        self.h = np.asarray(tam, float) / 2
        self.r = np.minimum(np.asarray(r, float) * np.ones(3), self.h * .999)
        ax = [_ejes(self.h[i], self.r[i], k, paso) for i in range(3)]
        V, F = [], []
        for eje in range(3):
            o1, o2 = [e for e in range(3) if e != eje]
            for s in (-1, 1):
                A, B = np.meshgrid(ax[o1], ax[o2], indexing="ij")
                P = np.zeros(A.shape + (3,))
                P[..., o1], P[..., o2], P[..., eje] = A, B, s * self.h[eje]
                b = len(V)
                V += list(P.reshape(-1, 3))
                f = rejilla(A.shape[0], A.shape[1]) + b
                if (s > 0) != ((o1, o2, eje) in ((1, 2, 0), (2, 0, 1), (0, 1, 2))):
                    f = f[:, ::-1]
                F += list(f)
        V, F = soldar(np.array(V), np.array(F), 1e-6)
        self.V = self.mapear(V)
        self.F = F

    def mapear(self, P):
        dentro = np.clip(P, -(self.h - self.r), self.h - self.r)
        d = P - dentro
        n = np.linalg.norm(d / self.r, axis=1, keepdims=True)
        return dentro + d / np.maximum(n, 1e-12)

    def lazo(self, eje, s, alto=0.5, tramo=None):
        """Costura alrededor de la cara (eje, s). alto=0.5: a media curva del canto (el vivo);
        alto cerca de 1: ya sobre la cara. Recorre las 4 esquinas y los 4 lados."""
        o1, o2 = [e for e in range(3) if e != eje]
        h, r = self.h, self.r
        a1, a2 = h[o1] - r[o1], h[o2] - r[o2]
        pts = []
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for a in np.radians(np.linspace(a0, a0 + 90, 16)):
                pts.append((sx * a1, sy * a2, np.cos(a), np.sin(a)))
        pts.append(pts[0])
        pts = np.array(pts)
        dens = [pts[0]]
        for p, q in zip(pts[:-1], pts[1:]):
            k = max(1, int(np.hypot(q[0] - p[0], q[1] - p[1]) / 15))
            for j in range(1, k + 1):
                dens.append(p + (q - p) * j / k)
        pts = np.array(dens)
        el = np.radians(90 * alto)
        dirs = np.zeros((len(pts), 3))
        dirs[:, o1] = pts[:, 2] * np.cos(el)
        dirs[:, o2] = pts[:, 3] * np.cos(el)
        dirs[:, eje] = s * np.sin(el)
        res = np.zeros((len(pts), 3))
        res[:, o1], res[:, o2] = pts[:, 0], pts[:, 1]
        res[:, eje] = s * (h[eje] - r[eje])
        return res + dirs * r

    def parte(self, nombre, **kw):
        return Parte(nombre, self.V.copy(), self.F.copy(), suave=True, **kw)


def almohada(nombre, ancho, alto, grueso, nu=40, nv=40, meter=0.15, arrugas=True):
    """Cojín de dos lienzos cosidos en la orilla. El relleno tira de la tela: los lados se meten
    hacia el centro, las esquinas quedan delgadas como 'orejas' y ahí se arruga la funda.
    Plano xy (ancho x alto), grueso en z; el frente mira a +z."""
    hx, hy = ancho / 2, alto / 2

    def punto(U, Vv, s):
        X = U * hx * (1 - meter * (1 - U**2) * np.abs(Vv) ** 2.5)
        Y = Vv * hy * (1 - meter * (1 - Vv**2) * np.abs(U) ** 2.5)
        Z = s * grueso / 2 * np.clip(1 - U**2, 0, 1) ** .5 * np.clip(1 - Vv**2, 0, 1) ** .5
        return np.stack([X, Y, Z], -1)

    t = np.sin(np.linspace(-np.pi / 2, np.pi / 2, nu))     # más denso en las orillas
    U, Vv = np.meshgrid(t, np.sin(np.linspace(-np.pi / 2, np.pi / 2, nv)), indexing="ij")
    partes = []
    for s in (1, -1):
        p = lamina(f"{nombre}_{'frente' if s > 0 else 'atras'}", punto(U, Vv, s), bordes=())
        if s < 0:
            p.F = p.F[:, ::-1]
        partes.append(p)
    o = np.linspace(-1, 1, 60)
    uno = np.ones_like(o)
    orilla = np.concatenate([punto(o, -uno, 0), punto(uno, o, 0), punto(o[::-1], uno, 0), punto(-uno, o[::-1], 0)])
    partes[0].lineas.append(Linea(orilla, "costura", 1.2, False, cerrada=True))
    if arrugas:
        # de cada esquina sale un pliegue corto hacia el centro (la costura jala la tela)
        for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            for s, parte in ((1, partes[0]), (-1, partes[1])):
                k = np.linspace(0, 1, 14)
                uu = sx * (0.93 - 0.40 * k)
                vv = sy * (0.90 - 0.34 * k) + sy * 0.05 * np.sin(np.pi * k)
                P = punto(uu, vv, s)
                P[:, 2] += s * 1.0
                parte.lineas.append(Linea(P, "detalle", 1.0, True))
    return partes


# ----------------------------------------------------------------------------- dibujo

def rasterizar(xy, z, F, ident, W, H):
    """Mapa de profundidad e identidad (la pieza más cercana en cada píxel)."""
    vacio = np.iinfo(np.int64).max
    keys = np.full(W * H, vacio, dtype=np.int64)
    A = xy[F]
    Z = z[F]
    ok = (Z > 1e-3).all(1)
    A, Z, idf = A[ok], Z[ok], ident[ok]
    x0 = np.floor(A[..., 0].min(1)).astype(np.int64)
    x1 = np.floor(A[..., 0].max(1)).astype(np.int64)
    y0 = np.floor(A[..., 1].min(1)).astype(np.int64)
    y1 = np.floor(A[..., 1].max(1)).astype(np.int64)
    dentro = (x1 >= 0) & (x0 < W) & (y1 >= 0) & (y0 < H)
    A, Z, idf, x0, x1, y0, y1 = A[dentro], Z[dentro], idf[dentro], x0[dentro], x1[dentro], y0[dentro], y1[dentro]
    x0c, y0c = np.clip(x0, 0, W - 1), np.clip(y0, 0, H - 1)
    x1c, y1c = np.clip(x1, 0, W - 1), np.clip(y1, 0, H - 1)
    s = np.maximum(x1c - x0c + 1, y1c - y0c + 1)
    iz = 1.0 / Z
    a, b, c = A[:, 0], A[:, 1], A[:, 2]
    d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    buenos = np.abs(d) > 1e-9
    previo = 0
    k = 1
    while previo < max(W, H) * 2:
        sel = np.nonzero((s > previo) & (s <= k) & buenos)[0]
        previo = k
        if len(sel):
            oy, ox = np.divmod(np.arange(k * k), k)
            lote = max(1, 3_000_000 // (k * k))
            for c0 in range(0, len(sel), lote):
                t = sel[c0:c0 + lote]
                px = x0c[t, None] + ox[None, :]
                py = y0c[t, None] + oy[None, :]
                cx, cy = px + .5, py + .5
                at, bt, ct, dt = a[t], b[t], c[t], d[t, None]
                l0 = ((bt[:, 1] - ct[:, 1])[:, None] * (cx - ct[:, 0, None])
                      + (ct[:, 0] - bt[:, 0])[:, None] * (cy - ct[:, 1, None])) / dt
                l1 = ((ct[:, 1] - at[:, 1])[:, None] * (cx - ct[:, 0, None])
                      + (at[:, 0] - ct[:, 0])[:, None] * (cy - ct[:, 1, None])) / dt
                l2 = 1 - l0 - l1
                ins = ((l0 >= -1e-7) & (l1 >= -1e-7) & (l2 >= -1e-7)
                       & (px <= x1c[t, None]) & (py <= y1c[t, None]))
                if not ins.any():
                    continue
                izp = l0 * iz[t, 0, None] + l1 * iz[t, 1, None] + l2 * iz[t, 2, None]
                zp = 1.0 / np.maximum(izp, 1e-12)
                ids = np.broadcast_to(idf[t, None], ins.shape)
                key = (np.round(zp[ins] * 64).astype(np.int64) << 20) | ids[ins].astype(np.int64)
                np.minimum.at(keys, (py * W + px)[ins], key)
        k *= 2
    lleno = keys != vacio
    zbuf = np.full(W * H, np.inf)
    zbuf[lleno] = (keys[lleno] >> 20) / 64.0
    idb = np.full(W * H, -1, dtype=np.int64)
    idb[lleno] = keys[lleno] & ((1 << 20) - 1)
    return zbuf.reshape(H, W), idb.reshape(H, W)


def siluetas(parte, ojo):
    """Curvas donde la superficie lisa da la vuelta vista desde el ojo (silueta interpolada)."""
    V, F, N = parte.V, parte.F, parte.normales()
    g = np.einsum("ij,ij->i", N, V - ojo)
    sg = g > 0
    cuenta = sg[F].sum(1)
    tris = F[(cuenta == 1) | (cuenta == 2)]
    if not len(tris):
        return []
    clave_v = np.unique(np.round(V * 100).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    nv = clave_v.max() + 1
    segs = []
    for tri in tris:
        pts, claves = [], []
        for i, j in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            if sg[i] != sg[j]:
                t = g[i] / (g[i] - g[j])
                pts.append(V[i] + t * (V[j] - V[i]))
                a, b = sorted((clave_v[i], clave_v[j]))
                claves.append(a * nv + b)
        if len(pts) == 2 and claves[0] != claves[1]:
            segs.append((claves[0], claves[1], pts[0], pts[1]))
    por_clave = {}
    for n_, (ka, kb, _, _) in enumerate(segs):
        por_clave.setdefault(ka, []).append(n_)
        por_clave.setdefault(kb, []).append(n_)
    usado = np.zeros(len(segs), bool)
    cadenas = []
    for s0 in range(len(segs)):
        if usado[s0]:
            continue
        usado[s0] = True
        ka, kb, pa, pb = segs[s0]
        cadena = [pa, pb]
        for direccion in (0, 1):
            clave = kb if direccion == 0 else ka
            while True:
                sig = [m for m in por_clave.get(clave, []) if not usado[m]]
                if not sig:
                    break
                m = sig[0]
                usado[m] = True
                qa, qb, pqa, pqb = segs[m]
                if qa == clave:
                    nuevo, clave = pqb, qb
                else:
                    nuevo, clave = pqa, qa
                if direccion == 0:
                    cadena.append(nuevo)
                else:
                    cadena.insert(0, nuevo)
        cerrada = len(cadena) > 3 and np.linalg.norm(cadena[0] - cadena[-1]) < 1e-6
        cadenas.append(Linea(np.array(cadena), "contorno", 1.0, False, cerrada=cerrada, suavizar=2.0))
    return cadenas


def _remuestrear(xy, z, P, paso):
    d = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(d)])
    total = s[-1]
    if total < 1e-6:
        return None
    m = max(2, int(np.ceil(total / paso)) + 1)
    t = np.linspace(0, total, m)
    xi = np.stack([np.interp(t, s, xy[:, 0]), np.interp(t, s, xy[:, 1])], 1)
    iz = np.interp(t, s, 1 / z)
    Pi = np.stack([np.interp(t, s, P[:, k]) for k in range(3)], 1)
    return xi, 1 / iz, Pi, t, s


class Trazo:
    __slots__ = ("xy", "z", "clase", "peso", "ini", "fin", "ext")

    def __init__(self, xy, z, clase, peso, ini, fin):
        self.xy, self.z, self.clase, self.peso, self.ini, self.fin = xy, z, clase, peso, ini, fin
        self.ext = None


def _corridas(mascara):
    """Índices [a, b) de los tramos donde la máscara es verdadera."""
    m = np.concatenate([[False], mascara, [False]]).astype(np.int8)
    dif = np.diff(m)
    return list(zip(np.nonzero(dif == 1)[0], np.nonzero(dif == -1)[0]))


def lineas_contacto(zbuf, idb, opacas, pares, tol=14.0, minimo=10):
    """Fronteras entre dos piezas a la misma profundidad (una apoyada o hundida en la otra).
    `pares`: conjunto de prefijos de nombre que pueden dar contacto, o True para todas."""
    H, W = zbuf.shape
    nombres = [p.nombre for p in opacas]
    permitido = np.array([pares is True or any(n.startswith(q) for q in pares) for n in nombres] + [False])
    B = np.zeros((H, W), bool)
    for dy, dx in ((0, 1), (1, 0), (1, 1)):
        a = idb[:H - dy, :W - dx]
        b = idb[dy:, dx:]
        za = zbuf[:H - dy, :W - dx]
        zb = zbuf[dy:, dx:]
        m = (a != b) & (a >= 0) & (b >= 0) & (np.abs(za - zb) < tol + 0.002 * za)
        m &= permitido[a] | permitido[b]
        # misma "familia" (dos lienzos del mismo cojín): no es contacto
        B[:H - dy, :W - dx] |= m
    if not B.any():
        return []
    B = ndimage.binary_closing(B, np.ones((3, 3)))
    fam = np.array([n.rsplit("_", 1)[0] for n in nombres] + ["~"])
    lab, n = ndimage.label(B, structure=np.ones((3, 3)))
    salida = []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        if len(ys) < 2.5 * minimo:
            continue
        # descartar contactos entre lienzos de la misma pieza
        vecinos = idb[ys, xs]
        if len(set(fam[vecinos])) == 1 and len(set(vecinos)) > 1:
            continue
        puntos = {(int(y), int(x)) for y, x in zip(ys, xs)}
        while puntos:
            # empezar por una punta (pocos vecinos)
            inicio = min(puntos, key=lambda q: sum((q[0] + a, q[1] + b) in puntos
                                                     for a in (-1, 0, 1) for b in (-1, 0, 1)))
            camino = [inicio]
            puntos.discard(inicio)
            actual = inicio
            while True:
                cand = [(actual[0] + a, actual[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)
                        if (actual[0] + a, actual[1] + b) in puntos]
                if not cand:
                    break
                sig = min(cand, key=lambda q: abs(q[0] - actual[0]) + abs(q[1] - actual[1]))
                # quitar los vecinos del paso (grosor de 2 px) para no regresar
                for q in cand:
                    if q != sig and abs(q[0] - sig[0]) <= 1 and abs(q[1] - sig[1]) <= 1:
                        puntos.discard(q)
                puntos.discard(sig)
                camino.append(sig)
                actual = sig
            if len(camino) >= minimo:
                C = np.array(camino, float)[:, ::-1] + .5
                C = np.stack([ndimage.gaussian_filter1d(C[:, j], 2.5, mode="nearest") for j in range(2)], 1)
                zc = zbuf[np.array(camino)[:, 0], np.array(camino)[:, 1]]
                salida.append((C, zc))
            if len(puntos) < minimo:
                break
    return salida


def dibujar(partes, cam, grosor=1.0, paso=1.4, margen_eps=2.5, devolver_datos=False, luz=(0.42, 0.91),
            sombra_extra=0.30, prof_exp=0.6, ss=3, contactos=None):
    W, H = int(cam.ancho), int(cam.alto)
    ojo = cam.ojo
    opacas = [p for p in partes if not p.transparente]
    # ---- profundidad
    xs, zs, Fs, ids = [], [], [], []
    base = 0
    for n, p in enumerate(opacas):
        xy, z = cam.proyectar(p.V)
        xs.append(xy)
        zs.append(z)
        Fs.append(p.F + base)
        ids.append(np.full(len(p.F), n))
        base += len(p.V)
    zbuf, idb = rasterizar(np.concatenate(xs), np.concatenate(zs), np.concatenate(Fs), np.concatenate(ids), W, H)
    zmax = ndimage.maximum_filter(zbuf, size=3, mode="nearest")
    es_fondo = np.array([p.fondo for p in opacas] + [True])
    mascara = (idb >= 0) & ~es_fondo[idb]
    zref = float(np.linalg.norm(ojo - cam.pivote))

    # ---- candidatas
    candidatas = []   # (Linea, parte)
    for p in partes:
        if p.suave and not p.transparente:
            for l in siluetas(p, ojo):
                candidatas.append((l, p))
        for l in p.lineas:
            candidatas.append((l, p))

    # normales de superficie para costuras y detalles: vértice más cercano
    from scipy.spatial import cKDTree
    arboles = {}

    trazos = {c: [] for c in ORDEN}
    for l, p in candidatas:
        P = l.P
        if len(P) < 2:
            continue
        xy, z = cam.proyectar(P)
        if (z <= 1).any():
            continue
        r = _remuestrear(xy, z, P, paso)
        if r is None:
            continue
        xi, zi, Pi, t, s = r
        vista = ojo - Pi
        dist = np.linalg.norm(vista, axis=1, keepdims=True)
        vista = vista / dist
        clase = np.full(len(xi), l.tipo if l.tipo != "arista" else "pliegue", dtype=object)
        dibuja = np.ones(len(xi), bool)
        if l.tipo == "arista":
            N1 = np.stack([np.interp(t, s, l.N1[:, k]) for k in range(3)], 1)
            N2 = np.stack([np.interp(t, s, l.N2[:, k]) for k in range(3)], 1)
            f1 = np.sum(N1 * vista, 1) > 1e-4
            f2 = np.sum(N2 * vista, 1) > 1e-4
            dibuja = f1 | f2
            clase[:] = np.where(f1 & f2, "pliegue", "contorno")
        elif l.tipo in ("costura", "detalle"):
            if l.N1 is not None:     # la pieza dice en qué cara está la línea
                Nn = np.stack([np.interp(t, s, l.N1[:, k]) for k in range(3)], 1)
            else:
                if id(p) not in arboles:
                    arboles[id(p)] = cKDTree(p.V)
                _, idx = arboles[id(p)].query(Pi)
                Nn = p.normales()[idx]
            cos = np.sum(Nn * vista, 1)
            # una arruga o una veta vista muy de canto se vuelve rayitas sueltas: no se dibuja
            umbral = 0.42 if l.tipo == "detalle" else 0.10
            dibuja = (np.abs(cos) if p.dos_caras else cos) > umbral
        # visibilidad contra la profundidad
        px = np.clip(np.floor(xi[:, 0]).astype(int), 0, W - 1)
        py = np.clip(np.floor(xi[:, 1]).astype(int), 0, H - 1)
        fuera = (xi[:, 0] < 0) | (xi[:, 0] >= W) | (xi[:, 1] < 0) | (xi[:, 1] >= H)
        eps = margen_eps + 0.0008 * zi
        visible = (zi <= zmax[py, px] + eps) & ~fuera & dibuja
        # sin parpadeo: se tapan huecos de 1 a 4 muestras y se quitan pedacitos sueltos
        if len(visible) > 8:
            visible = ndimage.binary_closing(np.pad(visible, 4, mode="edge"), np.ones(5))[4:-4]
            visible = ndimage.binary_opening(np.pad(visible, 4, mode="edge"), np.ones(5))[4:-4] & ~fuera
        # tramos visibles con la misma clase
        for a, b in _corridas(visible):
            if b - a < 2:
                continue
            cortes = [a] + [i for i in range(a + 1, b) if clase[i] != clase[i - 1]] + [b]
            for a2, b2 in zip(cortes[:-1], cortes[1:]):
                if b2 - a2 < 3:
                    continue
                ini = "libre" if (a2 == 0 and not l.cerrada) else ("clase" if a2 != a else "corte")
                fin = "libre" if (b2 == len(xi) and not l.cerrada) else ("clase" if b2 != b else "corte")
                xy2 = xi[a2:b2].copy()
                if l.suavizar and len(xy2) > 5:
                    xy2 = np.stack([ndimage.gaussian_filter1d(xy2[:, k], l.suavizar, mode="nearest")
                                    for k in range(2)], 1)
                tr = Trazo(xy2, zi[a2:b2], clase[a2], l.peso, ini, fin)
                tr.ini = "libre" if (ini == "libre" and l.afinar) else ("suave" if ini == "libre" else ini)
                tr.fin = "libre" if (fin == "libre" and l.afinar) else ("suave" if fin == "libre" else fin)
                trazos[clase[a2]].append(tr)
        # cerradas: unir el último y el primer tramo si los dos tocan el cierre
    # ---- contactos: dos piezas que se tocan o se hunden una en otra, sin salto de profundidad
    if contactos:
        for xy2, z2 in lineas_contacto(zbuf, idb, opacas, contactos):
            tr = Trazo(xy2, z2, "pliegue", 1.0, "suave", "suave")
            tr.ext = "contacto"
            trazos["pliegue"].append(tr)
    # ---- contorno exterior y lado de sombra (la luz viene de arriba a la izquierda)
    sombra = unit(np.array(luz, float))
    for tr in trazos["contorno"] + trazos["pliegue"]:
        contacto = isinstance(tr.ext, str)
        xy = tr.xy
        tg = np.gradient(xy, axis=0)
        nrm = unit(np.stack([-tg[:, 1], tg[:, 0]], 1))
        ext = np.zeros(len(xy))
        for sgn in (1, -1):
            q = xy + sgn * nrm * 3.0
            qx = np.clip(q[:, 0].astype(int), 0, W - 1)
            qy = np.clip(q[:, 1].astype(int), 0, H - 1)
            afuera = ~mascara[qy, qx]
            hacia = np.clip(np.sum(sgn * nrm * sombra, 1), 0, 1)
            ext = np.where(afuera, np.maximum(ext, 1 + sombra_extra * hacia), ext)
        if len(ext) > 5:
            ext = ndimage.median_filter(ext, size=7, mode="nearest")
        tr.ext = ext
        tr.peso = -abs(tr.peso) if contacto else tr.peso   # marca: viene de un contacto
    # ---- quitar repeticiones: una línea fina no se encima en una gruesa
    ocupado = Image.new("L", (W, H), 0)          # banda angosta: para pliegues y orillas
    ocupado_ancho = Image.new("L", (W, H), 0)    # banda ancha: costuras y arrugas no corren pegadas
    dib_ocupado = ImageDraw.Draw(ocupado)
    dib_ancho = ImageDraw.Draw(ocupado_ancho)
    finales = []
    for clase in ORDEN:
        fina = clase in ("costura", "detalle")
        occ = np.asarray(ocupado_ancho if fina else ocupado) > 0
        nuevos = []
        for tr in trazos[clase]:
            if clase != "contorno":
                es_contacto = tr.peso < 0
                tr.peso = abs(tr.peso)
                qx = np.clip(tr.xy[:, 0].astype(int), 0, W - 1)
                qy = np.clip(tr.xy[:, 1].astype(int), 0, H - 1)
                libre = ~(np.asarray(ocupado_ancho) > 0)[qy, qx] if es_contacto else ~occ[qy, qx]
                if len(libre) > 10:
                    cierre, apertura = (7, 15) if (fina or es_contacto) else (5, 9)
                    libre = ndimage.binary_closing(np.pad(libre, 8, mode="edge"), np.ones(cierre))[8:-8]
                    libre = ndimage.binary_opening(np.pad(libre, 8, mode="edge"), np.ones(apertura))[8:-8]
                for a, b in _corridas(libre):
                    if b - a < (10 if fina else 6):
                        continue
                    t2 = Trazo(tr.xy[a:b], tr.z[a:b], tr.clase, tr.peso,
                               tr.ini if a == 0 else "corte", tr.fin if b == len(libre) else "corte")
                    t2.ext = None if tr.ext is None else tr.ext[a:b]
                    nuevos.append(t2)
            else:
                nuevos.append(tr)
        for tr in nuevos:
            if len(tr.xy) >= 2:
                puntos = [tuple(p) for p in tr.xy]
                dib_ocupado.line(puntos, fill=255, width=5 if clase in ("contorno", "pliegue") else 3)
                dib_ancho.line(puntos, fill=255, width=12 if clase in ("contorno", "pliegue", "borde") else 7)
        finales += nuevos
    # ---- pintar
    lienzo = Image.new("L", (W * ss, H * ss), 255)
    dib = ImageDraw.Draw(lienzo)
    escala_px = grosor
    largo_total = 0.0
    for tr in finales:
        largo_total += _pintar_trazo(dib, tr, escala_px, zref, prof_exp, ss)
    imagen = lienzo.resize((W, H), Image.LANCZOS)
    datos = dict(trazos=len(finales), largo_px=round(largo_total, 1),
                 por_clase={c: sum(1 for t in finales if t.clase == c) for c in ORDEN})
    if devolver_datos:
        return imagen, datos, dict(zbuf=zbuf, idb=idb, mascara=mascara)
    return imagen, datos


def _pintar_trazo(dib, tr, escala_px, zref, prof_exp, ss):
    xy = tr.xy
    if len(xy) < 2:
        return 0.0
    seg = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    largo = s[-1]
    if largo < 2.0:
        return 0.0
    base = GROSOR["contorno" if tr.clase == "contorno" else tr.clase]
    w = np.full(len(xy), base * tr.peso * escala_px)
    if tr.clase == "contorno" and tr.ext is not None:
        ext_w = GROSOR["exterior"] / GROSOR["contorno"]
        w = w * np.where(tr.ext > 0, ext_w * tr.ext, 1.0)
    elif tr.ext is not None:
        w = w * np.where(tr.ext > 0, 1.15 * tr.ext, 1.0)
    w = w * (zref / tr.z) ** prof_exp
    # puntas: libre = afinada; suave = afinada poco; corte = recta
    largo_punta = {"libre": min(26.0, .42 * largo), "suave": min(9.0, .25 * largo), "corte": 0, "clase": 0}
    minimo = {"libre": .12, "suave": .55, "corte": 1, "clase": 1}
    for extremo, dist in ((tr.ini, s), (tr.fin, largo - s)):
        L = largo_punta[extremo]
        if L > 0:
            f = np.clip(dist / L, 0, 1)
            f = f * f * (3 - 2 * f)
            w = w * (minimo[extremo] + (1 - minimo[extremo]) * f)
    # suavizar el grosor para que no salte
    if len(w) > 5:
        w = ndimage.gaussian_filter1d(w, 2.0, mode="nearest")
    P = xy * ss
    R = np.maximum(w * ss / 2, .35 * ss)
    tg = np.gradient(P, axis=0)
    nrm = unit(np.stack([-tg[:, 1], tg[:, 0]], 1))
    izq = P + nrm * R[:, None]
    der = P - nrm * R[:, None]
    for i in range(len(P) - 1):
        dib.polygon([tuple(izq[i]), tuple(izq[i + 1]), tuple(der[i + 1]), tuple(der[i])], fill=TINTA)
    for i in (0, len(P) - 1):
        r = R[i]
        dib.ellipse([P[i, 0] - r, P[i, 1] - r, P[i, 0] + r, P[i, 1] + r], fill=TINTA)
    # uniones en giros cerrados
    if len(P) > 2:
        ang = np.abs(np.diff(np.unwrap(np.arctan2(tg[:, 1], tg[:, 0]))))
        for i in np.nonzero(ang > .25)[0]:
            r = R[i + 1]
            dib.ellipse([P[i + 1, 0] - r, P[i + 1, 1] - r, P[i + 1, 0] + r, P[i + 1, 1] + r], fill=TINTA)
    return float(largo)


def recortar_blanco(img, margen=30):
    a = np.asarray(img.convert("L"))
    filas = np.nonzero((a < 250).any(1))[0]
    cols = np.nonzero((a < 250).any(0))[0]
    if not len(filas):
        return img
    return img.crop((max(0, cols[0] - margen), max(0, filas[0] - margen),
                     min(a.shape[1], cols[-1] + margen), min(a.shape[0], filas[-1] + margen)))
