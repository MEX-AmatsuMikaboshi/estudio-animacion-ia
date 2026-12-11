"""Compara el alcance en los giros con 8 y 16 divisiones por lado."""

import csv
from functools import partial
import importlib.util
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_alcance_giros_hexagono"
spec = importlib.util.spec_from_file_location("alcance_giros", ANTERIOR / "medir.py")
alcance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(alcance)

giros = alcance.giros_locales
zonas, gradual, temporal, control = alcance.zonas, alcance.gradual, alcance.temporal, alcance.control
VARIANTE = "divisiones_16"
ROTULOS = {giros.BASE: "Control 64/16", VARIANTE: "16 divisiones"}


def comprobar_divisiones():
    original = np.array([[0, 0, 0], [30, 0, 30]], dtype=float)
    intervalos = np.array([[2, 2], [15, 15], [28, 28]], dtype=float)
    antes = giros.ampliar(original, intervalos, 1, divisiones=8)
    nuevo = giros.ampliar(original, intervalos, 1, divisiones=16)
    assert antes.shape == (3, 16) and nuevo.shape == (3, 32)
    assert np.array_equal(antes, nuevo[:, :16])
    assert np.array_equal(nuevo[[0, -1]], np.broadcast_to(intervalos[[0, -1], :1], (2, 32)))
    esperado = 15 + gradual.TOPE * np.r_[np.arange(-16, 0), np.arange(1, 17)] / 16
    np.testing.assert_allclose(np.sort(nuevo[1]), esperado, atol=1e-12, rtol=0)


def medir(meta, datos, registros):
    escalas = {dibujo["clave"]: dibujo["escala"] for dibujo in meta["dibujos"]}
    minimos = {n: dict.fromkeys(alcance.MODOS, 0) for n in (8, 16)}
    filas, ejemplo, mejorados = [], None, []
    puntos_habilitados = trazos_ampliados = 0
    with np.load(temporal.NIVEL_2 / "dibujos.npz") as archivo:
        for clave, indice, fijo, pasos, etiquetas in registros:
            if indice == 0:
                originales = temporal.anterior.dividir_dibujo(archivo[clave])
            base, mezcla = (datos[n][clave][indice] for n in (control.BASE, control.MEZCLA))
            giros_del_trazo = etiquetas["principal"] == giros.GIRO
            argumentos = originales[indice], base, mezcla, fijo, pasos, giros_del_trazo, escalas[clave]
            antes, minimos_8, habilitados, _, mejor_8 = alcance.medir_trazo(*argumentos)
            limitados = {fila["desde_punto"] for fila in antes if not fila["llega_a_5_px"]}
            nuevo, minimos_16, mismos_habilitados, testigo, mejor_16 = alcance.medir_trazo(
                *argumentos, divisiones=16, preferir_pasos=limitados
            )
            assert habilitados == mismos_habilitados and mejor_8 is None and minimos_8["ambos_pisos"] == len(antes)
            for modo in alcance.MODOS:
                assert minimos_16[modo] <= minimos_8[modo]
                minimos[8][modo] += minimos_8[modo]
                minimos[16][modo] += minimos_16[modo]
            if mejor_16 is not None:
                mejorados.append((clave, indice, *mejor_16, etiquetas))
            puntos_habilitados += habilitados
            trazos_ampliados += habilitados > 0

            for fila_8, fila_16 in zip(antes, nuevo, strict=True):
                assert fila_8["desde_punto"] == fila_16["desde_punto"] and fila_8["control_px"] == fila_16["control_px"]
                for modo in alcance.MODOS:
                    campo = f"max_px_{modo}"
                    assert fila_8[campo] <= fila_16[campo]
                if fila_8["llega_a_5_px"]:
                    assert fila_16["cortos_extra_si_llega"] <= fila_8["cortos_extra_si_llega"]
                filas.append({
                    "dibujo": clave, "trazo": indice, "desde_punto": fila_8["desde_punto"], "control_px": fila_8["control_px"],
                    **{f"{campo}_{n}": valor for n, fila in ((8, fila_8), (16, fila_16))
                       for campo, valor in fila.items() if campo not in ("desde_punto", "control_px")},
                })

            if testigo is not None:
                tramo = testigo[0]["desde_punto"]
                fila = next(fila for fila in filas[-len(nuevo):] if fila["desde_punto"] == tramo)
                prioridad = (fila["llega_a_5_px_16"] and not fila["llega_a_5_px_8"],
                             testigo[-1] < testigo[-2], alcance.priorizar_ejemplo(testigo[0]))
                if ejemplo is None or prioridad > ejemplo[0]:
                    ejemplo = prioridad, fila, testigo
    return filas, minimos, puntos_habilitados, trazos_ampliados, mejorados, ejemplo


def comprobar_control(filas, anterior, minimos, puntos, trazos, conteos, n_trazos):
    assert minimos == anterior["minimos_por_modo"]
    assert (puntos, trazos) == (anterior["puntos_habilitados"], anterior["trazos_ampliados"])
    assert len(filas) == anterior["pasos_cortos_control"] and n_trazos == anterior["trazos_mano"]
    assert conteos == anterior["hexagonos"]
    with (ANTERIOR / "por_paso.csv").open(encoding="utf8", newline="") as archivo:
        for previo, fila in zip(csv.DictReader(archivo), filas, strict=True):
            for campo, valor in previo.items():
                actual = fila[campo] if campo in fila else fila[f"{campo}_8"]
                assert ("" if actual is None else str(actual)) == valor


def lamina(resumen, ejemplo):
    _, fila, testigo = ejemplo
    _, fijo, nuevo, escala, distancia, cortos_antes, cortos_nuevos = testigo
    i = fila["desde_punto"]
    imagen = Image.new("L", (1120, 560), 255)
    tinta = ImageDraw.Draw(imagen)
    titulo, subtitulo, texto = map(temporal.anterior.tipografia, (36, 24, 19))
    tinta.text((38, 25), "Más posiciones en los giros del hexágono", font=titulo, fill=25)
    tinta.text((40, 80), "Mismos hexágonos de validación y mismos límites de distancia", font=texto, fill=55)
    tinta.text((42, 157), "Divisiones por lado", font=texto, fill=55)
    for x, n in ((328, 8), (440, 16)):
        tinta.text((x, 159), str(n), anchor="mm", font=subtitulo, fill=25)
    for y, campo, rotulo in ((224, "minimo", "Mínimo de pasos cortos"),
                            (298, "limitados", "Quedan por debajo de 5 px"),
                            (372, "alcanzables", "Llegan a 5 px por separado")):
        tinta.line((40, y - 35, 489, y - 35), fill=208)
        tinta.text((42, y), rotulo, anchor="lm", font=texto, fill=32)
        for x, n in ((328, "8"), (440, "16")):
            tinta.text((x, y), str(resumen[campo][n]), anchor="mm", font=subtitulo, fill=25)
    tinta.text((42, 461), "Cada paso une dos puntos del mismo trazo.", font=texto, fill=55)
    tinta.text((42, 493), "El dibujo de la derecha amplía un giro.", font=texto, fill=55)

    borde = slice(max(0, i - 3), i + 5)
    juntos = np.concatenate([fijo[borde, :2], nuevo[borde, :2]]) * escala
    inferior, superior = juntos.min(axis=0), juntos.max(axis=0)
    centro = (inferior + superior) / 2
    zoom = min(13.0, np.min([219, 177] / np.maximum(superior - inferior, 1)))
    for x, rotulo, trazo, largo in ((531, "Control", fijo, fila["control_px"]), (814, "16 divisiones", nuevo, distancia)):
        tinta.text((x + 130, 155), rotulo, anchor="mt", font=subtitulo, fill=25)
        detalle = Image.new("L", (260, 218), 247)
        dibujo = ImageDraw.Draw(detalle)
        puntos = (trazo[:, :2] * escala - centro) * zoom + [130, 109]
        dibujo.line([tuple(p) for p in puntos[borde]], fill=143, width=3)
        dibujo.line([tuple(p) for p in puntos[i:i + 2]], fill=20, width=5)
        for px, py in puntos[i:i + 2]:
            dibujo.ellipse((px - 4, py - 4, px + 4, py + 4), fill=20)
        imagen.paste(detalle, (x, 195))
        tinta.text((x + 130, 430), f"{zonas.formato(largo)} px", anchor="mt", font=subtitulo, fill=25)
    tinta.text((802, 482), f"Pasos cortos en este trazo   {cortos_antes} → {cortos_nuevos}",
               anchor="mt", font=texto, fill=55)
    imagen.save(CARPETA / "malla.png")


def validar(meta, datos, registros, mejorados, minimos):
    variante = datos[giros.BASE].copy()
    mejoras = {r[:2]: r for r in mejorados}
    dibujos_cambiados = {r[0] for r in mejorados}
    for clave in dibujos_cambiados:
        variante[clave] = list(variante[clave])
    for clave, indice, trazo, _, _ in mejorados:
        variante[clave][indice] = trazo
    datos = {control.BASE: datos[control.BASE], giros.BASE: datos[giros.BASE], VARIANTE: variante}
    registros = {"personas": registros["personas"], giros.BASE: registros[giros.BASE],
                 VARIANTE: [mejoras.get(r[:2], r) for r in registros[giros.BASE]]}
    tabla = giros.medir_zonas(registros, variantes=(VARIANTE,))
    assert tabla[VARIANTE]["zonas"]["giros"]["cortos"] == minimos["ambos_pisos"]
    cruces = giros.transiciones(registros[giros.BASE], registros[VARIANTE])
    for zona, matriz in cruces.items():
        assert matriz[2][1] == matriz[3][1] == 0
        if zona != "giros":
            assert matriz[3][2] == 0

    examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "examen_fijo_malla")
    prob, y, ids, epoca = temporal.pasar_juez(examen, meta, datos)
    giros.verificar_juez(meta, prob, y, ids, CARPETA, variantes=(VARIANTE,))
    previo = json.loads((giros.ANTERIOR / "medicion.json").read_text(encoding="utf8"))["juez_fijo"]
    assert len(y) == previo["trazos"] and epoca == previo["epoca"]
    juez = control.cuadricula.comparar(prob, y, ids, giros.BASE)
    assert juez[giros.BASE]["exactitud_balanceada_pct"] == previo["exactitud_balanceada_pct"][giros.BASE]
    mascara_hex = np.array([meta["dibujos"][i]["categoria"] == "hexagon" for i in ids])
    juez_hex = control.cuadricula.comparar({n: p[mascara_hex] for n, p in prob.items()}, y[mascara_hex],
                                          ids[mascara_hex], giros.BASE)
    meta_hex = {"dibujos": [d for d in meta["dibujos"] if d["categoria"] == "hexagon"]}
    medidas = temporal.medidas_independientes(examen, meta_hex, datos)
    evaluacion = giros.evaluar(tabla, medidas, juez, registros, restringir=True, variantes=(VARIANTE,))[VARIANTE]
    ejemplos = giros.hojas(meta, datos, registros, VARIANTE, CARPETA, restringir=True, variantes=(VARIANTE,),
                          rotulos=ROTULOS, titulo_extra="Los hexágonos de la malla de 16 divisiones", semilla=16481)
    return {
        "epoca_juez_fijo": epoca, "puntuaciones_control_reproducidas": len(y),
        "dibujos_cambiados": len(dibujos_cambiados), "por_zona": tabla, "transiciones": cruces,
        "juez_total": juez, "juez_hexagonos": juez_hex, "medidas_hexagonos": medidas,
        "criterio_conjunto": "APROBADO" if evaluacion["proponer_examen"] else "FALLIDO",
        "evaluacion": evaluacion, "ejemplos_emparejados": ejemplos,
    }


def main():
    comprobar_divisiones()
    alcance.comprobar_por_enumeracion()
    temporal.torch.set_num_threads(4)
    meta, validacion = temporal.leer_validacion()
    ajustar = partial(gradual.ajustar, ampliar_candidatos=giros.ampliar,
                      variantes=zonas.VARIANTES, calcular_coste=zonas.cubica.coste)
    datos, _, integridad = gradual.preparar(meta, validacion, ajustar, zonas.VARIANTES)
    registros, conteos = zonas.reunir_hexagonos(meta, datos)
    anterior = json.loads((ANTERIOR / "medicion.json").read_text(encoding="utf8"))
    previo = json.loads((CARPETA.parent / "prueba_ampliacion_giros_hexagono" / "medicion.json").read_text(encoding="utf8"))
    assert integridad == previo["integridad_control"]
    assert len(meta["dibujos"]) == anterior["dibujos_validacion"] and temporal.GRUPO == anterior["particion"]
    mano = registros[giros.BASE]
    filas, minimos, puntos, trazos, mejorados, ejemplo = medir(meta, datos, mano)
    comprobar_control(filas, anterior, minimos[8], puntos, trazos, conteos, len(mano))
    validacion = validar(meta, datos, registros, mejorados, minimos[16])

    alcanzables = {str(n): sum(f[f"llega_a_5_px_{n}"] for f in filas) for n in (8, 16)}
    limitados = {n: len(filas) - valor for n, valor in alcanzables.items()}
    assert limitados["8"] == anterior["quedan_cortos"] and alcanzables["8"] == anterior["pueden_alargarse"]
    extra = [f["cortos_extra_si_llega_16"] for f in filas if f["llega_a_5_px_16"] and not f["llega_a_5_px_8"]]
    assert len(extra) == alcanzables["16"] - alcanzables["8"]
    _, fila_ejemplo, testigo = ejemplo
    resumen = {
        "particion": temporal.GRUPO, "dispositivo": "cpu", "dibujos_validacion": len(meta["dibujos"]),
        "hexagonos": conteos, "trazos_mano": len(mano), "puntos_habilitados": puntos, "trazos_ampliados": trazos,
        "pasos_cortos_control": len(filas), "minimos_por_modo": minimos,
        "minimo": {str(n): m["ambos_pisos"] for n, m in minimos.items()},
        "alcanzables": alcanzables, "limitados": limitados, "trazos_con_minimo_menor": len(mejorados),
        "nuevos_alcanzables_por_cambio_en_cortos": {k: extra.count(k) for k in sorted(set(extra))},
        "limitados_sin_pisos_16": sum(f["max_px_sin_pisos_16"] < alcance.UMBRAL for f in filas),
        "ejemplo": {**fila_ejemplo, "distancia_alternativa_px": testigo[-3],
                    "cortos_del_trazo_control": testigo[-2], "cortos_del_trazo_alternativa": testigo[-1]},
        "control_reproducido": "APROBADA", "enumeracion": "APROBADA",
        "reduccion_del_minimo": "APROBADA" if mejorados else "FALLIDA",
        "validacion_variante": validacion, "examen_formal": "NO EJECUTADO", "revision_externa": "NO EJECUTADA",
    }
    with (CARPETA / "por_paso.csv").open("w", encoding="utf8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    giros.guardar_json(CARPETA / "medicion.json", resumen)
    lamina(resumen, ejemplo)
    salida = (
        f"CPU, validación. {len(mano)} trazos de la mano en {conteos['mano']} hexágonos.\n"
        f"Con 8 → 16 divisiones, mínimo conjunto: {minimos[8]['ambos_pisos']} → {minimos[16]['ambos_pisos']}.\n"
        f"Alcanzables: {alcanzables['8']} → {alcanzables['16']}. Limitados: {limitados['8']} → {limitados['16']}.\n"
        f"Trazos con mínimo menor: {len(mejorados)}. Cambios en pasos cortos de los nuevos alcanzables: "
        f"{resumen['nuevos_alcanzables_por_cambio_en_cortos']}.\n"
        f"Ejemplo: {fila_ejemplo['control_px']:.4f} → {testigo[-3]:.4f} px. Pasos cortos del trazo: {testigo[-2]} → {testigo[-1]}.\n"
        f"Reducción del mínimo: {resumen['reduccion_del_minimo']}. Control y enumeración: APROBADAS.\n"
        f"Juez fijo, época {validacion['epoca_juez_fijo']}: "
        f"{validacion['puntuaciones_control_reproducidas']} puntuaciones del control reproducidas.\n"
        f"Criterio conjunto: {validacion['criterio_conjunto']}. {validacion['evaluacion']['pruebas']}\n"
        "Examen formal NO EJECUTADO. Revisión externa NO EJECUTADA.\n"
    )
    (CARPETA / "salida.txt").write_text(salida, encoding="utf8")
    print(salida, end="")


if __name__ == "__main__":
    main()
