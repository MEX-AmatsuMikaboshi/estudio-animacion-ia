"""Juez, medidas independientes y hojas de T06, intento 4 (mano v4). Copia sin cambios de ../examen/examen.py
(misma receta del juez, desde cero); trabaja con los archivos de ESTA carpeta. Comandos en RESULTADO.md."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch
from scipy.spatial import cKDTree

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[3] / "herramientas"))
import trazo_juez as juez
import trazo_mano as mano
import trazo_naturalidad as naturalidad
from trazo_vigilante import esperar_si_caliente

SEMILLA = 660
EPOCAS = 16


def escribir(nombre, obj):
    (CARPETA / nombre).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8")


def por_trazo(z, nombre):
    puntos, inicio = z[nombre], z["inicio_" + nombre]
    return [puntos[a:b] for a, b in zip(inicio[:-1], inicio[1:])]


def conjunto(z, nombres, particion):
    ids = np.flatnonzero(z["grupo"] == particion)
    trazos = [por_trazo(z, nombre) for nombre in nombres]
    feats = [juez.rasgos_entrada(lista[i]) for lista in trazos for i in ids]
    y = np.repeat(np.array([1, 0], np.float32), len(ids))
    return feats, y


def guardar(modelo, destino):
    tmp = CARPETA / (destino + ".tmp")
    torch.save(modelo, tmp)
    tmp.replace(CARPETA / destino)


def entrenar(continuar):
    if not torch.cuda.is_available():
        raise RuntimeError("Se requiere CUDA para entrenar.")
    dev = torch.device("cuda:0")
    torch.cuda.set_per_process_memory_fraction(0.5)
    torch.manual_seed(SEMILLA)
    red = juez.crear_red().to(dev)
    opt = torch.optim.AdamW(red.parameters(), lr=0.001)
    perdida = torch.nn.BCEWithLogitsLoss()
    ruta_pares = CARPETA / "pares.npz"
    huella = hashlib.sha256(ruta_pares.read_bytes()).hexdigest()
    with np.load(ruta_pares) as z:
        assert len(np.unique(z["id"])) == len(z["id"])
        ent, y = conjunto(z, ["persona", "mano"], "entreno")
        val, yv = conjunto(z, ["persona", "mano"], "validacion")
    historia, mejor = [], -1.0
    if continuar:
        ck = torch.load(CARPETA / "ultimo.pt", map_location="cpu")
        assert huella == ck["pares_sha256"]
        red.load_state_dict(ck["red"])
        opt.load_state_dict(ck["opt"])
        historia, mejor = ck["historia"], ck["mejor"]
        torch.set_rng_state(ck["azar_cpu"])
        torch.cuda.set_rng_state(ck["azar_gpu"])
    print(f"Entreno {len(y)}; validación {len(yv)}; {EPOCAS} épocas. Dispositivo {torch.cuda.get_device_name()}.", flush=True)
    for epoca in range(len(historia) + 1, EPOCAS + 1):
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
        exactitud = float(np.mean((p > 0.5) == yv))
        historia.append(dict(epoca=epoca, perdida=suma / len(y), exactitud_validacion=exactitud))
        if exactitud > mejor:
            mejor = exactitud
            guardar(dict(red=red.state_dict(), epoca=epoca, pares_sha256=huella), "juez_t06.pt")
        guardar(dict(red=red.state_dict(), opt=opt.state_dict(), historia=historia, mejor=mejor,
                     pares_sha256=huella, azar_cpu=torch.get_rng_state(), azar_gpu=torch.cuda.get_rng_state()), "ultimo.pt")
        escribir("entrenamiento.json", historia)
        print(f"Época {epoca}: validación {exactitud:.4f}, pérdida {suma / len(y):.4f}", flush=True)


def hojas(ids, categorias, personas, generados):
    rng = np.random.default_rng(6601)
    celdas = []
    for cat in mano.CATS:
        muestra = rng.choice(np.flatnonzero(categorias == cat), 6, replace=False)
        for n, i in enumerate(muestra):
            origen = "persona" if n < 3 else "mano"
            trazo = personas[i] if n < 3 else generados[i]
            celdas.append((trazo, origen, ids[i]))
    rng.shuffle(celdas)
    pares = [(None, a) for a, _, _ in celdas]
    mano.hoja_guias(pares, CARPETA / "hoja_a_ciegas.png", columnas=6)
    mano.hoja_guias(pares, CARPETA / "hoja_rotulada.png", columnas=6,
                    rotulos=[f"{i+1} {origen}" for i, (_, origen, _) in enumerate(celdas)])
    escribir("clave.json", {i + 1: dict(origen=o, dibujo=str(k)) for i, (_, o, k) in enumerate(celdas)})


def diagnostico(trazos):
    def cuartiles(valores):
        return np.quantile(valores, [.25, .5, .75]).tolist()

    return dict(duracion_ms_cuartiles=cuartiles([a[-1, 2] - a[0, 2] for a in trazos]),
                puntos_cuartiles=cuartiles([len(a) for a in trazos]),
                primer_intervalo_ms_cuartiles=cuartiles([a[1, 2] - a[0, 2] for a in trazos]),
                ultimo_intervalo_ms_cuartiles=cuartiles([a[-1, 2] - a[-2, 2] for a in trazos]),
                fraccion_sin_desplazamiento_final=float(np.mean([np.array_equal(a[-2, :2], a[-1, :2]) for a in trazos])))


def error_forma(trazo, guia):
    # Mismos puntos y distancias que mano.error_guia, sin construir la matriz
    # cuadrática completa cuando la mano se aleja durante miles de pasos.
    a = mano.remuestrear(trazo[:, :2], .005)
    g = mano.remuestrear(guia, .005)
    lado = max(np.ptp(g, axis=0).max(), .05)
    ida = cKDTree(g).query(a)[0].mean()
    vuelta = cKDTree(a).query(g)[0].mean()
    return (ida + vuelta) / (2 * lado)


def evaluar():
    torch.set_num_threads(4)
    dev = torch.device("cpu")
    red = juez.crear_red()
    ck = torch.load(CARPETA / "juez_t06.pt", map_location=dev)
    red.load_state_dict(ck["red"])
    ruta = CARPETA / "pares.npz"
    assert hashlib.sha256(ruta.read_bytes()).hexdigest() == ck["pares_sha256"]
    with np.load(ruta) as z:
        idx = np.flatnonzero(z["grupo"] == "examen")
        categorias, ids = z["categoria"][idx], z["id"][idx]
        series = {}
        for nom in ["persona", "mano", "continua", "guia"]:
            lista = por_trazo(z, nom)
            series[nom] = [lista[i] for i in idx]
        paso = int(z["paso_mano"])
    hojas(ids, categorias, series["persona"], series["mano"])
    ref = naturalidad.Referencia(por_categoria=300, categorias=mano.CATS)
    res = dict(paso_mano=paso, epoca_juez=ck["epoca"], n_pares=len(idx), grupos={})
    nombres = ["persona", "mano", "continua"]
    entradas = [juez.rasgos_entrada(a) for nom in nombres for a in series[nom]]
    probabilidades = juez.predecir(red, entradas, dev, tam=64).reshape(len(nombres), len(idx))
    aciertos = []
    for nom, p in zip(nombres, probabilidades):
        trazos = series[nom]
        bien = (p > 0.5) == (nom == "persona")
        if nom != "continua":
            aciertos.append(bien)
        error = np.array([error_forma(a, g) for a, g in zip(trazos, series["guia"])])
        medidas = naturalidad.calificar([[a] for a in trazos], ref, nom)
        res["grupos"][nom] = dict(aciertos=int(bien.sum()), error_medio=float(error.mean()), medidas=medidas,
            diagnostico=diagnostico(trazos), error_mediano=float(np.median(error)),
            n_error_mayor_005=int(sum(error > .05)),
            peor=dict(id=str(ids[error.argmax()]), categoria=str(categorias[error.argmax()]),
                      error=float(error.max()), puntos=len(trazos[error.argmax()])),
            por_categoria={c: dict(n=int(sum(categorias == c)), aciertos=int(bien[categorias == c].sum()),
                                   error_medio=float(error[categorias == c].mean())) for c in mano.CATS})
    # Incertidumbre por remuestreo de dibujos: mantener juntas las predicciones de cada par.
    por_dibujo = np.mean(aciertos, axis=0)
    rng = np.random.default_rng(6602)
    medias = rng.choice(por_dibujo, (5000, len(por_dibujo)), replace=True).mean(axis=1)
    res["exactitud_juez"] = float(por_dibujo.mean())
    res["intervalo_95_juez"] = np.quantile(medias, [.025, .975]).tolist()
    escribir("medicion.json", res)
    print("Examen sobre", len(idx), "pares. Exactitud:", res["exactitud_juez"])
    for nom, r in res["grupos"].items():
        print(nom, "aciertos", r["aciertos"], "naturalidad", r["medidas"]["total"], "error", r["error_medio"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("accion", choices=["entrenar", "evaluar"])
    parser.add_argument("--continuar", action="store_true")
    args = parser.parse_args()
    if args.accion == "entrenar":
        entrenar(args.continuar)
    else:
        evaluar()
