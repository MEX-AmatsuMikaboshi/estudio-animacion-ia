"""trazo_naturalidad.py — califica de 0 a 100 qué tan "humano" se mueve un conjunto de trazos.

En sencillo: medimos lo mismo (velocidad, frenado en curvas, temblor, puntas, pausas...) en los
trazos humanos de Quick, Draw! y en los trazos que queremos calificar. Para cada rasgo comparamos
las dos "nubes" de valores con la distancia de Kolmogórov-Smirnov (KS): 0 = las dos nubes son
iguales, 1 = no se tocan. La calificación del rasgo es 100 × (1 − KS). La total es el promedio.
Una muestra humana distinta, calificada igual, saca cerca de 100: esa es la regla para leer el resto.

[DECISIÓN DE DISEÑO] KS por rasgo y promedio simple; los rasgos y su peso igual son elección nuestra.
Los rasgos salen de herramientas/trazo_medidas.py (R1–R13 de que_hace_natural_un_trazo.md) más
tres que se agregan aquí: cv_vel (cuánto cambia la velocidad), pos_pico (en qué momento va más rápido)
y resid_isocronia (si dura lo que dura un trazo humano de ese largo).

Uso como biblioteca:
    import trazo_naturalidad as tn
    ref = tn.Referencia()                       # muestra humana (mezcla de las 18 categorías)
    res = tn.calificar(dibujos, ref)            # dibujos = lista de listas de trazos (n, 3) x, y, t(ms)
    print(res["total"], res["por_rasgo"])

Uso como comando:
    python -I herramientas/trazo_naturalidad.py archivo.npz      (un .npz con el formato de trazo_datos.py)
    python -I herramientas/trazo_naturalidad.py --linea-base     (T03: regenera nivel_0_datos/linea_base.*)

Todo número que sale de aquí es [MEDIDO] con este script.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.stats import ks_2samp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_datos  # noqa: E402
import trazo_medidas as tm  # noqa: E402

RAIZ = trazo_datos.RAIZ
DIR_N0 = os.path.join(RAIZ, "proyectos", "02_trazo_natural", "nivel_0_datos")

# rasgo: (de dónde sale, explicación corta)
RASGOS = {
    "extremos_vs_centro": ("R1", "arranca y termina más lento que a la mitad (campana)"),
    "cv_vel": ("R1", "cuánto cambia la velocidad dentro del trazo"),
    "pos_pico": ("R1", "en qué parte del tiempo va más rápido (0 = al inicio, 1 = al final)"),
    "ley_potencia_pendiente": ("R2", "frena en las curvas cerradas (ley de 2/3)"),
    "resid_isocronia": ("R3", "dura lo que dura un trazo humano de ese largo"),
    "picos_por_unidad": ("R4", "cuántos 'empujones' de velocidad tiene por unidad de largo"),
    "temblor_rms": ("R5", "cuánto se aparta de su propia línea suavizada"),
    "vel_inicio_rel": ("R6", "velocidad al arrancar"),
    "vel_final_rel": ("R6", "velocidad al terminar"),
    "gancho_inicio_grados": ("R6", "ganchito al empezar"),
    "gancho_final_grados": ("R6", "ganchito al terminar"),
    "pausa_ms": ("R13", "pausa entre un trazo y el siguiente (solo dibujos de varios trazos)"),
}


# ----------------------------------------------------------------------------- rasgos extra
def rasgos_extra(a):
    a = tm.limpiar(a)
    r = {}
    if len(a) < 3:
        return r
    L, dur = tm.largo(a), (a[-1, 2] - a[0, 2]) / 1000.0
    if L < 0.05 or dur <= 0.05:
        return r
    u = tm.remuestreo_tiempo(a)
    if u is None or len(u) < 8:
        return r
    v = gaussian_filter1d(np.hypot(*np.gradient(u, 1.0 / tm.FS, axis=0).T), 1.0)
    r["cv_vel"] = float(np.std(v) / max(np.mean(v), 1e-9))
    r["pos_pico"] = float(np.argmax(v) / max(len(v) - 1, 1))
    r["log_largo"] = float(np.log(L))
    r["log_dur"] = float(np.log(dur))
    return r


def tabla_rasgos(dibujos):
    """Una fila por trazo con todos los rasgos; más la lista de pausas entre trazos."""
    filas, pausas = [], []
    for tr in dibujos:
        for k in range(1, len(tr)):
            pausas.append(float(tr[k][0, 2] - tr[k - 1][-1, 2]))
        for a in tr:
            r = tm.rasgos_trazo(a)
            r.update(rasgos_extra(a))
            filas.append(r)
    return filas, pausas


def valores(filas, clave):
    v = np.asarray([f[clave] for f in filas if clave in f], float)
    return v[np.isfinite(v)]


# ----------------------------------------------------------------------------- referencia humana
class Referencia:
    """Muestra humana: `por_categoria` dibujos de cada una de las 18 categorías (semilla fija)."""

    def __init__(self, por_categoria=300, semilla=0, saltar=0, categorias=None):
        rng = np.random.default_rng(semilla)
        self.dibujos, self.escalas = [], []
        for cat in categorias or trazo_datos.categorias_disponibles():
            c = trazo_datos.Conjunto(cat)
            idx = rng.permutation(c.n_dibujos)[saltar:saltar + por_categoria]
            self.dibujos += [c.dibujo(int(d)) for d in idx]
            self.escalas += [float(c.escala[d]) for d in idx]
        self.filas, self.pausas = tabla_rasgos(self.dibujos)
        # isocronía humana: log(dur) = b·log(largo) + c
        ll = np.asarray([f["log_largo"] for f in self.filas if "log_largo" in f])
        ld = np.asarray([f["log_dur"] for f in self.filas if "log_largo" in f])
        self.iso_b, self.iso_c = np.polyfit(ll, ld, 1)
        self._poner_resid(self.filas)
        # velocidad típica (unidades por segundo) y pausa típica: para dar tiempo "pareja" a trazos sin tiempo
        self.vel_mediana = float(np.median(valores(self.filas, "vel_media")))
        self.pausa_mediana = float(np.median(self.pausas))
        self.escala_mediana = float(np.median(self.escalas))

    def _poner_resid(self, filas):
        for f in filas:
            if "log_largo" in f:
                f["resid_isocronia"] = f["log_dur"] - (self.iso_b * f["log_largo"] + self.iso_c)


def calificar(dibujos, ref, nombre=""):
    filas, pausas = tabla_rasgos(dibujos)
    ref._poner_resid(filas)
    por = {}
    for clave in RASGOS:
        h = np.asarray(ref.pausas) if clave == "pausa_ms" else valores(ref.filas, clave)
        m = np.asarray(pausas, float) if clave == "pausa_ms" else valores(filas, clave)
        if len(m) < 5 or len(h) < 5:
            por[clave] = None
            continue
        ks = ks_2samp(m, h).statistic
        p5, p95 = np.percentile(h, [5, 95])
        por[clave] = {"nota": round(100 * (1 - ks), 1), "ks": round(float(ks), 3), "n": int(len(m)),
                      "mediana": round(float(np.median(m)), 4), "mediana_humana": round(float(np.median(h)), 4),
                      "frac_en_rango_humano_p5_p95": round(float(np.mean((m >= p5) & (m <= p95))), 3)}
    notas = [v["nota"] for v in por.values() if v]
    return {"nombre": nombre, "n_dibujos": len(dibujos), "n_trazos": len(filas),
            "n_rasgos_medidos": len(notas), "total": round(float(np.mean(notas)), 1) if notas else None,
            "por_rasgo": por}


# ----------------------------------------------------------------------------- dar tiempo a trazos sin tiempo
def normalizar_xy(trazos_xy):
    """Lado mayor de la caja del dibujo = 1, centro en (0,0) (igual que trazo_datos.normalizar)."""
    todo = np.concatenate(trazos_xy, 0)
    mn, mx = todo.min(0), todo.max(0)
    esc = max((mx - mn).max(), 1e-9)
    c = (mn + mx) / 2
    return [(np.asarray(p, float) - c) / esc for p in trazos_xy]


def con_tiempo(P, dur_s, perfil="parejo", fs=60.0):
    """Recorre la polilínea P (n, 2) en dur_s segundos. perfil: 'parejo' (velocidad constante) o
    'minimum_jerk' (campana de Flash y Hogan 1985). Devuelve (m, 3) con t en ms desde 0."""
    P = np.asarray(P, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    L = s[-1]
    n = max(int(np.ceil(dur_s * fs)), 2)
    tau = np.linspace(0, 1, n + 1)
    if perfil == "minimum_jerk":
        f = 10 * tau ** 3 - 15 * tau ** 4 + 6 * tau ** 5
    else:
        f = tau
    q = f * L
    x, y = np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])
    return np.stack([x, y, tau * dur_s * 1000.0], 1)


def tiempo_svg_hoy(trazos_xy, seg=0.12):
    """Lo que hace hoy guardar_svg de motor_trazos.py: cada trazo se dibuja en 1.5·0.12 = 0.18 s con
    velocidad pareja, y el trazo i empieza a los i·0.12 s (se enciman)."""
    out = []
    for i, P in enumerate(trazos_xy):
        a = con_tiempo(P, seg * 1.5)
        a[:, 2] += i * seg * 1000.0
        out.append(a)
    return out


def tiempo_parejo_humano(trazos_xy, ref, perfil="parejo"):
    """Velocidad pareja a la velocidad mediana humana y pausa humana mediana entre trazos."""
    out, t0 = [], 0.0
    for P in trazos_xy:
        L = float(np.sum(np.hypot(*np.diff(np.asarray(P), axis=0).T)))
        dur = max(L / ref.vel_mediana, 0.05)
        a = con_tiempo(P, dur, perfil)
        a[:, 2] += t0
        t0 = a[-1, 2] + ref.pausa_mediana
        out.append(a)
    return out


# ----------------------------------------------------------------------------- fuentes de trazos de la máquina
def trazos_motor(variantes):
    """Cabezas de motor_trazos.py (solo la capa 'linea', en píxeles). Devuelve lista de dibujos (lista de (n,2))."""
    import motor_trazos as mt
    dibs = []
    for p in variantes:
        d = mt.dibujar_cabeza(p)
        tr = [np.asarray(t["puntos"], float) for t in d["trazos"] if t["capa"] == "linea" and len(t["puntos"]) >= 3]
        dibs.append(tr)
    return dibs


def trazos_calco():
    ruta = os.path.join(RAIZ, "pruebas", "calco_trazos", "U01_v4_1", "trazos_v4.json")
    with open(ruta, encoding="utf8") as fh:
        d = json.load(fh)
    return [[np.asarray(t["puntos_px"], float) for t in d["trazos"] if len(t["puntos_px"]) >= 3]]


def trazos_bezier(n, rng):
    """Curvas cúbicas de Bézier al azar dentro de una caja 1×1 (una por dibujo) + algunos arcos perfectos."""
    dibs = []
    for i in range(n):
        if i % 4 == 3:  # arco de círculo de 120° a 350°
            ang0 = rng.uniform(0, 2 * np.pi)
            span = np.radians(rng.uniform(120, 350)) * rng.choice([-1, 1])
            th = ang0 + np.linspace(0, span, 200)
            P = np.stack([np.cos(th), np.sin(th)], 1) * 0.5
        else:
            C = rng.uniform(-0.5, 0.5, (4, 2))
            u = np.linspace(0, 1, 200)[:, None]
            P = (1 - u) ** 3 * C[0] + 3 * (1 - u) ** 2 * u * C[1] + 3 * (1 - u) * u ** 2 * C[2] + u ** 3 * C[3]
        dibs.append([P])
    return dibs


def temblor_seno(P, amp=0.004, rng=None):
    """Temblor de 'regla' como el de motor_trazos.humanizar: dos ondas suaves hacia los lados."""
    P = np.asarray(P, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    tang = np.gradient(P, axis=0)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True) + 1e-9
    nor = np.column_stack([-tang[:, 1], tang[:, 0]])
    onda = (np.sin(2 * np.pi * s / rng.uniform(0.15, 0.35) + rng.uniform(0, 6.3)) * 0.7
            + np.sin(2 * np.pi * s / rng.uniform(0.04, 0.09) + rng.uniform(0, 6.3)) * 0.3)
    return P + nor * (onda * amp)[:, None]


def cuantizar(dib, escala):
    """Redondea x, y a la cuadrícula de píxeles de una pantalla (como guarda Quick, Draw!)."""
    out = []
    for a in dib:
        b = a.copy()
        b[:, :2] = np.round(b[:, :2] * escala) / escala
        out.append(b)
    return out


# ----------------------------------------------------------------------------- T03: línea base
def linea_base():
    t0 = time.time()
    rng = np.random.default_rng(3)
    print("referencia humana (300 dibujos × 18 categorías)...", flush=True)
    ref = Referencia(300, semilla=0)
    print(f"  {len(ref.filas)} trazos, vel mediana {ref.vel_mediana:.3f} u/s, pausa {ref.pausa_mediana:.0f} ms, "
          f"isocronía b={ref.iso_b:.3f}  ({time.time() - t0:.0f} s)", flush=True)
    conjuntos = {}

    # 0) control: otra muestra humana (dibujos distintos)
    otra = Referencia(100, semilla=0, saltar=300)
    conjuntos["humanos_otra_muestra"] = ("Control: otros 1 800 dibujos humanos de Quick, Draw!", otra.dibujos)
    caras = Referencia(300, semilla=5, categorias=["face", "smiley_face", "eye"])
    conjuntos["humanos_caras_ojos"] = ("Control: humanos solo de face, smiley_face y eye", caras.dibujos)

    # 1) Bézier perfectas
    bz = trazos_bezier(400, rng)
    conjuntos["bezier_vel_pareja"] = ("Curvas Bézier perfectas, velocidad pareja",
                                      [tiempo_parejo_humano(d, ref) for d in bz])
    conjuntos["bezier_vel_pareja_pixeles"] = ("Las mismas, redondeadas a píxeles como Quick, Draw!",
                                              [cuantizar(tiempo_parejo_humano(d, ref), ref.escala_mediana) for d in bz])
    conjuntos["bezier_minimum_jerk"] = ("Bézier con campana de velocidad por regla (minimum jerk)",
                                        [tiempo_parejo_humano(d, ref, "minimum_jerk") for d in bz])
    conjuntos["bezier_mj_temblor_seno"] = ("Bézier + minimum jerk + temblor de seno (regla)",
                                           [tiempo_parejo_humano([temblor_seno(d[0], rng=rng)], ref, "minimum_jerk") for d in bz])

    # 2) motor_trazos.py: 8 cabezas (yaw, peinado y semilla variados)
    var = []
    for i, (yaw, pein) in enumerate([(0, "bob"), (30, "bob"), (-45, "corto_raya"), (60, "corto_raya"),
                                     (0, "corto_raya"), (-20, "bob"), (15, "ninguno"), (75, "bob")]):
        var.append({"yaw": yaw, "peinado": pein, "menton": 1.18 if pein == "bob" else 1.41, "semilla": i + 1})
    motor = [normalizar_xy(d) for d in trazos_motor(var)]
    var_t = [dict(v, temblor=1.0) for v in var]
    motor_t = [normalizar_xy(d) for d in trazos_motor(var_t)]
    conjuntos["motor_svg_hoy"] = ("motor_trazos.py, tiempos del SVG animado de hoy (0.18 s por trazo)",
                                  [tiempo_svg_hoy(d) for d in motor])
    conjuntos["motor_vel_pareja"] = ("motor_trazos.py, velocidad pareja humana y pausas humanas",
                                     [tiempo_parejo_humano(d, ref) for d in motor])
    conjuntos["motor_temblor_1"] = ("motor_trazos.py con temblor=1.0 (su 'humanizar'), velocidad pareja humana",
                                    [tiempo_parejo_humano(d, ref) for d in motor_t])

    # 3) calco U01 v4.1 (341 trazos de un dibujo humano calcado; no tienen tiempo)
    calco = [normalizar_xy(d) for d in trazos_calco()]
    conjuntos["calco_U01_svg_hoy"] = ("Calco U01 v4.1, tiempos del SVG animado de hoy",
                                      [tiempo_svg_hoy(d) for d in calco])
    conjuntos["calco_U01_vel_pareja"] = ("Calco U01 v4.1, velocidad pareja humana y pausas humanas",
                                         [tiempo_parejo_humano(d, ref) for d in calco])

    res = {"_como": "python -I herramientas/trazo_naturalidad.py --linea-base",
           "_fecha": time.strftime("%Y-%m-%d %H:%M"),
           "_fuente_humanos": "Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0",
           "_referencia": {"dibujos": len(ref.dibujos), "trazos": len(ref.filas), "vel_mediana_u_s": ref.vel_mediana,
                           "pausa_mediana_ms": ref.pausa_mediana, "isocronia_b": float(ref.iso_b),
                           "escala_mediana_px": ref.escala_mediana},
           "rasgos": {k: {"de": v[0], "que_mide": v[1]} for k, v in RASGOS.items()},
           "conjuntos": {}}
    for k, (desc, dibs) in conjuntos.items():
        r = calificar(dibs, ref, k)
        r["descripcion"] = desc
        res["conjuntos"][k] = r
        print(f"{k:28s} total {r['total']:5.1f}  ({r['n_trazos']} trazos, {r['n_rasgos_medidos']} rasgos)", flush=True)
    os.makedirs(DIR_N0, exist_ok=True)
    with open(os.path.join(DIR_N0, "linea_base.json"), "w", encoding="utf8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    # hoja lado a lado
    hoja_lado_a_lado(ref, bz, motor, calco, rng)
    print(f"listo en {time.time() - t0:.0f} s")
    return res


def hoja_lado_a_lado(ref, bz, motor, calco, rng):
    import trazo_hoja as th
    sm = trazo_datos.Conjunto("smiley_face")
    fa = trazo_datos.Conjunto("face")
    ey = trazo_datos.Conjunto("eye")
    hum = [sm.dibujo(int(rng.integers(sm.n_dibujos))) for _ in range(2)] + \
          [fa.dibujo(int(rng.integers(fa.n_dibujos))) for _ in range(1)] + \
          [ey.dibujo(int(rng.integers(ey.n_dibujos))) for _ in range(1)]
    celdas = hum + [tiempo_parejo_humano(motor[0], ref), tiempo_parejo_humano(motor[2], ref),
                    tiempo_parejo_humano(calco[0], ref), tiempo_parejo_humano(bz[0] + bz[1], ref)]
    rot = ["humano: smiley", "humano: smiley", "humano: face", "humano: eye",
           "motor_trazos", "motor_trazos", "calco U01", "Bézier"]
    th.hoja(celdas, os.path.join(DIR_N0, "lado_a_lado_velocidad.png"), 4, rot, color_por_velocidad=True, tam=300,
            titulo="Arriba humanos, abajo nuestros. Color = velocidad (azul lento, rojo rápido). Lo parejo es de máquina.")
    th.hoja(celdas, os.path.join(DIR_N0, "lado_a_lado.png"), 4, rot, tam=300,
            titulo="Arriba humanos (Quick, Draw!), abajo nuestros (motor, calco U01, Bézier)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("npz", nargs="?", help="un .npz con el formato de trazo_datos.py")
    ap.add_argument("--linea-base", action="store_true")
    a = ap.parse_args()
    if a.linea_base:
        linea_base()
        return
    if not a.npz:
        print(__doc__)
        return
    c = trazo_datos.Conjunto(a.npz)
    ref = Referencia()
    r = calificar([c.dibujo(d) for d in range(c.n_dibujos)], ref, os.path.basename(a.npz))
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
