"""Mide el efecto de habilitar otro punto vecino por lado del giro."""

import csv
from functools import partial
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_malla_giros_hexagono_32"
spec = spec_from_file_location("malla_de_32", ANTERIOR / "medir.py")
malla = module_from_spec(spec)
spec.loader.exec_module(malla)
alcance, giros = malla.alcance, malla.giros
zonas, gradual, temporal, control = malla.zonas, malla.gradual, malla.temporal, malla.control
BASE, PREVIA, NUEVA = malla.BASE, malla.NUEVA, "dos_vecinos"
ROTULOS = {**malla.ROTULOS, PREVIA: "Un vecino por lado", NUEVA: "Dos vecinos por lado"}


def leer_json(ruta):
    return json.loads(ruta.read_text(encoding="utf8"))


def medir(meta, datos, mano, filas_32, previos):
    escalas = {d["clave"]: d["escala"] for d in meta["dibujos"]}
    por_trazo = {}
    for fila in filas_32:
        por_trazo.setdefault((fila["dibujo"], fila["trazo"]), []).append(fila)
    minimos = dict.fromkeys(alcance.MODOS, 0)
    nuevos, filas, mejorados = {}, [], []
    puntos_extra = trazos_ampliados = 0
    ejemplo = None
    with np.load(temporal.NIVEL_2 / "dibujos.npz") as archivo:
        for clave, indice, fijo, pasos, etiquetas in mano:
            if indice == 0:
                originales = temporal.anterior.dividir_dibujo(archivo[clave])
            base, mezcla = (datos[n][clave][indice] for n in (control.BASE, control.MEZCLA))
            giros_trazo = etiquetas["principal"] == giros.GIRO
            corte = temporal.fin_del_movimiento(base)
            id_trazo = clave, indice
            previas = por_trazo.get(id_trazo, ())
            limitados = {f["desde_punto"] for f in previas if not f["llega_a_5_px_32"]}
            ancla = previos[id_trazo]
            total_antes = int(gradual.separar_grupos(ancla[3][giros_trazo])[1].sum())
            medidas, minimos_trazo, habilitados, testigo, mejor = alcance.medir_trazo(
                originales[indice], base, mezcla, fijo, pasos, giros_trazo, escalas[clave],
                divisiones=32, vecinos=2, preferir_pasos=limitados,
            )
            moviles_1 = giros.puntos_moviles(giros_trazo[:corte], 1)
            moviles_2 = giros.puntos_moviles(giros_trazo[:corte], 2)
            assert np.all(moviles_2[moviles_1]) and not np.any(moviles_2[[0, -1]])
            assert habilitados == moviles_2.sum() - giros.puntos_moviles(giros_trazo[:corte], 0).sum()
            extra = int((moviles_2 & ~moviles_1).sum())
            puntos_extra += extra
            trazos_ampliados += extra > 0
            for modo, minimo in minimos_trazo.items():
                minimos[modo] += minimo
            total_despues = minimos_trazo["ambos_pisos"]
            assert total_despues <= total_antes
            elegido = ancla
            if total_despues < total_antes:
                assert mejor is not None and extra > 0
                elegido = (clave, indice, *mejor, etiquetas)
                mejorados.append({"dibujo": clave, "trazo": indice, "un_vecino": total_antes,
                                  "dos_vecinos": total_despues})
            nuevos[id_trazo] = elegido

            for previa, nueva in zip(previas, medidas, strict=True):
                i = previa["desde_punto"]
                assert i == nueva["desde_punto"] and previa["control_px"] == nueva["control_px"]
                assert all(previa[f"max_px_{modo}_32"] <= nueva[f"max_px_{modo}"] for modo in alcance.MODOS)
                if previa["llega_a_5_px_32"]:
                    assert nueva["llega_a_5_px"]
                    assert nueva["cortos_extra_si_llega"] <= previa["cortos_extra_si_llega_32"]
                filas.append({
                    **previa,
                    **{f"{k}_dos_vecinos": v for k, v in nueva.items() if k not in ("desde_punto", "control_px")},
                    "paso_dos_vecinos_px": float(elegido[3][i]),
                })
            if testigo:
                fila, _, recorrido, escala, largo, _, cortos = testigo
                i = fila["desde_punto"]
                cruce = i in limitados and fila["llega_a_5_px"]
                prioridad = (cruce, total_antes - cortos, largo - ancla[3][i])
                if ejemplo is None or prioridad > ejemplo[0]:
                    ejemplo = (prioridad, clave, indice, i, escala, ancla[2], recorrido,
                               float(ancla[3][i]), largo, total_antes, cortos)
    return filas, minimos, nuevos, mejorados, puntos_extra, trazos_ampliados, ejemplo


def validar(meta, datos, registros, previos, nuevos, anterior):
    for nombre, trazos in ((PREVIA, previos), (NUEVA, nuevos)):
        datos[nombre] = datos[BASE].copy()
        for clave in {r[0] for r in trazos.values()}:
            datos[nombre][clave] = [trazos[clave, i][2] for i in range(len(datos[BASE][clave]))]
        registros[nombre] = list(trazos.values())
    datos = {n: datos[n] for n in (control.BASE, BASE, PREVIA, NUEVA)}
    variantes = PREVIA, NUEVA
    tabla = giros.medir_zonas(registros, variantes=variantes)
    assert tabla[PREVIA] == anterior["por_zona"][PREVIA]
    cruces = giros.transiciones(registros[BASE], registros[NUEVA])
    for zona, matriz in cruces.items():
        assert matriz[2][1] == matriz[3][1] == 0
        if zona != "giros":
            assert matriz[3][2] == 0

    examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "juez_fijo_dos_vecinos")
    prob, y, ids, epoca = temporal.pasar_juez(examen, meta, datos)
    giros.verificar_juez(meta, prob, y, ids, CARPETA, variantes=variantes)
    campos = ("dibujo", "trazo_en_muestra", "figura", "origen", control.BASE, BASE, PREVIA)
    with (ANTERIOR / "por_trazo.csv").open(encoding="utf8", newline="") as a, \
         (CARPETA / "por_trazo.csv").open(encoding="utf8", newline="") as b:
        pares = list(zip(csv.DictReader(a), csv.DictReader(b), strict=True))
        assert all(all(previa[c] == actual[c] for c in campos) for previa, actual in pares)
    assert len(pares) == len(y) == anterior["puntuaciones_de_16_reproducidas"]
    assert epoca == anterior["epoca_juez_fijo"]

    juez = control.cuadricula.comparar(prob, y, ids, BASE)
    mascara = np.array([meta["dibujos"][i]["categoria"] == "hexagon" for i in ids])
    juez_hex = control.cuadricula.comparar({n: p[mascara] for n, p in prob.items()}, y[mascara], ids[mascara], BASE)
    meta_hex = {"dibujos": [d for d in meta["dibujos"] if d["categoria"] == "hexagon"]}
    medidas = temporal.medidas_independientes(examen, meta_hex, datos)
    assert medidas[PREVIA] == anterior["medidas_hexagonos"][PREVIA]
    frente_control = giros.evaluar(tabla, medidas, juez, registros, restringir=True, variantes=(NUEVA,))[NUEVA]
    relativos = [{BASE: dic[PREVIA], NUEVA: dic[NUEVA]} for dic in (tabla, medidas, juez, registros)]
    frente_previa = giros.evaluar(*relativos, restringir=True, variantes=(NUEVA,))[NUEVA]
    ejemplos = giros.hojas(meta, datos, registros, NUEVA, CARPETA, restringir=True, variantes=variantes,
                          rotulos=ROTULOS, titulo_extra="Uno y dos puntos vecinos por lado del giro", semilla=38623,
                          referencia_comparacion=PREVIA)
    return {
        "puntuaciones_reproducidas": len(pares), "epoca_juez_fijo": epoca, "por_zona": tabla,
        "transiciones_desde_control": cruces, "juez_total": juez, "juez_hexagonos": juez_hex,
        "medidas_hexagonos": medidas, "frente_al_control": frente_control, "frente_a_un_vecino": frente_previa,
        "propuesta": NUEVA if frente_control["proponer_examen"] and frente_previa["proponer_examen"] else PREVIA,
        "ejemplos_emparejados": ejemplos,
    }


def lamina(resumen, ejemplo):
    _, _, _, i, escala, previo, nuevo, antes, despues, cortos_antes, cortos_nuevos = ejemplo
    imagen = Image.new("L", (1120, 530), 255)
    tinta = ImageDraw.Draw(imagen)
    titulo, medio, texto = map(temporal.anterior.tipografia, (36, 23, 19))
    tinta.text((38, 24), "Un segundo vecino en los giros del hexágono", font=titulo, fill=24)
    tinta.text((40, 80), "Mismos dibujos de validación, con 32 divisiones y las mismas distancias mínimas",
               font=texto, fill=60)
    indicadores = ((235, "minimo", "Mínimo de pasos cortos"),
                   (308, "limitados", "Quedan por debajo de 5 px"),
                   (381, "alcanzables", "Llegan a 5 px por separado"))
    for x, rotulo in ((349, "Un vecino"), (459, "Dos vecinos")):
        tinta.text((x, 170), rotulo, anchor="mm", font=texto, fill=24)
    for y, campo, rotulo in indicadores:
        tinta.line((40, y - 33, 512, y - 33), fill=210)
        tinta.text((40, y), rotulo, anchor="lm", font=texto, fill=32)
        for x, n in zip((349, 459), ("1", "2"), strict=True):
            tinta.text((x, y), str(resumen[campo][n]), anchor="mm", font=medio, fill=24)

    borde = slice(max(0, i - 3), i + 5)
    juntos = np.concatenate([previo[borde, :2], nuevo[borde, :2]]) * escala
    centro = (juntos.min(axis=0) + juntos.max(axis=0)) / 2
    zoom = min(13, np.min([217, 174] / np.maximum(np.ptp(juntos, axis=0), 1)))
    for x, rotulo, trazo, largo in ((540, "Recorrido previo", previo, antes),
                                    (816, "Posible con dos vecinos", nuevo, despues)):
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
    imagen.save(CARPETA / "vecinos.png")


def main():
    malla.comprobar_mallas()
    giro_simple = np.arange(10) == 5
    np.testing.assert_array_equal(np.flatnonzero(giros.puntos_moviles(giro_simple, 1)), [4, 5, 6, 7])
    np.testing.assert_array_equal(np.flatnonzero(giros.puntos_moviles(giro_simple, 2)), [3, 4, 5, 6, 7, 8])
    anterior = leer_json(ANTERIOR / "medicion.json")
    temporal.torch.set_num_threads(4)
    meta, validacion = temporal.leer_validacion()
    ajustar = partial(gradual.ajustar, ampliar_candidatos=giros.ampliar,
                      variantes=zonas.VARIANTES, calcular_coste=zonas.cubica.coste)
    datos, _, integridad = gradual.preparar(meta, validacion, ajustar, zonas.VARIANTES)
    control_guardado = CARPETA.parent / "prueba_ampliacion_giros_hexagono" / "medicion.json"
    assert integridad == leer_json(control_guardado)["integridad_control"]
    registros, conteos = zonas.reunir_hexagonos(meta, datos)
    mano = registros[BASE]
    assert (temporal.GRUPO, len(meta["dibujos"]), conteos, len(mano)) == (
        anterior["particion"], anterior["dibujos_validacion"], anterior["hexagonos"], anterior["trazos_mano"])
    filas_32, minimos_32, variantes, mejorados_32, _ = malla.medir(
        meta, datos, mano, leer_json(malla.ANTERIOR / "medicion.json"))
    assert minimos_32[32] == anterior["minimos_por_modo"]["32"]
    assert mejorados_32 == anterior["trazos_con_menor_minimo_vs_16"]
    previos = variantes[PREVIA]
    with (ANTERIOR / "por_paso.csv").open(encoding="utf8", newline="") as archivo:
        for guardada, actual in zip(csv.DictReader(archivo), filas_32, strict=True):
            assert all(("" if actual[k] is None else str(actual[k])) == v for k, v in guardada.items())

    filas, minimos, nuevos, mejorados, puntos, trazos, ejemplo = medir(meta, datos, mano, filas_32, previos)
    assert len(filas) == anterior["pasos_cortos_control"]
    assert all(minimos[modo] <= minimos_32[32][modo] for modo in alcance.MODOS)
    assert minimos_32[32]["ambos_pisos"] - minimos["ambos_pisos"] == sum(
        f["un_vecino"] - f["dos_vecinos"] for f in mejorados)
    alcanzables = {"1": sum(f["llega_a_5_px_32"] for f in filas),
                   "2": sum(f["llega_a_5_px_dos_vecinos"] for f in filas)}
    limitados = {n: len(filas) - valor for n, valor in alcanzables.items()}
    assert limitados["1"] == anterior["limitados"]["32"]
    recien_alcanzables = [f for f in filas if not f["llega_a_5_px_32"] and f["llega_a_5_px_dos_vecinos"]]
    assert len(recien_alcanzables) == limitados["1"] - limitados["2"]
    _, clave, trazo, i, _, _, _, antes, despues, cortos_antes, cortos_despues = ejemplo
    resumen = {
        "particion": temporal.GRUPO, "dispositivo": "cpu", "dibujos_validacion": len(meta["dibujos"]),
        "hexagonos": conteos, "trazos_mano": len(mano), "pasos_cortos_control": len(filas),
        "minimos_por_modo": {"1": minimos_32[32], "2": minimos},
        "minimo": {"1": minimos_32[32]["ambos_pisos"], "2": minimos["ambos_pisos"]},
        "alcanzables": alcanzables, "limitados": limitados, "puntos_habilitados_adicionales": puntos,
        "trazos_con_puntos_adicionales": trazos, "trazos_con_menor_minimo": mejorados,
        "pasos_recien_alcanzables_en_la_variante_evaluada": sum(
            f["paso_dos_vecinos_px"] >= alcance.UMBRAL for f in recien_alcanzables),
        "ejemplo": {"dibujo": clave, "trazo": trazo, "desde_punto": i, "un_vecino_px": antes,
                    "recorrido_con_dos_vecinos_px": despues, "cortos_un_vecino": cortos_antes,
                    "cortos_recorrido_dos_vecinos": cortos_despues},
        "control_reproducido": "APROBADA", "enumeracion": "APROBADA", "inclusion_de_puntos": "APROBADA",
        "reduccion_del_minimo": "APROBADA" if mejorados else "FALLIDA",
        "examen_formal": "NO EJECUTADO", "revision_externa": "NO EJECUTADA",
    }
    with (CARPETA / "por_paso.csv").open("w", encoding="utf8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    lamina(resumen, ejemplo)
    salida = (
        f"CPU, validación. Puntos habilitados adicionales: {puntos} en {trazos} trazos.\n"
        f"Mínimo con uno y dos vecinos: {resumen['minimo']['1']} → {resumen['minimo']['2']}.\n"
        f"Pasos limitados: {limitados['1']} → {limitados['2']}.\n"
        f"Trazos con menor mínimo: {len(mejorados)}. Ejemplo: {antes:.4f} → {despues:.4f} px. "
        f"Pasos cortos de ese trazo: {cortos_antes} → {cortos_despues}.\n"
    )
    print(salida, end="", flush=True)
    if mejorados:
        evaluacion = validar(meta, datos, registros, previos, nuevos, anterior["validacion"])
        assert evaluacion["por_zona"][NUEVA]["zonas"]["giros"]["cortos"] == minimos["ambos_pisos"]
        resumen["validacion"] = evaluacion
        salida += (f"Puntuaciones de un vecino reproducidas: {evaluacion['puntuaciones_reproducidas']}.\n"
                   f"Pruebas frente a un vecino: {evaluacion['frente_a_un_vecino']['pruebas']}.\n"
                   f"Variante propuesta para el examen: {ROTULOS[evaluacion['propuesta']]}.\n")
    else:
        resumen["validacion"] = "NO EJECUTADA"
        salida += "Forma, frenado y juez fijo de la variante NO EJECUTADOS. Se mantiene el recorrido previo.\n"
    salida += "Examen formal NO EJECUTADO. Revisión externa NO EJECUTADA.\n"
    giros.guardar_json(CARPETA / "medicion.json", resumen)
    (CARPETA / "salida.txt").write_text(salida, encoding="utf8")
    print(salida, end="")


if __name__ == "__main__":
    main()
