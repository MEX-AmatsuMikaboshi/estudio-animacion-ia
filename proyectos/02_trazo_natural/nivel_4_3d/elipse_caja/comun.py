"""T15 · Piezas comunes del nivel 4a (la elipse y la caja). Lo usan desarrollo.py y examen.py.

En sencillo:
  - cargar_opensketch(personas): trazos de diseñadores de OpenSketch en el formato de trazo_naturalidad
    (lado mayor del boceto = 1, tiempo en ms). Solo construcción, ocultas y contorno (ver criterio.md).
  - RefOS(dibujos): una "referencia humana" como la de trazo_naturalidad, pero con diseñadores.
  - escena_elipse / escena_caja: sortean una elipse (un disco en 3D) o una caja de 1 o 2 puntos de fuga.
  - dibujar(...): cerebro de la forma -> planeador -> mano v12 (CPU). Devuelve líneas, plan y dibujo.
  - medir_forma, medir_perspectiva, medir_elipse: las pruebas 1 y 2 de criterio.md.
Todo lo geométrico es [CÁLCULO]; las cifras de sorteo son [DECISIÓN DE DISEÑO].
Datos de diseñadores: Gryaditskaya et al., OpenSketch, ACM ToG 2019, https://repo-sam.inria.fr/d3/OpenSketch/
(licencia [SIN VERIFICAR]: solo medir y entrenar).
"""
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[3]
sys.path.insert(0, str(RAIZ / "herramientas"))
sys.path.insert(0, str(RAIZ / "investigacion" / "14_trazo_natural" / "perspectiva"))
import trazo_espacio3d as e3  # noqa: E402
import trazo_naturalidad as tn  # noqa: E402
import medir_opensketch as mo  # noqa: E402

OS = RAIZ / "proyectos" / "02_trazo_natural" / "datos" / "opensketch"
REFERENCIA = ["Professional1", "Professional2", "Professional3"] + [f"student{i}" for i in range(1, 6)]
CONTROL = ["Professional4", "Professional5", "Professional6"] + [f"student{i}" for i in range(6, 10)]
ETIQUETAS_OK = set(range(0, 21)) | {24, 25}     # construcción, ocultas y contorno (criterio.md)
CELDA = 300

# el planeador no traía la elipse sola: construcción (varias vueltas) y luego contorno (una vuelta firme)
e3.Planeador.ORDEN.setdefault("elipse", [("construccion", "elipse"), ("contorno", "elipse")])


# ============================================================================= diseñadores
def cargar_opensketch(personas, con_etiquetas=False):
    """Lista de dibujos; cada uno, lista de (n,3) x, y (lado mayor = 1, y hacia abajo), t en ms."""
    out = []
    base_j = OS / "sketches_json_first_viewpoint"
    base_e = OS / "sketches_labeling_first_viewpoint"
    for p in personas:
        for obj in sorted((base_j / p).iterdir()) if (base_j / p).exists() else []:
            for vista in ("concept", "presentation"):
                rj = obj / f"view1_{vista}.json"
                re_ = base_e / p / obj.name / f"strokes_lines_types_view1_{vista}.json"
                if not rj.exists() or not re_.exists():
                    continue
                tr, _ = mo.trazos_de(rj, re_)
                if not tr:
                    continue
                tr = [(e, P) for e, P in tr if e in ETIQUETAS_OK and len(P) >= 3]
                if len(tr) < 2:
                    continue
                todo = np.concatenate([P[:, :2] for _, P in tr])
                lo, hi = todo.min(0), todo.max(0)
                esc = max(float((hi - lo).max()), 1e-9)
                c = (lo + hi) / 2
                dib = [np.column_stack([(P[:, :2] - c) / esc, P[:, 3] * 1000.0]) for _, P in tr]
                if con_etiquetas:
                    out.append(dict(persona=p, objeto=obj.name, vista=vista, trazos=dib,
                                    etiquetas=[e for e, _ in tr], escala_px=esc))
                else:
                    out.append(dib)
    return out


class RefOS(tn.Referencia):
    """Referencia de trazo_naturalidad hecha con diseñadores en vez de Quick, Draw!."""

    def __init__(self, dibujos):  # noqa: D401 (no llama al padre: el padre carga Quick, Draw!)
        self.dibujos, self.escalas = dibujos, [1.0] * len(dibujos)
        self.filas, self.pausas = tn.tabla_rasgos(dibujos)
        ll = np.asarray([f["log_largo"] for f in self.filas if "log_largo" in f])
        ld = np.asarray([f["log_dur"] for f in self.filas if "log_largo" in f])
        self.iso_b, self.iso_c = np.polyfit(ll, ld, 1)
        self._poner_resid(self.filas)
        self.vel_mediana = float(np.median(tn.valores(self.filas, "vel_media")))
        self.pausa_mediana = float(np.median(self.pausas))
        self.escala_mediana = 1.0


def usar_pausas_disenadores(ref):
    """Cambia las pausas del planeador (que venían de Quick, Draw! circle) por las de los diseñadores de la
    referencia [MEDIDO con este script: pausas entre trazos seguidos de un boceto]. Devuelve los cuantiles."""
    p = np.asarray(ref.pausas, float)
    p = p[p >= 0]
    q = dict(zip(["p5", "p25", "p50", "p75", "p95"], [float(x) for x in np.percentile(p, [5, 25, 50, 75, 95])]))
    e3.HABITOS["pausa_ms"] = q
    return q


GRUPO_CONSTR = set(range(5, 21)) | {25}
GRUPO_CONTORNO = {0, 1, 2, 24}
GRUPO_OCULTAS = {3, 4}


def modelo_duracion(bocetos):
    """Isocronía de los diseñadores por tipo de trazo: log(duración s) = b·log(largo) + c, con el largo en lados del
    boceto, más la dispersión (desviación del residuo). [MEDIDO con este script; bocetos = los de la referencia]"""
    out = {}
    for tipo, grupo in [("construccion", GRUPO_CONSTR), ("contorno", GRUPO_CONTORNO), ("oculta", GRUPO_OCULTAS)]:
        L, D = [], []
        for b in bocetos:
            for e, a in zip(b["etiquetas"], b["trazos"]):
                if e not in grupo:
                    continue
                largo = float(np.hypot(*np.diff(a[:, :2], axis=0).T).sum())
                dur = (a[-1, 2] - a[0, 2]) / 1000.0
                if largo > 0.01 and dur > 0.02:
                    L.append(np.log(largo))
                    D.append(np.log(dur))
        L, D = np.asarray(L), np.asarray(D)
        b_, c_ = np.polyfit(L, D, 1)
        out[tipo] = dict(b=float(b_), c=float(c_), s=float(np.std(D - (b_ * L + c_))), n=int(len(L)))
    return out


def ajustar_duraciones(dibujo, modelo, rng):
    """Cambia la duración de cada trazo de la mano (la forma del perfil de velocidad queda) por la que le daría un
    diseñador a un trazo de ese largo y tipo, con su dispersión. El largo se mide en lados del dibujo."""
    todo = np.concatenate([d["xy_t"][:, :2] for d in dibujo])
    lado = max(float((todo.max(0) - todo.min(0)).max()), 1e-9)
    for d in dibujo:
        m = modelo.get(d["tipo"], modelo["construccion"])
        H = d["xy_t"]
        largo = float(np.hypot(*np.diff(H[:, :2], axis=0).T).sum()) / lado
        if largo <= 0 or H[-1, 2] <= 0:
            continue
        dur = float(np.exp(m["b"] * np.log(largo) + m["c"] + rng.normal(0, m["s"])))
        H[:, 2] *= max(dur * 1000.0, 40.0) / H[-1, 2]
    return dibujo


class Tableta:
    """T15 intento 2 · "Graba" un trazo de la mano como lo grabaría la tableta de OpenSketch: los mismos instantes
    de muestreo (ms enteros, con paquetes de tiempo repetido) que un trazo de diseñador de duración parecida.
    [MEDIDO en la referencia con medir_tableta.py: 26 % de los puntos repiten el tiempo, casi siempre moviéndose].
    La FORMA y la velocidad del trazo no cambian: solo cuántos puntos se guardan y con qué marca de tiempo.
    Los puntos de un paquete se reparten parejo entre su marca y la siguiente para sacar su posición real
    [DECISIÓN DE DISEÑO: la tableta entrega varias muestras juntas con la misma hora]."""

    def __init__(self, trazos_ref):
        self.T = []
        for a in trazos_ref:
            if len(a) >= 3 and a[-1, 2] - a[0, 2] > 20:
                self.T.append(np.asarray(a[:, 2] - a[0, 2], float))
        self.logd = np.log([T[-1] for T in self.T])

    def grabar(self, H, rng, vecinos=30):
        H = np.asarray(H, float)
        dur = float(H[-1, 2] - H[0, 2])
        if len(H) < 3 or dur <= 1:
            return H.copy()
        cand = np.argsort(np.abs(self.logd - np.log(dur)))[:vecinos]
        T = self.T[int(rng.choice(cand))]
        rec = np.round(T * dur / T[-1])
        real = rec.copy()
        i = 0
        while i < len(rec):
            j = i
            while j + 1 < len(rec) and rec[j + 1] == rec[i]:
                j += 1
            if j > i:
                sig = rec[j + 1] if j + 1 < len(rec) else rec[i] + 4.0
                real[i:j + 1] = rec[i] + (sig - rec[i]) * np.arange(j - i + 1) / (j - i + 1)
            i = j + 1
        real = np.clip(real, 0, dur)
        tH = H[:, 2] - H[0, 2]
        tH = np.maximum.accumulate(tH)
        x = np.interp(real, tH, H[:, 0])
        y = np.interp(real, tH, H[:, 1])
        return np.column_stack([x, y, rec + H[0, 2]])


# ============================================================================= planeador v2 (intento 2)
# En el intento 1 la construcción salía "demasiado ordenada" (hoja a ciegas 24/24): vueltas de la elipse casi
# encimadas (mano 1,7 % de tamaño y 0,5 % de centro entre vueltas; diseñadores 9,1 % y 4,1 %, elipses_sueltas.json
# [MEDIDO]), cruces de la caja justo por el centro y ningún repaso. El planeador v2 cambia SOLO eso, sin tocar
# herramientas/trazo_espacio3d.py (se le cambian piezas al cargar).
V2 = dict(sigma_tam=0.10, sigma_centro=0.048,     # por media vuelta; calibrado con medir_elipses_sueltas.py --v2
                                                   # (0,085 / 0,04 daban 7,3 % y 3,4 %: un poco sueltas de menos)
          cruz_corrida=0.04, cruz_giro_grados=2.0,  # [DECISIÓN DE DISEÑO]: la cruz se pone "a ojo"
          prob_repaso=0.15)                          # [DECISIÓN DE DISEÑO]: OpenSketch da 38 % de trazos encimados
                                                     # (habitos_opensketch.md §5), sin separar repasos del resto


def _vueltas_v2(P, vueltas, ccw, inicio, rng, jitter=None):
    """Como e3._vueltas, pero cada media vuelta tiene su propio tamaño (en x y en y) y su propio centro, unidos con
    rampas suaves: las vueltas se abren, se cierran y se corren como en un boceto. Las cifras están en V2."""
    if np.allclose(P[0], P[-1]):
        P = P[:-1]
    c = P.mean(0)
    area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    if (area > 0) == ccw:
        P = P[::-1]
    i0 = int(np.argmin(np.hypot(*(P - inicio).T)))
    P = np.roll(P, -i0, axis=0)
    n = len(P)
    total = int(round(vueltas * n))
    k = np.arange(total + 1)
    Q = P[k % n]
    m = float(np.ptp(P, 0).mean())
    nudos = np.arange(0, total + n // 2 + 1, max(n // 2, 1))
    sx = rng.normal(0, V2["sigma_tam"], len(nudos))
    sy = 0.6 * sx + 0.8 * rng.normal(0, V2["sigma_tam"], len(nudos))   # x e y se parecen, no son iguales
    cx = rng.normal(0, V2["sigma_centro"] * m, len(nudos))
    cy = rng.normal(0, V2["sigma_centro"] * m, len(nudos))
    for v in (sx, sy, cx, cy):          # la primera media vuelta va cerca de la guía (la mano "apunta" primero)
        v[0] *= 0.3
    w = max(n // 4, 1)

    def suave(val):
        e = np.interp(k, nudos, val)
        return np.convolve(np.pad(e, w, mode="edge"), np.ones(2 * w + 1) / (2 * w + 1), mode="same")[w:-w]

    esc = np.column_stack([1 + suave(sx), 1 + suave(sy)])
    des = np.column_stack([suave(cx), suave(cy)])
    return c + des + (Q - c) * esc


def usar_planeador_v2():
    """Pone el planeador v2: vueltas sueltas, cruces de caja "a ojo" y algunos repasos del contorno."""
    if getattr(e3.Planeador, "_v2", False):
        return
    e3._vueltas = _vueltas_v2
    original = e3.Planeador._piezas_a_trazos

    def piezas_v2(self, forma, L, v, pluma, lado, lienzo, tipo):
        rng = self.rng
        if forma == "recta" and L.sub == "cruz" and len(L.P) == 2:
            P = L.P.copy()
            d = P[1] - P[0]
            nrm = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-12)
            P = P + nrm * rng.normal(0, V2["cruz_corrida"] * np.linalg.norm(d))
            a = np.radians(rng.normal(0, V2["cruz_giro_grados"]))
            cen = P.mean(0)
            R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
            L = e3.Linea(L.tipo, L.sub, (P - cen) @ R.T + cen, L.P3, cerrada=L.cerrada, direccion3d=L.direccion3d)
        out = original(self, forma, L, v, pluma, lado, lienzo, tipo)
        if tipo == "contorno":
            extra = []
            for t in out:
                extra.append(t)
                if rng.random() < V2["prob_repaso"]:
                    G = t.guia.copy()
                    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(G, axis=0).T))])
                    if s[-1] <= 0:
                        continue
                    a0, a1 = sorted(rng.uniform(0, 1, 2))     # repasa un pedazo, a veces de vuelta
                    a1 = max(a1, a0 + 0.35)
                    q = np.linspace(a0 * s[-1], min(a1, 1.0) * s[-1], 40)
                    R2 = np.column_stack([np.interp(q, s, G[:, 0]), np.interp(q, s, G[:, 1])])
                    R2 = R2 + rng.normal(0, 0.006 * lado, 2)
                    if rng.random() < 0.5:
                        R2 = R2[::-1]
                    extra.append(e3.Trazo(R2, t.tipo, t.sub, t.presion * rng.uniform(.9, 1.1), t.velocidad_px_s))
            out = extra
        return out

    e3.Planeador._piezas_a_trazos = piezas_v2
    e3.Planeador._v2 = True


def quitar_repetidos(a):
    """Control: deja solo el primer punto de cada marca de tiempo repetida."""
    a = np.asarray(a, float)
    if len(a) < 2:
        return a
    ok = np.r_[True, np.diff(a[:, 2]) > 0]
    return a[ok]


# ============================================================================= escenas
def _base(n):
    n = np.asarray(n, float) / np.linalg.norm(n)
    a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(n, a)
    u /= np.linalg.norm(u)
    return u, np.cross(n, u)


def escena_elipse(rng):
    """Un disco en 3D cuya abertura (ángulo entre el disco y la vista) cae entre 10° y 80°."""
    for _ in range(200):
        cam = e3.Camara(distancia=5.0, altura=float(rng.uniform(-1.5, 1.5)))
        c = np.array([rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 0.0])
        r = float(rng.uniform(0.3, 0.7))
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        w = cam.posicion - c
        w /= np.linalg.norm(w)
        abert = float(np.degrees(np.arcsin(min(1.0, abs(np.dot(n, w))))))
        if 10 <= abert <= 80:
            return dict(tipo="elipse", camara=dict(distancia=5.0, altura=cam.altura), centro=c.tolist(), radio=r,
                        normal=n.tolist(), abertura_vista_grados=abert)
    raise RuntimeError("no salió una elipse en 200 sorteos")


def escena_caja(rng, puntos):
    """Caja de 1 punto (yaw 0, corrida a un lado) o de 2 puntos (yaw ±10–80°), cámara sin inclinar."""
    tam = tuple(float(x) for x in rng.uniform(0.6, 1.4, 3))
    if puntos == 1:
        yaw = 0.0
        c = (float(rng.choice([-1, 1]) * rng.uniform(0.5, 1.3)), float(rng.uniform(-0.8, 0.8)), 0.0)
    else:
        yaw = float(rng.choice([-1, 1]) * rng.uniform(10, 80))
        c = (float(rng.uniform(-0.3, 0.3)), 0.0, 0.0)
    altura = float(rng.choice([-1, 0, 1]) * rng.uniform(0.9, 1.8) if rng.random() < 0.75 else rng.uniform(-0.2, 0.2))
    return dict(tipo="caja", puntos=puntos, camara=dict(distancia=5.0, altura=altura), centro=list(c), tam=list(tam),
                giro=[yaw, 0.0, 0.0])


def lineas_de_escena(esc):
    cam = e3.Camara(**esc["camara"])
    if esc["tipo"] == "caja":
        fig = e3.Figura("caja", centro=tuple(esc["centro"]), tam=tuple(esc["tam"]), giro=tuple(esc["giro"]))
        return e3.lineas_de(fig, cam), cam
    u, v = _base(esc["normal"])
    P3, _ = e3._circulo(np.asarray(esc["centro"]), u, v, esc["radio"], 160)
    P = cam.proyectar(P3)
    return [e3.Linea("construccion", "elipse", P.copy(), P3, cerrada=True),
            e3.Linea("contorno", "elipse", P.copy(), P3, cerrada=True)], cam


def dibujar(esc, semilla_plan, dibujante, modelo_dur=None):
    lineas, cam = lineas_de_escena(esc)
    escala, desp = e3.ajustar(lineas, CELDA) if esc["tipo"] == "caja" else _ajustar_elipse(lineas)
    todo = np.concatenate([L.P for L in lineas if L.tipo != "construccion"])
    lado = float(max(todo.max(0) - todo.min(0)))
    plan = e3.Planeador(semilla=semilla_plan).planear(lineas, esc["tipo"])
    dib = dibujante.dibujar(plan, lado)
    if modelo_dur is not None:
        ajustar_duraciones(dib, modelo_dur, np.random.default_rng(semilla_plan + 77))
    return dict(lineas=lineas, cam=cam, escala=escala, desp=desp, lado=lado, plan=plan, dibujo=dib)


def _ajustar_elipse(lineas):
    # ajustar() mira contorno y ocultas; aquí la elipse de contorno es la misma que la de construcción
    return e3.ajustar(lineas, CELDA)


def a_tiempo(dibujo):
    """Dibujo de la mano (lista de dicts) -> lista de (n,3) px con el tiempo corrido (pausas incluidas)."""
    out, t0 = [], 0.0
    for d in dibujo:
        t0 += d["pausa_ms"]
        H = d["xy_t"].copy()
        H[:, 2] += t0
        t0 = float(H[-1, 2])
        out.append(H)
    return out


def normalizar(trazos):
    todo = np.concatenate([a[:, :2] for a in trazos])
    lo, hi = todo.min(0), todo.max(0)
    esc = max(float((hi - lo).max()), 1e-9)
    c = (lo + hi) / 2
    return [np.column_stack([(a[:, :2] - c) / esc, a[:, 2]]) for a in trazos]


# ============================================================================= pruebas 1 y 2
def _denso(P, paso=0.5):
    partes = []
    for i in range(len(P) - 1):
        n = int(np.ceil(np.hypot(*(P[i + 1] - P[i])) / paso)) + 1
        partes.append(np.linspace(P[i], P[i + 1], max(n, 2))[:-1])
    return np.vstack(partes + [P[-1:]])


def _dist_recta(X, P):
    d = P[-1] - P[0]
    n = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-12)
    return np.abs((X - P[0]) @ n)


def _dist_poli(X, G):
    out = np.empty(len(X))
    for a in range(0, len(X), 256):
        out[a:a + 256] = np.hypot(X[a:a + 256, None, 0] - G[None, :, 0], X[a:a + 256, None, 1] - G[None, :, 1]).min(1)
    return out


def asignar(r):
    """A cada trazo dibujado, la línea exacta de su mismo tipo con menor distancia media. Devuelve índices y
    distancias por punto. Rectas de construcción: recta infinita; contorno: el tramo; elipses: la elipse."""
    lineas, dib = r["lineas"], r["dibujo"]
    densas = [_denso(L.P) for L in lineas]
    asig, dists = [], []
    for d in dib:
        X = d["xy_t"][:, :2]
        mejor, md, mv = None, np.inf, None
        for k, L in enumerate(lineas):
            if L.tipo != d["tipo"] and not (d["tipo"] == "construccion" and L.tipo in ("contorno", "oculta")
                                            and d["sub"] == "andamio"):
                continue
            if d["tipo"] == "construccion" and d["sub"] == "andamio" and L.sub != "arista":
                continue
            if d["tipo"] == "construccion" and d["sub"] != "andamio" and L.sub != d["sub"]:
                continue
            if d["tipo"] == "contorno" and L.sub != d["sub"]:
                continue
            recta = len(L.P) == 2 and d["tipo"] == "construccion"
            dd = _dist_recta(X, L.P) if recta else _dist_poli(X, densas[k])
            if dd.mean() < md:
                mejor, md, mv = k, float(dd.mean()), dd
        asig.append(mejor)
        dists.append(mv)
    return asig, dists


def medir_forma(r):
    asig, dists = asignar(r)
    todas = np.concatenate([d for d in dists if d is not None])
    return dict(dist_media_px=float(todas.mean()), dist_media_frac=float(todas.mean() / r["lado"]),
                dist_p95_frac=float(np.percentile(todas, 95) / r["lado"]), sin_asignar=int(sum(a is None for a in asig)))


def _ajuste_recta(X):
    c = X.mean(0)
    _, _, vt = np.linalg.svd(X - c, full_matrices=False)
    return c, vt[0]


def _ang_mod180(a, b):
    x = abs(np.degrees(np.arctan2(a[1], a[0]) - np.arctan2(b[1], b[0]))) % 180
    return float(min(x, 180 - x))


def medir_perspectiva(r):
    """Pruebas 2a y 2b (cajas). Una recta por arista y por tipo de trazo (construcción / contorno)."""
    asig, _ = asignar(r)
    lineas, cam, dib = r["lineas"], r["cam"], r["dibujo"]
    grupos = {}
    for d, k in zip(dib, asig):
        if k is None or lineas[k].sub != "arista":
            continue
        grupos.setdefault((k, d["tipo"]), []).append(d["xy_t"][:, :2])
    angs, fams = [], {}
    for (k, tipo), Xs in grupos.items():
        L = lineas[k]
        c, u = _ajuste_recta(np.vstack(Xs))
        vp = cam.punto_de_fuga(L.direccion3d)
        if vp is None:
            verdad = L.P[1] - L.P[0]
        else:
            vp = vp * r["escala"] + r["desp"]
            verdad = vp - c
        angs.append(_ang_mod180(u, verdad))
        dn = L.direccion3d / np.linalg.norm(L.direccion3d)
        i = int(np.argmax(np.abs(dn) > 1e-6))
        fam = tuple(np.round(dn * np.sign(dn[i]), 5) + 0.0)
        fams.setdefault(fam, dict(rectas=[], vp=vp, dir=L.P[1] - L.P[0]))["rectas"].append((c, u))
    centro = np.concatenate([L.P for L in lineas if L.tipo != "construccion"]).mean(0)
    fam_err = []
    for f in fams.values():
        if len(f["rectas"]) < 2:
            continue
        if f["vp"] is None:
            us = np.array([u * np.sign(u @ f["rectas"][0][1]) for _, u in f["rectas"]])
            fam_err.append(_ang_mod180(us.mean(0), f["dir"]))
            continue
        A, b = np.zeros((2, 2)), np.zeros(2)
        for c, u in f["rectas"]:
            n = np.array([-u[1], u[0]])
            A += np.outer(n, n)
            b += np.outer(n, n) @ c
        if np.linalg.cond(A) > 1e12:
            us = np.array([u * np.sign(u @ f["rectas"][0][1]) for _, u in f["rectas"]])
            fam_err.append(_ang_mod180(us.mean(0), f["vp"] - centro))
            continue
        est = np.linalg.solve(A, b)
        fam_err.append(_ang_mod180(est - centro, f["vp"] - centro))
    return dict(angulo_arista_medio=float(np.mean(angs)) if angs else None, n_aristas=len(angs),
                familias=fam_err)


def ajustar_elipse(X):
    """Ajuste algebraico directo de una elipse (Fitzgibbon, Pilu y Fisher 1999, IEEE TPAMI 21(5):476-480,
    DOI 10.1109/34.765658). Devuelve (semieje mayor, semieje menor)."""
    X = np.asarray(X, float)
    m, s = X.mean(0), X.std()
    x, y = ((X - m) / s).T
    D1 = np.column_stack([x * x, x * y, y * y])
    D2 = np.column_stack([x, y, np.ones_like(x)])
    S1, S2, S3 = D1.T @ D1, D1.T @ D2, D2.T @ D2
    T = -np.linalg.solve(S3, S2.T)
    M = S1 + S2 @ T
    M = np.array([M[2] / 2, -M[1], M[0] / 2])
    w, v = np.linalg.eig(M)
    v = np.real(v)
    cond = 4 * v[0] * v[2] - v[1] ** 2
    a1 = v[:, np.argmax(cond > 0)]
    a, b, c = a1
    d, e, f = T @ a1
    Q = np.array([[a, b / 2], [b / 2, c]])
    cen = np.linalg.solve(2 * Q, [-d, -e])
    k = cen @ Q @ cen - f
    lam = np.linalg.eigvalsh(Q)
    ejes = np.sqrt(np.abs(k / lam)) * s
    return float(ejes.max()), float(ejes.min())


def medir_elipse(r):
    """Prueba 2c: abertura (arcoseno de menor/mayor) de la vuelta firme dibujada contra la exacta."""
    X = np.vstack([d["xy_t"][:, :2] for d in r["dibujo"] if d["tipo"] == "contorno"])
    exacta = [L for L in r["lineas"] if L.tipo == "contorno"][0].P
    A, B = ajustar_elipse(X)
    A0, B0 = ajustar_elipse(exacta)
    ang = float(np.degrees(np.arcsin(min(1.0, B / A))))
    ang0 = float(np.degrees(np.arcsin(min(1.0, B0 / A0))))
    return dict(abertura_dibujada=ang, abertura_exacta=ang0, diferencia=abs(ang - ang0))
