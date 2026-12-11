"""Mide en validación la retirada de un punto interior por trazo de hexágono."""

import csv
import os
from functools import partial
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
from PIL import Image, ImageDraw

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_malla_giros_hexagono_dos_vecinos"
spec = spec_from_file_location("dos_vecinos", ANTERIOR / "medir.py")
vecinos = module_from_spec(spec)
spec.loader.exec_module(vecinos)
malla, giros = vecinos.malla, vecinos.giros
zonas, gradual, temporal, control = vecinos.zonas, vecinos.gradual, vecinos.temporal, vecinos.control
BASE, PREVIA, NUEVA = vecinos.BASE, vecinos.NUEVA, "retirar_punto"


def retirar_punto(registro, escala, *, desvio_max_px=float("inf")):
    clave, indice, trazo, pasos, etiquetas = registro
    giro = etiquetas["principal"] == giros.GIRO
    _, cortos = gradual.separar_grupos(pasos)
    unidos = (trazo[2:, :2] - trazo[:-2, :2]) * escala
    largos = np.linalg.norm(unidos, axis=1)
    candidatos = np.flatnonzero(giro[:-1] & giro[1:] & (pasos[:-1] > 0) & (pasos[1:] > 0)
                               & (cortos[:-1] | cortos[1:]) & (largos >= 5))
    if not candidatos.size:
        return registro, None

    cuerdas = unidos[candidatos]
    hacia_punto = (trazo[candidatos + 1, :2] - trazo[candidatos, :2]) * escala
    fraccion = np.clip((hacia_punto * cuerdas).sum(axis=1) / largos[candidatos] ** 2, 0, 1)
    desvios = np.linalg.norm(hacia_punto - cuerdas * fraccion[:, None], axis=1)
    admisibles = desvios <= desvio_max_px
    candidatos, desvios = candidatos[admisibles], desvios[admisibles]
    if not candidatos.size:
        return registro, None
    mejoras = cortos[candidatos].astype(int) + cortos[candidatos + 1]
    mejor = np.lexsort((candidatos, desvios, -mejoras))[0]
    i = int(candidatos[mejor])
    nuevo = np.delete(trazo, i + 1, axis=0)
    nuevos_pasos = gradual.distancias(nuevo, escala)
    nuevas_etiquetas = np.delete(etiquetas["principal"], i + 1)

    np.testing.assert_array_equal(nuevo[[0, -1]], trazo[[0, -1]])
    np.testing.assert_array_equal(nuevos_pasos[:i], pasos[:i])
    np.testing.assert_array_equal(nuevos_pasos[i + 1:], pasos[i + 2:])
    np.testing.assert_array_equal(nuevo[:-1][nuevos_pasos == 0], trazo[:-1][pasos == 0])
    np.testing.assert_array_equal(nuevo[1:][nuevos_pasos == 0], trazo[1:][pasos == 0])
    assert nuevos_pasos[i] >= 5 and np.all(np.diff(nuevo[:, 2]) > 0)
    assert cortos.sum() - gradual.separar_grupos(nuevos_pasos)[1].sum() == mejoras[mejor]

    detalle = {"dibujo": clave, "trazo": indice, "punto_retirado": i + 1,
               "candidatos": int(candidatos.size), "pasos_cortos_retirados": int(mejoras[mejor]),
               "entrada_px": float(pasos[i]), "salida_px": float(pasos[i + 1]),
               "unido_px": float(nuevos_pasos[i]), "desvio_px": float(desvios[mejor]),
               "tiempo_entrada_ms": float(trazo[i + 1, 2] - trazo[i, 2]),
               "tiempo_salida_ms": float(trazo[i + 2, 2] - trazo[i + 1, 2]),
               "punto_entre_dos_cortos": bool(mejoras[mejor] == 2)}
    return (clave, indice, nuevo, nuevos_pasos, {"principal": nuevas_etiquetas}), detalle


def comprobar_retirada():
    trazo = np.array([[0, 0, 0], [3, 1, 8], [6, 0, 20], [6, 0, 31]], dtype=float)
    pasos = gradual.distancias(trazo, 1)
    giro, lado, pausa = [zonas.ZONAS.index(n) for n in ("giros", "lados", "pausas")]
    zonas_prueba = np.array([giro, giro, pausa])
    nuevo, detalle = retirar_punto(("ejemplo", 0, trazo, pasos, {"principal": zonas_prueba}), 1)
    assert detalle["punto_retirado"] == 1 and detalle["pasos_cortos_retirados"] == 2
    assert detalle["unido_px"] == 6 and detalle["desvio_px"] == 1
    np.testing.assert_array_equal(nuevo[2], trazo[[0, 2, 3]])
    np.testing.assert_array_equal(nuevo[4]["principal"], [giro, pausa])
    for categorias, escala in (([giro, lado, pausa], 1), (zonas_prueba, .8)):
        registro = ("ejemplo", 0, trazo, pasos * escala, {"principal": np.array(categorias)})
        sin_cambio, detalle = retirar_punto(registro, escala)
        assert sin_cambio is registro and detalle is None


def cargar_control():
    anterior = vecinos.leer_json(ANTERIOR / "medicion.json")
    temporal.torch.set_num_threads(4)
    meta, validacion = temporal.leer_validacion()
    ajustar = partial(gradual.ajustar, ampliar_candidatos=giros.ampliar,
                      variantes=zonas.VARIANTES, calcular_coste=zonas.cubica.coste)
    datos, _, integridad = gradual.preparar(meta, validacion, ajustar, zonas.VARIANTES)
    control_guardado = CARPETA.parent / "prueba_ampliacion_giros_hexagono" / "medicion.json"
    assert integridad == vecinos.leer_json(control_guardado)["integridad_control"]
    registros, conteos = zonas.reunir_hexagonos(meta, datos)
    mano = registros[BASE]
    assert (temporal.GRUPO, len(meta["dibujos"]), conteos, len(mano)) == (
        anterior["particion"], anterior["dibujos_validacion"], anterior["hexagonos"], anterior["trazos_mano"])
    filas_32, _, variantes, _, _ = malla.medir(meta, datos, mano, vecinos.leer_json(malla.ANTERIOR / "medicion.json"))
    filas, minimos, previos, *_ = vecinos.medir(meta, datos, mano, filas_32, variantes[malla.NUEVA])
    assert minimos == anterior["minimos_por_modo"]["2"]
    with (ANTERIOR / "por_paso.csv").open(encoding="utf8", newline="") as archivo:
        for guardada, actual in zip(csv.DictReader(archivo), filas, strict=True):
            assert all(("" if actual[k] is None else str(actual[k])) == v for k, v in guardada.items())
    print(f"CPU, validación. {len(filas)} registros del control reproducidos.", flush=True)
    return meta, datos, registros, previos, anterior


def intervalo_pareado(antes, despues):
    por_dibujo = {}
    for viejo, nuevo in zip(antes, despues, strict=True):
        assert viejo[:2] == nuevo[:2]
        cuenta = por_dibujo.setdefault(viejo[0], np.zeros((2, 2), dtype=int))
        for fila, registro in zip(cuenta, (viejo, nuevo), strict=True):
            pasos = registro[3][registro[4]["principal"] == giros.GIRO]
            fila += [int(gradual.separar_grupos(pasos)[1].sum()), len(pasos)]
    por_dibujo = np.array(list(por_dibujo.values()))
    muestra = np.random.default_rng(62119).integers(len(por_dibujo), size=(10000, len(por_dibujo)))
    sumas = por_dibujo[muestra].sum(axis=1)
    assert np.all(sumas[:, :, 1] > 0)
    tasas = 100 * sumas[:, :, 0] / sumas[:, :, 1]
    return np.quantile(tasas[:, 1] - tasas[:, 0], [.025, .975]).tolist()


def comparar(tabla, medidas, juez, registros, referencia):
    antes, despues = tabla[referencia], tabla[NUEVA]
    exceso_antes, exceso_despues = (r["exceso_por_zona"] for r in (antes, despues))
    intervalo = intervalo_pareado(registros[referencia], registros[NUEVA])
    medida_antes, medida_despues = medidas[referencia], medidas[NUEVA]
    ks = "distancia_ks_a_personas_de_validacion"
    pruebas = {
        "menos_pasos_cortos_en_giros": intervalo[1] < 0,
        "menos_exceso_en_hexagono": sum(exceso_despues.values()) < sum(exceso_antes.values()),
        "sin_mas_subpixel": (despues["total"]["subpixel"] <= antes["total"]["subpixel"]
                             and despues["zonas"]["giros"]["subpixel"] <= antes["zonas"]["giros"]["subpixel"]),
        "sin_mas_exceso_fuera_de_giros": all(
            max(0, exceso_despues[z]) <= max(0, exceso_antes[z]) for z in zonas.ZONAS if z != "giros"),
        "frenado": medida_despues[ks][gradual.FRENADO] <= medida_antes[ks][gradual.FRENADO],
        "forma": medida_despues["forma_error_medio_pct"] <= medida_antes["forma_error_medio_pct"] + .005,
        "juez_fijo": juez[NUEVA]["exactitud_balanceada_pct"] <= min(60, juez[referencia]["exactitud_balanceada_pct"] + 1),
        "giros_mas_cerca_de_personas": abs(exceso_despues["giros"]) < abs(exceso_antes["giros"]),
    }
    return {"cambio_en_giros_intervalo_95_pp": intervalo, "pruebas": pruebas,
            "proponer_examen": all(pruebas.values())}


def puntuar_retirada(examen, meta, fuentes):
    controles = {n: fuentes[n] for n in (control.BASE, BASE, PREVIA)}
    prob, y, ids, epoca = temporal.pasar_juez(examen, meta, controles)
    antes, _, _ = examen.muestras(meta, fuentes[PREVIA], temporal.GRUPO)
    despues, y_nueva, ids_nuevos = examen.muestras(meta, fuentes[NUEVA], temporal.GRUPO)
    np.testing.assert_array_equal(y_nueva, y)
    np.testing.assert_array_equal(ids_nuevos, ids)
    intactos = np.array([np.array_equal(a, b) for a, b in zip(antes, despues, strict=True)])
    assert np.all(intactos[y == 1])

    cpu = temporal.torch.device("cpu")
    ck = temporal.torch.load(temporal.JUEZ, map_location=cpu, weights_only=True)
    assert ck["epoca"] == epoca
    red = examen.juez.crear_red()
    red.load_state_dict(ck["red"])
    a = prob[PREVIA][intactos]
    redistribuido = examen.juez.predecir(red, despues, cpu, tam=64)[intactos]

    # Las convoluciones ven el relleno del lote antes de que la GRU lo excluya.
    # Se fija la agrupación y el ancho anteriores a la retirada para comparar el mismo contexto.
    torch = temporal.torch
    rng = np.random.default_rng(0)
    orden = np.argsort([len(f) for f in antes])
    puntajes = np.empty_like(prob[PREVIA])
    red.eval()
    with torch.no_grad():
        for inicio in range(0, len(orden), 64):
            indices = orden[inicio:inicio + 64]
            x, lon = examen.juez.lote(despues, indices, rng, False)
            ancho = min(examen.juez.MAX_PASOS, max(len(antes[i]) for i in indices))
            x = torch.nn.functional.pad(x, (0, 0, 0, ancho - x.shape[1]))
            puntajes[indices] = torch.sigmoid(red(x, lon)).numpy()
    prob[NUEVA] = puntajes
    b = puntajes[intactos]
    np.testing.assert_allclose(b, a, rtol=0, atol=2e-6)
    np.testing.assert_array_equal(b > .5, a > .5)
    diferencia = abs(redistribuido - a)
    control_numerico = {
        "trazos_intactos": int(intactos.sum()),
        "diferencias_mayores_de_2e_6_si_se_reagrupa": int(np.count_nonzero(diferencia > 2e-6)),
        "maximo_cambio_en_probabilidad_intacta_si_se_reagrupa": float(np.max(diferencia)),
        "clases_intactas_que_cambiaban_si_se_reagrupa": int(np.count_nonzero((a > .5) != (redistribuido > .5))),
        "maximo_cambio_en_probabilidad_intacta": float(np.max(abs(b - a))),
    }
    return prob, y, ids, epoca, control_numerico


def validar(meta, datos, registros, anterior, *, salida=CARPETA):
    for nombre in (PREVIA, NUEVA):
        datos[nombre] = datos[BASE].copy()
        for clave in {r[0] for r in registros[nombre]}:
            datos[nombre][clave] = []
        for clave, indice, trazo, *_ in registros[nombre]:
            assert indice == len(datos[nombre][clave])
            datos[nombre][clave].append(trazo)
    fuentes = {n: datos[n] for n in (control.BASE, BASE, PREVIA, NUEVA)}
    tabla = giros.medir_zonas(registros, variantes=(PREVIA, NUEVA))
    assert tabla[PREVIA] == anterior["por_zona"][PREVIA]
    assert all(tabla[NUEVA]["zonas"][z] == tabla[PREVIA]["zonas"][z] for z in zonas.ZONAS if z != "giros")
    examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "juez_fijo_retirar_punto")
    prob, y, ids, epoca, control_numerico = puntuar_retirada(examen, meta, fuentes)
    giros.verificar_juez(meta, prob, y, ids, salida, variantes=(PREVIA,))
    with (ANTERIOR / "por_trazo.csv").open(encoding="utf8", newline="") as a, \
         (salida / "por_trazo.csv").open(encoding="utf8", newline="") as b:
        for previa, nueva in zip(csv.DictReader(a), csv.DictReader(b), strict=True):
            assert all(previa[c] == nueva[c] for c in ("dibujo", "trazo_en_muestra", "figura", "origen",
                                                     control.BASE, BASE, PREVIA))
    assert len(y) == anterior["puntuaciones_reproducidas"] and epoca == anterior["epoca_juez_fijo"]
    juez = control.cuadricula.comparar(prob, y, ids, BASE)
    hexagonos = np.array([meta["dibujos"][i]["categoria"] == "hexagon" for i in ids])
    juez_hex = control.cuadricula.comparar({n: p[hexagonos] for n, p in prob.items()},
                                         y[hexagonos], ids[hexagonos], BASE)
    meta_hex = {"dibujos": [d for d in meta["dibujos"] if d["categoria"] == "hexagon"]}
    medidas = temporal.medidas_independientes(examen, meta_hex, fuentes)
    assert medidas[PREVIA] == anterior["medidas_hexagonos"][PREVIA]
    comparaciones = {n: comparar(tabla, medidas, juez, registros, n) for n in (BASE, PREVIA)}
    return {"puntuaciones_reproducidas": len(y), "epoca_juez_fijo": epoca, "control_numerico": control_numerico,
            "por_zona": tabla,
            "juez_total": juez, "juez_hexagonos": juez_hex, "medidas_hexagonos": medidas,
            "comparaciones": comparaciones,
            "propuesta": NUEVA if all(c["proponer_examen"] for c in comparaciones.values()) else PREVIA}


def hoja_ciega(meta, datos, cambiados, *, salida=CARPETA, semilla=68023):
    receta = temporal.anterior.cargar(temporal.PROYECTO / "prueba_grabacion_5px" / "repetir_nivel_2.py",
                                     "hojas_retirar_punto")
    rng = np.random.default_rng(semilla)
    filas = []
    for origen in ("persona", "mano"):
        opciones = [f for f in meta["dibujos"] if f["categoria"] == "hexagon" and f["origen"] == origen]
        filas.extend(opciones[i] for i in rng.choice(len(opciones), 12, replace=False))
    filas = [filas[i] for i in rng.permutation(len(filas))]
    celdas = [(None, datos[NUEVA][f["clave"]]) for f in filas]
    ids = range(1, len(filas) + 1)
    receta.hoja_gris(celdas, salida / "hoja_a_ciegas.png", tam=170, rotulos=[str(i) for i in ids])
    receta.hoja_gris(celdas, salida / "hoja_rotulada.png", tam=170,
                    rotulos=[f"{i} · {f['origen'].capitalize()}" for i, f in zip(ids, filas, strict=True)])
    giros.guardar_json(salida / "clave.json", {i: {k: f[k] for k in ("origen", "clave")}
                                              for i, f in zip(ids, filas, strict=True)})
    return sum(f["clave"] in cambiados for f in filas)


def lamina(detalle, dibujos, totales, *, salida=CARPETA):
    antes, despues = (dibujo[detalle["trazo"]] for dibujo in dibujos)
    i = detalle["punto_retirado"]
    borde = slice(max(0, i - 4), i + 5)
    imagen = Image.new("L", (1080, 705), 255)
    tinta = ImageDraw.Draw(imagen)
    titulo, medio, texto = map(temporal.anterior.tipografia, (36, 24, 19))
    tinta.text((34, 27), "Retirar un punto del giro del hexágono", font=titulo, fill=22)
    a, b = (totales[n]["zonas"]["giros"] for n in (PREVIA, NUEVA))
    tinta.text((36, 79), f"Pasos de 1 a menos de 5 px en giros   {a['cortos']} de {a['pasos']} → {b['cortos']} de {b['pasos']}",
               font=texto, fill=52)

    limites = antes[i - 1:i + 2, :2]
    centro = (limites.min(axis=0) + limites.max(axis=0)) / 2
    zoom = min(np.array([330, 218]) / np.maximum(np.ptp(limites, axis=0), 1e-9))
    nota = (f"Dos pasos de {zonas.formato(detalle['entrada_px'])} y {zonas.formato(detalle['salida_px'])} px",
            f"Un paso de {zonas.formato(detalle['unido_px'])} px")
    puntos_figura = np.concatenate(dibujos[0])[:, :2]
    centro_figura = (puntos_figura.min(axis=0) + puntos_figura.max(axis=0)) / 2
    escala_figura = 142 / np.ptp(puntos_figura, axis=0).max()
    for x, nombre, trazo, cambio, indices, dibujo, pie in (
        (70, "Dos vecinos", antes, slice(i - 1, i + 2), borde, dibujos[0], nota[0]),
        (576, "Sin el punto interior", despues, slice(i - 1, i + 1),
         slice(borde.start, borde.stop - 1), dibujos[1], nota[1]),
    ):
        tinta.text((x + 217, 124), nombre, font=medio, anchor="mt", fill=25)
        recorte = Image.new("L", (434, 272), 246)
        lapiz = ImageDraw.Draw(recorte)
        puntos = (trazo[:, :2] - centro) * zoom + [217, 136]
        lapiz.line(list(map(tuple, puntos[indices])), fill=135, width=3)
        lapiz.line(list(map(tuple, puntos[cambio])), fill=28, width=5)
        for px, py in puntos[indices]:
            lapiz.ellipse((px - 3, py - 3, px + 3, py + 3), fill=30)
        px, py = (antes[i, :2] - centro) * zoom + [217, 136]
        lapiz.ellipse((px - 8, py - 8, px + 8, py + 8), outline=30, width=2)
        imagen.paste(recorte, (x, 159))
        tinta.text((x + 217, 445), pie, anchor="mt", font=texto, fill=44)

        for trazo_figura in dibujo:
            figura = (trazo_figura[:, :2] - centro_figura) * escala_figura + [x + 217, 570]
            tinta.line(list(map(tuple, figura)), fill=32, width=2)
    tinta.text((540, 665), f"El punto marcado queda a {zonas.formato(detalle['desvio_px'])} px del segmento nuevo.",
               font=texto, anchor="mt", fill=53)
    imagen.save(salida / "comparacion.png")


def main():
    comprobar_retirada()
    meta, datos, registros, previos, anterior = cargar_control()
    escalas = {d["clave"]: d["escala"] for d in meta["dibujos"]}
    registros[PREVIA] = list(previos.values())
    registros[NUEVA] = []
    detalles = []
    for registro in registros[PREVIA]:
        nuevo, detalle = retirar_punto(registro, escalas[registro[0]])
        registros[NUEVA].append(nuevo)
        if detalle is not None:
            detalles.append(detalle)
    print(f"Retirada posible en {len(detalles)} de {len(previos)} trazos. Se mide el juez fijo.", flush=True)
    evaluacion = validar(meta, datos, registros, anterior["validacion"])
    totales = evaluacion["por_zona"]
    antes, despues = (totales[n]["zonas"]["giros"] for n in (PREVIA, NUEVA))
    quitados = sum(f["pasos_cortos_retirados"] for f in detalles)
    assert antes["cortos"] - despues["cortos"] == quitados
    assert antes["pasos"] - despues["pasos"] == len(detalles)
    cambiados = {f["dibujo"] for f in detalles}
    resumen = {"particion": temporal.GRUPO, "dispositivo": "cpu", "dibujos_validacion": len(meta["dibujos"]),
               "trazos_mano_hexagono": len(previos), "trazos_modificados": len(detalles),
               "dibujos_modificados": len(cambiados), "puntos_candidatos": sum(f["candidatos"] for f in detalles),
               "pasos_cortos_retirados": quitados,
               "modificados_en_hoja_ciega": hoja_ciega(meta, datos, cambiados),
               "prueba_de_retirada_y_pausas": "APROBADA", "validacion": evaluacion,
               "examen_formal": "NO EJECUTADO", "revision_externa": "NO EJECUTADA"}
    if detalles:
        with (CARPETA / "puntos_retirados.csv").open("w", encoding="utf8", newline="") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=list(detalles[0]))
            escritor.writeheader()
            escritor.writerows(detalles)
        ejemplo = max(detalles, key=lambda f: f["desvio_px"])
        clave = ejemplo["dibujo"]
        lamina(ejemplo, (datos[PREVIA][clave], datos[NUEVA][clave]), totales)
        resumen["ejemplo_mayor_desvio"] = ejemplo
        resumen["desvio_px_mediana_y_maximo"] = [float(np.median([f["desvio_px"] for f in detalles])), ejemplo["desvio_px"]]
    giros.guardar_json(CARPETA / "medicion.json", resumen)
    salida = (f"CPU, validación. Se reprodujeron {evaluacion['puntuaciones_reproducidas']} puntuaciones del juez fijo.\n"
              f"Dibujos modificados: {len(cambiados)}. Trazos modificados: {len(detalles)}.\n"
              f"Pasos cortos en giros: {antes['cortos']} de {antes['pasos']} → {despues['cortos']} de {despues['pasos']}.\n"
              f"Variante propuesta: {evaluacion['propuesta']}.\n"
              "Examen formal NO EJECUTADO. Revisión externa NO EJECUTADA.\n")
    (CARPETA / "salida.txt").write_text(salida, encoding="utf8")
    print(salida, end="", flush=True)


if __name__ == "__main__":
    main()
