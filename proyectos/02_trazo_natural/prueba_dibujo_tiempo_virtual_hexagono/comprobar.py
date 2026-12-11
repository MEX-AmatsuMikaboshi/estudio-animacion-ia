"""Dibuja el avance de la punta con una marca de tiempo aparte, en CPU."""

import csv
import json
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_tiempo_virtual_hexagono"
spec = spec_from_file_location("tiempo_virtual", ANTERIOR / "medir.py")
medicion = module_from_spec(spec)
spec.loader.exec_module(medicion)
doblez, frenado, retirada, np = medicion.doblez, medicion.frenado, medicion.retirada, medicion.np
Image, ImageDraw, fuente = doblez.Image, doblez.ImageDraw, doblez.tipografia
TOLERANCIA = 1e-8


def marca_del_punto(anterior, posterior, punto):
    inicio, final = posterior[punto - 1:punto + 1, :2].astype(float)
    cuerda = final - inicio
    fraccion = float(np.clip((anterior[punto, :2] - inicio) @ cuerda / (cuerda @ cuerda), 0, 1))
    return {"segmento": punto - 1, "fraccion": fraccion, "instante_ms": float(anterior[punto, 2])}


def interpolar(xy, distancias, tiempos, consulta, marca=None):
    """Devuelve la posición y el recorrido de la punta para cada instante."""
    consulta = np.clip(np.asarray(consulta, dtype=float), tiempos[0], tiempos[-1])
    segmento = np.clip(np.searchsorted(tiempos, consulta, side="right") - 1, 0, len(tiempos) - 2)
    inicio, final = tiempos[segmento], tiempos[segmento + 1]
    desde, hasta = np.zeros_like(consulta), np.ones_like(consulta)
    if marca is not None:
        activo = segmento == marca["segmento"]
        antes = activo & (consulta < marca["instante_ms"])
        despues = activo & ~antes
        final = np.where(antes, marca["instante_ms"], final)
        inicio = np.where(despues, marca["instante_ms"], inicio)
        hasta = np.where(antes, marca["fraccion"], hasta)
        desde = np.where(despues, marca["fraccion"], desde)
    avance = np.divide(consulta - inicio, final - inicio, out=np.ones_like(consulta), where=final > inicio)
    fraccion = desde + avance * (hasta - desde)
    punta = xy[segmento] + fraccion[..., None] * (xy[segmento + 1] - xy[segmento])
    estacion = distancias[segmento] + fraccion * (distancias[segmento + 1] - distancias[segmento])
    return punta, estacion


def tinta_hasta(geometria, tiempos, instante, marca):
    xy, distancias = geometria
    punta, _ = interpolar(xy, distancias, tiempos, instante, marca)
    prefijo = xy[:np.searchsorted(tiempos, instante, side="right")]
    if len(prefijo) == 0 or np.array_equal(prefijo[-1], punta):
        return prefijo
    return np.vstack((prefijo, punta))


def tiempos_de_llegada(geometria, tiempos, posiciones, marca):
    """Encuentra cuándo llega la punta a cada distancia usando el interpolador del dibujo."""
    inferior, superior = np.full_like(posiciones, tiempos[0]), np.full_like(posiciones, tiempos[-1])
    for _ in range(53):
        medio = (inferior + superior) / 2
        _, avance = interpolar(*geometria, tiempos, medio, marca)
        falta = avance < posiciones
        inferior = np.where(falta, medio, inferior)
        superior = np.where(falta, superior, medio)
    return superior


def comprobar_casos():
    trazo = np.array([[0., 0., 0.], [6., 0., 6.], [14., 0., 14.], [20., 0., 20.]])
    geometria = doblez.recorrido(trazo, 1)
    tiempos = trazo[:, 2]
    instantes = np.array([0., 6., 8.5, 11., 12.5, 14., 20.])
    for fraccion, esperadas in ((0., [0., 6., 6., 6., 10., 14., 20.]),
                               (.5, [0., 6., 8., 10., 12., 14., 20.]),
                               (1., [0., 6., 10., 14., 14., 14., 20.])):
        marca = {"segmento": 1, "fraccion": fraccion, "instante_ms": 11.}
        xy, estaciones = interpolar(*geometria, tiempos, instantes, marca)
        np.testing.assert_array_equal(xy[:, 0], esperadas)
        np.testing.assert_array_equal(estaciones, esperadas)
        np.testing.assert_array_equal(tinta_hasta(geometria, tiempos, 20., marca), trazo[:, :2])
    sin_marca = interpolar(*geometria, tiempos, instantes)[1]
    np.testing.assert_array_equal(sin_marca, instantes)


def comprobar_par(trazo, escala, marca, referencia):
    huella = sha256(trazo.tobytes()).hexdigest()
    geometria, tiempos = doblez.recorrido(trazo, escala), trazo[:, 2]
    xy, distancias = geometria
    i, instante, f = marca["segmento"], marca["instante_ms"], marca["fraccion"]
    vecinos = [tiempos[i], instante, tiempos[i + 1]]
    assert vecinos[0] <= instante <= vecinos[2]
    np.testing.assert_array_equal(vecinos, [float(referencia[f"tiempo_{campo}_ms"])
                                            for campo in ("vecino_entrada", "virtual", "vecino_salida")])
    np.testing.assert_allclose(f, float(referencia["fraccion_proyectada"]), atol=TOLERANCIA, rtol=0)
    punta, centro = interpolar(xy, distancias, tiempos, instante, marca)
    proyeccion = xy[i] + float(referencia["fraccion_proyectada"]) * (xy[i + 1] - xy[i])
    error_px = float(np.linalg.norm(punta - proyeccion))
    assert error_px <= TOLERANCIA
    np.testing.assert_allclose(centro, float(referencia["posicion_virtual_px"]), atol=TOLERANCIA, rtol=0)
    np.testing.assert_allclose(interpolar(xy, distancias, tiempos, tiempos, marca)[0],
                               xy, atol=TOLERANCIA, rtol=0)
    np.testing.assert_array_equal(tinta_hasta(geometria, tiempos, tiempos[-1], marca), xy)
    assert sha256(trazo.tobytes()).hexdigest() == huella

    franjas = frenado.FRANJAS
    limites = float(referencia["posicion_virtual_px"]) + np.array([[a, b] for _, a, b in franjas])
    tiempos_limite = tiempos_de_llegada(geometria, tiempos, limites, marca)
    duraciones = np.diff(tiempos_limite, axis=1).ravel()
    esperadas = np.array([float(referencia[f"{nombre}_ms_virtual"]) for nombre, _, _ in franjas])
    errores_ms = np.abs(duraciones - esperadas)
    assert errores_ms.max() <= TOLERANCIA
    entrada, central, salida = duraciones
    relativa = (entrada + salida) / (2 * central)
    assert abs(relativa - float(referencia[f"{frenado.CAMPO}_virtual"])) <= TOLERANCIA
    sin_marca = interpolar(xy, distancias, tiempos, instante)[0]
    return {"dibujo": referencia["dibujo"], "trazo": int(referencia["trazo"]), "puntos_guardados": len(trazo),
            "huella_puntos_y_tiempos": huella, "error_punta_px": error_px, "error_maximo_ms": float(errores_ms.max()),
            "duracion_franjas_ms": dict(zip((n for n, _, _ in franjas), map(float, duraciones), strict=True)),
            "velocidad_centro_relativa": float(relativa),
            "diferencia_puntas_px": float(np.linalg.norm(punta - sin_marca)),
            "proyeccion": "inicio" if f == 0 else "final" if f == 1 else "interior"}


def dibujar_tira(geometria, tiempos, marca, par):
    i, instante = marca["segmento"], marca["instante_ms"]
    t0, t1 = tiempos[i:i + 2]
    instantes = [t0, (t0 + instante) / 2, instante, (instante + t1) / 2, t1]
    centro = interpolar(*geometria, tiempos, instante, marca)[0]
    ancho, alto, margen = 165, 136, 181
    imagen = Image.new("L", (margen + 5 * ancho + 19, 430), 255)
    trazo = ImageDraw.Draw(imagen)
    trazo.text((23, 18), "Cómo pasa la punta por la esquina", font=fuente(32), fill=25)
    trazo.text((23, 62), f"Hexágono {par['dibujo']} · Mismos instantes y mismo recorrido", font=fuente(20), fill=54)
    trazo.text((23, 396), "El punto negro es la punta. La línea gris muestra el recorrido por dibujar.",
               font=fuente(17), fill=63)

    for columna, tm in enumerate(instantes):
        x = margen + columna * ancho
        titulo = f"{tm - instante:+.1f} ms".replace(".", ",") if tm != instante else "Instante original"
        trazo.text((x + ancho // 2, 108), titulo, anchor="mm", font=fuente(17), fill=33)
        for fila, (nombre, ajuste) in enumerate((("Sin marca", None), ("Con marca", marca))):
            y = 122 + fila * alto
            if columna == 0:
                trazo.text((23, y + alto // 2), nombre, anchor="lm", font=fuente(22), fill=35)
            escala = 5 * min((ancho - 4) / 20, (alto - 4) / 20)
            tam = ((ancho - 4) * 5, (alto - 4) * 5)
            celda = Image.new("L", tam, 248)
            tinta = ImageDraw.Draw(celda)

            def pixeles(xy):
                puntos = (xy - centro) * escala + np.array(tam) / 2
                return [tuple(punto) for punto in puntos]

            tinta.line(pixeles(geometria[0]), fill=181, width=8, joint="curve")
            visible = pixeles(tinta_hasta(geometria, tiempos, tm, ajuste))
            tinta.line(visible, fill=36, width=11, joint="curve")
            px, py = visible[-1]
            tinta.ellipse((px - 17, py - 17, px + 17, py + 17), fill=19, outline=252, width=4)
            imagen.paste(celda.resize((ancho - 4, alto - 4), Image.Resampling.LANCZOS), (x, y))
    imagen.save(CARPETA / "tira_frenado.png")


def main():
    comprobar_casos()
    registros, escalas, cambios, evaluacion = doblez.reconstruir()
    previos, posteriores = [{r[:2]: r[2] for r in registros[n]} for n in (retirada.PREVIA, retirada.NUEVA)]
    with (ANTERIOR / "pares.csv").open(encoding="utf8", newline="") as archivo:
        referencias = list(csv.DictReader(archivo))
    claves = [(f["dibujo"], int(f["trazo"])) for f in referencias]
    retirados = {(f["dibujo"], f["trazo"]): f["punto_retirado"] for f in cambios}
    assert len(claves) == len(set(claves)) == 32 and len(retirados) == 33
    marcas = []
    for clave, f in zip(claves, referencias, strict=True):
        anterior, posterior = previos[clave], posteriores[clave]
        punto = retirados[clave]
        assert punto == int(f["punto_retirado"])
        np.testing.assert_array_equal(posterior, np.delete(anterior, punto, axis=0))
        marcas.append({"dibujo": clave[0], "trazo": clave[1], **marca_del_punto(anterior, posterior, punto)})

    # El formato que recibe el pintado es el mismo que se guarda en el archivo aparte.
    contenido = json.dumps(marcas, ensure_ascii=False, indent=2) + "\n"
    comprobados = [comprobar_par(posteriores[clave], escalas[clave[0]], marca, f)
                   for clave, marca, f in zip(claves, json.loads(contenido), referencias, strict=True)]
    ejemplo = max(range(len(comprobados)), key=lambda i: comprobados[i]["diferencia_puntas_px"])
    clave = claves[ejemplo]
    posterior = posteriores[clave]
    dibujar_tira(doblez.recorrido(posterior, escalas[clave[0]]), posterior[:, 2], marcas[ejemplo], comprobados[ejemplo])

    previa = json.loads((ANTERIOR / "medicion.json").read_text(encoding="utf8"))
    juez = previa["juez_del_recorrido"]
    assert evaluacion["puntuaciones_reproducidas"] == juez["puntuaciones_reproducidas"] == 814
    for campo, fuente_eval in (("total_pct", "juez_total"), ("hexagonos_pct", "juez_hexagonos")):
        assert juez[campo] == evaluacion[fuente_eval][retirada.NUEVA]["exactitud_balanceada_pct"]
    zonas = {nombre: evaluacion["por_zona"][v]["zonas"]["giros"]
             for nombre, v in (("antes", retirada.PREVIA), ("despues", retirada.NUEVA))}
    assert zonas == previa["zonas_giro"]
    mediana = float(np.median([f["velocidad_centro_relativa"] for f in comprobados]))
    np.testing.assert_allclose(mediana, previa["medianas"]["virtual"], atol=TOLERANCIA, rtol=0)
    extremos = [f for f in comprobados if f["proyeccion"] != "interior"]
    assert len(extremos) == len(previa["extremos"])
    error_ms = max(f["error_maximo_ms"] for f in comprobados)
    error_px = max(f["error_punta_px"] for f in comprobados)
    puntos = sum(f["puntos_guardados"] for f in comprobados)
    salida = {"particion": retirada.temporal.GRUPO, "dispositivo": "cpu", "pares": len(comprobados),
              "puntos_guardados_verificados": puntos, "error_maximo_ms": error_ms, "error_maximo_px": error_px,
              "velocidad_centro_relativa_mediana": mediana, "proyecciones_en_extremos": extremos,
              "sin_ventana_completa": [list(clave) for clave in sorted(retirados.keys() - set(claves))],
              "casos_sinteticos": "APROBADA", "interpolacion": "APROBADA", "zonas_giro": zonas,
              "juez_del_recorrido": juez, "ejemplo_tira": comprobados[ejemplo], "resultados_por_par": comprobados,
              "examen_formal": "NO EJECUTADO", "revision_externa": "NO EJECUTADA"}
    (CARPETA / "marcas.json").write_text(contenido, encoding="utf8")
    retirada.giros.guardar_json(CARPETA / "medicion.json", salida)
    texto = (f"CPU y validación. {len(comprobados)} pares, {puntos} puntos guardados, cero cambios.\n"
             f"{3 * len(comprobados)} duraciones verificadas. Error máximo {error_ms:.3g} ms y {error_px:.3g} px.\n"
             f"Mediana del frenado: {mediana:.4%}. Proyecciones en extremos: {len(extremos)}.\n"
             f"Pasos de 1 a menos de 5 px: {zonas['antes']['cortos_pct']:.2f} % → {zonas['despues']['cortos_pct']:.2f} %.\n"
             f"Juez fijo {juez['total_pct']:.2f} % total, {juez['hexagonos_pct']:.2f} % en hexágonos, "
             f"{juez['puntuaciones_reproducidas']} puntuaciones reproducidas.\n"
             f"Tira: {clave[0]}, trazo {clave[1]}. Separación de las puntas al instante original: "
             f"{comprobados[ejemplo]['diferencia_puntas_px']:.3f} px.\n"
             "Interpolación APROBADA. Examen formal NO EJECUTADO. Revisión externa NO EJECUTADA.\n")
    (CARPETA / "salida.txt").write_text(texto, encoding="utf8")
    print(texto, end="")


if __name__ == "__main__":
    main()
