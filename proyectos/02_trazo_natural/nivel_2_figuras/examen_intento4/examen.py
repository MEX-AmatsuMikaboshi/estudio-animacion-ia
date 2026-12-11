"""T07 · Examen del nivel 2, intento 4 (copia de ../examen/examen.py: mismo juez desde cero, archivos de ESTA carpeta): juez reentrenado, medidas independientes y hojas.

Misma receta del juez que en T06 (../../nivel_1_mano/examen_intento4/examen.py), desde cero, pero aquí:
  - cada TRAZO de cada dibujo es una muestra (personas = 1, mano = 0); el juez nunca ve el dibujo completo;
  - la exactitud que cuenta es la BALANCEADA (promedio de acertar personas y acertar mano), con un intervalo
    de 95 % remuestreando DIBUJOS (los trazos de un mismo dibujo van juntos);
  - además se mide el dibujo completo: número de trazos, dirección, dónde empieza, cuánta vuelta da, hueco de
    cierre y pausas (con trazo_figuras.plan_de), comparado con las personas del examen (distancia KS).
Comandos (desde la raíz):
  python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/gpu_juez.csv
         -- python -I proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/examen.py entrenar [--continuar]
  python -I proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/examen.py evaluar        (CPU)
Aprueba si [regla de T06/T07]: exactitud del juez <= 60 %, naturalidad >= 80, error de forma medio <= 5 %.
"""
import argparse
import hashlib
import json
import signal
import sys
import time
from pathlib import Path

import numpy as np
import torch
from scipy.spatial import cKDTree
from scipy.stats import ks_2samp

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[3] / "herramientas"))
sys.path.insert(0, str(CARPETA.parent))
import trazo_juez as juez  # noqa: E402
import trazo_mano as mano  # noqa: E402
import trazo_figuras as tf  # noqa: E402
import trazo_naturalidad as naturalidad  # noqa: E402
from trazo_vigilante import esperar_si_caliente  # noqa: E402

CATS = ["circle", "square", "triangle", "hexagon", "star"]
SEMILLA = 740
EPOCAS = 16
RUTA = CARPETA / "dibujos.npz"


def escribir(nombre, obj):
    (CARPETA / nombre).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8")


def leer():
    with np.load(RUTA) as z:
        meta = json.loads(str(z["meta"]))
        dib = {}
        for m in meta["dibujos"]:
            for k in [m["clave"], m.get("guia")]:
                if k:
                    a = z[k]
                    dib[k] = [a[a[:, 3] == n][:, :3].astype(float) if k[0] != "g" else a[a[:, 2] == n][:, :2].astype(float)
                              for n in np.unique(a[:, 3] if k[0] != "g" else a[:, 2]).astype(int)]
    return meta, dib


def muestras(meta, dib, grupo):
    feats, y, cual = [], [], []
    for i, m in enumerate(meta["dibujos"]):
        if m["grupo"] != grupo:
            continue
        for a in dib[m["clave"]]:
            if len(a) < 3:
                continue
            feats.append(juez.rasgos_entrada(a))
            y.append(1.0 if m["origen"] == "persona" else 0.0)
            cual.append(i)
    return feats, np.asarray(y, np.float32), np.asarray(cual)


def guardar(obj, destino):
    tmp = CARPETA / (destino + ".tmp")
    torch.save(obj, tmp)
    tmp.replace(CARPETA / destino)


def balanceada(p, y):
    bien = (p > 0.5) == (y > 0.5)
    return 0.5 * (bien[y > 0.5].mean() + bien[y < 0.5].mean())


def entrenar(continuar, minutos=4.3):
    if not torch.cuda.is_available():
        raise RuntimeError("Se requiere CUDA para entrenar.")
    t0 = time.time()
    dev = torch.device("cuda:0")
    torch.cuda.set_per_process_memory_fraction(0.5)
    torch.manual_seed(SEMILLA)
    red = juez.crear_red().to(dev)
    opt = torch.optim.AdamW(red.parameters(), lr=0.001)
    perdida = torch.nn.BCEWithLogitsLoss()
    huella = hashlib.sha256(RUTA.read_bytes()).hexdigest()
    meta, dib = leer()
    ent, y, _ = muestras(meta, dib, "entreno")
    val, yv, _ = muestras(meta, dib, "validacion")
    historia, mejor = [], -1.0
    if continuar and (CARPETA / "ultimo.pt").exists():
        ck = torch.load(CARPETA / "ultimo.pt", map_location="cpu")
        assert huella == ck["dibujos_sha256"]
        red.load_state_dict(ck["red"])
        opt.load_state_dict(ck["opt"])
        historia, mejor = ck["historia"], ck["mejor"]
        torch.set_rng_state(ck["azar_cpu"])
        torch.cuda.set_rng_state(ck["azar_gpu"])
    parar = {"ya": False}

    def al_parar(*_):
        parar["ya"] = True
    for s in [getattr(signal, "SIGBREAK", None), signal.SIGINT]:
        if s is not None:
            signal.signal(s, al_parar)
    print(f"Entreno {len(y)} trazos ({int(y.sum())} de personas); validación {len(yv)}; época {len(historia) + 1} de {EPOCAS}.", flush=True)
    for epoca in range(len(historia) + 1, EPOCAS + 1):
        if parar["ya"] or (time.time() - t0) / 60 > minutos:
            print("me detengo antes de la época", epoca, "(tiempo o señal); seguir con --continuar", flush=True)
            break
        rng = np.random.default_rng(SEMILLA + epoca)
        red.train()
        suma = 0.
        for idx in np.array_split(rng.permutation(len(ent)), int(np.ceil(len(ent) / 64))):
            esperar_si_caliente()
            x, largo = juez.lote(ent, idx, rng, True)
            loss = perdida(red(x.to(dev), largo.to(dev)), torch.from_numpy(y[idx]).to(dev))
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(red.parameters(), 1.)
            opt.step()
            suma += loss.item() * len(idx)
        p = juez.predecir(red, val, dev, tam=64)
        exactitud = float(balanceada(p, yv))
        historia.append(dict(epoca=epoca, perdida=suma / len(y), exactitud_validacion_balanceada=exactitud,
                             minutos=round((time.time() - t0) / 60, 2)))
        if exactitud > mejor:
            mejor = exactitud
            guardar(dict(red=red.state_dict(), epoca=epoca, dibujos_sha256=huella), "juez_t07.pt")
        guardar(dict(red=red.state_dict(), opt=opt.state_dict(), historia=historia, mejor=mejor,
                     dibujos_sha256=huella, azar_cpu=torch.get_rng_state(), azar_gpu=torch.cuda.get_rng_state()), "ultimo.pt")
        escribir("entrenamiento.json", historia)
        print(f"Época {epoca}: validación {exactitud:.4f}, pérdida {suma / len(y):.4f}", flush=True)


def error_forma(trazo, guia):
    a = mano.remuestrear(trazo[:, :2], .005)
    g = mano.remuestrear(guia, .005)
    lado = max(np.ptp(g, axis=0).max(), .05)
    return (cKDTree(g).query(a)[0].mean() + cKDTree(a).query(g)[0].mean()) / (2 * lado)


def rasgos_dibujo(trazos, cat):
    p, motivo = tf.plan_de([np.asarray(a) for a in trazos], cat)
    if p is None:
        return None, motivo
    t0 = p["trazos"][0]
    return dict(n_trazos=p["n"], contra_reloj=float(t0["dth"] > 0), inicio_grados=float(np.degrees(t0["th0"]) % 360),
                vueltas=p["vueltas"], hueco=p["hueco"] if p["n"] == 1 else None,
                pausa_ms=float(np.median([t["pausa_ms"] for t in p["trazos"][1:]])) if p["n"] > 1 else None,
                duracion_ms=float(sum(t["dur_ms"] for t in p["trazos"]))), None


def comparar_dibujos(meta, dib):
    out = {}
    for cat in CATS:
        filas = {"persona": [], "mano": []}
        rech = {"persona": 0, "mano": 0}
        for m in meta["dibujos"]:
            if m["grupo"] == "examen" and m["categoria"] == cat:
                r, _ = rasgos_dibujo(dib[m["clave"]], cat)
                if r is None:
                    rech[m["origen"]] += 1
                else:
                    filas[m["origen"]].append(r)
        res = {"rechazados_por_el_filtro": rech}
        for clave in ["n_trazos", "contra_reloj", "inicio_grados", "vueltas", "hueco", "pausa_ms", "duracion_ms"]:
            h = np.asarray([f[clave] for f in filas["persona"] if f[clave] is not None], float)
            q = np.asarray([f[clave] for f in filas["mano"] if f[clave] is not None], float)
            if len(h) < 5 or len(q) < 5:
                res[clave] = None
                continue
            res[clave] = dict(mediana_persona=round(float(np.median(h)), 3), mediana_mano=round(float(np.median(q)), 3),
                              media_persona=round(float(h.mean()), 3), media_mano=round(float(q.mean()), 3),
                              ks=round(float(ks_2samp(h, q).statistic), 3), n=[int(len(h)), int(len(q))])
        out[cat] = res
    return out


def hojas(meta, dib):
    import hoja_figuras as hf
    rng = np.random.default_rng(7208)
    celdas = []
    ex = [m for m in meta["dibujos"] if m["grupo"] == "examen"]
    for cat in CATS:
        for origen, n in [("persona", 3), ("mano", 2)] if cat in ("hexagon", "star") else [("persona", 2), ("mano", 3)]:
            cand = [m for m in ex if m["categoria"] == cat and m["origen"] == origen]
            for i in rng.choice(len(cand), n, replace=False):
                celdas.append(cand[i])
    # 25 celdas: 12 personas y 13 de la mano; se quita una de la mano al azar para dejar 24 (12 y 12)
    manos = [k for k, c in enumerate(celdas) if c["origen"] == "mano"]
    celdas.pop(int(rng.choice(manos)))
    orden = rng.permutation(len(celdas))
    celdas = [celdas[i] for i in orden]
    hf.hoja([(None, dib[c["clave"]]) for c in celdas], CARPETA / "hoja_a_ciegas.png", columnas=6,
            rotulos=[str(k + 1) for k in range(len(celdas))])
    hf.hoja([(None, dib[c["clave"]]) for c in celdas], CARPETA / "hoja_rotulada.png", columnas=6,
            rotulos=[f"{k + 1} {c['origen']}" for k, c in enumerate(celdas)])
    escribir("clave.json", {k + 1: dict(origen=c["origen"], categoria=c["categoria"], id=c["id"]) for k, c in enumerate(celdas)})


def evaluar():
    torch.set_num_threads(4)
    dev = torch.device("cpu")
    red = juez.crear_red()
    ck = torch.load(CARPETA / "juez_t07.pt", map_location=dev)
    red.load_state_dict(ck["red"])
    assert hashlib.sha256(RUTA.read_bytes()).hexdigest() == ck["dibujos_sha256"]
    meta, dib = leer()
    hojas(meta, dib)
    feats, y, cual = muestras(meta, dib, "examen")
    p = juez.predecir(red, feats, dev, tam=64)
    bien = (p > 0.5) == (y > 0.5)
    res = dict(mano=meta["mano"], paso_mano=meta["paso_mano"], lam=meta["lam"], epoca_juez=ck["epoca"],
               n_trazos_examen=int(len(y)), n_trazos_personas=int(y.sum()))
    res["exactitud_juez_balanceada"] = float(balanceada(p, y))
    res["acierta_personas"] = float(bien[y > 0.5].mean())
    res["acierta_mano"] = float(bien[y < 0.5].mean())
    # intervalo: remuestrear dibujos
    dibs = np.unique(cual)
    por = {d: np.flatnonzero(cual == d) for d in dibs}
    rng = np.random.default_rng(7209)
    hum = [d for d in dibs if meta["dibujos"][d]["origen"] == "persona"]
    maq = [d for d in dibs if meta["dibujos"][d]["origen"] == "mano"]
    vals = []
    for _ in range(2000):
        ih = np.concatenate([por[d] for d in rng.choice(hum, len(hum))])
        im = np.concatenate([por[d] for d in rng.choice(maq, len(maq))])
        vals.append(0.5 * (bien[ih].mean() + bien[im].mean()))
    res["intervalo_95_juez"] = np.quantile(vals, [.025, .975]).tolist()
    res["por_figura"] = {}
    for cat in CATS:
        sel = np.asarray([meta["dibujos"][d]["categoria"] == cat for d in cual])
        res["por_figura"][cat] = dict(exactitud_balanceada=float(balanceada(p[sel], y[sel])), trazos=int(sel.sum()))
    # naturalidad (dibujos completos) y forma
    ref = naturalidad.Referencia(por_categoria=300, semilla=11, categorias=CATS)
    ex = [m for m in meta["dibujos"] if m["grupo"] == "examen"]
    for origen in ["persona", "mano"]:
        lista = [dib[m["clave"]] for m in ex if m["origen"] == origen]
        cal = naturalidad.calificar(lista, ref, origen)
        res[f"naturalidad_{origen}"] = cal["total"]
        res[f"naturalidad_por_rasgo_{origen}"] = {k: (v["nota"] if v else None) for k, v in cal["por_rasgo"].items()}
    err = []
    for m in ex:
        if m["origen"] == "mano":
            for a, g in zip(dib[m["clave"]], dib[m["guia"]]):
                err.append(error_forma(a, g))
    err = np.asarray(err)
    res["forma_error_medio_pct"] = round(100 * float(err.mean()), 2)
    res["forma_error_mediano_pct"] = round(100 * float(np.median(err)), 2)
    res["forma_trazos_error_mas_10pct"] = int((err > .10).sum())
    res["dibujo_completo"] = comparar_dibujos(meta, dib)
    res["aprueba"] = dict(juez=res["exactitud_juez_balanceada"] <= 0.60, naturalidad=res["naturalidad_mano"] >= 80,
                          forma=res["forma_error_medio_pct"] <= 5.0)
    escribir("medicion.json", res)
    print(json.dumps({k: v for k, v in res.items() if k not in ("dibujo_completo",)}, ensure_ascii=False, indent=1), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["entrenar", "evaluar"])
    ap.add_argument("--continuar", action="store_true")
    ap.add_argument("--minutos", type=float, default=4.3)
    a = ap.parse_args()
    if a.accion == "entrenar":
        entrenar(a.continuar, a.minutos)
    else:
        evaluar()
    sys.stdout.flush()
    import os
    os._exit(0)
