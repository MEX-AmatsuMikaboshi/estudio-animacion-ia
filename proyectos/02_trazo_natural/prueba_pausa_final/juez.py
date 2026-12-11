"""Reentrena el juez en CPU y compara con los dos controles de T11."""

import argparse
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
import torch

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_grabacion_5px"
CPU = CARPETA / "cpu"
RUTA = CARPETA / "dibujos.npz"
sys.path.insert(0, str(ANTERIOR))
import repetir_nivel_2 as receta


def comprobar_corpus(examen):
    with np.load(receta.ORIGINALES) as original, np.load(receta.RUTA) as piso, np.load(RUTA) as pausa:
        assert original.files == piso.files == pausa.files
        assert np.array_equal(original["meta"], piso["meta"]) and np.array_equal(piso["meta"], pausa["meta"])
        cuenta, visibles = Counter(), Counter()
        for elemento in json.loads(str(original["meta"]))["dibujos"]:
            grupo, clave = elemento["grupo"], elemento["clave"]
            if elemento["origen"] == "persona":
                assert np.array_equal(original[clave], pausa[clave])
                continue
            guia = elemento["guia"]
            assert np.array_equal(original[guia], pausa[guia])
            assert np.array_equal(np.unique(original[clave][:, 3]), np.unique(pausa[clave][:, 3]))
            antes, filtrados, despues = map(receta.medir.dividir_dibujo, (original[clave], piso[clave], pausa[clave]))
            for base, sin_pausa, con_pausa in zip(antes, filtrados, despues, strict=True):
                assert len(con_pausa) >= 3 and np.array_equal(base[[0, -1]], con_pausa[[0, -1]])
                assert np.all(np.diff(con_pausa[:, 2]) >= 0)
                cuenta[grupo] += 1
                if grupo == "examen" and not np.array_equal(sin_pausa, con_pausa):
                    assert np.array_equal(np.delete(con_pausa, -2, axis=0), sin_pausa)
                    assert np.array_equal(con_pausa[-2, :2], con_pausa[-1, :2])
                    visibles[len(con_pausa) - 1 <= examen.juez.MAX_PASOS] += 1
        assert set(cuenta) == set(receta.medir.GRUPOS)
    print(f"Personas y guías idénticas. Trazos de la mano con ambos extremos intactos: {dict(cuenta)}")
    print(f"Pausas recuperadas dentro del recorte del juez: {visibles[True]}. Fuera: {visibles[False]}.", flush=True)


def hojas(examen, meta, dibujos):
    # Evitar repetir dibujos de la lámina de la ronda anterior.
    anterior = json.loads((receta.DESTINO / "cpu" / "clave.json").read_text(encoding="utf8"))
    vistos = {fila["id"] for fila in anterior.values()}
    rng = np.random.default_rng(7316)
    celdas = []
    for origen in ("persona", "mano"):
        for indice, cat in enumerate(examen.CATS):
            candidatos = [e for e in meta["dibujos"] if e["grupo"] == "examen" and e["categoria"] == cat
                          and e["origen"] == origen and e["id"] not in vistos
                          and (cat != "circle" or len(dibujos[e["clave"]]) == 1)]
            celdas.extend(candidatos[i] for i in rng.choice(len(candidatos), 3 if indice < 2 else 2, replace=False))
    celdas = [celdas[i] for i in rng.permutation(len(celdas))]
    series = [(None, dibujos[fila["clave"]]) for fila in celdas]
    receta.hoja_gris(series, CPU / "hoja_a_ciegas.png", rotulos=[str(i) for i in range(1, 25)])
    receta.hoja_gris(series, CPU / "hoja_rotulada.png",
                    rotulos=[f"{i} {'Persona' if e['origen'] == 'persona' else 'Mano'}" for i, e in enumerate(celdas, 1)])
    examen.escribir("clave.json", {i: {k: e[k] for k in ("origen", "categoria", "id")}
                                  for i, e in enumerate(celdas, 1)})


def comparar(examen):
    torch.set_num_threads(4)
    cpu = torch.device("cpu")
    red = examen.juez.crear_red()
    resultados = {}
    controles = (
        ("sin_filtro", receta.ORIGINALES, receta.DESTINO / "base_cpu"),
        ("piso_de_5_px", receta.RUTA, receta.DESTINO / "cpu"),
        ("piso_de_5_px_con_pausa", RUTA, CPU),
    )
    y_comun, dibujos_comunes = None, None
    for nombre, ruta, carpeta in controles:
        examen.RUTA = ruta
        historia = json.loads((carpeta / "entrenamiento.json").read_text(encoding="utf8"))
        assert [fila["epoca"] for fila in historia] == list(range(1, examen.EPOCAS + 1))
        ck = torch.load(carpeta / "juez_t07.pt", map_location=cpu, weights_only=True)
        assert hashlib.sha256(examen.RUTA.read_bytes()).hexdigest() == ck["dibujos_sha256"]
        meta, dibujos = examen.leer()
        rasgos, y, indices = examen.muestras(meta, dibujos, "examen")
        if y_comun is None:
            y_comun, dibujos_comunes = y, indices
        else:
            assert np.array_equal(y, y_comun) and np.array_equal(indices, dibujos_comunes)
        red.load_state_dict(ck["red"])
        aciertos = (examen.juez.predecir(red, rasgos, cpu, tam=64) > 0.5) == (y > 0.5)
        porcentaje = 50 * sum(float(aciertos[y == grupo].mean()) for grupo in (0, 1))
        guardado = json.loads((carpeta / "medicion.json").read_text(encoding="utf8"))
        assert np.isclose(porcentaje, 100 * guardado["exactitud_juez_balanceada"], atol=1e-9, rtol=0)
        resultados[nombre] = (porcentaje, aciertos)

    candidato, nuevos = resultados["piso_de_5_px_con_pausa"]
    contrastes = {}
    for nombre, (control, anteriores) in resultados.items():
        if nombre == "piso_de_5_px_con_pausa":
            continue
        rng = np.random.default_rng(7211)
        variaciones = []
        for grupo in (0, 1):
            seleccion = y == grupo
            ids, local = np.unique(indices[seleccion], return_inverse=True)
            conteos = np.bincount(local)
            cambio = nuevos[seleccion].astype(int) - anteriores[seleccion]
            por_dibujo = np.bincount(local, weights=cambio)
            replicas = rng.integers(0, len(ids), size=(5000, len(ids)))
            variaciones.append(por_dibujo[replicas].sum(axis=1) / conteos[replicas].sum(axis=1))
        contrastes[nombre] = {
            "cambio_en_puntos_porcentuales": candidato - control,
            "intervalo_del_95_pct": np.quantile(50 * (variaciones[0] + variaciones[1]), [.025, .975]).tolist(),
        }
    salida = {
        "exactitudes_balanceadas_pct": {nombre: porcentaje for nombre, (porcentaje, _) in resultados.items()},
        "contrastes_de_la_pausa_con_cada_control": contrastes,
        "trazos": len(y), "dibujos": len(np.unique(indices)), "replicas": 5000,
    }
    examen.escribir("comparacion.json", salida)
    print(json.dumps(salida, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=("comprobar", "entrenar", "evaluar", "comparar"))
    parser.add_argument("--continuar", action="store_true")
    parser.add_argument("--minutos", type=float, default=14)
    args = parser.parse_args()
    examen = receta.medir.cargar(receta.medir.NIVEL_2 / "examen.py", "examen_t07")
    examen.CARPETA, examen.RUTA = CPU, RUTA
    CPU.mkdir(exist_ok=True)
    if args.accion == "comprobar":
        comprobar_corpus(examen)
    elif args.accion == "entrenar":
        receta.entrenar_cpu(examen, args.continuar, args.minutos)
    elif args.accion == "evaluar":
        examen.hojas = lambda meta, dibujos: hojas(examen, meta, dibujos)
        examen.evaluar()
    else:
        comparar(examen)


if __name__ == "__main__":
    main()
