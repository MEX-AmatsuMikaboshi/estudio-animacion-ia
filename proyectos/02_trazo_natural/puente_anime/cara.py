"""T09 · El puente, paso 4b: la CARA ENTERA de U01 dibujándose trazo por trazo con la mano (antes y después).

En sencillo:
  - Trazos: los del calco U01 v4.1 ya REARMADOS (rearmado_u01.json, paso 3). Se quitan las rayas pegadas al borde
    izquierdo o derecho de la imagen (todas sus x a menos de BORDE px del borde: son el marco, no el dibujo) y lo que
    mide menos de 1,5 px.
  - ORDEN [DECISIÓN DE DISEÑO, ajustada a lo MEDIDO en orden_cara_qd.json]: primero el trazo más grande (en Quick,
    Draw! el 82 % de las caras empieza por el más grande). Luego, en cada paso, el trazo que menos "cuesta":
        costo = salto/lado + ALFA * (1 - rango de tamaño) + BETA * altura + ruido
    (salto = distancia de la pluma al trazo; rango de tamaño 1 = el más grande; altura 0 arriba, 1 abajo). ALFA y BETA
    se escogen de una rejilla para que la correlación de Spearman entre el orden y el tamaño y entre el orden y la
    altura quede lo más cerca posible de la de la gente (−0,20 y +0,20). Cada trazo empieza por la punta más cercana
    a la pluma [DECISIÓN DE DISEÑO].
  - PAUSAS entre trazos: se sortean de las pausas reales de la gente en `face` de Quick, Draw! con un salto parecido
    (orden_cara_qd.json, `_pausas_crudas`; el lado de la cara = 1, como en Quick, Draw!) [MEDIDO].
  - LA MANO (v8 c3, en el procesador): escala = 0,46 × lado de la cara, lambda 1 y la línea trazada con la curva
    suave por sus puntos (lo decidido en el paso 2, temblor_u01.py). Guía = el trazo tal cual (sin perfeccionar).
    Trazos de menos de 0,03 de la escala (los que la mano no aprendió) se hacen de un toque en TOQUE_MS ms con
    velocidad en campana [DECISIÓN DE DISEÑO].
    REVISIÓN de la mano: si un trazo se aparta más de MAX_DESVIO_PX px de su guía o no la recorre (llega a menos del
    95 %), se repite con otra semilla, hasta REINTENTOS veces; si sigue mal, se hace "de un toque" con la duración que
    le tocaría a la velocidad mediana de la mano [DECISIÓN DE DISEÑO: en la primera corrida un trazo de la oreja se
    salió en un lazo de ~100 px].
  - Grosor: el del calco (anchos_px del punto de guía más cercano); el calco ya trae la línea que entra y sale fina
    donde la autora la hizo así.
  - ANTES = lo que hace hoy guardar_svg de motor_trazos.py (nivel_0_datos/linea_base.md): cada trazo en 180 ms a
    velocidad pareja y cada uno empieza 120 ms después del anterior (se enciman), en el orden del archivo.
Comando (desde la raíz; en el procesador, sin GPU):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/cara.py
Salida (en esta carpeta): antes_y_despues.png, cara_tira.png (12 cuadros de la mano), cara_mano.gif (la mano,
  acelerada ×VEL_GIF), cara_final.png (los dos dibujos terminados lado a lado), cara_linea_tiempo.npz, cara.json.
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.stats import spearmanr

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
sys.path.insert(0, str(RAIZ / "herramientas"))
sys.path.insert(0, str(CARPETA))
import trazo_mano as m1  # noqa: E402
import trazo_mano_v8 as m8  # noqa: E402
from temblor_u01 import curva  # noqa: E402

REARMADO = CARPETA / "rearmado_u01.json"
ORDEN_QD = CARPETA / "orden_cara_qd.json"
PT = RAIZ / "proyectos/02_trazo_natural/nivel_3_rasgos/mano_v8_c3.pt"
BORDE = 16.0
ESCALA_REL = 0.46
MIN_MANO = 0.03
TOQUE_MS = 90.0
SUB = 6
LOTE = 24
SEMILLA = 9400
RUIDO = 0.15
META_TAM, META_Y = -0.20, 0.20
VEL_GIF = 6.0
FPS_GIF = 8
MAX_CUADROS_GIF = 450
SVG_DUR, SVG_DESFASE = 180.0, 120.0
MAX_DESVIO_PX = 4.0     # si la mano se aparta más que esto de su guía, se repite el trazo
REINTENTOS = 3


def largo(P):
    return float(np.sum(np.hypot(*np.diff(P, axis=0).T))) if len(P) > 1 else 0.0


def cargar():
    d = json.loads(REARMADO.read_text(encoding="utf-8"))
    W_img = float(d.get("tamano_px", [480, 480])[0])
    out, quitados = [], 0
    for t in d["trazos"]:
        P = np.asarray(t["puntos_px"], float)
        if len(P) < 2 or largo(P) < 1.5:
            quitados += 1
            continue
        if (P[:, 0] <= BORDE).all() or (P[:, 0] >= W_img - BORDE).all():
            quitados += 1
            continue
        out.append(dict(P=P, W=np.asarray(t["anchos_px"], float)))
    return out, quitados, d.get("tamano_px", [480, 480])


def planear(trazos, lado, lo, alfa, beta, rng):
    n = len(trazos)
    tam = np.array([float(max(t["P"].max(0) - t["P"].min(0))) for t in trazos])
    rango = np.argsort(np.argsort(tam)) / max(n - 1, 1)
    altura = np.array([((t["P"][:, 1].min() + t["P"][:, 1].max()) / 2 - lo[1]) / lado for t in trazos])
    ini = np.array([t["P"][0] for t in trazos])
    fin = np.array([t["P"][-1] for t in trazos])
    quedan = np.ones(n, bool)
    k = int(np.argmax(tam))
    orden, al_reves = [k], [False]
    quedan[k] = False
    pluma = fin[k]
    while quedan.any():
        d0 = np.hypot(*(ini - pluma).T)
        d1 = np.hypot(*(fin - pluma).T)
        salto = np.minimum(d0, d1) / lado
        costo = salto + alfa * (1 - rango) + beta * altura + RUIDO * rng.standard_normal(n)
        costo[~quedan] = np.inf
        k = int(np.argmin(costo))
        rev = bool(d1[k] < d0[k])
        orden.append(k)
        al_reves.append(rev)
        quedan[k] = False
        pluma = ini[k] if rev else fin[k]
    return orden, al_reves, tam, altura


def medir_orden(orden, al_reves, trazos, tam, altura, lado, rng):
    idx = np.arange(len(orden))
    cx = np.array([(trazos[k]["P"][:, 0].min() + trazos[k]["P"][:, 0].max()) / 2 for k in orden])
    ini = np.array([trazos[k]["P"][-1 if r else 0] for k, r in zip(orden, al_reves)])
    fin = np.array([trazos[k]["P"][0 if r else -1] for k, r in zip(orden, al_reves)])
    real = float(np.hypot(*(ini[1:] - fin[:-1]).T).mean()) / lado
    p = rng.permutation(len(orden))
    bar = float(np.hypot(*(ini[p][1:] - fin[p][:-1]).T).mean()) / lado
    return dict(spearman_tamano=round(float(spearmanr(idx, tam[orden])[0]), 3),
                spearman_y=round(float(spearmanr(idx, altura[orden])[0]), 3),
                spearman_x=round(float(spearmanr(idx, cx)[0]), 3),
                salto_real=round(real, 3), salto_barajado=round(bar, 3))


def toque(P, n=12):
    """Trazo corto de un toque: puntos sobre la guía con velocidad en campana (minimum jerk) en TOQUE_MS."""
    s = np.linspace(0, 1, n)
    u = 10 * s ** 3 - 15 * s ** 4 + 6 * s ** 5
    Q = m1.remuestrear(P, paso=max(largo(P) / 40, 1e-3))
    q = np.linspace(0, 1, len(Q))
    xy = np.stack([np.interp(u, q, Q[:, 0]), np.interp(u, q, Q[:, 1])], 1)
    return np.column_stack([xy, s * TOQUE_MS])


def curva_t(Hpx):
    """Curva suave por los puntos (x, y) de Hpx y su tiempo repartido igual en cada tramo."""
    keep = np.concatenate([[True], np.hypot(*np.diff(Hpx[:, :2], axis=0).T) > 1e-6])
    H = Hpx[keep]
    if len(H) < 3:
        return H[:, :2], H[:, 2]
    C = curva(H[:, :2], sub=SUB)
    t = [H[:1, 2]]
    for i in range(len(H) - 1):
        t.append(np.linspace(H[i, 2], H[i + 1, 2], SUB + 1)[1:])
    t = np.concatenate(t)
    return C, t[:len(C)]


def anchos(C, P, W):
    out = np.empty(len(C))
    for i in range(0, len(C), 2000):
        d = np.hypot(C[i:i + 2000, None, 0] - P[None, :, 0], C[i:i + 2000, None, 1] - P[None, :, 1])
        out[i:i + 2000] = W[np.argmin(d, 1)]
    return out


class Lienzo:
    """Pinta poco a poco: cada llamada agrega los tramos con tiempo <= t."""

    def __init__(self, linea, tam, zoom):
        self.linea, self.zoom = linea, zoom
        self.im = Image.new("RGB", tam, (255, 255, 255))
        self.dr = ImageDraw.Draw(self.im)
        self.hecho = [0] * len(linea)

    def hasta(self, t):
        z = self.zoom
        for i, (C, T, A) in enumerate(self.linea):
            j = int(np.searchsorted(T, t, side="right"))
            for a in range(max(self.hecho[i], 1), j):
                w = max(1, int(round((A[a - 1] + A[a]) / 2 * z)))
                self.dr.line([(C[a - 1, 0] * z, C[a - 1, 1] * z), (C[a, 0] * z, C[a, 1] * z)], fill=(25, 25, 25),
                             width=w)
                if w > 2:
                    r = w / 2
                    self.dr.ellipse([C[a, 0] * z - r, C[a, 1] * z - r, C[a, 0] * z + r, C[a, 1] * z + r],
                                    fill=(25, 25, 25))
            self.hecho[i] = max(self.hecho[i], j)
        return self.im


def main():
    t0 = time.time()
    rng = np.random.default_rng(SEMILLA)
    trazos, quitados, tam_img = cargar()
    todo = np.concatenate([t["P"] for t in trazos])
    lo, hi = todo.min(0), todo.max(0)
    lado = float(max(hi - lo))
    S = ESCALA_REL * lado
    qd = json.loads(ORDEN_QD.read_text(encoding="utf-8"))
    print(f"{len(trazos)} trazos (quité {quitados}); lado {lado:.1f} px; escala de la mano {S:.1f} px", flush=True)

    # 1) el orden: rejilla de ALFA y BETA, la más parecida a la gente
    rejilla = []
    for alfa in [0.0, 0.02, 0.04, 0.07, 0.1, 0.15]:      # (una rejilla más gruesa, 0-2, se pasaba: -0,6 a -0,98)
        for beta in [0.0, 0.02, 0.04, 0.07, 0.1, 0.15]:
            o, r, tam, alt = planear(trazos, lado, lo, alfa, beta, np.random.default_rng(SEMILLA))
            m = medir_orden(o, r, trazos, tam, alt, lado, np.random.default_rng(SEMILLA))
            dist = abs(m["spearman_tamano"] - META_TAM) + abs(m["spearman_y"] - META_Y)
            rejilla.append((dist, alfa, beta, m))
    rejilla.sort(key=lambda x: x[0])
    _, ALFA, BETA, m_orden = rejilla[0]
    orden, al_reves, tam, alt = planear(trazos, lado, lo, ALFA, BETA, np.random.default_rng(SEMILLA))
    print(f"orden: alfa {ALFA}, beta {BETA}: {m_orden}", flush=True)

    # 2) la mano
    guias, cent = {}, {}
    for k, rev in zip(orden, al_reves):
        P = trazos[k]["P"][::-1] if rev else trazos[k]["P"]
        c = (P.min(0) + P.max(0)) / 2
        cent[k] = (c, P, trazos[k]["W"][::-1] if rev else trazos[k]["W"])
        if largo(P) / S >= MIN_MANO:
            guias[k] = m1.remuestrear((P - c) / S)
    mano = m8.ManoV8(ruta=str(PT))
    ks = sorted(guias, key=lambda k: len(guias[k]))
    hechos = {}

    def revisar(k, H):
        g = guias[k]
        d = np.hypot(H[:, None, 0] - g[None, :, 0], H[:, None, 1] - g[None, :, 1])
        return d.min(1).max() * S <= MAX_DESVIO_PX and d.argmin(1).max() >= 0.95 * (len(g) - 1)

    pendientes = list(ks)
    malos_por_vuelta = []
    for intento in range(REINTENTOS + 1):
        nuevos = []
        for i in range(0, len(pendientes), LOTE):
            grupo = pendientes[i:i + LOTE]
            for k, H in zip(grupo, mano.dibujar([guias[k] for k in grupo], semilla=SEMILLA + 1000 * intento + i)):
                if revisar(k, H):
                    hechos[k] = H
                else:
                    nuevos.append(k)
        malos_por_vuelta.append(len(nuevos))
        pendientes = nuevos
        if not pendientes:
            break
    vel = np.median([largo(hechos[k][:, :2]) / max(hechos[k][-1, 2], 1.0) for k in hechos])   # unidades por ms
    sin_mano = {k: float(largo(guias[k]) / vel) for k in pendientes}
    print(f"revisión de la mano: fuera de la guía por vuelta {malos_por_vuelta}; se hacen de un toque {len(sin_mano)}",
          flush=True)
    print(f"mano: {len(hechos)} trazos por la mano, {len(orden) - len(hechos)} de un toque ({time.time() - t0:.0f} s)",
          flush=True)

    # 3) la línea de tiempo de la mano (con pausas humanas) y la del SVG de hoy
    pausas = {tuple(float(x) for x in k.split("-")): np.asarray(v, float) for k, v in qd["_pausas_crudas"].items()}
    linea, t, pluma, info = [], 0.0, None, []
    for n_, k in enumerate(orden):
        c, P, W = cent[k]
        if k in hechos:
            H = hechos[k].copy()
            H[:, :2] = H[:, :2] * S + c
        else:
            H = toque(P)
            if k in sin_mano:
                H[:, 2] *= sin_mano[k] / TOQUE_MS
        if pluma is not None:
            salto = float(np.hypot(*(H[0, :2] - pluma))) / lado
            caja = next(v for (a, b), v in pausas.items() if a <= salto < b) if any(
                a <= salto < b for (a, b) in pausas) else pausas[max(pausas)]
            pausa = float(rng.choice(caja))
            t += pausa
        else:
            pausa = 0.0
        C, T = curva_t(H)
        A = anchos(C, P, W)
        linea.append((C, T + t, A))
        info.append(dict(trazo=int(k), inicio_ms=round(t, 1), dura_ms=round(float(T[-1]), 1), pausa_ms=round(pausa, 1),
                         por_la_mano=k in hechos))
        t += float(T[-1])
        pluma = H[-1, :2]
    total_mano = t
    linea_svg = []
    for n_, tr in enumerate(trazos):          # orden del archivo
        P = m1.remuestrear(tr["P"], paso=1.0)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        T = n_ * SVG_DESFASE + SVG_DUR * s / max(s[-1], 1e-6)
        linea_svg.append((P, T, anchos(P, tr["P"], tr["W"])))
    total_svg = (len(trazos) - 1) * SVG_DESFASE + SVG_DUR

    durs = np.array([x["dura_ms"] for x in info if x["por_la_mano"]])
    ps = np.array([x["pausa_ms"] for x in info[1:]])
    res = dict(trazos=len(trazos), quitados_borde_o_cortos=quitados, lado_px=round(lado, 1), escala_mano_px=round(S, 1),
               por_la_mano=len(hechos), de_un_toque=len(orden) - len(hechos), alfa=ALFA, beta=BETA,
               revision_mano=dict(max_desvio_px=MAX_DESVIO_PX, fuera_de_guia_por_vuelta=malos_por_vuelta,
                                  sin_mano_al_final=len(sin_mano)),
               orden_nuestro=m_orden,
               orden_gente_qd=dict(spearman_tamano=qd["spearman_orden_contra_tamano"]["mediana"],
                                   spearman_y=qd["spearman_orden_contra_y"]["mediana"],
                                   spearman_x=qd["spearman_orden_contra_x"]["mediana"],
                                   salto_real=qd["salto_medio"]["real"], salto_barajado=qd["salto_medio"]["barajado"]),
               rejilla=[dict(alfa=a, beta=b, **m) for _, a, b, m in rejilla],
               duracion_total_mano_s=round(total_mano / 1000, 1), duracion_total_svg_s=round(total_svg / 1000, 1),
               duracion_trazo_mano_ms=dict(mediana=round(float(np.median(durs)), 1),
                                           p10=round(float(np.percentile(durs, 10)), 1),
                                           p90=round(float(np.percentile(durs, 90)), 1)),
               pausa_ms=dict(mediana=round(float(np.median(ps)), 1), p10=round(float(np.percentile(ps, 10)), 1),
                             p90=round(float(np.percentile(ps, 90)), 1)),
               primeros_10=[dict(x, tam_px=round(float(tam[x["trazo"]]), 1)) for x in info[:10]],
               orden=[int(k) for k in orden], al_reves=[bool(r) for r in al_reves])
    (CARPETA / "cara.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    np.savez_compressed(CARPETA / "cara_linea_tiempo.npz",
                        **{f"t{i}_xy": C.astype(np.float32) for i, (C, T, A) in enumerate(linea)},
                        **{f"t{i}_ms": T.astype(np.float32) for i, (C, T, A) in enumerate(linea)},
                        **{f"t{i}_ancho": A.astype(np.float32) for i, (C, T, A) in enumerate(linea)})
    print(f"línea de tiempo: mano {total_mano / 1000:.1f} s, SVG de hoy {total_svg / 1000:.1f} s "
          f"({time.time() - t0:.0f} s)", flush=True)

    # 4) imágenes
    try:
        fuente = ImageFont.truetype("arial.ttf", 14)
        grande = ImageFont.truetype("arial.ttf", 17)
    except OSError:
        fuente = grande = ImageFont.load_default()
    zoom = 0.5
    tam = (int(tam_img[0] * zoom), int(tam_img[1] * zoom))
    fr = [0.04, 0.1, 0.2, 0.35, 0.5, 0.7, 0.85, 1.0]
    cab, rot = 28, 18
    hoja = Image.new("RGB", (tam[0] * len(fr) + 150, cab + 2 * (tam[1] + rot)), (255, 255, 255))
    dh = ImageDraw.Draw(hoja)
    dh.text((8, 6), "Antes (arriba): como el SVG de hoy, cada trazo en 0,18 s a velocidad pareja, uno cada 0,12 s.  "
                    "Después (abajo): la mano v8 c3 con orden y pausas de la gente. Cuadros a la misma fracción del "
                    "tiempo total de cada uno.", fill=(0, 0, 0), font=fuente)
    for fila, (lin, total, nombre) in enumerate([(linea_svg, total_svg, "antes"), (linea, total_mano, "después")]):
        L = Lienzo(lin, tam, zoom)
        y = cab + fila * (tam[1] + rot)
        dh.text((tam[0] * len(fr) + 10, y + tam[1] // 2), nombre, fill=(0, 0, 0), font=grande)
        for c_, f in enumerate(fr):
            im = L.hasta(f * total)
            hoja.paste(im, (c_ * tam[0], y))
            dh.rectangle([c_ * tam[0], y, (c_ + 1) * tam[0] - 1, y + tam[1] - 1], outline=(225, 225, 225))
            dh.text((c_ * tam[0] + 4, y + tam[1] + 2), f"{f * total / 1000:.1f} s", fill=(90, 90, 90), font=fuente)
    hoja.save(CARPETA / "antes_y_despues.png")

    # final lado a lado (tamaño completo)
    fin = Image.new("RGB", (tam_img[0] * 2 + 10, tam_img[1] + 26), (255, 255, 255))
    df = ImageDraw.Draw(fin)
    df.text((6, 4), "Antes (velocidad pareja)", fill=(0, 0, 0), font=grande)
    df.text((tam_img[0] + 16, 4), "Después (la mano)", fill=(0, 0, 0), font=grande)
    fin.paste(Lienzo(linea_svg, tuple(tam_img), 1.0).hasta(1e12), (0, 26))
    fin.paste(Lienzo(linea, tuple(tam_img), 1.0).hasta(1e12), (tam_img[0] + 10, 26))
    fin.save(CARPETA / "cara_final.png")

    # tira de 12 cuadros de la mano (tiempos reales)
    n_c = 12
    tira = Image.new("RGB", (tam[0] * 6, (tam[1] + rot) * 2), (255, 255, 255))
    dt = ImageDraw.Draw(tira)
    L = Lienzo(linea, tam, zoom)
    for i in range(n_c):
        tt = total_mano * (i + 1) / n_c
        x, y = (i % 6) * tam[0], (i // 6) * (tam[1] + rot)
        tira.paste(L.hasta(tt), (x, y))
        dt.rectangle([x, y, x + tam[0] - 1, y + tam[1] - 1], outline=(225, 225, 225))
        dt.text((x + 4, y + tam[1] + 2), f"{tt / 1000:.1f} s", fill=(90, 90, 90), font=fuente)
    tira.save(CARPETA / "cara_tira.png")

    # GIF acelerado
    paso = 1000.0 / FPS_GIF * VEL_GIF
    n_gif = min(int(total_mano / paso) + 2, MAX_CUADROS_GIF)
    paso = total_mano / (n_gif - 1)
    L = Lienzo(linea, tam, zoom)
    cuadros = [L.hasta(i * paso).convert("P", palette=Image.ADAPTIVE, colors=16) for i in range(n_gif)]
    cuadros += [cuadros[-1]] * FPS_GIF * 2
    cuadros[0].save(CARPETA / "cara_mano.gif", save_all=True, append_images=cuadros[1:],
                    duration=int(1000 / FPS_GIF), loop=0)
    res["gif"] = dict(cuadros=n_gif, aceleracion=round(paso / (1000.0 / FPS_GIF), 2), fps=FPS_GIF)
    (CARPETA / "cara.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "rejilla"}, ensure_ascii=False, indent=1), flush=True)
    print(f"listo en {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
