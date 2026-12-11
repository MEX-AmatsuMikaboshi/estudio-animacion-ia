"""T15 · Prueba 4 (el juez reentrenado) EN EL PROCESADOR, para no usar la gráfica (picos de 215 W sin resolver).

En sencillo:
  - Positivos (humano): trazos de diseñadores de la REFERENCIA (OpenSketch) para entrenar; los del CONTROL para probar.
  - Negativos (mano): dibujos NUEVOS de la mano v13 c2 para entrenar (semilla de escenas 2525, mano desde 9000:
    ni desarrollo ni examen); para probar, los 48 dibujos del examen (semilla 1515, mano desde 5000), rehechos igual.
  - Misma red que herramientas/trazo_juez.py (crear_red, rasgos_entrada), entrenada aquí en CPU, 5 min como tope.
  - Cada trazo se normaliza solo (su lado mayor = 1; el tiempo en ms queda) para que el juez no gane por el TAMAÑO:
    los trazos de un boceto completo son más chicos respecto al dibujo que los de una caja sola [DECISIÓN DE DISEÑO].
  - Exactitud de la prueba = promedio de acierto en humanos y en mano (equilibrada). Aprueba si ≤ 60 % (criterio.md).

Comando (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/juez_cpu.py
Salida: juez_cpu.json, trazos_mano_juez.npz (caché de los trazos de la mano), juez_cpu.pt.
"""
import json
import time

import numpy as np
import torch

import comun as cm
from comun import e3
import trazo_juez as tj

import argparse  # noqa: E402

_ap = argparse.ArgumentParser()
_ap.add_argument("--grabar", action="store_true", help="intento 2: grabar la mano como la tableta (comun.Tableta)")
_ap.add_argument("--sin-repetidos", action="store_true", help="control: quitar puntos de tiempo repetido en ambos lados")
_ap.add_argument("--sufijo", default="", help="se agrega al nombre de juez_cpu*.json / .pt")
_ap.add_argument("--cache", default="trazos_mano_juez.npz", help="caché de trazos de la mano (bórrala si cambia el planeador)")
_ap.add_argument("--epocas", type=int, default=0, help="si > 0: entrena exactamente N épocas (sin el tope de 5 min; "
                 "es CPU, el tope de 5 min es de la GPU) para comparar variantes con el mismo entrenamiento")
_ap.add_argument("--planeador", default="", help="'v2' = planeador suelto del intento 2 (comun.usar_planeador_v2)")
_ap.add_argument("--mano", default="v13", help="intento 3: 'v14' (trazo_mano_v14) con --pt")
_ap.add_argument("--pt", default="mano_v13_c2.pt", help="punto de control de la mano (en esta carpeta)")
_ap.add_argument("--prob-repaso", type=float, default=None, help="intento 3: 0.85 (medir_repasos.py)")
_ARGS = _ap.parse_args()
GRABAR, SIN_REP, SUF = _ARGS.grabar, _ARGS.sin_repetidos, _ARGS.sufijo
PT = cm.CARPETA / _ARGS.pt
CACHE = cm.CARPETA / _ARGS.cache
MINUTOS = 5.0
LOTE = 128


def generar(sem_esc, sem_mano, n_el, n_c1, n_c2, modelo_dur):
    if _ARGS.mano == "v14":
        from trazo_mano_v14 import ManoV14 as ManoV13
    else:
        from trazo_mano_v13 import ManoV13
    rng = np.random.default_rng(sem_esc)
    escenas = [cm.escena_elipse(rng) for _ in range(n_el)] + \
              [cm.escena_caja(rng, 1) for _ in range(n_c1)] + [cm.escena_caja(rng, 2) for _ in range(n_c2)]
    dib = e3.Dibujante(semilla=sem_mano)
    dib.mano = ManoV13(ruta=PT)
    out = []
    for i, esc in enumerate(escenas):
        dib.semilla = sem_mano + 10000 * i
        r = cm.dibujar(esc, sem_mano + i, dib, modelo_dur)
        out += [d["xy_t"].copy() for d in r["dibujo"]]
    return out


def por_trazo(a):
    a = np.asarray(a, np.float64)
    xy = a[:, :2] - a[:, :2].min(0)
    s = max(float(xy.max()), 1e-9)
    return np.column_stack([xy / s, a[:, 2] - a[0, 2]])


def feats(lista):
    return [tj.rasgos_entrada(por_trazo(a)) for a in lista if len(a) >= 3]


def guardar_lista(nombre, lista, z):
    z[nombre + "_p"] = np.concatenate(lista)
    z[nombre + "_i"] = np.cumsum([0] + [len(a) for a in lista])


def leer_lista(z, nombre):
    P, ini = z[nombre + "_p"], z[nombre + "_i"]
    return [P[ini[k]:ini[k + 1]] for k in range(len(ini) - 1)]


def main():
    t0 = time.time()
    torch.manual_seed(0)
    rng = np.random.default_rng(0)
    ref_b = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    ctl_b = cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True)
    hum_ent = [a for b in ref_b for a in b["trazos"]]
    hum_pru = [a for b in ctl_b for a in b["trazos"]]
    if CACHE.exists():
        z = np.load(CACHE)
        mano_ent, mano_pru = leer_lista(z, "ent"), leer_lista(z, "pru")
    else:
        ref = cm.RefOS([b["trazos"] for b in ref_b])
        cm.usar_pausas_disenadores(ref)
        if _ARGS.planeador == "v2":
            cm.usar_planeador_v2()
        if _ARGS.prob_repaso is not None:
            cm.V2["prob_repaso"] = _ARGS.prob_repaso
        md = cm.modelo_duracion(ref_b)
        mano_pru = generar(1515, 5000, 24, 12, 12, md)
        print("mano examen:", len(mano_pru), "trazos", f"({time.time() - t0:.0f} s)", flush=True)
        mano_ent = generar(2525, 9000, 60, 30, 30, md)
        print("mano entreno:", len(mano_ent), "trazos", f"({time.time() - t0:.0f} s)", flush=True)
        z = {}
        guardar_lista("ent", mano_ent, z)
        guardar_lista("pru", mano_pru, z)
        np.savez_compressed(CACHE, **z)
    if GRABAR:
        tab = cm.Tableta(hum_ent)                     # solo la referencia
        rg = np.random.default_rng(4242)
        mano_ent = [tab.grabar(a, rg) for a in mano_ent]
        mano_pru = [tab.grabar(a, rg) for a in mano_pru]
    if SIN_REP:
        hum_ent, hum_pru = [cm.quitar_repetidos(a) for a in hum_ent], [cm.quitar_repetidos(a) for a in hum_pru]
        mano_ent, mano_pru = [cm.quitar_repetidos(a) for a in mano_ent], [cm.quitar_repetidos(a) for a in mano_pru]
    Fh, Fm = feats(hum_ent), feats(mano_ent)
    Th, Tm = feats(hum_pru), feats(mano_pru)
    print(f"entreno: {len(Fh)} humanos, {len(Fm)} mano | prueba: {len(Th)} humanos, {len(Tm)} mano", flush=True)

    F = Fh + Fm
    y = np.r_[np.ones(len(Fh)), np.zeros(len(Fm))].astype(np.float32)
    perm = rng.permutation(len(F))
    nv = len(F) // 10
    val, ent = perm[:nv], perm[nv:]
    red = tj.crear_red()
    opt = torch.optim.AdamW(red.parameters(), 2e-3, weight_decay=1e-4)
    pos = y[ent].mean()
    lossf = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor((1 - pos) / pos))
    dev = torch.device("cpu")
    hist, epoca, fin, tini = [], 0, False, time.time()
    lon = np.asarray([min(len(F[i]), tj.MAX_PASOS) for i in ent])
    while not fin:
        orden = ent[np.argsort(lon + rng.uniform(0, 8, len(ent)))]
        lotes = [orden[b:b + LOTE] for b in range(0, len(orden), LOTE)]
        rng.shuffle(lotes)
        red.train()
        suma = 0.0
        for k, idx in enumerate(lotes):
            X, L = tj.lote(F, idx, rng, True)
            loss = lossf(red(X, L), torch.from_numpy(y[idx]))
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(red.parameters(), 1.0)
            opt.step()
            suma += loss.item()
            if _ARGS.epocas <= 0 and time.time() - tini > MINUTOS * 60:
                fin = True
                break
        epoca += 1
        if _ARGS.epocas > 0 and epoca >= _ARGS.epocas:
            fin = True
        p = tj.predecir(red, [F[i] for i in val], dev)
        acc = float(np.mean((p > 0.5) == (y[val] > 0.5)))
        hist.append(dict(epoca=epoca, perdida=suma / max(k + 1, 1), exactitud_vigilar=acc,
                         minutos=round((time.time() - tini) / 60, 2)))
        print(hist[-1], flush=True)
        for g in opt.param_groups:
            g["lr"] *= 0.85
    torch.save(red.state_dict(), cm.CARPETA / f"juez_cpu{SUF}.pt")
    ph = tj.predecir(red, Th, dev)
    pm = tj.predecir(red, Tm, dev)
    acierto_h, acierto_m = float((ph > 0.5).mean()), float((pm <= 0.5).mean())
    eq = (acierto_h + acierto_m) / 2
    out = dict(_como="python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py "
                     "proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/juez_cpu.py",
               _fecha=time.strftime("%Y-%m-%d %H:%M"), normalizacion="cada trazo, lado mayor = 1; tiempo en ms",
               opciones=vars(_ARGS),
               entreno=dict(humanos=len(Fh), mano=len(Fm)), prueba=dict(humanos=len(Th), mano=len(Tm)),
               historia=hist, acierto_humanos=acierto_h, acierto_mano=acierto_m, exactitud_equilibrada=eq,
               prob_humano_media=dict(humanos=float(ph.mean()), mano=float(pm.mean())), umbral=0.60,
               estado="APROBADA" if eq <= 0.60 else "FALLIDA", segundos=round(time.time() - t0))
    (cm.CARPETA / f"juez_cpu{SUF}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("PRUEBA 4:", out["estado"], "exactitud equilibrada", round(eq, 4), "humanos", round(acierto_h, 4),
          "mano", round(acierto_m, 4))


if __name__ == "__main__":
    main()
