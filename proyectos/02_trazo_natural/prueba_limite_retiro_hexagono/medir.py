"""Mide en CPU cuánto cambia la retirada si el recorte se limita a 0,5 px."""

import csv
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_retirar_punto_hexagono"
spec = spec_from_file_location("retirada_anterior", ANTERIOR / "medir.py")
retirada = module_from_spec(spec)
spec.loader.exec_module(retirada)

LIMITE_PX = 0.5
SEMILLA_CIEGA = 71027
SIN_LIMITE = "sin_limite"


def aplicar(registros, escalas, limite_px):
    trazos, retirados = [], []
    for registro in registros:
        trazo, detalle = retirada.retirar_punto(registro, escalas[registro[0]], desvio_max_px=limite_px)
        trazos.append(trazo)
        if detalle is not None:
            retirados.append(detalle)
    return trazos, retirados


def comprobar_limite():
    retirada.comprobar_retirada()
    np = retirada.np
    trazo = np.array([[0, 0, 0], [3, .5, 10], [6, 0, 20]], dtype=float)
    etiquetas = {"principal": np.full(2, retirada.giros.GIRO)}
    registro = ("ejemplo", 0, trazo, retirada.gradual.distancias(trazo, 1), etiquetas)
    _, detalle = retirada.retirar_punto(registro, 1, desvio_max_px=LIMITE_PX)
    assert detalle["desvio_px"] == LIMITE_PX
    mismo, detalle = retirada.retirar_punto(registro, 1, desvio_max_px=np.nextafter(LIMITE_PX, 0))
    assert mismo is registro and detalle is None


def comparar_sin_limite(registros, actual, anterior):
    assert actual["epoca_juez_fijo"] == anterior["epoca_juez_fijo"]
    assert actual["puntuaciones_reproducidas"] == anterior["puntuaciones_reproducidas"]
    for campo in ("por_zona", "medidas_hexagonos", "juez_total", "juez_hexagonos"):
        for nombre in (retirada.BASE, retirada.PREVIA):
            assert actual[campo][nombre] == anterior[campo][nombre]
        actual[campo][SIN_LIMITE] = anterior[campo][retirada.NUEVA]
    return retirada.comparar(actual["por_zona"], actual["medidas_hexagonos"],
                             actual["juez_total"], registros, SIN_LIMITE)


def main():
    comprobar_limite()
    meta, datos, registros, previos, anterior = retirada.cargar_control()
    escalas = {d["clave"]: d["escala"] for d in meta["dibujos"]}
    previa, nueva = retirada.PREVIA, retirada.NUEVA
    registros[previa] = list(previos.values())
    registros[SIN_LIMITE], sin_limite = aplicar(registros[previa], escalas, float("inf"))
    with (ANTERIOR / "puntos_retirados.csv").open(encoding="utf8", newline="") as archivo:
        for guardada, actual in zip(csv.DictReader(archivo), sin_limite, strict=True):
            assert {k: str(v) for k, v in actual.items()} == guardada
    historica = retirada.vecinos.leer_json(ANTERIOR / "medicion.json")["validacion"]
    cuadro_sin_limite = retirada.giros.medir_zonas(registros, variantes=(previa, SIN_LIMITE))
    assert cuadro_sin_limite[SIN_LIMITE] == historica["por_zona"][nueva]

    registros[nueva], limitados = aplicar(registros[previa], escalas, LIMITE_PX)
    assert all(f["desvio_px"] <= LIMITE_PX for f in limitados)
    print(f"Retirada posible en {len(limitados)} de {len(previos)} trazos con el límite.", flush=True)
    evaluacion = retirada.validar(meta, datos, registros, anterior["validacion"], salida=CARPETA)
    evaluacion["comparaciones"][SIN_LIMITE] = comparar_sin_limite(registros, evaluacion, historica)
    evaluacion["propuesta"] = nueva if all(c["proponer_examen"] for c in evaluacion["comparaciones"].values()) else SIN_LIMITE

    totales = evaluacion["por_zona"]
    con_dos_vecinos, sin_tope, con_tope = (totales[n]["zonas"]["giros"] for n in (previa, SIN_LIMITE, nueva))
    quitados = sum(f["pasos_cortos_retirados"] for f in limitados)
    assert con_dos_vecinos["cortos"] - con_tope["cortos"] == quitados
    assert con_dos_vecinos["pasos"] - con_tope["pasos"] == len(limitados)

    originales = {(f["dibujo"], f["trazo"]): f["punto_retirado"] for f in sin_limite}
    con_limite = {(f["dibujo"], f["trazo"]): f["punto_retirado"] for f in limitados}
    assert con_limite.keys() <= originales.keys()
    fraccion = (con_dos_vecinos["cortos_pct"] - con_tope["cortos_pct"]) / (
        con_dos_vecinos["cortos_pct"] - sin_tope["cortos_pct"])
    cambiados = {f["dibujo"] for f in limitados}
    resumen = {"particion": retirada.temporal.GRUPO, "dispositivo": "cpu",
               "limite_px": LIMITE_PX, "dibujos_validacion": len(meta["dibujos"]),
               "trazos_mano_hexagono": len(previos), "trazos_modificados": len(limitados),
               "dibujos_modificados": len(cambiados),
               "candidatos": {n: sum(f["candidatos"] for f in filas)
                              for n, filas in ((SIN_LIMITE, sin_limite), (nueva, limitados))},
               "selecciones_sin_limite_reproducidas": len(sin_limite),
               "trazos_que_recuperan_punto_frente_a_sin_limite": len(originales.keys() - con_limite.keys()),
               "trazos_con_otro_punto_retirado": sum(i != originales[k] for k, i in con_limite.items()),
               "fraccion_reduccion_tasa_en_giros_conservada": fraccion,
               "semilla_hoja_ciega": SEMILLA_CIEGA,
               "modificados_en_hoja_ciega": retirada.hoja_ciega(meta, datos, cambiados, salida=CARPETA,
                                                               semilla=SEMILLA_CIEGA),
               "prueba_de_limite_extremos_y_pausas": "APROBADA", "validacion": evaluacion,
               "examen_formal": "NO EJECUTADO", "revision_externa": "NO EJECUTADA"}
    if limitados:
        with (CARPETA / "puntos_retirados.csv").open("w", encoding="utf8", newline="") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=list(limitados[0]))
            escritor.writeheader()
            escritor.writerows(limitados)
        ejemplo = max(limitados, key=lambda f: f["desvio_px"])
        clave = ejemplo["dibujo"]
        retirada.lamina(ejemplo, (datos[previa][clave], datos[nueva][clave]), totales, salida=CARPETA)
        resumen["ejemplo_mayor_desvio"] = ejemplo
        resumen["desvio_px_mediana_y_maximo"] = [
            float(retirada.np.median([f["desvio_px"] for f in limitados])), ejemplo["desvio_px"]]

    retirada.giros.guardar_json(CARPETA / "medicion.json", resumen)
    salida = (f"CPU, validación. Se reprodujeron {evaluacion['puntuaciones_reproducidas']} puntuaciones del juez fijo.\n"
              f"Se reprodujeron {len(sin_limite)} retiradas previas. Se permitieron {len(limitados)} con el límite.\n"
              f"Pasos cortos en giros: dos vecinos {con_dos_vecinos['cortos']} de {con_dos_vecinos['pasos']}; "
              f"sin límite {sin_tope['cortos']} de {sin_tope['pasos']}; con límite {con_tope['cortos']} de {con_tope['pasos']}.\n"
              f"Variante para proponer al director: {evaluacion['propuesta']}.\n"
              "Examen formal NO EJECUTADO. Revisión externa NO EJECUTADA.\n")
    (CARPETA / "salida.txt").write_text(salida, encoding="utf8")
    print(salida, end="", flush=True)


if __name__ == "__main__":
    main()
