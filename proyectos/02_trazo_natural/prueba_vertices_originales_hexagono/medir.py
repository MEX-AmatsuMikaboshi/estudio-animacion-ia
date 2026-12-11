"""Añade a la malla los puntos registrados del trazo dentro de la ventana de recorrido."""

import csv
from functools import partial
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_malla_giros_hexagono_dos_vecinos"
spec = spec_from_file_location("dos_vecinos", ANTERIOR / "medir.py")
vecinos = module_from_spec(spec)
spec.loader.exec_module(vecinos)
malla, alcance, giros = vecinos.malla, vecinos.alcance, vecinos.giros
zonas, gradual, temporal, control = vecinos.zonas, vecinos.gradual, vecinos.temporal, vecinos.control
BASE, PREVIA, NUEVA = vecinos.BASE, vecinos.NUEVA, "vertices_originales"
ROTULOS = {**vecinos.ROTULOS, NUEVA: "Con puntos originales"}


def incorporar_vertices(original, mezcla, escala, tiempos, xy, distancia, permitida, moviles):
    tiempos_originales = original[:, 2]
    assert np.all(np.diff(tiempos_originales) > 0)
    recorrido = np.r_[0, np.cumsum(np.linalg.norm(np.diff(original[:, :2], axis=0), axis=1) * escala)]
    centros = np.interp(mezcla[:, 2], tiempos_originales, recorrido)
    candidatos = []
    for i, centro in enumerate(centros):
        distancias = np.linalg.norm(original[:, :2] - mezcla[i, :2], axis=1) * escala
        admisibles = (moviles[i] & (abs(recorrido - centro) <= gradual.TOPE)
                      & (tiempos_originales >= mezcla[0, 2]) & (tiempos_originales <= mezcla[-1, 2])
                      & (distancias <= gradual.TOPE) & ~np.isin(tiempos_originales, tiempos[i]))
        candidatos.append((original[admisibles], distancias[admisibles]))
    conteos = np.array([len(puntos) for puntos, _ in candidatos], dtype=int)
    extra = int(conteos.max())
    if extra == 0:
        return tiempos, xy, distancia, permitida, conteos

    padding = ((0, 0), (0, extra))
    n = tiempos.shape[1]
    assert len(centros) * (n + extra) ** 2 <= 8_000_000, "El cálculo denso excede el tamaño de esta prueba."
    tiempos = np.pad(tiempos, padding)
    xy = np.pad(xy, (*padding, (0, 0)))
    distancia = np.pad(distancia, padding)
    permitida = np.pad(permitida, padding)
    for i, (puntos, distancias) in enumerate(candidatos):
        columnas = slice(n, n + conteos[i])
        tiempos[i, columnas] = puntos[:, 2]
        xy[i, columnas] = puntos[:, :2]
        distancia[i, columnas] = distancias
        permitida[i, columnas] = True
    assert not np.any(permitida[~moviles, n:])
    return tiempos, xy, distancia, permitida, conteos


def comprobar_ventana():
    original = np.array([[0, 0, 0], [2, 0, 2], [3, 0, 3], [5, 0, 5], [7, 0, 7],
                         [10, 0, 10], [5, 0, 15], [15, 0, 25]], dtype=float)
    mezcla = original[[0, 3, -1]]
    tiempos = mezcla[:, 2:3].copy()
    xy = mezcla[:, None, :2].copy()
    dist = np.zeros_like(tiempos)
    permitida = np.ones_like(tiempos, dtype=bool)
    ampliados, posiciones, _, validos, conteos = incorporar_vertices(
        original, mezcla, 1, tiempos, xy, dist, permitida, np.array([False, True, False]))
    np.testing.assert_array_equal(conteos, [0, 5, 0])
    np.testing.assert_array_equal(ampliados[:, :1], tiempos)
    np.testing.assert_array_equal(posiciones[:, :1], xy)
    np.testing.assert_array_equal(ampliados[1, validos[1]], [5, 0, 2, 3, 7, 10])


def medir_trazo(original, base, mezcla, fijo, pasos, en_giro, escala):
    corte = temporal.fin_del_movimiento(base)
    tiempos, xy, distancia, permitida, moviles, _ = giros.candidatos_giros(
        original, base, mezcla, fijo, escala, en_giro[:corte], 2, divisiones=32)
    tiempos, xy, distancia, permitida, conteos = incorporar_vertices(
        original, mezcla[:corte + 1], escala, tiempos, xy, distancia, permitida, moviles)
    pasos_px, aristas = map(np.stack, zip(*(giros.aristas_movimiento(tiempos, xy, escala, i)
                                          for i in range(1, corte + 1)), strict=True))
    aristas &= permitida[:-1, :, None] & permitida[1:, None, :]
    cortos = gradual.separar_grupos(pasos_px)[1] & en_giro[:corte, None, None]
    pisos = giros.pisos_del_control(pasos[:corte], en_giro[:corte])
    validas = aristas & (pasos_px >= pisos[:, None, None])
    minimo, maximos, al_alargar, prefijos, sufijos = alcance.alcance(pasos_px, validas, cortos, permitida)
    assert np.all(maximos >= pasos[:corte])
    mejor = None
    costo = int(gradual.separar_grupos(pasos[en_giro])[1].sum())
    if minimo < costo:
        coste_posicion = np.sum((xy - fijo[:corte + 1, None, :2]) ** 2, axis=2) * escala ** 2
        opciones = alcance.recuperar_minimo(validas, cortos, minimo, prefijos, sufijos, coste_posicion)
        indices = np.arange(corte + 1), opciones
        trazo = fijo.copy()
        trazo[:corte + 1, :2] = xy[indices]
        nuevos = gradual.distancias(trazo, escala)
        assert np.array_equal(trazo[:, 2], fijo[:, 2]) and np.array_equal(trazo[corte:], fijo[corte:])
        assert np.array_equal(trazo[:corte + 1][~moviles], fijo[:corte + 1][~moviles])
        assert np.all(np.diff(tiempos[indices]) > 0) and np.all(distancia[indices] <= gradual.TOPE)
        assert np.all(nuevos[:corte] >= pisos) and np.array_equal(nuevos == 0, pasos == 0)
        assert int(gradual.separar_grupos(nuevos[en_giro])[1].sum()) == minimo
        mejor = trazo, nuevos
    return minimo, maximos, al_alargar, conteos, mejor


def medir(meta, datos, registros, filas_previas, previos):
    escalas = {d["clave"]: d["escala"] for d in meta["dibujos"]}
    por_trazo = {}
    for fila in filas_previas:
        por_trazo.setdefault((fila["dibujo"], fila["trazo"]), []).append(fila)
    filas, nuevos, mejorados = [], {}, []
    minimo_total = candidatos = posiciones = trazos_con_candidatos = 0
    ejemplo = None
    with np.load(temporal.NIVEL_2 / "dibujos.npz") as archivo:
        for clave, indice, fijo, pasos, etiquetas in registros:
            if indice == 0:
                originales = temporal.anterior.dividir_dibujo(archivo[clave])
            base, mezcla = (datos[n][clave][indice] for n in (control.BASE, control.MEZCLA))
            escala = escalas[clave]
            en_giro = etiquetas["principal"] == giros.GIRO
            id_trazo = clave, indice
            previo = previos[id_trazo]
            costo_control = int(gradual.separar_grupos(pasos[en_giro])[1].sum())
            antes = int(gradual.separar_grupos(previo[3][en_giro])[1].sum())
            minimo, maximos, al_alargar, conteos, mejor = medir_trazo(
                originales[indice], base, mezcla, fijo, pasos, en_giro, escala)
            minimo_total += minimo
            candidatos += int(conteos.sum())
            posiciones += int(np.count_nonzero(conteos))
            trazos_con_candidatos += bool(conteos.any())
            assert minimo <= antes
            elegido = previo
            if minimo < antes:
                assert mejor is not None and conteos.any()
                elegido = (clave, indice, *mejor, etiquetas)
                mejorados.append({"dibujo": clave, "trazo": indice, "dos_vecinos": antes, "con_vertices": minimo})
            nuevos[id_trazo] = elegido
            for fila in por_trazo.get(id_trazo, ()):
                i = fila["desde_punto"]
                limite_previo = fila["max_px_ambos_pisos_dos_vecinos"]
                llega = bool(maximos[i] >= alcance.UMBRAL)
                costo_extra = int(al_alargar[i]) - costo_control if llega else None
                assert maximos[i] >= limite_previo and llega == np.isfinite(al_alargar[i])
                if fila["llega_a_5_px_dos_vecinos"]:
                    assert llega and costo_extra <= fila["cortos_extra_si_llega_dos_vecinos"]
                filas.append({**fila, "max_px_ambos_pisos_con_vertices": float(maximos[i]),
                              "llega_a_5_px_con_vertices": llega, "cortos_extra_si_llega_con_vertices": costo_extra,
                              "paso_con_vertices_px": float(elegido[3][i])})
                prioridad = (minimo < antes, previo[3][i] < alcance.UMBRAL <= elegido[3][i],
                             elegido[3][i] - previo[3][i], maximos[i] - limite_previo)
                if ejemplo is None or prioridad > ejemplo[0]:
                    ejemplo = (prioridad, id_trazo, i, escala, previo[2], elegido[2],
                               float(previo[3][i]), float(elegido[3][i]), antes, minimo)
    return filas, nuevos, {
        "minimo_con_vertices": minimo_total, "candidatos_adicionales": candidatos,
        "puntos_de_muestreo_con_candidatos": posiciones, "trazos_con_candidatos": trazos_con_candidatos,
        "trazos_con_menor_minimo": mejorados,
    }, ejemplo


def validar(meta, datos, registros, previos, nuevos, anterior):
    variantes = (PREVIA, NUEVA)
    for nombre, trazos in zip(variantes, (previos, nuevos), strict=True):
        datos[nombre] = datos[BASE].copy()
        for clave in {r[0] for r in trazos.values()}:
            datos[nombre][clave] = [trazos[clave, i][2] for i in range(len(datos[BASE][clave]))]
        registros[nombre] = list(trazos.values())
    datos = {n: datos[n] for n in (control.BASE, BASE, *variantes)}
    tabla = giros.medir_zonas(registros, variantes=variantes)
    assert tabla[PREVIA] == anterior["por_zona"][PREVIA]
    examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "juez_fijo_con_vertices")
    prob, y, ids, epoca = temporal.pasar_juez(examen, meta, datos)
    giros.verificar_juez(meta, prob, y, ids, CARPETA, variantes=variantes)
    with (ANTERIOR / "por_trazo.csv").open(encoding="utf8", newline="") as a, \
         (CARPETA / "por_trazo.csv").open(encoding="utf8", newline="") as b:
        for previa, nueva in zip(csv.DictReader(a), csv.DictReader(b), strict=True):
            assert all(previa[c] == nueva[c] for c in ("dibujo", "trazo_en_muestra", "figura", "origen",
                                                     control.BASE, BASE, PREVIA))
    assert len(y) == anterior["puntuaciones_reproducidas"] and epoca == anterior["epoca_juez_fijo"]
    juez = control.cuadricula.comparar(prob, y, ids, BASE)
    meta_hex = {"dibujos": [d for d in meta["dibujos"] if d["categoria"] == "hexagon"]}
    medidas = temporal.medidas_independientes(examen, meta_hex, datos)
    assert medidas[PREVIA] == anterior["medidas_hexagonos"][PREVIA]
    comparaciones = {}
    for nombre in (BASE, PREVIA):
        relativo = [{BASE: dic[nombre], NUEVA: dic[NUEVA]} for dic in (tabla, medidas, juez, registros)]
        comparaciones[nombre] = giros.evaluar(*relativo, restringir=True, variantes=(NUEVA,))[NUEVA]
    ejemplos = giros.hojas(meta, datos, registros, NUEVA, CARPETA, restringir=True, variantes=variantes,
                          rotulos=ROTULOS, titulo_extra="Puntos originales en los giros", semilla=54833,
                          referencia_comparacion=PREVIA)
    return {"puntuaciones_reproducidas": len(y), "epoca_juez_fijo": epoca, "por_zona": tabla,
            "juez_total": juez, "medidas_hexagonos": medidas, "comparaciones": comparaciones,
            "propuesta": NUEVA if all(c["proponer_examen"] for c in comparaciones.values()) else PREVIA,
            "ejemplos_emparejados": ejemplos}


def lamina(resumen, ejemplo):
    _, _, i, escala, previo, nuevo, antes, despues, cortos_antes, cortos_nuevos = ejemplo
    imagen = Image.new("L", (1120, 510), 255)
    tinta = ImageDraw.Draw(imagen)
    titulo, medio, texto = map(temporal.anterior.tipografia, (36, 23, 19))
    tinta.text((36, 24), "Puntos del trazo original en los giros del hexágono", font=titulo, fill=24)
    tinta.text((39, 80), "Misma malla de 32 divisiones, con una ventana de 5 px sobre el recorrido", font=texto, fill=60)
    for x, rotulo in ((349, "Dos vecinos"), (470, "Con originales")):
        tinta.text((x, 174), rotulo, anchor="mm", font=texto, fill=24)
    for y, rotulo, anterior, actual in (
        (235, "Mínimo de pasos cortos", resumen["minimo_anterior"], resumen["minimo_con_vertices"]),
        (306, "Quedan por debajo de 5 px", resumen["limitados_antes"], resumen["limitados_despues"]),
    ):
        tinta.line((39, y - 32, 539, y - 32), fill=210)
        tinta.text((39, y), rotulo, anchor="lm", font=texto, fill=32)
        for x, valor in ((349, anterior), (470, actual)):
            tinta.text((x, y), str(valor), anchor="mm", font=medio, fill=24)
    tinta.text((39, 375), f"{resumen['candidatos_adicionales']} candidatos adicionales sobre el trazo original",
               font=texto, fill=55)

    borde = slice(max(0, i - 3), i + 5)
    juntos = np.concatenate([previo[borde, :2], nuevo[borde, :2]]) * escala
    centro = (juntos.min(axis=0) + juntos.max(axis=0)) / 2
    zoom = min(13, np.min([217, 174] / np.maximum(np.ptp(juntos, axis=0), 1)))
    for x, rotulo, trazo, largo in ((550, "Recorrido previo", previo, antes),
                                    (829, "Recorrido evaluado", nuevo, despues)):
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
    tinta.text((819, 472), f"Pasos cortos en este trazo   {cortos_antes} → {cortos_nuevos}",
               anchor="mt", font=texto, fill=55)
    imagen.save(CARPETA / "vertices.png")


def main():
    alcance.comprobar_por_enumeracion()
    comprobar_ventana()
    anterior = vecinos.leer_json(ANTERIOR / "medicion.json")
    temporal.torch.set_num_threads(4)
    meta, validacion = temporal.leer_validacion()
    ajustar = partial(gradual.ajustar, ampliar_candidatos=giros.ampliar,
                      variantes=zonas.VARIANTES, calcular_coste=zonas.cubica.coste)
    datos, _, integridad = gradual.preparar(meta, validacion, ajustar, zonas.VARIANTES)
    previo_control = CARPETA.parent / "prueba_ampliacion_giros_hexagono" / "medicion.json"
    assert integridad == vecinos.leer_json(previo_control)["integridad_control"]
    registros, conteos = zonas.reunir_hexagonos(meta, datos)
    mano = registros[BASE]
    assert (temporal.GRUPO, len(meta["dibujos"]), conteos, len(mano)) == (
        anterior["particion"], anterior["dibujos_validacion"], anterior["hexagonos"], anterior["trazos_mano"])
    filas_32, _, variantes, _, _ = malla.medir(meta, datos, mano, vecinos.leer_json(malla.ANTERIOR / "medicion.json"))
    filas_previas, minimos, previos, *_ = vecinos.medir(meta, datos, mano, filas_32, variantes[malla.NUEVA])
    assert minimos == anterior["minimos_por_modo"]["2"]
    with (ANTERIOR / "por_paso.csv").open(encoding="utf8", newline="") as archivo:
        for guardada, actual in zip(csv.DictReader(archivo), filas_previas, strict=True):
            assert all(("" if actual[k] is None else str(actual[k])) == v for k, v in guardada.items())
    print(f"CPU, validación. Se reprodujeron {len(filas_previas)} registros del control previo.", flush=True)

    filas, nuevos, resumen, ejemplo = medir(meta, datos, mano, filas_previas, previos)
    limitados_antes = sum(not f["llega_a_5_px_dos_vecinos"] for f in filas)
    limitados_despues = sum(not f["llega_a_5_px_con_vertices"] for f in filas)
    recien_alcanzables = [f for f in filas if not f["llega_a_5_px_dos_vecinos"] and f["llega_a_5_px_con_vertices"]]
    assert limitados_antes == anterior["limitados"]["2"] and limitados_despues <= limitados_antes
    assert len(recien_alcanzables) == limitados_antes - limitados_despues
    _, (clave, indice), paso, _, _, _, antes, despues, cortos_antes, cortos_nuevos = ejemplo
    resumen.update({
        "particion": temporal.GRUPO, "dispositivo": "cpu", "dibujos_validacion": len(meta["dibujos"]),
        "hexagonos": conteos, "trazos_mano": len(mano), "registros_reproducidos": len(filas),
        "minimo_anterior": minimos["ambos_pisos"], "limitados_antes": limitados_antes,
        "limitados_despues": limitados_despues,
        "pasos_recien_alcanzables_en_recorrido_evaluado": sum(
            f["paso_con_vertices_px"] >= alcance.UMBRAL for f in recien_alcanzables),
        "ejemplo": {"dibujo": clave, "trazo": indice, "desde_punto": paso, "antes_px": antes,
                    "despues_px": despues, "cortos_antes": cortos_antes, "cortos_despues": cortos_nuevos},
        "ventana_y_enumeracion": "APROBADA", "reproduccion_del_control": "APROBADA",
        "reduccion_del_minimo": "APROBADA" if resumen["trazos_con_menor_minimo"] else "FALLIDA",
        "examen_formal": "NO EJECUTADO", "revision_externa": "NO EJECUTADA",
    })
    assert resumen["minimo_anterior"] - resumen["minimo_con_vertices"] == sum(
        f["dos_vecinos"] - f["con_vertices"] for f in resumen["trazos_con_menor_minimo"])
    with (CARPETA / "por_paso.csv").open("w", encoding="utf8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    lamina(resumen, ejemplo)
    salida = (
        f"CPU, validación. Se reprodujeron {len(filas)} registros del control previo.\n"
        f"Candidatos adicionales: {resumen['candidatos_adicionales']} en "
        f"{resumen['puntos_de_muestreo_con_candidatos']} puntos de muestreo y {resumen['trazos_con_candidatos']} trazos.\n"
        f"Mínimo: {resumen['minimo_anterior']} → {resumen['minimo_con_vertices']}. "
        f"Pasos limitados: {limitados_antes} → {limitados_despues}.\n"
        f"Trazos que mejoran: {len(resumen['trazos_con_menor_minimo'])}. "
        f"Ejemplo: {antes:.4f} → {despues:.4f} px. Pasos cortos en el ejemplo: {cortos_antes} → {cortos_nuevos}.\n"
    )
    print(f"Mínimo calculado: {resumen['minimo_con_vertices']}. Se prepara el cierre.", flush=True)
    if resumen["trazos_con_menor_minimo"]:
        evaluacion = validar(meta, datos, registros, previos, nuevos, anterior["validacion"])
        assert evaluacion["por_zona"][NUEVA]["zonas"]["giros"]["cortos"] == resumen["minimo_con_vertices"]
        resumen["validacion"] = evaluacion
        salida += f"Variante propuesta: {ROTULOS[evaluacion['propuesta']]}.\n"
    else:
        resumen["validacion"] = "NO EJECUTADA"
        salida += "Forma, frenado y juez de la variante NO EJECUTADOS. Se conserva la variante de dos vecinos.\n"
    salida += "Examen formal NO EJECUTADO. Revisión externa NO EJECUTADA.\n"
    giros.guardar_json(CARPETA / "medicion.json", resumen)
    (CARPETA / "salida.txt").write_text(salida, encoding="utf8")
    print(salida, end="", flush=True)


if __name__ == "__main__":
    main()
