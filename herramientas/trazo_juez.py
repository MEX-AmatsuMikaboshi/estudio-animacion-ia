"""trazo_juez.py — el JUEZ: un modelo chico que adivina si un trazo es humano o de la máquina (T04).

En sencillo:
  - Le enseñamos miles de trazos humanos de Quick, Draw! (con su tiempo) y miles de trazos "de máquina".
  - Los de máquina salen de trazos humanos "arreglados" (suavizados, con velocidad pareja, con la campana
    de velocidad por regla "minimum jerk", con temblor de seno), de curvas Bézier perfectas y de nuestros
    trazos de antes (motor_trazos.py y el calco U01), igual que en T03.
  - El juez lee el trazo punto por punto (cuánto se movió en x, en y y cuánto tiempo pasó entre puntos)
    con una red recurrente chica (GRU de ida y vuelta) y da una probabilidad de "humano".
  - Para que no haga trampa con detalles tontos, a la mitad de los trazos de máquina les damos el mismo
    "muestreo" que a los humanos (los tiempos entre puntos copiados de un trazo humano real, ~16 ms
    irregulares) y los redondeamos a píxeles como guarda Quick, Draw!. Así tiene que fijarse en el MOVIMIENTO.
  - La prueba se hace con dibujos que el juez nunca vio y con 3 categorías que nunca vio (eye, star, cup).
    Quick, Draw! no dice quién dibujó cada cosa: separar por persona NO se puede; se separa por dibujo y por categoría.

Comandos (desde la raíz del estudio):
  1) preparar los datos (CPU, ~2 min):
       python -I herramientas/trazo_juez.py preparar
     (para el examen de un nivel: --extra ruta.npz [--extra otro.npz] agrega trazos de la mano como negativos)
  2) entrenar (GPU, SIEMPRE a través del vigilante; guarda juez/juez.pt cada 2 min y se puede continuar):
       python -I herramientas/trazo_juez.py entrenar  --minutos 12            (dentro del vigilante, ver juez/NOTAS.md)
       python -I herramientas/trazo_juez.py entrenar  --minutos 12 --continuar
  3) evaluar (exactitud por tipo de negativo, hoja de ejemplos, curva de entrenamiento):
       python -I herramientas/trazo_juez.py evaluar
  4) calificar cualquier .npz de trazos (formato de trazo_datos.py):
       python -I herramientas/trazo_juez.py calificar archivo.npz
     dice qué fracción de los trazos el juez cree humanos y la probabilidad media.

Fuentes: idea de juez recurrente con la trayectoria cruda como en Leiva et al. 2025 (arXiv:2601.11700);
negativos por regla: minimum jerk (Flash y Hogan 1985, doi:10.1523/JNEUROSCI.05-07-01688.1985).
Datos: Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0.
La arquitectura, los tamaños y los tipos de negativo son [DECISIÓN DE DISEÑO]. Todo número es [MEDIDO] con este script.
"""
import argparse
import json
import os
import signal
import sys
import time

import numpy as np
from scipy.ndimage import gaussian_filter1d

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_datos  # noqa: E402
import trazo_medidas as tm  # noqa: E402
import trazo_naturalidad as tn  # noqa: E402

RAIZ = trazo_datos.RAIZ
DIR_J = os.path.join(RAIZ, "proyectos", "02_trazo_natural", "juez")
DATOS = os.path.join(DIR_J, "datos_juez.npz")
PT = os.path.join(DIR_J, "juez.pt")

CATS_PRUEBA = ["eye", "star", "cup"]          # categorías que el juez nunca ve al entrenar
TIPOS = ["humano", "suavizado", "vel_pareja", "minimum_jerk", "mj_seno", "bezier", "motor", "calco"]
MAX_PASOS = 300                                # largo máximo de la secuencia que lee el juez
VEL_MEDIANA = 1.19                             # u/s, se reemplaza con nivel_0_datos/linea_base.json si existe
PAUSA_MEDIANA = 468.0


def _leer_linea_base():
    global VEL_MEDIANA, PAUSA_MEDIANA
    ruta = os.path.join(tn.DIR_N0, "linea_base.json")
    if os.path.exists(ruta):
        with open(ruta, encoding="utf8") as fh:
            r = json.load(fh)["_referencia"]
        VEL_MEDIANA, PAUSA_MEDIANA = float(r["vel_mediana_u_s"]), float(r["pausa_mediana_ms"])


# ============================================================================= fabricar trazos de máquina
def rdp(P, eps):
    """Ramer-Douglas-Peucker: deja solo los puntos que hacen falta para la forma."""
    if len(P) < 3:
        return P
    a, b = P[0], P[-1]
    d = b - a
    n = np.hypot(*d)
    if n < 1e-12:
        dist = np.hypot(*(P - a).T)
    else:
        dist = np.abs(d[0] * (P[:, 1] - a[1]) - d[1] * (P[:, 0] - a[0])) / n
    i = int(np.argmax(dist))
    if dist[i] > eps:
        return np.vstack([rdp(P[:i + 1], eps)[:-1], rdp(P[i:], eps)])
    return np.vstack([a, b])


def guia_perfecta(xy, eps=0.008, paso=0.004, sigma=3.0):
    """El trazo humano vuelto 'perfecto': simplificado, remuestreado parejo y suavizado (lo que será la guía de la mano)."""
    S = rdp(np.asarray(xy, float), eps)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(S, axis=0).T))])
    if s[-1] < 1e-6:
        return S
    q = np.linspace(0, s[-1], max(int(s[-1] / paso), 8))
    P = np.stack([np.interp(q, s, S[:, 0]), np.interp(q, s, S[:, 1])], 1)
    Q = gaussian_filter1d(P, sigma, axis=0, mode="nearest")
    Q[0], Q[-1] = P[0], P[-1]
    return Q


class Muestreo:
    """Tiempos entre puntos copiados de trazos humanos reales (trozos seguidos, para conservar su ritmo)."""

    def __init__(self, dts):
        self.dts = np.clip(np.asarray(dts, float), 1.0, 200.0)

    def tiempos(self, dur_ms, rng, humano=True):
        if not humano:
            n = max(int(np.ceil(dur_ms / (1000 / 60.0))), 2)
            return np.linspace(0, dur_ms, n + 1)
        out, t = [0.0], 0.0
        i = int(rng.integers(len(self.dts)))
        while t < dur_ms:
            t += self.dts[i % len(self.dts)]
            i += 1
            out.append(min(t, dur_ms))
        if out[-1] - out[-2] < 1.0:
            out.pop(-2)
        return np.asarray(out)


def recorrer(P, T, dur_ms, perfil):
    """Pone la polilínea P en los tiempos T (ms) con velocidad 'pareja' o 'minimum_jerk'."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    tau = T / max(dur_ms, 1e-9)
    f = 10 * tau ** 3 - 15 * tau ** 4 + 6 * tau ** 5 if perfil == "minimum_jerk" else tau
    q = f * s[-1]
    return np.stack([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1]), T], 1)


def pixeles(a, escala, rng):
    b = a.copy()
    off = rng.uniform(0, 1, 2)
    b[:, :2] = (np.round(b[:, :2] * escala + off) - off) / escala
    return b


def fabricar(h, escala, tipo, rng, mues, disfraz):
    """Un trazo de máquina a partir del trazo humano h (n,3) en unidades normalizadas y ms."""
    t0 = h[0, 2]
    dur = max(h[-1, 2] - t0, 50.0)
    xy = h[:, :2]
    if tipo == "suavizado":
        a = h.copy()
        a[:, :2] = gaussian_filter1d(xy, 2.0, axis=0, mode="nearest")
        a[:, 2] -= t0
        if not disfraz:
            return a
    elif tipo == "vel_pareja":
        a = recorrer(xy, mues.tiempos(dur, rng, disfraz), dur, "parejo")
    elif tipo == "minimum_jerk":
        a = recorrer(guia_perfecta(xy), mues.tiempos(dur, rng, disfraz), dur, "minimum_jerk")
    elif tipo == "mj_seno":
        G = tn.temblor_seno(guia_perfecta(xy), amp=rng.uniform(0.002, 0.006), rng=rng)
        a = recorrer(G, mues.tiempos(dur, rng, disfraz), dur, "minimum_jerk")
    else:
        raise ValueError(tipo)
    return pixeles(a, escala, rng) if disfraz else a


def de_polilinea(P, rng, mues, disfraz, escala, perfil=None):
    """Trazo sin tiempo (Bézier, motor, calco) a velocidad humana mediana, parejo o minimum jerk."""
    P = np.asarray(P, float)
    L = float(np.sum(np.hypot(*np.diff(P, axis=0).T)))
    dur = max(L / VEL_MEDIANA * 1000.0 * rng.uniform(0.7, 1.4), 50.0)
    perfil = perfil or ("minimum_jerk" if rng.random() < 0.5 else "parejo")
    a = recorrer(P, mues.tiempos(dur, rng, disfraz), dur, perfil)
    return pixeles(a, escala, rng) if disfraz else a


# ============================================================================= preparar los datos
def preparar(por_cat=3000, por_cat_prueba=500, semilla=0, extras=()):
    _leer_linea_base()
    rng = np.random.default_rng(semilla)
    t_ini = time.time()
    trazos, etiqueta, tipo, parte, cat_de, disf = [], [], [], [], [], []

    def poner(a, es_humano, ti, pa, ca, di=0):
        a = tm.limpiar(a)
        if len(a) < 3:
            return
        trazos.append(a.astype(np.float32))
        etiqueta.append(1 if es_humano else 0)
        tipo.append(TIPOS.index(ti) if ti in TIPOS else len(TIPOS) + extras_n.index(ti))
        parte.append(pa)
        cat_de.append(ca)
        disf.append(di)

    extras_n = ["extra:" + os.path.splitext(os.path.basename(e))[0] for e in extras]
    cats = trazo_datos.categorias_disponibles()
    escalas_todas = []
    # pool de tiempos humanos entre puntos (de las categorías de entrenamiento)
    dts = []
    humanos = []  # (trazo, escala, parte, categoria)
    for ci, cat in enumerate(cats):
        c = trazo_datos.Conjunto(cat)
        idx_d = rng.permutation(c.n_dibujos)
        if cat in CATS_PRUEBA:
            grupos = [("prueba_cat_nueva", idx_d[:por_cat_prueba * 3])]
        else:
            corte = int(0.9 * c.n_dibujos)
            grupos = [("entreno", idx_d[:corte]), ("prueba", idx_d[corte:])]
        for nombre, ds in grupos:
            meta = por_cat if nombre == "entreno" else por_cat_prueba
            n = 0
            for d in ds:
                for k in range(c.dib_inicio[d], c.dib_inicio[d + 1]):
                    a = tm.limpiar(c.trazo(k))
                    if len(a) < 4 or tm.largo(a) < 0.03:
                        continue
                    humanos.append((a, float(c.escala[d]), nombre, ci))
                    if nombre == "entreno" and len(dts) < 400000:
                        dts.extend(np.diff(a[:, 2]).tolist())
                    n += 1
                    escalas_todas.append(float(c.escala[d]))
                if n >= meta:
                    break
        print(f"  {cat:12s} listo ({len(humanos)} humanos en total, {time.time() - t_ini:.0f} s)", flush=True)
    mues = Muestreo(dts)
    esc_med = float(np.median(escalas_todas))
    tipos_h = ["suavizado", "vel_pareja", "minimum_jerk", "mj_seno"]
    for i, (a, esc, pa, ci) in enumerate(humanos):
        poner(a, True, "humano", pa, ci)
        ti = tipos_h[i % len(tipos_h)]
        dis = int(rng.random() < 0.5)
        poner(fabricar(a, esc, ti, rng, mues, dis), False, ti, pa, ci, dis)
    print(f"  negativos de trazos humanos listos ({time.time() - t_ini:.0f} s)", flush=True)

    # Bézier y arcos perfectos (de varios tamaños)
    n_bz = len(humanos) // 6
    for i, d in enumerate(tn.trazos_bezier(n_bz, rng)):
        P = d[0] * rng.uniform(0.15, 1.0)
        pa = "entreno" if i % 10 < 8 else ("prueba" if i % 10 == 8 else "prueba_cat_nueva")
        dis = int(rng.random() < 0.5)
        poner(de_polilinea(P, rng, mues, dis, esc_med), False, "bezier", pa, -1, dis)

    # motor_trazos.py: 40 cabezas variadas (20 entreno, 20 prueba) y calco U01 (mitad y mitad)
    var = []
    for i in range(40):
        var.append({"yaw": float(rng.uniform(-80, 80)), "peinado": ["bob", "corto_raya", "ninguno"][i % 3],
                    "menton": float(rng.uniform(1.1, 1.45)), "semilla": i + 100, "temblor": float(i % 2)})
    try:
        motor = [tn.normalizar_xy(d) for d in tn.trazos_motor(var)]
    except Exception as e:  # noqa: BLE001
        print("  aviso: motor_trazos falló:", e, flush=True)
        motor = []
    for j, dib in enumerate(motor):
        pa = "entreno" if j < 20 else "prueba"
        for P in dib:
            for _ in range(3):  # tres tiempos distintos del mismo trazo
                dis = int(rng.random() < 0.5)
                poner(de_polilinea(P, rng, mues, dis, esc_med), False, "motor", pa, -2, dis)
    calco = tn.normalizar_xy(tn.trazos_calco()[0])
    for j, P in enumerate(calco):
        pa = "entreno" if j % 2 == 0 else "prueba"
        for _ in range(3):
            dis = int(rng.random() < 0.5)
            poner(de_polilinea(P, rng, mues, dis, esc_med), False, "calco", pa, -3, dis)

    # extras (para los exámenes: trazos de la mano)
    for e, nom in zip(extras, extras_n):
        c = trazo_datos.Conjunto(e)
        for k in range(c.n_trazos):
            a = c.trazo(k).astype(float).copy()
            a[:, 2] -= a[0, 2]
            pa = "entreno" if c.trazo_dibujo[k] % 10 < 8 else "prueba"
            poner(a, False, nom, pa, -4)

    lon = np.asarray([len(a) for a in trazos])
    os.makedirs(DIR_J, exist_ok=True)
    np.savez_compressed(DATOS, puntos=np.concatenate(trazos, 0), inicio=np.concatenate([[0], np.cumsum(lon)]),
                        etiqueta=np.asarray(etiqueta, np.int8), tipo=np.asarray(tipo, np.int16),
                        parte=np.asarray(parte), categoria=np.asarray(cat_de, np.int16), disfraz=np.asarray(disf, np.int8),
                        nombres_tipo=np.asarray(TIPOS + extras_n), categorias=np.asarray(cats))
    resumen = {}
    for pa in ["entreno", "prueba", "prueba_cat_nueva"]:
        m = np.asarray(parte) == pa
        resumen[pa] = {n: int(np.sum(m & (np.asarray(tipo) == i))) for i, n in enumerate(TIPOS + extras_n)}
    print(json.dumps(resumen, indent=1), flush=True)
    print(f"guardado {os.path.relpath(DATOS, RAIZ)}: {len(trazos)} trazos, largo mediano {int(np.median(lon))} puntos "
          f"({time.time() - t_ini:.0f} s)")


# ============================================================================= el modelo
def rasgos_entrada(a):
    """(n,3) -> (n-1, 4): dx, dy, dt y log de la velocidad, escalados para que queden cerca de 1."""
    d = np.diff(np.asarray(a, np.float32), axis=0)
    dt = np.maximum(d[:, 2], 1.0) / 1000.0
    v = np.hypot(d[:, 0], d[:, 1]) / dt
    return np.stack([d[:, 0] * 30, d[:, 1] * 30, dt * 30, np.log(v + 0.05) / 2], 1).astype(np.float32)


def crear_red():
    import torch
    import torch.nn as nn

    class Juez(nn.Module):
        def __init__(self, h=96):
            super().__init__()
            self.conv = nn.Sequential(nn.Conv1d(4, 64, 5, padding=2), nn.GELU(), nn.Conv1d(64, 64, 5, padding=2), nn.GELU())
            self.gru = nn.GRU(64 + 4, h, num_layers=2, batch_first=True, bidirectional=True, dropout=0.1)
            self.cabeza = nn.Sequential(nn.Linear(4 * h, 128), nn.GELU(), nn.Dropout(0.1), nn.Linear(128, 1))

        def forward(self, x, lon):
            c = self.conv(x.transpose(1, 2)).transpose(1, 2)
            z = torch.cat([c, x], 2)
            pk = nn.utils.rnn.pack_padded_sequence(z, lon.cpu(), batch_first=True, enforce_sorted=False)
            o, _ = self.gru(pk)
            o, _ = nn.utils.rnn.pad_packed_sequence(o, batch_first=True, total_length=x.shape[1])
            m = (torch.arange(x.shape[1], device=x.device)[None, :] < lon[:, None]).float()[..., None]
            media = (o * m).sum(1) / m.sum(1).clamp(min=1)
            maximo = (o + (m - 1) * 1e4).max(1).values
            return self.cabeza(torch.cat([media, maximo], 1)).squeeze(1)

    return Juez()


def lote(feats, idx, rng, entreno):
    import torch
    sel = []
    for i in idx:
        f = feats[i]
        if len(f) > MAX_PASOS:
            j = int(rng.integers(0, len(f) - MAX_PASOS + 1)) if entreno else 0
            f = f[j:j + MAX_PASOS]
        sel.append(f)
    lon = np.asarray([len(f) for f in sel])
    X = np.zeros((len(sel), lon.max(), 4), np.float32)
    for k, f in enumerate(sel):
        X[k, :len(f)] = f
    return torch.from_numpy(X), torch.from_numpy(lon)


def cargar_datos():
    z = np.load(DATOS)
    P, ini = z["puntos"], z["inicio"]
    feats = [rasgos_entrada(P[ini[i]:ini[i + 1]]) for i in range(len(ini) - 1)]
    return z, feats


def predecir(red, feats, dev, tam=1024):
    import torch
    rng = np.random.default_rng(0)
    out = np.zeros(len(feats), np.float32)
    orden = np.argsort([len(f) for f in feats])
    red.eval()
    with torch.no_grad():
        for b in range(0, len(orden), tam):
            idx = orden[b:b + tam]
            X, L = lote(feats, idx, rng, False)
            out[idx] = torch.sigmoid(red(X.to(dev), L.to(dev))).cpu().numpy()
    return out


# ============================================================================= entrenar
def entrenar(minutos=12.0, continuar=False, guardar_cada=120.0, tam_lote=256, semilla=0):
    import torch
    from trazo_vigilante import esperar_si_caliente
    assert torch.cuda.is_available(), "PyTorch no ve CUDA"
    dev = torch.device("cuda:0")
    # En la 1.ª corrida PyTorch se apartó ~15.9 GB de reserva (el modelo es diminuto): tope de 60 % de la tarjeta.
    torch.cuda.set_per_process_memory_fraction(0.6, 0)
    torch.manual_seed(semilla)
    rng = np.random.default_rng(semilla)
    t_carga = time.time()
    z, feats = cargar_datos()
    y = z["etiqueta"].astype(np.float32)
    parte = z["parte"]
    ent = np.where(parte == "entreno")[0]
    val = np.where(parte == "prueba")[0]
    val = val[rng.permutation(len(val))[:6000]]
    print(f"datos: {len(ent)} trazos para entrenar, {len(val)} para vigilar ({time.time() - t_carga:.0f} s para cargar)", flush=True)
    # peso para equilibrar humano/máquina
    pos = y[ent].mean()
    red = crear_red().to(dev)
    print("parámetros del juez:", sum(p.numel() for p in red.parameters()), "| tarjeta:", torch.cuda.get_device_name(0), flush=True)
    opt = torch.optim.AdamW(red.parameters(), 2e-3, weight_decay=1e-4)
    historia, paso, epoca = [], 0, 0
    if continuar and os.path.exists(PT):
        ck = torch.load(PT, map_location=dev)
        red.load_state_dict(ck["red"])
        opt.load_state_dict(ck["opt"])
        historia, paso, epoca = ck["historia"], ck["paso"], ck["epoca"]
        print(f"continúo desde el paso {paso} (época {epoca})", flush=True)
    pw = torch.tensor((1 - pos) / pos, device=dev)
    lossf = torch.nn.BCEWithLogitsLoss(pos_weight=pw)

    def guardar(motivo):
        torch.save({"red": red.state_dict(), "opt": opt.state_dict(), "paso": paso, "epoca": epoca,
                    "historia": historia, "max_pasos": MAX_PASOS}, PT)
        print(f"punto de control guardado: paso {paso}, {motivo}", flush=True)

    def al_parar(*_):
        guardar("me pidieron parar")
        sys.exit(0)

    signal.signal(signal.SIGBREAK if hasattr(signal, "SIGBREAK") else signal.SIGINT, al_parar)
    t0 = ultimo = time.time()
    pausa = 0.0
    lon_ent = np.asarray([min(len(feats[i]), MAX_PASOS) for i in ent])
    fin = False
    while not fin:
        # lotes de largo parecido (más rápido), en orden al azar
        orden = ent[np.argsort(lon_ent + rng.uniform(0, 8, len(ent)))]
        lotes = [orden[b:b + tam_lote] for b in range(0, len(orden), tam_lote)]
        rng.shuffle(lotes)
        red.train()
        suma, cuenta = 0.0, 0
        for idx in lotes:
            pausa += esperar_si_caliente()
            X, L = lote(feats, idx, rng, True)
            X, L = X.to(dev), L.to(dev)
            Y = torch.from_numpy(y[idx]).to(dev)
            loss = lossf(red(X, L), Y)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(red.parameters(), 1.0)
            opt.step()
            paso += 1
            suma += loss.item()
            cuenta += 1
            if time.time() - ultimo > guardar_cada:
                guardar(f"cada {guardar_cada:.0f} s")
                ultimo = time.time()
            if time.time() - t0 - pausa > minutos * 60:
                fin = True
                break
        epoca += 1
        p = predecir(red, [feats[i] for i in val], dev)
        acc = float(np.mean((p > 0.5) == (y[val] > 0.5)))
        historia.append({"epoca": epoca, "paso": paso, "perdida_entreno": suma / max(cuenta, 1), "exactitud_vigilar": acc,
                         "minutos": round((time.time() - t0) / 60, 2)})
        print(f"época {epoca}: pérdida {suma / max(cuenta, 1):.4f}  exactitud (dibujos no vistos) {acc:.4f}  "
              f"{(time.time() - t0) / 60:.1f} min", flush=True)
        for g in opt.param_groups:
            g["lr"] *= 0.85
    guardar(f"fin; {pausa:.0f} s en pausa para enfriar")


# ============================================================================= evaluar
def cargar_juez(dev=None):
    import torch
    dev = dev or torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    if dev.type == "cuda":
        torch.cuda.set_per_process_memory_fraction(0.6, 0)
    red = crear_red().to(dev)
    ck = torch.load(PT, map_location=dev)
    red.load_state_dict(ck["red"])
    return red, dev, ck


def evaluar():
    import trazo_hoja as th
    red, dev, ck = cargar_juez()
    z, feats = cargar_datos()
    y, parte, tipo, disf = z["etiqueta"], z["parte"], z["tipo"], z["disfraz"]
    nombres = list(z["nombres_tipo"])
    cats = list(z["categorias"])
    res = {"_como": "python -I herramientas/trazo_juez.py evaluar", "_fecha": time.strftime("%Y-%m-%d %H:%M"),
           "_paso": ck["paso"], "_epocas": ck["epoca"]}
    for pa in ["prueba", "prueba_cat_nueva"]:
        m = parte == pa
        idx = np.where(m)[0]
        p = predecir(red, [feats[i] for i in idx], dev)
        ok = (p > 0.5) == (y[idx] > 0.5)
        r = {"exactitud_total": round(float(ok.mean()), 4), "n": int(len(idx))}
        # exactitud equilibrada: mitad humanos, mitad máquina
        r["exactitud_equilibrada"] = round(float((ok[y[idx] == 1].mean() + ok[y[idx] == 0].mean()) / 2), 4)
        por = {}
        for ti, nom in enumerate(nombres):
            mm = tipo[idx] == ti
            if mm.sum() == 0:
                continue
            e = {"n": int(mm.sum()), "exactitud": round(float(ok[mm].mean()), 4),
                 "p_humano_media": round(float(p[mm].mean()), 3)}
            if nom != "humano":
                for dv, dn in [(1, "con_disfraz"), (0, "sin_disfraz")]:
                    m2 = mm & (disf[idx] == dv)
                    if m2.sum():
                        e[dn] = round(float(ok[m2].mean()), 4)
            por[nom] = e
        r["por_tipo"] = por
        if pa == "prueba_cat_nueva":
            r["humanos_por_categoria"] = {}
            for ci in sorted(set(z["categoria"][idx][y[idx] == 1].tolist())):
                mm = (z["categoria"][idx] == ci) & (y[idx] == 1)
                r["humanos_por_categoria"][cats[ci]] = round(float(ok[mm].mean()), 4)
        res[pa] = r
        print(pa, json.dumps(r, ensure_ascii=False, indent=1), flush=True)
        if pa == "prueba":
            p_prueba, idx_prueba = p, idx
    # controles: humanos de prueba espejados o girados 90° (la cuadrícula de píxeles se conserva).
    # Siguen siendo movimientos humanos: un buen juez debe decir "humano".
    P, ini = z["puntos"], z["inicio"]
    hum = np.where((parte == "prueba") & (y == 1))[0]
    ctrl = {}
    for nom, M in [("espejo", np.array([[-1, 0], [0, 1]])), ("giro_90", np.array([[0, -1], [1, 0]]))]:
        fs = []
        for i in hum:
            a = P[ini[i]:ini[i + 1]].astype(float).copy()
            a[:, :2] = a[:, :2] @ M.T
            fs.append(rasgos_entrada(a))
        p = predecir(red, fs, dev)
        ctrl[nom] = {"n": len(fs), "fraccion_dicha_humana": round(float(np.mean(p > 0.5)), 4)}
    res["controles_humanos_transformados"] = ctrl
    print("controles", json.dumps(ctrl, ensure_ascii=False), flush=True)
    with open(os.path.join(DIR_J, "evaluacion.json"), "w", encoding="utf8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    curva(ck["historia"], os.path.join(DIR_J, "curva_entrenamiento.png"))
    # hoja de ejemplos: 4 por tipo, con la probabilidad que dio el juez
    rng = np.random.default_rng(1)
    celdas, rot = [], []
    P, ini = z["puntos"], z["inicio"]
    for ti, nom in enumerate(nombres):
        cand = idx_prueba[tipo[idx_prueba] == ti]
        if len(cand) == 0:
            continue
        pp = p_prueba[tipo[idx_prueba] == ti]
        for k in rng.choice(len(cand), min(4, len(cand)), replace=False):
            i = cand[k]
            celdas.append([P[ini[i]:ini[i + 1]].astype(float)])
            rot.append(f"{nom} p={pp[k]:.2f}")
    th.hoja(celdas, os.path.join(DIR_J, "hoja_ejemplos_juez.png"), 8, rot, color_por_velocidad=True, tam=200,
            titulo="Juez v1: p = probabilidad de 'humano' que da el juez. Color = velocidad (azul lento, rojo rápido)")
    return res


def curva(historia, ruta):
    from PIL import Image, ImageDraw
    import trazo_hoja as th
    W, H, m, arriba = 700, 400, 50, 70
    img = Image.new("RGB", (W, H), (252, 251, 247))
    dr = ImageDraw.Draw(img)
    f = th._fuente(14)  # letra con acentos
    dr.rectangle([m, arriba, W - 20, H - m], outline=(120, 120, 120))
    if historia:
        n = len(historia)

        def xy(i, v, lo, hi):
            return m + (W - 20 - m) * (i / max(n - 1, 1)), H - m - (H - m - arriba) * (v - lo) / (hi - lo)
        acc = [h["exactitud_vigilar"] for h in historia]
        los = [h["perdida_entreno"] for h in historia]
        lo_a = min(0.5, min(acc))
        dr.line([xy(i, a, lo_a, 1.0) for i, a in enumerate(acc)], fill=(30, 90, 200), width=3)
        mx = max(los)
        dr.line([xy(i, l, 0, mx) for i, l in enumerate(los)], fill=(200, 60, 40), width=2)
        dr.text((m, 12), f"azul: exactitud en dibujos no vistos (eje de {lo_a:.2f} a 1.00), final {acc[-1]:.3f}",
                fill=(30, 90, 200), font=f)
        dr.text((m, 36), f"rojo: pérdida al entrenar (eje de 0 a {mx:.2f}), final {los[-1]:.4f}", fill=(200, 60, 40), font=f)
        dr.text((m, H - m + 10), f"épocas 1 a {n} (10 minutos en la GPU)", fill=(60, 60, 60), font=f)
    img.save(ruta)


# ============================================================================= calificar un .npz
def calificar_npz(ruta):
    red, dev, _ = cargar_juez()
    c = trazo_datos.Conjunto(ruta)
    feats, cual = [], []
    for k in range(c.n_trazos):
        a = tm.limpiar(c.trazo(k))
        if len(a) >= 3:
            feats.append(rasgos_entrada(a))
            cual.append(k)
    p = predecir(red, feats, dev)
    r = {"archivo": os.path.relpath(os.path.abspath(ruta), RAIZ), "trazos": len(p),
         "fraccion_que_el_juez_cree_humana": round(float(np.mean(p > 0.5)), 4),
         "p_humano_media": round(float(np.mean(p)), 4), "p_humano_mediana": round(float(np.median(p)), 4)}
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return r, p, cual


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["preparar", "entrenar", "evaluar", "calificar"])
    ap.add_argument("npz", nargs="?")
    ap.add_argument("--minutos", type=float, default=12)
    ap.add_argument("--continuar", action="store_true")
    ap.add_argument("--extra", action="append", default=[])
    ap.add_argument("--por-cat", type=int, default=3000)
    a = ap.parse_args()
    if a.accion == "preparar":
        preparar(por_cat=a.por_cat, extras=a.extra)
    elif a.accion == "entrenar":
        entrenar(a.minutos, a.continuar)
        # En la prueba corta el proceso tronó AL CERRARSE (código 0xC0000409) después de guardar bien el .pt;
        # salir directo evita el cierre de CUDA que falla en Windows.
        sys.stdout.flush()
        os._exit(0)
    elif a.accion == "evaluar":
        evaluar()
    else:
        calificar_npz(a.npz)


if __name__ == "__main__":
    main()
