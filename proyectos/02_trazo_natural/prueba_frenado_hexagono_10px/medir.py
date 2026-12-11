"""Compara la velocidad en el centro y los lados de los giros, en CPU."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_doblez_hexagono_10px"
spec = spec_from_file_location("doblez", ANTERIOR / "medir.py")
doblez = module_from_spec(spec)
spec.loader.exec_module(doblez)

np = doblez.np
NOMBRES = doblez.FUENTES
FRANJAS = (("entrada", -10, -6), ("centro", -2, 2), ("salida", 6, 10))
CAMPO = "velocidad_centro_relativa"


def tiempo_en_franja(distancias, tiempos, a, b):
    inicio, final = distancias[:-1], distancias[1:]
    largos = final - inicio
    duraciones = np.diff(tiempos)
    compartido = np.maximum(0, np.minimum(final, b) - np.maximum(inicio, a))
    fraccion = np.divide(compartido, largos, out=np.zeros_like(largos), where=largos > 0)
    pausas = (largos == 0) & (a <= inicio) & (inicio < b)
    pausa_ms = float(duraciones[pausas].sum())
    return float(np.dot(duraciones, fraccion)) + pausa_ms, pausa_ms


def medir_frenado(geometria, trazo, centro):
    _, distancias = geometria
    tiempos = trazo[:, 2].astype(float)
    assert len(distancias) == len(tiempos) and np.all(np.diff(tiempos) >= 0)
    assert doblez.RADIO - doblez.TOLERANCIA <= centro <= distancias[-1] - doblez.RADIO + doblez.TOLERANCIA
    medidas = {}
    for nombre, a, b in FRANJAS:
        ms, pausa_ms = tiempo_en_franja(distancias, tiempos, centro + a, centro + b)
        assert ms > 0 and np.isfinite(ms)
        medidas.update({f"{nombre}_ms": ms, f"{nombre}_pausa_ms": pausa_ms,
                        f"{nombre}_px_por_ms": (b - a) / ms})
    exterior = 8 / (medidas["entrada_ms"] + medidas["salida_ms"])
    return {**medidas, "exterior_px_por_ms": exterior,
            CAMPO: medidas["centro_px_por_ms"] / exterior}


def comprobar_medida():
    recta = np.array([[0., 0., 3.], [20., 0., 23.]])
    assert medir_frenado(doblez.recorrido(recta, 1), recta, 10)[CAMPO] == 1
    con_pausa = np.array([[0., 0., 0.], [8., 0., 8.], [8., 0., 12.],
                         [12., 0., 16.], [12., 0., 25.], [20., 0., 33.]])
    recorrido = doblez.recorrido(con_pausa, 1)
    medidas = medir_frenado(recorrido, con_pausa, 10)
    assert medidas["centro_pausa_ms"] == 4 and medidas[CAMPO] == .5
    assert tiempo_en_franja(recorrido[1], con_pausa[:, 2], 12, 16) == (13, 9)
    assert tiempo_en_franja(recorrido[1], con_pausa[:, 2], 0, 20) == (33, 13)
    frenado = np.array([[0., 0., 0.], [8., 0., 8.], [12., 0., 20.], [20., 0., 28.]])
    medidas = medir_frenado(doblez.recorrido(frenado, 1), frenado, 10)
    assert np.isclose(medidas[CAMPO], 1 / 3) and medidas["centro_pausa_ms"] == 0


def reunir_medidas(registros, escalas, detalles):
    retirada = doblez.retirada
    fuentes = {nombre: {r[:2]: r[2] for r in registros[version]} for nombre, version in zip(
        NOMBRES, ("personas", retirada.PREVIA, retirada.NUEVA), strict=True)}
    humanos = []
    for fila, geometria in doblez.reunir_giros_humanos(registros, escalas):
        clave = fila["dibujo"], fila["trazo"]
        velocidades = medir_frenado(geometria, fuentes["personas"][clave], fila["centro_px"])
        humanos.append(fila | velocidades)
    pares = []
    for fila, geometrias in doblez.reunir_pares(registros, escalas, detalles):
        if not all(fila[f"ventana_{nombre}_completa"] for nombre in NOMBRES[1:]):
            continue
        clave = fila["dibujo"], fila["trazo"]
        punto = fila["punto_retirado"]
        np.testing.assert_array_equal(np.delete(fuentes["antes"][clave], punto, axis=0),
                                      fuentes["despues"][clave])
        for nombre, geometria in zip(NOMBRES[1:], geometrias, strict=True):
            medidas = medir_frenado(geometria, fuentes[nombre][clave], fila[f"centro_{nombre}_px"])
            fila.update({f"{campo}_{nombre}": v for campo, v in medidas.items()})
        fila["factor_de_cambio_pareado"] = fila[f"{CAMPO}_despues"] / fila[f"{CAMPO}_antes"]
        pares.append(fila)

    # Comprueba las filas y los centros de la ronda anterior, en el mismo orden.
    for archivo, filas in (("personas.csv", humanos), ("pares.csv", pares)):
        guardadas = doblez.angulos.leer_csv(ANTERIOR / archivo)
        if archivo == "pares.csv":
            guardadas = [f for f in guardadas if all(f[f"ventana_{n}_completa"] == "True" for n in NOMBRES[1:])]
        for vieja, nueva in zip(guardadas, filas, strict=True):
            assert all(str(nueva.get(campo, "")) == valor for campo, valor in vieja.items())
    return humanos, pares


def resumir(humanos, pares):
    factores = np.array([f["factor_de_cambio_pareado"] for f in pares])
    valores = {"personas": np.sort([f[CAMPO] for f in humanos]),
               **{n: np.sort([f[f"{CAMPO}_{n}"] for f in pares]) for n in NOMBRES[1:]}}
    p10, p90 = np.quantile(valores["personas"], [.1, .9])
    grupos = {}
    for nombre, v in valores.items():
        grupos[nombre] = {"giros": len(v), "mediana": float(np.median(v)),
                          "p10": float(np.quantile(v, .1)), "p90": float(np.quantile(v, .9)),
                          "centro_mas_lento": int(np.count_nonzero(v < 1 - doblez.TOLERANCIA)),
                          "debajo_del_p10_humano": int(np.count_nonzero(v < p10)),
                          "encima_del_p90_humano": int(np.count_nonzero(v > p90)),
                          "distancia_cdf_a_personas": doblez.distancia_cdf(v, valores["personas"])}
    suben = int(np.count_nonzero(factores > 1 + doblez.TOLERANCIA))
    bajan = int(np.count_nonzero(factores < 1 - doblez.TOLERANCIA))
    factores[np.isclose(factores, 1, rtol=0, atol=doblez.TOLERANCIA)] = 1
    return {"grupos": grupos, "suben": suben, "bajan": bajan,
            "sin_cambio": len(factores) - suben - bajan,
            "factor_mediano_pareado": float(np.median(factores)),
            "intervalo_95_factor_pareado_por_dibujo": doblez.intervalo_por_dibujo(pares, factores)}, valores


def graficar(valores, grupos):
    imagen = doblez.Image.new("L", (1090, 665), 255)
    tinta = doblez.ImageDraw.Draw(imagen)
    grande, medio, chico = map(doblez.tipografia, (35, 22, 18))
    tinta.text((47, 22), "Cómo cambia la velocidad al pasar por la esquina", font=grande, fill=24)
    tinta.text((47, 72), "Velocidad en el centro dividida entre la velocidad en los lados", font=medio, fill=59)
    inferior = min(-1, int(np.floor(np.log2(min(v[0] for v in valores.values())))))
    superior = max(1, int(np.ceil(np.log2(max(v[-1] for v in valores.values())))))
    izq, der, base, techo = 96, 1033, 491, 149
    proyectar = lambda v: izq + (der - izq) * (np.log2(v) - inferior) / (superior - inferior)
    for porcentaje in (0, 25, 50, 75, 100):
        y = base - (base - techo) * porcentaje / 100
        tinta.line((izq, y, der, y), fill=215)
        tinta.text((izq - 12, y), f"{porcentaje} %", font=chico, fill=66, anchor="rm")
    for potencia in range(inferior, superior + 1):
        valor = 2. ** potencia
        x = float(proyectar(valor))
        tinta.line((x, techo, x, base), fill=145 if potencia == 0 else 230)
        tinta.text((x, base + 13), f"{valor:g}×".replace(".", ","), font=chico, fill=59, anchor="mt")
    for i, (nombre, rotulo, tono) in enumerate(zip(NOMBRES, doblez.ROTULOS, (161, 89, 20), strict=True)):
        v = valores[nombre]
        alturas = np.linspace(base, techo, len(v) + 1)
        puntos = [(izq, base)] + [p for j, x in enumerate(proyectar(v))
                                 for p in ((x, alturas[j]), (x, alturas[j + 1]))]
        tinta.line(puntos + [(der, techo)], fill=tono, width=3)
        x = izq + i * 307
        tinta.line((x, 565, x + 28, 565), fill=tono, width=3)
        mediana = doblez.decimal(grupos[nombre]["mediana"], 2)
        etiqueta = f"{rotulo} · {len(v)} giros · {mediana}×"
        assert tinta.textlength(etiqueta, font=chico) < 270
        tinta.text((x + 36, 565), etiqueta, font=chico, fill=25, anchor="lm")
    tinta.text((izq, 603), "La leyenda muestra la mediana de cada grupo. "
               "A la izquierda de 1×, el centro es más lento.", font=chico, fill=53)
    tinta.text((izq, 627), "La altura indica el porcentaje de giros hasta cada cociente.", font=chico, fill=53)
    imagen.save(CARPETA / "frenado.png")


def main():
    comprobar_medida()
    registros, escalas, detalles, evaluacion = doblez.reconstruir()
    humanos, pares = reunir_medidas(registros, escalas, detalles)
    assert (len(pares), len(humanos)) == (32, 205)
    resumen, valores = resumir(humanos, pares)
    retirada = doblez.retirada
    juez = evaluacion["juez_total"][retirada.NUEVA]["exactitud_balanceada_pct"]
    juez_hexagonos = evaluacion["juez_hexagonos"][retirada.NUEVA]["exactitud_balanceada_pct"]
    puntuaciones = evaluacion["puntuaciones_reproducidas"]
    salida = {"particion": retirada.temporal.GRUPO, "dispositivo": "cpu",
              "franjas_px": FRANJAS, "pares_reconstruidos": len(detalles), **resumen,
              "puntuaciones_reproducidas": puntuaciones, "exactitud_balanceada_juez_pct": juez,
              "exactitud_balanceada_hexagonos_pct": juez_hexagonos,
              "prueba_de_la_medida": "APROBADA", "examen_formal": "NO EJECUTADO",
              "revision_externa": "NO EJECUTADA"}
    retirada.giros.guardar_json(CARPETA / "medicion.json", salida)
    doblez.guardar_csv(CARPETA / "personas.csv", humanos)
    doblez.guardar_csv(CARPETA / "pares.csv", pares)
    graficar(valores, resumen["grupos"])

    lineas = [f"CPU, validación. {len(pares)} pares completos y {len(humanos)} giros humanos."]
    for nombre, g in resumen["grupos"].items():
        lineas.append(f"{nombre}: mediana {g['mediana']:.4f}, P10 {g['p10']:.4f}, P90 {g['p90']:.4f}, "
                      f"centro más lento {g['centro_mas_lento']}/{g['giros']}, "
                      f"debajo/encima de P10/P90 humanos {g['debajo_del_p10_humano']}/{g['encima_del_p90_humano']}, "
                      f"distancia a la distribución humana {g['distancia_cdf_a_personas']:.4f}.")
    a, b = resumen["intervalo_95_factor_pareado_por_dibujo"]
    lineas.append(f"Factor mediano pareado {resumen['factor_mediano_pareado']:.4f} [{a:.4f}, {b:.4f}]. "
                  f"Suben {resumen['suben']}, bajan {resumen['bajan']}, sin cambio {resumen['sin_cambio']}.")
    lineas.append(f"Juez fijo {juez:.2f} % total, {juez_hexagonos:.2f} % en hexágonos. "
                  f"{puntuaciones} puntuaciones reproducidas.")
    lineas.append("Examen formal y revisión externa NO EJECUTADOS.")
    texto = "\n".join(lineas) + "\n"
    (CARPETA / "salida.txt").write_text(texto, encoding="utf8")
    print(texto, end="")


if __name__ == "__main__":
    main()
