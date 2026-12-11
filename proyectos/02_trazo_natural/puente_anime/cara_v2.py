"""T09 · El puente, corrección 1 (después de la revisión externa del 2026-11-28 13:50/13:52): la cara de U01 v2.

Qué cambia contra cara.py (cada punto sale de examen/REVISION_borrador_opus_1350.md y _astra_1352.md):
  1) ORDEN POR PARTES (revisión 4.1): primero se termina una parte y luego se pasa a otra. Las partes son las que el
     USUARIO etiquetó a mano en pruebas/calco_trazos/U01_v4_1/etiquetas_partes.json (solo lectura); cada trazo
     rearmado toma la parte de sus pedazos (voto pesado por largo). Orden de las partes ORDEN_PARTES:
     [SIN VERIFICAR: es el que propuso el revisor; no hay fuente ni medida de timelapses de anime todavía].
     Dentro de cada parte se queda el orden "con costo" de cara.py (grande a chico, arriba a abajo, el siguiente
     cerca), con ALFA y BETA de cara.json, más un CASTIGO si el trazo "flota" (ningún punto a <= APOYO_PX de lo ya
     dibujado), para que las puntas del pelo vayan después de la línea que las sostiene [DECISIÓN DE DISEÑO].
  2) PAUSAS: dentro de la parte, las de la gente (Quick, Draw!, como antes) [MEDIDO]; al cambiar de parte, una
     pausa de "mirar" de PAUSA_PARTE ms [SIN VERIFICAR, propuesta del revisor].
  3) RAYADO (revisión 4.2): trazos cortos (< RAYA_MAX_PX), casi paralelos (< RAYA_ANG grados) y juntos (< RAYA_DIST
     px) forman un grupo de rayado: se hacen todos seguidos, en el mismo sentido, con pausas cortas PAUSA_RAYA ms y
     rápidos (duración = largo / la velocidad p75 de la mano en sus trazos largos) [DECISIÓN DE DISEÑO, números del
     revisor, SIN VERIFICAR]. La forma de la velocidad dentro del trazo es la de la mano (solo se acelera).
  4) LIMPIEZA (revisión 4.3): se quitan los pedazos de menos de BASURA_PX px que estén a más de AISLADO_PX px de
     cualquier otro trazo (puntitos sueltos del calco) [DECISIÓN DE DISEÑO].
  5) GROSOR (revisiones 4.5 y 4.6): (a) todas las versiones se pintan con el mismo pintor (Lienzo2), que antes
     remuestrea cada línea a 1 punto por px (la mano traía muchos puntitos y la línea salía más gruesa); (b) cada
     trazo entra y sale fino: el ancho va de AFINE_MIN (en la punta) a 1 en el primer y el último AFINE_FRAC de su
     largo; se aplica IGUAL a todas las versiones, así que no es pista [SIN VERIFICAR: números del revisor].
Lo demás igual que cara.py (mano v8 c3 en el procesador, escala 0,46 × cara, curva suave, revisión a 4 px).
Comando (desde la raíz; sin GPU):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/cara_v2.py
Salida (carpeta v2/): cara.json, cara_linea_tiempo.npz, antes_y_despues.png, cara_tira.png, cara_mano.gif,
  cara_final.png, partes.png (cada parte de un color, para revisar las etiquetas).
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
SALIDA = CARPETA / "v2"
sys.path.insert(0, str(RAIZ / "herramientas"))
sys.path.insert(0, str(CARPETA))
import trazo_mano as m1  # noqa: E402
import trazo_mano_v8 as m8  # noqa: E402
import cara as c1  # noqa: E402

ETIQUETAS = RAIZ / "pruebas/calco_trazos/U01_v4_1/etiquetas_partes.json"
CALCO = RAIZ / "pruebas/calco_trazos/U01_v4_1/trazos_v4.json"
ORDEN_PARTES = ["contorno", "ojo", "ceja", "nariz", "boca", "pelo", "oreja", "cuello", "ropa", "otro", "pecas"]
SEMILLA = 9600
APOYO_PX = 6.0
CASTIGO_FLOTA = 0.5
PAUSA_PARTE = (1000.0, 2000.0)
PAUSA_RAYA = (80.0, 150.0)
RAYA_MAX_PX, RAYA_ANG, RAYA_DIST = 25.0, 25.0, 12.0
BASURA_PX, AISLADO_PX = 6.0, 15.0
AFINE_MIN, AFINE_FRAC = 0.5, 0.10
MAX_TRAZOS = 2000     # tope de seguridad
OTRO_PX = 25.0


def largo(P):
    return c1.largo(P)


# ---------------------------------------------------------------- datos
def cargar():
    d = json.loads(c1.REARMADO.read_text(encoding="utf-8"))
    W_img = float(d.get("tamano_px", [480, 480])[0])
    et = json.loads(ETIQUETAS.read_text(encoding="utf-8"))["trazos"]
    v4 = json.loads(CALCO.read_text(encoding="utf-8"))["trazos"]
    lv4 = [float(t.get("largo_px", 0.0)) for t in v4]
    out, quitados = [], dict(cortos=0, borde=0, basura=0)
    for t in d["trazos"][:MAX_TRAZOS]:
        P = np.asarray(t["puntos_px"], float)
        if len(P) < 2 or largo(P) < 1.5:
            quitados["cortos"] += 1
            continue
        if (P[:, 0] <= c1.BORDE).all() or (P[:, 0] >= W_img - c1.BORDE).all():
            quitados["borde"] += 1
            continue
        voto = {}
        for p in t.get("pedazos", []):
            parte = et.get(str(p), {}).get("parte", "otro")
            voto[parte] = voto.get(parte, 0.0) + (lv4[p] if p < len(lv4) else 1.0)
        parte = max(voto, key=voto.get) if voto else "otro"
        out.append(dict(P=P, W=np.asarray(t["anchos_px"], float), parte=parte))
    # basura: pedazos chicos y aislados
    pts = [m1.remuestrear(t["P"], paso=1.0) for t in out]
    dueno = np.concatenate([np.full(len(p), i) for i, p in enumerate(pts)])
    arbol = cKDTree(np.concatenate(pts))
    limpio = []
    for i, t in enumerate(out):
        if largo(t["P"]) < BASURA_PX:
            vec = arbol.query_ball_point(pts[i], AISLADO_PX)
            if not any(dueno[j] != i for v in vec for j in v):
                quitados["basura"] += 1
                continue
        limpio.append(t)
    # "otro" (sin etiqueta del usuario): toma la parte del trazo etiquetado más cercano si está a <= OTRO_PX
    # [DECISIÓN DE DISEÑO: en la primera corrida casi todos los "otro" eran pedacitos de pelo que se dibujaban al final]
    con = [i for i, t in enumerate(limpio) if t["parte"] != "otro"]
    pts_c = [m1.remuestrear(limpio[i]["P"], paso=1.0) for i in con]
    dueno_c = np.concatenate([np.full(len(p), i) for i, p in zip(con, pts_c)])
    arbol_c = cKDTree(np.concatenate(pts_c))
    quitados["otro_reasignados"] = 0
    for t in limpio:
        if t["parte"] == "otro":
            dist, j = arbol_c.query(t["P"], k=1)
            m = int(np.argmin(dist))
            if dist[m] <= OTRO_PX:
                t["parte"] = limpio[dueno_c[j[m]]]["parte"]
                quitados["otro_reasignados"] += 1
    return limpio, quitados, d.get("tamano_px", [480, 480])


def grupos_rayado(trazos):
    """Grupos de trazos cortos, casi paralelos y juntos (componentes conexas)."""
    n = len(trazos)
    corto = [i for i in range(n) if largo(trazos[i]["P"]) < RAYA_MAX_PX and len(trazos[i]["P"]) >= 2]
    ang = {}
    for i in corto:
        v = trazos[i]["P"][-1] - trazos[i]["P"][0]
        ang[i] = np.arctan2(v[1], v[0]) % np.pi     # sin sentido: 0-180
    padre = {i: i for i in corto}

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i

    cen = {i: trazos[i]["P"].mean(0) for i in corto}
    for a_, i in enumerate(corto):
        for j in corto[a_ + 1:]:
            if np.hypot(*(cen[i] - cen[j])) > RAYA_DIST + RAYA_MAX_PX / 2:
                continue
            da = abs(ang[i] - ang[j])
            da = min(da, np.pi - da)
            if np.degrees(da) > RAYA_ANG:
                continue
            Pi, Pj = trazos[i]["P"], trazos[j]["P"]
            dmin = np.hypot(Pi[:, None, 0] - Pj[None, :, 0], Pi[:, None, 1] - Pj[None, :, 1]).min()
            if dmin <= RAYA_DIST:
                padre[raiz(i)] = raiz(j)
    g = {}
    for i in corto:
        g.setdefault(raiz(i), []).append(i)
    return [sorted(v) for v in g.values() if len(v) >= 3]


# ---------------------------------------------------------------- orden
def planear(trazos, lado, lo, alfa, beta, grupos, rng):
    n = len(trazos)
    tam = np.array([float(max(t["P"].max(0) - t["P"].min(0))) for t in trazos])
    rango = np.argsort(np.argsort(tam)) / max(n - 1, 1)
    altura = np.array([((t["P"][:, 1].min() + t["P"][:, 1].max()) / 2 - lo[1]) / lado for t in trazos])
    ini = np.array([t["P"][0] for t in trazos])
    fin = np.array([t["P"][-1] for t in trazos])
    grupo_de = {i: g for g in grupos for i in g}
    partes = [p for p in ORDEN_PARTES if any(t["parte"] == p for t in trazos)]
    partes += sorted({t["parte"] for t in trazos} - set(partes))
    hechos_pts = []
    orden, al_reves, tipo = [], [], []      # tipo: "parte" (primer trazo de parte), "raya", "normal"
    pluma = None

    def apoyado(k):
        if not hechos_pts:
            return True
        arbol = cKDTree(np.concatenate(hechos_pts))
        return bool(arbol.query(trazos[k]["P"], k=1)[0].min() <= APOYO_PX)

    def poner(k, rev, ty):
        nonlocal pluma
        orden.append(k)
        al_reves.append(rev)
        tipo.append(ty)
        P = trazos[k]["P"]
        hechos_pts.append(m1.remuestrear(P, paso=2.0))
        pluma = P[0] if rev else P[-1]

    for parte in partes:
        quedan = np.array([t["parte"] == parte for t in trazos])
        primero = True
        while quedan.any():
            idx = np.flatnonzero(quedan)
            if pluma is None:
                k = int(idx[np.argmax(tam[idx])])
                rev = False
            else:
                d0 = np.hypot(*(ini[idx] - pluma).T)
                d1 = np.hypot(*(fin[idx] - pluma).T)
                salto = np.minimum(d0, d1) / lado
                costo = salto + alfa * (1 - rango[idx]) + beta * altura[idx] + c1.RUIDO * rng.standard_normal(len(idx))
                if parte != "pecas" and len(idx) <= 400:
                    costo = costo + CASTIGO_FLOTA * np.array([0.0 if apoyado(k) else 1.0 for k in idx])
                j = int(np.argmin(costo))
                k = int(idx[j])
                rev = bool(d1[j] < d0[j])
            g = grupo_de.get(k)
            if g is not None and all(quedan[x] for x in g):
                # rayado: todo el grupo seguido, en el mismo sentido que el primero, recorrido a lo largo del grupo
                P0 = trazos[k]["P"][::-1] if rev else trazos[k]["P"]
                v0 = P0[-1] - P0[0]
                cen = np.array([trazos[x]["P"].mean(0) for x in g])
                eje = cen - cen.mean(0)
                u, s_, vt = np.linalg.svd(eje, full_matrices=False)
                pos = eje @ vt[0]
                o = np.argsort(pos)
                if g.index(k) in o[len(o) // 2:]:
                    o = o[::-1]
                for n_, x in enumerate(np.asarray(g)[o]):
                    P = trazos[x]["P"]
                    r = bool(np.dot(P[-1] - P[0], v0) < 0)
                    poner(int(x), r, "parte" if primero and n_ == 0 else "raya" if n_ > 0 else "normal")
                    quedan[x] = False
            else:
                poner(k, rev, "parte" if primero else "normal")
                quedan[k] = False
            primero = False
    return orden, al_reves, tipo, tam, altura


# ---------------------------------------------------------------- pintar
def afinar(C, A):
    """Entra y sale fino: ancho × rampa de AFINE_MIN a 1 en el primer y el último AFINE_FRAC del largo."""
    if len(C) < 2:
        return A
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))])
    L = max(s[-1], 1e-6)
    u = np.minimum(s / L, 1 - s / L) / AFINE_FRAC
    return A * (AFINE_MIN + (1 - AFINE_MIN) * np.clip(u, 0, 1))


def remuestrear_linea(C, T, A, paso=1.0):
    if len(C) < 2:
        return C, T, A
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))])
    if s[-1] < paso:
        return C[[0, -1]], T[[0, -1]], A[[0, -1]]
    q = np.linspace(0, s[-1], int(np.ceil(s[-1] / paso)) + 1)
    return (np.stack([np.interp(q, s, C[:, 0]), np.interp(q, s, C[:, 1])], 1), np.interp(q, s, T), np.interp(q, s, A))


class Lienzo2(c1.Lienzo):
    """El mismo pintor para todas las versiones: remuestrea a 1 px y afina las puntas."""

    def __init__(self, linea, tam, zoom):
        lin = []
        for C, T, A in linea:
            C2, T2, A2 = remuestrear_linea(np.asarray(C, float), np.asarray(T, float), np.asarray(A, float))
            lin.append((C2, T2, afinar(C2, A2)))
        super().__init__(lin, tam, zoom)


# ---------------------------------------------------------------- principal
def main():
    t0 = time.time()
    SALIDA.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEMILLA)
    trazos, quitados, tam_img = cargar()
    todo = np.concatenate([t["P"] for t in trazos])
    lo, hi = todo.min(0), todo.max(0)
    lado = float(max(hi - lo))
    S = c1.ESCALA_REL * lado
    qd = json.loads(c1.ORDEN_QD.read_text(encoding="utf-8"))
    v1 = json.loads((CARPETA / "cara.json").read_text(encoding="utf-8"))
    ALFA, BETA = v1["alfa"], v1["beta"]
    conteo = {}
    for t in trazos:
        conteo[t["parte"]] = conteo.get(t["parte"], 0) + 1
    grupos = grupos_rayado(trazos)
    print(f"{len(trazos)} trazos (quité {quitados}); partes {conteo}; grupos de rayado {len(grupos)} "
          f"({sum(len(g) for g in grupos)} trazos)", flush=True)

    orden, al_reves, tipo, tam, alt = planear(trazos, lado, lo, ALFA, BETA, grupos, np.random.default_rng(SEMILLA))
    m_orden = c1.medir_orden(orden, al_reves, trazos, tam, alt, lado, np.random.default_rng(SEMILLA))
    print(f"orden por partes: {m_orden} ({time.time() - t0:.0f} s)", flush=True)

    # la mano (igual que cara.py)
    guias, cent = {}, {}
    for k, rev in zip(orden, al_reves):
        P = trazos[k]["P"][::-1] if rev else trazos[k]["P"]
        c = (P.min(0) + P.max(0)) / 2
        cent[k] = (c, P, trazos[k]["W"][::-1] if rev else trazos[k]["W"])
        if largo(P) / S >= c1.MIN_MANO:
            guias[k] = m1.remuestrear((P - c) / S)
    mano = m8.ManoV8(ruta=str(c1.PT))
    hechos = {}

    def revisar(k, H):
        g = guias[k]
        d = np.hypot(H[:, None, 0] - g[None, :, 0], H[:, None, 1] - g[None, :, 1])
        return d.min(1).max() * S <= c1.MAX_DESVIO_PX and d.argmin(1).max() >= 0.95 * (len(g) - 1)

    pendientes = sorted(guias, key=lambda k: len(guias[k]))
    malos = []
    for intento in range(c1.REINTENTOS + 1):
        nuevos = []
        for i in range(0, len(pendientes), c1.LOTE):
            grupo = pendientes[i:i + c1.LOTE]
            for k, H in zip(grupo, mano.dibujar([guias[k] for k in grupo], semilla=SEMILLA + 1000 * intento + i)):
                (hechos.__setitem__(k, H) if revisar(k, H) else nuevos.append(k))
        malos.append(len(nuevos))
        pendientes = nuevos
        if not pendientes:
            break
    vels = {k: largo(hechos[k][:, :2]) / max(hechos[k][-1, 2], 1.0) for k in hechos}
    vel = float(np.median(list(vels.values())))
    largos_px = {k: largo(trazos[k]["P"]) for k in hechos}
    v_rapida = float(np.percentile([v for k, v in vels.items() if largos_px[k] >= RAYA_MAX_PX], 75))
    sin_mano = {k: float(largo(guias[k]) / vel) for k in pendientes}
    print(f"mano: {len(hechos)} por la mano; fuera de guía por vuelta {malos}; velocidad p75 (trazos largos) "
          f"{v_rapida * S:.2f} px/ms ({time.time() - t0:.0f} s)", flush=True)

    pausas = {tuple(float(x) for x in k.split("-")): np.asarray(v, float) for k, v in qd["_pausas_crudas"].items()}
    linea, t, pluma, info = [], 0.0, None, []
    for k, ty in zip(orden, tipo):
        c, P, W = cent[k]
        if k in hechos:
            H = hechos[k].copy()
            if ty == "raya" or (ty in ("normal", "parte") and any(k in g for g in grupos)):
                dur = max(40.0, float(largo(H[:, :2]) / v_rapida))
                H[:, 2] *= dur / max(H[-1, 2], 1.0)
            H[:, :2] = H[:, :2] * S + c
        else:
            H = c1.toque(P)
            if k in sin_mano:
                H[:, 2] *= sin_mano[k] / c1.TOQUE_MS
        if pluma is None:
            pausa = 0.0
        elif ty == "parte":
            pausa = float(rng.uniform(*PAUSA_PARTE))
        elif ty == "raya":
            pausa = float(rng.uniform(*PAUSA_RAYA))
        else:
            salto = float(np.hypot(*(H[0, :2] - pluma))) / lado
            caja = next((v for (a, b), v in pausas.items() if a <= salto < b), pausas[max(pausas)])
            pausa = float(rng.choice(caja))
        t += pausa
        C, T = c1.curva_t(H)
        A = c1.anchos(C, P, W)
        linea.append((C, T + t, A))
        info.append(dict(trazo=int(k), parte=trazos[k]["parte"], tipo=ty, inicio_ms=round(t, 1),
                         dura_ms=round(float(T[-1]), 1), pausa_ms=round(pausa, 1), por_la_mano=k in hechos))
        t += float(T[-1])
        pluma = H[-1, :2]
    total_mano = t
    # el "antes" (SVG de hoy) en el orden del archivo, como en cara.py
    linea_svg = []
    for n_, tr in enumerate(trazos):
        P = m1.remuestrear(tr["P"], paso=1.0)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        linea_svg.append((P, n_ * c1.SVG_DESFASE + c1.SVG_DUR * s / max(s[-1], 1e-6), c1.anchos(P, tr["P"], tr["W"])))
    total_svg = (len(trazos) - 1) * c1.SVG_DESFASE + c1.SVG_DUR

    durs = np.array([x["dura_ms"] for x in info if x["por_la_mano"]])
    durs_raya = np.array([x["dura_ms"] for x in info if x["tipo"] == "raya"])
    ps = np.array([x["pausa_ms"] for x in info[1:]])
    secuencia_partes = []
    for x in info:
        if not secuencia_partes or secuencia_partes[-1][0] != x["parte"]:
            secuencia_partes.append([x["parte"], 0])
        secuencia_partes[-1][1] += 1
    res = dict(trazos=len(trazos), quitados=quitados, partes=conteo, lado_px=round(lado, 1), escala_mano_px=round(S, 1),
               orden_partes=ORDEN_PARTES, secuencia_partes=secuencia_partes,
               cambios_de_parte=len(secuencia_partes) - 1,
               grupos_rayado=[[int(x) for x in g] for g in grupos],
               por_la_mano=len(hechos), de_un_toque=len(orden) - len(hechos), alfa=ALFA, beta=BETA,
               revision_mano=dict(max_desvio_px=c1.MAX_DESVIO_PX, fuera_de_guia_por_vuelta=malos,
                                  sin_mano_al_final=len(sin_mano)),
               orden_nuestro=m_orden,
               duracion_total_mano_s=round(total_mano / 1000, 1), duracion_total_svg_s=round(total_svg / 1000, 1),
               duracion_trazo_mano_ms_mediana=round(float(np.median(durs)), 1),
               duracion_raya_ms_mediana=round(float(np.median(durs_raya)), 1) if len(durs_raya) else None,
               pausa_ms=dict(mediana=round(float(np.median(ps)), 1), p10=round(float(np.percentile(ps, 10)), 1),
                             p90=round(float(np.percentile(ps, 90)), 1)),
               orden=[int(k) for k in orden], al_reves=[bool(r) for r in al_reves], tipo=tipo, info=info)
    np.savez_compressed(SALIDA / "cara_linea_tiempo.npz",
                        **{f"t{i}_xy": C.astype(np.float32) for i, (C, T, A) in enumerate(linea)},
                        **{f"t{i}_ms": T.astype(np.float32) for i, (C, T, A) in enumerate(linea)},
                        **{f"t{i}_ancho": A.astype(np.float32) for i, (C, T, A) in enumerate(linea)})
    print(f"línea de tiempo: mano {total_mano / 1000:.1f} s; {len(secuencia_partes)} tramos de parte "
          f"({time.time() - t0:.0f} s)", flush=True)

    # imágenes
    try:
        fuente = ImageFont.truetype("arial.ttf", 14)
        grande = ImageFont.truetype("arial.ttf", 17)
    except OSError:
        fuente = grande = ImageFont.load_default()
    # partes de colores
    colores = dict(contorno=(200, 30, 30), ojo=(20, 90, 220), ceja=(120, 40, 170), nariz=(230, 130, 0),
                   boca=(220, 0, 140), pelo=(30, 30, 30), oreja=(0, 150, 150), cuello=(110, 110, 0),
                   ropa=(0, 140, 60), otro=(150, 150, 150), pecas=(240, 90, 90))
    im = Image.new("RGB", tuple(tam_img), (255, 255, 255))
    di = ImageDraw.Draw(im)
    for k in orden:
        P = trazos[k]["P"]
        di.line([tuple(p) for p in P], fill=colores.get(trazos[k]["parte"], (0, 0, 0)), width=2)
    for g in grupos:
        P = np.concatenate([trazos[x]["P"] for x in g])
        a, b = P.min(0) - 3, P.max(0) + 3
        di.rectangle([a[0], a[1], b[0], b[1]], outline=(0, 200, 0))
    y = 4
    for p, col in colores.items():
        if p in conteo:
            di.text((4, y), f"{p} ({conteo[p]})", fill=col, font=fuente)
            y += 16
    di.text((4, y), "verde: grupo de rayado", fill=(0, 160, 0), font=fuente)
    im.save(SALIDA / "partes.png")

    zoom = 0.5
    tam = (int(tam_img[0] * zoom), int(tam_img[1] * zoom))
    fr = [0.04, 0.1, 0.2, 0.35, 0.5, 0.7, 0.85, 1.0]
    cab, rot = 28, 18
    hoja = Image.new("RGB", (tam[0] * len(fr) + 150, cab + 2 * (tam[1] + rot)), (255, 255, 255))
    dh = ImageDraw.Draw(hoja)
    dh.text((8, 6), "Antes (arriba): como el SVG de hoy.  Después (abajo): la mano v8 c3, ahora POR PARTES "
                    "(v2). Cuadros a la misma fracción del tiempo total de cada uno.", fill=(0, 0, 0), font=fuente)
    for fila, (lin, total, nombre) in enumerate([(linea_svg, total_svg, "antes"), (linea, total_mano, "después")]):
        L = Lienzo2(lin, tam, zoom)
        yy = cab + fila * (tam[1] + rot)
        dh.text((tam[0] * len(fr) + 10, yy + tam[1] // 2), nombre, fill=(0, 0, 0), font=grande)
        for c_, f in enumerate(fr):
            hoja.paste(L.hasta(f * total), (c_ * tam[0], yy))
            dh.rectangle([c_ * tam[0], yy, (c_ + 1) * tam[0] - 1, yy + tam[1] - 1], outline=(225, 225, 225))
            dh.text((c_ * tam[0] + 4, yy + tam[1] + 2), f"{f * total / 1000:.1f} s", fill=(90, 90, 90), font=fuente)
    hoja.save(SALIDA / "antes_y_despues.png")

    fin = Image.new("RGB", (tam_img[0] * 2 + 10, tam_img[1] + 26), (255, 255, 255))
    df = ImageDraw.Draw(fin)
    df.text((6, 4), "Antes (velocidad pareja)", fill=(0, 0, 0), font=grande)
    df.text((tam_img[0] + 16, 4), "Después (la mano, v2)", fill=(0, 0, 0), font=grande)
    fin.paste(Lienzo2(linea_svg, tuple(tam_img), 1.0).hasta(1e12), (0, 26))
    fin.paste(Lienzo2(linea, tuple(tam_img), 1.0).hasta(1e12), (tam_img[0] + 10, 26))
    fin.save(SALIDA / "cara_final.png")

    n_c = 12
    tira = Image.new("RGB", (tam[0] * 6, (tam[1] + rot) * 2), (255, 255, 255))
    dt = ImageDraw.Draw(tira)
    L = Lienzo2(linea, tam, zoom)
    for i in range(n_c):
        tt = total_mano * (i + 1) / n_c
        x, yy = (i % 6) * tam[0], (i // 6) * (tam[1] + rot)
        tira.paste(L.hasta(tt), (x, yy))
        dt.rectangle([x, yy, x + tam[0] - 1, yy + tam[1] - 1], outline=(225, 225, 225))
        dt.text((x + 4, yy + tam[1] + 2), f"{tt / 1000:.1f} s", fill=(90, 90, 90), font=fuente)
    tira.save(SALIDA / "cara_tira.png")

    paso = 1000.0 / c1.FPS_GIF * c1.VEL_GIF
    n_gif = min(int(total_mano / paso) + 2, c1.MAX_CUADROS_GIF)
    paso = total_mano / (n_gif - 1)
    L = Lienzo2(linea, tam, zoom)
    cuadros = [L.hasta(i * paso).convert("P", palette=Image.ADAPTIVE, colors=16) for i in range(n_gif)]
    cuadros += [cuadros[-1]] * c1.FPS_GIF * 2
    cuadros[0].save(SALIDA / "cara_mano.gif", save_all=True, append_images=cuadros[1:],
                    duration=int(1000 / c1.FPS_GIF), loop=0)
    res["gif"] = dict(cuadros=n_gif, aceleracion=round(paso / (1000.0 / c1.FPS_GIF), 2), fps=c1.FPS_GIF)
    (SALIDA / "cara.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k not in ("orden", "al_reves", "tipo", "info", "grupos_rayado")},
                     ensure_ascii=False), flush=True)
    print(f"listo en {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
