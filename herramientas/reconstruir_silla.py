"""Reconstruye en 3D una silla dibujada en una imagen de referencia (CPU).

A diferencia del medidor v1, que solo movía la cámara sobre NUESTRA silla, aquí
cada medida de la silla (alto del asiento, grosor y apertura de las patas,
inclinación del respaldo, cruz, travesaños...) se mueve hasta que el modelo
coincide con el dibujo. El resultado es el modelo 3D de la silla DIBUJADA.

Datos que usa:
  1. Esquinas y aristas marcadas a mano sobre la imagen (anotaciones.json).
  2. Las líneas de tinta de la imagen, para afinar (distancia a la línea más
     cercana, con las aristas ocultas quitadas por profundidad).

Escala: una sola imagen no da tamaños absolutos. Se SUPONE el asiento a 450 mm
del piso [SUPUESTO]; todas las demás medidas salen en proporción.

Uso (desde la raíz del estudio):
  python -I -B herramientas/reconstruir_silla.py G0256
"""

import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import torch

torch.set_default_dtype(torch.float64)
sys.dont_write_bytecode = True

RAIZ = Path(__file__).resolve().parent.parent
REFS = RAIZ / "investigacion" / "17_referencias_anime"
PRIVADO = REFS / "estudios" / "reconstruccion"
PUBLICO = RAIZ / "proyectos" / "02_trazo_natural" / "estudio_referencias" / "reconstruccion_v1"
ALTO_ASIENTO_MM = 450.0  # [SUPUESTO] fija la escala

# ---------------------------------------------------------------------------
# Parámetros de la silla: valor inicial y límites (mm, salvo fracciones).
# Todos los que no son "fijo" se ajustan.
# ---------------------------------------------------------------------------
PARAMS = {
    # nombre: (inicial, minimo, maximo, descripcion)
    "W": (380, 250, 600, "ancho exterior entre patas traseras, bajo el asiento"),
    "Wf": (380, 250, 600, "ancho exterior entre patas delanteras, bajo el asiento"),
    "D": (450, 250, 700, "fondo exterior entre patas, bajo el asiento"),
    "ts": (35, 10, 90, "grueso del asiento"),
    "s_ox": (10, -15, 60, "vuelo del asiento a los lados"),
    "s_ob": (0, -60, 60, "vuelo del asiento atrás (hacia el respaldo)"),
    "s_of": (10, -20, 60, "vuelo del asiento al frente"),
    "ha": (30, 2, 90, "alto del faldón bajo el asiento"),
    "ia": (5, 0, 30, "remetido del faldón respecto a la cara de la pata"),
    "lb_x": (35, 12, 80, "pata trasera: ancho (x) arriba"),
    "lb_z": (35, 12, 80, "pata trasera: fondo (z) arriba"),
    "lb_k": (0.7, 0.35, 1.15, "pata trasera: adelgazamiento abajo (abajo/arriba)"),
    "lb_dx": (10, -40, 80, "pata trasera: abre hacia afuera en el piso"),
    "lb_dz": (30, -40, 160, "pata trasera: abre hacia atrás en el piso"),
    "lf_x": (35, 12, 80, "pata delantera: ancho (x) arriba"),
    "lf_z": (35, 12, 80, "pata delantera: fondo (z) arriba"),
    "lf_k": (0.7, 0.35, 1.15, "pata delantera: adelgazamiento abajo"),
    "lf_dx": (0, -40, 80, "pata delantera: abre hacia afuera en el piso"),
    "lf_dz": (0, -40, 160, "pata delantera: abre hacia el frente en el piso"),
    "p_k": (1.0, 0.5, 1.4, "poste del respaldo: grosor arriba / abajo"),
    "p_dz": (50, -60, 250, "poste del respaldo: inclinación hacia atrás (arriba)"),
    "Ht": (950, 650, 1250, "alto total (borde de arriba del panel)"),
    "hp": (160, 40, 320, "alto del panel del respaldo"),
    "Wp": (390, 220, 650, "ancho del panel del respaldo"),
    "tp": (40, 8, 140, "grueso del panel del respaldo"),
    "zp": (0, -80, 80, "panel adelante(-)/atrás(+) respecto al poste"),
    "yr": (600, 470, 850, "altura del centro del riel bajo la cruz"),
    "hr": (30, 8, 90, "alto del riel bajo la cruz"),
    "tr": (25, 8, 70, "grueso del riel bajo la cruz"),
    "wx": (25, 8, 70, "ancho de las barras de la cruz"),
    "tx": (18, 5, 60, "grueso de las barras de la cruz"),
    "zx": (3, 0, 40, "la cruz va remetida respecto a la cara de atrás de los postes"),
    "yst": (150, 30, 380, "altura de los largueros laterales (centro)"),
    "hst": (25, 8, 70, "alto de los largueros laterales"),
    "wst": (20, 8, 70, "ancho de los largueros laterales"),
    "fh": (0.35, 0.05, 0.95, "travesaño central: fracción del fondo desde atrás"),
    "dyh": (0, -100, 100, "travesaño central: altura respecto a los largueros"),
    "hh": (25, 8, 70, "travesaño central: alto"),
    "wh": (20, 8, 70, "travesaño central: ancho"),
    "wl": (40, 8, 140, "tablillas del respaldo: ancho"),
    "tl": (15, 5, 60, "tablillas del respaldo: grueso"),
    "sl": (0.4, 0.05, 0.95, "tablillas: separación entre centros / hueco entre postes"),
    "ysa": (150, 30, 380, "larguero de atrás: altura del centro"),
    "hsa": (25, 8, 70, "larguero de atrás: alto"),
    "wsa": (20, 8, 70, "larguero de atrás: ancho"),
    "ysf": (150, 30, 380, "larguero del frente: altura del centro"),
    "hsf": (25, 8, 70, "larguero del frente: alto"),
    "wsf": (20, 8, 70, "larguero del frente: ancho"),
}

# Qué medidas usa cada parte opcional de la silla
COMPONENTES = {
    "panel": ["hp", "Wp", "tp", "zp"],
    "riel": ["yr", "hr", "tr"],
    "cruz": ["wx", "tx", "zx"],
    "listones": ["wl", "tl", "sl"],
    "lados": ["yst", "hst", "wst"],
    "h": ["fh", "dyh", "hh", "wh"],
    "atras": ["ysa", "hsa", "wsa"],
    "frente": ["ysf", "hsf", "wsf"],
}
BASE = ["W", "Wf", "D", "ts", "s_ox", "s_ob", "s_of", "ha", "ia", "lb_x", "lb_z", "lb_k", "lb_dx", "lb_dz",
        "lf_x", "lf_z", "lf_k", "lf_dx", "lf_dz", "p_k", "p_dz", "Ht"]
DISENO_KIKI = dict(panel=True, riel=True, cruz=True, listones=0, largueros=["lados", "h"])


def nombres_de(diseno):
    n = list(BASE)
    if not diseno.get("respaldo", True):  # mesa o banco: sin postes ni respaldo
        n = [x for x in n if x not in ("p_k", "p_dz", "Ht")]
    for clave in ("panel", "riel", "cruz"):
        if diseno.get(clave):
            n += COMPONENTES[clave]
    if diseno.get("listones", 0):
        n += COMPONENTES["listones"] if diseno["listones"] > 1 else ["wl", "tl"]
    for l in diseno.get("largueros", []):
        n += COMPONENTES[l]
    return n

CAMARA = {
    # posición de la cámara (mm), giro, cabeceo, alabeo (grados), log10 de la focal (px)
    "cx": (1300, -15000, 15000), "cy": (900, -500, 6000), "cz": (2800, -15000, 15000),
    "yaw": (-4, -400, 400), "pitch": (7, -45, 70), "roll": (0, -15, 15), "logf": (3.2, 2.5, 4.6),
}


def a_crudo(v, lo, hi):
    p = min(max((v - lo) / (hi - lo), 1e-4), 1 - 1e-4)
    return math.log(p / (1 - p))


class Modelo:
    def __init__(self, iniciales=None, camara=None, diseno=None):
        iniciales = iniciales or {}
        camara = camara or {}
        self.diseno = dict(diseno or DISENO_KIKI)
        self.nombres = nombres_de(self.diseno)
        lim = self.diseno.get("limites", {})
        ini = dict(self.diseno.get("iniciales", {}))
        ini.update(iniciales)
        self.rango = {n: tuple(lim.get(n, PARAMS[n][1:3])) for n in self.nombres}
        self.lo = torch.tensor([self.rango[n][0] for n in self.nombres], dtype=torch.float64)
        self.hi = torch.tensor([self.rango[n][1] for n in self.nombres], dtype=torch.float64)
        self.crudo = torch.tensor([a_crudo(ini.get(n, PARAMS[n][0]), *self.rango[n])
                                   for n in self.nombres], requires_grad=True)
        self.cnombres = list(CAMARA)
        self.clo = torch.tensor([CAMARA[n][1] for n in self.cnombres], dtype=torch.float64)
        self.chi = torch.tensor([CAMARA[n][2] for n in self.cnombres], dtype=torch.float64)
        self.ccrudo = torch.tensor([a_crudo(camara.get(n, CAMARA[n][0]), CAMARA[n][1], CAMARA[n][2])
                                    for n in self.cnombres], requires_grad=True)

    def p(self):
        v = self.lo + (self.hi - self.lo) * torch.sigmoid(self.crudo)
        return dict(zip(self.nombres, v))

    def c(self):
        v = self.clo + (self.chi - self.clo) * torch.sigmoid(self.ccrudo)
        return dict(zip(self.cnombres, v))

    def valores(self):
        with torch.no_grad():
            return {k: float(v) for k, v in self.p().items()}, {k: float(v) for k, v in self.c().items()}

    def cargar(self, valores, camara):
        with torch.no_grad():
            for i, n in enumerate(self.nombres):
                self.crudo[i] = a_crudo(valores.get(n, PARAMS[n][0]), *self.rango[n])
            for i, n in enumerate(self.cnombres):
                self.ccrudo[i] = a_crudo(camara[n], CAMARA[n][1], CAMARA[n][2])


# ---------------------------------------------------------------------------
# Geometría. Cada pieza es un hexaedro de 8 vértices; el vértice (sx, sy, sz)
# está en la posición idx = 4*(sx>0) + 2*(sy>0) + (sz>0).
# x: derecha de la imagen; y: arriba; z: +atrás (hacia la cámara, el respaldo).
# ---------------------------------------------------------------------------
SIGNOS = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


def idx(sx, sy, sz):
    return 4 * (sx > 0) + 2 * (sy > 0) + (sz > 0)


def esquina(texto):
    s = [1 if texto[i] == "+" else -1 for i in (0, 2, 4)]
    return idx(*s)


def T(*xs):
    return torch.stack([x if torch.is_tensor(x) else torch.tensor(float(x)) for x in xs])


def vertical(base, tope, tam_base, tam_tope):
    """Pieza vertical (pata o poste): centros abajo/arriba y secciones (x, z)."""
    vs = []
    for sx, sy, sz in SIGNOS:
        c, t = (tope, tam_tope) if sy > 0 else (base, tam_base)
        vs.append(c + T(sx * t[0] / 2, 0, sz * t[1] / 2))
    return torch.stack(vs)


def caja(x0, x1, y0, y1, z0, z1):
    vs = []
    for sx, sy, sz in SIGNOS:
        vs.append(T(x1 if sx > 0 else x0, y1 if sy > 0 else y0, z1 if sz > 0 else z0))
    return torch.stack(vs)


def barra(a, b, eje_largo, ancho, alto, eje_alto):
    """Barra de a a b. eje_largo: 0 (x) o 2 (z) dice qué signo lleva cada punta.
    eje_alto: vector que da la dirección del 'alto' de la sección."""
    u = (b - a) / torch.linalg.norm(b - a)
    e1 = eje_alto - torch.dot(eje_alto, u) * u
    e1 = e1 / torch.linalg.norm(e1)
    e2 = torch.linalg.cross(u, e1)
    # e2 debe apuntar a +x o +z según corresponda, para que los signos sean del mundo.
    otro = 2 if eje_largo == 0 else 0
    if float(e2[otro].detach()) < 0:
        e2 = -e2
    lejos, cerca = (b, a) if float(b[eje_largo].detach()) > float(a[eje_largo].detach()) else (a, b)
    vs = []
    for sx, sy, sz in SIGNOS:
        s_largo = sx if eje_largo == 0 else sz
        s_ancho = sz if eje_largo == 0 else sx
        punta = lejos if s_largo > 0 else cerca
        vs.append(punta + e1 * (sy * alto / 2) + e2 * (s_ancho * ancho / 2))
    return torch.stack(vs)


def en_linea(p0, p1, y):
    """Punto de la recta p0-p1 a la altura y."""
    t = (y - p0[1]) / (p1[1] - p0[1])
    return p0 + (p1 - p0) * t


def construir(p, diseno=None):
    diseno = diseno or DISENO_KIKI
    Hs = torch.tensor(float(diseno.get("alto_mm", ALTO_ASIENTO_MM)))
    yb = Hs - p["ts"]  # cara de abajo del asiento (o del tablero)
    piezas = {}
    centros = {}
    respaldo = diseno.get("respaldo", True)
    hay_panel = diseno.get("panel", False)
    if respaldo:
        y_tope_poste = p["Ht"] - p["hp"] if hay_panel and not diseno.get("postes_hasta_arriba") else p["Ht"]
    for lado, sx in (("i", -1), ("d", 1)):
        # pata trasera (lado del respaldo, +z)
        xt = sx * (p["W"] / 2 - p["lb_x"] / 2)
        zt = p["D"] / 2 - p["lb_z"] / 2
        tope = T(xt, yb, zt)
        base = T(xt + sx * p["lb_dx"], 0.0, zt + p["lb_dz"])
        piezas[f"pata_t{lado}"] = vertical(base, tope, (p["lb_x"] * p["lb_k"], p["lb_z"] * p["lb_k"]),
                                           (p["lb_x"], p["lb_z"]))
        centros[f"pata_t{lado}"] = (base, tope)
        # poste del respaldo: sigue la pata desde el asiento hacia arriba
        if respaldo:
            pb = T(xt, Hs, zt)
            pt = T(xt, y_tope_poste, zt + p["p_dz"] * (y_tope_poste - Hs) / (p["Ht"] - Hs))
            piezas[f"poste_{lado}"] = vertical(pb, pt, (p["lb_x"], p["lb_z"]),
                                               (p["lb_x"] * p["p_k"], p["lb_z"] * p["p_k"]))
            centros[f"poste_{lado}"] = (pb, pt)
        # pata delantera (-z)
        xf = sx * (p["Wf"] / 2 - p["lf_x"] / 2)
        zf = -p["D"] / 2 + p["lf_z"] / 2
        tope = T(xf, yb, zf)
        base = T(xf + sx * p["lf_dx"], 0.0, zf - p["lf_dz"])
        piezas[f"pata_f{lado}"] = vertical(base, tope, (p["lf_x"] * p["lf_k"], p["lf_z"] * p["lf_k"]),
                                           (p["lf_x"], p["lf_z"]))
        centros[f"pata_f{lado}"] = (base, tope)

    ancho = torch.maximum(p["W"], p["Wf"]) / 2 + p["s_ox"]
    piezas["asiento"] = caja(-ancho, ancho, yb, Hs, -p["D"] / 2 - p["s_of"], p["D"] / 2 + p["s_ob"])
    # faldones bajo el asiento (20 mm de grueso, fijo)
    g = 20.0
    ya = yb - p["ha"]
    xi = p["W"] / 2 - p["lb_x"] / 2
    piezas["faldon_t"] = caja(-xi, xi, ya, yb, p["D"] / 2 - p["ia"] - g, p["D"] / 2 - p["ia"])
    xf = p["Wf"] / 2 - p["lf_x"] / 2
    piezas["faldon_f"] = caja(-xf, xf, ya, yb, -p["D"] / 2 + p["ia"], -p["D"] / 2 + p["ia"] + g)
    xm = (p["W"] + p["Wf"]) / 4
    zi = p["D"] / 2 - p["lb_z"] / 2
    for lado, sx in (("i", -1), ("d", 1)):
        x_out = xm - p["ia"]
        x0, x1 = (-x_out, -x_out + g) if sx < 0 else (x_out - g, x_out)
        piezas[f"faldon_{lado}"] = caja(x0, x1, ya, yb, -zi, zi)

    # largueros entre patas
    largueros = diseno.get("largueros", [])
    if "lados" in largueros:
        puntas = {}
        for lado in ("i", "d"):
            a = en_linea(*centros[f"pata_t{lado}"], p["yst"])
            b = en_linea(*centros[f"pata_f{lado}"], p["yst"])
            puntas[lado] = (a, b)
            piezas[f"larguero_{lado}"] = barra(a, b, 2, p["wst"], p["hst"], T(0, 1, 0))
        if "h" in largueros:
            ai, bi = puntas["i"]
            ad, bd = puntas["d"]
            hi_ = ai + (bi - ai) * p["fh"] + T(0, p["dyh"], 0)
            hd_ = ad + (bd - ad) * p["fh"] + T(0, p["dyh"], 0)
            piezas["travesano"] = barra(hi_, hd_, 0, p["wh"], p["hh"], T(0, 1, 0))
    if "atras" in largueros:
        a = en_linea(*centros["pata_ti"], p["ysa"])
        b = en_linea(*centros["pata_td"], p["ysa"])
        piezas["larguero_t"] = barra(a, b, 0, p["wsa"], p["hsa"], T(0, 1, 0))
    if "frente" in largueros:
        a = en_linea(*centros["pata_fi"], p["ysf"])
        b = en_linea(*centros["pata_fd"], p["ysf"])
        piezas["larguero_f"] = barra(a, b, 0, p["wsf"], p["hsf"], T(0, 1, 0))

    especiales = {}
    if not respaldo:
        return piezas, especiales
    # panel (tabla de arriba del respaldo)
    if hay_panel:
        zc = en_linea(*centros["poste_i"], p["Ht"] - p["hp"] / 2)[2] + p["zp"]
        piezas["panel"] = caja(-p["Wp"] / 2, p["Wp"] / 2, p["Ht"] - p["hp"], p["Ht"],
                               zc - p["tp"] / 2, zc + p["tp"] / 2)
    y_arr = p["Ht"] - p["hp"] if hay_panel else p["Ht"]
    # riel bajo el respaldo: cabe en el grueso del poste y queda al ras de su cara de atrás
    if diseno.get("riel"):
        tr = torch.minimum(p["tr"], p["lb_z"])
        ras = T(0, 0, p["lb_z"] / 2 - tr / 2)
        ri = en_linea(*centros["poste_i"], p["yr"]) + ras
        rd = en_linea(*centros["poste_d"], p["yr"]) + ras
        piezas["riel"] = barra(ri, rd, 0, tr, p["hr"], T(0, 1, 0))
        y_ab = p["yr"] + p["hr"] / 2
    else:
        y_ab = Hs

    def interior(lado, y, remetido):
        c = en_linea(*centros[f"poste_{lado}"], y)
        t = (y - Hs) / (y_tope_poste - Hs)
        medio = p["lb_x"] * (1 + (p["p_k"] - 1) * t) / 2
        zb = p["lb_z"] * (1 + (p["p_k"] - 1) * t) / 2
        sx = 1 if lado == "i" else -1
        return c + T(sx * medio, 0, zb - remetido)

    # tablillas verticales entre el riel (o el asiento) y el panel
    n = int(diseno.get("listones", 0))
    if n:
        tl = torch.minimum(p["tl"], p["lb_z"])
        for k in range(n):
            f = 0.5 + (k - (n - 1) / 2) * p["sl"] if n > 1 else 0.5
            abajo_i, abajo_d = interior("i", y_ab, tl / 2), interior("d", y_ab, tl / 2)
            arr_i, arr_d = interior("i", y_arr, tl / 2), interior("d", y_arr, tl / 2)
            b0 = abajo_i + (abajo_d - abajo_i) * f
            t0 = arr_i + (arr_d - arr_i) * f
            piezas[f"tablilla_{k + 1}"] = vertical(b0, t0, (p["wl"], tl), (p["wl"], tl))
    # cruz: dos barras de esquina a esquina del hueco entre postes, panel y riel.
    if diseno.get("cruz"):
        TL, TR = interior("i", y_arr, p["zx"]), interior("d", y_arr, p["zx"])
        BL, BR = interior("i", y_ab, p["zx"]), interior("d", y_ab, p["zx"])
        N = torch.linalg.cross(TR - TL, BL - TL)
        N = N / torch.linalg.norm(N)
        cruz = {}
        for nombre, a, b in (("cruz_a", TL, BR), ("cruz_b", TR, BL)):
            u = (b - a) / torch.linalg.norm(b - a)
            nn = torch.linalg.cross(N, u)
            if float(nn[1].detach()) < 0:
                nn = -nn
            cruz[nombre] = dict(a=a, b=b, n=nn, w=p["wx"], t=p["tx"], N=N)
        especiales.update({"cruz:centro": (TL + TR + BL + BR) / 4, "cruz": cruz, "hueco": (TL, TR, BR, BL)})
    # plano del respaldo (para levantar adornos planos como un calado)
    especiales["plano_respaldo"] = (interior("i", y_arr, 0.0), interior("d", y_arr, 0.0),
                                    interior("i", y_ab, 0.0), interior("d", y_ab, 0.0))
    return piezas, especiales


# ---------------------------------------------------------------------------
# Cámara
# ---------------------------------------------------------------------------
def base_camara(c):
    yaw, pitch, roll = (torch.deg2rad(c[k]) for k in ("yaw", "pitch", "roll"))
    fwd = torch.stack([torch.sin(yaw) * torch.cos(pitch), -torch.sin(pitch), -torch.cos(yaw) * torch.cos(pitch)])
    der = torch.stack([torch.cos(yaw), torch.tensor(0.0), torch.sin(yaw)])
    arr = torch.linalg.cross(der, fwd)
    der2 = der * torch.cos(roll) + arr * torch.sin(roll)
    arr2 = arr * torch.cos(roll) - der * torch.sin(roll)
    C = torch.stack([c["cx"], c["cy"], c["cz"]])
    return C, der2, arr2, fwd, 10 ** c["logf"]


def proyectar(X, cam, centro_px):
    C, der, arr, fwd, f = cam
    d = X - C
    xc, yc, zc = d @ der, d @ arr, d @ fwd
    u = centro_px[0] + f * xc / zc
    v = centro_px[1] - f * yc / zc
    return torch.stack([u, v], -1), zc


# ---------------------------------------------------------------------------
# Pérdidas de anotación
# ---------------------------------------------------------------------------
def punto_modelo(piezas, especiales, pieza, nombre):
    if pieza == "cruz" and nombre == "centro":
        return especiales["cruz:centro"]
    if pieza.startswith("cruz_"):
        c = especiales["cruz"][pieza]
        return c[nombre]
    return piezas[pieza][esquina(nombre)]


def residuos_anotacion(modelo, anot, centro_px):
    p, c = modelo.p(), modelo.c()
    piezas, especiales = construir(p, modelo.diseno)
    cam = base_camara(c)
    res, pesos, etiquetas = [], [], []
    for a in anot["puntos"]:
        X = punto_modelo(piezas, especiales, a["pieza"], a["esquina"])
        uv, _ = proyectar(X[None], cam, centro_px)
        r = uv[0] - torch.tensor(a["xy"], dtype=torch.float64)
        res.append(r)
        pesos.append(a.get("peso", 1.0))
        etiquetas.append(a["id"])
    for a in anot["lineas"]:
        if a["pieza"].startswith("cruz_"):
            c = especiales["cruz"][a["pieza"]]
            s_ = 1 if a["arista"][0] == "+" else -1
            A = c["a"] + c["n"] * (s_ * c["w"] / 2)
            B = c["b"] + c["n"] * (s_ * c["w"] / 2)
        else:
            v = piezas[a["pieza"]]
            A = v[esquina(a["arista"][0])]
            B = v[esquina(a["arista"][1])]
        uv, _ = proyectar(torch.stack([A, B]), cam, centro_px)
        d = uv[1] - uv[0]
        n = torch.stack([-d[1], d[0]]) / torch.linalg.norm(d)
        for q in a["xy"]:
            dist = torch.dot(torch.tensor(q, dtype=torch.float64) - uv[0], n)
            res.append(torch.stack([dist, torch.tensor(0.0)]))
            pesos.append(a.get("peso", 1.0))
            etiquetas.append(a["id"])
    return torch.stack(res), torch.tensor(pesos), etiquetas, piezas, cam


def huber(r, delta=3.0):
    a = r.abs()
    return torch.where(a < delta, 0.5 * a ** 2, delta * (a - 0.5 * delta))


def previa(modelo):
    """Previas suaves: solo pesan donde la imagen no dice nada."""
    p = modelo.p()
    t = 0.0
    # simetría razonable de secciones y medidas parecidas entre patas
    t = t + ((p["lb_x"] - p["lf_x"]) / 30) ** 2 * 0.05 + ((p["lb_z"] - p["lf_z"]) / 30) ** 2 * 0.05
    t = t + ((p["lb_z"] - p["lb_x"]) / 30) ** 2 * 0.05
    t = t + ((p["W"] - p["Wf"]) / 100) ** 2 * 0.05
    t = t + (p["s_of"] / 40) ** 2 * 0.02 + (p.get("zp", 0.0) / 60) ** 2 * 0.02
    t = t + ((p.get("dyh", 0.0)) / 60) ** 2 * 0.02 + (p["lf_dx"] / 60) ** 2 * 0.02
    c = modelo.c()
    t = t + (c["roll"] / 5) ** 2 * 0.1
    # previas con fuente, para lo que la vista no deja medir (vienen en diseno["previas"])
    for q in modelo.diseno.get("previas", []):
        pc = {**p, **c}
        v = pc[q["num"]] / pc[q["den"]] if q.get("den") else pc[q["num"]]
        t = t + ((v - q["media"]) / q["sd"]) ** 2 * q.get("peso", 0.5)
    return t


def camara_inicial(az, el, dist, logf, objetivo_px, centro_px, centro_silla=(0.0, 450.0, 0.0)):
    """Cámara a 'dist' mm de la silla, en el azimut 'az' (0 = detrás, +90 = a la derecha)
    y elevación 'el', girada para que la silla caiga en 'objetivo_px' de la imagen."""
    a, e = math.radians(az), math.radians(el)
    obj = np.array(centro_silla)
    C = obj + dist * np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    d = (obj - C) / np.linalg.norm(obj - C)
    yaw_d = math.degrees(math.atan2(d[0], -d[2]))
    pitch_d = math.degrees(math.asin(-d[1]))
    f = 10 ** logf
    dx = math.degrees(math.atan((objetivo_px[0] - centro_px[0]) / f))
    dy = math.degrees(math.atan((centro_px[1] - objetivo_px[1]) / f))
    return dict(cx=C[0], cy=C[1], cz=C[2], yaw=yaw_d - dx, pitch=pitch_d + dy, roll=0.0, logf=logf)


def ajustar_anotaciones(modelo, anot, centro_px, pasos=1500, lr=0.03, imprimir=False, lbfgs=True):
    opt = torch.optim.Adam([modelo.crudo, modelo.ccrudo], lr=lr)
    for i in range(pasos):
        opt.zero_grad()
        r, w, _, _, _ = residuos_anotacion(modelo, anot, centro_px)
        perd = (w[:, None] * huber(r)).sum() / w.sum() + previa(modelo)
        perd.backward()
        opt.step()
        if imprimir and i % 300 == 0:
            print(i, float(perd))
    if not lbfgs:
        return float(perd), None, None
    lb = torch.optim.LBFGS([modelo.crudo, modelo.ccrudo], lr=0.5, max_iter=300, line_search_fn="strong_wolfe")

    def cierre():
        lb.zero_grad()
        r, w, _, _, _ = residuos_anotacion(modelo, anot, centro_px)
        perd = (w[:, None] * huber(r)).sum() / w.sum() + previa(modelo)
        perd.backward()
        return perd
    lb.step(cierre)
    r, w, et, _, _ = residuos_anotacion(modelo, anot, centro_px)
    return float(cierre()), r.detach().numpy(), et


# ---------------------------------------------------------------------------
# Visibilidad por profundidad (z-buffer) y aristas visibles
# ---------------------------------------------------------------------------
CARAS = []
for eje in range(3):
    for s in (-1, 1):
        vs = [v for v in SIGNOS if v[eje] == s]
        otros = [k for k in range(3) if k != eje]
        orden = sorted(vs, key=lambda v: math.atan2(v[otros[1]], v[otros[0]]))
        CARAS.append([idx(*v) for v in orden])
ARISTAS = []
for i, a in enumerate(SIGNOS):
    for j, b in enumerate(SIGNOS):
        if i < j and sum(x != y for x, y in zip(a, b)) == 1:
            ARISTAS.append((idx(*a), idx(*b)))


def rasterizar(tris_uv, tris_z, alto, ancho, escala, origen):
    """z-buffer simple. tris_uv en px de la imagen; se dibuja a 'escala' desde 'origen'."""
    zbuf = np.full((alto, ancho), np.inf)
    ident = np.full((alto, ancho), -1, int)
    for k, (uv, z) in enumerate(zip(tris_uv, tris_z)):
        P = (uv - origen) * escala
        x0, y0 = np.floor(P.min(0)).astype(int)
        x1, y1 = np.ceil(P.max(0)).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, ancho - 1), min(y1, alto - 1)
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        (ax, ay), (bx, by), (cx, cy) = P
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            continue
        l1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        l2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        l3 = 1 - l1 - l2
        dentro = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        # profundidad interpolada en 1/z (perspectiva correcta)
        iz = l1 / z[0] + l2 / z[1] + l3 / z[2]
        zz = 1 / iz
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        mejor = dentro & (zz < sub)
        sub[mejor] = zz[mejor]
        ident[y0:y1 + 1, x0:x1 + 1][mejor] = k
    return zbuf, ident


def triangulos(geom):
    tris, de = [], []
    for nombre, (V, caras, _) in geom.items():
        for cara in caras:
            for k in range(1, len(cara) - 1):
                tris.append((V[cara[0]], V[cara[k]], V[cara[k + 1]]))
                de.append(nombre)
    return tris, de


def recortar(poligono, n, c):
    """Sutherland-Hodgman: deja la parte con dot(P, n) <= c."""
    sale = []
    for i in range(len(poligono)):
        P, Q = poligono[i], poligono[(i + 1) % len(poligono)]
        dp, dq = P @ n - c, Q @ n - c
        if dp <= 0:
            sale.append(P)
        if (dp <= 0) != (dq <= 0):
            sale.append(P + (Q - P) * (dp / (dp - dq)))
    return sale


def prisma(poligono, grueso_vec):
    k = len(poligono)
    V = np.array(list(poligono) + [q + grueso_vec for q in poligono])
    caras = [list(range(k)), list(range(k, 2 * k))[::-1]]
    caras += [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)]
    aristas = [(i, (i + 1) % k) for i in range(k)] + [(k + i, k + (i + 1) % k) for i in range(k)]
    aristas += [(i, k + i) for i in range(k)]
    return V, caras, aristas


def geometria(piezas, especiales):
    """Piezas listas para dibujar: nombre -> (vértices, caras, aristas), en numpy."""
    g = {}
    for nombre, v in piezas.items():
        V = v.detach().numpy().copy() if torch.is_tensor(v) else np.asarray(v)
        g[nombre] = (V, CARAS, ARISTAS)
    if "hueco" in especiales:
        TL, TR, BR, BL = (x.detach().numpy() if torch.is_tensor(x) else x for x in especiales["hueco"])
        e1 = (TR - TL) / np.linalg.norm(TR - TL)
        N = np.cross(TR - TL, BL - TL)
        N /= np.linalg.norm(N)
        e2 = np.cross(N, e1)
        a2 = lambda P: np.array([(P - TL) @ e1, (P - TL) @ e2])
        a3 = lambda q: TL + q[0] * e1 + q[1] * e2
        hueco = [a2(P) for P in (TL, TR, BR, BL)]
        for k, nombre in enumerate(("cruz_a", "cruz_b")):
            c = especiales["cruz"][nombre]
            A, B = (x.detach().numpy() for x in (c["a"], c["b"]))
            w, t = float(c["w"]), float(c["t"])
            u = a2(B) - a2(A)
            u /= np.linalg.norm(u)
            n = np.array([-u[1], u[0]])
            c0 = a2(A) @ n
            pol = recortar(recortar(hueco, n, c0 + w / 2), -n, -(c0 - w / 2))
            # la barra B pasa por encima en el cruce (así está dibujada)
            delante = -0.5 * N if nombre == "cruz_b" else 0 * N
            g[nombre] = prisma([a3(q) + delante for q in pol], N * t)
    return g


def aristas_visibles(geom, proyectar_np, alto, ancho, escala, origen, paso_px=1.0, tol_mm=2.5):
    """Devuelve muestras de todas las aristas: (pieza, a, b, t, uv, visible)."""
    tris, _ = triangulos(geom)
    tris = np.array(tris)
    uv, z = proyectar_np(tris.reshape(-1, 3))
    uv, z = uv.reshape(-1, 3, 2), z.reshape(-1, 3)
    zbuf, _ = rasterizar(uv, z, alto, ancho, escala, origen)
    muestras = []
    for nombre, (V, _, aristas) in geom.items():
        for a, b in aristas:
            ab_uv, ab_z = proyectar_np(np.stack([V[a], V[b]]))
            largo = np.linalg.norm(ab_uv[1] - ab_uv[0]) * escala
            n = max(2, int(largo / paso_px))
            ts = (np.arange(n) + 0.5) / n
            X = V[a][None] * (1 - ts[:, None]) + V[b][None] * ts[:, None]
            q, zq = proyectar_np(X)
            P = (q - origen) * escala
            xi = np.clip(P[:, 0].astype(int), 0, ancho - 1)
            yi = np.clip(P[:, 1].astype(int), 0, alto - 1)
            dentro = (P[:, 0] >= 0) & (P[:, 0] < ancho) & (P[:, 1] >= 0) & (P[:, 1] < alto)
            zmax = ndi_max_local(zbuf, yi, xi)
            vis = dentro & (zq <= zmax + tol_mm)
            for t, uvq, vv in zip(ts, q, vis):
                muestras.append((nombre, a, b, float(t), uvq, bool(vv)))
    return muestras, zbuf


def ndi_max_local(zbuf, yi, xi):
    h, w = zbuf.shape
    out = np.full(len(yi), -np.inf)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            zz = zbuf[np.clip(yi + dy, 0, h - 1), np.clip(xi + dx, 0, w - 1)]
            zz = np.where(np.isinf(zz), 1e18, zz)
            out = np.maximum(out, zz)
    return out


def proyector_np(cam):
    C, der, arr, fwd, f = (x.detach().numpy() if torch.is_tensor(x) else x for x in cam)
    f = float(f)

    def pr(X, centro_px):
        d = X - C
        xc, yc, zc = d @ der, d @ arr, d @ fwd
        return np.stack([centro_px[0] + f * xc / zc, centro_px[1] - f * yc / zc], -1), zc
    return pr


# ---------------------------------------------------------------------------
# Dibujos de revisión
# ---------------------------------------------------------------------------
def piezas_np(modelo):
    with torch.no_grad():
        piezas, especiales = construir(modelo.p(), modelo.diseno)
        cam = base_camara(modelo.c())
    return geometria(piezas, especiales), cam


def superponer(modelo, imagen, region, escala, centro_px, anot=None, ocultas=True, color=(0, 170, 200),
               grueso=2, fondo_gris=True):
    """Dibuja las aristas visibles del modelo (y las ocultas, punteadas) sobre la imagen."""
    x0, y0, x1, y1 = region
    base = imagen.crop(region).resize(((x1 - x0) * escala, (y1 - y0) * escala), Image.LANCZOS)
    if fondo_gris:
        g = np.asarray(base.convert("L"), float)
        g = 255 - (255 - g) * 0.55
        base = Image.fromarray(g.astype(np.uint8)).convert("RGB")
    piezas, cam = piezas_np(modelo)
    pr = proyector_np(cam)
    proy = lambda X: pr(X, centro_px)
    muestras, _ = aristas_visibles(piezas, proy, base.height, base.width, escala, np.array([x0, y0]))
    d = ImageDraw.Draw(base, "RGBA")
    for nombre, a, b, t, uv, vis in muestras:
        P = (uv - [x0, y0]) * escala
        if vis:
            d.ellipse([P[0] - grueso / 2, P[1] - grueso / 2, P[0] + grueso / 2, P[1] + grueso / 2],
                      fill=color + (255,))
        elif ocultas and int(t * 40) % 2 == 0:
            d.point((P[0], P[1]), fill=color + (110,))
    if anot:
        with torch.no_grad():
            p = modelo.p()
            pz, es = construir(p, modelo.diseno)
            camt = base_camara(modelo.c())
            for a in anot["puntos"]:
                X = punto_modelo(pz, es, a["pieza"], a["esquina"])
                uv, _ = proyectar(X[None], camt, centro_px)
                q = (np.array(a["xy"]) - [x0, y0]) * escala
                m = (uv[0].numpy() - [x0, y0]) * escala
                d.line([tuple(q), tuple(m)], fill=(220, 40, 40, 255), width=2)
                d.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], outline=(220, 40, 40, 255), width=2)
            for a in anot["lineas"]:
                for q in a["xy"]:
                    q = (np.array(q) - [x0, y0]) * escala
                    d.rectangle([q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2], outline=(230, 120, 0, 255))
    return base


# ---------------------------------------------------------------------------
# Líneas de tinta de la imagen (para afinar)
# ---------------------------------------------------------------------------
def adelgazar(m):
    """Zhang-Suen vectorizado: deja el eje de cada línea (1 px)."""
    m = m.copy().astype(np.uint8)
    while True:
        cambio = False
        for paso in (0, 1):
            P = np.pad(m, 1)
            p2, p3, p4 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:]
            p5, p6, p7 = P[2:, 2:], P[2:, 1:-1], P[2:, :-2]
            p8, p9 = P[1:-1, :-2], P[:-2, :-2]
            vec = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(vec)
            A = sum(((vec[i] == 0) & (vec[(i + 1) % 8] == 1)).astype(int) for i in range(8))
            if paso == 0:
                c = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                c = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            quitar = (m == 1) & (B >= 2) & (B <= 6) & (A == 1) & c
            if quitar.any():
                m[quitar] = 0
                cambio = True
        if not cambio:
            return m.astype(bool)


def poligonos_mascara(forma, poligonos, origen, escala):
    plano = Image.new("1", (forma[1], forma[0]))
    d = ImageDraw.Draw(plano)
    for pol in poligonos:
        d.polygon([((x - origen[0]) * escala, (y - origen[1]) * escala) for x, y in pol], fill=1)
    return np.asarray(plano)


def tinta(imagen, region, escala, poligonos, tapado, umbral=22, modo="linea"):
    """Mapa de tinta (eje de las líneas) dentro de la silla, a 'escala' sobre 'region'.
    modo "pintado": no hay línea de tinta; se usan las fronteras de color."""
    x0, y0, x1, y1 = region
    rec = imagen.crop(region).resize(((x1 - x0) * escala, (y1 - y0) * escala), Image.BICUBIC)
    g = np.asarray(rec.convert("L"), float)
    g = ndi.gaussian_filter(g, 0.6 * escala)
    dentro = poligonos_mascara(g.shape, poligonos, (x0, y0), escala)
    if modo == "pintado":
        col = ndi.gaussian_filter(np.asarray(rec, float), (1.0 * escala, 1.0 * escala, 0))
        gx = np.stack([ndi.sobel(col[..., k], 1) for k in range(3)])
        gy = np.stack([ndi.sobel(col[..., k], 0) for k in range(3)])
        fuerza = np.sqrt((gx ** 2 + gy ** 2).sum(0))
        # supresión de no máximos (4 direcciones)
        ang = (np.rad2deg(np.arctan2(gy.sum(0), gx.sum(0))) + 180) % 180
        cerca = ndi.binary_dilation(dentro, iterations=3 * escala)
        ref = np.percentile(fuerza[cerca], 75)
        linea = np.zeros_like(fuerza, bool)
        for a0, (dy, dx) in ((0, (0, 1)), (45, (1, 1)), (90, (1, 0)), (135, (1, -1))):
            sel = (np.abs(((ang - a0) + 90) % 180 - 90) <= 22.5)
            v1 = np.roll(fuerza, (dy, dx), (0, 1))
            v2 = np.roll(fuerza, (-dy, -dx), (0, 1))
            linea |= sel & (fuerza >= v1) & (fuerza >= v2)
        linea &= fuerza > ref
    else:
        fondo = ndi.grey_closing(g, size=(5 * escala + 1, 5 * escala + 1))
        fuerza = fondo - g
        linea = fuerza > umbral
    dentro = ndi.binary_dilation(dentro, iterations=3 * escala)
    tela = poligonos_mascara(g.shape, tapado, (x0, y0), escala) if tapado else np.zeros_like(dentro)
    eje = adelgazar(linea & dentro & ~tela)
    # quita motas sueltas
    et, n = ndi.label(eje, structure=np.ones((3, 3)))
    tam = ndi.sum(eje, et, range(1, n + 1))
    eje &= np.isin(et, 1 + np.flatnonzero(tam >= 4 * escala))
    return eje, fuerza, dentro, tela


# ---------------------------------------------------------------------------
# Afinado contra la tinta
# ---------------------------------------------------------------------------
def muestras_diferenciables(modelo, muestras, centro_px):
    """Vuelve a calcular, con gradiente, la posición en pantalla de las muestras visibles."""
    p, c = modelo.p(), modelo.c()
    piezas, especiales = construir(p, modelo.diseno)
    cam = base_camara(c)
    X = []
    for nombre, a, b, t, X3 in muestras:
        if nombre.startswith("cruz_"):
            cz = especiales["cruz"][nombre]
            A, B, n, w, N = cz["a"], cz["b"], cz["n"], cz["w"], cz["N"]
            along, signo, prof = t
            X.append(A + (B - A) * along + n * (signo * w / 2) + N * prof)
        else:
            v = piezas[nombre]
            X.append(v[a] * (1 - t) + v[b] * t)
    uv, _ = proyectar(torch.stack(X), cam, centro_px)
    return uv


def preparar_muestras(modelo, region, escala, centro_px, excluir):
    """Muestras visibles de las aristas (con su receta para recalcularlas con gradiente)."""
    x0, y0, x1, y1 = region
    geom, cam = piezas_np(modelo)
    pr = proyector_np(cam)
    alto, ancho = (y1 - y0) * escala, (x1 - x0) * escala
    crudas, _ = aristas_visibles(geom, lambda X: pr(X, centro_px), alto, ancho, escala, np.array([x0, y0]),
                                 paso_px=2.0)
    with torch.no_grad():
        _, especiales = construir(modelo.p(), modelo.diseno)
    salida = []
    for nombre, a, b, t, uv, vis in crudas:
        if not vis:
            continue
        P = (uv - [x0, y0]) * escala
        xi, yi = int(P[0]), int(P[1])
        if not (0 <= xi < ancho and 0 <= yi < alto) or excluir[yi, xi]:
            continue
        if nombre.startswith("cruz_"):
            V = geom[nombre][0]
            X3 = V[a] * (1 - t) + V[b] * t
            cz = {k: (v.numpy() if torch.is_tensor(v) else v) for k, v in especiales["cruz"][nombre].items()}
            A, B, n, w, N = cz["a"], cz["b"], cz["n"], float(cz["w"]), cz["N"]
            L = np.linalg.norm(B - A)
            u = (B - A) / L
            d = X3 - A
            prof = d @ N
            d = d - N * prof
            across = d @ n
            if abs(abs(across) - w / 2) > 0.5:
                continue  # cortes contra postes, panel o riel: no se usan
            salida.append((nombre, None, None, ((d @ u) / L, float(np.sign(across)), prof), None))
        else:
            salida.append((nombre, a, b, t, None))
    return salida


def muestrear_campo(campo, uv, origen, escala):
    """Interpolación bilineal (con gradiente respecto a uv) de un campo 2D."""
    h, w = campo.shape
    P = (uv - torch.tensor(origen, dtype=torch.float64)) * escala - 0.5
    gx = P[:, 0] / (w - 1) * 2 - 1
    gy = P[:, 1] / (h - 1) * 2 - 1
    grid = torch.stack([gx, gy], -1)[None, None]
    val = torch.nn.functional.grid_sample(campo[None, None], grid, mode="bilinear",
                                          padding_mode="border", align_corners=True)
    return val[0, 0, 0]


def afinar(modelo, anot, imagen, centro_px, region, escala, poligonos, tapado, rondas=6, pasos=120,
           peso_anot=0.3, sigma=2.5, registro=None, modo="linea"):
    x0, y0, x1, y1 = region
    eje, _, dentro, tela = tinta(imagen, region, escala, poligonos, tapado, modo=modo)
    dist = ndi.distance_transform_edt(~eje) / escala  # en px de la imagen original
    campo = torch.tensor(dist)
    excluir = tela | ~dentro
    ys, xs = np.nonzero(eje)
    tinta_uv = np.stack([xs + 0.5, ys + 0.5], 1) / escala + [x0, y0]

    def evaluar(ronda, muestras):
        with torch.no_grad():
            uv_ = muestras_diferenciables(modelo, muestras, centro_px)
            d_ = muestrear_campo(campo, uv_, (x0, y0), escala).numpy()
        dd_, _ = cKDTree(uv_.numpy()).query(tinta_uv, distance_upper_bound=5.0)
        return dict(ronda=ronda, muestras=len(muestras), mediana_px=float(np.median(d_)),
                    media_px=float(np.mean(np.minimum(d_, 10))), cerca_2px=float(np.mean(d_ <= 2)),
                    tinta_explicada=float(np.isfinite(dd_).mean()))

    # Se guarda la mejor ronda (no la última): el afinado a veces empeora y hay que poder regresar.
    # Puntaje = líneas del modelo pegadas a la tinta (≤2 px) + tinta explicada (≤5 px); la ronda -1 es "sin afinar".
    mejor = None
    if rondas and pasos:
        info = evaluar(-1, preparar_muestras(modelo, region, escala, centro_px, excluir))
        print(info, flush=True)
        if registro is not None:
            registro.append(info)
        mejor = (info["cerca_2px"] + info["tinta_explicada"], info,
                 modelo.crudo.detach().clone(), modelo.ccrudo.detach().clone())
    for ronda in range(rondas):
        muestras = preparar_muestras(modelo, region, escala, centro_px, excluir)
        with torch.no_grad():
            uv0 = muestras_diferenciables(modelo, muestras, centro_px).numpy()
        arbol = cKDTree(uv0)
        dd, ii = arbol.query(tinta_uv, distance_upper_bound=5.0)
        ok = np.isfinite(dd)
        pares_t = torch.tensor(tinta_uv[ok])
        pares_i = torch.tensor(ii[ok])
        opt = torch.optim.Adam([modelo.crudo, modelo.ccrudo], lr=0.004)
        for _ in range(pasos):
            opt.zero_grad()
            uv = muestras_diferenciables(modelo, muestras, centro_px)
            d = muestrear_campo(campo, uv, (x0, y0), escala)
            ida = (d ** 2 / (d ** 2 + sigma ** 2)).mean()
            r = torch.linalg.norm(uv[pares_i] - pares_t, dim=1)
            vuelta = (r ** 2 / (r ** 2 + sigma ** 2)).mean()
            ra, w, _, _, _ = residuos_anotacion(modelo, anot, centro_px)
            pa = (w[:, None] * huber(ra)).sum() / w.sum()
            perd = ida + vuelta + peso_anot * pa / 10 + previa(modelo)
            perd.backward()
            opt.step()
        info = evaluar(ronda, muestras)
        if registro is not None:
            registro.append(info)
        print(info, flush=True)
        if pasos:
            puntaje = info["cerca_2px"] + info["tinta_explicada"]
            if mejor is None or puntaje > mejor[0]:
                mejor = (puntaje, info, modelo.crudo.detach().clone(), modelo.ccrudo.detach().clone())
    if mejor is not None:
        with torch.no_grad():
            modelo.crudo.copy_(mejor[2])
            modelo.ccrudo.copy_(mejor[3])
        print("se queda la ronda", mejor[1]["ronda"], flush=True)
        if registro is not None:
            registro.append(dict(elegida=mejor[1]["ronda"]))
    return eje, dist


# ---------------------------------------------------------------------------
# Incertidumbre: qué tanto dice la imagen de cada medida
# ---------------------------------------------------------------------------
def incertidumbre(modelo, anot, centro_px, ruido_px=None):
    """Error típico de cada medida a partir de las marcas (Gauss-Newton linealizado).
    Las previas suaves se cuentan, así que una medida que la imagen no fija sale con
    un error grande y se marca como poco determinada."""
    n_p, n_c = len(modelo.nombres), len(modelo.cnombres)
    v0 = torch.cat([modelo.lo + (modelo.hi - modelo.lo) * torch.sigmoid(modelo.crudo.detach()),
                    modelo.clo + (modelo.chi - modelo.clo) * torch.sigmoid(modelo.ccrudo.detach())])

    def f(v):
        p = dict(zip(modelo.nombres, v[:n_p]))
        c = dict(zip(modelo.cnombres, v[n_p:]))
        piezas, especiales = construir(p, modelo.diseno)
        cam = base_camara(c)
        r = []
        for a in anot["puntos"]:
            X = punto_modelo(piezas, especiales, a["pieza"], a["esquina"])
            uv, _ = proyectar(X[None], cam, centro_px)
            r.append((uv[0] - torch.tensor(a["xy"], dtype=torch.float64)) * math.sqrt(a.get("peso", 1.0)))
        for a in anot["lineas"]:
            if a["pieza"].startswith("cruz_"):
                cz = especiales["cruz"][a["pieza"]]
                s_ = 1 if a["arista"][0] == "+" else -1
                A = cz["a"] + cz["n"] * (s_ * cz["w"] / 2)
                B = cz["b"] + cz["n"] * (s_ * cz["w"] / 2)
            else:
                vv = piezas[a["pieza"]]
                A, B = vv[esquina(a["arista"][0])], vv[esquina(a["arista"][1])]
            uv, _ = proyectar(torch.stack([A, B]), cam, centro_px)
            d = uv[1] - uv[0]
            nn = torch.stack([-d[1], d[0]]) / torch.linalg.norm(d)
            for q in a["xy"]:
                r.append((torch.dot(torch.tensor(q, dtype=torch.float64) - uv[0], nn) * math.sqrt(a.get("peso", 1.0)))[None])
        return torch.cat(r)

    r0 = f(v0).detach()
    J = torch.autograd.functional.jacobian(f, v0)
    gl = max(len(r0) - len(v0), 1)
    sigma = float(ruido_px or math.sqrt(float((r0 ** 2).sum()) / gl))
    # previa débil: cada medida puede moverse ~ la mitad de su intervalo sin que nadie lo note
    rango = torch.cat([modelo.hi - modelo.lo, modelo.chi - modelo.clo])
    P = torch.diag((sigma / (0.5 * rango)) ** 2)
    cov = torch.linalg.inv(J.T @ J + P) * sigma ** 2
    err = torch.sqrt(torch.diag(cov)).numpy()
    return dict(zip(modelo.nombres + modelo.cnombres, err)), sigma


# ---------------------------------------------------------------------------
# Dibujo de línea propio (sin la imagen): para la vuelta y las comparaciones
# ---------------------------------------------------------------------------
def camara_orbita(giro, altura, distancia, objetivo, focal):
    a, b = math.radians(giro), math.radians(altura)
    fwd = np.array([math.sin(a) * math.cos(b), -math.sin(b), -math.cos(a) * math.cos(b)])
    der = np.array([math.cos(a), 0.0, math.sin(a)])
    arr = np.cross(der, fwd)
    C = np.asarray(objetivo, float) - fwd * distancia
    return C, der, arr, fwd, focal


def dibujar_lineas(geom, cam, tam, centro_px=None, grueso=2, color=(30, 30, 30), fondo=(255, 255, 255),
                   lienzo=None, ocultas=False, extras=()):
    """Dibujo de línea con las aristas ocultas quitadas. 'extras': polilíneas 3D (adornos planos)."""
    w, h = tam
    centro_px = centro_px or (w / 2, h / 2)
    pr = proyector_np(cam)
    proy = lambda X: pr(X, centro_px)
    muestras, zbuf = aristas_visibles(geom, proy, h, w, 1, np.array([0.0, 0.0]), paso_px=1.0)
    im = lienzo or Image.new("RGB", (w, h), fondo)
    d = ImageDraw.Draw(im, "RGBA")
    previo = None
    for m in muestras:
        clave = (m[0], m[1], m[2])
        if previo is not None and previo[0] == clave and previo[1][5] and m[5]:
            d.line([tuple(previo[1][4]), tuple(m[4])], fill=color, width=grueso)
        elif previo is not None and previo[0] == clave and ocultas and not m[5] and int(m[3] * 30) % 2 == 0:
            d.line([tuple(previo[1][4]), tuple(m[4])], fill=color + (90,), width=1)
        previo = (clave, m)
    for linea in extras:
        linea = np.asarray(linea, float)
        puntos = []
        for a, b in zip(linea[:-1], linea[1:]):
            n = max(2, int(np.linalg.norm(b - a) / 3))
            ts = np.linspace(0, 1, n, endpoint=False)
            puntos.append(a[None] * (1 - ts[:, None]) + b[None] * ts[:, None])
        puntos.append(linea[-1:])
        X = np.concatenate(puntos)
        q, zq = proy(X)
        xi = np.clip(q[:, 0].astype(int), 0, w - 1)
        yi = np.clip(q[:, 1].astype(int), 0, h - 1)
        vis = zq <= ndi_max_local(zbuf, yi, xi) + 6.0
        for i in range(len(q) - 1):
            if vis[i] and vis[i + 1]:
                d.line([tuple(q[i]), tuple(q[i + 1])], fill=color, width=grueso)
    return im


def levantar_calado(modelo, anot, centro_px):
    """Lleva los trazos del adorno plano (calado) al plano del respaldo ya ajustado."""
    if "calado" not in anot:
        return []
    with torch.no_grad():
        _, especiales = construir(modelo.p(), modelo.diseno)
        C, der, arr, fwd, f = (x.numpy() if torch.is_tensor(x) else x for x in base_camara(modelo.c()))
    TL, TR, BL, BR = (x.numpy() for x in especiales["plano_respaldo"])
    N = np.cross(TR - TL, BL - TL)
    N /= np.linalg.norm(N)
    f = float(f)
    lineas = []
    for t in anot["calado"]["trazos"]:
        pts = []
        for u, v in t["xy"]:
            rayo = der * (u - centro_px[0]) / f + arr * (centro_px[1] - v) / f + fwd
            k = np.dot(TL - C, N) / np.dot(rayo, N)
            pts.append(C + rayo * k)
        if t.get("cerrado"):
            pts.append(pts[0])
        lineas.append(np.array(pts))
    return lineas


def geometria_catalogo(guion):
    """Piezas de caja del catálogo (tam = ancho, alto, fondo; en = centro x, base y, centro z)."""
    g = {}
    for p in guion["parametros"]["piezas"]:
        if p["figura"] != "caja":
            continue
        (w, h, dd), (x, y, z) = p["tam"], p["en"]
        v = caja(x - w / 2, x + w / 2, y, y + h, z - dd / 2, z + dd / 2)
        g[p["nombre"]] = (v.numpy(), CARAS, ARISTAS)
    return g


def video(cuadros, ruta, fps=24):
    import subprocess
    w, h = cuadros[0].size
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "18", str(ruta)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for c in cuadros:
        proc.stdin.write(np.asarray(c.convert("RGB")).tobytes())
    proc.stdin.close()
    proc.wait()


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------
GRUPOS = {
    "Asiento": ["ts", "s_ox", "s_ob", "s_of", "ha", "ia"],
    "Cuerpo": ["W", "Wf", "D"],
    "Patas traseras": ["lb_x", "lb_z", "lb_k", "lb_dx", "lb_dz"],
    "Patas delanteras": ["lf_x", "lf_z", "lf_k", "lf_dx", "lf_dz"],
    "Respaldo": ["p_k", "p_dz", "Ht", "hp", "Wp", "tp", "zp", "yr", "hr", "tr", "wx", "tx", "zx", "wl", "tl", "sl"],
    "Travesaños de abajo": ["yst", "hst", "wst", "fh", "dyh", "hh", "wh", "ysa", "hsa", "wsa", "ysf", "hsf", "wsf"],
}
SIN_UNIDAD = {"lb_k", "lf_k", "p_k", "fh"}


def resumen_medidas(p, err, previas=()):
    supuestos = {}
    for q in previas:
        supuestos[q["num"]] = q
    filas = {}
    for grupo, nombres in GRUPOS.items():
        for n in nombres:
            if n not in p:
                continue
            v, e = p[n], float(err[n])
            if n in SIN_UNIDAD:
                estado = "medido" if e <= 0.08 else "poco determinado"
            else:
                estado = "medido" if e <= max(4.0, 0.12 * abs(v)) else "poco determinado"
            filas[n] = dict(grupo=grupo, valor=round(v, 3 if n in SIN_UNIDAD else 1),
                            error_tipico=round(e, 3 if n in SIN_UNIDAD else 1),
                            unidad="" if n in SIN_UNIDAD else "mm", estado=estado, que_es=PARAMS[n][3])
            if n in supuestos and estado != "medido":
                q = supuestos[n]
                filas[n]["estado"] = "supuesto"
                filas[n]["supuesto_de"] = q.get("fuente", "")
    return filas


def derivadas(p, diseno=None):
    """Medidas de lectura fácil (mm y grados) que salen de las de arriba."""
    diseno = diseno or {}
    alto = float(diseno.get("alto_mm", ALTO_ASIENTO_MM))
    yb = alto - p["ts"]
    if not diseno.get("respaldo", True):
        return {
            "alto_tablero_mm": alto,
            "ancho_patas_mm": round(p["W"], 1), "ancho_patas_lejos_mm": round(p["Wf"], 1),
            "ancho_tablero_mm": round(max(p["W"], p["Wf"]) + 2 * p["s_ox"], 1),
            "fondo_tablero_mm": round(p["D"] + p["s_ob"] + p["s_of"], 1),
            "pata_cerca_abre_lado_grados": round(math.degrees(math.atan2(p["lb_dx"], yb)), 1),
            "pata_cerca_abre_fondo_grados": round(math.degrees(math.atan2(p["lb_dz"], yb)), 1),
        }
    return {
        "alto_asiento_mm": alto,
        "alto_total_mm": round(p["Ht"], 1),
        "ancho_patas_atras_mm": round(p["W"], 1),
        "ancho_patas_frente_mm": round(p["Wf"], 1),
        "ancho_asiento_mm": round(max(p["W"], p["Wf"]) + 2 * p["s_ox"], 1),
        "fondo_asiento_mm": round(p["D"] + p["s_ob"] + p["s_of"], 1),
        "respaldo_inclinacion_grados": round(math.degrees(math.atan2(p["p_dz"], p["Ht"] - ALTO_ASIENTO_MM)), 1),
        "pata_trasera_abre_atras_grados": round(math.degrees(math.atan2(p["lb_dz"], yb)), 1),
        "pata_trasera_abre_lado_grados": round(math.degrees(math.atan2(p["lb_dx"], yb)), 1),
        "pata_delantera_abre_frente_grados": round(math.degrees(math.atan2(p["lf_dz"], yb)), 1),
        "pata_delantera_abre_lado_grados": round(math.degrees(math.atan2(p["lf_dx"], yb)), 1),
        "alto_respaldo_sobre_asiento_mm": round(p["Ht"] - ALTO_ASIENTO_MM, 1),
    }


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
    x0, y0, x1, y1 = ref["rectangulo"]
    region = (max(x0 - 25, 0), max(y0 - 25, 0), min(x1 + 25, imagen.width), min(y1 + 25, imagen.height))
    diseno = anot.get("diseno", DISENO_KIKI)
    registro = dict(id=ident, diseno=diseno, etapas=[])

    # 1) marcas: se prueban cámaras alrededor de la silla y se quedan las mejores
    objetivo = np.mean([a["xy"] for a in anot["puntos"]], axis=0)
    salidas = []
    rejilla = diseno.get("rejilla", {})
    for az in rejilla.get("az", range(-180, 180, 30)):
        for el in rejilla.get("el", (5, 25)):
            for logf in rejilla.get("logf", (3.2, 3.6)):
                alto = float(diseno.get("alto_mm", ALTO_ASIENTO_MM))
                dist = (3200 if logf < 3.4 else 8000) if not rejilla else 2.4 * 10 ** logf
                cam0 = camara_inicial(az, el, dist, logf, objetivo, centro_px,
                                      centro_silla=(0.0, alto, 0.0))
                m = Modelo(camara=cam0, diseno=diseno)
                perd, _, _ = ajustar_anotaciones(m, anot, centro_px, pasos=250, lbfgs=False)
                salidas.append((perd, az, el, logf, m))
    salidas.sort(key=lambda x: x[0])
    mejor = None
    for perd0, az, el, logf, m in salidas[:3]:
        perd, r, _ = ajustar_anotaciones(m, anot, centro_px, pasos=1000)
        rms = float(np.sqrt((np.linalg.norm(r, axis=1) ** 2).mean()))
        registro["etapas"].append(dict(etapa="marcas", salida=[az, el, logf], perdida=perd, rms_px=rms))
        print("marcas", az, el, logf, round(perd, 3), round(rms, 2), flush=True)
        if mejor is None or perd < mejor[0]:
            mejor = (perd, m)
    m = mejor[1]
    # 2) afinado contra la tinta
    rondas = []
    tapado = ref.get("tapado", []) + anot.get("tapado_extra", [])
    if diseno.get("afinar_tinta", True):
        afinar(m, anot, imagen, centro_px, region, 3, ref["poligonos"], tapado, rondas=4, pasos=100,
               registro=rondas, modo=ref.get("tipo", "linea"))
    else:  # solo se mide contra la tinta; no se mueve el modelo
        afinar(m, anot, imagen, centro_px, region, 3, ref["poligonos"], tapado, rondas=1, pasos=0,
               registro=rondas, modo=ref.get("tipo", "linea"))
    registro["etapas"].append(dict(etapa="tinta", rondas=rondas))
    with torch.no_grad():
        r, _, et, _, _ = residuos_anotacion(m, anot, centro_px)
        r = r.numpy()
    err, sigma = incertidumbre(m, anot, centro_px)
    p, c = m.valores()
    resid = {e: round(float(np.linalg.norm(x)), 2) for e, x in zip(et, r)}
    modelo_json = dict(
        id=ident, objeto=ref["objeto"], obra=ref["obra"], fuente=ref["url"], diseno=diseno,
        escala=f"[SUPUESTO] {'asiento' if diseno.get('respaldo', True) else 'tablero'} a {diseno.get('alto_mm', ALTO_ASIENTO_MM):.0f} mm del piso; todo lo demás es proporción medida",
        medidas=resumen_medidas(p, err, diseno.get("previas", [])), lectura_facil=derivadas(p, diseno),
        camara={k: round(v, 3) for k, v in c.items()},
        camara_error_tipico={k: round(float(err[k]), 3) for k in c},
        ajuste=dict(rms_marcas_px=round(float(np.sqrt((np.linalg.norm(r, axis=1) ** 2).mean())), 2),
                    ruido_estimado_px=round(sigma, 2), tinta=next((r_ for r_ in rondas if "ronda" in r_ and r_["ronda"] == rondas[-1].get("elegida")), rondas[-1]),
                    residuos_por_marca=resid),
    )
    (pub / "modelo.json").write_text(json.dumps(modelo_json, ensure_ascii=False, indent=1), encoding="utf-8")
    torch.save({"p": p, "c": c, "diseno": diseno}, priv / "modelo.pt")
    (priv / "registro.json").write_text(json.dumps(registro, ensure_ascii=False, indent=1), encoding="utf-8")
    return m, modelo_json


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    a = ap.parse_args()
    principal(a.id)
