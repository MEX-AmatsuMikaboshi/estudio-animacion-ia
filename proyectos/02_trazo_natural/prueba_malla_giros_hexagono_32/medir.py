"""Compara 16 y 32 divisiones sobre los mismos recorridos de validación."""

import csv
from functools import partial
import importlib.util
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_malla_giros_hexagono"
spec = importlib.util.spec_from_file_location("malla_previa", ANTERIOR / "medir.py")
malla = importlib.util.module_from_spec(spec)
spec.loader.exec_module(malla)
alcance, giros = malla.alcance, malla.giros
zonas, gradual, temporal, control = malla.zonas, malla.gradual, malla.temporal, malla.control
BASE, PREVIA, NUEVA = giros.BASE, malla.VARIANTE, "divisiones_32"
DIVISIONES = (16, 32)
VARIANTES = (PREVIA, NUEVA)
ROTULOS = {**malla.ROTULOS, NUEVA: "32 divisiones"}


def comprobar_mallas():
    malla.comprobar_divisiones()
    alcance.comprobar_por_enumeracion()
    original = np.array([[0, 0, 0], [30, 0, 30]], dtype=float)
    intervalos = np.array([[2, 2], [15, 15], [28, 28]], dtype=float)
    previa = giros.ampliar(original, intervalos, 1, divisiones=16)
    nueva = giros.ampliar(original, intervalos, 1, divisiones=32)
    assert nueva.shape == (3, 64)
    np.testing.assert_array_equal(nueva[:, :32], previa)
    np.testing.assert_array_equal(nueva[[0, -1]], np.broadcast_to(intervalos[[0, -1], :1], (2, 64)))
    esperado = 15 + gradual.TOPE * np.r_[np.arange(-32, 0), np.arange(1, 33)] / 32
    np.testing.assert_allclose(np.sort(nueva[1]), esperado, atol=1e-12, rtol=0)


def medir(meta, datos, mano, anterior):
    escalas = {d["clave"]: d["escala"] for d in meta["dibujos"]}
    minimos = {n: dict.fromkeys(alcance.MODOS, 0) for n in DIVISIONES}
    filas, ejemplo, mejorados = [], None, 0
    variantes = {n: {} for n in VARIANTES}
    puntos = trazos = 0
    with np.load(temporal.NIVEL_2 / "dibujos.npz") as archivo:
        for registro in mano:
            clave, indice, fijo, pasos, etiquetas = registro
            if indice == 0:
                originales = temporal.anterior.dividir_dibujo(archivo[clave])
            base, mezcla = (datos[n][clave][indice] for n in (control.BASE, control.MEZCLA))
            giros_del_trazo = etiquetas["principal"] == giros.GIRO
            argumentos = originales[indice], base, mezcla, fijo, pasos, giros_del_trazo, escalas[clave]
            antes, minimo_16, habilitados, _, mejor_16 = alcance.medir_trazo(*argumentos, divisiones=16)
            limitados = {f["desde_punto"] for f in antes if not f["llega_a_5_px"]}
            despues, minimo_32, nuevos_habilitados, testigo, mejor_32 = alcance.medir_trazo(
                *argumentos, divisiones=32, preferir_pasos=limitados
            )
            assert habilitados == nuevos_habilitados
            puntos += habilitados
            trazos += habilitados > 0
            for modo in alcance.MODOS:
                assert minimo_32[modo] <= minimo_16[modo]
                minimos[16][modo] += minimo_16[modo]
                minimos[32][modo] += minimo_32[modo]

            previo = registro if mejor_16 is None else (clave, indice, *mejor_16, etiquetas)
            variantes[PREVIA][registro[:2]] = previo
            minimo_previo, minimo_nuevo = (m["ambos_pisos"] for m in (minimo_16, minimo_32))
            if minimo_nuevo < minimo_previo:
                assert mejor_32 is not None
                variantes[NUEVA][registro[:2]] = (clave, indice, *mejor_32, etiquetas)
                mejorados += 1
            else:
                variantes[NUEVA][registro[:2]] = previo

            for fila_16, fila_32 in zip(antes, despues, strict=True):
                i = fila_16["desde_punto"]
                assert i == fila_32["desde_punto"] and fila_16["control_px"] == fila_32["control_px"]
                assert all(fila_16[f"max_px_{m}"] <= fila_32[f"max_px_{m}"] for m in alcance.MODOS)
                if fila_16["llega_a_5_px"]:
                    assert fila_32["llega_a_5_px"]
                    assert fila_32["cortos_extra_si_llega"] <= fila_16["cortos_extra_si_llega"]
                filas.append({
                    "dibujo": clave, "trazo": indice, "desde_punto": i, "control_px": fila_16["control_px"],
                    **{f"{campo}_{n}": valor for n, fila in zip(DIVISIONES, (fila_16, fila_32), strict=True)
                       for campo, valor in fila.items() if campo not in ("desde_punto", "control_px")},
                    "paso_malla_16_px": float(previo[3][i]),
                    "paso_malla_32_px": float(variantes[NUEVA][registro[:2]][3][i]),
                })
            if testigo is not None:
                fila, _, recorrido, escala, largo, _, cortos_nuevos = testigo
                i = fila["desde_punto"]
                prioridad = (fila["llega_a_5_px"] and i in limitados,
                             minimo_previo - cortos_nuevos, largo - previo[3][i])
                if ejemplo is None or prioridad > ejemplo[0]:
                    ejemplo = (prioridad, clave, indice, i, escala, previo[2], recorrido,
                               float(previo[3][i]), largo, minimo_previo, cortos_nuevos)

    assert (puntos, trazos) == (anterior["puntos_habilitados"], anterior["trazos_ampliados"])
    assert minimos[16] == anterior["minimos_por_modo"]["16"]
    with (ANTERIOR / "por_paso.csv").open(encoding="utf8", newline="") as archivo:
        for previa, nueva in zip(csv.DictReader(archivo), filas, strict=True):
            for campo, valor in previa.items():
                if campo in nueva:
                    assert ("" if nueva[campo] is None else str(nueva[campo])) == valor, (campo, previa["dibujo"])
    return filas, minimos, variantes, mejorados, ejemplo


def lamina(resumen, ejemplo):
    _, _, _, i, escala, previo, nuevo, antes, despues, cortos_antes, cortos_nuevos = ejemplo
    imagen = Image.new("L", (1120, 530), 255)
    tinta = ImageDraw.Draw(imagen)
    titulo, medio, texto = map(temporal.anterior.tipografia, (36, 24, 19))
    tinta.text((38, 24), "Pasos cortos en los giros del hexágono", font=titulo, fill=24)
    tinta.text((40, 79), "Comparación en los mismos dibujos, con los mismos límites de distancia", font=texto, fill=60)
    tinta.text((40, 160), "Divisiones por lado", font=texto, fill=54)
    for x, n in zip((350, 458), DIVISIONES, strict=True):
        tinta.text((x, 170), str(n), anchor="mm", font=medio, fill=24)
    indicadores = ((238, "minimo", "Mínimo de pasos cortos"),
                   (314, "limitados", "Quedan por debajo de 5 px"),
                   (390, "alcanzables", "Llegan a 5 px por separado"))
    for y, campo, rotulo in indicadores:
        tinta.line((40, y - 33, 505, y - 33), fill=210)
        tinta.text((40, y), rotulo, anchor="lm", font=texto, fill=32)
        for x, n in zip((350, 458), DIVISIONES, strict=True):
            tinta.text((x, y), str(resumen[campo][str(n)]), anchor="mm", font=medio, fill=24)

    borde = slice(max(0, i - 3), i + 5)
    juntos = np.concatenate([previo[borde, :2], nuevo[borde, :2]]) * escala
    centro = (juntos.min(axis=0) + juntos.max(axis=0)) / 2
    zoom = min(13, np.min([217, 174] / np.maximum(np.ptp(juntos, axis=0), 1)))
    for x, rotulo, trazo, largo in ((537, "16 divisiones", previo, antes), (816, "Recorrido con 32", nuevo, despues)):
        tinta.text((x + 130, 156), rotulo, anchor="mt", font=medio, fill=24)
        detalle = Image.new("L", (260, 212), 246)
        lapiz = ImageDraw.Draw(detalle)
        puntos = (trazo[:, :2] * escala - centro) * zoom + [130, 106]
        lapiz.line(list(map(tuple, puntos[borde])), fill=145, width=3)
        lapiz.line(list(map(tuple, puntos[i:i + 2])), fill=20, width=5)
        for px, py in puntos[i:i + 2]:
            lapiz.ellipse((px - 4, py - 4, px + 4, py + 4), fill=20)
        imagen.paste(detalle, (x, 198))
        tinta.text((x + 130, 426), f"{zonas.formato(largo)} px", anchor="mt", font=medio, fill=24)
    tinta.text((802, 476), f"Pasos cortos en este trazo   {cortos_antes} → {cortos_nuevos}",
               anchor="mt", font=texto, fill=55)
    imagen.save(CARPETA / "malla.png")


def validar(meta, datos, registros, variantes, minimos, ancla):
    dibujos_actualizados = {}
    for nombre, trazos in variantes.items():
        variante = datos[BASE].copy()
        cambiados = {clave for clave, i, trazo, _, _ in trazos.values() if trazo is not datos[BASE][clave][i]}
        for clave in cambiados:
            variante[clave] = [trazos[clave, i][2] for i in range(len(variante[clave]))]
        datos[nombre] = variante
        registros[nombre] = list(trazos.values())
        dibujos_actualizados[nombre] = len(cambiados)
    datos = {n: datos[n] for n in (control.BASE, BASE, *VARIANTES)}
    tabla = giros.medir_zonas(registros, variantes=VARIANTES)
    cruces = {}
    for n, nombre in zip(DIVISIONES, VARIANTES, strict=True):
        assert tabla[nombre]["zonas"]["giros"]["cortos"] == minimos[n]["ambos_pisos"]
        cruces[nombre] = giros.transiciones(registros[BASE], registros[nombre])
        for zona, matriz in cruces[nombre].items():
            assert matriz[2][1] == matriz[3][1] == 0
            if zona != "giros":
                assert matriz[3][2] == 0

    examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "examen_fijo_malla_32")
    prob, y, ids, epoca = temporal.pasar_juez(examen, meta, datos)
    giros.verificar_juez(meta, prob, y, ids, CARPETA, variantes=VARIANTES)
    reproducidas = 0
    with (ANTERIOR / "por_trazo.csv").open(encoding="utf8", newline="") as a, \
         (CARPETA / "por_trazo.csv").open(encoding="utf8", newline="") as b:
        for previa, actual in zip(csv.DictReader(a), csv.DictReader(b), strict=True):
            assert all(actual[campo] == valor for campo, valor in previa.items())
            reproducidas += 1
    assert len(y) == reproducidas == ancla["puntuaciones_control_reproducidas"] and epoca == ancla["epoca_juez_fijo"]
    juez = control.cuadricula.comparar(prob, y, ids, BASE)
    mascara = np.array([meta["dibujos"][i]["categoria"] == "hexagon" for i in ids])
    juez_hex = control.cuadricula.comparar({n: p[mascara] for n, p in prob.items()}, y[mascara], ids[mascara], BASE)
    meta_hex = {"dibujos": [d for d in meta["dibujos"] if d["categoria"] == "hexagon"]}
    medidas = temporal.medidas_independientes(examen, meta_hex, datos)
    assert medidas[PREVIA] == ancla["medidas_hexagonos"][PREVIA]
    assert tabla[PREVIA] == ancla["por_zona"][PREVIA]
    frente_control = giros.evaluar(tabla, medidas, juez, registros, restringir=True, variantes=VARIANTES)
    relativos = [{BASE: dic[PREVIA], NUEVA: dic[NUEVA]} for dic in (tabla, medidas, juez, registros)]
    frente_16 = giros.evaluar(*relativos, restringir=True, variantes=(NUEVA,))[NUEVA]
    preferir_32 = frente_16["proponer_examen"] and frente_control[NUEVA]["proponer_examen"]
    ejemplos = giros.hojas(meta, datos, registros, NUEVA, CARPETA, restringir=True, variantes=VARIANTES,
                          rotulos=ROTULOS, titulo_extra="Hexágonos con 16 y 32 divisiones", semilla=32483,
                          referencia_comparacion=PREVIA)
    return {
        "epoca_juez_fijo": epoca, "puntuaciones_de_16_reproducidas": reproducidas,
        "dibujos_cambiados_vs_control": dibujos_actualizados, "por_zona": tabla, "transiciones": cruces,
        "juez_total": juez, "juez_hexagonos": juez_hex, "medidas_hexagonos": medidas,
        "frente_al_control": frente_control, "frente_a_16_divisiones": frente_16,
        "propuesta_divisiones": 32 if preferir_32 else 16, "ejemplos_emparejados": ejemplos,
    }


def main():
    comprobar_mallas()
    anterior = json.loads((ANTERIOR / "medicion.json").read_text(encoding="utf8"))
    temporal.torch.set_num_threads(4)
    meta, validacion = temporal.leer_validacion()
    ajustar = partial(gradual.ajustar, ampliar_candidatos=giros.ampliar,
                      variantes=zonas.VARIANTES, calcular_coste=zonas.cubica.coste)
    datos, _, integridad = gradual.preparar(meta, validacion, ajustar, zonas.VARIANTES)
    previo = CARPETA.parent / "prueba_ampliacion_giros_hexagono" / "medicion.json"
    assert integridad == json.loads(previo.read_text(encoding="utf8"))["integridad_control"]
    assert temporal.GRUPO == anterior["particion"] and len(meta["dibujos"]) == anterior["dibujos_validacion"]
    registros, conteos = zonas.reunir_hexagonos(meta, datos)
    assert conteos == anterior["hexagonos"] and len(registros[BASE]) == anterior["trazos_mano"]
    filas, minimos, variantes, mejorados, ejemplo = medir(meta, datos, registros[BASE], anterior)
    alcanzables = {str(n): sum(f[f"llega_a_5_px_{n}"] for f in filas) for n in DIVISIONES}
    limitados = {n: len(filas) - valor for n, valor in alcanzables.items()}
    assert len(filas) == anterior["pasos_cortos_control"]
    assert limitados["16"] == anterior["limitados"]["16"] and alcanzables["16"] == anterior["alcanzables"]["16"]
    recien_alcanzables = [f for f in filas if f["llega_a_5_px_32"] and not f["llega_a_5_px_16"]]
    assert len(recien_alcanzables) == limitados["16"] - limitados["32"]
    _, clave, trazo, paso, _, _, _, antes, despues, cortos_antes, cortos_despues = ejemplo
    resumen = {
        "particion": temporal.GRUPO, "dispositivo": "cpu", "dibujos_validacion": len(meta["dibujos"]),
        "hexagonos": conteos, "trazos_mano": len(registros[BASE]), "pasos_cortos_control": len(filas),
        "minimos_por_modo": minimos, "minimo": {str(n): m["ambos_pisos"] for n, m in minimos.items()},
        "alcanzables": alcanzables, "limitados": limitados, "trazos_con_menor_minimo_vs_16": mejorados,
        "pasos_recien_alcanzables_en_la_variante_evaluada": sum(
            f["paso_malla_32_px"] >= alcance.UMBRAL for f in recien_alcanzables),
        "ejemplo": {"dibujo": clave, "trazo": trazo, "desde_punto": paso, "malla_16_px": antes,
                    "recorrido_malla_32_px": despues, "cortos_malla_16": cortos_antes,
                    "cortos_recorrido_malla_32": cortos_despues},
        "control_reproducido": "APROBADA", "enumeracion": "APROBADA", "inclusion_de_candidatos": "APROBADA",
        "reduccion_del_minimo": "APROBADA" if mejorados else "FALLIDA",
        "examen_formal": "NO EJECUTADO", "revision_externa": "NO EJECUTADA",
    }
    with (CARPETA / "por_paso.csv").open("w", encoding="utf8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    lamina(resumen, ejemplo)
    salida = (
        f"CPU, validación. {len(registros[BASE])} trazos de la mano en {conteos['mano']} hexágonos.\n"
        f"Mínimo 16 → 32 divisiones: {resumen['minimo']['16']} → {resumen['minimo']['32']}.\n"
        f"Pasos limitados: {limitados['16']} → {limitados['32']}; alcanzables: {alcanzables['16']} → {alcanzables['32']}.\n"
        f"Trazos con un mínimo menor: {mejorados}. Ejemplo: {antes:.4f} → {despues:.4f} px. "
        f"Pasos cortos del trazo: {cortos_antes} → {cortos_despues}.\n"
    )
    print(salida, end="", flush=True)
    validacion = validar(meta, datos, registros, variantes, minimos, anterior["validacion_variante"])
    resumen["validacion"] = validacion
    giros.guardar_json(CARPETA / "medicion.json", resumen)
    cierre = (
        f"Puntuaciones de 16 divisiones reproducidas: {validacion['puntuaciones_de_16_reproducidas']}.\n"
        f"Pruebas de 32 frente a 16: {validacion['frente_a_16_divisiones']['pruebas']}.\n"
        f"Malla propuesta para el examen: {validacion['propuesta_divisiones']}.\n"
        "Examen formal NO EJECUTADO. Revisión externa NO EJECUTADA.\n"
    )
    (CARPETA / "salida.txt").write_text(salida + cierre, encoding="utf8")
    print(cierre, end="")


if __name__ == "__main__":
    main()
