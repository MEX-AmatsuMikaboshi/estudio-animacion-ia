"""trazo_espacio3d.py — T14: el CEREBRO DE LA FORMA (figuras en 3D + cámara) y el PLANEADOR de trazos.

En sencillo:
  1) FIGURAS EN 3D: caja, pelota, cilindro, cono y pirámide, cada una con su centro, su tamaño y su giro
     (yaw = voltear a los lados, pitch = cabecear arriba/abajo, roll = ladear).
  2) CÁMARA CON PERSPECTIVA: una cámara de agujerito ("pinhole") a cierta distancia y altura (la altura de la
     cámara es la línea del horizonte). Con inclinación 0 las verticales quedan verticales (perspectiva de 2
     puntos); con inclinación, se juntan (3 puntos).
  3) DÓNDE CAE CADA LÍNEA EN EL PAPEL (todo esto es CÁLCULO, no fuente):
       - contorno: aristas visibles y silueta (el borde de la pelota, los lados del cilindro y del cono);
       - ocultas: lo que queda detrás;
       - construcción: ejes, ecuador y meridiano de la pelota (la cruz del atari), elipses completas de las tapas,
         cruz al centro de las caras de la caja, diagonales de la base de la pirámide y las aristas alargadas
         hacia su punto de fuga (el "andamio").
     Una sola figura por dibujo: no se calcula qué tapa una figura a otra (pendiente para T18).
  4) EL PLANEADOR (clase Planeador): vuelve esas líneas trazos con el orden y las mañas de un diseñador, medidas
     en OpenSketch (investigacion/14_trazo_natural/perspectiva/habitos_opensketch.md, [MEDIDO]):
       - primero la construcción (andamio, ejes, elipses) suave, larga y rápida; luego el contorno firme, en tramos
         cortos y lento;
       - las líneas de construcción se pasan de la esquina (mediana +5,5 % del largo; 67 % se pasa) y las de
         contorno casi no (mediana +1,1 %; 55 %);
       - las elipses de construcción se dan en más de una vuelta (mediana 1,85; 25–75 %: 1,03–2,98);
       - presión media: construcción 0,24, contorno 0,37 (se usa para el grosor y el tono);
       - velocidad mediana: construcción 819 px/s, contorno 290 px/s en un lienzo de ~691 px.
     Y de Quick, Draw! (nivel_2_figuras/plan_humano.json, [MEDIDO]): el 84 % de los círculos va contra el reloj y
     casi la mitad empieza arriba; las pausas entre trazos son las de `square`.
  5) LA MANO: cada trazo se lo da a la mano v12 (CPU) con la escala del puente (0,46 × lado de la figura) y la
     revisión de 4 px (si se sale, se repite con otra semilla; si sigue mal, se hace "de un toque").

Uso (desde la raíz del estudio):
  import trazo_espacio3d as e3
  cam = e3.Camara(distancia=5, altura=1.5)
  fig = e3.Figura("caja", tam=(1, 1, 1), giro=(30, 0, 0))
  lineas = e3.lineas_de(fig, cam)                 # lista de Linea (tipo, sub, puntos 2D, cerrada)
  plan = e3.Planeador(semilla=0).planear(lineas)  # lista de trazos en orden, cada uno con su guía y su presión
  dibujo = e3.Dibujante().dibujar(plan)           # la mano dibuja cada trazo (x, y, t)
  python -I herramientas/trazo_espacio3d.py prueba   -> comprueba los puntos de fuga de una caja girando 0–360°

Convenciones: mundo con y hacia arriba, x a la derecha, z hacia adentro (lejos de la cámara). En el papel,
x a la derecha y y hacia abajo. Ángulos en grados.
"""
import json
import os
import sys
from dataclasses import dataclass, field

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)

# ============================================================================= hábitos medidos (T13 y T07)
HABITOS = dict(
    sobrepaso_construccion=dict(mediana=0.055, p25=-0.035, p75=0.149),   # fracción del largo [MEDIDO OpenSketch]
    sobrepaso_contorno=dict(mediana=0.011, p25=-0.080, p75=0.095),       # [MEDIDO OpenSketch]
    vueltas_elipse_construccion=dict(p25=1.029, mediana=1.85, p75=2.977),  # [MEDIDO OpenSketch]
    presion_construccion=0.24, presion_contorno=0.37,                    # media [MEDIDO OpenSketch]
    vel_construccion_lienzo_s=819 / 691, vel_contorno_lienzo_s=290 / 691,  # lienzos por segundo [MEDIDO]
    largo_contorno_lienzo=0.09,                                          # mediana del tramo de contorno [MEDIDO]
    contra_reloj_circulo=0.8443,                                         # [MEDIDO Quick, Draw! circle]
    pausa_ms=dict(p5=6.3, p25=88.5, p50=663.0, p75=1162.0, p95=1925.5),  # entre trazos [MEDIDO QD circle]
)
# El lienzo de OpenSketch mide ~691 px y la figura ocupa una parte; suponemos que la figura ocupa el 60 % del
# lienzo para pasar "fracción del lienzo" a "fracción del lado de la figura" [DECISIÓN DE DISEÑO, SIN MEDIR].
FIGURA_EN_LIENZO = 0.60


def _rot(yaw, pitch, roll):
    """Matriz de giro: primero roll (eje z), luego pitch (eje x), luego yaw (eje y). Ángulos en grados."""
    a, b, c = np.radians([yaw, pitch, roll])
    Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


# ============================================================================= cámara
@dataclass
class Camara:
    """Cámara de agujerito en (0, altura, -distancia) mirando hacia +z. inclinacion > 0 = mira hacia abajo.
    focal: en unidades del mundo por unidad del papel (solo cambia el tamaño; el dibujo se ajusta a la celda)."""
    distancia: float = 5.0
    altura: float = 0.0
    inclinacion: float = 0.0
    focal: float = 1.0

    @property
    def posicion(self):
        return np.array([0.0, self.altura, -self.distancia])

    @property
    def R(self):
        b = np.radians(self.inclinacion)
        # mirar hacia abajo = girar el mundo hacia arriba alrededor del eje x
        return np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])

    def a_camara(self, P):
        return (np.asarray(P, float) - self.posicion) @ self.R.T

    def proyectar(self, P):
        """Puntos 3D (N,3) -> papel (N,2), y hacia abajo."""
        Q = self.a_camara(P)
        z = np.maximum(Q[:, 2], 1e-9)
        return np.stack([self.focal * Q[:, 0] / z, -self.focal * Q[:, 1] / z], 1)

    def punto_de_fuga(self, d):
        """Punto de fuga de la dirección d (3,). None si d es paralela al papel (las líneas no se juntan)."""
        q = self.R @ np.asarray(d, float)
        if abs(q[2]) < 1e-9 * np.linalg.norm(q):
            return None
        if q[2] < 0:
            q = -q
        return np.array([self.focal * q[0] / q[2], -self.focal * q[1] / q[2]])

    def mira_de_frente(self, P, n):
        """True si la cara con normal n (que pasa por P) mira a la cámara."""
        return float(np.dot(n, np.asarray(P, float) - self.posicion)) < 0


# ============================================================================= figuras
TIPOS = ["caja", "pelota", "cilindro", "cono", "piramide"]


@dataclass
class Figura:
    """tipo: caja, pelota, cilindro, cono, piramide. centro (x, y, z). tam = (ancho, alto, fondo) en el sistema
    propio de la figura (en la pelota se usa tam[0] como diámetro; en cilindro y cono, tam[0] = diámetro de la base
    y tam[1] = alto). giro = (yaw, pitch, roll) en grados. El eje de cilindro, cono y pirámide es el y propio."""
    tipo: str
    centro: tuple = (0.0, 0.0, 0.0)
    tam: tuple = (1.0, 1.0, 1.0)
    giro: tuple = (0.0, 0.0, 0.0)

    def __post_init__(self):
        if self.tipo not in TIPOS:
            raise ValueError(f"tipo desconocido: {self.tipo}")
        self.R = _rot(*self.giro)
        self.c = np.asarray(self.centro, float)

    def mundo(self, P):
        return np.asarray(P, float) @ self.R.T + self.c


@dataclass
class Linea:
    """Una línea del dibujo en el papel. tipo: 'contorno', 'oculta' o 'construccion'. sub dice qué es
    (arista, silueta, eje, ecuador, meridiano, elipse, cruz, diagonal, andamio). P = (N,2) en el papel.
    P3 = los mismos puntos en 3D (para comprobar). cerrada = si es una elipse completa."""
    tipo: str
    sub: str
    P: np.ndarray
    P3: np.ndarray = None
    cerrada: bool = False
    direccion3d: np.ndarray = None   # para las rectas: su dirección en el mundo (para el punto de fuga)
    extra: dict = field(default_factory=dict)


def _circulo(centro, u, v, r, n=128, a0=0.0, a1=2 * np.pi):
    th = np.linspace(a0, a1, n)
    return centro[None] + r * (np.cos(th)[:, None] * u[None] + np.sin(th)[:, None] * v[None]), th


def _tramos(mascara):
    """Tramos seguidos de True: lista de (inicio, fin) inclusive."""
    out, i, n = [], 0, len(mascara)
    while i < n:
        if mascara[i]:
            j = i
            while j + 1 < n and mascara[j + 1]:
                j += 1
            out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def _partir_por_visibilidad(P3, vis, cam, sub, cerrada=False):
    """Una curva 3D con visibilidad por punto -> Linea de contorno (visible) y de ocultas. Si la curva es cerrada y
    el tramo visible cruza el inicio, se junta."""
    out = []
    vis = np.asarray(vis, bool)
    if cerrada and vis.all():
        return [Linea("contorno", sub, cam.proyectar(P3), P3, cerrada=True)]
    if cerrada and not vis.any():
        return [Linea("oculta", sub, cam.proyectar(P3), P3, cerrada=True)]
    for valor, tipo in [(True, "contorno"), (False, "oculta")]:
        m = vis == valor
        tr = _tramos(m)
        if cerrada and len(tr) > 1 and tr[0][0] == 0 and tr[-1][1] == len(m) - 1:
            a, b = tr.pop(-1)
            c, d = tr.pop(0)
            idx = np.concatenate([np.arange(a, b + 1), np.arange(c, d + 1)[1:] if np.allclose(P3[0], P3[-1])
                                  else np.arange(c, d + 1)])
            tr_idx = [idx] + [np.arange(x, y + 1) for x, y in tr]
        else:
            tr_idx = [np.arange(x, y + 1) for x, y in tr]
        for idx in tr_idx:
            if len(idx) >= 2:
                out.append(Linea(tipo, sub, cam.proyectar(P3[idx]), P3[idx]))
    return out


def _poliedro(fig, cam, V, caras):
    """V = vértices propios (N,3); caras = listas de índices en orden contra el reloj visto desde fuera.
    Devuelve las aristas como Linea (contorno si alguna cara vecina mira a la cámara, si no oculta)."""
    W = fig.mundo(V)
    centro = W.mean(0)
    frente = []
    for c in caras:
        p = W[c]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        if np.dot(n, p.mean(0) - centro) < 0:      # que la normal apunte hacia fuera
            n = -n
        frente.append(cam.mira_de_frente(p.mean(0), n))
    aristas = {}
    for k, c in enumerate(caras):
        for i in range(len(c)):
            a, b = c[i], c[(i + 1) % len(c)]
            aristas.setdefault(tuple(sorted((a, b))), []).append(k)
    out = []
    for (a, b), cs in aristas.items():
        vis = any(frente[k] for k in cs)
        P3 = np.stack([W[a], W[b]])
        out.append(Linea("contorno" if vis else "oculta", "arista", cam.proyectar(P3), P3,
                         direccion3d=W[b] - W[a], extra=dict(vertices=(int(a), int(b)))))
    return out, frente, W


def lineas_de(fig, cam, n_curva=128):
    """Todas las líneas (contorno, ocultas y construcción) de una figura vista por la cámara. CÁLCULO."""
    R, c = fig.R, fig.c
    ex, ey, ez = R[:, 0], R[:, 1], R[:, 2]
    out = []
    if fig.tipo == "caja":
        a, b, d = np.asarray(fig.tam, float) / 2
        V = np.array([[x, y, z] for x in (-a, a) for y in (-b, b) for z in (-d, d)])
        # índice = 4*ix + 2*iy + iz
        caras = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
        aristas, frente, W = _poliedro(fig, cam, V, caras)
        out += aristas
        # andamio: cada arista (también las ocultas) alargada; el planeador decide cuánto se pasa
        for L in aristas:
            out.append(Linea("construccion", "andamio", L.P.copy(), L.P3.copy(), direccion3d=L.direccion3d,
                             extra=dict(de=L.tipo)))
        # cruz al centro de cada cara visible (une los puntos medios de aristas opuestas)
        for k, cara in enumerate(caras):
            if not frente[k]:
                continue
            p = W[cara]
            for m1, m2 in [((p[0] + p[1]) / 2, (p[2] + p[3]) / 2), ((p[1] + p[2]) / 2, (p[3] + p[0]) / 2)]:
                P3 = np.stack([m1, m2])
                out.append(Linea("construccion", "cruz", cam.proyectar(P3), P3, direccion3d=m2 - m1))
    elif fig.tipo == "piramide":
        a, b, d = np.asarray(fig.tam, float) / 2
        V = np.array([[-a, -b, -d], [a, -b, -d], [a, -b, d], [-a, -b, d], [0, b, 0]])
        caras = [[0, 1, 2, 3], [0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]]
        aristas, frente, W = _poliedro(fig, cam, V, caras)
        out += aristas
        for L in aristas:
            if 4 not in L.extra["vertices"]:          # la base completa como andamio
                out.append(Linea("construccion", "andamio", L.P.copy(), L.P3.copy(), direccion3d=L.direccion3d,
                                 extra=dict(de=L.tipo)))
        for i, j in [(0, 2), (1, 3)]:                  # diagonales: encuentran el centro de la base
            P3 = np.stack([W[i], W[j]])
            out.append(Linea("construccion", "diagonal", cam.proyectar(P3), P3, direccion3d=W[j] - W[i]))
        P3 = np.stack([fig.mundo([[0, -b, 0]])[0], W[4]])  # eje: del centro de la base a la punta
        out.append(Linea("construccion", "eje", cam.proyectar(P3), P3, direccion3d=P3[1] - P3[0]))
    elif fig.tipo == "pelota":
        r = fig.tam[0] / 2
        v = cam.posicion - c
        dist = np.linalg.norm(v)
        if dist <= r * 1.01:
            raise ValueError("La cámara está dentro de la pelota.")
        w = v / dist
        # silueta: círculo de tangencia (puntos p con (p - c)·(p - cámara) = 0) [CÁLCULO]
        cs = c + w * r * r / dist
        rs = r * np.sqrt(1 - (r / dist) ** 2)
        u = np.cross(w, [0, 1, 0])
        if np.linalg.norm(u) < 1e-6:
            u = np.cross(w, [1, 0, 0])
        u /= np.linalg.norm(u)
        vv = np.cross(w, u)
        S3, _ = _circulo(cs, u, vv, rs, n_curva)
        out.append(Linea("construccion", "silueta", cam.proyectar(S3), S3, cerrada=True))   # el círculo suave
        out.append(Linea("contorno", "silueta", cam.proyectar(S3), S3, cerrada=True))
        visible = lambda P: ((P - c) * (P - cam.posicion)).sum(1) < 0
        for sub, (a1, a2) in [("ecuador", (ex, ez)), ("meridiano", (ey, ez))]:
            P3, _ = _circulo(c, a1, a2, r, n_curva)
            out.append(Linea("construccion", sub, cam.proyectar(P3), P3, cerrada=True,
                             extra=dict(visible=visible(P3).tolist())))
        P3 = np.stack([c - 1.15 * r * ey, c + 1.15 * r * ey])  # eje que sale por los polos
        out.append(Linea("construccion", "eje", cam.proyectar(P3), P3, direccion3d=ey))
    elif fig.tipo in ("cilindro", "cono"):
        r, h = fig.tam[0] / 2, fig.tam[1]
        base = c - ey * h / 2
        tapa = c + ey * h / 2
        P_b, th = _circulo(base, ex, ez, r, n_curva)
        radial = np.cos(th)[:, None] * ex[None] + np.sin(th)[:, None] * ez[None]
        if fig.tipo == "cilindro":
            P_t, _ = _circulo(tapa, ex, ez, r, n_curva)
            # lado: normal radial; mira a la cámara si radial·(punto - cámara) < 0 [CÁLCULO]
            lado_frente = (radial * (P_b - cam.posicion)).sum(1) < 0
            f_base = cam.mira_de_frente(base, -ey)
            f_tapa = cam.mira_de_frente(tapa, ey)
            out += _partir_por_visibilidad(P_b, lado_frente | f_base, cam, "elipse", cerrada=True)
            out += _partir_por_visibilidad(P_t, lado_frente | f_tapa, cam, "elipse", cerrada=True)
            idx = np.flatnonzero(np.diff(lado_frente.astype(int)) != 0)
            for i in idx[:2]:
                P3 = np.stack([P_b[i], P_t[i]])
                out.append(Linea("contorno", "silueta", cam.proyectar(P3), P3, direccion3d=ey))
            for P3 in (P_b, P_t):
                out.append(Linea("construccion", "elipse", cam.proyectar(P3), P3, cerrada=True))
            P3 = np.stack([base - 0.25 * h * ey, tapa + 0.25 * h * ey])
            out.append(Linea("construccion", "eje", cam.proyectar(P3), P3, direccion3d=ey))
        else:
            punta = tapa
            # normal del lado del cono en th: h*radial + r*ey (hacia fuera); el plano tangente pasa por la punta
            normal = h * radial + r * ey[None]
            lado_frente = (normal * (punta - cam.posicion)[None]).sum(1) < 0
            f_base = cam.mira_de_frente(base, -ey)
            out += _partir_por_visibilidad(P_b, lado_frente | f_base, cam, "elipse", cerrada=True)
            idx = np.flatnonzero(np.diff(lado_frente.astype(int)) != 0)
            for i in idx[:2]:
                P3 = np.stack([P_b[i], punta])
                out.append(Linea("contorno", "silueta", cam.proyectar(P3), P3, direccion3d=punta - P_b[i]))
            out.append(Linea("construccion", "elipse", cam.proyectar(P_b), P_b, cerrada=True))
            P3 = np.stack([base - 0.15 * h * ey, punta + 0.1 * h * ey])
            out.append(Linea("construccion", "eje", cam.proyectar(P3), P3, direccion3d=ey))
    return out


# ============================================================================= comprobar puntos de fuga
def interseccion(P, Q):
    """Cruce de dos rectas del papel dadas por dos puntos cada una (None si son paralelas)."""
    d1, d2 = P[1] - P[0], Q[1] - Q[0]
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-12 * np.linalg.norm(d1) * np.linalg.norm(d2):
        return None
    t = ((Q[0][0] - P[0][0]) * d2[1] - (Q[0][1] - P[0][1]) * d2[0]) / den
    return P[0] + t * d1


def error_fuga(lineas, cam, esc, desp):
    """Para cada familia de aristas paralelas (ya ajustadas al papel con esc y desp): distancia en px de cada recta
    al punto de fuga calculado (llevado al mismo papel) y el ángulo entre la recta y la dirección hacia el punto de
    fuga; si las líneas no se juntan, el ángulo entre ellas. Devuelve el peor error de cada familia."""
    fam = {}
    for L in lineas:
        if L.sub == "arista" and L.direccion3d is not None:
            d = L.direccion3d / np.linalg.norm(L.direccion3d)
            i = int(np.argmax(np.abs(d) > 1e-6))      # el signo lo fija el primer componente que no es 0
            k = tuple(np.round(d * np.sign(d[i]), 6) + 0.0)
            fam.setdefault(k, []).append(L)
    out = []
    for k, Ls in fam.items():
        vp = cam.punto_de_fuga(Ls[0].direccion3d)
        if vp is None:
            angs = [np.degrees(np.arctan2(*(L.P[1] - L.P[0])[::-1])) % 180 for L in Ls]
            dif = max(min(abs(a - b), 180 - abs(a - b)) for a in angs for b in angs)
            out.append(dict(familia=list(k), punto_de_fuga=None, peor_angulo_grados=float(dif), aristas=len(Ls)))
        else:
            vp = vp * esc + desp
            dist, ang = [], []
            for L in Ls:
                d = L.P[1] - L.P[0]
                n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
                dist.append(abs(float(np.dot(vp - L.P[0], n))))
                m = (L.P[0] + L.P[1]) / 2
                ang.append(np.degrees(np.arcsin(min(1.0, dist[-1] / max(np.linalg.norm(vp - m), 1e-9)))))
            out.append(dict(familia=list(k), punto_de_fuga=vp.tolist(), peor_distancia_px=float(max(dist)),
                            peor_angulo_grados=float(max(ang)), aristas=len(Ls)))
    return out


# ============================================================================= ajustar al papel
def ajustar(lineas, tam_px, margen=0.12):
    """Escala y traslada todas las líneas (uniforme: no cambia la perspectiva) para que la figura (contorno y
    ocultas) quepa en un cuadro de tam_px. Devuelve (escala, desplazamiento) y modifica las líneas."""
    todo = np.concatenate([L.P for L in lineas if L.tipo != "construccion" or L.sub in ("silueta",)])
    lo, hi = todo.min(0), todo.max(0)
    lado = max(hi - lo)
    esc = tam_px * (1 - 2 * margen) / lado
    desp = tam_px / 2 - esc * (lo + hi) / 2
    for L in lineas:
        L.P = L.P * esc + desp
    return esc, desp


# ============================================================================= el planeador
def _sortear_cuartiles(rng, med, p25, p75, lo=-np.inf, hi=np.inf):
    """Normal con la mediana y el ancho 25–75 % medidos (sigma = (p75 - p25)/1.349), recortada."""
    s = (p75 - p25) / 1.349
    return float(np.clip(rng.normal(med, s), lo, hi))


def _sortear_lognormal(rng, p25, med, p75, lo, hi):
    s = (np.log(p75) - np.log(p25)) / 1.349
    return float(np.clip(np.exp(rng.normal(np.log(med), s)), lo, hi))


def _pausa(rng):
    """Pausa entre trazos interpolando los cuantiles medidos [MEDIDO QD], en ms."""
    q = HABITOS["pausa_ms"]
    xs = [0.05, 0.25, 0.5, 0.75, 0.95]
    ys = [q["p5"], q["p25"], q["p50"], q["p75"], q["p95"]]
    return float(np.interp(rng.uniform(0.05, 0.95), xs, ys))


def _largo(P):
    return float(np.hypot(*np.diff(P, axis=0).T).sum()) if len(P) > 1 else 0.0


def _alargar(P, antes, despues):
    """Recta (2 puntos) alargada antes y después (fracción de su largo; negativo = se queda corta)."""
    d = P[1] - P[0]
    return np.stack([P[0] - antes * d, P[1] + despues * d])


def _vueltas(P, vueltas, ccw, inicio, rng, jitter=0.02):
    """Elipse cerrada P (N,2, sin repetir el primero) recorrida `vueltas` veces desde el punto `inicio`, en el sentido
    pedido (ccw = contra el reloj EN LA PANTALLA, con y hacia abajo). Cada vuelta cambia apenas de tamaño (jitter,
    [DECISIÓN DE DISEÑO]: así las vueltas no caen exactas una encima de otra, como en un boceto)."""
    if np.allclose(P[0], P[-1]):
        P = P[:-1]
    c = P.mean(0)
    # área con signo (y hacia abajo): > 0 => el orden de P va a favor del reloj en la pantalla
    area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    if (area > 0) == ccw:
        P = P[::-1]
    i0 = int(np.argmin(np.hypot(*(P - inicio).T)))
    P = np.roll(P, -i0, axis=0)
    n = len(P)
    total = int(round(vueltas * n))
    k = np.arange(total + 1)
    Q = P[k % n]
    # variación SUAVE: un valor cada media vuelta (desviación `jitter`), unido con rampas y suavizado; la primera
    # media vuelta va sobre la guía. (Antes: un paseo al azar punto por punto, que salía ~10 veces más grande y
    # tembloroso; corregido en T14.)
    nudos = np.arange(0, total + n // 2 + 1, max(n // 2, 1))
    val = rng.normal(0, jitter, len(nudos))
    val[0] = 0.0
    esc = 1 + np.interp(k, nudos, val)
    w = max(n // 4, 1)
    esc = np.convolve(np.pad(esc, w, mode="edge"), np.ones(2 * w + 1) / (2 * w + 1), mode="same")[w:-w]
    return c + (Q - c) * esc[:, None]


def _partir(P, largo_tramo, rng, traslape):
    """Parte una polilínea en tramos de ~largo_tramo (sorteado) que se enciman un poco (traslape, px)."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    L = s[-1]
    if L <= 1.3 * largo_tramo:
        return [P]
    n = max(2, int(round(L / largo_tramo)))
    cortes = np.linspace(0, L, n + 1)
    cortes[1:-1] += rng.normal(0, 0.15 * L / n, n - 1)
    cortes = np.sort(np.clip(cortes, 0, L))
    out = []
    for a, b in zip(cortes[:-1], cortes[1:]):
        a2, b2 = max(0, a - traslape), min(L, b + traslape * rng.uniform(0.2, 1))
        q = np.linspace(a2, b2, max(2, int((b2 - a2) / max(L / 200, 1e-6)) + 1))
        out.append(np.stack([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])], 1))
    return out


@dataclass
class Trazo:
    guia: np.ndarray            # (N,2) px: por dónde debe pasar el lápiz (ya con sobrepaso y vueltas)
    tipo: str                   # construccion / oculta / contorno
    sub: str
    presion: float
    velocidad_px_s: float
    pausa_ms: float = 0.0


class Planeador:
    """Vuelve las líneas calculadas en trazos ordenados con hábitos de diseñador. Todos los números vienen de
    HABITOS ([MEDIDO]); el orden de los grupos y cómo se usan es [DECISIÓN DE DISEÑO]."""

    # orden de los grupos (OpenSketch: proporciones 0,15 < andamio 0,23 < ejes 0,30 < cuadro de elipse 0,48 <
    # contorno 0,55 < ocultas 0,58), adaptado a cada figura [DECISIÓN DE DISEÑO]
    ORDEN = {
        "caja": [("construccion", "andamio"), ("construccion", "cruz"), ("contorno", "arista")],
        "piramide": [("construccion", "andamio"), ("construccion", "diagonal"), ("construccion", "eje"),
                     ("contorno", "arista")],
        "pelota": [("construccion", "silueta"), ("construccion", "eje"), ("construccion", "ecuador"),
                   ("construccion", "meridiano"), ("contorno", "silueta")],
        "cilindro": [("construccion", "eje"), ("construccion", "elipse"), ("contorno", "silueta"),
                     ("contorno", "elipse")],
        "cono": [("construccion", "eje"), ("construccion", "elipse"), ("contorno", "silueta"),
                 ("contorno", "elipse")],
    }

    def __init__(self, semilla=0, dibujar_ocultas=False):
        self.rng = np.random.default_rng(semilla)
        self.dibujar_ocultas = dibujar_ocultas    # las ocultas ya se dibujan como andamio en caja y pirámide

    def planear(self, lineas, tipo_figura):
        rng = self.rng
        todo = np.concatenate([L.P for L in lineas if L.tipo != "construccion"])
        lado = float(max(todo.max(0) - todo.min(0)))
        lienzo = lado / FIGURA_EN_LIENZO
        H = HABITOS
        trazos = []
        pluma = None
        for tipo, sub in self.ORDEN[tipo_figura]:
            grupo = [L for L in lineas if L.tipo == tipo and L.sub == sub]
            piezas = []
            for L in grupo:
                if tipo == "construccion":
                    if L.cerrada:
                        q = H["vueltas_elipse_construccion"]
                        v = _sortear_lognormal(rng, q["p25"], q["mediana"], q["p75"], lo=1.05, hi=3.0)
                        piezas.append(("elipse", L, v))
                    else:
                        piezas.append(("recta", L, None))
                else:
                    if L.cerrada:
                        piezas.append(("arco_cerrado", L, None))
                    else:
                        piezas.append(("abierta", L, None))
            # orden dentro del grupo: empieza por la más grande; luego la más cercana a la pluma (con ruido)
            hechas = []
            quedan = list(range(len(piezas)))
            while quedan:
                if pluma is None or not hechas:
                    tams = [_largo(piezas[i][1].P) for i in quedan]
                    k = quedan[int(np.argmax(tams))] if pluma is None else min(
                        quedan, key=lambda i: self._dist(piezas[i][1].P, pluma) / lado + 0.15 * rng.standard_normal())
                else:
                    k = min(quedan, key=lambda i: self._dist(piezas[i][1].P, pluma) / lado
                            + 0.15 * rng.standard_normal())
                quedan.remove(k)
                hechas.append(k)
                forma, L, v = piezas[k]
                nuevos = self._piezas_a_trazos(forma, L, v, pluma, lado, lienzo, tipo)
                for t in nuevos:
                    t.pausa_ms = _pausa(rng) if (trazos or t is not nuevos[0]) else 0.0
                    trazos.append(t)
                    pluma = t.guia[-1]
        return trazos

    @staticmethod
    def _dist(P, pluma):
        return float(min(np.hypot(*(P[0] - pluma)), np.hypot(*(P[-1] - pluma))))

    def _piezas_a_trazos(self, forma, L, v, pluma, lado, lienzo, tipo):
        rng, H = self.rng, HABITOS
        es_c = tipo == "construccion"
        pres = H["presion_construccion"] if es_c else H["presion_contorno"]
        vel = (H["vel_construccion_lienzo_s"] if es_c else H["vel_contorno_lienzo_s"]) * lienzo
        P = L.P
        # sentido: de la punta más cercana a la pluma; si no hay pluma, de izquierda a derecha [DECISIÓN]
        if forma in ("recta", "abierta"):
            if pluma is not None:
                if np.hypot(*(P[-1] - pluma)) < np.hypot(*(P[0] - pluma)):
                    P = P[::-1]
            elif P[0, 0] > P[-1, 0]:
                P = P[::-1]
        if forma == "recta":
            q = H["sobrepaso_construccion"]
            a = _sortear_cuartiles(rng, q["mediana"], q["p25"], q["p75"], lo=-0.08, hi=0.35)
            b = _sortear_cuartiles(rng, q["mediana"], q["p25"], q["p75"], lo=-0.08, hi=0.35)
            if L.sub in ("andamio",) and len(P) == 2:
                return [Trazo(_alargar(P, a, b), tipo, L.sub, pres * rng.uniform(.85, 1.15), vel)]
            if len(P) == 2:
                return [Trazo(_alargar(P, a * .5, b * .5), tipo, L.sub, pres * rng.uniform(.85, 1.15), vel)]
            return [Trazo(P, tipo, L.sub, pres, vel)]
        if forma == "elipse":
            ccw = rng.random() < H["contra_reloj_circulo"]
            # empieza arriba (lo más común en Quick, Draw!) con algo de azar [MEDIDO QD + DECISIÓN]
            top = P[np.argmin(P[:, 1])]
            inicio = top + rng.normal(0, 0.08 * lado, 2)
            G = _vueltas(P, v, ccw, inicio, rng)
            return [Trazo(G, tipo, L.sub, pres * rng.uniform(.85, 1.15), vel)]
        # contorno: tramos cortos, que casi paran en la esquina
        largo_tramo = H["largo_contorno_lienzo"] * lienzo * float(np.exp(rng.normal(0, 0.3)))
        if forma == "arco_cerrado":
            if np.allclose(P[0], P[-1]):
                P = P[:-1]
            top = int(np.argmin(P[:, 1]))
            P = np.roll(P, -top, axis=0)
            P = np.vstack([P, P[:1]])
            if rng.random() < H["contra_reloj_circulo"]:
                area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
                if area > 0:
                    P = P[::-1]
        if len(P) == 2:
            q = H["sobrepaso_contorno"]
            a = _sortear_cuartiles(rng, q["mediana"], q["p25"], q["p75"], lo=-0.06, hi=0.12)
            b = _sortear_cuartiles(rng, q["mediana"], q["p25"], q["p75"], lo=-0.06, hi=0.12)
            P = _alargar(P, a, b)
            P = np.stack([np.linspace(P[0, 0], P[1, 0], 50), np.linspace(P[0, 1], P[1, 1], 50)], 1)
        out = []
        for Q in _partir(P, largo_tramo, rng, traslape=0.02 * lado):
            out.append(Trazo(Q, tipo, L.sub, pres * rng.uniform(.9, 1.1), vel * float(np.exp(rng.normal(0, .2)))))
        return out


# ============================================================================= la mano
class Dibujante:
    """Pasa cada Trazo por la mano v12 (CPU), con la escala del puente (0,46 × lado) y la revisión de 4 px.
    Luego ajusta el tiempo de cada trazo a la velocidad del diseñador para su tipo (la FORMA del perfil de velocidad
    es la de la mano; solo cambia qué tan rápido) [DECISIÓN DE DISEÑO]."""
    ESCALA_REL = 0.46
    MAX_DESVIO_PX = 4.0
    REINTENTOS = 3
    MIN_MANO = 0.03
    LOTE = 24

    def __init__(self, semilla=0):
        import trazo_mano as m1
        from trazo_mano_v12 import ManoV12
        self.m1 = m1
        self.mano = ManoV12()
        self.semilla = semilla
        self.ultimo = {}

    def dibujar(self, trazos, lado):
        m1 = self.m1
        S = self.ESCALA_REL * lado
        guias, centros = {}, {}
        for i, t in enumerate(trazos):
            c = (t.guia.min(0) + t.guia.max(0)) / 2
            centros[i] = c
            if _largo(t.guia) / S >= self.MIN_MANO:
                g = m1.remuestrear((t.guia - c) / S)
                if _largo(g) < 24:
                    guias[i] = g
        hechos, pendientes, malos = {}, sorted(guias, key=lambda i: len(guias[i])), []
        for intento in range(self.REINTENTOS + 1):
            nuevos = []
            for a in range(0, len(pendientes), self.LOTE):
                grupo = pendientes[a:a + self.LOTE]
                res = self.mano.dibujar([guias[i] for i in grupo], semilla=self.semilla + 1000 * intento + a)
                for i, Hh in zip(grupo, res):
                    g = guias[i]
                    d = np.hypot(Hh[:, None, 0] - g[None, :, 0], Hh[:, None, 1] - g[None, :, 1])
                    if d.min(1).max() * S <= self.MAX_DESVIO_PX and d.argmin(1).max() >= 0.95 * (len(g) - 1):
                        hechos[i] = Hh
                    else:
                        nuevos.append(i)
            malos.append(len(nuevos))
            pendientes = nuevos
            if not pendientes:
                break
        out = []
        for i, t in enumerate(trazos):
            if i in hechos:
                Hh = hechos[i].copy()
                Hh[:, :2] = Hh[:, :2] * S + centros[i]
                por_mano = True
            else:
                Hh = _toque(t.guia)
                por_mano = False
            dur = _largo(Hh[:, :2]) / t.velocidad_px_s * 1000.0
            if Hh[-1, 2] > 0:
                Hh[:, 2] *= max(dur, 60.0) / Hh[-1, 2]
            out.append(dict(xy_t=Hh, tipo=t.tipo, sub=t.sub, presion=t.presion, pausa_ms=t.pausa_ms,
                            por_la_mano=por_mano))
        self.ultimo = dict(trazos=len(trazos), por_la_mano=len(hechos), fuera_de_guia_por_vuelta=malos,
                           de_un_toque=len(trazos) - len(hechos), escala_mano_px=round(S, 1))
        return out


def _toque(P, n=16):
    """Trazo sin la mano (muy corto o la mano se salió): sobre la guía con velocidad en campana (minimum jerk)."""
    s = np.linspace(0, 1, n)
    u = 10 * s ** 3 - 15 * s ** 4 + 6 * s ** 5
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    q = d / max(d[-1], 1e-9)
    xy = np.stack([np.interp(u, q, P[:, 0]), np.interp(u, q, P[:, 1])], 1)
    return np.column_stack([xy, s * 100.0])


# ============================================================================= pintar
def curva(Q, sub=8):
    """Catmull-Rom centrípeta por los puntos de la mano (copia de puente_anime/temblor_u01.curva): la línea pasa por
    cada punto sin picos entre uno y otro [DECISIÓN DE DISEÑO de T09]."""
    Q = np.asarray(Q, float)[:, :2]
    keep = np.concatenate([[True], np.hypot(*np.diff(Q, axis=0).T) > 1e-6])
    Q = Q[keep]
    if len(Q) < 3:
        return Q
    P = np.vstack([2 * Q[0] - Q[1], Q, 2 * Q[-1] - Q[-2]])
    out = [Q[:1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        t0 = 0.0
        t1 = t0 + max(np.hypot(*(p1 - p0)), 1e-6) ** 0.5
        t2 = t1 + max(np.hypot(*(p2 - p1)), 1e-6) ** 0.5
        t3 = t2 + max(np.hypot(*(p3 - p2)), 1e-6) ** 0.5
        t = np.linspace(t1, t2, sub + 1)[1:, None]
        a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
        a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
        a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
        b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
        b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
        out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    return np.vstack(out)


def pintar(dr, dibujo, desp=(0, 0), zoom=1.0, grosor=2.2, hasta_ms=None, colores=None):
    """Pinta lo que dibujó la mano. El grosor y el tono siguen la presión; entra y sale fino [DECISIÓN DE DISEÑO]."""
    colores = colores or {"construccion": (120, 135, 165), "oculta": (150, 160, 185), "contorno": (25, 25, 30)}
    t0 = 0.0
    for d in dibujo:
        t0 += d["pausa_ms"]
        H = d["xy_t"]
        if hasta_ms is not None and t0 > hasta_ms:
            break
        C = curva(H[:, :2], sub=4) if len(H) >= 3 else H[:, :2]
        T = np.interp(np.linspace(0, len(H) - 1, len(C)), np.arange(len(H)), H[:, 2]) + t0
        n = len(C)
        s = np.linspace(0, 1, n)
        afinado = np.clip(np.minimum(s, 1 - s) / 0.12, 0.25, 1.0) ** 0.6
        w_base = grosor * d["presion"] / HABITOS["presion_contorno"]
        col = colores.get(d["tipo"], (0, 0, 0))
        for a in range(1, n):
            if hasta_ms is not None and T[a] > hasta_ms:
                break
            w = max(1, int(round(w_base * afinado[a] * zoom)))
            p0 = ((C[a - 1, 0] + desp[0]) * zoom, (C[a - 1, 1] + desp[1]) * zoom)
            p1 = ((C[a, 0] + desp[0]) * zoom, (C[a, 1] + desp[1]) * zoom)
            dr.line([p0, p1], fill=col, width=w)
        t0 += float(H[-1, 2])
    return t0


def pintar_guia(dr, lineas, desp=(0, 0), zoom=1.0, color=(205, 205, 205), con_construccion=True):
    for L in lineas:
        if L.tipo == "construccion" and (not con_construccion or L.sub == "andamio"):
            continue
        col = color if L.tipo == "contorno" else tuple(min(255, c + 25) for c in color)
        pts = [((x + desp[0]) * zoom, (y + desp[1]) * zoom) for x, y in L.P]
        dr.line(pts, fill=col, width=1)


# ============================================================================= prueba
def prueba(salida=None):
    """Caja girando 0–360° (cada 15°) en 3 tamaños y 3 alturas de cámara, más una con inclinación (3 puntos):
    la distancia de cada arista proyectada a su punto de fuga calculado debe ser < 1 px (en una celda de 300 px)."""
    res, peor = [], 0.0
    peor_ang = 0.0
    for tam in [(1, 1, 1), (2, 0.6, 1.2), (0.4, 1.5, 0.7)]:
        for altura in [-1.5, 0.0, 1.8]:
            for incl in [0.0, 15.0]:
                for yaw in range(0, 360, 15):
                    cam = Camara(distancia=5.0, altura=altura, inclinacion=incl)
                    fig = Figura("caja", tam=tam, giro=(yaw, 0, 0))
                    L = lineas_de(fig, cam)
                    esc, desp = ajustar(L, 300.0)
                    e = error_fuga(L, cam, esc, desp)
                    for f in e:
                        if f["punto_de_fuga"] is not None:
                            peor = max(peor, f["peor_distancia_px"])
                        else:
                            peor_ang = max(peor_ang, f["peor_angulo_grados"])
                    vis = sum(1 for x in L if x.tipo == "contorno")
                    res.append(dict(tam=tam, altura=altura, inclinacion=incl, yaw=yaw, aristas_visibles=vis,
                                    familias=e))
    # caja también girada en pitch y roll
    for giro in [(30, 20, 0), (45, -25, 10), (120, 35, -20), (200, 10, 40)]:
        cam = Camara(distancia=4.0, altura=1.0)
        fig = Figura("caja", tam=(1, 1, 1), giro=giro)
        L = lineas_de(fig, cam)
        esc, desp = ajustar(L, 300.0)
        for f in error_fuga(L, cam, esc, desp):
            if f["punto_de_fuga"] is not None:
                peor = max(peor, f["peor_distancia_px"])
            else:
                peor_ang = max(peor_ang, f["peor_angulo_grados"])
    vis_ok = all(x["aristas_visibles"] in (4, 7, 9) for x in res)   # una caja muestra 4 (de frente), 7 o 9 aristas
    resumen = dict(casos=len(res) + 4, peor_distancia_px=peor, peor_angulo_grados_sin_fuga=peor_ang,
                   aprobada=bool(peor < 1.0 and peor_ang < 0.01 and vis_ok),
                   aristas_visibles_posibles=sorted({x["aristas_visibles"] for x in res}))
    if salida:
        with open(salida, "w", encoding="utf-8") as f:
            json.dump(dict(resumen=resumen, casos=res), f, ensure_ascii=False, indent=1, default=float)
    print(json.dumps(resumen, ensure_ascii=False))
    return resumen


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "prueba":
        prueba(sys.argv[2] if len(sys.argv) > 2 else None)
