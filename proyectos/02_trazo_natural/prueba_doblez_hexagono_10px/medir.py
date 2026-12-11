"""Mide el doblez en ventanas de recorrido iguales, en CPU y validación."""

import csv
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import TemporaryDirectory

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_angulos_retiro_hexagono"
spec = spec_from_file_location("angulos_retiro", ANTERIOR / "medir.py")
angulos = module_from_spec(spec)
spec.loader.exec_module(angulos)

retirada, np = angulos.retirada, angulos.np
Image, ImageDraw, tipografia = angulos.Image, angulos.ImageDraw, angulos.tipografia
RADIO = 10
RADIO_GUIA, UMBRAL_GUIA = retirada.zonas.REGLAS["principal"]
ESCALAS = (1, 2, 4)
PRINCIPAL = 2
SEMILLA = 92261
TOLERANCIA = 1e-8
FUENTES = ("personas", "antes", "despues")
ROTULOS = ("Personas", "Con el punto", "Sin el punto")


def recorrido(trazo, escala):
    xy = trazo[:, :2].astype(float) * escala
    pasos = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    return xy, np.r_[0., np.cumsum(pasos)]


def interpolar(trazo, posiciones):
    xy, distancias = trazo
    unicas = np.r_[True, np.diff(distancias) > 0]
    return np.stack([np.interp(posiciones, distancias[unicas], eje[unicas]) for eje in xy.T], axis=-1)


def dobleces(trazo, estaciones, radio):
    puntos = interpolar(trazo, np.asarray(estaciones)[..., None] + [-radio, 0, radio])
    entrada, salida = np.moveaxis(np.diff(puntos, axis=-2), -2, 0)
    cruz = entrada[..., 0] * salida[..., 1] - entrada[..., 1] * salida[..., 0]
    producto = np.sum(entrada * salida, axis=-1)
    definido = (np.linalg.norm(entrada, axis=-1) > TOLERANCIA) & (
        np.linalg.norm(salida, axis=-1) > TOLERANCIA)
    return np.where(definido, np.degrees(np.arctan2(abs(cruz), producto)), np.nan)


def medir_ventana(trazo, centro, *, radio=RADIO):
    if not radio - TOLERANCIA <= centro <= trazo[1][-1] - radio + TOLERANCIA:
        return {}
    valores = {f"maximo_{r}px_deg": float(np.nanmax(dobleces(
        trazo, centro + np.arange(-radio + r, radio - r + 1), r))) for r in ESCALAS if r <= radio}
    if RADIO_GUIA <= radio:
        valores["angulo_guia_deg"] = float(dobleces(trazo, centro, RADIO_GUIA))
    assert all(np.isfinite(v) for v in valores.values())
    return valores


def centros_humanos(trazo):
    estaciones = np.arange(RADIO, trazo[1][-1] - RADIO + TOLERANCIA, 1.)
    giros = dobleces(trazo, estaciones, RADIO_GUIA)
    candidatos = np.flatnonzero(giros >= UMBRAL_GUIA)
    elegidos = []
    for i in candidatos[np.argsort(-giros[candidatos], kind="stable")]:
        if all(abs(estaciones[i] - centro) >= 2 * RADIO for centro in elegidos):
            elegidos.append(estaciones[i])
    return sorted(elegidos)


def comprobar_medida():
    recta = recorrido(np.array([[-10, 0], [10, 0]]), 1)
    angulo = recorrido(np.array([[-10, 0], [0, 0], [0, 10]]), 1)
    con_pausa = recorrido(np.array([[-10, 0], [-1, 0], [0, 0], [0, 0], [0, 6], [0, 10]]), 1)
    assert all(v == 0 for v in medir_ventana(recta, 10).values())
    assert all(v == 90 for v in medir_ventana(angulo, 10).values())
    assert medir_ventana(con_pausa, 10) == medir_ventana(angulo, 10)
    assert centros_humanos(recta) == [] and centros_humanos(angulo) == [10]
    assert medir_ventana(angulo, 9) == {}


def reconstruir():
    meta, datos, registros, previos, anterior = retirada.cargar_control()
    assert all(d["grupo"] == retirada.temporal.GRUPO for d in meta["dibujos"])
    escalas = {d["clave"]: d["escala"] for d in meta["dibujos"]}
    registros[retirada.PREVIA] = list(previos.values())
    registros[retirada.NUEVA], detalles = angulos.limite.aplicar(registros[retirada.PREVIA], escalas, float("inf"))
    carpeta = angulos.limite.ANTERIOR
    assert len(detalles) == 33
    assert [{k: str(v) for k, v in fila.items()} for fila in detalles] == angulos.leer_csv(
        carpeta / "puntos_retirados.csv")
    with TemporaryDirectory(dir=CARPETA) as tmp:
        ruta = Path(tmp)
        evaluacion = retirada.validar(meta, datos, registros, anterior["validacion"], salida=ruta)
        assert angulos.leer_csv(ruta / "por_trazo.csv") == angulos.leer_csv(carpeta / "por_trazo.csv")
    previa = retirada.vecinos.leer_json(carpeta / "medicion.json")["validacion"]
    for campo in ("por_zona", "juez_total", "juez_hexagonos", "medidas_hexagonos", "comparaciones", "propuesta"):
        assert evaluacion[campo] == previa[campo]
    assert evaluacion["puntuaciones_reproducidas"] == previa["puntuaciones_reproducidas"]
    return registros, escalas, detalles, evaluacion


def reunir_giros_humanos(registros, escalas):
    muestras = []
    for dibujo, indice, trazo, *_ in registros["personas"]:
        geometria = recorrido(trazo, escalas[dibujo])
        for centro in centros_humanos(geometria):
            medidas = medir_ventana(geometria, centro)
            assert medidas["angulo_guia_deg"] >= UMBRAL_GUIA
            muestras.append(({"dibujo": dibujo, "trazo": indice, "centro_px": float(centro), **medidas},
                             geometria))
    return muestras


def reunir_pares(registros, escalas, detalles):
    modificaciones = {(r["dibujo"], r["trazo"]): r for r in detalles}
    pares = []
    for previo, nuevo in zip(registros[retirada.PREVIA], registros[retirada.NUEVA], strict=True):
        clave = previo[:2]
        assert nuevo[:2] == clave
        if clave not in modificaciones:
            assert nuevo is previo
            continue
        detalle = modificaciones[clave]
        punto = detalle["punto_retirado"]
        antes, despues = [recorrido(r[2], escalas[clave[0]]) for r in (previo, nuevo)]
        xy, dist = antes
        np.testing.assert_array_equal(np.delete(xy, punto, axis=0), despues[0])
        cuerda = xy[punto + 1] - xy[punto - 1]
        fraccion = np.clip(np.dot(xy[punto] - xy[punto - 1], cuerda) / np.dot(cuerda, cuerda), 0., 1.)
        centro_antes = dist[punto]
        centro_despues = despues[1][punto - 1] + fraccion * np.linalg.norm(cuerda)
        fila = {"dibujo": clave[0], "trazo": clave[1], "punto_retirado": punto,
                "recorte_px": detalle["desvio_px"], "centro_antes_px": float(centro_antes),
                "centro_despues_px": float(centro_despues)}
        apoyos = ((antes, centro_antes), (despues, centro_despues))
        apoyo_comun = min(min(centro, trazo[1][-1] - centro) for trazo, centro in apoyos)
        fila["apoyo_simetrico_posible_px"] = float(apoyo_comun)
        medidas = [medir_ventana(trazo, centro) for trazo, centro in apoyos]
        for nombre, medida in zip(FUENTES[1:], medidas, strict=True):
            fila[f"ventana_{nombre}_completa"] = bool(medida)
            fila.update({f"{k}_{nombre}": v for k, v in medida.items()})
        if not all(medidas):
            radio = int(np.floor(apoyo_comun + TOLERANCIA))
            fila["radio_alternativo_px"] = radio
            for nombre, (trazo, centro) in zip(FUENTES[1:], apoyos, strict=True):
                fila.update({f"alternativo_{k}_{nombre}": v
                             for k, v in medir_ventana(trazo, centro, radio=radio).items()})
        pares.append((fila, (antes, despues)))
    assert len(pares) == len(detalles)
    return pares


def intervalo_por_dibujo(filas, cambios):
    por_dibujo = {}
    for fila, cambio in zip(filas, cambios, strict=True):
        por_dibujo.setdefault(fila["dibujo"], []).append(cambio)
    grupos = list(por_dibujo.values())
    indices = np.random.default_rng(SEMILLA).integers(len(grupos), size=(10000, len(grupos)))
    medianas = [np.median([v for i in muestra for v in grupos[i]]) for muestra in indices]
    return np.quantile(medianas, [.025, .975]).tolist()


def distancia_cdf(a, b):
    puntos = np.sort(np.r_[a, b])
    return float(np.max(abs(np.searchsorted(a, puntos, side="right") / len(a)
                            - np.searchsorted(b, puntos, side="right") / len(b))))


def resumir(filas, personas, radio):
    campo = f"maximo_{radio}px_deg"
    a, b = (np.array([f[f"{campo}_{n}"] for f in filas]) for n in FUENTES[1:])
    cambios = b - a
    cambios[abs(cambios) <= TOLERANCIA] = 0
    valores = dict(zip(FUENTES, map(np.sort, ([f[campo] for f in personas], a, b)), strict=True))
    q10, mediana_humana, q90 = np.quantile(valores["personas"], [.1, .5, .9])
    grupos = {n: {"giros": len(v), "mediana_deg": float(np.median(v)),
                  "p10_deg": float(np.quantile(v, .1)), "p90_deg": float(np.quantile(v, .9)),
                  "debajo_del_p10_humano": int(np.count_nonzero(v < q10)),
                  "encima_del_p90_humano": int(np.count_nonzero(v > q90)),
                  "distancia_cdf_a_personas": distancia_cdf(v, valores["personas"])} for n, v in valores.items()}
    subida = np.count_nonzero(cambios > TOLERANCIA)
    bajada = np.count_nonzero(cambios < -TOLERANCIA)
    return {"grupos": grupos, "bajaron": int(bajada), "subieron": int(subida),
            "sin_cambio": int(len(cambios) - subida - bajada), "mediana_cambio_pareado_deg": float(np.median(cambios)),
            "intervalo_95_mediana_pareada_deg": intervalo_por_dibujo(filas, cambios),
            "mediana_distancia_a_mediana_humana_antes_deg": float(np.median(abs(a - mediana_humana))),
            "mediana_distancia_a_mediana_humana_despues_deg": float(np.median(abs(b - mediana_humana)))}, valores


def comparar_por_giro(filas, personas):
    campo = f"maximo_{PRINCIPAL}px_deg"
    grupos = []
    for minimo, maximo in ((0, 35), (35, 55), (55, 75), (75, np.inf)):
        humanos = [f[campo] for f in personas if minimo <= f["angulo_guia_deg"] < maximo]
        maquina = [f for f in filas if minimo <= f["angulo_guia_deg_antes"] < maximo]
        grupos.append({"angulo_guia_min_deg": minimo, "angulo_guia_max_deg": maximo if np.isfinite(maximo) else None,
                       "giros_personas": len(humanos), "pares_mano": len(maquina),
                       "mediana_personas_deg": float(np.median(humanos)) if humanos else None,
                       **{f"mediana_{n}_deg": float(np.median([f[f"{campo}_{n}"] for f in maquina]))
                          if maquina else None for n in FUENTES[1:]}})
    return grupos


def guardar_csv(ruta, filas):
    campos = list(dict.fromkeys(k for fila in filas for k in fila))
    with ruta.open("w", encoding="utf8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(filas)


def decimal(x, decimales=1):
    return f"{x:.{decimales}f}".replace(".", ",")


def distribuciones(valores, resumen):
    imagen = Image.new("L", (1040, 675), 255)
    tinta = ImageDraw.Draw(imagen)
    grande, medio, chico = map(tipografia, (34, 21, 17))
    tinta.text((43, 22), "Cuánto se dobla cada esquina", font=grande, fill=25)
    tinta.text((43, 67), "Ventanas de 10 px por lado · Doblez medido con 2 px de apoyo", font=medio, fill=60)
    x0, x1, y0, y1 = 90, 977, 515, 149
    tope = max(30, int(np.ceil(max(v[-1] for v in valores.values()) / 30)) * 30)
    for porcentaje in range(0, 101, 25):
        y = y0 + (y1 - y0) * porcentaje / 100
        tinta.line((x0, y, x1, y), fill=218, width=1)
        tinta.text((x0 - 13, y), f"{porcentaje} %", font=chico, fill=66, anchor="rm")
    for grados in range(0, tope + 1, 30):
        x = x0 + (x1 - x0) * grados / tope
        tinta.line((x, y0, x, y1), fill=230, width=1)
        tinta.text((x, y0 + 15), f"{grados}°", font=chico, fill=66, anchor="mt")
    for i, (nombre, rotulo, tono) in enumerate(zip(FUENTES, ROTULOS, (178, 95, 20), strict=True)):
        v = valores[nombre]
        x = x0 + (x1 - x0) * v / tope
        y = np.linspace(y0, y1, len(v) + 1)
        escalones = [(x0, y0)] + [p for j, a in enumerate(x) for p in ((a, y[j]), (a, y[j + 1]))]
        tinta.line(escalones + [(x1, y1)], fill=tono, width=4)
        pos = 91 + 295 * i
        mediana = resumen["grupos"][nombre]["mediana_deg"]
        tinta.line((pos, 569, pos + 30, 569), fill=tono, width=4)
        tinta.text((pos + 40, 569), f"{rotulo}   {len(v)} giros   {decimal(mediana)}°", font=chico, fill=24, anchor="lm")
    tinta.text((90, 613), "La altura indica qué porcentaje de giros queda por debajo de cada ángulo.", font=medio, fill=57)
    imagen.save(CARPETA / "distribucion.png")


def panel(trazo, centro, ancho, alto):
    xy, dist = trazo
    base = interpolar(trazo, centro)
    a, b = centro - RADIO, centro + RADIO
    bordes = interpolar(trazo, [a, b])
    interior = xy[(a < dist) & (dist < b)]
    puntos = np.vstack((bordes[0], interior, bordes[1]))
    sobremuestreo = 3
    pixeles = ((puntos - base) * 6 + [ancho / 2, alto / 2]) * sobremuestreo
    imagen = Image.new("L", (ancho * sobremuestreo, alto * sobremuestreo), 244)
    tinta = ImageDraw.Draw(imagen)
    tinta.line(list(map(tuple, pixeles)), width=4 * sobremuestreo, fill=30, joint="curve")
    for x, y in pixeles[[0, -1]]:
        r = 3 * sobremuestreo
        tinta.ellipse((x - r, y - r, x + r, y + r), fill=30)
    x, y = ancho * sobremuestreo / 2, alto * sobremuestreo / 2
    r = 6 * sobremuestreo
    tinta.ellipse((x - r, y - r, x + r, y + r), outline=70, width=2 * sobremuestreo)
    return imagen.resize((ancho, alto), Image.Resampling.LANCZOS)


def lamina(pares, personas):
    campo = f"maximo_{PRINCIPAL}px_deg"
    cambio = lambda p: p[0][f"{campo}_despues"] - p[0][f"{campo}_antes"]
    orden = sorted(pares, key=cambio)
    casos = [orden[0], orden[len(orden) // 2], orden[-1]]
    ancho, alto, margen = 292, 145, 36
    imagen = Image.new("L", (960, 779), 255)
    tinta = ImageDraw.Draw(imagen)
    grande, medio, chico = map(tipografia, (32, 21, 17))
    tinta.text((margen, 19), "Tres giros de la mano y tres referencias humanas", font=grande, fill=25)
    tinta.text((margen, 57), "La marca señala el centro de la ventana. Todos los tramos están ampliados 6×.",
               font=medio, fill=59)
    for i, ((fila, trazos), titulo) in enumerate(zip(casos, ("Mayor bajada", "Cerca de la mediana", "Mayor subida"), strict=True)):
        y = 105 + i * 215
        nota = f"{titulo}   ·   {fila['dibujo']}   ·   Cambio {decimal(cambio((fila, trazos)))}°"
        tinta.text((margen, y), nota, font=medio, fill=26)
        humano, trazo_humano = min(personas, key=lambda p: abs(p[0]["angulo_guia_deg"] - fila["angulo_guia_deg_antes"]))
        for j, nombre in enumerate(FUENTES[1:]):
            x = margen + j * (ancho + 6)
            tinta.text((x, y + 31), f"{ROTULOS[j + 1]}   ·   {decimal(fila[f'{campo}_{nombre}'])}°",
                       font=chico, fill=53)
            imagen.paste(panel(trazos[j], fila[f"centro_{nombre}_px"], ancho, alto), (x, y + 56))
        x = margen + 2 * (ancho + 6)
        tinta.text((x, y + 31), f"Persona {humano['dibujo']}   ·   {decimal(humano[campo])}°", font=chico, fill=53)
        imagen.paste(panel(trazo_humano, humano["centro_px"], ancho, alto), (x, y + 56))
    imagen.save(CARPETA / "ventanas.png")


def main():
    comprobar_medida()
    registros, escalas, detalles, evaluacion = reconstruir()
    humanos = reunir_giros_humanos(registros, escalas)
    pares = reunir_pares(registros, escalas, detalles)
    completos = [(fila, trazo) for fila, trazo in pares if all(fila[f"ventana_{n}_completa"] for n in FUENTES[1:])]
    personas, filas = ([f for f, _ in g] for g in (humanos, completos))
    resumenes = {}
    for radio in ESCALAS:
        resumen, valores = resumir(filas, personas, radio)
        resumenes[str(radio)] = resumen
        if radio == PRINCIPAL:
            distribuciones(valores, resumen)
    lamina(completos, humanos)
    guardar_csv(CARPETA / "pares.csv", [f for f, _ in pares])
    guardar_csv(CARPETA / "personas.csv", personas)
    nueva = retirada.NUEVA
    salida = {"particion": retirada.temporal.GRUPO, "dispositivo": "cpu", "radio_ventana_px": RADIO,
              "radio_guia_px": RADIO_GUIA, "umbral_guia_deg": UMBRAL_GUIA, "radio_principal_px": PRINCIPAL,
              "pares_reconstruidos": len(pares), "pares_con_ventana_completa": len(filas),
              "ventanas_incompletas": [f for f, _ in pares if "radio_alternativo_px" in f],
              "dibujos_en_pares_completos": len({f["dibujo"] for f in filas}),
              "hexagonos_personas": len({f[0] for f in registros["personas"]}),
              "hexagonos_personas_con_giro": len({f["dibujo"] for f in personas}),
              "por_radio_px": resumenes, "por_magnitud_del_giro": comparar_por_giro(filas, personas),
              "puntuaciones_reproducidas": evaluacion["puntuaciones_reproducidas"],
              "exactitud_balanceada_juez_pct": evaluacion["juez_total"][nueva]["exactitud_balanceada_pct"],
              "exactitud_balanceada_hexagonos_pct": evaluacion["juez_hexagonos"][nueva]["exactitud_balanceada_pct"],
              "zonas_giro_validadas": {n: evaluacion["por_zona"][n]["zonas"]["giros"] for n in (retirada.PREVIA, nueva)},
              "prueba_de_la_medida": "APROBADA", "examen_formal": "NO EJECUTADO", "revision_externa": "NO EJECUTADA"}
    retirada.giros.guardar_json(CARPETA / "medicion.json", salida)
    lineas = [f"CPU, validación. {len(filas)} de {len(pares)} pares completos. {len(personas)} giros humanos."]
    for radio, resultado in resumenes.items():
        med = [decimal(resultado["grupos"][n]["mediana_deg"], 2) for n in FUENTES]
        bajas = [resultado["grupos"][n]["debajo_del_p10_humano"] for n in FUENTES[1:]]
        delta = decimal(resultado["mediana_cambio_pareado_deg"], 2)
        intervalo = " a ".join(decimal(v, 2) for v in resultado["intervalo_95_mediana_pareada_deg"])
        lineas.append(f"Apoyo {radio} px. Medianas persona / con / sin {' / '.join(med)}°. "
                      f"Cambio pareado {delta}° [{intervalo}] y {bajas[0]} → {bajas[1]} bajo el P10 humano.")
    for f in salida["ventanas_incompletas"]:
        campo = f"alternativo_maximo_{PRINCIPAL}px_deg"
        valores = [decimal(f[f"{campo}_{n}"], 2) for n in FUENTES[1:]]
        lineas.append(f"Ventana de {f['radio_alternativo_px']} px por lado para {f['dibujo']}, "
                      f"{valores[0]}° → {valores[1]}° con apoyo de {PRINCIPAL} px. Fuera de la comparación principal.")
    lineas.append(f"Juez fijo {decimal(salida['exactitud_balanceada_juez_pct'], 2)} %. "
                  f"{salida['puntuaciones_reproducidas']} puntuaciones reproducidas.")
    lineas.append("Examen formal y revisión externa NO EJECUTADOS.")
    texto = "\n".join(lineas) + "\n"
    (CARPETA / "salida.txt").write_text(texto, encoding="utf8")
    print(texto, end="")


if __name__ == "__main__":
    main()
