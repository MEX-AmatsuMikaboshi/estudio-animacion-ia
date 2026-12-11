"""T09 · El puente, paso 2: ¿cuánto tiembla el line art de U01 y a qué escala / lambda tiembla igual la mano?

En sencillo:
  - "Temblor" de un trazo = cuánto se aparta el trazo de él mismo suavizado [DECISIÓN DE DISEÑO]:
      1) se remuestrea cada 1 px a lo largo del trazo;
      2) se suaviza con una campana (gaussiana) de SIGMA px;
      3) temblor = distancia media (en px) entre cada punto y su versión suavizada, sin los 2*SIGMA px de cada punta
         (ahí el suavizado se equivoca solo).
    Se mide con tres campanas: 1,5 px (temblor fino), 3 y 6 px (ondulación).
    Suavizar una CURVA también la mueve un poco (la acorta por dentro): eso no es temblor. Por eso se da también el
    "temblor neto" = temblor del trazo - temblor de la guía (que no tiembla, pero tiene la misma curvatura).
  - "Apartamiento" = distancia media (px) de cada punto a la guía sin temblor (la misma cuenta que ojo.py).
  - El line art es el calco U01 v4.1 (pruebas/calco_trazos/U01_v4_1/trazos_v4.json, 480 px). OJO: calcar.py ya
    suavizó la línea central con sigma = 1,2 px de trabajo (calcar_trazos_v4_2_respaldo.py, línea 256), así que el
    temblor fino de U01 que medimos es un PISO (la tinta original puede temblar un poco más). Se usan solo los trazos
    de 20 px o más.
  - La mano (v8 c3, en el procesador) dibuja esos mismos trazos con la guía = el trazo de U01 SUAVIZADO con SIGMA_GUIA = 8 px
    (o sea, la forma sin su temblor), porque así le llegan los trazos de motor_trazos.py: sin temblor ninguno. La
    pregunta es: ¿con qué escala (qué tamaño en px vale "1" para la mano) y con qué lambda (cuánto humanizar) le
    devuelve la mano al trazo un temblor como el de U01?
  - Escalas probadas (px que valen 1 para la mano): la cara entera (lado mayor de todos los trazos), 240, 120 y
    83,5 (el tamaño del ojo del paso 1). Lambda: 1; con lambda < 1 el apartamiento se escala tal cual
    (punto = guía + lambda * (mano - guía), como en ojo.py), así que el temblor se mide también en 0,75, 0,5 y 0,25.
  - Tope: como mucho MAX_TRAZOS trazos (sorteados con semilla fija) y guías de como mucho MAX_LARGO unidades de la
    mano (más largas que lo que aprendió en Quick, Draw!); los que se pasan se cuentan y no se dibujan.
Comando (desde la raíz; en el procesador, sin GPU):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/temblor_u01.py
Salida (en esta carpeta): temblor_u01.json, temblor_u01_hoja.png (U01 / guía sin temblor / mano en dos escalas),
  temblor_u01_tabla.png (temblor contra escala y lambda).
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter1d

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
sys.path.insert(0, str(RAIZ / "herramientas"))
import trazo_mano as m1  # noqa: E402
import trazo_mano_v8 as m8  # noqa: E402

CALCO = RAIZ / "pruebas/calco_trazos/U01_v4_1/trazos_v4.json"
PT = RAIZ / "proyectos/02_trazo_natural/nivel_3_rasgos/mano_v8_c3.pt"
MIN_PX = 20.0
SIGMAS = [1.5, 3.0, 6.0]
SIGMA_GUIA = 8.0
ESCALAS = ["cara", 240.0, 120.0, 83.5]
LAMBDAS = [1.0, 0.75, 0.5, 0.25]
MAX_TRAZOS = 150
MAX_LARGO = 4.0
LOTE = 24
SEMILLA = 9200


def cada_px(P, paso=1.0):
    P = np.asarray(P, float)[:, :2]
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    if s[-1] < 1e-6:
        return P[:1]
    q = np.arange(0, s[-1] + 1e-9, paso)
    return np.stack([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])], 1)


def suavizar(Q, sigma):
    return np.stack([gaussian_filter1d(Q[:, 0], sigma, mode="nearest"),
                     gaussian_filter1d(Q[:, 1], sigma, mode="nearest")], 1)


def temblor(P, sigma):
    """Temblor (px) de un trazo en px: distancia media al mismo trazo suavizado, sin las puntas. None si es corto."""
    Q = cada_px(P)
    corte = int(np.ceil(2 * sigma))
    if len(Q) < 2 * corte + 5:
        return None
    S = suavizar(Q, sigma)
    d = np.hypot(*(Q - S).T)[corte:-corte]
    return float(d.mean())


def curva(Q, sub=8):
    """Catmull-Rom centrípeta por los puntos de Q (px): la línea pasa por cada punto de la mano pero sin picos
    entre uno y otro (como una pluma que se mueve sin saltos) [DECISIÓN DE DISEÑO]. sub = puntos por tramo."""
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


def apartamiento(P, G):
    """Distancia media (px) de cada punto de P (cada 1 px) a la guía G (cada 1 px)."""
    Q = cada_px(P)
    d = np.hypot(Q[:, None, 0] - G[None, :, 0], Q[:, None, 1] - G[None, :, 1]).min(1)
    return float(d.mean())


def neto(vals, base):
    """Temblor neto por trazo = temblor - temblor de su guía (misma curvatura, sin temblor)."""
    return [v - base[k] for k, v in vals.items() if v is not None and base.get(k) is not None]


def largo(P):
    return float(np.sum(np.hypot(*np.diff(np.asarray(P, float)[:, :2], axis=0).T)))


def resumen(v):
    v = np.asarray([x for x in v if x is not None], float)
    return dict(n=int(len(v)), media=round(float(v.mean()), 4), mediana=round(float(np.median(v)), 4),
                p10=round(float(np.percentile(v, 10)), 4), p90=round(float(np.percentile(v, 90)), 4))


def main():
    t0 = time.time()
    d = json.loads(CALCO.read_text(encoding="utf-8"))
    todos = [np.asarray(t["puntos_px"], float) for t in d["trazos"] if len(t["puntos_px"]) >= 2]
    todo = np.concatenate(todos)
    lado_cara = float(max(todo.max(0) - todo.min(0)))
    largos = [largo(P) for P in todos]
    cand = [k for k, L in enumerate(largos) if L >= MIN_PX]
    rng = np.random.default_rng(SEMILLA)
    elegidos = sorted(rng.permutation(cand)[:MAX_TRAZOS].tolist()) if len(cand) > MAX_TRAZOS else cand
    print(f"calco: {len(todos)} trazos, {len(cand)} de >= {MIN_PX:g} px, uso {len(elegidos)}; cara {lado_cara:.1f} px",
          flush=True)

    # 1) temblor del line art de U01 (todos los de >= 20 px) y de la guía sin temblor
    res = dict(calco=str(CALCO.relative_to(RAIZ)), lado_cara_px=round(lado_cara, 1), min_px=MIN_PX,
               trazos_total=len(todos), trazos_20px=len(cand), trazos_usados=len(elegidos),
               nota=("temblor = distancia media (px) de cada punto, cada 1 px, al mismo trazo suavizado con una "
                     "gaussiana de sigma px, sin 2*sigma px en cada punta. El calco ya viene suavizado con sigma "
                     "1,2 px (calcar.py): el temblor fino de U01 es un piso."),
               u01={}, guia={}, mano={})
    guias_px = {k: suavizar(cada_px(todos[k]), SIGMA_GUIA) for k in elegidos}
    for s in SIGMAS:
        res["u01"][f"sigma_{s:g}"] = resumen([temblor(todos[k], s) for k in cand])
        res["u01"][f"sigma_{s:g}_usados"] = resumen([temblor(todos[k], s) for k in elegidos])
        res["guia"][f"sigma_{s:g}"] = resumen([temblor(guias_px[k], s) for k in elegidos])
        base_g = {k: temblor(guias_px[k], s) for k in elegidos}
        res["u01"][f"neto_sigma_{s:g}"] = resumen(neto({k: temblor(todos[k], s) for k in elegidos}, base_g))
    res["u01"]["apartamiento_px"] = resumen([apartamiento(todos[k], guias_px[k]) for k in elegidos])
    base = {s: {k: temblor(guias_px[k], s) for k in elegidos} for s in SIGMAS}

    # 2) la mano a cada escala
    mano = m8.ManoV8(ruta=str(PT))
    dibujos = {}
    for esc in ESCALAS:
        S = lado_cara if esc == "cara" else float(esc)
        nombre = "cara" if esc == "cara" else f"{esc:g}"
        G = {}
        fuera = 0
        for k in elegidos:
            g = guias_px[k]
            c = (g.min(0) + g.max(0)) / 2
            gu = m1.remuestrear((g - c) / S)
            if largo(gu) > MAX_LARGO:
                fuera += 1
                continue
            G[k] = (gu, c)
        ks = sorted(G, key=lambda k: len(G[k][0]))
        hechos = {}
        for i in range(0, len(ks), LOTE):
            grupo = ks[i:i + LOTE]
            out = mano.dibujar([G[k][0] for k in grupo], semilla=SEMILLA + i)
            for k, H in zip(grupo, out):
                hechos[k] = H
        fila = dict(px_por_unidad=round(S, 1), dibujados=len(hechos), fuera_por_largos=fuera, lambdas={})
        pasos = np.concatenate([np.hypot(*np.diff(H[:, :2], axis=0).T) * S for H in hechos.values()])
        fila["paso_px"] = dict(mediana=round(float(np.median(pasos)), 2), p90=round(float(np.percentile(pasos, 90)), 2))
        for lam in LAMBDAS:
            por_s = {}
            Qs = {}
            for k, H in hechos.items():
                gu, c = G[k]
                idx = np.argmin(np.hypot(H[:, None, 0] - gu[None, :, 0], H[:, None, 1] - gu[None, :, 1]), 1)
                Qs[k] = (gu[idx] + lam * (H[:, :2] - gu[idx])) * S + c
            for s in SIGMAS:
                vals = {k: temblor(Q, s) for k, Q in Qs.items()}
                por_s[f"sigma_{s:g}"] = resumen(list(vals.values()))
                por_s[f"neto_sigma_{s:g}"] = resumen(neto(vals, base[s]))
            por_s["apartamiento_px"] = resumen([apartamiento(Q, guias_px[k]) for k, Q in Qs.items()])
            if lam == 1.0:   # la misma mano, pero la línea pasa por sus puntos con una curva suave
                Cs = {k: curva(Q) for k, Q in Qs.items()}
                for s_ in SIGMAS:
                    por_s[f"curva_neto_sigma_{s_:g}"] = resumen(neto({k: temblor(C, s_) for k, C in Cs.items()}, base[s_]))
                por_s["curva_apartamiento_px"] = resumen([apartamiento(C, guias_px[k]) for k, C in Cs.items()])
            fila["lambdas"][f"{lam:g}"] = por_s
        dur = [float(H[-1, 2]) for H in hechos.values()]
        fila["duracion_media_ms"] = round(float(np.mean(dur)), 1)
        res["mano"][nombre] = fila
        dibujos[nombre] = (S, G, hechos)
        l1 = fila["lambdas"]["1"]
        print(f"escala {nombre} ({S:.1f} px = 1): {len(hechos)} trazos, fuera {fuera}; paso {fila['paso_px']}; "
              f"lambda 1 -> neto 1.5/3/6: {l1['neto_sigma_1.5']['mediana']:.3f} / {l1['neto_sigma_3']['mediana']:.3f}"
              f" / {l1['neto_sigma_6']['mediana']:.3f} px; apartamiento {l1['apartamiento_px']['mediana']:.3f} px "
              f"({time.time() - t0:.0f} s)", flush=True)

    # 3) lambda que iguala la mediana de U01 en cada escala (interpolando; el apartamiento crece con lambda)
    elegir = {}
    for nombre, fila in res["mano"].items():
        e = {}
        for s in [f"neto_sigma_{x:g}" for x in SIGMAS] + ["apartamiento_px"]:
            meta = res["u01"][s]["mediana"]
            xs = [0.0] + sorted(float(l) for l in fila["lambdas"])
            ys = [0.0] + [fila["lambdas"][f"{l:g}"][s]["mediana"] for l in xs[1:]]
            if meta <= ys[0]:
                e[s] = 0.0
            elif meta > max(ys):
                e[s] = f"más de 1 (con lambda 1 llega al {100 * max(ys) / meta:.0f} %)"
            else:
                e[s] = round(float(np.interp(meta, ys, xs)), 3)
        elegir[nombre] = e
    res["lambda_que_iguala_a_u01"] = elegir
    (CARPETA / "temblor_u01.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4) hoja: 6 trazos largos; columnas = U01 / guía sin temblor / mano (cara, lambda 1) / mano (83,5, lambda 1)
    try:
        fuente = ImageFont.truetype("arial.ttf", 14)
    except OSError:
        fuente = ImageFont.load_default()
    comunes = [k for k in elegidos if all(k in dibujos[n][2] for n in dibujos)]
    muestra = sorted(comunes, key=lambda k: -largos[k])[:12:2]
    cols = ["U01 (calco)", "guía sin temblor", "mano, escala cara", "mano, escala 240",
            "mano 240 + curva suave", "mano, escala 120"]
    nombres_col = [None, None, "cara", "240", "240", "120"]
    tam, cab = 300, 24
    hoja = Image.new("RGB", (tam * len(cols), cab + tam * len(muestra)), (255, 255, 255))
    dr = ImageDraw.Draw(hoja)
    for c, n in enumerate(cols):
        dr.text((c * tam + 6, 5), n, fill=(0, 0, 0), font=fuente)
    for r, k in enumerate(muestra):
        P = cada_px(todos[k])
        lo, hi = P.min(0), P.max(0)
        zoom = min((tam - 20) / max(hi[0] - lo[0], 1), (tam - 20) / max(hi[1] - lo[1], 1), 6.0)
        org = (lo + hi) / 2

        def tr(p):
            return (tam / 2 + (p[0] - org[0]) * zoom, tam / 2 + (p[1] - org[1]) * zoom)

        for c in range(len(cols)):
            im = Image.new("RGB", (tam, tam), (255, 255, 255))
            di = ImageDraw.Draw(im)
            if c == 0:
                Q = P
            elif c == 1:
                Q = guias_px[k]
            else:
                S, G, hechos = dibujos[nombres_col[c]]
                Q = hechos[k][:, :2] * S + G[k][1]
                if c == 4:
                    Q = curva(Q)
            if c >= 2:
                di.line([tr(p) for p in guias_px[k]], fill=(205, 205, 205), width=3)
            di.line([tr(p) for p in Q], fill=(20, 20, 20), width=2)
            di.text((4, tam - 18), f"trazo {k}, {largos[k]:.0f} px, zoom x{zoom:.1f}", fill=(120, 120, 120),
                    font=fuente)
            hoja.paste(im, (c * tam, cab + r * tam))
            dr.rectangle([c * tam, cab + r * tam, (c + 1) * tam - 1, cab + (r + 1) * tam - 1], outline=(220, 220, 220))
    hoja.save(CARPETA / "temblor_u01_hoja.png")

    # 5) gráfica: mediana del apartamiento por escala y lambda contra U01
    W, H = 760, 420
    im = Image.new("RGB", (W, H), (255, 255, 255))
    di = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 70, 40, W - 160, H - 50
    vmax = max([res["u01"]["apartamiento_px"]["p90"]] +
               [f["lambdas"]["1"]["apartamiento_px"]["mediana"] for f in res["mano"].values()]) * 1.15
    di.rectangle([x0, y0, x1, y1], outline=(0, 0, 0))
    di.text((x0, 10), "Apartamiento de la guía sin temblor (px, mediana por trazo) contra lambda", fill=(0, 0, 0), font=fuente)

    def pt(l, v):
        return (x0 + l * (x1 - x0), y1 - v / vmax * (y1 - y0))

    u = res["u01"]["apartamiento_px"]
    di.rectangle([x0, pt(0, u["p90"])[1], x1, pt(0, u["p10"])[1]], fill=(230, 240, 255))
    di.line([pt(0, u["mediana"]), pt(1, u["mediana"])], fill=(40, 90, 220), width=2)
    di.text((x1 + 8, pt(0, u["mediana"])[1] - 7), "U01 (mediana;\nbanda p10-p90)", fill=(40, 90, 220), font=fuente)
    colores = [(200, 40, 40), (220, 130, 20), (40, 150, 60), (120, 40, 160)]
    g0 = 0.0
    for (nombre, fila), col in zip(res["mano"].items(), colores):
        xs = [0.0] + sorted(float(l) for l in fila["lambdas"])
        ys = [g0] + [fila["lambdas"][f"{l:g}"]["apartamiento_px"]["mediana"] for l in xs[1:]]
        di.line([pt(a, b) for a, b in zip(xs, ys)], fill=col, width=2)
        di.text((x1 + 8, pt(1, ys[-1])[1] - 7), f"mano, escala {nombre}", fill=col, font=fuente)
    for l in [0, 0.25, 0.5, 0.75, 1]:
        di.text((pt(l, 0)[0] - 10, y1 + 6), f"{l:g}", fill=(0, 0, 0), font=fuente)
    for v in np.linspace(0, vmax, 5):
        di.text((x0 - 50, pt(0, v)[1] - 7), f"{v:.2f}", fill=(0, 0, 0), font=fuente)
    di.text(((x0 + x1) / 2 - 30, H - 22), "lambda", fill=(0, 0, 0), font=fuente)
    im.save(CARPETA / "temblor_u01_tabla.png")

    print(json.dumps(dict(u01=res["u01"], guia=res["guia"], lambda_que_iguala=elegir), ensure_ascii=False, indent=1))
    print(f"listo en {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
