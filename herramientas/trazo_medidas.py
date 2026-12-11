"""trazo_medidas.py — mide los rasgos de "trazo natural" (R1–R13 de
investigacion/14_trazo_natural/que_hace_natural_un_trazo.md) en un conjunto de trazos.

Sirve para dos cosas:
  1) Medir a los humanos de Quick, Draw! (T02) -> nivel_0_datos/medidas_humanas.json
  2) Medir cualquier otro conjunto (trazos de la máquina, T03) con las mismas funciones,
     para compararlos con trazo_naturalidad.py.

Entrada de las funciones: un "dibujo" es una lista de trazos; cada trazo es un arreglo (n, 3)
con x, y (lado mayor del dibujo = 1, y hacia ABAJO como en la pantalla) y t en milisegundos.

Comando (regenera medidas_humanas.json):
  python -I herramientas/trazo_medidas.py
  python -I herramientas/trazo_medidas.py --por-categoria 3000 --semilla 0   (los valores por defecto)

Todo lo que sale de aquí es [MEDIDO] con este script.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_datos  # noqa: E402

RAIZ = trazo_datos.RAIZ
SALIDA = os.path.join(RAIZ, "proyectos", "02_trazo_natural", "nivel_0_datos", "medidas_humanas.json")

FS = 60.0  # Hz para el remuestreo en tiempo parejo (la mediana de Quick, Draw! raw es 16 ms ≈ 60 Hz)
FIGURAS = {"square", "triangle", "hexagon", "octagon", "star"}
DIRS8 = ["derecha", "abajo-derecha", "abajo", "abajo-izquierda", "izquierda", "arriba-izquierda", "arriba", "arriba-derecha"]


# ----------------------------------------------------------------------------- utilidades
def limpiar(a):
    """Quita puntos con tiempo repetido o hacia atrás y puntos repetidos en el mismo lugar y tiempo."""
    a = np.asarray(a, float)
    keep = [0]
    for i in range(1, len(a)):
        if a[i, 2] > a[keep[-1], 2]:
            keep.append(i)
    return a[keep]


def largo(a):
    return float(np.sum(np.hypot(np.diff(a[:, 0]), np.diff(a[:, 1]))))


def arco(a):
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(a[:, 0]), np.diff(a[:, 1])))])
    return s


def remuestreo_arco(a, ds):
    """Puntos cada ds de largo; devuelve (xy, t)."""
    s = arco(a)
    if s[-1] < ds * 3:
        return None, None
    q = np.arange(0, s[-1], ds)
    # s puede tener tramos planos (punto quieto): np.interp tolera s no estrictamente creciente
    x = np.interp(q, s, a[:, 0])
    y = np.interp(q, s, a[:, 1])
    t = np.interp(q, s, a[:, 2])
    return np.stack([x, y], 1), t


def remuestreo_tiempo(a, fs=FS):
    t = a[:, 2] / 1000.0
    q = np.arange(t[0], t[-1], 1.0 / fs)
    if len(q) < 8:
        return None
    return np.stack([np.interp(q, t, a[:, 0]), np.interp(q, t, a[:, 1])], 1)


def angulo_dir(v):
    """Índice 0..7 de la dirección (y hacia abajo): 0=derecha, 2=abajo, 4=izquierda, 6=arriba."""
    ang = np.degrees(np.arctan2(v[1], v[0])) % 360
    return int(((ang + 22.5) % 360) // 45)


def giro_total(xy):
    d = np.diff(xy, axis=0)
    ang = np.arctan2(d[:, 1], d[:, 0])
    da = np.diff(ang)
    da = (da + np.pi) % (2 * np.pi) - np.pi
    return float(np.degrees(np.sum(da)))


# ----------------------------------------------------------------------------- rasgos de un trazo
def rasgos_trazo(a):
    """Devuelve un dict con los rasgos medibles de un trazo (n, 3). Puede faltar alguno si el trazo es muy corto."""
    a = limpiar(a)
    r = {}
    if len(a) < 3:
        return r
    L = largo(a)
    dur = (a[-1, 2] - a[0, 2]) / 1000.0
    r["largo"] = L
    r["duracion_s"] = dur
    r["n_puntos"] = len(a)
    dts = np.diff(a[:, 2])
    r["dt_mediana_ms"] = float(np.median(dts))
    if L < 0.05 or dur <= 0.05:
        return r
    s = arco(a)
    tt = (a[:, 2] - a[0, 2]) / 1000.0
    # R1 perfil de velocidad en 10 tramos de tiempo (1 = velocidad media del trazo)
    q = np.linspace(0, dur, 11)
    sq = np.interp(q, tt, s)
    perfil = np.diff(sq) * 10.0 / L
    r["perfil10"] = perfil.tolist()
    r["extremos_vs_centro"] = float((perfil[0] + perfil[9]) / 2 / max((perfil[4] + perfil[5]) / 2, 1e-6))
    r["vel_media"] = L / dur
    # R6 entrada y salida: velocidad del primer y último 10 % vs. la media; ganchito (cambio de dirección)
    r["vel_inicio_rel"] = float(perfil[0])
    r["vel_final_rel"] = float(perfil[9])
    xy_s, _ = remuestreo_arco(a, L / 100.0)
    if xy_s is not None and len(xy_s) >= 40:
        # ganchito = cuánto gira la punta (primer/último 8 % del largo) DE MÁS respecto al giro
        # promedio del trazo (así la curva propia de un círculo no cuenta como gancho)
        d = np.diff(xy_s, axis=0)
        ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        tasa = (ang[-1] - ang[0]) / max(len(ang) - 1, 1)
        k = 8
        r["gancho_inicio_grados"] = float(abs(np.degrees((ang[k] - ang[0]) - tasa * k)))
        r["gancho_final_grados"] = float(abs(np.degrees((ang[-1] - ang[-1 - k]) - tasa * k)))
        r["giro_total_grados"] = giro_total(xy_s)
    # dirección inicial y de la cuerda (R10)
    k10 = int(np.searchsorted(s, 0.1 * L))
    r["dir_inicial"] = angulo_dir(a[min(k10, len(a) - 1), :2] - a[0, :2])
    cuerda = a[-1, :2] - a[0, :2]
    r["dir_cuerda"] = angulo_dir(cuerda) if np.linalg.norm(cuerda) > 0.05 else -1
    r["inicio_xy"] = a[0, :2].tolist()
    r["cierre_distancia"] = float(np.linalg.norm(cuerda))
    # señales en tiempo parejo (60 Hz)
    u = remuestreo_tiempo(a)
    if u is not None and len(u) >= 18:
        us = gaussian_filter1d(u, 1.0, axis=0)
        d1 = np.gradient(us, 1.0 / FS, axis=0)
        d2 = np.gradient(d1, 1.0 / FS, axis=0)
        v = np.hypot(d1[:, 0], d1[:, 1])
        curv = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / np.maximum(v, 1e-9) ** 3
        # R2 ley de potencia: log v contra log curvatura (se descartan 2 muestras en cada punta)
        m = (v > 0.02 * v.max()) & (curv > 1e-3) & np.isfinite(curv)
        m[:2] = False
        m[-2:] = False
        if m.sum() >= 10:
            lx, ly = np.log(curv[m]), np.log(v[m])
            if np.std(lx) > 0.1:
                b, c0 = np.polyfit(lx, ly, 1)
                pred = b * lx + c0
                r2 = 1 - np.sum((ly - pred) ** 2) / max(np.sum((ly - ly.mean()) ** 2), 1e-12)
                r["ley_potencia_pendiente"] = float(b)
                r["ley_potencia_r2"] = float(r2)
        # R4 impulsos: máximos de velocidad (suavizada 33 ms) con prominencia > 15 % del máximo
        vs = gaussian_filter1d(np.hypot(*np.gradient(u, 1.0 / FS, axis=0).T), 2.0)
        picos, _ = find_peaks(vs, prominence=0.15 * vs.max())
        r["n_picos_vel"] = int(len(picos))
        r["picos_por_unidad"] = float(len(picos) / L)
        # R5 temblor: residuo contra la línea suavizada (σ = 50 ms, corta ~3 Hz); fracción de energía en 7–12 Hz
        if len(u) >= 30:
            lisa = gaussian_filter1d(u, 3.0, axis=0)
            res = (u - lisa)[3:-3]
            res = res - res.mean(0)
            P = np.abs(np.fft.rfft(res[:, 0])) ** 2 + np.abs(np.fft.rfft(res[:, 1])) ** 2
            f = np.fft.rfftfreq(len(res), 1.0 / FS)
            banda = (f >= 2) & (f <= 30)
            if P[banda].sum() > 0:
                r["temblor_frac_7_12hz"] = float(P[(f >= 7) & (f <= 12)].sum() / P[banda].sum())
            r["temblor_rms"] = float(np.sqrt(np.mean(np.sum(res ** 2, 1))))
    return r


# ----------------------------------------------------------------------------- rasgos de un dibujo
def rasgos_dibujo(trazos, categoria=None):
    r = {"n_trazos": len(trazos)}
    pausas = []
    for k in range(1, len(trazos)):
        pausas.append(float(trazos[k][0, 2] - trazos[k - 1][-1, 2]))
    r["pausas_ms"] = pausas
    # R11 repaso: un trazo cuyo 80 % de puntos cae a menos de 0.02 de un trazo anterior
    rep = 0
    if len(trazos) > 1:
        prev = []
        for k, a in enumerate(trazos):
            xy, _ = remuestreo_arco(a, 0.01)
            if xy is None:
                continue
            if prev:
                arbol = cKDTree(np.concatenate(prev, 0))
                dist, _ = arbol.query(xy)
                if np.mean(dist < 0.02) > 0.8 and largo(a) > 0.1:
                    rep += 1
            prev.append(xy)
    r["n_repasos"] = rep
    # R9 esquinas (solo figuras): velocidad en la esquina / velocidad mediana del trazo
    if categoria in FIGURAS:
        esq_vel, n_esq = [], 0
        for a in trazos:
            a = limpiar(a)
            xy, t = remuestreo_arco(a, 0.01)
            if xy is None or len(xy) < 12:
                continue
            ds_dt = 0.01 / np.maximum(np.diff(t) / 1000.0, 1e-4)
            vel = gaussian_filter1d(ds_dt, 1.0)
            d = np.diff(xy, axis=0)
            ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
            w = 3
            giro = np.abs(ang[2 * w:] - ang[:-2 * w])  # giro en una ventana de ±3 muestras (±0.03)
            picos, _ = find_peaks(np.degrees(giro), height=45, distance=6)
            med = np.median(vel)
            for p in picos:
                i = p + w
                esq_vel.append(float(np.min(vel[max(i - 2, 0):i + 3]) / max(med, 1e-6)))
            n_esq += len(picos)
        r["esquinas_vel_rel"] = esq_vel
        r["n_esquinas_dentro_de_trazos"] = n_esq
    return r


# ----------------------------------------------------------------------------- agregados
def resumen(vals):
    v = np.asarray([x for x in vals if x is not None and np.isfinite(x)], float)
    if len(v) == 0:
        return {"n": 0}
    p = np.percentile(v, [5, 25, 50, 75, 95])
    return {"n": int(len(v)), "media": float(v.mean()), "p5": float(p[0]), "p25": float(p[1]),
            "mediana": float(p[2]), "p75": float(p[3]), "p95": float(p[4])}


def histograma(vals, n):
    v = np.asarray([x for x in vals if x >= 0], int)
    c = np.bincount(v, minlength=n)[:n]
    return (c / max(c.sum(), 1)).round(4).tolist()


def medir_conjunto(dibujos, categoria=None):
    """dibujos = lista de listas de trazos. Devuelve el dict de medidas (mismo formato para humano y máquina)."""
    T, D = [], []
    for tr in dibujos:
        D.append(rasgos_dibujo(tr, categoria))
        for k, a in enumerate(tr):
            r = rasgos_trazo(a)
            r["orden"] = k
            T.append(r)
    g = lambda key, src=T: [r[key] for r in src if key in r]  # noqa: E731
    out = {"n_dibujos": len(dibujos), "n_trazos": len(T)}
    out["muestreo_dt_mediana_ms"] = resumen(g("dt_mediana_ms"))
    out["duracion_trazo_s"] = resumen(g("duracion_s"))
    out["largo_trazo"] = resumen(g("largo"))
    out["trazos_por_dibujo"] = resumen(g("n_trazos", D))
    perf = np.asarray(g("perfil10"), float)
    if len(perf):
        out["R1_perfil_velocidad_10_tramos"] = {"media": perf.mean(0).round(4).tolist(),
                                               "p25": np.percentile(perf, 25, 0).round(4).tolist(),
                                               "p75": np.percentile(perf, 75, 0).round(4).tolist(), "n": len(perf)}
    out["R1_extremos_vs_centro"] = resumen(g("extremos_vs_centro"))
    out["R2_ley_potencia_pendiente"] = resumen(g("ley_potencia_pendiente"))
    out["R2_ley_potencia_r2"] = resumen(g("ley_potencia_r2"))
    # R3 isocronía: pendiente de log(duración) contra log(largo) entre trazos
    L = np.asarray([r["largo"] for r in T if r.get("duracion_s", 0) > 0.05 and r.get("largo", 0) > 0.05])
    du = np.asarray([r["duracion_s"] for r in T if r.get("duracion_s", 0) > 0.05 and r.get("largo", 0) > 0.05])
    if len(L) > 20:
        b, _ = np.polyfit(np.log(L), np.log(du), 1)
        out["R3_isocronia_pendiente_logdur_loglargo"] = float(b)
    out["R4_picos_velocidad_por_trazo"] = resumen(g("n_picos_vel"))
    out["R4_picos_por_unidad_de_largo"] = resumen(g("picos_por_unidad"))
    out["R5_temblor_frac_energia_7_12hz"] = resumen(g("temblor_frac_7_12hz"))
    out["R5_temblor_rms"] = resumen(g("temblor_rms"))
    out["R6_vel_inicio_rel"] = resumen(g("vel_inicio_rel"))
    out["R6_vel_final_rel"] = resumen(g("vel_final_rel"))
    out["R6_gancho_inicio_grados"] = resumen(g("gancho_inicio_grados"))
    out["R6_gancho_final_grados"] = resumen(g("gancho_final_grados"))
    # R7 frenar al apuntar: velocidad final de trazos que cierran (vuelven a su inicio) contra los que no
    cierran = [r["vel_final_rel"] for r in T if "vel_final_rel" in r and r["largo"] > 1.5 and r["cierre_distancia"] < 0.1]
    abiertos = [r["vel_final_rel"] for r in T if "vel_final_rel" in r and r["cierre_distancia"] >= 0.3]
    out["R7_vel_final_rel_trazos_que_cierran"] = resumen(cierran)
    out["R7_vel_final_rel_trazos_abiertos"] = resumen(abiertos)
    # R8 cierres (trazos con giro de más de 270°, es decir, que dan casi una vuelta)
    vueltas = [r for r in T if abs(r.get("giro_total_grados", 0)) > 270 and r["largo"] > 1.5]
    if vueltas:
        out["R8_cierre_distancia_rel"] = resumen([r["cierre_distancia"] for r in vueltas])
        out["R8_giro_total_abs_grados"] = resumen([abs(r["giro_total_grados"]) for r in vueltas])
        out["R8_frac_se_pasa_de_360"] = float(np.mean([abs(r["giro_total_grados"]) > 360 for r in vueltas]))
        # y hacia abajo: giro positivo = sentido del reloj tal como se ve en pantalla
        out["R10_frac_vueltas_sentido_reloj"] = float(np.mean([r["giro_total_grados"] > 0 for r in vueltas]))
        # dónde empieza la vuelta respecto al centro del trazo (8 sectores, como direcciones desde el centro)
        out["n_vueltas"] = len(vueltas)
    out["R9_esquinas_vel_rel"] = resumen([v for r in D for v in r.get("esquinas_vel_rel", [])])
    if categoria in FIGURAS:
        out["R9_esquinas_dentro_de_trazos_por_dibujo"] = resumen(g("n_esquinas_dentro_de_trazos", D))
    out["R10_dir_inicial_8"] = {"orden": DIRS8, "frac": histograma(g("dir_inicial"), 8)}
    out["R10_dir_cuerda_8"] = {"orden": DIRS8, "frac": histograma(g("dir_cuerda"), 8)}
    p0 = np.asarray([r["inicio_xy"] for r in T if r.get("orden") == 0 and "inicio_xy" in r])
    if len(p0):
        cuad = (p0[:, 0] >= 0).astype(int) + 2 * (p0[:, 1] >= 0).astype(int)  # 0 arr-izq, 1 arr-der, 2 ab-izq, 3 ab-der
        out["R10_primer_trazo_cuadrante"] = {"orden": ["arriba-izquierda", "arriba-derecha", "abajo-izquierda", "abajo-derecha"],
                                             "frac": histograma(cuad, 4)}
    out["R11_frac_dibujos_con_repaso"] = float(np.mean([r["n_repasos"] > 0 for r in D])) if D else None
    out["R13_pausa_entre_trazos_ms"] = resumen([p for r in D for p in r["pausas_ms"]])
    return out


def inicio_vuelta_sector(a):
    """Sector (8) donde empieza una vuelta, visto desde el centro de su caja: 6 = arriba."""
    a = np.asarray(a)
    c = (a[:, :2].min(0) + a[:, :2].max(0)) / 2
    return angulo_dir(a[0, :2] - c)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--por-categoria", type=int, default=3000)
    ap.add_argument("--semilla", type=int, default=0)
    a = ap.parse_args()
    rng = np.random.default_rng(a.semilla)
    res = {"_fuente": "Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0, "
                      "https://github.com/googlecreativelab/quickdraw-dataset",
           "_como": f"python -I herramientas/trazo_medidas.py --por-categoria {a.por_categoria} --semilla {a.semilla}",
           "_unidades": "x,y: lado mayor del dibujo = 1 (y hacia abajo); t en ms; velocidades relativas: 1 = media del trazo",
           "_fecha": time.strftime("%Y-%m-%d %H:%M"),
           "categorias": {}}
    todos = []
    for cat in trazo_datos.categorias_disponibles():
        t0 = time.time()
        c = trazo_datos.Conjunto(cat)
        idx = rng.choice(c.n_dibujos, size=min(a.por_categoria, c.n_dibujos), replace=False)
        dibujos = [c.dibujo(int(d)) for d in idx]
        m = medir_conjunto(dibujos, cat)
        # sector de inicio de las vueltas (para circle sobre todo)
        sect = [inicio_vuelta_sector(tr) for dib in dibujos for tr in dib
                if len(tr) > 10 and abs(rasgos_trazo(tr).get("giro_total_grados", 0)) > 270 and largo(tr) > 1.5] if cat in ("circle", "smiley_face", "face") else []
        if sect:
            m["R10_inicio_de_vueltas_sector_8"] = {"orden": DIRS8, "frac": histograma(sect, 8),
                                                   "nota": "dirección desde el centro de la vuelta hasta su punto de inicio"}
        res["categorias"][cat] = m
        todos.extend(dibujos[:600])
        print(f"{cat:12s} {len(dibujos)} dibujos  {time.time() - t0:5.1f} s", flush=True)
    res["todas_mezcladas_600_por_categoria"] = medir_conjunto(todos, None)
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print("->", os.path.relpath(SALIDA, RAIZ))


if __name__ == "__main__":
    main()
