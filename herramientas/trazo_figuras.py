"""trazo_figuras.py — NIVEL 2 (T07): el PLANEADOR de figuras de varios trazos + la mano v4.

En sencillo:
  1) MEDIR ("medir"): en Quick, Draw! (circle, square, triangle, hexagon, star, octagon) mide cómo PLANEA la
     gente cada figura: en cuántos trazos, dónde empieza cada trazo (en qué ángulo alrededor del centro),
     en qué dirección va (contra o a favor del reloj), cuánta vuelta da (si se pasa o no llega al cerrar),
     las pausas entre trazos, la proporción ancho/alto y el giro de la figura (dónde quedan las esquinas).
     Guarda el resumen en nivel_2_figuras/plan_humano.json y cada plan suelto en planes_entreno.json.
  2) DIBUJAR (clase Planeador): sortea UN PLAN HUMANO REAL de los de entrenamiento (no lo inventa) y lo aplica
     a la figura IDEAL (círculo perfecto, polígono regular) con la proporción y el giro de esa persona.
     Cada trazo del plan se vuelve una guía y la mano v4 lo dibuja. Las pausas entre trazos son las de ese plan.
     Así nosotros seguimos mandando en la FORMA y la persona pone el ORDEN, la DIRECCIÓN y el CIERRE.

Cómo se mide "dónde va" un trazo [DECISIÓN DE DISEÑO]: el ángulo de cada punto alrededor del centro del dibujo
(y hacia arriba, como en matemáticas: ángulo positivo = contra el reloj en la pantalla). El trazo empieza en
el ángulo th0 y avanza dth (positivo = contra el reloj). Una vuelta completa = 2*pi. La estrella de cinco
picos hecha de un tirón cruzando líneas (pentagrama) da DOS vueltas; la de contorno, una.

Partición: para cada categoría se baraja con la semilla 7001; el primer 60 % es "entreno" (de ahí salen los
planes), el resto "reserva" (para el examen; ningún plan sale de ahí).

Comandos (desde la raíz del estudio; CPU, sin GPU):
  python -I herramientas/trazo_figuras.py medir            (~2 min)
Uso:
  import trazo_figuras as tf; p = tf.Planeador(); dib = p.dibujar("square", n=10, semilla=0)

Datos: Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0,
https://github.com/googlecreativelab/quickdraw-dataset
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_datos  # noqa: E402
import trazo_medidas as tm  # noqa: E402

RAIZ = trazo_datos.RAIZ
DIR_N2 = os.path.join(RAIZ, "proyectos", "02_trazo_natural", "nivel_2_figuras")
PLANES = os.path.join(DIR_N2, "planes_entreno.json")
RESUMEN = os.path.join(DIR_N2, "plan_humano.json")
FIGS = ["circle", "square", "triangle", "hexagon", "star", "octagon"]
LADOS = {"square": 4, "triangle": 3, "hexagon": 6, "octagon": 8, "star": 5}
SEMILLA_PARTICION = 7001
FRAC_ENTRENO = 0.6
DOS_PI = 2 * np.pi


def particion(cat):
    """Índices de dibujos (entreno, reserva) de una categoría. Siempre la misma."""
    c = trazo_datos.Conjunto(cat)
    orden = np.random.default_rng(SEMILLA_PARTICION).permutation(c.n_dibujos)
    k = int(FRAC_ENTRENO * c.n_dibujos)
    return c, orden[:k], orden[k:]


# ============================================================================= medir un plan humano
def angulos(xy, c):
    """Ángulo (y hacia arriba) de cada punto alrededor de c, sin saltos."""
    return np.unwrap(np.arctan2(-(xy[:, 1] - c[1]), xy[:, 0] - c[0]))


def esquinas(trazos):
    """Puntos de esquina (giro > 45 grados en ±0.03) como en trazo_medidas R9."""
    from scipy.signal import find_peaks
    out = []
    for a in trazos:
        xy, _ = tm.remuestreo_arco(a, 0.01)
        if xy is None or len(xy) < 12:
            continue
        d = np.diff(xy, axis=0)
        ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        w = 3
        giro = np.abs(ang[2 * w:] - ang[:-2 * w])
        picos, _ = find_peaks(np.degrees(giro), height=45, distance=6)
        out.extend(xy[p + w] for p in picos)
    return np.asarray(out).reshape(-1, 2)


def plan_de(trazos, cat):
    """Devuelve (plan, motivo_rechazo). plan = dict con los trazos (th0, dth, dur_ms, pausa_ms antes)."""
    trazos = [tm.limpiar(a) for a in trazos]
    trazos = [a for a in trazos if len(a) >= 3]
    if not trazos:
        return None, "vacío"
    if len(trazos) > 8:
        return None, "más de 8 trazos"
    rs = [tm.remuestreo_arco(a, 0.01)[0] for a in trazos]
    if any(r is None for r in rs):
        return None, "trazo diminuto"
    todo = np.concatenate(rs, 0)
    c = todo.mean(0)
    lado = max(np.ptp(todo, 0).max(), 1e-6)
    tr = []
    for k, (a, r) in enumerate(zip(trazos, rs)):
        dist = np.hypot(*(r - c).T) / lado
        if dist.min() < (0.03 if cat == "star" else 0.12):   # el pentagrama pasa cerca del centro [DECISIÓN DE DISEÑO]
            return None, "un trazo pasa por el centro"
        th = angulos(r, c)
        pausa = float(a[0, 2] - trazos[k - 1][-1, 2]) if k else 0.0
        tr.append(dict(th0=float(np.arctan2(-(r[0, 1] - c[1]), r[0, 0] - c[0])), dth=float(th[-1] - th[0]),
                       dur_ms=float(a[-1, 2] - a[0, 2]), pausa_ms=pausa,
                       x0=float(r[0, 0]), y0=float(r[0, 1])))
    vueltas = sum(abs(t["dth"]) for t in tr) / DOS_PI
    esperadas = 2.0 if (cat == "star" and vueltas > 1.6) else 1.0
    if not (0.75 * esperadas <= vueltas <= 1.45 * esperadas):
        return None, "no da la vuelta esperada"
    # hueco de cierre: del final del último trazo al inicio del primero, en fracción del tamaño
    hueco = float(np.hypot(*(trazos[-1][-1, :2] - trazos[0][0, :2])) / lado)
    w, h = np.ptp(todo[:, 0]), np.ptp(todo[:, 1])
    fase = None
    if cat in LADOS and cat != "star":
        n = LADOS[cat]
        E = esquinas(trazos)
        if len(E) >= 2:
            ang = np.arctan2(-(E[:, 1] - c[1]), E[:, 0] - c[0])
            fase = float(np.angle(np.mean(np.exp(1j * n * ang))) / n)   # dónde caen las esquinas, módulo 2*pi/n
    return dict(cat=cat, n=len(tr), trazos=tr, vueltas=float(vueltas), hueco=hueco,
                ancho=float(w), alto=float(h), fase=fase,
                tipo=("pentagrama" if esperadas == 2.0 else "contorno") if cat == "star" else None), None


def cuantiles(v, q=(5, 25, 50, 75, 95)):
    v = np.asarray([x for x in v if x is not None], float)
    if len(v) == 0:
        return None
    return {f"p{k}": round(float(np.percentile(v, k)), 4) for k in q}


def sector(th):
    """Ocho sectores de 45 grados; 'arriba' = 90 grados (y hacia arriba)."""
    nombres = ["derecha", "arriba-derecha", "arriba", "arriba-izquierda", "izquierda", "abajo-izquierda", "abajo", "abajo-derecha"]
    return nombres[int(np.floor(((th + np.pi / 8) % DOS_PI) / (np.pi / 4))) % 8]


def medir(max_por_cat=None):
    os.makedirs(DIR_N2, exist_ok=True)
    planes, resumen = [], {"fuente": "Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0",
                           "script": "python -I herramientas/trazo_figuras.py medir",
                           "particion": f"semilla {SEMILLA_PARTICION}, primer {int(FRAC_ENTRENO*100)} % = entreno",
                           "convencion": "ángulos con y hacia arriba; dth > 0 = contra el reloj en la pantalla",
                           "categorias": {}}
    for cat in FIGS:
        c, ent, _ = particion(cat)
        if max_por_cat:
            ent = ent[:max_por_cat]
        rech, mios = {}, []
        for d in ent:
            p, motivo = plan_de(c.dibujo(d), cat)
            if p is None:
                rech[motivo] = rech.get(motivo, 0) + 1
                continue
            p["dibujo"] = int(d)
            p["id"] = str(c.ids[d])
            p["escala"] = float(c.escala[d])
            mios.append(p)
        planes.extend(mios)
        n_tr = np.asarray([p["n"] for p in mios])
        primero = [p["trazos"][0] for p in mios]
        todos = [t for p in mios for t in p["trazos"]]
        sec = {}
        for t in primero:
            s = sector(t["th0"])
            sec[s] = sec.get(s, 0) + 1
        r = {"dibujos_mirados": int(len(ent)), "planes_aceptados": len(mios),
             "rechazados": rech,
             "n_trazos": {str(k): round(float(np.mean(n_tr == k)), 4) for k in range(1, 9) if np.any(n_tr == k)},
             "primer_trazo_contra_reloj": round(float(np.mean([t["dth"] > 0 for t in primero])), 4),
             "todos_los_trazos_contra_reloj": round(float(np.mean([t["dth"] > 0 for t in todos])), 4),
             "primer_trazo_empieza_en": {k: round(v / len(primero), 4) for k, v in sorted(sec.items(), key=lambda kv: -kv[1])},
             "vueltas_totales": cuantiles([p["vueltas"] for p in mios]),
             "se_pasa_de_la_vuelta": round(float(np.mean([p["vueltas"] > (2.0 if p["tipo"] == "pentagrama" else 1.0) for p in mios])), 4),
             "hueco_cierre_frac": cuantiles([p["hueco"] for p in mios]),
             "pausa_entre_trazos_ms": cuantiles([t["pausa_ms"] for p in mios for t in p["trazos"][1:]]),
             "duracion_trazo_ms": cuantiles([t["dur_ms"] for t in todos]),
             "ancho_entre_alto": cuantiles([p["ancho"] / max(p["alto"], 1e-6) for p in mios]),
             "fraccion_de_vuelta_por_trazo": cuantiles([abs(t["dth"]) / DOS_PI for t in todos])}
        if cat in LADOS and cat != "star":
            n = LADOS[cat]
            f = np.degrees([p["fase"] for p in mios if p["fase"] is not None])
            r["fase_esquinas_grados"] = {"nota": f"ángulo de las esquinas módulo {360 // n}; ver docstring", **(cuantiles(f) or {})}
        if cat == "star":
            r["tipo"] = {t: round(float(np.mean([p["tipo"] == t for p in mios])), 4) for t in ["pentagrama", "contorno"]}
        resumen["categorias"][cat] = r
        print(cat, "planes", len(mios), "de", len(ent), "| trazos", r["n_trazos"], "| contra reloj", r["primer_trazo_contra_reloj"], flush=True)
    with open(PLANES, "w", encoding="utf8") as fh:
        json.dump(planes, fh)
    with open(RESUMEN, "w", encoding="utf8") as fh:
        json.dump(resumen, fh, ensure_ascii=False, indent=2)
    print("guardé", os.path.relpath(RESUMEN, RAIZ), "y", os.path.relpath(PLANES, RAIZ))


# ============================================================================= la figura ideal
def figura_ideal(cat, plan, rng):
    """Polilínea cerrada de la figura perfecta, girada y estirada como la figura de esa persona."""
    if cat == "circle":
        u = np.linspace(0, DOS_PI, 721)
        P = np.stack([np.cos(u), -np.sin(u)], 1)
    elif cat == "star":
        if plan.get("tipo") == "pentagrama":
            ang = np.pi / 2 + np.arange(0, 5 * 144, 144) * np.pi / 180 * -1   # de punta en punta saltando una
            ang = np.concatenate([ang, ang[:1]])
            V = np.stack([np.cos(ang), -np.sin(ang)], 1)
        else:
            k = np.arange(11)
            ang = np.pi / 2 + k * np.pi / 5
            rad = np.where(k % 2 == 0, 1.0, 0.382)                 # radio interior del pentagrama regular (cálculo)
            V = np.stack([rad * np.cos(ang), -rad * np.sin(ang)], 1)
        P = V
    else:
        n = LADOS[cat]
        fase = plan.get("fase")
        if fase is None:                                               # sin esquinas medidas: la postura común
            fase = {"square": np.pi / 4, "triangle": np.pi / 2, "hexagon": 0.0, "octagon": np.pi / 8}[cat]
        ang = fase + np.arange(n + 1) * DOS_PI / n
        P = np.stack([np.cos(ang), -np.sin(ang)], 1)
    # estirar para tener el ancho y alto de esa persona [DECISIÓN DE DISEÑO]
    mn, mx = P.min(0), P.max(0)
    P = (P - (mn + mx) / 2) / (mx - mn) * np.array([plan["ancho"], plan["alto"]])
    return P


_CONJ = {}


def puntos_humanos(plan):
    """Los puntos (cada 0.01) del dibujo humano del plan, en el mismo marco (lado mayor 1, centro de la caja en 0)."""
    cat = plan["cat"]
    if cat not in _CONJ:
        _CONJ[cat] = trazo_datos.Conjunto(cat)
    rs = [tm.remuestreo_arco(tm.limpiar(a), 0.01)[0] for a in _CONJ[cat].dibujo(plan["dibujo"]) if len(a) >= 3]
    return np.concatenate([r for r in rs if r is not None], 0)


def humanizar_forma(cat, P, plan, lam):
    """Mueve la figura ideal hacia la forma de la persona del plan. lam = 0: ideal; lam = 1: como la persona.
    Polígonos y estrellas: cada vértice ideal va hacia el punto humano más lejano en esa dirección (dentro de su
    sector); en la estrella de contorno, los vértices de adentro van al punto humano más cercano al centro.
    Círculo: el radio humano por ángulo (36 sectores, mediana), suavizado a las primeras 4 ondas. [DECISIÓN DE DISEÑO]"""
    if lam <= 0:
        return P
    H = puntos_humanos(plan)
    c = H.mean(0)
    cP = P[:-1].mean(0)
    angH = np.arctan2(-(H[:, 1] - c[1]), H[:, 0] - c[0])
    radH = np.hypot(*(H - c).T)
    if cat == "circle":
        nb = 36
        bordes = np.linspace(-np.pi, np.pi, nb + 1)
        angP = np.arctan2(-(P[:, 1] - cP[1]), P[:, 0] - cP[0])
        radP = np.hypot(*(P - cP).T)
        cajaH = np.clip(np.digitize(angH, bordes) - 1, 0, nb - 1)
        cajaP = np.clip(np.digitize(angP, bordes) - 1, 0, nb - 1)
        razon = np.full(nb, np.nan)
        for b in range(nb):
            if np.any(cajaH == b) and np.any(cajaP == b):
                razon[b] = np.median(radH[cajaH == b]) / max(np.median(radP[cajaP == b]), 1e-6)
        ok = ~np.isnan(razon)
        if ok.sum() < 6:
            return P
        centros = (bordes[:-1] + bordes[1:]) / 2
        razon = np.interp(centros, centros[ok], razon[ok], period=DOS_PI)
        F = np.fft.rfft(razon)
        F[5:] = 0                                              # solo ondas lentas
        razon = np.fft.irfft(F, nb)
        f = np.interp(angP, centros, razon, period=DOS_PI)
        f = 1 + lam * (np.clip(f, 0.5, 1.5) - 1)
        return cP + (P - cP) * f[:, None] + lam * (c - cP)
    V = P[:-1].copy()
    nV = len(V)
    angV = np.arctan2(-(V[:, 1] - cP[1]), V[:, 0] - cP[0])
    radV = np.hypot(*(V - cP).T)
    afuera = radV > 0.7 * radV.max()
    n_afuera = max(int(afuera.sum()), 3)
    W = V.copy()
    for i in range(nV):
        dif = np.abs((angH - angV[i] + np.pi) % DOS_PI - np.pi)
        ancho = np.pi / n_afuera if afuera[i] else np.pi / (2 * n_afuera)
        sel = np.flatnonzero(dif < ancho)
        if len(sel) == 0:
            continue
        if afuera[i]:
            u = (V[i] - cP) / max(radV[i], 1e-9)
            k = sel[np.argmax((H[sel] - c) @ u)]
        else:
            k = sel[np.argmin(radH[sel])]
        W[i] = V[i] + lam * (H[k] - V[i])
    return np.vstack([W, W[:1]])


def por_angulo(P):
    """Para recorrer la figura por ángulo: puntos finos y su ángulo creciente (una vuelta de la figura)."""
    import trazo_mano as m1
    Q = m1.remuestrear(P, 0.002)
    c = Q[:-1].mean(0)
    a = angulos(Q, c)
    if a[-1] < a[0]:
        Q, a = Q[::-1].copy(), angulos(Q[::-1], c)
    return Q, a, c


def tramo(Q, a, th0, dth, rng):
    """La parte de la figura entre el ángulo th0 y th0 + dth (dth puede ser negativo o pasar de una vuelta)."""
    A = a[-1] - a[0]                                     # 2*pi o 4*pi (pentagrama)
    if not np.isfinite(A) or A < np.pi:                  # figura deformada: sin esto "vueltas" crecía sin fin (MemoryError de 24 GB, 2026-11-28)
        A = DOS_PI
    # elegir en qué vuelta de la figura cae th0 (en el pentagrama hay dos lugares con ese ángulo)
    base = a[0] + ((th0 - a[0]) % (DOS_PI))
    if A > 3 * np.pi and rng.random() < 0.5:
        base += DOS_PI
    lo, hi = sorted([base, base + dth])
    vueltas = range(int(np.floor((lo - a[0]) / A)) - 1, int(np.ceil((hi - a[0]) / A)) + 1)
    if len(vueltas) > 8:
        vueltas = range(vueltas.start, vueltas.start + 8)
    aa = np.concatenate([a[:-1] + k * A for k in vueltas])
    QQ = np.concatenate([Q[:-1] for _ in vueltas])
    dentro = (aa > lo) & (aa < hi)
    ini = np.array([np.interp(lo, aa, QQ[:, 0]), np.interp(lo, aa, QQ[:, 1])])
    fin = np.array([np.interp(hi, aa, QQ[:, 0]), np.interp(hi, aa, QQ[:, 1])])
    T = np.vstack([ini, QQ[dentro], fin])
    return T if dth >= 0 else T[::-1].copy()


class Planeador:
    def __init__(self, mano=None, lam=0.0):
        """lam: cuánto se parece la FORMA a la de la persona del plan (0 = figura ideal, 1 = como la persona)."""
        with open(PLANES, encoding="utf8") as fh:
            self.planes = json.load(fh)
        self.por_cat = {}
        for p in self.planes:
            self.por_cat.setdefault(p["cat"], []).append(p)
        self.mano = mano
        self.lam = lam

    def planear(self, cat, rng):
        """Sortea un plan humano y devuelve (plan, guías) sobre la figura ideal (movida hacia la humana según lam)."""
        import trazo_mano as m1
        plan = self.por_cat[cat][rng.integers(len(self.por_cat[cat]))]
        P = humanizar_forma(cat, figura_ideal(cat, plan, rng), plan, self.lam)
        Q, a, _ = por_angulo(P)
        guias = [m1.guia_de(tramo(Q, a, t["th0"], t["dth"], rng)) for t in plan["trazos"]]
        return plan, guias, P

    def dibujar(self, cat, n=10, semilla=0):
        """n dibujos de la categoría. Cada uno: dict(plan, guias, figura, trazos=[(m,3) con t del dibujo])."""
        if self.mano is None:
            import trazo_mano_v4 as m4
            self.mano = m4.ManoV4()
        rng = np.random.default_rng(semilla)
        items = [self.planear(cat, rng) for _ in range(n)]
        planas = [g for _, gs, _ in items for g in gs]
        hechos = self.mano.dibujar(planas, semilla=semilla + 1)
        out, k = [], 0
        for plan, gs, P in items:
            trazos, t = [], 0.0
            for j, g in enumerate(gs):
                a = hechos[k].copy()
                k += 1
                if j:
                    t += plan["trazos"][j]["pausa_ms"]
                a[:, 2] += t
                t = a[-1, 2]
                trazos.append(a)
            out.append(dict(plan=plan, guias=gs, figura=P, trazos=trazos))
        return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["medir"])
    ap.add_argument("--max", type=int, default=None)
    a = ap.parse_args()
    medir(a.max)


if __name__ == "__main__":
    main()
