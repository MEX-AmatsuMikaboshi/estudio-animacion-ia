"""trazo_director_v2.py — EL DIRECTOR: añade calcomanías a las caras de las cajas.

En sencillo:
  El director NO dibuja ni inventa formas. Lee un guion (qué figuras, de qué tamaño, cuál va sobre cuál y desde
  dónde se mira) y hace el trabajo de un director de escena:
    1) ACOMODA las piezas: calcula dónde queda cada una ("sobre", "en la punta de", "a la derecha de"...).
    2) MIRA la escena desde la cámara pedida (una vuelta alrededor y una altura) con el cerebro de la forma
       (trazo_espacio3d.py): contorno, construcción y perspectiva de cada pieza.
    3) TAPA lo que queda detrás de otra pieza (la pelota tapa la punta de la pirámide, la pirámide tapa el borde
       de atrás de la caja...) y NO REPITE una línea que dos piezas comparten (la base de la pirámide es el borde
       de arriba de la caja: se traza una sola vez). Todo esto es CÁLCULO (rayos de la cámara a cada punto).
    4) ORDENA los trazos como un diseñador: primero la construcción de todas las piezas, suave y rápida; luego el
       contorno firme, pieza por pieza (hábitos medidos en OpenSketch, ver trazo_espacio3d.py).
    5) Se lo pasa a LA MANO: en 3D la mano v15 c3 (aprendida de diseñadores, la de T15–T16); en 2D la mano v12
       (aprendida de Quick, Draw!, la de T12) con el orden y la dirección de una persona real de Quick, Draw!.
  Así "el qué" (el guion) queda separado de "el cómo" (la mano). El guion lo puede escribir una persona, Claude o
  un modelo local: el instructivo está en proyectos/02_trazo_natural/director/GUION.md.

Comandos (desde la raíz del estudio; todo en el procesador, la gráfica no se usa salvo para "pedir"):
  python -I herramientas/trazo_director_v2.py dibujar <guion.json> --salida dibujo.png [--gif proceso.gif] [--guia]
  python -I herramientas/trazo_director_v2.py vuelta  <guion.json> --salida carpeta/   (cuadros, tira y video .mp4)
        [--estilos mano,mano_contorno,perfecta]: con la construcción / solo el contorno / líneas
        perfectas sin la mano; con los dos últimos, además comparacion.mp4 lado a lado
  python -I herramientas/trazo_director_v2.py pedir   "una caja con una pirámide arriba" --salida pedido.png
        (el modelo local de Ollama escribe el guion con GUION.md; el director lo revisa y, si está mal, le dice qué
         corregir hasta 3 veces)

Convenciones: en 3D, y hacia arriba, x a la derecha, z hacia adentro; el piso es y = 0. En 2D, x a la derecha y
y hacia arriba. Tamaños en "unidades" (1 = una caja normal). Ángulos en grados.
"""
import argparse
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
from dataclasses import dataclass, field

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")   # la mano corre en el procesador (no calienta la gráfica)

import numpy as np  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import trazo_espacio3d as e3  # noqa: E402

DIR_DIRECTOR = os.path.join(RAIZ, "proyectos", "02_trazo_natural", "director")
DIR_N4 = os.path.join(RAIZ, "proyectos", "02_trazo_natural", "nivel_4_3d", "elipse_caja")
MANO_3D = os.path.join(DIR_N4, "mano_v15_c3.pt")
HABITOS_3D = os.path.join(DIR_DIRECTOR, "habitos_disenadores.json")
INSTRUCTIVO = os.path.join(DIR_DIRECTOR, "GUION.md")

# ============================================================================= vocabulario del guion
FIG3D = ["caja", "pelota", "cilindro", "cono", "piramide"]
FIG2D = ["rectangulo", "cuadrado", "triangulo", "circulo"]
SINONIMOS = {"cubo": "caja", "prisma": "caja", "bloque": "caja", "esfera": "pelota", "bola": "pelota",
             "tubo": "cilindro", "lata": "cilindro", "circunferencia": "circulo", "rombo": "cuadrado"}
EN_3D = {"rectangulo": "caja", "cuadrado": "caja", "triangulo": "piramide", "circulo": "pelota"}
EN_2D = {"caja": "rectangulo", "cilindro": "rectangulo", "piramide": "triangulo", "cono": "triangulo",
         "pelota": "circulo"}
RELACIONES = ["sobre", "en_la_punta_de", "debajo_de", "a_la_izquierda_de", "a_la_derecha_de", "delante_de",
              "detras_de", "dentro_de"]
TAM_DEF = {"caja": (1.0, 1.0, 1.0), "piramide": (1.0, 1.0, 1.0), "pelota": (0.8, 0.8, 0.8),
           "cilindro": (0.8, 1.0, 0.8), "cono": (0.8, 1.0, 0.8),
           "rectangulo": (1.4, 1.0, 0.0), "cuadrado": (1.0, 1.0, 0.0), "triangulo": (1.2, 1.0, 0.0),
           "circulo": (0.8, 0.8, 0.0)}
REDONDAS = {"pelota", "circulo"}                 # ancho = alto = fondo = diámetro
DE_BASE_REDONDA = {"cilindro", "cono"}           # ancho = fondo = diámetro
PUNTIAGUDAS = {"piramide", "cono", "triangulo"}
VISTAS = {"de_frente": 0.0, "tres_cuartos": 35.0, "de_lado": 90.0, "de_atras": 180.0}
ALTURAS = {"a_la_altura": 5.0, "desde_abajo": -20.0, "desde_arriba": 35.0, "muy_arriba": 60.0, "cenital": 89.0}
CAMARA_DEF = dict(vuelta=30.0, altura=20.0, distancia=3.6)
CARAS_CAJA = {
    # Normal, derecha y arriba vistos desde fuera de la caja.
    "frente": ((0, 0, -1), (1, 0, 0), (0, 1, 0)),
    "detras": ((0, 0, 1), (-1, 0, 0), (0, 1, 0)),
    "derecha": ((1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "izquierda": ((-1, 0, 0), (0, 0, -1), (0, 1, 0)),
    "arriba": ((0, 1, 0), (1, 0, 0), (0, 0, 1)),
    "abajo": ((0, -1, 0), (1, 0, 0), (0, 0, -1)),
}
TOL_CANTO = 1e-9


class ErrorGuion(ValueError):
    """Un guion que el director no puede seguir. El texto dice qué corregir (sirve para que el modelo lo arregle)."""


def _llano(s):
    """minúsculas, sin acentos y con _ en vez de espacios: 'En la punta de' -> 'en_la_punta_de'."""
    s = unicodedata.normalize("NFD", str(s)).encode("ascii", "ignore").decode().lower().strip()
    return re.sub(r"[\s\-]+", "_", s)


def _num(v, que, err, lo=None, hi=None):
    try:
        x = float(v)
    except (TypeError, ValueError):
        err.append(f"{que}: '{v}' no es un número.")
        return None
    if not np.isfinite(x) or (lo is not None and x < lo) or (hi is not None and x > hi):
        err.append(f"{que}: {x:g} está fuera de rango ({lo} a {hi}).")
        return None
    return x


@dataclass
class Pieza:
    nombre: str
    figura: str
    ancho: float
    alto: float
    fondo: float
    giro: float = 0.0
    relacion: str = None
    respecto_a: str = None
    separacion: float = None
    corrimiento: tuple = (0.0, 0.0)
    en: tuple = None
    dados: set = field(default_factory=set)       # qué tamaños dio el guion (lo demás se hereda o es el normal)
    base: np.ndarray = None                       # centro de la parte de abajo (x, y, z)

    @property
    def centro(self):
        return self.base + np.array([0.0, self.alto / 2, 0.0])

    @property
    def punta(self):
        return self.base + np.array([0.0, self.alto, 0.0])


def leer_guion(g):
    """Revisa y completa un guion (dict o texto JSON). Devuelve (guion_limpio, piezas, avisos).
    Lanza ErrorGuion con TODOS los problemas juntos, en palabras sencillas."""
    if isinstance(g, str):
        try:
            g = json.loads(g)
        except json.JSONDecodeError as e:
            raise ErrorGuion(f"El guion no es un JSON válido ({e}).") from None
    if not isinstance(g, dict):
        raise ErrorGuion("El guion debe ser un objeto JSON con 'modo', 'piezas' y 'camara'.")
    err, avisos = [], []
    crudas = g.get("piezas")
    if not isinstance(crudas, list) or not crudas:
        raise ErrorGuion("Falta 'piezas': una lista con al menos una pieza.")
    if len(crudas) > 12:
        err.append("Máximo 12 piezas por dibujo.")
    figs = []
    for i, p in enumerate(crudas):
        f = _llano(p.get("figura", "")) if isinstance(p, dict) else ""
        figs.append(SINONIMOS.get(f, f))
    modo = _llano(g.get("modo", "")) or ("2d" if figs and all(f in FIG2D for f in figs) else "3d")
    if modo not in ("2d", "3d"):
        err.append(f"modo '{g.get('modo')}': usa '2d' o '3d'.")
        modo = "3d"
    validas = FIG3D if modo == "3d" else FIG2D
    piezas, nombres = [], {}
    for i, p in enumerate(crudas):
        que = f"pieza {i + 1}"
        if not isinstance(p, dict):
            err.append(f"{que}: debe ser un objeto con 'figura'.")
            continue
        f = figs[i]
        if f in (EN_3D if modo == "3d" else EN_2D):
            nueva = (EN_3D if modo == "3d" else EN_2D)[f]
            avisos.append(f"{que}: '{f}' no existe en {modo}; uso '{nueva}'.")
            f = nueva
        if f not in validas:
            err.append(f"{que}: figura '{p.get('figura')}' desconocida. En {modo} hay: {', '.join(validas)}.")
            continue
        nombre = _llano(p.get("nombre", "")) or f"{f}{i + 1}"
        que = f"pieza '{nombre}'"
        if nombre in nombres:
            err.append(f"{que}: el nombre se repite; cada pieza necesita un nombre distinto.")
        a0, h0, d0 = TAM_DEF[f]
        tam, dados = dict(ancho=a0, alto=h0, fondo=d0), set()
        if "tam" in p:
            t = p["tam"] if isinstance(p["tam"], list) else [p["tam"]]
            for k, v in zip(["ancho", "alto", "fondo"], t):
                x = _num(v, f"{que}, tam", err, 0.05, 20)
                if x is not None:
                    tam[k] = x
                    dados.add(k)
        for k in ["ancho", "alto", "fondo"]:
            if k in p:
                x = _num(p[k], f"{que}, {k}", err, 0.05, 20)
                if x is not None:
                    tam[k] = x
                    dados.add(k)
        for k in ["diametro", "diámetro", "lado"]:
            if k in p:
                x = _num(p[k], f"{que}, {k}", err, 0.05, 20)
                if x is not None:
                    tam.update(ancho=x, fondo=x)
                    dados |= {"ancho", "fondo"}
                    if f in REDONDAS or f == "cuadrado" or k == "lado":
                        tam["alto"] = x
                        dados.add("alto")
        if f in REDONDAS:
            d = tam["ancho"] if "ancho" in dados else (tam["alto"] if "alto" in dados else tam["ancho"])
            tam.update(ancho=d, alto=d, fondo=d)
            if dados:
                dados |= {"ancho", "alto", "fondo"}
        elif f in DE_BASE_REDONDA:
            tam["fondo"] = tam["ancho"]
        elif f == "cuadrado":
            tam["alto"] = tam["ancho"] if "ancho" in dados else tam["alto"]
        giro = 0.0
        if "giro" in p:
            x = _num(p["giro"], f"{que}, giro", err, -360, 360)
            giro = x if x is not None else 0.0
            if modo == "2d" and giro:
                avisos.append(f"{que}: en 2d no hay giro; lo ignoro.")
                giro = 0.0
        rels = [r for r in p if _llano(r) in RELACIONES]
        rel = resp = None
        if len(rels) > 1:
            err.append(f"{que}: tiene {len(rels)} relaciones ({', '.join(rels)}); usa solo una por pieza.")
        elif rels:
            rel = _llano(rels[0])
            resp = _llano(p[rels[0]])
            if resp not in nombres:
                err.append(f"{que}: '{rel}' apunta a '{p[rels[0]]}', que no es una pieza ANTERIOR. Las piezas "
                           f"se apoyan solo en piezas que ya se nombraron antes: {', '.join(nombres) or '(ninguna)'}.")
            if modo == "2d" and rel in ("delante_de", "detras_de"):
                err.append(f"{que}: en 2d no hay '{rel}' (el papel no tiene fondo).")
        sep = None
        if "separacion" in p or "separación" in p:
            sep = _num(p.get("separacion", p.get("separación")), f"{que}, separacion", err, 0, 20)
        corr = (0.0, 0.0)
        if "corrimiento" in p:
            c = p["corrimiento"] if isinstance(p["corrimiento"], list) else [p["corrimiento"]]
            cc = [_num(v, f"{que}, corrimiento", err, -20, 20) for v in c[:2]]
            corr = tuple((x if x is not None else 0.0) for x in (cc + [0.0, 0.0])[:2])
        en = None
        if "en" in p:
            if rel:
                err.append(f"{que}: tiene 'en' y '{rel}' a la vez; usa uno.")
            c = p["en"] if isinstance(p["en"], list) else [p["en"]]
            cc = [_num(v, f"{que}, en", err, -50, 50) for v in c[:3]]
            cc = [(x if x is not None else 0.0) for x in cc] + [0.0, 0.0, 0.0]
            en = (cc[0], cc[1], cc[2] if modo == "3d" else 0.0)
        pz = Pieza(nombre, f, tam["ancho"], tam["alto"], tam["fondo"], giro, rel, resp, sep, corr, en, dados)
        piezas.append(pz)
        nombres[nombre] = pz
    cam_in = g.get("camara", {}) or {}
    cam = dict(CAMARA_DEF)
    if not isinstance(cam_in, dict):
        err.append("'camara' debe ser un objeto como {\"vuelta\": 30, \"altura\": 20}.")
        cam_in = {}
    for k, nombres_k, lo, hi in [("vuelta", VISTAS, -720, 720), ("altura", ALTURAS, -89, 89.9),
                                 ("distancia", {}, 1.8, 30)]:
        if k in cam_in:
            v = cam_in[k]
            if isinstance(v, str) and _llano(v) in nombres_k:
                cam[k] = nombres_k[_llano(v)]
            else:
                x = _num(v, f"camara, {k}", err, lo, hi)
                if x is not None:
                    cam[k] = x
    if err:
        raise ErrorGuion("\n".join(err))
    acomodar(piezas, modo, cam["vuelta"])
    limpio = dict(modo=modo, camara=cam, semilla=int(g.get("semilla", 0) or 0),
                  piezas=[dict(nombre=p.nombre, figura=p.figura, ancho=p.ancho, alto=p.alto, fondo=p.fondo,
                               giro=p.giro, relacion=p.relacion, respecto_a=p.respecto_a,
                               base=[round(float(x), 4) for x in p.base]) for p in piezas])
    marcas = leer_calcomanias(g.get("calcomanias", []), modo, nombres)
    if marcas:
        limpio["calcomanias"] = marcas
    return limpio, piezas, avisos


def leer_calcomanias(brutas, modo, nombres):
    if not isinstance(brutas, list) or len(brutas) > 12:
        raise ErrorGuion("'calcomanias' debe ser una lista de hasta 12 marcas.")
    marcas = []
    for i, bruta in enumerate(brutas, 1):
        donde = f"calcomanía {i}"
        if modo != "3d" or not isinstance(bruta, dict):
            raise ErrorGuion(f"{donde}: usa un objeto en un guion 3D.")
        pieza, cara = (_llano(bruta.get(k, "")) for k in ("pieza", "cara"))
        if pieza not in nombres or nombres[pieza].figura != "caja" or cara not in CARAS_CAJA:
            raise ErrorGuion(f"{donde}: indica una caja por su nombre y una cara de {', '.join(CARAS_CAJA)}.")
        trazos = bruta.get("trazos")
        if not isinstance(trazos, list) or not 1 <= len(trazos) <= 16:
            raise ErrorGuion(f"{donde}: indica de 1 a 16 trazos.")
        try:
            centro = np.asarray(bruta.get("centro", [0, 0]), float)
            tam = np.asarray(bruta.get("tam", [1, 1]), float)
            if (centro.shape != (2,) or tam.shape != (2,) or not np.isfinite([centro, tam]).all()
                    or np.any(tam <= 0) or np.any(np.abs(centro) + tam / 2 > .5)):
                raise ValueError
            guias = []
            for trazo in trazos:
                if not isinstance(trazo, list) or not 2 <= len(trazo) <= 256:
                    raise ValueError
                uv = np.asarray(trazo, float)
                if (uv.shape != (len(trazo), 2) or not np.isfinite(uv).all() or np.any(np.abs(uv) > .5)
                        or not np.any(np.diff(uv, axis=0))):
                    raise ValueError
                guias.append(uv.tolist())
        except (TypeError, ValueError, OverflowError):
            raise ErrorGuion(f"{donde}: 'centro' y 'tam' deben encajar en la cara. Da cada trazo como una lista "
                             "de 2 a 256 puntos [u, v] entre −0,5 y 0,5.") from None
        marcas.append(dict(pieza=pieza, cara=cara, centro=centro.tolist(), tam=tam.tolist(), trazos=guias))
    return marcas


# ============================================================================= 1) acomodar las piezas
LADOS = ("a_la_derecha_de", "a_la_izquierda_de", "delante_de", "detras_de")


def _pila(nombre, por):
    """Las piezas apiladas con `nombre` (unidas por sobre / en_la_punta_de / debajo_de / dentro_de)."""
    vecinos = {n: set() for n in por}
    for p in por.values():
        if p.relacion in ("sobre", "en_la_punta_de", "debajo_de", "dentro_de") and p.respecto_a in por:
            vecinos[p.nombre].add(p.respecto_a)
            vecinos[p.respecto_a].add(p.nombre)
    vistos, cola = {nombre}, [nombre]
    while cola:
        for m in vecinos[cola.pop()]:
            if m not in vistos:
                vistos.add(m)
                cola.append(m)
    return [por[n] for n in vistos]


def acomodar(piezas, modo, vuelta=0.0):
    """Pone cada pieza en su lugar según su relación con una pieza anterior. CÁLCULO + [DECISIÓN DE DISEÑO]:
    - los tamaños que el guion no dio se heredan del apoyo;
    - "a la derecha / izquierda / delante / detrás" son como se ven en el DIBUJO desde la cámara del guion (su
      vuelta), y la pieza queda EN EL PISO de la pila de la otra, junto a toda la pila (no flotando ni metida en
      ella)."""
    por = {}
    th = np.radians(vuelta if modo == "3d" else 0.0)
    dirs = {"a_la_derecha_de": np.array([np.cos(th), 0.0, np.sin(th)]),        # derecha en la pantalla [CÁLCULO]
            "delante_de": np.array([np.sin(th), 0.0, -np.cos(th)])}           # hacia la cámara
    dirs["a_la_izquierda_de"] = -dirs["a_la_derecha_de"]
    dirs["detras_de"] = -dirs["delante_de"]
    for p in piezas:
        if p.relacion is None:
            p.base = np.array(p.en if p.en is not None else (0.0, 0.0, 0.0), float)
            por[p.nombre] = p
            continue
        if p.relacion in LADOS:
            X = por[p.respecto_a]
            u = dirs[p.relacion]
            mitad = lambda q: abs(u[0]) * q.ancho / 2 + abs(u[2]) * q.fondo / 2
            pila = _pila(X.nombre, por)
            borde = max(float(np.dot(q.centro, u)) + mitad(q) for q in pila)
            sep = p.separacion if p.separacion is not None else 0.15 * max(X.ancho, p.ancho)
            piso = min(float(q.base[1]) for q in pila)
            c = X.centro - np.dot(X.centro, u) * u + (borde + sep + mitad(p)) * u
            p.base = np.array([c[0], piso, c[2]])
            dx, dz = p.corrimiento
            p.base += np.array([dx, 0.0, dz]) if modo == "3d" else np.array([dx, dz, 0.0])
            por[p.nombre] = p
            continue
        X = por[p.respecto_a]
        r = p.relacion
        # tamaños que no dio el guion: lo que se apoya encima toma el ancho y el fondo de su apoyo
        if r in ("sobre", "en_la_punta_de", "debajo_de") and X.figura not in PUNTIAGUDAS | REDONDAS:
            if p.figura in REDONDAS:
                if "ancho" not in p.dados:
                    d = (0.32 if r == "en_la_punta_de" else 0.6) * min(X.ancho, X.fondo or X.ancho)
                    p.ancho = p.alto = p.fondo = d
            else:
                if "ancho" not in p.dados:
                    p.ancho = X.ancho
                if "fondo" not in p.dados and p.figura not in DE_BASE_REDONDA:
                    p.fondo = X.fondo
                if p.figura in DE_BASE_REDONDA:
                    p.fondo = p.ancho
        elif r == "en_la_punta_de" and p.figura in REDONDAS and "ancho" not in p.dados:
            d = 0.32 * min(X.ancho, X.fondo or X.ancho)
            p.ancho = p.alto = p.fondo = d
        sep = p.separacion if p.separacion is not None else 0.15 * max(X.ancho, p.ancho)
        bx, by, bz = X.base
        if r in ("sobre", "en_la_punta_de"):
            b = (bx, by + X.alto, bz)                    # la punta y el centro de arriba están en el mismo lugar
        elif r == "debajo_de":
            b = (bx, by - p.alto, bz)
        else:                                             # dentro_de: mismo centro
            c = X.centro
            b = (c[0], c[1] - p.alto / 2, c[2])
        b = np.array(b, float)
        dx, dz = p.corrimiento
        b += np.array([dx, 0.0, dz]) if modo == "3d" else np.array([dx, dz, 0.0])
        p.base = b
        por[p.nombre] = p
    return piezas


# ============================================================================= 2) mirar la escena (3D)
def _caja_escena(piezas):
    lo = np.min([p.base - [p.ancho / 2, 0, p.fondo / 2] for p in piezas], 0)
    hi = np.max([p.base + [p.ancho / 2, p.alto, p.fondo / 2] for p in piezas], 0)
    esquinas = []
    for p in piezas:
        for sx in (-1, 1):
            for sy in (0, 1):
                for sz in (-1, 1):
                    esquinas.append(p.base + [sx * p.ancho / 2, sy * p.alto, sz * p.fondo / 2])
    return lo, hi, np.array(esquinas)


def _tam_e3(p):
    if p.figura == "pelota":
        return (p.ancho, p.ancho, p.ancho)
    if p.figura in DE_BASE_REDONDA:
        return (p.ancho, p.alto, p.ancho)
    return (p.ancho, p.alto, p.fondo)


@dataclass
class Vista:
    figs: list            # e3.Figura de cada pieza, ya en el sistema de la cámara
    cam: object
    esc: float            # papel -> px
    desp: np.ndarray
    lado_px: int
    radio: float


def mirar(piezas, camara, lado_px, llenar=0.84):
    """Pone la escena frente a una cámara a nivel en (0, 0, -D). Dar la vuelta (vuelta) y subir la cámara (altura) es
    lo mismo que girar la escena al revés alrededor de su centro: T = Rx(-altura) · Ry(vuelta). [CÁLCULO]
    La escala del papel es FIJA para una escena (no se reajusta en cada vista): así, en la vuelta, la escena no
    crece ni se encoge."""
    lo, hi, esq = _caja_escena(piezas)
    pivote = (lo + hi) / 2
    R = float(np.max(np.linalg.norm(esq - pivote, axis=1)))
    D = camara["distancia"] * R
    T = e3._rot(0.0, -camara["altura"], 0.0) @ e3._rot(camara["vuelta"], 0.0, 0.0)
    cam = e3.Camara(distancia=D, altura=0.0, inclinacion=0.0)
    figs = []
    for p in piezas:
        f = e3.Figura(p.figura, centro=(0.0, 0.0, 0.0), tam=_tam_e3(p), giro=(p.giro, 0.0, 0.0))
        f.R = T @ f.R
        f.c = T @ (p.centro - pivote)
        figs.append(f)
    r_papel = R / np.sqrt(max(D * D - R * R, 1e-9))
    esc = lado_px * llenar / 2 / r_papel
    return Vista(figs, cam, esc, np.array([lado_px / 2, lado_px / 2]), lado_px, R)


# ----------------------------------------------------------------------------- qué tapa a qué (rayos)
def _planos_piramide(fig):
    a, b, d = np.asarray(fig.tam, float) / 2
    V = np.array([[-a, -b, -d], [a, -b, -d], [a, -b, d], [-a, -b, d]])
    A = np.array([0.0, b, 0.0])
    c0 = np.array([0.0, -b / 2, 0.0])
    N, H = [np.array([0.0, -1.0, 0.0])], [b]
    for i in range(4):
        P, Q = V[i], V[(i + 1) % 4]
        n = np.cross(Q - P, A - P)
        if np.dot(n, c0 - P) > 0:
            n = -n
        n /= np.linalg.norm(n)
        N.append(n)
        H.append(float(np.dot(n, P)))
    return np.array(N), np.array(H)


def _planos_cono(fig, lados=192):
    r, h = fig.tam[0] / 2, fig.tam[1]
    hh = h / 2
    th = np.linspace(0, 2 * np.pi, lados, endpoint=False)
    # plano tangente al lado del cono en el ángulo th: (h cos th, r, h sin th) · x <= r·hh  [CÁLCULO]
    N = np.column_stack([h * np.cos(th), np.full(lados, r), h * np.sin(th)])
    H = np.full(lados, r * hh)
    nrm = np.linalg.norm(N, axis=1)
    N, H = N / nrm[:, None], H / nrm
    return np.vstack([N, [[0.0, -1.0, 0.0]]]), np.concatenate([H, [hh]])


def _intervalo_planos(q0, qd, N, H):
    nd = qd @ N.T                                    # (M, K)
    n0 = N @ q0                                      # (K,)
    lim = (H - n0)[None, :] / np.where(np.abs(nd) < 1e-15, 1e-15, nd)
    t0 = np.where(nd < -1e-15, lim, -np.inf).max(1)
    t1 = np.where(nd > 1e-15, lim, np.inf).min(1)
    fuera = ((np.abs(nd) <= 1e-15) & ((n0 - H)[None, :] > 0)).any(1)
    t0[fuera], t1[fuera] = 1.0, 0.0
    return t0, t1


def intervalo(fig, O, D):
    """Rayos O + t·D (D: (M,3)) contra el SÓLIDO de una figura: tramo [t0, t1] que va por dentro (t0 > t1 = no la
    toca). [CÁLCULO]"""
    q0 = fig.R.T @ (np.asarray(O, float) - fig.c)
    qd = np.asarray(D, float) @ fig.R
    M = len(qd)
    if fig.tipo == "caja":
        h = np.asarray(fig.tam, float) / 2
        t0, t1 = np.full(M, -np.inf), np.full(M, np.inf)
        for k in range(3):
            dk = qd[:, k]
            par = np.abs(dk) < 1e-15
            ta = (-h[k] - q0[k]) / np.where(par, 1, dk)
            tb = (h[k] - q0[k]) / np.where(par, 1, dk)
            t0 = np.where(par, t0, np.maximum(t0, np.minimum(ta, tb)))
            t1 = np.where(par, t1, np.minimum(t1, np.maximum(ta, tb)))
            if abs(q0[k]) > h[k]:
                t0[par], t1[par] = 1.0, 0.0
        return t0, t1
    if fig.tipo == "pelota":
        r = fig.tam[0] / 2
        a = (qd * qd).sum(1)
        b = 2 * qd @ q0
        c = q0 @ q0 - r * r
        disc = b * b - 4 * a * c
        s = np.sqrt(np.maximum(disc, 0))
        t0, t1 = (-b - s) / (2 * a), (-b + s) / (2 * a)
        t0[disc < 0], t1[disc < 0] = 1.0, 0.0
        return t0, t1
    if fig.tipo == "cilindro":
        r, hh = fig.tam[0] / 2, fig.tam[1] / 2
        a = qd[:, 0] ** 2 + qd[:, 2] ** 2
        b = 2 * (q0[0] * qd[:, 0] + q0[2] * qd[:, 2])
        c = q0[0] ** 2 + q0[2] ** 2 - r * r
        disc = b * b - 4 * a * c
        s = np.sqrt(np.maximum(disc, 0))
        aa = np.where(a < 1e-15, 1, a)
        t0, t1 = (-b - s) / (2 * aa), (-b + s) / (2 * aa)
        quieto = a < 1e-15
        t0[quieto] = np.where(c <= 0, -np.inf, 1.0)
        t1[quieto] = np.where(c <= 0, np.inf, 0.0)
        t0[(disc < 0) & ~quieto], t1[(disc < 0) & ~quieto] = 1.0, 0.0
        dy = qd[:, 1]
        par = np.abs(dy) < 1e-15
        ta = (-hh - q0[1]) / np.where(par, 1, dy)
        tb = (hh - q0[1]) / np.where(par, 1, dy)
        t0 = np.where(par, t0, np.maximum(t0, np.minimum(ta, tb)))
        t1 = np.where(par, t1, np.minimum(t1, np.maximum(ta, tb)))
        if abs(q0[1]) > hh:
            t0[par], t1[par] = 1.0, 0.0
        return t0, t1
    N, H = _planos_piramide(fig) if fig.tipo == "piramide" else _planos_cono(fig)
    return _intervalo_planos(q0, qd, N, H)


def cuanto_adentro(P3, cam, otras, eps=2e-4):
    """Para cada punto: qué fracción del camino cámara -> punto va por DENTRO de alguna otra figura."""
    O = cam.posicion
    D = np.asarray(P3, float) - O
    largo = np.zeros(len(D))
    for f in otras:
        t0, t1 = intervalo(f, O, D)
        largo = np.maximum(largo, np.minimum(t1, 1 - eps) - np.maximum(t0, 1e-6))
    return largo


ROCE = 2e-4    # un rayo que solo roza la orilla (menos de 0,02 % del camino, ~0,2 px) no tapa [DECISIÓN DE DISEÑO]


def tapados(P3, cam, otras):
    """True en cada punto que queda detrás de alguna OTRA figura (el rayo de la cámara al punto la atraviesa)."""
    return cuanto_adentro(P3, cam, otras) > ROCE


def _denso3(L, n=72):
    if len(L.P3) == 2:
        return np.linspace(L.P3[0], L.P3[1], n)
    return L.P3


def _corridas(m):
    return e3._tramos(np.asarray(m, bool))


def _rehacer(L, P3, cam, recta):
    if recta:
        P3 = np.stack([P3[0], P3[-1]])
    return e3.Linea(L.tipo, L.sub, cam.proyectar(P3), P3, cerrada=False, direccion3d=L.direccion3d,
                    extra=dict(L.extra))


def _quitar(L, quitar, cam, min_frac=0.0, cerrada=False):
    """Deja solo los tramos de L donde quitar es False (junta el tramo que cruza el inicio si L es cerrada)."""
    P3 = _denso3(L)
    recta = len(L.P3) == 2
    if not quitar.any():
        return [L]
    if quitar.all():
        return []
    out = []
    keep = ~quitar
    tr = _corridas(keep)
    if cerrada and len(tr) > 1 and tr[0][0] == 0 and tr[-1][1] == len(keep) - 1:
        a, b = tr.pop(-1)
        c, d = tr.pop(0)
        idx = [np.concatenate([np.arange(a, b + 1), np.arange(c, d + 1)])]
    else:
        idx = []
    idx += [np.arange(x, y + 1) for x, y in tr]
    for ii in idx:
        if len(ii) >= 2:
            out.append(_rehacer(L, P3[ii], cam, recta))
    return out


def _dist_a_segmentos(X, A, B):
    if len(A) == 0:
        return np.full(len(X), np.inf)
    AB = B - A
    L2 = np.maximum((AB * AB).sum(1), 1e-30)
    out = np.full(len(X), np.inf)
    for a in range(0, len(X), 256):
        Xi = X[a:a + 256]
        t = np.clip(((Xi[:, None, :] - A[None]) * AB[None]).sum(2) / L2[None], 0, 1)
        Pp = A[None] + t[..., None] * AB[None]
        out[a:a + 256] = np.sqrt(((Xi[:, None, :] - Pp) ** 2).sum(2)).min(1)
    return out


def _segmentos(lineas):
    A, B = [], []
    for L in lineas:
        P = _denso3(L, 2) if len(L.P3) == 2 else L.P3
        A.append(P[:-1])
        B.append(P[1:])
    if not A:
        return np.zeros((0, 3)), np.zeros((0, 3))
    return np.concatenate(A), np.concatenate(B)


def lineas_escena(piezas, vista):
    """Las líneas de cada pieza con lo tapado quitado y sin repetir lo compartido. Devuelve lista de
    (pieza, [Linea]) en el orden del guion, ya en px del cuadro. [CÁLCULO]"""
    cam = vista.cam
    crudas = [e3.lineas_de(f, cam) for f in vista.figs]
    # a) lo que tapa una pieza a otra (solo el contorno; la construcción es "transparente", como en un boceto)
    vis = []
    for i, Ls in enumerate(crudas):
        otras = [f for j, f in enumerate(vista.figs) if j != i]
        nuevas = []
        for L in Ls:
            if L.tipo != "contorno" or not otras:
                nuevas.append(L)
                continue
            tap = tapados(_denso3(L), cam, otras)
            nuevas += _quitar(L, tap, cam, cerrada=L.cerrada)
        vis.append(nuevas)
    # b) no repetir: lo que coincide con una línea del mismo tipo de una pieza anterior se quita (si es un tramo
    #    largo; un punto de contacto, como la punta de la pirámide con la pelota, no cuenta)
    tol = 1e-3 * vista.radio
    largo_min = 0.03 * vista.radio
    hechas = {"contorno": [], "construccion": []}
    out = []
    for i, Ls in enumerate(vis):
        nuevas = []
        for L in Ls:
            if L.tipo not in hechas or not hechas[L.tipo]:
                nuevas.append(L)
                continue
            A, B = _segmentos(hechas[L.tipo])
            P3 = _denso3(L)
            rep = _dist_a_segmentos(P3, A, B) < tol
            if rep.any():
                s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P3, axis=0), axis=1))])
                for a, b in _corridas(rep):
                    if s[b] - s[a] < largo_min:
                        rep[a:b + 1] = False
            nuevas += _quitar(L, rep, cam, cerrada=L.cerrada)
        for L in nuevas:
            if L.tipo in hechas:
                hechas[L.tipo].append(L)
        out.append(nuevas)
    for Ls in out:
        for L in Ls:
            L.P = L.P * vista.esc + vista.desp
    return list(zip(piezas, out))


# ============================================================================= 4) ordenar los trazos (3D)
def _semilla(*cosas):
    return int(hashlib.md5("|".join(map(str, cosas)).encode()).hexdigest()[:8], 16)


def planear_escena(por_pieza, semilla):
    """Como e3.Planeador.planear, pero para varias piezas en una hoja: primero la CONSTRUCCIÓN de todas (en el orden
    del guion), luego el CONTORNO de todas. La pluma sigue de una pieza a la otra. Cada grupo (pieza, línea) usa su
    propia semilla fija, para que en una vuelta las mismas líneas se tracen parecido de un cuadro al siguiente.
    El orden "construcción primero" es [MEDIDO OpenSketch, T13]; lo demás es [DECISIÓN DE DISEÑO]."""
    todo = [L.P for _, Ls in por_pieza for L in Ls if L.tipo != "construccion"]
    if not todo:
        return [], 1.0
    todo = np.concatenate(todo)
    lado = float(max(todo.max(0) - todo.min(0)))
    lienzo = lado / e3.FIGURA_EN_LIENZO
    pl = e3.Planeador(semilla=semilla)
    trazos, pluma = [], None
    for fase in ("construccion", "contorno"):
        for p, Ls in por_pieza:
            for tipo, sub in e3.Planeador.ORDEN[p.figura]:
                if tipo != fase:
                    continue
                grupo = [L for L in Ls if L.tipo == tipo and L.sub == sub]
                if not grupo:
                    continue
                rng = pl.rng = np.random.default_rng(_semilla(semilla, p.nombre, tipo, sub))
                piezas = []
                for L in grupo:
                    if tipo == "construccion":
                        if L.cerrada:
                            q = e3.HABITOS["vueltas_elipse_construccion"]
                            v = e3._sortear_lognormal(rng, q["p25"], q["mediana"], q["p75"], lo=1.05, hi=3.0)
                            piezas.append(("elipse", L, v))
                        else:
                            piezas.append(("recta", L, None))
                    else:
                        piezas.append(("arco_cerrado" if L.cerrada else "abierta", L, None))
                quedan = list(range(len(piezas)))
                while quedan:
                    if pluma is None:
                        k = quedan[int(np.argmax([e3._largo(piezas[i][1].P) for i in quedan]))]
                    else:
                        k = min(quedan, key=lambda i: pl._dist(piezas[i][1].P, pluma) / lado
                                + 0.15 * rng.standard_normal())
                    quedan.remove(k)
                    forma, L, v = piezas[k]
                    for t in pl._piezas_a_trazos(forma, L, v, pluma, lado, lienzo, tipo):
                        t.pausa_ms = e3._pausa(rng) if trazos else 0.0
                        t.pieza = p.nombre
                        trazos.append(t)
                        pluma = t.guia[-1]
    return trazos, lado


# ============================================================================= 2D: acomodar en el papel
def figura_2d(p, n_circ=256):
    """Contorno exacto de una pieza 2D en unidades de la escena (y hacia arriba), cerrado."""
    cx, cy = p.base[0], p.base[1] + p.alto / 2
    a, h = p.ancho / 2, p.alto / 2
    if p.figura in ("rectangulo", "cuadrado"):
        V = [(-a, -h), (a, -h), (a, h), (-a, h), (-a, -h)]
    elif p.figura == "triangulo":
        V = [(-a, -h), (a, -h), (0, h), (-a, -h)]
    else:
        th = np.linspace(0, 2 * np.pi, n_circ)
        V = np.column_stack([a * np.cos(th), a * np.sin(th)])
    return np.asarray(V, float) + [cx, cy]


CAT_QD = {"rectangulo": "square", "cuadrado": "square", "triangulo": "triangle", "circulo": "circle"}
FASE_QD = {"square": np.pi / 4, "triangle": np.pi / 2}


def plan_2d(piezas, semilla, lado_px, llenar=0.80):
    """Cada pieza con el ORDEN, la DIRECCIÓN y el CIERRE de una persona real de Quick, Draw! (trazo_figuras.py) sobre
    la figura EXACTA del guion. Lo que repite una línea de una pieza anterior (la base del triángulo sobre el
    rectángulo) no se traza otra vez. Devuelve (trazos, lineas_exactas_px, lado_escena_px)."""
    import trazo_figuras as tf
    tfp = tf.Planeador()
    rng = np.random.default_rng(semilla)
    exactas = [figura_2d(p) for p in piezas]
    todo = np.concatenate(exactas)
    lo, hi = todo.min(0), todo.max(0)
    esc = lado_px * llenar / float(max(hi - lo))
    c = (lo + hi) / 2
    a_px = lambda Q: np.column_stack([lado_px / 2 + (Q[:, 0] - c[0]) * esc, lado_px / 2 - (Q[:, 1] - c[1]) * esc])
    exactas_px = [a_px(E) for E in exactas]
    lineas = [e3.Linea("contorno", p.figura, E, cerrada=True) for p, E in zip(piezas, exactas_px)]
    lado = float(max(hi - lo) * esc)
    trazos = []
    for i, p in enumerate(piezas):
        cat = CAT_QD[p.figura]
        plan = copy.deepcopy(tfp.por_cat[cat][rng.integers(len(tfp.por_cat[cat]))])
        s = max(p.ancho, p.alto)
        plan["ancho"], plan["alto"] = p.ancho / s, p.alto / s
        if cat in FASE_QD:
            plan["fase"] = FASE_QD[cat]
        P = tf.figura_ideal(cat, plan, rng)               # y hacia abajo, centrada
        Q, ang, _ = tf.por_angulo(P)
        ccx, ccy = p.base[0], p.base[1] + p.alto / 2
        A, B = [], []
        for E in exactas_px[:i]:
            A.append(E[:-1])
            B.append(E[1:])
        for j, t in enumerate(plan["trazos"]):
            G = tf.tramo(Q, ang, t["th0"], t["dth"], rng) * s
            G = np.column_stack([lado_px / 2 + (G[:, 0] + ccx - c[0]) * esc, lado_px / 2 + G[:, 1] * esc
                                 - (ccy - c[1]) * esc])
            largo = e3._largo(G)
            vel = largo / max(t.get("dur_ms", 1500.0) / 1000.0, 0.15)     # la velocidad de esa persona
            if j:
                pausa = float(t.get("pausa_ms", 0.0))                       # su pausa entre trazos
            else:   # entre una pieza y la siguiente: pausa de Quick, Draw! [MEDIDO] + 0,4 s de "pensar" [DECISIÓN]
                pausa = float(np.interp(rng.uniform(.05, .95), [.05, .25, .5, .75, .95],
                                        [135, 296, 451, 738, 1445])) + 400.0
            partes = [G]
            if A:
                d = _dist2d(G, np.concatenate(A), np.concatenate(B))
                rep = d < 1.6
                s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(G, axis=0).T))])
                for a, b in _corridas(rep):
                    if s_[b] - s_[a] < 0.03 * lado:
                        rep[a:b + 1] = False
                partes = [G[x:y + 1] for x, y in _corridas(~rep) if s_[y] - s_[x] >= 0.02 * lado]
            for k, Gp in enumerate(partes):
                if not trazos:
                    pz = 0.0
                elif k == 0:
                    pz = pausa
                else:                 # levantar el lápiz donde se saltó la línea repetida [DECISIÓN DE DISEÑO]
                    pz = float(rng.uniform(150, 450))
                tr = e3.Trazo(Gp, "contorno", p.figura, e3.HABITOS["presion_contorno"] * rng.uniform(.9, 1.1), vel, pz)
                tr.pieza = p.nombre
                trazos.append(tr)
    return trazos, lineas, lado


def _dist2d(X, A, B):
    AB = B - A
    L2 = np.maximum((AB * AB).sum(1), 1e-30)
    out = np.full(len(X), np.inf)
    for a in range(0, len(X), 512):
        Xi = X[a:a + 512]
        t = np.clip(((Xi[:, None, :] - A[None]) * AB[None]).sum(2) / L2[None], 0, 1)
        Pp = A[None] + t[..., None] * AB[None]
        out[a:a + 512] = np.sqrt(((Xi[:, None, :] - Pp) ** 2).sum(2)).min(1)
    return out


# ============================================================================= 5) la mano
class Taller:
    """Carga UNA vez lo que se necesita para dibujar (la mano, los hábitos de los diseñadores) y lo reusa."""

    def __init__(self, modo):
        self.modo = modo
        self.modelo_dur = None
        self.calcomanias = None
        if modo == "3d":
            sys.path.insert(0, DIR_N4)
            import comun as cm
            self.cm = cm
            cm.usar_planeador_v2()
            cm.V2["prob_repaso"] = 0.85          # [MEDIDO] elipse_caja/medir_repasos.json (como T16)
            h = self._habitos(cm)
            e3.HABITOS["pausa_ms"] = h["pausa_ms"]
            self.modelo_dur = h["modelo_duracion"]
            from trazo_mano_v14 import ManoV14
            self.dib = e3.Dibujante(semilla=0)
            self.dib.mano = ManoV14(ruta=MANO_3D)
            self.mano = "v15 c3 (diseñadores, OpenSketch)"
        else:
            self.dib = e3.Dibujante(semilla=0)
            self.mano = "v12 (Quick, Draw!)"

    @staticmethod
    def _habitos(cm):
        """Pausas y duraciones de los diseñadores de la referencia de T15 (se miden una vez y se guardan)."""
        if os.path.exists(HABITOS_3D):
            with open(HABITOS_3D, encoding="utf-8") as f:
                return json.load(f)
        ref_b = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
        ref = cm.RefOS([b["trazos"] for b in ref_b])
        h = dict(_fuente="OpenSketch (Gryaditskaya et al. 2019), personas de REFERENCIA de T15; medido con "
                         "comun.usar_pausas_disenadores y comun.modelo_duracion [MEDIDO]",
                 pausa_ms=cm.usar_pausas_disenadores(ref), modelo_duracion=cm.modelo_duracion(ref_b))
        os.makedirs(DIR_DIRECTOR, exist_ok=True)
        with open(HABITOS_3D, "w", encoding="utf-8") as f:
            json.dump(h, f, ensure_ascii=False, indent=1)
        return h

    def dibujar(self, trazos, lado, semilla):
        self.dib.semilla = semilla
        dibujo = self.dib.dibujar(trazos, lado)
        for d, t in zip(dibujo, trazos):
            d["pieza"] = getattr(t, "pieza", "")
        if self.modelo_dur is not None:
            self.cm.ajustar_duraciones(dibujo, self.modelo_dur, np.random.default_rng(semilla + 77))
        return dibujo, dict(self.dib.ultimo)


def medir_forma(dibujo, lineas, lado):
    """Qué tan lejos queda lo que trazó la mano del contorno exacto: media y p95 en % del tamaño de la escena."""
    C = [L.P for L in lineas if L.tipo == "contorno"]
    if not C:
        return {}
    A = np.concatenate([P[:-1] for P in C])
    B = np.concatenate([P[1:] for P in C])
    X = np.concatenate([d["xy_t"][:, :2] for d in dibujo if d["tipo"] == "contorno"])
    dd = _dist2d(X, A, B)
    return dict(forma_media_pct=round(100 * float(dd.mean()) / lado, 3),
                forma_p95_pct=round(100 * float(np.percentile(dd, 95)) / lado, 3))


# ============================================================================= calcomanías
def preparar_calcomanias(marcas, taller, semilla):
    """La mano dibuja en el plano de la cara una vez por guion. Las vistas reutilizan esos puntos, presión y tiempo."""
    clave = (marcas, semilla)
    if taller.calcomanias is not None and taller.calcomanias[0] == clave:
        return taller.calcomanias[1]
    salida = []
    for i, marca in enumerate(marcas):
        alto_ref = 180.0
        guias = [np.asarray(p) * alto_ref * [1, -1] for p in marca["trazos"]]
        plan = []
        for j, guia in enumerate(guias):
            rng = np.random.default_rng(_semilla(semilla, "presion", i, j))
            presion = e3.HABITOS["presion_contorno"] * rng.uniform(.90, 1.07)
            plan.append(e3.Trazo(guia, "contorno", "calcomania", presion, 210.0, 90.0))
        dibujo = []
        for j, trazo in enumerate(plan):
            sem_trazo = _semilla(semilla, "calcomania", i, j)
            for largo_normalizado in (.85, 1.45):
                lado = e3._largo(trazo.guia) / (taller.dib.ESCALA_REL * largo_normalizado)
                taller.dib.semilla = sem_trazo
                resultado, = taller.dib.dibujar([trazo], lado)
                if resultado["por_la_mano"]:
                    break
            if not resultado["por_la_mano"]:
                raise ErrorGuion(f"La mano no pudo seguir el trazo {j + 1} de la calcomanía {i + 1}. Ajusta su guía.")
            dibujo.append(resultado)
        taller.cm.ajustar_duraciones(dibujo, taller.modelo_dur, np.random.default_rng(_semilla(semilla, i)))
        trazos = []
        for d in dibujo:
            puntos = d["xy_t"].astype(float)
            uv = np.asarray(marca["centro"]) + puntos[:, :2] / alto_ref * [1, -1] * np.asarray(marca["tam"])
            curva = e3.curva(uv, sub=4)
            tiempo = np.interp(np.linspace(0, 1, len(curva)), np.linspace(0, 1, len(puntos)), puntos[:, 2])
            trazos.append(dict(uv=uv, curva=curva, tiempo=tiempo, **d))
        salida.append(dict(pieza=marca["pieza"], cara=marca["cara"], trazos=trazos))
    taller.calcomanias = clave, salida
    return salida


@dataclass
class Cara:
    origen: np.ndarray
    normal: np.ndarray
    u: np.ndarray
    v: np.ndarray
    ancho: float
    alto: float

    def puntos(self, uv):
        return self.origen + uv[:, :1] * self.ancho * self.u + uv[:, 1:2] * self.alto * self.v


def cara_caja(fig, nombre):
    n, u, v = np.asarray(CARAS_CAJA[nombre], float)
    dimensiones = np.asarray(fig.tam)
    return Cara(fig.mundo(n * dimensiones / 2), fig.R @ n, fig.R @ u, fig.R @ v,
                float(np.abs(u) @ dimensiones), float(np.abs(v) @ dimensiones))


@dataclass
class MarcaEnVista:
    vista: Vista
    cara: Cara
    otras: list
    trazos: list

    @property
    def distancia_al_plano(self):
        return float((self.vista.cam.posicion - self.cara.origen) @ self.cara.normal)

    @property
    def orientacion(self):
        d = self.distancia_al_plano
        if abs(d) <= TOL_CANTO:
            return "canto"
        return "frente" if d > 0 else "espaldas"

    def proyectar(self, uv):
        return self.vista.cam.proyectar(self.cara.puntos(uv)) * self.vista.esc + self.vista.desp

    def clasificar(self, xy):
        """Rayos pantalla -> plano de la marca. Devuelve (dentro de la cara, visible)."""
        if self.orientacion == "canto":
            return np.zeros(len(xy), bool), np.zeros(len(xy), bool)
        vista = self.vista
        cara = self.cara
        cam = vista.cam
        papel = (xy - vista.desp) / (vista.esc * cam.focal)
        rayos = np.column_stack((papel[:, 0], -papel[:, 1], np.ones(len(papel)))) @ cam.R
        prod = rayos @ cara.normal
        t = np.divide(-self.distancia_al_plano, prod, out=np.zeros(len(xy)), where=np.abs(prod) > 1e-15)
        centro = cam.posicion - cara.origen + t[:, None] * rayos
        dentro = ((t > 0) & (np.abs(centro @ cara.u) <= cara.ancho / 2 + TOL_CANTO)
                  & (np.abs(centro @ cara.v) <= cara.alto / 2 + TOL_CANTO))
        if self.orientacion == "espaldas":
            return dentro, np.zeros(len(xy), bool)
        libres = dentro.copy()
        idx = np.flatnonzero(dentro)
        if len(idx):
            hacia_marca = rayos[idx] * t[idx, None]
            for f in self.otras:
                entrada, salida = intervalo(f, cam.posicion, hacia_marca)
                # La propia caja solo tapa por orientación. Otra pieza tapa si el rayo la atraviesa antes.
                tapa = np.minimum(salida, 1 - TOL_CANTO) > np.maximum(entrada, TOL_CANTO)
                libres[idx[tapa]] = False
        return dentro, libres


def situar_calcomanias(marcas, piezas, vista):
    indices = {p.nombre: i for i, p in enumerate(piezas)}
    salida = []
    for marca in marcas:
        i = indices[marca["pieza"]]
        cara = cara_caja(vista.figs[i], marca["cara"])
        otras = [f for j, f in enumerate(vista.figs) if j != i]
        salida.append(MarcaEnVista(vista, cara, otras, marca["trazos"]))
    return salida


def muestras_calcomania(puntos, lado_px):
    """Incluye todos los vértices y deja como máximo 1 px entre muestras."""
    segmentos = np.diff(puntos, axis=0)
    pasos = np.maximum(1, np.ceil(np.linalg.norm(segmentos, axis=1))).astype(int)
    if pasos.sum() > 32 * lado_px:
        raise ValueError("Trazo proyectado demasiado largo para auditar en este lienzo.")
    muestras = [a + np.arange(n)[:, None] * d / n for a, d, n in zip(puntos, segmentos, pasos)]
    return np.vstack([*muestras, puntos[-1:]])


def pintar_calcomanias(marcas, lado_px, ss, grosor, hasta_ms=None, construccion=False):
    """Dos capas de opacidad. La máscara recorta también el ancho del pincel antes del antialias."""
    from PIL import Image, ImageChops, ImageDraw

    tam = lado_px * ss
    firme = Image.new("L", (tam, tam))
    tenue = Image.new("L", (tam, tam))
    for marca in marcas:
        orientacion = marca.orientacion
        if orientacion == "canto" or (orientacion == "espaldas" and not construccion):
            continue
        pincel = Image.new("L", (tam, tam))
        dr = ImageDraw.Draw(pincel)
        t0 = 0.0
        for trazo in marca.trazos:
            t0 += trazo["pausa_ms"]
            puntos = marca.proyectar(trazo["curva"]) * ss
            grosor_base = grosor * trazo["presion"] / e3.HABITOS["presion_contorno"]
            s = np.linspace(0, 1, len(puntos))
            afina = np.clip(np.minimum(s, 1 - s) / .12, .25, 1) ** .6
            for i in range(1, len(puntos)):
                if hasta_ms is not None and t0 + trazo["tiempo"][i] > hasta_ms:
                    break
                dr.line((tuple(puntos[i - 1]), tuple(puntos[i])), fill=255,
                        width=max(1, round(grosor_base * afina[i] * ss)))
            t0 += float(trazo["tiempo"][-1])
        pix = np.asarray(pincel)
        yy, xx = np.nonzero(pix)
        dentro, visible = marca.clasificar(np.column_stack((xx + .5, yy + .5)) / ss)
        alpha = np.zeros_like(pix)
        alpha[yy[visible], xx[visible]] = 255
        firme = ImageChops.lighter(firme, Image.fromarray(alpha))
        if construccion:
            alpha = np.zeros_like(pix)
            oculto = dentro & ~visible
            alpha[yy[oculto], xx[oculto]] = 72
            tenue = ImageChops.lighter(tenue, Image.fromarray(alpha))
    tam_final = (lado_px, lado_px)
    return firme.resize(tam_final, Image.Resampling.BOX), tenue.resize(tam_final, Image.Resampling.BOX)


# ============================================================================= todo junto
def dibujar_guion(guion, lado_px=720, camara=None, taller=None, semilla=None):
    """guion (dict o JSON) -> dict(dibujo, lineas, guion, avisos, medidas). camara: para pisar la del guion."""
    limpio, piezas, avisos = leer_guion(guion)
    sem = limpio["semilla"] if semilla is None else semilla
    taller = taller or Taller(limpio["modo"])
    t0 = time.time()
    marcas = []
    if limpio["modo"] == "3d":
        cam = dict(limpio["camara"], **(camara or {}))
        vista = mirar(piezas, cam, lado_px)
        por_pieza = lineas_escena(piezas, vista)
        trazos, lado = planear_escena(por_pieza, sem)
        lineas = [L for _, Ls in por_pieza for L in Ls]
        if limpio.get("calcomanias"):
            preparadas = preparar_calcomanias(limpio["calcomanias"], taller, sem)
            marcas = situar_calcomanias(preparadas, piezas, vista)
    else:
        cam = None
        trazos, lineas, lado = plan_2d(piezas, sem, lado_px)
    dibujo, info = taller.dibujar(trazos, lado, sem + 5000)
    med = dict(mano=taller.mano, **info, **medir_forma(dibujo, lineas, lado),
               segundos=round(time.time() - t0, 1),
               tiempo_de_dibujo_s=round(sum(d["pausa_ms"] + float(d["xy_t"][-1, 2]) for d in dibujo) / 1000, 1))
    return dict(dibujo=dibujo, lineas=lineas, guion=limpio, avisos=avisos, medidas=med, camara=cam, lado=lado,
                taller=taller, marcas=marcas)


def _fuente(t):
    from PIL import ImageFont
    for n in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(n, t)
        except OSError:
            pass
    return ImageFont.load_default()


def pintar_cuadro(r, lado_px=720, ss=2, grosor=2.4, hasta_ms=None, guia=False, texto=None, construccion=False,
                  color_calcomania=(25, 25, 30)):
    """El dibujo de la mano (y, si se pide, la guía exacta en gris debajo), con sobremuestreo para que la línea no
    salga dentada."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (lado_px * ss, lado_px * ss), (255, 255, 255))
    dr = ImageDraw.Draw(im)
    if guia:
        e3.pintar_guia(dr, r["lineas"], zoom=ss)
    e3.pintar(dr, r["dibujo"], zoom=ss, grosor=grosor, hasta_ms=hasta_ms)
    im = im.resize((lado_px, lado_px), Image.LANCZOS)
    if r.get("marcas"):
        inicio = None if hasta_ms is None else hasta_ms - _tiempo_total(r["dibujo"])
        firme, tenue = pintar_calcomanias(r["marcas"], lado_px, ss, grosor, inicio, construccion)
        im.paste(color_calcomania, mask=tenue)
        im.paste(color_calcomania, mask=firme)
    if texto:
        ImageDraw.Draw(im).text((12, lado_px - 26), texto, fill=(130, 130, 130), font=_fuente(16))
    return im


def gif_proceso(r, ruta, lado_px=480, cuadros=60, ms=80, construccion=False):
    """GIF del dibujo haciéndose trazo por trazo (tiempo comprimido)."""
    total = _tiempo_total(r["dibujo"]) + max((_tiempo_total(m.trazos) for m in r.get("marcas", [])), default=0)
    ims = [pintar_cuadro(r, lado_px, hasta_ms=total * (k + 1) / cuadros, construccion=construccion)
           for k in range(cuadros)]
    ims += [ims[-1]] * 15
    ims[0].save(ruta, save_all=True, append_images=ims[1:], duration=ms, loop=0)


# ============================================================================= la vuelta (video)
def _suave(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def camino_vuelta(v0=0.0, alto_bajo=12.0, alto_alto=55.0, cenital=89.0, paso=5.0):
    """Cámara: (A) vuelta entera a la altura baja; (B) sube mientras sigue girando; (C) vuelta entera desde arriba;
    (D) sube hasta casi encima (cenital). Un dibujo nuevo cada 5° [DECISIÓN DE DISEÑO]."""
    cam, v = [], v0
    for _ in range(int(360 / paso)):
        cam.append(("vuelta a la altura", v, alto_bajo))
        v += paso
    n = 24
    for i in range(n):
        cam.append(("subiendo", v, alto_bajo + (alto_alto - alto_bajo) * _suave((i + 1) / n)))
        v += paso
    for _ in range(int(360 / paso)):
        cam.append(("vuelta desde arriba", v, alto_alto))
        v += paso
    n = 20
    for i in range(n):
        cam.append(("hasta arriba", v, alto_alto + (cenital - alto_alto) * _suave((i + 1) / n)))
        v += paso * (1 - (i + 1) / n)
    return cam


def _solo_contorno(r):
    return dict(r, dibujo=[d for d in r["dibujo"] if d["tipo"] == "contorno"])


def _tiempo_total(dibujo):
    return sum(d["pausa_ms"] + float(d["xy_t"][-1, 2]) for d in dibujo)


def pintar_perfecto(r, lado_px=720, ss=2, grosor=2.4, frac=None, texto=None, con_construccion=False):
    """LÍNEAS PERFECTAS: el contorno exacto que calcula el cerebro de la forma, sin la mano (grosor parejo, sin
    temblor, sin pasarse de la esquina). Es "el dibujo de computadora" para comparar con el de la mano.
    frac (0–1): cuánto del largo total ya apareció, en el orden de las piezas del guion (para la entrada)."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (lado_px * ss, lado_px * ss), (255, 255, 255))
    dr = ImageDraw.Draw(im)
    Ls = [L for L in r["lineas"] if L.tipo == "contorno" or (con_construccion and L.tipo == "construccion")]
    total = sum(e3._largo(L.P) for L in Ls)
    limite = None if frac is None else frac * total
    w = max(1, int(round(grosor * ss)))
    acc = 0.0
    for L in Ls:
        P = np.asarray(L.P, float)
        largo = e3._largo(P)
        if limite is not None:
            if acc >= limite:
                break
            if acc + largo > limite:          # recortar la línea a lo que ya "apareció"
                s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
                q = np.linspace(0, limite - acc, max(2, int(len(P) * (limite - acc) / max(largo, 1e-9)) + 2))
                P = np.column_stack([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])])
            acc += largo
        col = (25, 25, 30) if L.tipo == "contorno" else (150, 170, 210)
        ww = w if L.tipo == "contorno" else max(1, w // 2)
        pts = [tuple(p * ss) for p in P]
        dr.line(pts, fill=col, width=ww, joint="curve")
        for p in (pts[0], pts[-1]):                   # puntas redondas
            dr.ellipse([p[0] - ww / 2, p[1] - ww / 2, p[0] + ww / 2, p[1] + ww / 2], fill=col)
    im = im.resize((lado_px, lado_px), Image.LANCZOS)
    if texto:
        ImageDraw.Draw(im).text((12, lado_px - 26), texto, fill=(130, 130, 130), font=_fuente(16))
    return im


# estilo: (carpeta de cuadros, video, título arriba, texto de la entrada)
ESTILOS = {
    "mano": ("cuadros", "vuelta.mp4", None, "la mano dibuja la primera vista (tiempo comprimido)"),
    "mano_contorno": ("cuadros_mano_contorno", "vuelta_solo_contorno.mp4", "a mano: solo el contorno",
                      "la mano dibuja la primera vista (tiempo comprimido)"),
    "perfecta": ("cuadros_perfecta", "vuelta_perfecta.mp4", "líneas perfectas: cálculo, sin la mano",
                 "las líneas exactas aparecen (sin la mano)"),
}


def _pintar_estilo(estilo, r, lado_px, texto, avance=None, construccion=False):
    """avance (0–1) = cuánto de la primera vista ya se dibujó (solo en la entrada)."""
    if estilo == "perfecta":
        im = pintar_perfecto(r, lado_px, frac=avance, texto=texto)
    else:
        rr = _solo_contorno(r) if estilo == "mano_contorno" else r
        duracion_marcas = max((_tiempo_total(m.trazos) for m in rr.get("marcas", [])), default=0)
        hasta = None if avance is None else (_tiempo_total(rr["dibujo"]) + duracion_marcas) * avance
        im = pintar_cuadro(rr, lado_px, hasta_ms=hasta, texto=texto, construccion=construccion and estilo == "mano")
    titulo = ESTILOS[estilo][2]
    if titulo:
        from PIL import ImageDraw
        ImageDraw.Draw(im).text((12, 10), titulo, fill=(90, 90, 90), font=_fuente(20))
    return im


def hacer_vuelta(guion, carpeta, lado_px=720, fps=12, intro_s=5.0, solo=None, estilos=("mano",), construccion=False):
    """Cada cuadro es un dibujo NUEVO de la mano hecho desde la construcción vista con la cámara de ese cuadro
    (nada se calca de un cuadro a otro). Con varios estilos, el MISMO dibujo de cada cuadro se pinta de varias
    formas: "mano" (construcción + contorno), "mano_contorno" (solo el contorno de la mano) y "perfecta" (las
    líneas exactas, sin la mano). Por estilo guarda su carpeta de cuadros, su tira y su video (12 dibujos por
    segundo, "en dos" como el anime [DECISIÓN DE DISEÑO]); si hay "mano_contorno" y "perfecta", también
    comparacion.mp4 (las dos lado a lado)."""
    from PIL import Image
    for e in estilos:
        if e not in ESTILOS:
            raise ValueError(f"estilo desconocido: {e} (hay: {', '.join(ESTILOS)})")
        os.makedirs(os.path.join(carpeta, ESTILOS[e][0]), exist_ok=True)
    limpio, _, _ = leer_guion(guion)
    taller = Taller(limpio["modo"])
    camino = camino_vuelta(v0=limpio["camara"]["vuelta"], alto_bajo=limpio["camara"]["altura"])
    if solo:
        camino = [camino[i] for i in solo]
    filas, k = [], 0
    t0 = time.time()
    n_intro = int(intro_s * fps)
    ultimos = {}

    def guardar(e, im, k):
        im.save(os.path.join(carpeta, ESTILOS[e][0], f"c{k:04d}.png"))
        ultimos[e] = im

    for i, (fase, v, h) in enumerate(camino):
        r = dibujar_guion(guion, lado_px, camara=dict(vuelta=v, altura=h), taller=taller)
        if i == 0:
            for j in range(n_intro):
                for e in estilos:
                    guardar(e, _pintar_estilo(e, r, lado_px, ESTILOS[e][3], avance=(j + 1) / n_intro,
                                             construccion=construccion), k)
                k += 1
        for e in estilos:
            guardar(e, _pintar_estilo(e, r, lado_px, f"{fase}:  vuelta {v % 360:5.1f}°   altura {h:4.1f}°",
                                     construccion=construccion), k)
        k += 1
        m = r["medidas"]
        filas.append(dict(cuadro=i, fase=fase, vuelta=round(v % 360, 2), altura=round(h, 2), **{
            x: m.get(x) for x in ("trazos", "por_la_mano", "de_un_toque", "forma_media_pct", "forma_p95_pct",
                                  "segundos")}))
        print(f"[vuelta] {i + 1}/{len(camino)} {fase} v={v % 360:.0f} h={h:.0f} trazos={m['trazos']} "
              f"forma={m.get('forma_media_pct')}% ({m['segundos']} s)", flush=True)
    for _ in range(int(1.5 * fps)):                         # se queda quieta al final
        for e in estilos:
            guardar(e, ultimos[e], k)
        k += 1
    elegir = np.linspace(0, len(camino) - 1, 8).round().astype(int)
    videos = {}
    for e in estilos:
        dcu, nom_video = ESTILOS[e][0], ESTILOS[e][1]
        tira = Image.new("RGB", (4 * 360, 2 * 360), (255, 255, 255))
        for j, c in enumerate(elegir):
            im = Image.open(os.path.join(carpeta, dcu, f"c{n_intro + c:04d}.png")).resize((360, 360), Image.LANCZOS)
            tira.paste(im, ((j % 4) * 360, (j // 4) * 360))
        tira.save(os.path.join(carpeta, "tira.png" if e == "mano" else f"tira_{e}.png"))
        videos[e] = os.path.join(carpeta, nom_video)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i",
                        os.path.join(carpeta, dcu, "c%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", "18", "-r", "24", videos[e]], check=True)
    if "mano_contorno" in videos and "perfecta" in videos:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", videos["mano_contorno"], "-i", videos["perfecta"],
                        "-filter_complex", "[0:v][1:v]hstack=inputs=2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", "18", os.path.join(carpeta, "comparacion.mp4")], check=True)
    fm = [f["forma_media_pct"] for f in filas if f["forma_media_pct"] is not None]
    res = dict(_como="python -I herramientas/trazo_director_v2.py vuelta <guion> --salida <carpeta> --estilos "
                     + ",".join(estilos),
               guion=limpio, mano=taller.mano, estilos=list(estilos), dibujos=len(filas), cuadros_video=k, fps=fps,
               forma_media_pct=dict(media=round(float(np.mean(fm)), 3), peor=round(float(np.max(fm)), 3)),
               de_un_toque_total=int(sum(f["de_un_toque"] or 0 for f in filas)),
               trazos_total=int(sum(f["trazos"] for f in filas)), minutos=round((time.time() - t0) / 60, 1),
               cuadros=filas)
    nom = "vuelta.json" if tuple(estilos) == ("mano",) else "vuelta_" + "_".join(estilos) + ".json"
    with open(os.path.join(carpeta, nom), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=float)
    return res


# ============================================================================= pedir con palabras (modelo local)
def pedir(texto, modelo="qwen3:14b-24k", intentos=3, url="http://localhost:11434/api/chat"):
    """Un modelo local de Ollama escribe el guion siguiendo GUION.md; el director lo revisa y, si algo está mal, le
    devuelve los errores para que lo corrija. Devuelve (guion, historial)."""
    import urllib.request
    with open(INSTRUCTIVO, encoding="utf-8") as f:
        instr = f.read()
    msgs = [dict(role="system", content=instr + "\n\nResponde SOLO con el JSON del guion, sin explicación."),
            dict(role="user", content=texto)]
    historial = []
    for k in range(intentos):
        cuerpo = dict(model=modelo, messages=msgs, stream=False, format="json", think=False,
                      options=dict(temperature=0.2, num_ctx=8192))
        req = urllib.request.Request(url, data=json.dumps(cuerpo).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as resp:
            out = json.loads(resp.read().decode())
        txt = out["message"]["content"]
        txt = re.sub(r"<think>.*?</think>", "", txt, flags=re.S).strip()
        historial.append(dict(intento=k + 1, respuesta=txt))
        try:
            limpio, _, avisos = leer_guion(txt)
            historial[-1]["avisos"] = avisos
            return json.loads(txt), historial
        except ErrorGuion as e:
            historial[-1]["error"] = str(e)
            msgs += [dict(role="assistant", content=txt),
                     dict(role="user", content=f"El director no puede seguir ese guion:\n{e}\nCorrígelo y responde "
                                               "solo con el JSON.")]
    raise ErrorGuion(f"El modelo no logró un guion válido en {intentos} intentos: {historial[-1].get('error')}")


# ============================================================================= línea de comandos
def _guardar(r, salida, gif=None, guia=False, construccion=False):
    pintar_cuadro(r, 720, guia=guia, construccion=construccion).save(salida)
    if gif:
        gif_proceso(r, gif, lado_px=720 if r.get("marcas") else 480, construccion=construccion)
    info = dict(guion=r["guion"], avisos=r["avisos"], medidas=r["medidas"], camara=r["camara"])
    with open(os.path.splitext(salida)[0] + "_info.json", "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=1, default=float)
    print(json.dumps(dict(avisos=r["avisos"], medidas=r["medidas"]), ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["dibujar", "vuelta", "pedir"])
    ap.add_argument("entrada", help="guion .json (dibujar, vuelta) o el pedido en palabras (pedir)")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--gif", default=None)
    ap.add_argument("--guia", action="store_true", help="pintar la guía exacta en gris debajo")
    ap.add_argument("--construccion", action="store_true", help="pintar tenues las partes ocultas de calcomanías")
    ap.add_argument("--modelo", default="qwen3:14b-24k")
    ap.add_argument("--solo", default=None, help="vuelta: solo estos cuadros (ej. 0,18,36) para probar")
    ap.add_argument("--estilos", default="mano", help="vuelta: mano, mano_contorno, perfecta (separados por coma)")
    a = ap.parse_args()
    import torch
    torch.set_num_threads(6)
    if a.accion == "pedir":
        g, hist = pedir(a.entrada, a.modelo)
        base = os.path.splitext(a.salida)[0]
        with open(base + "_guion.json", "w", encoding="utf-8") as f:
            json.dump(dict(pedido=a.entrada, modelo=a.modelo, guion=g, historial=hist), f, ensure_ascii=False,
                      indent=1)
        _guardar(dibujar_guion(g), a.salida, a.gif, a.guia, a.construccion)
        return
    with open(a.entrada, encoding="utf-8") as f:
        g = json.load(f)
    if a.accion == "dibujar":
        _guardar(dibujar_guion(g), a.salida, a.gif, a.guia, a.construccion)
    else:
        solo = [int(x) for x in a.solo.split(",")] if a.solo else None
        res = hacer_vuelta(g, a.salida, solo=solo, estilos=tuple(a.estilos.split(",")), construccion=a.construccion)
        print(json.dumps({k: v for k, v in res.items() if k != "cuadros"}, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
