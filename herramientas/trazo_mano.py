"""trazo_mano.py — LA MANO v1 (T05): recibe una guía perfecta (una línea, una curva...) y la dibuja como una persona.

En sencillo:
  - De cada trazo humano de Quick, Draw! sacamos su versión "perfecta" (simplificada y suavizada, sin tiempo):
    esa es la GUÍA. La META es el trazo humano crudo, punto por punto, con su tiempo.
  - La mano es una red recurrente chica (GRU). En cada paso mira: dónde está la pluma, hacia dónde va la guía
    un poco más adelante (7 puntos de la guía a 0, 1, 2, 4, 8, 16 y 32 centésimas de distancia), cuánto falta,
    cómo se venía moviendo y cuánto tiempo pasa hasta el siguiente punto. Con eso adivina el siguiente
    movimiento como una "nube" de posibilidades (mezcla de 20 gaussianas, como sketch-rnn de Ha y Eck 2017,
    arXiv:1704.03477) y además si ya levanta la pluma.
  - Al dibujar se SORTEA dentro de esa nube: por eso cada repetición de la misma guía sale distinta.
  - Los tiempos entre puntos (≈16 ms irregulares) se copian de trazos humanos reales: son el muestreo de la
    pantalla, no el movimiento de la mano. La mano decide CUÁNTO se mueve en ese tiempo (la velocidad).
  - "Avance" sobre la guía: el punto de la guía más cercano a la pluma, buscando solo hacia adelante
    (hasta 12 puntos), para que en un círculo que cierra no salte al final. [DECISIÓN DE DISEÑO]

Comandos (desde la raíz del estudio):
  1) preparar los pares guía→trazo (CPU, unos minutos):
       python -I herramientas/trazo_mano.py preparar
  2) entrenar (GPU, SIEMPRE a través del vigilante; guarda nivel_1_mano/mano.pt cada 2 min y se puede continuar):
       python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/gpu_entreno.csv
              -- python -I herramientas/trazo_mano.py entrenar --minutos 15 [--continuar]
  3) dibujar y medir (50 guías nuevas, 5 repeticiones, guías humanas de prueba, juez y naturalidad):
       python -I herramientas/trazo_mano.py dibujar
  Como biblioteca:  m = Mano();  trazos = m.dibujar([guia1, guia2], semilla=0)   (guías = arreglos (n, 2))

Datos: Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0.
Arquitectura, tamaños y rasgos de entrada: [DECISIÓN DE DISEÑO]. Todo número que sale de aquí es [MEDIDO] con este script.
"""
import argparse
import json
import os
import signal
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_datos  # noqa: E402
import trazo_medidas as tm  # noqa: E402
import trazo_juez as tj  # noqa: E402

RAIZ = trazo_datos.RAIZ
DIR_M = os.path.join(RAIZ, "proyectos", "02_trazo_natural", "nivel_1_mano")
DATOS = os.path.join(DIR_M, "datos_mano.npz")
PT = os.path.join(DIR_M, "mano.pt")

CATS = ["line", "squiggle", "zigzag", "circle"]
PASO_G = 0.01                      # separación de los puntos de la guía (unidades del dibujo)
VER = np.array([0, 1, 2, 4, 8, 16, 32])   # cuántos puntos de guía adelante mira
VENTANA = 12                        # el avance busca hasta 12 puntos adelante
MAX_PUNTOS = 400                    # trazos más largos se descartan
N_RASGOS = 2 * len(VER) + 2 + 4 + 3
K_MEZCLA = 20
ESC = 30.0                          # dx, dy se multiplican por 30 (como el juez)


# ============================================================================= guía y rasgos
def remuestrear(P, paso=PASO_G):
    P = np.asarray(P, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    if s[-1] < 1e-6:
        return np.repeat(P[:1], 2, 0)
    q = np.linspace(0, s[-1], max(int(round(s[-1] / paso)) + 1, 2))
    return np.stack([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])], 1)


def guia_de(xy):
    """La guía de la mano: el trazo vuelto perfecto (trazo_juez.guia_perfecta) con puntos cada 0.01."""
    return remuestrear(tj.guia_perfecta(np.asarray(xy, float)[:, :2]))


def avanzar(G, mlen, pos, j):
    """G (B, M, 2), mlen (B,), pos (B, 2), j (B,) -> nuevo avance: el punto más cercano entre j y j+VENTANA."""
    cand = np.minimum(j[:, None] + np.arange(VENTANA + 1)[None, :], (mlen - 1)[:, None])
    g = np.take_along_axis(G, cand[..., None].repeat(2, -1), 1)
    d = np.hypot(g[..., 0] - pos[:, None, 0], g[..., 1] - pos[:, None, 1])
    return cand[np.arange(len(j)), np.argmin(d, 1)]


def rasgos(G, mlen, pos, j, prev_d, prev_dt, dt_sig, t, primero):
    """Vector de entrada (B, N_RASGOS) del paso. Todas las entradas tienen B renglones.
    prev_d en unidades del dibujo; tiempos en ms."""
    idx = np.minimum(j[:, None] + VER[None, :], (mlen - 1)[:, None])
    g = np.take_along_axis(G, idx[..., None].repeat(2, -1), 1)          # (B, 7, 2)
    rel = (g - pos[:, None, :]) * 10.0
    resto = (mlen - 1 - j) * PASO_G
    vprev = np.hypot(prev_d[:, 0], prev_d[:, 1]) / np.maximum(prev_dt, 1.0) * 1000.0
    out = np.concatenate([
        rel.reshape(len(j), -1),
        np.minimum(resto, 1.0)[:, None], np.log(resto + 0.01)[:, None] / 3,
        prev_d * ESC, np.log(vprev + 0.05)[:, None] / 2, (prev_dt / 1000.0 * ESC)[:, None],
        (dt_sig / 1000.0 * ESC)[:, None], np.minimum(t / 1000.0, 5.0)[:, None], primero[:, None],
    ], 1)
    return out.astype(np.float32)


def empacar(lista):
    lon = np.asarray([len(a) for a in lista])
    return np.concatenate(lista, 0), np.concatenate([[0], np.cumsum(lon)])


def rellenar(lista, L=None):
    L = L or max(len(a) for a in lista)
    out = np.zeros((len(lista), L, lista[0].shape[1]), np.float32)
    for i, a in enumerate(lista):
        n = min(len(a), L)
        out[i, :n] = a[:n]
        out[i, n:] = a[n - 1]
    return out


# ============================================================================= preparar
def preparar(por_cat=12000, prueba_cat=600, semilla=0):
    rng = np.random.default_rng(semilla)
    t0 = time.time()
    trazos, guias, parte, cat_de, escalas = [], [], [], [], []
    for ci, cat in enumerate(CATS):
        c = trazo_datos.Conjunto(cat)
        idx_d = rng.permutation(c.n_dibujos)
        corte = int(0.9 * c.n_dibujos)
        for nombre, ds, meta in [("entreno", idx_d[:corte], por_cat), ("prueba", idx_d[corte:], prueba_cat)]:
            n = 0
            for d in ds:
                for k in range(c.dib_inicio[d], c.dib_inicio[d + 1]):
                    a = tm.limpiar(c.trazo(k)).astype(float)
                    if len(a) < 4 or len(a) > MAX_PUNTOS or tm.largo(a) < 0.03:
                        continue
                    a[:, 2] -= a[0, 2]
                    trazos.append(a)
                    guias.append(guia_de(a))
                    parte.append(nombre)
                    cat_de.append(ci)
                    escalas.append(float(c.escala[d]))
                    n += 1
                if n >= meta:
                    break
        print(f"  {cat:9s} listo: {len(trazos)} trazos en total ({time.time() - t0:.0f} s)", flush=True)
    S = len(trazos)
    # posiciones "sin escalones de píxel": cada punto se mueve al azar ±medio píxel (la red aprende una densidad continua)
    Pq = [a[:, :2] + rng.uniform(-0.5, 0.5, (len(a), 2)) / e for a, e in zip(trazos, escalas)]
    Pq = [np.vstack([a[:1, :2], p[1:]]) for a, p in zip(trazos, Pq)]   # el inicio queda pegado a la guía
    lon = np.asarray([len(a) for a in trazos])
    mlen = np.asarray([len(g) for g in guias])
    Gp = rellenar(guias)
    Pp = rellenar(Pq)
    # avance a lo largo de la guía, todos los trazos a la vez (paso a paso)
    J = np.zeros((S, Pp.shape[1]), np.int64)
    j = np.zeros(S, np.int64)
    for t in range(Pp.shape[1]):
        j = avanzar(Gp, mlen, Pp[:, t].astype(float), j)
        J[:, t] = j
    print(f"  avance calculado ({time.time() - t0:.0f} s)", flush=True)
    X, Y = [], []
    for s in range(S):
        a, p, n = trazos[s], Pq[s], lon[s]
        d = np.diff(p, axis=0)                        # (n-1, 2) movimientos meta
        dt = np.maximum(np.diff(a[:, 2]), 1.0)
        prev_d = np.vstack([[0, 0], d[:-1]])
        prev_dt = np.concatenate([[0.0], dt[:-1]])
        primero = np.zeros(n - 1)
        primero[0] = 1
        Gs = np.repeat(Gp[s:s + 1], 1, 0)
        x = rasgos(np.broadcast_to(Gs, (n - 1,) + Gs.shape[1:]), np.full(n - 1, mlen[s]), p[:-1], J[s, :n - 1],
                   prev_d, prev_dt, dt, a[:-1, 2], primero)
        fin = np.zeros(n - 1)
        fin[-1] = 1
        X.append(x)
        Y.append(np.column_stack([d * ESC, fin]).astype(np.float32))
        if s % 10000 == 0:
            print(f"  rasgos {s}/{S} ({time.time() - t0:.0f} s)", flush=True)
    Xp, ini = empacar(X)
    Yp, _ = empacar(Y)
    Tp, ini_t = empacar([a.astype(np.float32) for a in trazos])
    Gq, ini_g = empacar([g.astype(np.float32) for g in guias])
    dts = np.concatenate([np.diff(trazos[s][:, 2]) for s in range(S) if parte[s] == "entreno"])
    os.makedirs(DIR_M, exist_ok=True)
    np.savez_compressed(DATOS, X=Xp, Y=Yp, inicio=ini, trazos=Tp, inicio_trazo=ini_t, guias=Gq, inicio_guia=ini_g,
                        parte=np.asarray(parte), categoria=np.asarray(cat_de, np.int16),
                        escala=np.asarray(escalas, np.float32), dts=dts.astype(np.float32), categorias=np.asarray(CATS))
    print(f"guardado {os.path.relpath(DATOS, RAIZ)}: {S} trazos ({sum(p == 'entreno' for p in parte)} para entrenar), "
          f"{len(Xp)} pasos ({time.time() - t0:.0f} s)", flush=True)


# ============================================================================= el modelo
def crear_red():
    import torch
    import torch.nn as nn

    class Mano(nn.Module):
        def __init__(self, h=256):
            super().__init__()
            self.ent = nn.Sequential(nn.Linear(N_RASGOS, 128), nn.GELU())
            self.gru = nn.GRU(128, h, num_layers=2, batch_first=True, dropout=0.1)
            self.sal = nn.Linear(h, 6 * K_MEZCLA + 1)

        def forward(self, x, h0=None):
            o, h = self.gru(self.ent(x), h0)
            return self.sal(o), h

    return Mano()


def partir(o):
    import torch
    K = K_MEZCLA
    pi = torch.log_softmax(o[..., :K], -1)
    mx, my = o[..., K:2 * K], o[..., 2 * K:3 * K]
    sx = o[..., 3 * K:4 * K].clamp(-6, 3)
    sy = o[..., 4 * K:5 * K].clamp(-6, 3)
    rho = torch.tanh(o[..., 5 * K:6 * K]) * 0.98
    return pi, mx, my, sx, sy, rho, o[..., 6 * K]


def perdida(o, Y, m):
    import torch
    pi, mx, my, lsx, lsy, rho, fin = partir(o)
    x, y = Y[..., 0:1], Y[..., 1:2]
    sx, sy = lsx.exp(), lsy.exp()
    zx, zy = (x - mx) / sx, (y - my) / sy
    om = 1 - rho ** 2
    logn = -np.log(2 * np.pi) - lsx - lsy - 0.5 * torch.log(om) - (zx ** 2 + zy ** 2 - 2 * rho * zx * zy) / (2 * om)
    nll = -torch.logsumexp(pi + logn, -1)
    bce = torch.nn.functional.binary_cross_entropy_with_logits(fin, Y[..., 2], reduction="none")
    n = m.sum().clamp(min=1)
    return (nll * m).sum() / n, (bce * m).sum() / n


def cargar_datos():
    z = np.load(DATOS)
    X, Y, ini = z["X"], z["Y"], z["inicio"]
    xs = [X[ini[i]:ini[i + 1]] for i in range(len(ini) - 1)]
    ys = [Y[ini[i]:ini[i + 1]] for i in range(len(ini) - 1)]
    return z, xs, ys


def lote(xs, ys, idx, rng, max_pasos=250):
    import torch
    sx, sy = [], []
    for i in idx:
        x, y = xs[i], ys[i]
        if len(x) > max_pasos:
            k = int(rng.integers(0, len(x) - max_pasos + 1))
            x, y = x[k:k + max_pasos], y[k:k + max_pasos]
        sx.append(x)
        sy.append(y)
    L = max(len(x) for x in sx)
    X = np.zeros((len(sx), L, N_RASGOS), np.float32)
    Y = np.zeros((len(sx), L, 3), np.float32)
    M = np.zeros((len(sx), L), np.float32)
    for k, (x, y) in enumerate(zip(sx, sy)):
        X[k, :len(x)], Y[k, :len(y)], M[k, :len(x)] = x, y, 1
    return torch.from_numpy(X), torch.from_numpy(Y), torch.from_numpy(M)


def entrenar(minutos=15.0, continuar=False, guardar_cada=120.0, tam_lote=128, semilla=0):
    import torch
    from trazo_vigilante import esperar_si_caliente
    assert torch.cuda.is_available(), "PyTorch no ve CUDA"
    dev = torch.device("cuda:0")
    torch.cuda.set_per_process_memory_fraction(0.6, 0)
    torch.manual_seed(semilla)
    rng = np.random.default_rng(semilla)
    t_c = time.time()
    z, xs, ys = cargar_datos()
    parte = z["parte"]
    ent = np.where(parte == "entreno")[0]
    val = np.where(parte == "prueba")[0]
    print(f"datos: {len(ent)} trazos para entrenar, {len(val)} para vigilar ({time.time() - t_c:.0f} s)", flush=True)
    red = crear_red().to(dev)
    print("parámetros de la mano:", sum(p.numel() for p in red.parameters()), "| tarjeta:", torch.cuda.get_device_name(0), flush=True)
    opt = torch.optim.AdamW(red.parameters(), 1e-3, weight_decay=1e-5)
    historia, paso, epoca = [], 0, 0
    if continuar and os.path.exists(PT):
        ck = torch.load(PT, map_location=dev)
        red.load_state_dict(ck["red"])
        opt.load_state_dict(ck["opt"])
        historia, paso, epoca = ck["historia"], ck["paso"], ck["epoca"]
        print(f"continúo desde el paso {paso} (época {epoca})", flush=True)

    def guardar(motivo):
        torch.save({"red": red.state_dict(), "opt": opt.state_dict(), "paso": paso, "epoca": epoca,
                    "historia": historia}, PT)
        print(f"punto de control guardado: paso {paso}, {motivo}", flush=True)

    def al_parar(*_):
        guardar("me pidieron parar")
        sys.stdout.flush()
        os._exit(0)

    signal.signal(signal.SIGBREAK if hasattr(signal, "SIGBREAK") else signal.SIGINT, al_parar)
    lon = np.asarray([min(len(xs[i]), 250) for i in ent])
    t0 = ultimo = time.time()
    pausa, fin = 0.0, False
    while not fin:
        orden = ent[np.argsort(lon + rng.uniform(0, 6, len(ent)))]
        lotes = [orden[b:b + tam_lote] for b in range(0, len(orden), tam_lote)]
        rng.shuffle(lotes)
        red.train()
        s_nll = s_bce = cuenta = 0.0
        for idx in lotes:
            pausa += esperar_si_caliente()
            X, Y, M = (v.to(dev) for v in lote(xs, ys, idx, rng))
            o, _ = red(X)
            nll, bce = perdida(o, Y, M)
            loss = nll + bce
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(red.parameters(), 1.0)
            opt.step()
            paso += 1
            s_nll += nll.item()
            s_bce += bce.item()
            cuenta += 1
            if time.time() - ultimo > guardar_cada:
                guardar(f"cada {guardar_cada:.0f} s")
                ultimo = time.time()
            if time.time() - t0 - pausa > minutos * 60:
                fin = True
                break
        epoca += 1
        red.eval()
        v_nll = v_bce = 0.0
        nb = 0
        with torch.no_grad():
            for b in range(0, len(val), 256):
                X, Y, M = (v.to(dev) for v in lote(xs, ys, val[b:b + 256], rng, 10 ** 6))
                o, _ = red(X)
                a, c = perdida(o, Y, M)
                v_nll += a.item()
                v_bce += c.item()
                nb += 1
        historia.append({"epoca": epoca, "paso": paso, "nll_entreno": s_nll / max(cuenta, 1), "fin_entreno": s_bce / max(cuenta, 1),
                         "nll_prueba": v_nll / nb, "fin_prueba": v_bce / nb, "minutos": round((time.time() - t0) / 60, 2)})
        print(f"época {epoca}: nll {s_nll / max(cuenta, 1):.3f} (prueba {v_nll / nb:.3f})  "
              f"levantar {s_bce / max(cuenta, 1):.4f} (prueba {v_bce / nb:.4f})  {(time.time() - t0) / 60:.1f} min", flush=True)
        for g in opt.param_groups:
            g["lr"] = max(g["lr"] * 0.9, 1e-4)
    guardar(f"fin; {pausa:.0f} s en pausa para enfriar")


# ============================================================================= dibujar
class Mano:
    def __init__(self, dev=None, ruta=PT):
        import torch
        self.torch = torch
        self.dev = dev or torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        if self.dev.type == "cuda":
            torch.cuda.set_per_process_memory_fraction(0.6, 0)
        self.red = crear_red().to(self.dev)
        ck = torch.load(ruta, map_location=self.dev)
        self.red.load_state_dict(ck["red"])
        self.red.eval()
        self.ck = ck
        z = np.load(DATOS)
        self.mues = tj.Muestreo(z["dts"])

    def dibujar(self, guias, semilla=0, temperatura=1.0, max_factor=4.0):
        """guias: lista de (n, 2) en unidades del dibujo (lado mayor del dibujo ≈ 1). Devuelve lista de (m, 3) x, y, t(ms).
        Si la guía no viene con puntos cada 0.01 se remuestrea (sin suavizar)."""
        torch = self.torch
        rng = np.random.default_rng(semilla)
        G = [remuestrear(g) for g in guias]
        B = len(G)
        mlen = np.asarray([len(g) for g in G])
        Gp = rellenar([g.astype(np.float32) for g in G]).astype(float)
        largo = (mlen - 1) * PASO_G
        max_pasos = int(max(40, np.max(largo) / 0.004 * max_factor))
        # tiempos entre puntos: trozos seguidos de un trazo humano real
        pool = self.mues.dts
        arranque = rng.integers(0, len(pool), B)
        dts = pool[(arranque[:, None] + np.arange(max_pasos)[None, :]) % len(pool)]
        pos = Gp[:, 0].copy()
        j = np.zeros(B, np.int64)
        prev_d = np.zeros((B, 2))
        prev_dt = np.zeros(B)
        t = np.zeros(B)
        primero = np.ones(B)
        vivo = np.ones(B, bool)
        salida = [[np.array([pos[b, 0], pos[b, 1], 0.0])] for b in range(B)]
        h = None
        en_final = np.zeros(B, int)
        with torch.no_grad():
            for k in range(max_pasos):
                x = rasgos(Gp, mlen, pos, j, prev_d, prev_dt, dts[:, k], t, primero)
                o, h = self.red(torch.from_numpy(x[:, None, :]).to(self.dev), h)
                pi, mx, my, lsx, lsy, rho, fin = (v[:, 0].cpu().numpy().astype(float) for v in partir(o))
                lp = pi / temperatura
                p = np.exp(lp - lp.max(1, keepdims=True))
                p /= p.sum(1, keepdims=True)
                c = np.asarray([rng.choice(K_MEZCLA, p=p[b]) for b in range(B)])
                r = np.arange(B)
                sx = np.exp(lsx[r, c]) * np.sqrt(temperatura)
                sy = np.exp(lsy[r, c]) * np.sqrt(temperatura)
                ro = rho[r, c]
                z1, z2 = rng.standard_normal(B), rng.standard_normal(B)
                dx = mx[r, c] + sx * z1
                dy = my[r, c] + sy * (ro * z1 + np.sqrt(1 - ro ** 2) * z2)
                d = np.stack([dx, dy], 1) / ESC
                p_fin = 1 / (1 + np.exp(-fin))
                pos = pos + d
                t = t + dts[:, k]
                j = avanzar(Gp, mlen, pos, j)
                for b in np.where(vivo)[0]:
                    salida[b].append(np.array([pos[b, 0], pos[b, 1], t[b]]))
                resto = (mlen - 1 - j) * PASO_G
                en_final += (j >= mlen - 1)
                levanta = (rng.random(B) < p_fin) & (resto < 0.1 * largo + 0.02)   # no levanta lejos del final [DECISIÓN DE DISEÑO]
                levanta |= en_final > 15
                vivo &= ~levanta
                prev_d, prev_dt, primero = d, dts[:, k], np.zeros(B)
                if not vivo.any():
                    break
        return [np.asarray(s) for s in salida]


def a_pixeles(a, escala, rng):
    """Redondea a la cuadrícula de píxeles de la pantalla de Quick, Draw! (opcional, para comparar parejo)."""
    b = a.copy()
    off = rng.uniform(0, 1, 2)
    b[:, :2] = (np.round(b[:, :2] * escala + off) - off) / escala
    keep = np.concatenate([[True], np.any(np.diff(b[:, :2], axis=0) != 0, 1)])  # Quick, Draw! no guarda puntos repetidos
    keep[-1] = True
    return b[keep]


def error_guia(a, G):
    """Distancia media de ida y vuelta entre el trazo y la guía, dividida entre el tamaño de la guía (lado mayor)."""
    A = remuestrear(a[:, :2], 0.005)
    Gg = remuestrear(G, 0.005)
    D = np.hypot(A[:, None, 0] - Gg[None, :, 0], A[:, None, 1] - Gg[None, :, 1])
    tam = max(float((Gg.max(0) - Gg.min(0)).max()), 0.05)
    return float((D.min(1).mean() + D.min(0).mean()) / 2 / tam)


# ---------------------------------------------------------------- guías nuevas (formas que hago yo)
def guias_nuevas(rng, n_por_tipo=10):
    """Líneas, curvas en C, en S, zigzag y espirales 'perfectas' de varios tamaños y giros [DECISIÓN DE DISEÑO]."""
    out = []
    for tipo in ["linea", "curva_C", "curva_S", "zigzag", "espiral"]:
        for _ in range(n_por_tipo):
            if tipo == "linea":
                L = rng.uniform(0.35, 1.0)
                u = np.linspace(-L / 2, L / 2, 300)
                P = np.stack([u, np.zeros_like(u)], 1)
            elif tipo == "curva_C":
                R, span = rng.uniform(0.2, 0.5), np.radians(rng.uniform(100, 260))
                th = np.linspace(0, span, 300) + rng.uniform(0, 2 * np.pi)
                P = np.stack([np.cos(th), np.sin(th)], 1) * R
            elif tipo == "curva_S":
                L, A = rng.uniform(0.5, 1.0), rng.uniform(0.12, 0.3)
                u = np.linspace(0, 1, 300)
                P = np.stack([u * L, A * np.sin(2 * np.pi * u)], 1)
            elif tipo == "zigzag":
                n, ancho, alto = int(rng.integers(3, 7)), rng.uniform(0.5, 1.0), rng.uniform(0.15, 0.35)
                xs = np.linspace(0, ancho, n + 1)
                ys = np.where(np.arange(n + 1) % 2 == 0, 0.0, alto)
                P = remuestrear(np.stack([xs, ys], 1), 0.003)
            else:
                vueltas, R = rng.uniform(1.5, 3.0), rng.uniform(0.25, 0.45)
                th = np.linspace(0, 2 * np.pi * vueltas, 900)
                r = 0.03 + (R - 0.03) * th / th[-1]
                P = np.stack([r * np.cos(th), r * np.sin(th)], 1)
            ang = rng.uniform(0, 2 * np.pi)
            Rm = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
            if rng.random() < 0.5:
                P = P[::-1]
            P = (P - P.mean(0)) @ Rm.T
            out.append((tipo, guia_de(P)))
    return out


# ---------------------------------------------------------------- hojas
def hoja_guias(pares, ruta, columnas=10, tam=170, titulo=None, rotulos=None):
    """pares: lista de (guía (n,2) o None, trazo (m,3)). Guía en gris claro; trazo encima con color de velocidad."""
    from PIL import Image, ImageDraw
    import trazo_hoja as th
    SS = 3
    filas = (len(pares) + columnas - 1) // columnas
    arriba = 44 if titulo else 0
    W, H = columnas * tam, filas * tam + arriba
    img = Image.new("RGB", (W * SS, H * SS), (252, 251, 247))
    dr = ImageDraw.Draw(img)
    if titulo:
        dr.text((10 * SS, 10 * SS), titulo, fill=(40, 40, 40), font=th._fuente(16 * SS))
    f = th._fuente(12 * SS)
    for i, (G, a) in enumerate(pares):
        x0, y0 = (i % columnas) * tam * SS, (i // columnas) * tam * SS + arriba * SS
        dr.rectangle([x0, y0, x0 + tam * SS - 1, y0 + tam * SS - 1], outline=(225, 222, 215), width=SS)
        todo = np.vstack([a[:, :2]] + ([G] if G is not None else []))
        mn, mx = todo.min(0), todo.max(0)
        lado = max((mx - mn).max(), 1e-6)
        c = (mn + mx) / 2
        esc = (tam * SS * 0.8) / lado

        def P(p):
            return (x0 + tam * SS / 2 + (p[0] - c[0]) * esc, y0 + tam * SS / 2 + (p[1] - c[1]) * esc)
        if G is not None:
            dr.line([P(p) for p in G], fill=(200, 200, 200), width=7 * SS, joint="curve")
        pts = [P(p) for p in a]
        dt = np.maximum(np.diff(a[:, 2]), 1.0)
        v = np.hypot(*np.diff(a[:, :2], axis=0).T) / dt
        vn = v / max(np.percentile(v, 95), 1e-9)
        for k in range(len(pts) - 1):
            dr.line([pts[k], pts[k + 1]], fill=th._color_vel(vn[k]), width=2 * SS)
        q = pts[0]
        dr.ellipse([q[0] - 3 * SS, q[1] - 3 * SS, q[0] + 3 * SS, q[1] + 3 * SS], fill=(0, 150, 70))
        if rotulos:
            dr.text((x0 + 5 * SS, y0 + 4 * SS), str(rotulos[i]), fill=(110, 110, 110), font=f)
    img.resize((W, H), Image.LANCZOS).save(ruta)
    return ruta


# ---------------------------------------------------------------- mano por reglas (referencia de T05)
def mano_reglas(G, rng, mues, iso, seno=False):
    """Minimum jerk (Flash y Hogan 1985) a lo largo de la guía, con la duración humana según el largo
    (isocronía medida en T03) y los tiempos de muestreo humanos; con seno = + temblor de regla."""
    L = (len(G) - 1) * PASO_G
    dur = float(np.exp(iso[0] * np.log(max(L, 1e-3)) + iso[1]) * 1000.0 * rng.uniform(0.8, 1.25))
    P = G
    if seno:
        import trazo_naturalidad as tn
        P = tn.temblor_seno(G, amp=rng.uniform(0.002, 0.006), rng=rng)
    return tj.recorrer(P, mues.tiempos(dur, rng), dur, "minimum_jerk")


def evaluar_conjunto(trazos, ref, red_j, dev_j, nombre):
    import trazo_naturalidad as tn
    nat = tn.calificar([[a] for a in trazos], ref, nombre)
    feats = [tj.rasgos_entrada(tm.limpiar(a)) for a in trazos if len(tm.limpiar(a)) >= 3]
    p = tj.predecir(red_j, feats, dev_j)
    return {"naturalidad_total": nat["total"],
            "naturalidad_por_rasgo": {k: (v["nota"] if v else None) for k, v in nat["por_rasgo"].items()},
            "juez_v1_fraccion_humana": round(float(np.mean(p > 0.5)), 4), "juez_v1_p_media": round(float(np.mean(p)), 4),
            "n": len(trazos)}


def dibujar_todo(temperatura=1.0):
    import trazo_naturalidad as tn
    t0 = time.time()
    mano = Mano()
    rng = np.random.default_rng(5)
    z = np.load(DATOS)
    parte, cat = z["parte"], z["categoria"]
    T, it, Gq, ig = z["trazos"], z["inicio_trazo"], z["guias"], z["inicio_guia"]
    esc = z["escala"]
    prueba = np.where(parte == "prueba")[0]
    # 1) guías humanas de prueba (dibujos nunca vistos): 100 por categoría
    sel = np.concatenate([rng.permutation(prueba[cat[prueba] == ci])[:100] for ci in range(len(CATS))])
    guias = [Gq[ig[i]:ig[i + 1]].astype(float) for i in sel]
    humanos = [T[it[i]:it[i + 1]].astype(float) for i in sel]
    gen = []
    for b in range(0, len(guias), 100):
        gen += mano.dibujar(guias[b:b + 100], semilla=b, temperatura=temperatura)
    gen_px = [a_pixeles(a, esc[i], rng) for a, i in zip(gen, sel)]
    print(f"  dibujé {len(gen)} trazos de prueba ({time.time() - t0:.0f} s)", flush=True)
    ref = tn.Referencia(por_categoria=300, categorias=CATS, saltar=0)
    iso = (ref.iso_b, ref.iso_c)
    reglas = [mano_reglas(g, rng, mano.mues, iso) for g in guias]
    reglas_s = [mano_reglas(g, rng, mano.mues, iso, True) for g in guias]
    red_j, dev_j, _ = tj.cargar_juez(mano.dev)
    res = {"_como": "python -I herramientas/trazo_mano.py dibujar", "_fecha": time.strftime("%Y-%m-%d %H:%M"),
           "_mano_paso": mano.ck["paso"], "_mano_epocas": mano.ck["epoca"], "_temperatura": temperatura,
           "_nota": "naturalidad contra 300 dibujos humanos por categoría de line/squiggle/zigzag/circle (trazo_naturalidad.py); "
                    "juez v1 = juez/juez.pt (NO reentrenado contra la mano: eso es T06)"}
    conjuntos = {"humanos_de_prueba (control)": humanos, "mano_v1": gen, "mano_v1_con_pixeles": gen_px,
                 "reglas_minimum_jerk": reglas, "reglas_minimum_jerk_seno": reglas_s}
    for nom, trs in conjuntos.items():
        r = evaluar_conjunto(trs, ref, red_j, dev_j, nom)
        r["error_guia_medio"] = round(float(np.mean([error_guia(a, g) for a, g in zip(trs, guias)])), 4)
        r["error_guia_por_categoria"] = {c: round(float(np.mean([error_guia(trs[k], guias[k]) for k in range(len(sel)) if cat[sel[k]] == ci])), 4)
                                         for ci, c in enumerate(CATS)}
        res[nom] = r
        print(f"  {nom:32s} naturalidad {r['naturalidad_total']}  juez {r['juez_v1_fraccion_humana']}  "
              f"error {r['error_guia_medio']}", flush=True)
    # 2) 50 guías nuevas + 5 repeticiones
    nuevas = guias_nuevas(np.random.default_rng(7))
    gn = mano.dibujar([g for _, g in nuevas], semilla=11, temperatura=temperatura)
    res["guias_nuevas"] = {"error_guia_por_tipo": {}, "n": len(gn)}
    for tipo in ["linea", "curva_C", "curva_S", "zigzag", "espiral"]:
        e = [error_guia(a, g) for (ti, g), a in zip(nuevas, gn) if ti == tipo]
        res["guias_nuevas"]["error_guia_por_tipo"][tipo] = round(float(np.mean(e)), 4)
    res["guias_nuevas"]["error_guia_medio"] = round(float(np.mean([error_guia(a, g) for (_, g), a in zip(nuevas, gn)])), 4)
    rn = evaluar_conjunto(gn, ref, red_j, dev_j, "guias_nuevas")
    res["guias_nuevas"].update({k: rn[k] for k in ["naturalidad_total", "juez_v1_fraccion_humana", "juez_v1_p_media"]})
    print("  guías nuevas:", json.dumps(res["guias_nuevas"], ensure_ascii=False), flush=True)
    hoja_guias([(g, a) for (_, g), a in zip(nuevas, gn)], os.path.join(DIR_M, "hoja_50_guias_nuevas.png"), 10,
               titulo="Mano v1: 50 guías nuevas (gris) y el trazo de la mano encima. Color = velocidad (azul lento, rojo rápido); punto verde = inicio",
               rotulos=[t for t, _ in nuevas])
    rep_g = [nuevas[i][1] for i in [0, 10, 20, 30, 40]]
    reps = []
    for s in range(5):
        reps.append(mano.dibujar(rep_g, semilla=100 + s, temperatura=temperatura))
    pares = [(rep_g[i], reps[s][i]) for i in range(5) for s in range(5)]
    hoja_guias(pares, os.path.join(DIR_M, "hoja_5_repeticiones.png"), 5,
               titulo="Mano v1: la misma guía 5 veces (cada renglón una guía). Cada repetición debe salir distinta",
               rotulos=[f"{nuevas[[0, 10, 20, 30, 40][i]][0]} #{s + 1}" for i in range(5) for s in range(5)])
    var = []
    for i in range(5):
        A = [remuestrear(reps[s][i][:, :2], 0.005) for s in range(5)]
        var.append(float(np.mean([error_guia(reps[s][i], reps[(s + 1) % 5][i][:, :2]) for s in range(5)])))
    res["repeticiones_diferencia_media_entre_si"] = round(float(np.mean(var)), 4)
    res["repeticiones_duracion_ms"] = [[round(float(reps[s][i][-1, 2])) for s in range(5)] for i in range(5)]
    # 3) hoja con guías humanas de prueba: humano real contra la mano (rotulado) y a ciegas (para el ojo)
    k12 = np.concatenate([np.arange(ci * 100, ci * 100 + 3) for ci in range(len(CATS))])
    pares = []
    for k in k12:
        pares += [(guias[k], humanos[k]), (guias[k], gen_px[k])]
    hoja_guias(pares, os.path.join(DIR_M, "hoja_humano_vs_mano.png"), 6,
               titulo="Guías de dibujos humanos nunca vistos. Izquierda de cada par: la persona. Derecha: la mano v1 (con píxeles)",
               rotulos=["persona", "mano"] * len(k12))
    orden = rng.permutation(len(pares))
    clave = {str(n + 1): ("persona" if orden[n] % 2 == 0 else "mano") for n in range(len(orden))}
    hoja_guias([(None, pares[o][1]) for o in orden], os.path.join(DIR_M, "hoja_a_ciegas_previa.png"), 6,
               titulo="A ciegas: 24 trazos, 12 de personas y 12 de la mano. ¿Cuáles son de la mano? (clave en hoja_a_ciegas_previa_clave.json)",
               rotulos=[str(n + 1) for n in range(len(orden))])
    with open(os.path.join(DIR_M, "hoja_a_ciegas_previa_clave.json"), "w", encoding="utf8") as fh:
        json.dump(clave, fh, ensure_ascii=False, indent=1)
    # guardar los trazos de la mano (para el examen de T06) en formato de trazo_datos.py
    guardar_npz(gen_px, os.path.join(DIR_M, "trazos_mano_v1_prueba.npz"), "mano_v1")
    curva(mano.ck["historia"], os.path.join(DIR_M, "curva_entrenamiento.png"))
    with open(os.path.join(DIR_M, "resultados.json"), "w", encoding="utf8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print(f"listo ({time.time() - t0:.0f} s)")
    return res


def guardar_npz(trazos, ruta, nombre):
    P, ini = empacar([a.astype(np.float32) for a in trazos])
    n = len(trazos)
    np.savez_compressed(ruta, puntos=P, trazo_inicio=ini, trazo_dibujo=np.arange(n, dtype=np.int32),
                        trazo_orden=np.zeros(n, np.int16), dibujo_escala=np.ones(n, np.float32),
                        dibujo_pais=np.asarray(["--"] * n), dibujo_id=np.asarray([str(i) for i in range(n)]),
                        categoria=np.asarray(nombre))


def curva(historia, ruta):
    from PIL import Image, ImageDraw
    import trazo_hoja as th
    W, H, m, arriba = 700, 400, 50, 70
    img = Image.new("RGB", (W, H), (252, 251, 247))
    dr = ImageDraw.Draw(img)
    f = th._fuente(14)
    dr.rectangle([m, arriba, W - 20, H - m], outline=(120, 120, 120))
    if historia:
        n = len(historia)
        a = [h["nll_entreno"] for h in historia]
        b = [h["nll_prueba"] for h in historia]
        lo, hi = min(a + b), max(a + b)

        def xy(i, v):
            return m + (W - 20 - m) * (i / max(n - 1, 1)), H - m - (H - m - arriba) * (v - lo) / max(hi - lo, 1e-9)
        if n > 1:
            dr.line([xy(i, v) for i, v in enumerate(a)], fill=(200, 60, 40), width=2)
            dr.line([xy(i, v) for i, v in enumerate(b)], fill=(30, 90, 200), width=3)
        dr.text((m, 12), f"rojo: error al entrenar, final {a[-1]:.3f}; azul: en dibujos no vistos, final {b[-1]:.3f}",
                fill=(40, 40, 40), font=f)
        dr.text((m, 36), "(más bajo = la mano predice mejor el siguiente movimiento humano)", fill=(90, 90, 90), font=f)
        dr.text((m, H - m + 10), f"épocas 1 a {n} ({historia[-1]['minutos']} min la última corrida)", fill=(60, 60, 60), font=f)
    img.save(ruta)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["preparar", "entrenar", "dibujar"])
    ap.add_argument("--minutos", type=float, default=15)
    ap.add_argument("--continuar", action="store_true")
    ap.add_argument("--temperatura", type=float, default=1.0)
    a = ap.parse_args()
    if a.accion == "preparar":
        preparar()
    elif a.accion == "entrenar":
        entrenar(a.minutos, a.continuar)
        sys.stdout.flush()
        os._exit(0)
    else:
        dibujar_todo(a.temperatura)
        sys.stdout.flush()
        os._exit(0)


if __name__ == "__main__":
    main()
