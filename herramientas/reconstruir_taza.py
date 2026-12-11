"""Reconstruye en 3D una taza dibujada en una imagen de referencia (una sola vista, CPU).

Es el mismo método de reconstruir_silla.py, pero para objetos redondos:
  - cuerpo de revolución: radio en la boca, radio en la base, redondeo de la base y
    grueso de la pared;
  - asa: un arco (elipse o "elipse cuadrada") con tubo redondo, como las tazas de
    nuestro catálogo (catalogo_objetos/taza); o, con diseno["asa_modo"] = "curva", una curva
    libre (Bézier: de la unión de arriba a la de abajo con dos puntos de control), para poder
    copiar asas dibujadas que no son arcos (la de Kiki es una "D": arriba recta, abajo en diagonal).

Marcas (anotaciones.json), en píxeles de la imagen completa:
  - "siluetas": puntos del contorno del cuerpo, con su lado ("izq", "der", "abajo").
    El modelo pone ahí el punto más extremo de su cuerpo en ese renglón (o columna).
  - "curvas": puntos sobre una curva concreta: "borde" (orilla de afuera de la boca),
    "borde_cerca" (solo la mitad de la boca que da a la cámara), "borde_dentro" (orilla de adentro),
    "borde_dentro_punta_izq" / "_der" (las puntas de la elipse de adentro: su x y su altura),
    "asa_fuera" / "asa_dentro" (orilla de afuera / del hueco del asa), "asa" (cualquiera) y
    "asa_union" (dos puntos: dónde el asa toca el cuerpo, arriba y abajo).

Escala: una sola imagen no da tamaños. Se SUPONE la altura de la taza [SUPUESTO];
todo lo demás sale en proporción.

Uso (desde la raíz del estudio):
  python -I -B herramientas/reconstruir_taza.py G0267          (ajuste)
  python -I -B herramientas/reconstruir_taza.py G0267 --salidas (láminas, comparación y vuelta)
"""

import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import torch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reconstruir_silla as R  # noqa: E402

torch.set_default_dtype(torch.float64)

RAIZ = R.RAIZ
PRIVADO = R.PRIVADO
PUBLICO = R.PUBLICO
CATALOGO = RAIZ / "proyectos" / "02_trazo_natural" / "catalogo_objetos"
ALTO_MM = 95.0  # [SUPUESTO] alto de una taza común; fija la escala

# Cámara para tazas: la taza es redonda, así que girar la cámara alrededor del eje y girar el asa lo mismo
# da la misma imagen. Ese giro libre se quita poniendo la cámara siempre al frente (cx = 0, en +z):
# phi = 180 es asa de perfil a la izquierda de la imagen, phi = 90 es asa apuntando a la cámara.
# Los rangos son de objetos chicos (los de reconstruir_silla.py son de muebles y hacen pasos de 10 cm).
CAMARA_TAZA = {
    "cy": (150, -1500, 4000), "cz": (1500, 80, 12000),
    "yaw": (0, -80, 80), "pitch": (5, -45, 70), "roll": (0, -15, 15), "logf": (3.3, 2.5, 4.6),
}

PARAMS = {
    # nombre: (inicial, mínimo, máximo, descripción)
    "Rt": (40, 12, 90, "radio exterior en la boca"),
    "Rb": (40, 12, 90, "radio exterior en la base"),
    "rf": (5, 0.3, 30, "radio del redondeo de la base"),
    "e": (4, 1.0, 14, "grueso de la pared en la boca"),
    "ax": (45, 10, 130, "asa: distancia del centro del arco al eje de la taza"),
    "ay": (50, 3, 120, "asa: altura del centro del arco"),
    "arh": (22, 3, 80, "asa: radio horizontal del arco"),
    "arv": (28, 3, 80, "asa: radio vertical del arco"),
    "at": (5, 1.2, 15, "asa: radio del tubo (medio grueso)"),
    "an": (2.2, 2.0, 10.0, "asa: lo cuadrado del arco (2 = elipse; más = más cuadrada)"),
    "phi": (180, -400, 400, "asa: hacia dónde apunta, en grados alrededor del eje"),
    # asa como curva libre (Bézier cúbica en el plano del asa): de la unión de arriba a la de abajo
    "c1": (30, 0.0, 160, "asa (curva): cuánto sale el punto de control de arriba"),
    "d1": (0, -60, 60, "asa (curva): cuánto sube (+) o baja (-) el punto de control de arriba"),
    "c2": (30, 0.0, 160, "asa (curva): cuánto sale el punto de control de abajo"),
    "d2": (0, -60, 60, "asa (curva): cuánto sube (+) o baja (-) el punto de control de abajo"),
}
ASA = ["ax", "ay", "arh", "arv", "at", "an", "phi"]               # asa de arco (nuestro catálogo)
ASA_CURVA = ["ax", "ay", "arv", "c1", "d1", "c2", "d2", "at", "phi"]  # asa de curva libre (para copiar dibujos)
SIN_UNIDAD = {"an", "phi"}


class Taza:
    def __init__(self, diseno=None, iniciales=None, camara=None):
        self.diseno = dict(diseno or {})
        self.H = float(self.diseno.get("alto_mm", ALTO_MM))
        self.con_asa = self.diseno.get("asa", True)
        cuerpo = ["Rt", "Rb", "rf", "e"]
        asa = ASA_CURVA if self.diseno.get("asa_modo") == "curva" else ASA
        self.nombres = cuerpo + (asa if self.con_asa else [])
        lim = self.diseno.get("limites", {})
        ini = dict(self.diseno.get("iniciales", {}))
        ini.update(iniciales or {})
        self.rango = {n: tuple(lim.get(n, PARAMS[n][1:3])) for n in self.nombres}
        self.lo = torch.tensor([self.rango[n][0] for n in self.nombres])
        self.hi = torch.tensor([self.rango[n][1] for n in self.nombres])
        self.crudo = torch.tensor([R.a_crudo(ini.get(n, PARAMS[n][0]), *self.rango[n]) for n in self.nombres],
                                  requires_grad=True)
        camara = dict(camara or {})
        if abs(camara.get("cx", 0.0)) > 1e-9:
            # llevar la cámara al frente girando todo junto (cámara y asa): la imagen no cambia
            giro = math.atan2(camara["cx"], camara["cz"])
            camara["cz"] = math.hypot(camara["cx"], camara["cz"])
            camara["cx"] = 0.0
            camara["yaw"] = camara.get("yaw", 0.0) + math.degrees(giro)
            if "phi" in self.nombres:
                phi = ini.get("phi", PARAMS["phi"][0]) + math.degrees(giro)
                lo_, hi_ = self.rango["phi"]
                while phi > hi_:
                    phi -= 360
                while phi < lo_:
                    phi += 360
                self.crudo.data[self.nombres.index("phi")] = R.a_crudo(phi, lo_, hi_)
        self.cnombres = list(CAMARA_TAZA)
        self.clo = torch.tensor([CAMARA_TAZA[n][1] for n in self.cnombres])
        self.chi = torch.tensor([CAMARA_TAZA[n][2] for n in self.cnombres])
        self.ccrudo = torch.tensor([R.a_crudo(camara.get(n, CAMARA_TAZA[n][0]), *CAMARA_TAZA[n][1:])
                                    for n in self.cnombres], requires_grad=True)

    def p(self):
        return dict(zip(self.nombres, self.lo + (self.hi - self.lo) * torch.sigmoid(self.crudo)))

    def c(self):
        return self.armar_c(self.clo + (self.chi - self.clo) * torch.sigmoid(self.ccrudo))

    def armar_c(self, valores):
        c = dict(zip(self.cnombres, valores))
        c["cx"] = torch.zeros((), dtype=valores.dtype)
        return c

    def valores(self):
        with torch.no_grad():
            return {k: float(v) for k, v in self.p().items()}, {k: float(v) for k, v in self.c().items()}


# ---------------------------------------------------------------------------
# Geometría (torch, diferenciable)
# ---------------------------------------------------------------------------
def perfil(p, H, y):
    """Radio exterior del cuerpo a la altura y (con el redondeo de la base)."""
    lin = p["Rb"] + (p["Rt"] - p["Rb"]) * y / H
    d = torch.clamp(p["rf"] - y, min=0.0)
    return lin - p["rf"] + torch.sqrt(torch.clamp(p["rf"] ** 2 - d ** 2, min=1e-9))


RESOLUCION = {"ny": 170, "nt": 220}  # muestras del cuerpo para las siluetas (el perfil del asa usa menos)


def muestras_cuerpo(p, H, ny=None, nt=None):
    ny = ny or RESOLUCION["ny"]
    nt = nt or RESOLUCION["nt"]
    y = torch.linspace(0.0, H, ny)
    r = perfil(p, H, y)
    t = torch.linspace(0, 2 * math.pi, nt + 1)[:-1]
    X = torch.stack([r[:, None] * torch.cos(t)[None], y[:, None].expand(ny, nt), r[:, None] * torch.sin(t)[None]], -1)
    return X.reshape(-1, 3)


def circulo(r, y, n=720):
    t = torch.linspace(0, 2 * math.pi, n + 1)[:-1]
    return torch.stack([r * torch.cos(t), y * torch.ones_like(t), r * torch.sin(t)], -1)


def potencia(x, ex):
    return torch.sign(x) * (torch.abs(x) + 1e-12) ** ex


def asa_plano(p, n=160, extra=1.0):
    """Eje del asa en su plano: (cuánto sale del eje de la taza, altura). Va de la unión de arriba a la de abajo."""
    if "c1" in p:
        e = 0.06 * (extra - 1.0) / 0.15
        t = torch.linspace(-e, 1.0 + e, n)
        u0, v0 = p["ax"], p["ay"] + p["arv"]
        u3, v3 = p["ax"], p["ay"] - p["arv"]
        u1, v1 = p["ax"] + p["c1"], v0 + p["d1"]
        u2, v2 = p["ax"] + p["c2"], v3 + p["d2"]
        a, b = (1 - t) ** 3, 3 * (1 - t) ** 2 * t
        c, d = 3 * (1 - t) * t ** 2, t ** 3
        return a * u0 + b * u1 + c * u2 + d * u3, a * v0 + b * v1 + c * v2 + d * v3
    th = torch.linspace(math.pi / 2 * extra, -math.pi / 2 * extra, n)
    ex = 2.0 / p["an"]
    return p["ax"] + p["arh"] * potencia(torch.cos(th), ex), p["ay"] + p["arv"] * potencia(torch.sin(th), ex)


def asa_centro(p, n=160, extra=1.0):
    radial, y = asa_plano(p, n, extra)
    ph = torch.deg2rad(p["phi"])
    return torch.stack([radial * torch.cos(ph), y, radial * torch.sin(ph)], -1)


def asa_orillas(p, cam, centro_px, lado="ambas"):
    """Las orillas del asa en la imagen: el eje proyectado, corrido ± el radio del tubo.

    lado="fuera": solo la orilla de afuera (lejos del centro del arco);
    lado="dentro": solo la del hueco (hacia el centro del arco); "ambas": las dos.
    Separarlas evita que la orilla de afuera del dibujo se pegue a la de adentro del modelo.
    """
    uv, z = R.proyectar(asa_centro(p), cam, centro_px)
    d = torch.cat([uv[1:2] - uv[0:1], (uv[2:] - uv[:-2]) / 2, uv[-1:] - uv[-2:-1]])
    n = torch.stack([-d[:, 1], d[:, 0]], -1)
    n = n / torch.linalg.norm(n, dim=1, keepdim=True)
    ph = torch.deg2rad(p["phi"])
    centro3 = torch.stack([p["ax"] * torch.cos(ph), p["ay"], p["ax"] * torch.sin(ph)])[None]
    cpx, _ = R.proyectar(centro3, cam, centro_px)
    signo = torch.sign(((cpx - uv) * n).sum(1)).detach()
    signo = torch.where(signo == 0, torch.ones_like(signo), signo)
    n_dentro = n * signo[:, None]
    rad = (p["at"] * cam[4] / z)[:, None]
    if lado == "fuera":
        return uv - n_dentro * rad
    if lado == "dentro":
        return uv + n_dentro * rad
    if lado == "eje":
        return uv, rad[:, 0]
    return torch.cat([uv + n * rad, uv - n * rad])


def curva_modelo(p, H, cam, centro_px, nombre):
    if nombre.startswith("borde"):
        # "borde" (orilla de afuera) o "borde_dentro" (orilla de adentro), entera o solo la mitad
        # que da a la cámara ("_cerca", siempre visible) o la de atrás ("_lejos")
        base, _, mitad = nombre.partition("_cerca") if nombre.endswith("_cerca") else nombre.partition("_lejos")
        r = p["Rt"] - p["e"] if base == "borde_dentro" else p["Rt"]
        X = circulo(r, torch.tensor(H))
        if mitad == "" and nombre.endswith(("_cerca", "_lejos")):
            C = cam[0]
            frente = ((X[:, 0] * C[0] + X[:, 2] * C[2]) > 0).detach()
            X = X[frente] if nombre.endswith("_cerca") else X[~frente]
        uv, _ = R.proyectar(X, cam, centro_px)
    elif nombre == "fondo":
        uv, _ = R.proyectar(circulo(p["Rb"] - p["rf"], torch.tensor(0.0)), cam, centro_px)
    elif nombre == "asa":
        uv = asa_orillas(p, cam, centro_px)
    elif nombre == "asa_fuera":
        uv = asa_orillas(p, cam, centro_px, "fuera")
    elif nombre == "asa_dentro":
        uv = asa_orillas(p, cam, centro_px, "dentro")
    else:
        raise ValueError(nombre)
    return uv


# ---------------------------------------------------------------------------
# Pérdidas
# ---------------------------------------------------------------------------
def residuos(p, c, H, anot, centro_px, sigma_v=1.3, tau=0.35):
    cam = R.base_camara(c)
    r, w, et = [], [], []
    if anot.get("siluetas"):
        uv, _ = R.proyectar(muestras_cuerpo(p, H), cam, centro_px)
        for s in anot["siluetas"]:
            q = torch.tensor(s["xy"], dtype=torch.float64)
            if s["lado"] in ("izq", "der"):
                ventana, valor, qv, qt = uv[:, 1], uv[:, 0], q[:, 1], q[:, 0]
            else:
                ventana, valor, qv, qt = uv[:, 0], uv[:, 1], q[:, 0], q[:, 1]
            sg = -1.0 if s["lado"] in ("izq", "arriba") else 1.0
            logw = -((ventana[None] - qv[:, None]) ** 2) / (2 * sigma_v ** 2)
            ext = sg * tau * (torch.logsumexp(sg * valor[None] / tau + logw, 1) - torch.logsumexp(logw, 1))
            r.append(qt - ext)
            w += [s.get("peso", 1.0)] * len(q)
            et += [s["id"]] * len(q)
    for k in anot.get("curvas", []):
        if k["curva"] == "asa_union":
            C = asa_centro(p, n=2)  # sus dos puntas: unión de arriba y unión de abajo
            uv, _ = R.proyectar(C, cam, centro_px)
            q = torch.tensor(k["xy"], dtype=torch.float64)
            r.append(torch.linalg.norm(q - uv, dim=1))
            w += [k.get("peso", 1.0)] * len(q)
            et += [k["id"]] * len(q)
            continue
        q = torch.tensor(k["xy"], dtype=torch.float64)
        if k["curva"] in ("borde_dentro_punta_izq", "borde_dentro_punta_der"):
            # punta izquierda/derecha de la elipse de adentro de la boca. Su x da el ancho del labio y su altura
            # da el centro de la boca (aunque el dibujante aplaste la elipse, la aplasta hacia su centro: las
            # puntas no suben ni bajan). Con distancia a la curva, la marca podía caer en el arco de enfrente
            # de una elipse más grande y el labio se iba a 1 mm. Aquí se compara con el extremo de verdad.
            uv, _ = R.proyectar(circulo(p["Rt"] - p["e"], torch.tensor(H)), cam, centro_px)
            i_ext = int(torch.argmin(uv[:, 0]) if k["curva"].endswith("izq") else torch.argmax(uv[:, 0]))
            r.append(q[:, 0] - uv[i_ext, 0])
            r.append((q[:, 1].mean() - uv[i_ext, 1]).reshape(1))
            w += [k.get("peso", 1.0)] * (len(q) + 1)
            et += [k["id"]] * (len(q) + 1)
            continue
        if k["curva"] == "asa_dentro":
            # orilla del hueco = borde del tubo visto: distancia al eje proyectado menos el radio del tubo
            eje, rad = asa_orillas(p, cam, centro_px, "eje")
            d = torch.linalg.norm(q[:, None] - eje[None], dim=2) - rad[None]
            r.append(-0.25 * torch.logsumexp(-d / 0.25, 1))
            w += [k.get("peso", 1.0)] * len(q)
            et += [k["id"]] * len(q)
            continue
        uv = curva_modelo(p, H, cam, centro_px, k["curva"])
        d = torch.linalg.norm(q[:, None] - uv[None], dim=2)
        r.append(-0.25 * torch.logsumexp(-d / 0.25, 1))
        w += [k.get("peso", 1.0)] * len(q)
        et += [k["id"]] * len(q)
    return torch.cat(r), torch.tensor(w), et


def previa(p, c, H, diseno):
    t = (c["roll"] / 5) ** 2 * 0.1
    if "ax" in p:
        # el asa está pegada al cuerpo: sus dos uniones (el eje del tubo) quedan en la superficie, ±2 mm.
        # No es suposición de estilo sino física: con una previa floja el asa "flotaba" fuera del cuerpo
        # para poder girar hacia la cámara y alargarse sin cambiar la imagen.
        for y_u in (p["ay"] + p["arv"], p["ay"] - p["arv"]):
            t = t + ((p["ax"] - perfil(p, H, y_u)) / 2.0) ** 2 * 0.5
        t = t + torch.relu(p["ay"] + p["arv"] + p["at"] - H) ** 2 / 25 * 0.1
        t = t + torch.relu(p["at"] - (p["ay"] - p["arv"])) ** 2 / 25 * 0.1
    for q in diseno.get("previas", []):
        pc = {**p, **c}
        v = pc[q["num"]] / pc[q["den"]] if q.get("den") else pc[q["num"]]
        t = t + ((v - q["media"]) / q["sd"]) ** 2 * q.get("peso", 0.5)
    return t


def huber(r, delta=3.0):
    a = r.abs()
    return torch.where(a < delta, 0.5 * r ** 2, delta * (a - 0.5 * delta))


def perdida(m, anot, centro_px):
    p, c = m.p(), m.c()
    r, w, _ = residuos(p, c, m.H, anot, centro_px)
    return (w * huber(r)).sum() / w.sum() + previa(p, c, m.H, m.diseno)


def ajustar(m, anot, centro_px, pasos=600, lr=0.03, lbfgs=True, iter_lbfgs=300):
    opt = torch.optim.Adam([m.crudo, m.ccrudo], lr=lr)
    for _ in range(pasos):
        opt.zero_grad()
        perd = perdida(m, anot, centro_px)
        perd.backward()
        opt.step()
    if lbfgs:
        lb = torch.optim.LBFGS([m.crudo, m.ccrudo], lr=0.5, max_iter=iter_lbfgs, line_search_fn="strong_wolfe")

        def cierre():
            lb.zero_grad()
            pp = perdida(m, anot, centro_px)
            pp.backward()
            return pp
        lb.step(cierre)
    with torch.no_grad():
        return float(perdida(m, anot, centro_px))


def incertidumbre(m, anot, centro_px):
    n_p = len(m.nombres)
    with torch.no_grad():
        v0 = torch.cat([m.lo + (m.hi - m.lo) * torch.sigmoid(m.crudo), m.clo + (m.chi - m.clo) * torch.sigmoid(m.ccrudo)])

    def f(v):
        p = dict(zip(m.nombres, v[:n_p]))
        c = m.armar_c(v[n_p:])
        r, w, _ = residuos(p, c, m.H, anot, centro_px)
        return r * torch.sqrt(w)

    r0 = f(v0).detach()
    J = torch.autograd.functional.jacobian(f, v0)
    gl = max(len(r0) - len(v0), 1)
    sigma = math.sqrt(float((r0 ** 2).sum()) / gl)
    rango = torch.cat([m.hi - m.lo, m.chi - m.clo])
    P = torch.diag((sigma / (0.5 * rango)) ** 2)
    cov = torch.linalg.inv(J.T @ J + P) * sigma ** 2
    err = torch.sqrt(torch.diag(cov)).numpy()
    salida = dict(zip(m.nombres + m.cnombres, err))
    if "phi" in m.nombres:
        # medidas que salen de varios parámetros: su error se propaga con la covarianza
        derivadas = [("asa_mira", lambda p, c: asa_mira(p, c)), ("asa_sale", lambda p, c: asa_sale(p, m.H))]
        if "c1" in m.nombres:
            derivadas += [("asa_brazo_arriba", lambda p, c: torch.rad2deg(torch.atan2(p["d1"], p["c1"]))),
                          ("asa_brazo_abajo", lambda p, c: torch.rad2deg(torch.atan2(p["d2"], p["c2"])))]
        for nombre, fn in derivadas:
            v = v0.clone().requires_grad_(True)
            p = dict(zip(m.nombres, v[:n_p]))
            c = m.armar_c(v[n_p:])
            fn(p, c).backward()
            g = v.grad
            salida[nombre] = float(torch.sqrt(g @ cov @ g))
    return salida, sigma


def asa_sale(p, H):
    """Cuánto sale el asa del cuerpo (mm), en su parte más salida, contando el grueso del tubo."""
    u, v = asa_plano(p, n=400)
    return (u - perfil(p, H, v)).max() + p["at"]


def asa_mira(p, c):
    """Ángulo (grados, 0-180) entre hacia dónde apunta el asa y hacia dónde está la cámara, visto desde arriba.

    0 = el asa apunta a la cámara; 90 = asa de perfil (se ve de lado); 180 = apunta lejos de la cámara.
    No depende de por dónde se le dé la vuelta a la taza (phi solo no significa nada sin la cámara).
    """
    cam_az = torch.atan2(c["cz"], c["cx"])
    d = torch.deg2rad(p["phi"]) - cam_az
    return torch.rad2deg(torch.atan2(torch.sin(d).abs(), torch.cos(d)))


# ---------------------------------------------------------------------------
# Malla y dibujo de línea (numpy): siluetas + orillas, con lo oculto quitado
# ---------------------------------------------------------------------------
def malla(p, H, ny=48, nt=72, n_asa=90, nv_asa=12):
    """Rejillas de la taza: cada una (nombre, V[ni, nj, 3], cerrada_en_j, filas_orilla)."""
    p = {k: float(v) for k, v in p.items()}
    t = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    # cuerpo de afuera: más anillos cerca de la base para el redondeo
    ys = np.unique(np.concatenate([np.linspace(0, min(p["rf"], H) * 1.0, 12), np.linspace(0, H, ny)]))
    pt = {k: torch.tensor(v) for k, v in p.items()}
    rs = perfil(pt, H, torch.tensor(ys)).numpy()
    afuera = np.stack([rs[:, None] * np.cos(t)[None], np.broadcast_to(ys[:, None], (len(ys), nt)),
                       rs[:, None] * np.sin(t)[None]], -1)
    # fondo: disco de la base (anillos hacia el centro)
    rb = rs[0]
    rr = np.linspace(rb, 0.0, 6)
    fondo = np.stack([rr[:, None] * np.cos(t)[None], np.zeros((6, nt)), rr[:, None] * np.sin(t)[None]], -1)
    # adentro: pared interior (de la boca al piso interior) y piso interior
    fondo_int = min(max(p["e"] * 1.5, 3.0), H * 0.5)
    yi = np.linspace(H, fondo_int, 24)
    ri = np.maximum(perfil(pt, H, torch.tensor(yi)).numpy() - p["e"], 1.0)
    adentro = np.stack([ri[:, None] * np.cos(t)[None], np.broadcast_to(yi[:, None], (len(yi), nt)),
                        ri[:, None] * np.sin(t)[None]], -1)
    rr2 = np.linspace(ri[-1], 0.0, 5)
    piso = np.stack([rr2[:, None] * np.cos(t)[None], np.full((5, nt), fondo_int), rr2[:, None] * np.sin(t)[None]], -1)
    # boca: anillo plano entre la orilla de afuera y la de adentro
    rt = rs[-1]
    boca = np.stack([np.array([rt, ri[0]])[:, None] * np.cos(t)[None], np.full((2, nt), H),
                     np.array([rt, ri[0]])[:, None] * np.sin(t)[None]], -1)
    # la orilla de abajo del cuerpo (anillo 0) siempre es candidata: con la base redondeada, el cambio de cara
    # puede caer entre el cuerpo y el disco de la base (dos rejillas distintas) y la línea de abajo se perdía.
    # Si queda tapada por el redondeo, el z-buffer la quita.
    rejillas = [("cuerpo", afuera, True, [len(ys) - 1, 0]),
                ("fondo", fondo, True, []), ("adentro", adentro, True, [0]), ("piso", piso, True, []),
                ("boca", boca, True, [])]
    if "ax" in p:
        C = asa_centro(pt, n=n_asa, extra=1.15).numpy()
        tg = np.gradient(C, axis=0)
        tg /= np.linalg.norm(tg, axis=1, keepdims=True)
        ph = math.radians(p["phi"])
        b = np.array([-math.sin(ph), 0.0, math.cos(ph)])  # normal al plano del asa
        n1 = np.cross(b, tg)
        n1 /= np.linalg.norm(n1, axis=1, keepdims=True)
        a = np.linspace(0, 2 * np.pi, nv_asa, endpoint=False)
        tubo = (C[:, None] + p["at"] * (np.cos(a)[None, :, None] * n1[:, None] + np.sin(a)[None, :, None] * b[None, None]))
        rejillas.append(("asa", tubo, True, []))
    return rejillas


def triangulos_rejillas(rejillas):
    tris = []
    for _, V, cerrada, _ in rejillas:
        ni, nj = V.shape[:2]
        jj = nj if cerrada else nj - 1
        for i in range(ni - 1):
            for j in range(jj):
                j2 = (j + 1) % nj
                a, b, c, d = V[i, j], V[i + 1, j], V[i + 1, j2], V[i, j2]
                tris.append((a, b, c))
                tris.append((a, c, d))
    return np.array(tris)


def aristas_candidatas(rejillas, C):
    """Aristas de silueta (una cara de frente y la otra de espaldas) y orillas fijas."""
    segs = []
    for nombre, V, cerrada, filas in rejillas:
        ni, nj = V.shape[:2]
        Vn = np.concatenate([V, V[:, :1]], 1) if cerrada else V
        A, B, D = Vn[:-1, :-1], Vn[1:, :-1], Vn[:-1, 1:]
        N = np.cross(B - A, D - A)
        centro = (Vn[:-1, :-1] + Vn[1:, 1:]) / 2
        cara = np.einsum("ijk,ijk->ij", N, C - centro) > 0  # de frente a la cámara
        # entre vecinos en j (arista a lo largo de i)
        mj = cara.shape[1]
        for i in range(cara.shape[0]):
            for j in range(mj):
                j2 = j + 1
                if j2 >= mj:
                    if not cerrada:
                        continue
                    j2 = 0
                if cara[i, j] != cara[i, j2]:
                    segs.append((Vn[i, j + 1], Vn[i + 1, j + 1]))
        for i in range(cara.shape[0] - 1):
            for j in range(mj):
                if cara[i, j] != cara[i + 1, j]:
                    segs.append((Vn[i + 1, j], Vn[i + 1, j + 1]))
        for f in filas:
            for j in range(nj if cerrada else nj - 1):
                segs.append((V[f, j], V[f, (j + 1) % nj]))
    return segs


def dibujar(p, H, cam, tam, centro_px=None, grueso=2, color=(30, 30, 30), fondo=(255, 255, 255), lienzo=None,
            escala=1.0, origen=(0.0, 0.0), devolver_puntos=False):
    """Dibujo de línea de la taza vista con 'cam' (tupla numpy de base_camara/camara_orbita)."""
    w, h = tam
    centro_px = centro_px or (w / 2, h / 2)
    pr = R.proyector_np(cam)
    origen = np.asarray(origen, float)

    def proy(X):
        uv, z = pr(X, centro_px)
        return (uv - origen) * escala, z
    rej = malla(p, H)
    tris = triangulos_rejillas(rej)
    uv, z = proy(tris.reshape(-1, 3))
    zbuf, _ = R.rasterizar(uv.reshape(-1, 3, 2), z.reshape(-1, 3), h, w, 1.0, np.zeros(2))
    segs = aristas_candidatas(rej, np.asarray(cam[0], float))
    im = lienzo or Image.new("RGB", (w, h), fondo)
    d = ImageDraw.Draw(im, "RGBA")
    tol = 0.012 * H
    puntos = []
    for a, b in segs:
        qa, _ = proy(np.stack([a, b]))
        n = max(2, int(np.linalg.norm(qa[1] - qa[0]) / 0.8))
        ts = np.linspace(0, 1, n)
        X = a[None] * (1 - ts[:, None]) + b[None] * ts[:, None]
        q, zq = proy(X)
        xi = np.clip(q[:, 0].astype(int), 0, w - 1)
        yi = np.clip(q[:, 1].astype(int), 0, h - 1)
        dentro = (q[:, 0] >= 0) & (q[:, 0] < w) & (q[:, 1] >= 0) & (q[:, 1] < h)
        vis = dentro & (zq <= R.ndi_max_local(zbuf, yi, xi) + tol)
        for i in range(n - 1):
            if vis[i] and vis[i + 1]:
                d.line([tuple(q[i]), tuple(q[i + 1])], fill=color, width=grueso)
        puntos.append(q[vis])
    if devolver_puntos:
        return im, (np.concatenate(puntos) if puntos else np.zeros((0, 2)))
    return im


def cam_np(c):
    with torch.no_grad():
        C, der, arr, fwd, f = R.base_camara({k: torch.tensor(float(v)) for k, v in c.items()})
    return C.numpy(), der.numpy(), arr.numpy(), fwd.numpy(), float(f)


# ---------------------------------------------------------------------------
# Revisión contra la tinta (sin ajustar: solo mide)
# ---------------------------------------------------------------------------
def medir_tinta(p, c, H, imagen, region, poligonos, tapado, modo="linea", escala=3):
    x0, y0, x1, y1 = region
    eje, _, dentro, tela = R.tinta(imagen, region, escala, poligonos, tapado, modo=modo)
    dist = ndi.distance_transform_edt(~eje) / escala
    centro_img = (imagen.width / 2, imagen.height / 2)
    tam = ((x1 - x0) * escala, (y1 - y0) * escala)
    _, q = dibujar(p, H, cam_np(c), tam, centro_px=centro_img, escala=escala, origen=(x0, y0), devolver_puntos=True)
    xi = np.clip(q[:, 0].astype(int), 0, tam[0] - 1)
    yi = np.clip(q[:, 1].astype(int), 0, tam[1] - 1)
    ok = dentro[yi, xi] & ~tela[yi, xi]
    dq = dist[yi[ok], xi[ok]]
    ys, xs = np.nonzero(eje)
    arbol = cKDTree(q / escala)
    dd, _ = arbol.query(np.stack([xs + 0.5, ys + 0.5], 1) / escala, distance_upper_bound=5.0)
    return dict(muestras=int(ok.sum()), mediana_px=float(np.median(dq)) if len(dq) else None,
                cerca_2px=float(np.mean(dq <= 2)) if len(dq) else None,
                tinta_explicada=float(np.isfinite(dd).mean()) if len(dd) else None)


# ---------------------------------------------------------------------------
# Medidas para leer
# ---------------------------------------------------------------------------
def resumen(p, err, H, previas=()):
    sup = {q["num"]: q for q in previas}
    filas = {}
    for n, v in p.items():
        e = float(err[n])
        if n in SIN_UNIDAD:
            estado = "medido" if e <= {"an": 0.4, "ak": 0.12}.get(n, 8.0) else "poco determinado"
        else:
            estado = "medido" if e <= max(1.5, 0.12 * abs(v)) else "poco determinado"
        filas[n] = dict(valor=round(v, 2), error_tipico=round(e, 2), unidad="°" if n == "phi" else ("" if n in ("an", "ak") else "mm"),
                        estado=estado, que_es=PARAMS[n][3])
        if n in sup and estado != "medido":
            filas[n]["estado"] = "supuesto"
            filas[n]["supuesto_de"] = sup[n].get("fuente", "")
    return filas


def lectura_facil(p, H, c=None):
    pt = {k: torch.tensor(float(v)) for k, v in p.items()}
    out = dict(alto_mm=H, diametro_boca_mm=round(2 * p["Rt"], 1), diametro_base_mm=round(2 * p["Rb"], 1),
               alto_entre_diametro=round(H / (2 * p["Rt"]), 2), redondeo_base_mm=round(p["rf"], 1),
               pared_mm=round(p["e"], 1))
    if "ax" in p:
        u, v = asa_plano(pt, n=400)
        sale = u - perfil(pt, H, v)
        i = int(torch.argmax(sale))
        out.update(asa_sale_mm=round(float(sale[i]) + p["at"], 1),
                   asa_altura_de_lo_que_mas_sale_mm=round(float(v[i]), 1),
                   asa_alto_mm=round(float(v.max() - v.min()) + 2 * p["at"], 1), asa_grueso_mm=round(2 * p["at"], 1),
                   asa_hueco_alto_mm=round(2 * (p["arv"] - p["at"]), 1),
                   asa_union_arriba_mm=round(p["ay"] + p["arv"], 1), asa_union_abajo_mm=round(p["ay"] - p["arv"], 1))
        if "c1" in p:
            arriba = math.degrees(math.atan2(p["d1"], p["c1"]))
            abajo = math.degrees(math.atan2(p["d2"], p["c2"]))
            out.update(asa_brazo_arriba_grados=round(arriba, 1), asa_brazo_abajo_grados=round(abajo, 1))

            def brazo(a):
                return "recto" if abs(a) < 15 else (f"sube {a:.0f}°" if a > 0 else f"baja {-a:.0f}°")
            alto = (float(v[i]) - (p["ay"] - p["arv"])) / max(2 * p["arv"], 1e-6)
            carga = "arriba" if alto > 0.58 else ("abajo" if alto < 0.42 else "al centro")
            out["asa_forma"] = f"curva libre: brazo de arriba {brazo(arriba)}, brazo de abajo {brazo(abajo)}; sale más {carga}"
            out["asa_forma_corta"] = f"arriba {brazo(arriba)} · abajo {brazo(abajo)}"
        else:
            out["asa_forma"] = "elipse" if p["an"] < 2.6 else ("casi cuadrada" if p["an"] > 4 else "entre elipse y cuadrada")
        if c is not None:
            ct = {k: torch.tensor(float(v)) for k, v in c.items()}
            out["asa_respecto_a_camara_grados"] = round(float(asa_mira(pt, ct)), 1)
    return out


# ---------------------------------------------------------------------------
# Ajuste completo
# ---------------------------------------------------------------------------
def principal(ident):
    priv = PRIVADO / ident
    pub = PUBLICO / ident
    pub.mkdir(parents=True, exist_ok=True)
    anot = json.loads((priv / "anotaciones.json").read_text(encoding="utf-8"))
    refs = json.loads((RAIZ / "proyectos/02_trazo_natural/estudio_referencias/medidor_v1/referencias.json")
                      .read_text(encoding="utf-8"))
    ref = next(r for r in refs if r["id"] == ident)
    imagen = Image.open(RAIZ / anot["imagen"]).convert("RGB")
    centro_px = (imagen.width / 2, imagen.height / 2)
    diseno = anot.get("diseno", {})
    H = float(diseno.get("alto_mm", ALTO_MM))
    todos = np.array([q for s in anot.get("siluetas", []) + anot.get("curvas", []) for q in s["xy"]], float)
    objetivo = todos.mean(0)
    alto_px = todos[:, 1].max() - todos[:, 1].min()
    phi0 = diseno.get("iniciales", {}).get("phi", 180.0)
    salidas = []
    for el in diseno.get("rejilla_el", (0, 15, 30, 45)):
        for logf in (3.2,):
            for dphi in (-50, 0, 50):
                dist = 10 ** logf * H / alto_px
                cam0 = R.camara_inicial(0, el, dist, logf, objetivo, centro_px, centro_silla=(0.0, H / 2, 0.0))
                m = Taza(diseno, {"phi": phi0 + dphi}, cam0)
                perd = ajustar(m, anot, centro_px, pasos=120, lbfgs=False)
                salidas.append((perd, el, logf, dphi, m))
                print("inicio", el, logf, dphi, round(perd, 3), flush=True)
    salidas.sort(key=lambda s: s[0])
    mejor = None
    registro = dict(id=ident, etapas=[])
    for perd0, el, logf, dphi, m in salidas[:3]:
        perd = ajustar(m, anot, centro_px, pasos=800, lr=0.01)
        with torch.no_grad():
            r, w, _ = residuos(m.p(), m.c(), H, anot, centro_px)
        rms = float(torch.sqrt((r ** 2).mean()))
        registro["etapas"].append(dict(salida=[el, logf, dphi], perdida=perd, rms_px=rms))
        print("ajuste", el, logf, dphi, round(perd, 3), round(rms, 2), flush=True)
        if mejor is None or perd < mejor[0]:
            mejor = (perd, m)
    m = mejor[1]
    with torch.no_grad():
        r, w, et = residuos(m.p(), m.c(), H, anot, centro_px)
    r = r.numpy()
    por_marca = {}
    for e_, x in zip(et, r):
        por_marca.setdefault(e_, []).append(abs(float(x)))
    err, sigma = incertidumbre(m, anot, centro_px)
    p, c = m.valores()
    x0, y0, x1, y1 = ref["rectangulo"]
    region = (max(x0 - 25, 0), max(y0 - 25, 0), min(x1 + 25, imagen.width), min(y1 + 25, imagen.height))
    tapado = ref.get("tapado", []) + anot.get("tapado_extra", [])
    tinta_ = medir_tinta(p, c, H, imagen, region, ref["poligonos"], tapado, modo=ref.get("tipo", "linea"))
    print("tinta", tinta_, flush=True)
    info = dict(
        id=ident, objeto=ref["objeto"], obra=ref["obra"], fuente=ref["url"], diseno=diseno,
        escala=f"[SUPUESTO] taza de {H:.0f} mm de alto; todo lo demás es proporción medida",
        medidas=resumen(p, err, H, diseno.get("previas", [])), lectura_facil=lectura_facil(p, H, c),
        camara={k: round(v, 3) for k, v in c.items()},
        camara_error_tipico={k: round(float(err.get(k, 0.0)), 3) for k in c},
        ajuste=dict(rms_marcas_px=round(float(np.sqrt((r ** 2).mean())), 2), ruido_estimado_px=round(sigma, 2),
                    tinta=tinta_, metodo="solo marcas; la tinta se mide al final pero no se usa para ajustar",
                    residuos_por_marca={k: round(float(np.sqrt(np.mean(np.square(v)))), 2) for k, v in por_marca.items()}),
    )
    if "asa_mira" in err:
        info["medidas"]["phi"].update(estado="convención", que_es="asa: hacia dónde apunta alrededor del eje "
                                      "(solo tiene sentido junto con la cámara; lo que se mide es asa_mira)")
        e_m = float(err["asa_mira"])
        info["medidas"]["asa_mira"] = dict(
            valor=info["lectura_facil"]["asa_respecto_a_camara_grados"], error_tipico=round(e_m, 2), unidad="°",
            estado="medido" if e_m <= 8.0 else "poco determinado",
            que_es="asa: ángulo entre hacia dónde apunta y la cámara (0 = apunta a la cámara, 90 = de perfil)")
        e_s = float(err["asa_sale"])
        v_s = info["lectura_facil"]["asa_sale_mm"]
        info["medidas"]["asa_sale"] = dict(
            valor=v_s, error_tipico=round(e_s, 2), unidad="mm",
            estado="medido" if e_s <= max(1.5, 0.12 * abs(v_s)) else "poco determinado",
            que_es="asa: cuánto sale del cuerpo en su parte más salida (con el grueso del tubo)")
        for clave, que in (("asa_brazo_arriba", "asa: ángulo del brazo de arriba al salir del cuerpo (+ sube, - baja)"),
                           ("asa_brazo_abajo", "asa: ángulo del brazo de abajo al salir del cuerpo (+ sube, - baja)")):
            if clave in err:
                e_b = float(err[clave])
                info["medidas"][clave] = dict(valor=info["lectura_facil"][clave + "_grados"], error_tipico=round(e_b, 1),
                                              unidad="°", estado="medido" if e_b <= 12 else "poco determinado", que_es=que)
        if "c1" in info["medidas"]:
            seguro = all(info["medidas"].get(k, {}).get("estado") == "medido" for k in ("asa_brazo_arriba", "asa_brazo_abajo"))
            for k in ("c1", "d1", "c2", "d2"):
                info["medidas"][k]["nota"] = ("los puntos de control se compensan entre sí; lo que se juzga es la forma "
                                              "(ángulos de los brazos y cuánto sale)")
            info["lectura_facil"]["asa_forma_segura"] = seguro
    (pub / "modelo.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    torch.save({"p": p, "c": c, "diseno": diseno}, priv / "modelo.pt")
    (priv / "registro.json").write_text(json.dumps(registro, ensure_ascii=False, indent=1), encoding="utf-8")
    print("listo", info["ajuste"]["rms_marcas_px"], flush=True)


# ---------------------------------------------------------------------------
# Perfil del asa: qué ángulos (y qué tan larga) siguen encajando igual de bien
# ---------------------------------------------------------------------------
def perfil_asa(ident, paso=10, alcance=50):
    """Barre el ángulo del asa respecto a la cámara; en cada uno reajusta todo lo demás.

    El error "linealizado" no sirve para el asa: girarla hacia la cámara y alargarla a la vez casi no cambia
    la imagen, y la cuenta lineal exagera. Aquí se mide de verdad: se acepta cada ángulo cuyo encaje no
    empeora más de 1 en chi cuadrada (suma de residuos² / ruido²) [CÁLCULO: perfil de verosimilitud].
    """
    priv = PRIVADO / ident
    pub = PUBLICO / ident
    anot = json.loads((priv / "anotaciones.json").read_text(encoding="utf-8"))
    info = json.loads((pub / "modelo.json").read_text(encoding="utf-8"))
    d = torch.load(priv / "modelo.pt")
    p0, c0, diseno = d["p"], d["c"], d["diseno"]
    imagen = Image.open(RAIZ / anot["imagen"])
    centro_px = (imagen.width / 2, imagen.height / 2)
    sigma = info["ajuste"]["ruido_estimado_px"]
    RESOLUCION.update(ny=100, nt=120)  # más rápido; todos los ángulos (y el mejor) se miden igual
    lado = 1.0 if p0["phi"] - 90.0 >= 0 else -1.0
    mira0 = info["lectura_facil"]["asa_respecto_a_camara_grados"]
    angulos = sorted({min(max(round(mira0 + k * paso), 2), 178) for k in range(-alcance // paso, alcance // paso + 1)} | {round(mira0)})
    filas = []
    for ang in angulos:
        phi = 90.0 + lado * ang
        dis = dict(diseno)
        dis["limites"] = dict(dis.get("limites", {}), phi=[phi - 0.5, phi + 0.5])
        m = Taza(dis, dict(p0, phi=phi), c0)
        ajustar(m, anot, centro_px, pasos=200, lr=0.01, iter_lbfgs=150)
        with torch.no_grad():
            P = m.p()
            r, w, _ = residuos(P, m.c(), m.H, anot, centro_px)
            S = float((w * r ** 2).sum())
            sale = float(asa_sale(P, m.H))
            # el asa pegada al cuerpo (±2 mm) también cuenta en la chi cuadrada
            pegado = float(sum(((P["ax"] - perfil(P, m.H, y_u)) / 2.0) ** 2
                               for y_u in (P["ay"] + P["arv"], P["ay"] - P["arv"])))
        chi2 = S / sigma ** 2 + pegado
        filas.append(dict(angulo=ang, suma_cuadrados=round(S, 2), pegado_chi2=round(pegado, 2), chi2=round(chi2, 2),
                          asa_sale_mm=round(sale, 1)))
        print("perfil", ang, round(S, 2), round(pegado, 2), round(sale, 1), flush=True)
    info["perfil_asa"] = dict(filas=filas, ruido_px=sigma, paso=paso, muestras_cuerpo="100 x 120")
    rango_ang, rango_sale = aplicar_perfil(info)
    (pub / "modelo.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    print("perfil listo", rango_ang, rango_sale, flush=True)


UMBRAL_PERFIL = 4.0  # Δχ²: unas 2 desviaciones. No 1: cada reajuste deja ruido de 1 a 3 (el barrido de Kiki no es parejo)


def aplicar_perfil(info, umbral=UMBRAL_PERFIL):
    """Del barrido guardado (info["perfil_asa"]["filas"]) saca el rango del ángulo del asa y de cuánto sale.

    Se aceptan los ángulos con Δχ² <= umbral. En cada orilla se interpola hasta el ángulo vecino rechazado
    en raíz de Δχ² (que crece en línea recta si la chi cuadrada es una parábola) [CÁLCULO]. Sin eso, un
    barrido de 10° en 10° con un solo ángulo aceptado daba un rango de ancho cero.
    """
    filas = sorted(info["perfil_asa"]["filas"], key=lambda f: f["angulo"])
    c_min = min(fl["chi2"] for fl in filas)
    for fl in filas:
        fl["delta_chi2"] = round(fl["chi2"] - c_min, 2)
    i_ok = [i for i, fl in enumerate(filas) if fl["delta_chi2"] <= umbral]
    s_u = math.sqrt(umbral)

    def orilla(i_dentro, i_fuera):
        a, b = filas[i_dentro], filas[i_fuera]
        sa, sb = math.sqrt(a["delta_chi2"]), math.sqrt(b["delta_chi2"])
        t = (s_u - sa) / (sb - sa) if sb > sa else 0.0
        return (a["angulo"] + t * (b["angulo"] - a["angulo"]),
                a["asa_sale_mm"] + t * (b["asa_sale_mm"] - a["asa_sale_mm"]))

    lo, hi = min(i_ok), max(i_ok)
    ang = [filas[lo]["angulo"], filas[hi]["angulo"]]
    sales = [filas[i]["asa_sale_mm"] for i in i_ok]
    toca = False
    if lo > 0:
        a_, s_ = orilla(lo, lo - 1)
        ang[0] = a_
        sales.append(s_)
    else:
        toca = filas[lo]["angulo"] > 2
    if hi < len(filas) - 1:
        a_, s_ = orilla(hi, hi + 1)
        ang[1] = a_
        sales.append(s_)
    else:
        toca = toca or filas[hi]["angulo"] < 178
    rango_ang = [round(ang[0], 1), round(ang[1], 1)]
    rango_sale = [round(min(sales), 1), round(max(sales), 1)]
    med = info["medidas"]
    paso = info["perfil_asa"].get("paso", 10)
    for clave, rango, tol in (("asa_mira", rango_ang, 8.0), ("asa_sale", rango_sale, None)):
        e = (rango[1] - rango[0]) / 2
        tol_ = tol if tol is not None else max(1.5, 0.12 * med[clave]["valor"])
        med[clave].pop("rango_1sigma", None)
        med[clave].update(error_tipico=round(e, 2), rango_perfil=rango,
                          metodo_error="perfil: se reajusta en cada ángulo (paso de %d°), Δχ² <= %g" % (paso, umbral),
                          estado="medido" if e <= tol_ and not toca else "poco determinado")
    info["perfil_asa"].update(filas=filas, aceptado="delta_chi2 <= %g, con las orillas interpoladas" % umbral,
                              nota="se barrió el ángulo del asa respecto a la cámara; en cada uno se reajustó todo lo demás"
                              + (" · el rango llega a la orilla del barrido: puede ser más ancho" if toca else ""))
    return rango_ang, rango_sale


# ---------------------------------------------------------------------------
# Salidas: lámina privada, comparación con nuestro catálogo, 8 vistas y vuelta
# ---------------------------------------------------------------------------
NOMBRES = {
    "G0267": ("Taza de Kiki", "Kiki · imagen 017"),
    "G0339A": ("Taza de Arrietty (atrás)", "Arrietty · imagen 039"),
    "G0339B": ("Taza de Arrietty (adelante)", "Arrietty · imagen 039"),
}


def taza_catalogo(carpeta):
    g = json.loads((CATALOGO / carpeta / "guion.json").read_text(encoding="utf-8"))
    q = g["parametros"]
    a = q.get("asa")
    p = dict(Rt=q["radio_exterior"], Rb=q.get("radio_base_exterior") or q["radio_exterior"], rf=0.6,
             e=q["radio_exterior"] - q["radio_interior"])
    if a:
        p.update(ax=a["centro_x"], ay=a["centro_y"], arh=a["radio_horizontal"], arv=a["radio_vertical"],
                 at=a["radio_tubo"], an=2.0, phi=0.0)
    return p, float(q["alto"])


def vista(p, H, giro, altura, tam=(420, 420), alto_cuadro_mm=None, color=(35, 35, 35), grueso=2, focal=1400):
    """Cámara en órbita; la distancia se escoge para que quepa una taza de 'alto_cuadro_mm'."""
    alto_cuadro_mm = alto_cuadro_mm or 2.2 * H
    distancia = focal * alto_cuadro_mm / tam[1]
    cam = R.camara_orbita(giro, altura, distancia, (0.0, H * 0.45, 0.0), focal)
    return dibujar(p, H, cam, tam, grueso=grueso, color=color)


def salidas(ident):
    import salidas_reconstruccion as S
    priv = PRIVADO / ident
    pub = PUBLICO / ident
    info = json.loads((pub / "modelo.json").read_text(encoding="utf-8"))
    anot = json.loads((priv / "anotaciones.json").read_text(encoding="utf-8"))
    d = torch.load(priv / "modelo.pt")
    p, c, diseno = d["p"], d["c"], d["diseno"]
    H = float(diseno.get("alto_mm", ALTO_MM))
    nombre, sub = NOMBRES.get(ident, (ident, ""))
    imagen = Image.open(RAIZ / anot["imagen"]).convert("RGB")
    centro_img = (imagen.width / 2, imagen.height / 2)
    x0, y0, x1, y1 = S.referencia(ident)["rectangulo"]
    mg = 0.12 * max(x1 - x0, y1 - y0)
    region = tuple(int(v) for v in (max(x0 - mg, 0), max(y0 - mg, 0), min(x1 + mg, imagen.width),
                                    min(y1 + mg, imagen.height)))
    x0, y0, x1, y1 = region
    k = max(1, round(700 / (y1 - y0)))
    tam = ((x1 - x0) * k, (y1 - y0) * k)
    recorte = imagen.crop(region).resize(tam, Image.LANCZOS)
    gris = recorte.convert("L").convert("RGB")
    gris = Image.blend(gris, Image.new("RGB", tam, (255, 255, 255)), 0.35)
    cam = cam_np(c)
    encima = dibujar(p, H, cam, tam, centro_px=centro_img, escala=k, origen=(x0, y0), color=(0, 170, 200),
                     grueso=3, lienzo=gris)
    propio = dibujar(p, H, cam, tam, centro_px=centro_img, escala=k, origen=(x0, y0), grueso=3)
    giro_img = -math.degrees(math.atan2(c["cx"], c["cz"]))
    alt_img = math.degrees(math.atan2(c["cy"] - H / 2, math.hypot(c["cx"], c["cz"])))
    otro = vista(p, H, giro_img + 180, alt_img, tam=tam, grueso=3)
    paneles = []
    for im, t, s_ in ((recorte, "Dibujo de Ghibli", sub), (encima, "Nuestro modelo encima", "orillas visibles en azul"),
                      (propio, "El modelo solo", "misma cámara, dibujado por nosotros"),
                      (otro, "El lado que no se ve", "del otro lado; sale por simetría")):
        cab = Image.new("RGB", (im.width, 74), (255, 255, 255))
        S.titulo(cab, t, s_)
        paneles.append(S.marco(S.apilar([cab, im])))
    hoja = S.pegar(paneles)
    pie = Image.new("RGB", (hoja.width, 120), (246, 245, 242))
    dd = ImageDraw.Draw(pie)
    aj = info["ajuste"]
    t = aj["tinta"]
    dd.text((16, 8), f"{ident} · {nombre} · {info['obra']} · reconstrucción v1", fill=(20, 20, 20), font=S.letra(24, True))
    dd.text((16, 44), (f"Marcas: error medio {aj['rms_marcas_px']} px · Orillas del modelo a ≤2 px de la tinta: "
                       f"{100 * (t['cerca_2px'] or 0):.0f} % (mediana {t['mediana_px'] or 0:.1f} px) · Tinta explicada: "
                       f"{100 * (t['tinta_explicada'] or 0):.0f} %"), fill=(60, 60, 60), font=S.letra(18))
    dd.text((16, 74), info["escala"].replace("[SUPUESTO] ", "Escala supuesta: ") + ". Estudio privado; no se publica. "
            + info["fuente"], fill=(110, 110, 110), font=S.letra(16))
    S.apilar([hoja, pie]).save(priv / "lamina.png")
    print("lámina privada", flush=True)

    # comparación con nuestras tazas, a la misma escala (cuadro de 260 mm de alto)
    nuestras = {"Nuestra taza": taza_catalogo("taza"), "Nuestro jarro": taza_catalogo("taza_jarro")}
    filas = []
    giro_ref = giro_img if math.cos(math.radians(giro_img)) > -2 else 0
    for nom, (pp, hh), color in [(f"{nombre} (reconstruida)", (p, H), (25, 95, 150))] + \
            [(n_, v_, (40, 40, 40)) for n_, v_ in nuestras.items()]:
        celdas = []
        phi_v = pp.get("phi", 0.0)
        # cámara de órbita en giro g = cámara en el azimut g + 90 (convención de phi): perfil con el asa a la
        # derecha es g = phi; asa apuntando a la cámara es g = phi - 90
        for gi, alt, tt in ((giro_ref if color != (40, 40, 40) else phi_v - 30, round(alt_img) if color != (40, 40, 40) else 12,
                             "Como en Ghibli" if color != (40, 40, 40) else "Tres cuartos"),
                            (phi_v, 4, "Asa de perfil"), (phi_v - 90, 35, "Asa de frente, desde arriba")):
            im = vista(pp, hh, gi, alt, tam=(380, 380), alto_cuadro_mm=230, color=color)
            cab = Image.new("RGB", (380, 40), (255, 255, 255))
            ImageDraw.Draw(cab).text((12, 8), tt, fill=(90, 90, 90), font=S.letra(18))
            celdas.append(S.marco(S.apilar([cab, im])))
        nm = Image.new("RGB", (230, celdas[0].height), (246, 245, 242))
        d2 = ImageDraw.Draw(nm)
        yy = 20
        for parte in nom.replace(" de ", "\nde ").replace(" (", "\n(").split("\n"):
            d2.text((14, yy), parte, fill=color, font=S.letra(22, True))
            yy += 32
        filas.append(S.pegar([nm] + celdas))
    dibujo = S.apilar(filas)
    lf = dict(info["lectura_facil"])
    if lf.get("asa_forma_segura") is False:
        flojos = [nombre for clave, nombre in (("asa_brazo_arriba", "arriba"), ("asa_brazo_abajo", "abajo"))
                  if info["medidas"].get(clave, {}).get("estado") != "medido"]
        if len(flojos) == 2:
            lf["asa_forma_corta"] = "poco segura (no se ve de perfil)"
        else:
            # "~" delante del ángulo del brazo poco seguro (el texto largo se encimaba en la tabla)
            import re
            lf["asa_forma_corta"] = " · ".join(re.sub(r"(\d+°)", r"~\1", parte) if parte.startswith(flojos[0]) else parte
                                               for parte in lf["asa_forma_corta"].split(" · "))
    med = {"ref": lf}
    for n_, (pp, hh) in nuestras.items():
        med[n_] = lectura_facil(pp, hh)
    renglones = [("Alto", "alto_mm"), ("Diámetro de la boca", "diametro_boca_mm"), ("Diámetro de la base", "diametro_base_mm"),
                 ("Alto / diámetro", "alto_entre_diametro"), ("Redondeo de la base", "redondeo_base_mm"),
                 ("Cuánto sale el asa", "asa_sale_mm"), ("Alto del asa", "asa_alto_mm"), ("Grueso del asa", "asa_grueso_mm"),
                 ("Forma del asa", "asa_forma_corta"), ("Grueso de la pared / labio", "pared_mm")]
    tabla = Image.new("RGB", (dibujo.width, 70 + 40 * (len(renglones) + 1)), (255, 255, 255))
    d3 = ImageDraw.Draw(tabla)
    d3.text((16, 12), f"Medidas (escala: taza de Ghibli de {H:.0f} mm de alto, supuesto)  ·  entre paréntesis: proporción respecto al alto",
            fill=(20, 20, 20), font=S.letra(20, True))
    cols = [16, 360, 700, 1040]
    yy = 60
    for x, tt in zip(cols, ("", nombre, "Nuestra taza", "Nuestro jarro")):
        d3.text((x, yy), tt, fill=(60, 60, 60), font=S.letra(19, True))
    yy += 40
    for nombre_r, clave in renglones:
        d3.text((cols[0], yy), nombre_r, fill=(30, 30, 30), font=S.letra(19))
        for x, mm in zip(cols[1:], (med["ref"], med["Nuestra taza"], med["Nuestro jarro"])):
            v = mm.get(clave, mm.get("asa_forma") if clave == "asa_forma_corta" else None)
            if v is None:
                txt = "—"
            elif isinstance(v, str):
                txt = v
            elif clave == "alto_entre_diametro":
                txt = f"{v:.2f}"
            elif clave == "redondeo_base_mm" and x != cols[1]:
                txt = "casi recto"
            else:
                txt = f"{v:.0f} mm  ({v / mm['alto_mm']:.2f})"
            d3.text((x, yy), txt, fill=(25, 95, 150) if x == cols[1] else (40, 40, 40), font=S.letra(19))
        yy += 40
    S.apilar([dibujo, tabla]).save(pub / "comparacion.png")
    (pub / "comparacion.json").write_text(json.dumps(dict(referencia=lf, nuestras={k: med[k] for k in nuestras}),
                                                     ensure_ascii=False, indent=1), encoding="utf-8")
    print("comparación", flush=True)

    celdas = []
    phi_v = p.get("phi", 0.0)
    for gi, alt in ((round(giro_img), round(alt_img)), (phi_v, 5), (phi_v - 90, 5), (phi_v + 90, 5),
                    (phi_v - 45, 25), (round(giro_img) + 180, 20), (phi_v, 70), (phi_v - 30, -20)):
        im = vista(p, H, gi, alt, tam=(340, 340), alto_cuadro_mm=2.4 * H)
        cab = Image.new("RGB", (340, 36), (255, 255, 255))
        ImageDraw.Draw(cab).text((10, 6), f"Giro {gi:.0f}° · altura {alt:.0f}°", fill=(90, 90, 90), font=S.letra(17))
        celdas.append(S.marco(S.apilar([cab, im])))
    hoja = S.apilar([S.pegar(celdas[:4]), S.pegar(celdas[4:])])
    cab = Image.new("RGB", (hoja.width, 60), (246, 245, 242))
    S.titulo(cab, f"{nombre} · reconstrucción 3D · 8 vistas (dibujo nuestro, sin píxeles de Ghibli)")
    S.apilar([cab, hoja]).save(pub / "hoja_vistas.png")
    cuadros = []
    for i in range(96):
        gi = giro_img + 3.75 * i
        alt = 15 + 12 * math.sin(math.radians(3.75 * i))
        cuadros.append(vista(p, H, gi, alt, tam=(560, 560), alto_cuadro_mm=2.3 * H))
    R.video(cuadros, pub / "vuelta.mp4", fps=24)
    print("hoja y vuelta", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--salidas", action="store_true")
    ap.add_argument("--perfil", action="store_true", help="barre el ángulo del asa para medir su error de verdad")
    ap.add_argument("--rango", action="store_true", help="recalcula el rango del asa con el barrido ya guardado")
    a = ap.parse_args()
    if a.perfil:
        perfil_asa(a.id)
    elif a.rango:
        f_ = PUBLICO / a.id / "modelo.json"
        info_ = json.loads(f_.read_text(encoding="utf-8"))
        print("rango", *aplicar_perfil(info_))
        f_.write_text(json.dumps(info_, ensure_ascii=False, indent=1), encoding="utf-8")
    elif a.salidas:
        salidas(a.id)
    else:
        principal(a.id)
