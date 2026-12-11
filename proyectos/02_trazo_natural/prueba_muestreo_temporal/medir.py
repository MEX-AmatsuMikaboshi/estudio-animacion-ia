"""Compara el piso con pausa y un remuestreo por tiempo, solo en validación."""

import csv
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
import torch
from PIL import Image, ImageDraw
from scipy.stats import ks_2samp

CARPETA = Path(__file__).resolve().parent
PROYECTO = CARPETA.parent
ANTERIOR = PROYECTO / "prueba_pausa_final"
NIVEL_2 = PROYECTO / "nivel_2_figuras" / "examen_intento4"
JUEZ = ANTERIOR / "cpu" / "juez_t07.pt"
GRUPO = "validacion"
VERSIONES = ("piso_con_pausa", "parejo_en_tiempo")
CATEGORIAS = {"circle": "Círculo", "square": "Cuadrado", "triangle": "Triángulo",
              "hexagon": "Hexágono", "star": "Estrella"}

spec = importlib.util.spec_from_file_location("medir_piso_5px", PROYECTO / "prueba_grabacion_5px" / "medir.py")
anterior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(anterior)

sys.path.insert(0, str(PROYECTO.parents[1] / "herramientas"))
import trazo_naturalidad as naturalidad


def fin_del_movimiento(trazo):
    # Conserva toda la cola quieta, con sus posiciones y marcas de tiempo.
    movimientos = np.flatnonzero(np.any(trazo[:-1, :2] != trazo[-1, :2], axis=1))
    return int(movimientos[-1] + 1) if movimientos.size else 0


def remuestrear(original, base):
    corte = fin_del_movimiento(base)
    t_inicio, t_fin = base[[0, corte], 2]
    assert np.all(np.diff(original[:, 2]) > 0)
    tiempos = np.linspace(t_inicio, t_fin, corte + 1)
    x, y = (np.interp(tiempos, original[:, 2], eje) for eje in original[:, :2].T)
    nuevo = base.copy()
    nuevo[:corte] = np.column_stack((x, y, tiempos))[:-1]
    assert len(nuevo) == len(base) and np.array_equal(nuevo[[0, -1]], base[[0, -1]])
    assert fin_del_movimiento(nuevo) == corte and np.array_equal(nuevo[corte:], base[corte:])
    assert np.array_equal(nuevo[:corte + 1, 2], tiempos)
    assert np.all(np.diff(nuevo[:, 2]) > 0)
    return nuevo


def leer_validacion():
    datos = {version: {} for version in VERSIONES}
    with np.load(NIVEL_2 / "dibujos.npz") as original, np.load(ANTERIOR / "dibujos.npz") as base:
        assert np.array_equal(original["meta"], base["meta"])
        meta = {"dibujos": [fila for fila in json.loads(str(base["meta"]))["dibujos"]
                            if fila["grupo"] == GRUPO]}
        for fila in meta["dibujos"]:
            clave = fila["clave"]
            trazos = [a.astype(float) for a in anterior.dividir_dibujo(base[clave])]
            datos[VERSIONES[0]][clave] = trazos
            if fila["origen"] == "persona":
                datos[VERSIONES[1]][clave] = trazos
                assert np.array_equal(original[clave], base[clave])
                continue
            crudos = anterior.dividir_dibujo(original[clave])
            datos[VERSIONES[1]][clave] = [remuestrear(crudo, trazo)
                                         for crudo, trazo in zip(crudos, trazos, strict=True)]
            guia = base[fila["guia"]]
            assert np.array_equal(original[fila["guia"]], guia)
            fila["guias"] = [guia[guia[:, 2] == n, :2].astype(float) for n in np.unique(guia[:, 2])]
    return meta, datos


def pasar_juez(examen, meta, datos):
    huella_base = hashlib.sha256((ANTERIOR / "dibujos.npz").read_bytes()).hexdigest()
    cpu = torch.device("cpu")
    ck = torch.load(JUEZ, map_location=cpu, weights_only=True)
    assert huella_base == ck["dibujos_sha256"]
    red = examen.juez.crear_red()
    red.load_state_dict(ck["red"])
    historia = json.loads((JUEZ.parent / "entrenamiento.json").read_text(encoding="utf8"))
    mejor = next(item for item in historia if item["epoca"] == ck["epoca"])
    probabilidades, etiquetas, indices = {}, {}, {}
    for nombre, dibujos in datos.items():
        rasgos, etiquetas[nombre], indices[nombre] = examen.muestras(meta, dibujos, GRUPO)
        probabilidades[nombre] = examen.juez.predecir(red, rasgos, cpu, tam=64)
    base = VERSIONES[0]
    y, ids = etiquetas[base], indices[base]
    for nombre in datos:
        assert np.array_equal(y, etiquetas[nombre]) and np.array_equal(ids, indices[nombre])
        assert np.array_equal(probabilidades[base][y == 1], probabilidades[nombre][y == 1])
    assert np.isclose(examen.balanceada(probabilidades[base], y), mejor["exactitud_validacion_balanceada"],
                      atol=1e-9, rtol=0)
    return probabilidades, y, ids, ck["epoca"]


def lectura_juez(probabilidades, y, ids, meta):
    aciertos = {nombre: (p > .5) == (y == 1) for nombre, p in probabilidades.items()}
    por_muestra = np.asarray([meta["dibujos"][i]["categoria"] for i in ids])
    grupos = {"todas": np.ones(len(y), bool), **{cat: por_muestra == cat for cat in CATEGORIAS}}
    resultados = {}
    for categoria, seleccion in grupos.items():
        humanas, mano = seleccion & (y == 1), seleccion & (y == 0)
        resultados[categoria] = {}
        for nombre, acierto in aciertos.items():
            persona_correcta = 100 * float(acierto[humanas].mean())
            mano_correcta = 100 * float(acierto[mano].mean())
            resultados[categoria][nombre] = {
                "exactitud_balanceada_pct": (persona_correcta + mano_correcta) / 2,
                "personas_identificadas_pct": persona_correcta,
                "mano_identificada_pct": mano_correcta,
                "probabilidad_mediana_de_persona_para_mano": float(np.median(probabilidades[nombre][mano])),
                "trazos_persona": int(humanas.sum()), "trazos_mano": int(mano.sum()),
            }
    base, nuevo = (aciertos[nombre][y == 0] for nombre in VERSIONES)
    _, local = np.unique(ids[y == 0], return_inverse=True)
    conteos = np.bincount(local)
    diferencia = np.bincount(local, weights=nuevo.astype(int) - base.astype(int))
    replicas = np.random.default_rng(7211).integers(0, len(conteos), size=(5000, len(conteos)))
    cambios = 50 * diferencia[replicas].sum(axis=1) / conteos[replicas].sum(axis=1)
    resultados["cambio_balanceado"] = {
        "puntos_porcentuales": 50 * float((nuevo.astype(int) - base.astype(int)).mean()),
        "intervalo_del_95_pct_por_dibujos_de_mano": np.quantile(cambios, [.025, .975]).tolist(),
        "trazos_de_mano_antes_correctos_ahora_no": int((base & ~nuevo).sum()),
        "trazos_de_mano_antes_incorrectos_ahora_si": int((~base & nuevo).sum()),
    }
    return resultados


def medidas_independientes(examen, meta, datos):
    personas = [datos[VERSIONES[0]][f["clave"]] for f in meta["dibujos"] if f["origen"] == "persona"]
    rasgos_humanos, _ = naturalidad.tabla_rasgos(personas)
    rasgos = ("cv_vel", "temblor_rms", "vel_inicio_rel", "vel_final_rel", "gancho_inicio_grados",
              "gancho_final_grados", "picos_por_unidad", "ley_potencia_pendiente")
    resultado = {}
    for nombre, dibujos in datos.items():
        filas = [f for f in meta["dibujos"] if f["origen"] == "mano"]
        manos = [dibujos[f["clave"]] for f in filas]
        trazos = [(a, f["escala"]) for f, dibujo in zip(filas, manos, strict=True) for a in dibujo]
        tabla, _ = naturalidad.tabla_rasgos(manos)
        error = 100 * np.array([examen.error_forma(a, g) for f, dibujo in zip(filas, manos, strict=True)
                                for a, g in zip(dibujo, f["guias"], strict=True)])
        resultado[nombre] = {
            **anterior.resumir(trazos),
            "forma_error_medio_pct": float(error.mean()),
            "distancia_ks_a_personas_de_validacion": {
                rasgo: float(ks_2samp(naturalidad.valores(rasgos_humanos, rasgo),
                                     naturalidad.valores(tabla, rasgo)).statistic)
                for rasgo in rasgos},
        }
    return resultado


def lamina(meta, datos):
    imagen = Image.new("L", (1240, 820), 255)
    dibujo = ImageDraw.Draw(imagen)
    grande, media, chica = map(anterior.tipografia, (41, 26, 20))
    dibujo.text((42, 29), "Los mismos trazos, dos maneras de guardar puntos", fill=24, font=grande)
    dibujo.text((42, 88), "Cada punto negro es una posición guardada. Abajo se ve en qué instante se guardó.",
                fill=62, font=chica)
    ejemplos = []
    for fila, categoria in enumerate(("circle", "star")):
        candidatos = sorted((f for f in meta["dibujos"] if f["origen"] == "mano" and f["categoria"] == categoria
                             and len(datos[VERSIONES[0]][f["clave"]]) == 1
                             and fin_del_movimiento(datos[VERSIONES[0]][f["clave"]][0]) < len(datos[VERSIONES[0]][f["clave"]][0]) - 1),
                            key=lambda f: (len(datos[VERSIONES[0]][f["clave"]][0]), f["clave"]))
        clave = candidatos[len(candidatos) // 2]["clave"]
        trazos = [datos[nombre][clave][0] for nombre in VERSIONES]
        xys = np.concatenate([a[:, :2] for a in trazos])
        centro = (xys.min(axis=0) + xys.max(axis=0)) / 2
        escala = 181 / np.ptp(xys, axis=0).max()
        inicio, fin = trazos[0][[0, -1], 2]
        pausa = fin - trazos[0][fin_del_movimiento(trazos[0]), 2]
        ejemplos.append({"categoria": categoria, "clave": clave, "puntos": len(trazos[0]), "pausa_ms": pausa})
        arriba = 150 + fila * 316
        dibujo.text((42, arriba + 70), CATEGORIAS[categoria], fill=24, font=media)
        dibujo.text((42, arriba + 113), f"{len(xys) // 2} puntos\nPausa de {pausa:.0f} ms", fill=62, font=chica, spacing=6)
        for columna, (rotulo, trazo) in enumerate(zip(("Piso de 5 px con pausa", "Parejo en el tiempo"), trazos, strict=True)):
            cx = 460 + columna * 523
            dibujo.text((cx, arriba), rotulo, anchor="mt", fill=24, font=media)
            puntos = (trazo[:, :2] - centro) * escala + [cx, arriba + 134]
            dibujo.line([tuple(punto) for punto in puntos], fill=142, width=2)
            for x, y in puntos:
                dibujo.ellipse((x - 2, y - 2, x + 2, y + 2), fill=22)
            y = arriba + 253
            dibujo.line((cx - 208, y, cx + 208, y), fill=156, width=1)
            for x in cx - 208 + 416 * (trazo[:, 2] - inicio) / (fin - inicio):
                dibujo.line((x, y - 8, x, y + 8), fill=39, width=1)
            dibujo.text((cx - 208, y + 20), "0 ms", fill=62, font=chica)
            dibujo.text((cx + 208, y + 20), f"{fin - inicio:.0f} ms", anchor="rt", fill=62, font=chica)
    imagen.save(CARPETA / "comparacion.png")
    return ejemplos


def guardar_probabilidades(meta, probabilidades, y, ids):
    with (CARPETA / "por_trazo.csv").open("w", newline="", encoding="utf8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(("dibujo", "trazo_en_muestra", "figura", "origen", *VERSIONES))
        conteos = {}
        for pos, i in enumerate(ids):
            fila = meta["dibujos"][i]
            conteos[i] = conteos.get(i, 0) + 1
            assert y[pos] == (fila["origen"] == "persona")
            escritor.writerow((fila["clave"], conteos[i], fila["categoria"], fila["origen"],
                               *(float(probabilidades[n][pos]) for n in VERSIONES)))


def main():
    torch.set_num_threads(4)
    examen = anterior.cargar(NIVEL_2 / "examen.py", "examen_t07")
    meta, datos = leer_validacion()
    probabilidades, y, ids, epoca = pasar_juez(examen, meta, datos)
    resultado = {
        "particion": GRUPO, "epoca_juez_fijo": epoca, "dibujos_puntuados": len(np.unique(ids)),
        "juez": lectura_juez(probabilidades, y, ids, meta),
        "medidas_independientes": medidas_independientes(examen, meta, datos),
        "ejemplos_de_la_lamina": lamina(meta, datos),
    }
    guardar_probabilidades(meta, probabilidades, y, ids)
    texto = json.dumps(resultado, ensure_ascii=False, indent=2) + "\n"
    (CARPETA / "medicion.json").write_text(texto, encoding="utf8")
    print(texto, end="")


if __name__ == "__main__":
    main()
