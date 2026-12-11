"""Compara en CPU dos modos de guardar la misma cantidad de puntos en validación."""

import hashlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
import torch
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
PAUSA = AQUI.parent / "prueba_pausa_final"
sys.path.insert(0, str(AQUI.parent / "prueba_grabacion_5px"))
import repetir_nivel_2 as receta

DISTANCIA = "distancia_con_pausa"
TIEMPO = "intervalos_de_tiempo"
PERSONA = "persona"
INTERVALOS = ("Quieto", "Más de 0 a <1 px", "De 1 a <5 px", "5 px o más")


def indices_originales(original, filtrado):
    """Comprueba que se conservaron filas originales en el mismo orden."""
    encontrados = []
    inicio = 0
    for punto in filtrado:
        candidatos = np.flatnonzero(np.all(original[inicio:] == punto, axis=1))
        assert len(candidatos), "El punto filtrado no está en orden en el original."
        indice = inicio + int(candidatos[0])
        encontrados.append(indice)
        inicio = indice + 1
    # El último registro queda anclado incluso si dos filas seguidas son idénticas.
    assert np.array_equal(filtrado[-1], original[-1])
    encontrados[-1] = len(original) - 1
    return np.asarray(encontrados)


def elegir_por_tiempo(original, filtrado):
    """Elige puntos originales únicos que mejor se acercan a tiempos equidistantes."""
    indices = indices_originales(original, filtrado)
    assert indices[0] == 0 and len(indices) >= 3
    assert np.all(np.diff(original[:, 2]) >= 0)
    if len(indices) == len(original):
        return original.copy()

    con_pausa = np.array_equal(filtrado[-2, :2], filtrado[-1, :2])
    final_fijo = indices[-2:] if con_pausa else indices[-1:]
    libres = len(filtrado) - 1 - len(final_fijo)
    candidatos = np.arange(1, final_fijo[0])
    if libres == 0:
        return original[np.r_[0, final_fijo]]

    tiempos = original[:, 2].astype(float)
    metas = np.linspace(tiempos[0], tiempos[final_fijo[0]], libres + 2)[1:-1]
    if libres * len(candidatos) > 1_000_000:
        raise ValueError("Trazo demasiado largo para la búsqueda por tiempo de esta prueba.")
    costos = (metas[:, None] - tiempos[candidatos]) ** 2
    if not con_pausa:
        quietos = np.all(original[candidatos, :2] == original[-1, :2], axis=1)
        costos[-1, quietos] = np.inf

    # Cada fila guarda el mejor costo acumulado para terminar en ese punto.
    # El mínimo de los puntos anteriores impone un orden estricto sin reusar filas.
    anteriores = np.full(costos.shape, -1, dtype=int)
    for fila in range(1, libres):
        previo = costos[fila - 1]
        minimo = np.minimum.accumulate(previo)
        posiciones = np.arange(len(candidatos))
        mejor_hasta = np.maximum.accumulate(np.where(previo == minimo, posiciones, 0))
        costos[fila, 0] = np.inf
        costos[fila, 1:] += minimo[:-1]
        anteriores[fila, 1:] = mejor_hasta[:-1]

    posicion = int(np.argmin(costos[-1]))
    assert np.isfinite(costos[-1, posicion])
    elegidos = np.empty(libres, dtype=int)
    for fila in reversed(range(libres)):
        elegidos[fila] = candidatos[posicion]
        posicion = anteriores[fila, posicion]
    return original[np.r_[0, elegidos, final_fijo]]


def pausa_final(trazo):
    if np.array_equal(trazo[-2, :2], trazo[-1, :2]):
        return float(trazo[-1, 2] - trazo[-2, 2])
    return None


def cargar_validacion(examen):
    medidas = defaultdict(list)
    comparados, modificado = [], []
    with np.load(receta.ORIGINALES) as original, np.load(PAUSA / "dibujos.npz") as control:
        assert original.files == control.files and np.array_equal(original["meta"], control["meta"])
        meta = json.loads(str(control["meta"]))
        meta["dibujos"] = [d for d in meta["dibujos"] if d["grupo"] == "validacion"]
        dibujos_distancia, dibujos_tiempo = {}, {}
        for dibujo in meta["dibujos"]:
            clave, escala = dibujo["clave"], dibujo["escala"]
            trazos = receta.medir.dividir_dibujo(control[clave])
            dibujos_distancia[clave] = trazos
            if dibujo["origen"] == PERSONA:
                assert np.array_equal(original[clave], control[clave])
                dibujos_tiempo[clave] = trazos
                medidas[PERSONA].extend((a, escala) for a in trazos)
                continue

            guia = dibujo["guia"]
            assert np.array_equal(original[guia], control[guia])
            assert np.array_equal(np.unique(original[clave][:, 3]), np.unique(control[clave][:, 3]))
            base = receta.medir.dividir_dibujo(original[clave])
            puntos_guia = control[guia]
            guias = [puntos_guia[puntos_guia[:, 2] == n, :2] for n in np.unique(puntos_guia[:, 2])]
            nuevos = []
            for bruto, distancia, g in zip(base, trazos, guias, strict=True):
                tiempo = elegir_por_tiempo(bruto, distancia)
                assert len(distancia) == len(tiempo)
                assert np.array_equal(tiempo[[0, -1]], distancia[[0, -1]])
                assert pausa_final(distancia) == pausa_final(tiempo)
                if pausa_final(distancia) is not None:
                    assert np.array_equal(tiempo[-2:], distancia[-2:])
                indices_originales(bruto, tiempo)
                nuevos.append(tiempo)
                medidas[DISTANCIA].append((distancia, escala))
                medidas[TIEMPO].append((tiempo, escala))
                modificado.append(not np.array_equal(distancia, tiempo))
                comparados.append((examen.error_forma(distancia, g), examen.error_forma(tiempo, g)))
            dibujos_tiempo[clave] = nuevos
    return meta, dibujos_distancia, dibujos_tiempo, medidas, comparados, modificado


def distribucion(trazos):
    pasos = np.concatenate([np.linalg.norm(np.diff(a[:, :2].astype(float), axis=0), axis=1) * escala
                            for a, escala in trazos])
    tiempos = np.concatenate([np.diff(a[:, 2]) for a, _ in trazos])
    pausas = [pausa_final(a) for a, _ in trazos]
    bandas = [pasos == 0, (pasos > 0) & (pasos < 1 - 0.0001),
              (pasos >= 1 - 0.0001) & (pasos < 5 - 0.0001), pasos >= 5 - 0.0001]
    return {
        **receta.medir.resumir(trazos),
        "pasos": len(pasos),
        "bandas_pct": {k: 100 * float(v.mean()) for k, v in zip(INTERVALOS, bandas, strict=True)},
        "pasos_px_p10_p50_p90": np.quantile(pasos, [.1, .5, .9]).tolist(),
        "intervalos_ms_p10_p50_p90": np.quantile(tiempos, [.1, .5, .9]).tolist(),
        "pausas_finales_positivas": sum(p is not None and p > 0 for p in pausas),
    }


def medir_juez(examen, meta, dibujos_distancia, dibujos_tiempo):
    torch.set_num_threads(4)
    cpu = torch.device("cpu")
    ck = torch.load(PAUSA / "cpu" / "juez_t07.pt", map_location=cpu, weights_only=True)
    assert hashlib.sha256((PAUSA / "dibujos.npz").read_bytes()).hexdigest() == ck["dibujos_sha256"]
    historial = json.loads((PAUSA / "cpu" / "entrenamiento.json").read_text(encoding="utf8"))
    red = examen.juez.crear_red()
    red.load_state_dict(ck["red"])

    a, y, dibujo = examen.muestras(meta, dibujos_distancia, "validacion")
    b, otro_y, otro_dibujo = examen.muestras(meta, dibujos_tiempo, "validacion")
    assert np.array_equal(y, otro_y) and np.array_equal(dibujo, otro_dibujo)
    assert all(len(x) == len(z) for x, z in zip(a, b, strict=True))
    prob_a = examen.juez.predecir(red, a, cpu, tam=64)
    prob_b = examen.juez.predecir(red, b, cpu, tam=64)
    validacion_guardada = historial[ck["epoca"] - 1]["exactitud_validacion_balanceada"]
    assert np.isclose(examen.balanceada(prob_a, y), validacion_guardada, rtol=0, atol=1e-9)
    clase_a, clase_b = prob_a > 0.5, prob_b > 0.5
    aciertos_a, aciertos_b = clase_a == (y == 1), clase_b == (y == 1)
    personas, mano = y == 1, y == 0
    assert np.array_equal(clase_a[personas], clase_b[personas])
    delta_mano = aciertos_b[mano].astype(int) - aciertos_a[mano]
    ids, inversos = np.unique(dibujo[mano], return_inverse=True)
    conteos = np.bincount(inversos)
    deltas = np.bincount(inversos, weights=delta_mano)
    replicas = np.random.default_rng(7211).integers(0, len(ids), size=(5000, len(ids)))
    cambios = 50 * deltas[replicas].sum(axis=1) / conteos[replicas].sum(axis=1)
    nota_a = 50 * (aciertos_a[personas].mean() + aciertos_a[mano].mean())
    nota_b = 50 * (aciertos_b[personas].mean() + aciertos_b[mano].mean())
    por_figura = {}
    for nombre in examen.CATS:
        sel = np.asarray([meta["dibujos"][n]["categoria"] == nombre for n in dibujo])
        por_figura[nombre] = {DISTANCIA: 100 * float(examen.balanceada(prob_a[sel], y[sel])),
                             TIEMPO: 100 * float(examen.balanceada(prob_b[sel], y[sel]))}
    limite = examen.juez.MAX_PASOS
    return {
        "epoca_juez_fijo": ck["epoca"],
        "trazos_juez": len(y), "dibujos_juez": len(np.unique(dibujo)),
        "trazos_juez_personas": int(personas.sum()), "trazos_juez_mano": int(mano.sum()),
        "trazos_mano_recortados_por_juez": sum(len(fila) > limite for fila, es_mano in zip(a, mano) if es_mano),
        "exactitud_balanceada_pct": {DISTANCIA: nota_a, TIEMPO: nota_b},
        "acierto_personas_pct": 100 * aciertos_a[personas].mean(),
        "acierto_mano_pct": {DISTANCIA: 100 * aciertos_a[mano].mean(), TIEMPO: 100 * aciertos_b[mano].mean()},
        "mano_cambios_de_correcto_a_incorrecto": int((delta_mano == -1).sum()),
        "mano_cambios_de_incorrecto_a_correcto": int((delta_mano == 1).sum()),
        "cambio_tiempo_menos_distancia_pp": nota_b - nota_a,
        "intervalo_95_cambio_pp": np.quantile(cambios, [.025, .975]).tolist(),
        "exactitud_balanceada_por_figura_pct": por_figura,
    }


def numero(valor):
    return f"{valor:.2f}".replace(".", ",")


def lamina(meta, distancia, tiempo, resumen):
    imagen = Image.new("L", (1240, 1000), 255)
    lapiz = ImageDraw.Draw(imagen)
    grande, medio, chico = map(receta.medir.tipografia, (40, 24, 18))
    lapiz.text((52, 29), "Los mismos puntos en cantidad, elegidos de otra forma", font=grande, fill=23)
    lapiz.text((52, 89), "Figuras de validación del nivel 2. Los puntos grises marcan las posiciones guardadas.",
               font=chico, fill=62)

    for x, etiqueta in ((473, "Por distancia, con pausa"), (947, "Por intervalos de tiempo")):
        lapiz.text((x, 151), etiqueta, font=medio, fill=26, anchor="mm")
    seleccionados = []
    for i, (categoria, nombre) in enumerate((("circle", "Círculo"), ("triangle", "Triángulo"), ("star", "Estrella"))):
        muestras = []
        for d in meta["dibujos"]:
            if d["origen"] != "mano" or d["categoria"] != categoria:
                continue
            a, b = distancia[d["clave"]], tiempo[d["clave"]]
            if categoria == "circle" and len(a) != 1:
                continue
            fraccion = sum(np.any(x != y, axis=1).sum() for x, y in zip(a, b, strict=True)) / sum(map(len, a))
            if fraccion:
                muestras.append((fraccion, d["clave"]))
        muestras.sort()
        _, clave = muestras[len(muestras) // 2]
        seleccionados.append(clave)
        y = 242 + 153 * i
        lapiz.line((52, y - 66, 1188, y - 66), fill=221)
        lapiz.text((54, y - 27), nombre, font=medio, fill=34)
        lapiz.text((54, y + 12), f"{sum(map(len, distancia[clave]))} puntos", font=chico, fill=77)
        union = np.concatenate(distancia[clave])[:, :2]
        centro = (union.max(axis=0) + union.min(axis=0)) / 2
        escala = 113 / np.ptp(union, axis=0).max()
        for x, dibujos in ((473, distancia), (947, tiempo)):
            for trazo in dibujos[clave]:
                puntos = (trazo[:, :2] - centro) * escala + [x, y]
                lapiz.line([tuple(p) for p in puntos], fill=39, width=2, joint="curve")
                for px, py in puntos:
                    lapiz.ellipse((px - 2, py - 2, px + 2, py + 2), fill=115)

    lapiz.line((52, 624, 1188, 624), fill=205)
    lapiz.text((52, 649), "Qué tan separados quedan los puntos", font=medio, fill=32)
    series = ((PERSONA, "Personas", 180), (DISTANCIA, "Por distancia", 82), (TIEMPO, "Por tiempo", 35))
    for i, (_, nombre, tinta) in enumerate(series):
        x = 550 + i * 216
        lapiz.rectangle((x, 652, x + 21, 667), fill=tinta)
        lapiz.text((x + 30, 649), nombre, font=chico, fill=55)
    for i, etiqueta in enumerate(INTERVALOS):
        y = 707 + i * 61
        lapiz.text((53, y + 8), etiqueta, font=chico, fill=50)
        for j, (version, _, tinta) in enumerate(series):
            porcentaje = resumen[version]["bandas_pct"][etiqueta]
            inicio, alto = 257, y + j * 15
            fin = inicio + porcentaje * 8
            if porcentaje:
                lapiz.rectangle((inicio, alto, fin, alto + 10), fill=tinta)
            lapiz.text((fin + 8, alto + 5), f"{numero(porcentaje)} %", font=chico, fill=54, anchor="lm")
    lapiz.text((53, 965), "Un paso es la distancia entre dos puntos consecutivos del mismo trazo.", font=chico, fill=65)
    imagen.save(AQUI / "comparacion.png")
    return seleccionados


def main():
    examen = receta.medir.cargar(receta.medir.NIVEL_2 / "examen.py", "examen_t07")
    meta, distancia, tiempo, medidas, errores, modificado = cargar_validacion(examen)
    resumen = {nombre: distribucion(trazos) for nombre, trazos in medidas.items()}
    ref = examen.naturalidad.Referencia(por_categoria=300, semilla=11, categorias=examen.CATS)
    naturalidad = {}
    for version, dibujos in ((PERSONA, distancia), (DISTANCIA, distancia), (TIEMPO, tiempo)):
        origen = PERSONA if version == PERSONA else "mano"
        lista = [dibujos[d["clave"]] for d in meta["dibujos"] if d["origen"] == origen]
        naturalidad[version] = examen.naturalidad.calificar(lista, ref, origen)["total"]
    salida = {
        "grupo": "validacion",
        "controles": "Misma cantidad de puntos por trazo, extremos y pausa exactos, guías y personas idénticas",
        "trazos_mano_que_cambiaron_de_puntos": sum(modificado),
        "forma_error_medio_pct": dict(zip((DISTANCIA, TIEMPO), (100 * np.mean(errores, axis=0)).tolist(), strict=True)),
        "naturalidad_sobre_100": naturalidad,
        "juez_diagnostico": medir_juez(examen, meta, distancia, tiempo),
        "pasos": resumen,
        "dibujos_en_lamina": lamina(meta, distancia, tiempo, resumen),
    }
    contenido = json.dumps(salida, ensure_ascii=False, indent=2)
    (AQUI / "medicion.json").write_text(contenido + "\n", encoding="utf8")
    print(contenido)


if __name__ == "__main__":
    main()
