"""Compara en CPU y validación los giros donde el límite conservó un punto."""

import csv
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import TemporaryDirectory

CARPETA = Path(__file__).resolve().parent
CON_LIMITE = CARPETA.parent / "prueba_limite_retiro_hexagono"
spec = spec_from_file_location("limite_retiro_hexagono", CON_LIMITE / "medir.py")
limite = module_from_spec(spec)
spec.loader.exec_module(limite)

retirada = limite.retirada
np = retirada.np
Image, ImageDraw = retirada.Image, retirada.ImageDraw
DOS_VECINOS, RETIRADA = retirada.PREVIA, retirada.NUEVA
tipografia = retirada.temporal.anterior.tipografia


def leer_csv(ruta):
    with ruta.open(encoding="utf8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def giros_en_grados(puntos):
    vectores = np.diff(puntos, axis=0)
    vectores = vectores[np.any(vectores != 0, axis=1)]
    a, b = vectores[:-1], vectores[1:]
    cruz = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    producto = (a * b).sum(axis=1)
    return np.degrees(np.arctan2(cruz, producto))


def medir_angulos(antes, despues, punto):
    con_punto = giros_en_grados(antes)
    sin_punto = giros_en_grados(despues)
    neto = (con_punto.sum() + 180) % 360 - 180
    neto_sin = (sin_punto.sum() + 180) % 360 - 180
    cambio_neto = (neto_sin - neto + 180) % 360 - 180
    local = giros_en_grados(antes[punto - 1:punto + 2])[0]
    return {"angulo_en_punto_deg": float(local),
            "giro_neto_con_punto_deg": float(neto),
            "giro_neto_sin_punto_deg": float(neto_sin),
            "cambio_giro_neto_deg": float(cambio_neto),
            "mayor_doblez_con_punto_deg": float(abs(con_punto).max()),
            "mayor_doblez_sin_punto_deg": float(abs(sin_punto).max()),
            "giro_acumulado_con_punto_deg": float(abs(con_punto).sum()),
            "giro_acumulado_sin_punto_deg": float(abs(sin_punto).sum())}


def comprobar_angulos():
    np.testing.assert_allclose(giros_en_grados([[0, 0], [1, 0], [1, 0], [1, 1], [2, 1]]), [90, -90])
    np.testing.assert_allclose(giros_en_grados([[0, 0], [1, 0], [2, 0]]), [0])
    antes = np.array([[0, 0], [1, 0], [2, 1], [3, 0], [4, 0]])
    medidas = medir_angulos(antes, np.delete(antes, 2, axis=0), 2)
    assert medidas["angulo_en_punto_deg"] == -90
    assert medidas["cambio_giro_neto_deg"] == 0
    assert medidas["giro_acumulado_con_punto_deg"] == 180
    assert medidas["giro_acumulado_sin_punto_deg"] == 0


def reproducir(meta, datos, registros, anterior, escala):
    versiones = {}
    for nombre, tope, carpeta in (("sin_limite", float("inf"), limite.ANTERIOR),
                                 ("con_limite", limite.LIMITE_PX, CON_LIMITE)):
        trazos, detalles = limite.aplicar(registros[DOS_VECINOS], escala, tope)
        guardados = leer_csv(carpeta / "puntos_retirados.csv")
        assert [{k: str(v) for k, v in detalle.items()} for detalle in detalles] == guardados
        registros[RETIRADA] = trazos
        with TemporaryDirectory(dir=CARPETA) as provisional:
            ruta = Path(provisional)
            validacion = retirada.validar(meta, datos, registros, anterior["validacion"], salida=ruta)
            puntajes = leer_csv(ruta / "por_trazo.csv")
            assert puntajes == leer_csv(carpeta / "por_trazo.csv")
        grupo = retirada.vecinos.leer_json(carpeta / "medicion.json")["validacion"]
        for campo in ("por_zona", "juez_total", "juez_hexagonos", "medidas_hexagonos"):
            assert validacion[campo][RETIRADA] == grupo[campo][RETIRADA]
        versiones[nombre] = {
            "detalles": {(f["dibujo"], f["trazo"]): f for f in detalles},
            "dibujos": datos[RETIRADA],
            "validacion": validacion,
        }
        print(f"{nombre}: {len(detalles)} retiradas y {len(puntajes)} puntuaciones reproducidas.", flush=True)
    return versiones


def reunir_casos(versiones, escala):
    con, sin = (versiones[k] for k in ("con_limite", "sin_limite"))
    seleccion_con, seleccion_sin = (v["detalles"] for v in (con, sin))
    assert seleccion_con.keys() <= seleccion_sin.keys()
    for clave in seleccion_con:
        assert seleccion_con[clave]["punto_retirado"] == seleccion_sin[clave]["punto_retirado"]
    excluidos = sorted(seleccion_sin.keys() - seleccion_con.keys(),
                       key=lambda k: -seleccion_sin[k]["desvio_px"])
    assert len(excluidos) == 6
    casos = []
    for dibujo, indice in excluidos:
        detalle = seleccion_sin[dibujo, indice]
        punto = detalle["punto_retirado"]
        dib_con, dib_sin = [[trazo[:, :2] * escala[dibujo] for trazo in v["dibujos"][dibujo]]
                            for v in (con, sin)]
        np.testing.assert_array_equal(np.delete(dib_con[indice], punto, axis=0), dib_sin[indice])
        antes = dib_con[indice]
        # Se toman los movimientos inmediatamente exteriores a los dos pasos afectados.
        # Si entre ellos hay posiciones quietas, se abarcan sin darles dirección.
        izquierda = np.flatnonzero(np.any(antes[:punto - 1] != antes[punto - 1], axis=1))
        derecha = np.flatnonzero(np.any(antes[punto + 2:] != antes[punto + 1], axis=1))
        assert izquierda.size and derecha.size
        inicio, fin = izquierda[-1], punto + 3 + derecha[0]
        ampliaciones = (antes[inicio:fin], dib_sin[indice][inicio:fin - 1])
        angulos = medir_angulos(*ampliaciones, punto - inicio)
        assert abs(angulos["cambio_giro_neto_deg"]) < 1e-9
        casos.append((detalle | angulos, (dib_con, dib_sin), ampliaciones, punto - inicio))
    return casos


def panel(trazos, centro, factor, ancho, alto, *, punto=None, retirado=False):
    sobremuestreo = 3
    imagen = Image.new("L", (ancho * sobremuestreo, alto * sobremuestreo), 248)
    lapiz = ImageDraw.Draw(imagen)
    for trazo in trazos:
        xy = ((trazo - centro) * factor + [ancho / 2, alto / 2]) * sobremuestreo
        lapiz.line(list(map(tuple, xy)), fill=35 if punto is None else 145,
                   width=4 if punto is None else 7, joint="curve")
        if punto is not None:
            indice, posicion = punto
            tramo = xy[indice - 1:indice + (1 if retirado else 2)]
            lapiz.line(list(map(tuple, tramo)), fill=26, width=11, joint="curve")
            for x, y in xy:
                lapiz.ellipse((x - 6, y - 6, x + 6, y + 6), fill=58)
            x, y = ((posicion - centro) * factor + [ancho / 2, alto / 2]) * sobremuestreo
            lapiz.ellipse((x - 16, y - 16, x + 16, y + 16), outline=65, width=4)
    return imagen.resize((ancho, alto), Image.Resampling.LANCZOS)


def lamina(casos, ampliar):
    margen, ancho, alto = 30, 275, 285
    if ampliar:
        extensiones = [np.ptp(local[0][punto - 1:punto + 2], axis=0) for _, _, local, punto in casos]
        mayor = np.maximum(np.max(extensiones, axis=0), 1e-9)
        factor = min(np.array([ancho - 96, alto - 96]) / mayor)
    else:
        extensiones = [np.ptp(np.concatenate(dibujos[0]), axis=0) for _, dibujos, _, _ in casos]
        mayor = np.max(extensiones, axis=0)
        assert np.all(mayor < 1024)
        ancho, alto = map(int, np.maximum([ancho, alto], np.ceil(mayor) + 26))
        factor = 1
    par, altura_fila = 2 * ancho + 12, alto + (90 if ampliar else 65)
    imagen = Image.new("L", (2 * margen + 2 * par + 24, 112 + 3 * altura_fila), 255)
    tinta = ImageDraw.Draw(imagen)
    grande, medio, texto = map(tipografia, (34, 21, 17))
    titulo = "Los seis giros ampliados" if ampliar else "Los seis dibujos completos, a escala 1:1"
    subtitulo = ("El anillo marca el punto en ambas versiones. El trazo oscuro une sus vecinos."
                 if ampliar else "Cada par muestra el mismo dibujo y usa la misma posición y escala.")
    tinta.text((margen, 22), titulo, font=grande, fill=24)
    tinta.text((margen, 70), subtitulo, font=medio, fill=62)
    for i, (detalle, dibujos, local, punto) in enumerate(casos):
        x = margen + i % 2 * (par + 24)
        y = 105 + i // 2 * altura_fila
        tinta.text((x, y), f"{detalle['dibujo']}   ·   Trazo {detalle['trazo'] + 1}", font=medio, fill=24)
        trazos = local[0][punto - 1:punto + 2] if ampliar else np.concatenate(dibujos[0])
        centro = (trazos.max(axis=0) + trazos.min(axis=0)) / 2
        assert np.all(np.ptp(trazos, axis=0) * factor < [ancho, alto])
        for j, etiqueta in enumerate(("Con el punto (límite de 0,5 px)", "Sin el punto (sin límite)")):
            xp = x + j * (ancho + 12)
            tinta.text((xp, y + 32), etiqueta, font=texto, fill=59)
            elementos = [local[j]] if ampliar else dibujos[j]
            marcador = (punto, local[0][punto]) if ampliar else None
            imagen.paste(panel(elementos, centro, factor, ancho, alto, punto=marcador, retirado=bool(j)),
                         (xp, y + 55))
        if ampliar:
            angulo = abs(detalle["angulo_en_punto_deg"])
            desvio = detalle["desvio_px"]
            nota = f"Doblez en el punto {angulo:.1f}°   ·   Recorte {desvio:.3f} px   ·   Ampliación {factor:.1f}×"
            tinta.text((x, y + 346), nota.replace(".", ","), font=texto, fill=59)
    imagen.save(CARPETA / ("giros_ampliados.png" if ampliar else "dibujos_completos.png"))


def main():
    comprobar_angulos()
    meta, datos, registros, previos, anterior = retirada.cargar_control()
    assert all(d["grupo"] == retirada.temporal.GRUPO for d in meta["dibujos"])
    escala = {d["clave"]: d["escala"] for d in meta["dibujos"]}
    registros[DOS_VECINOS] = list(previos.values())
    versiones = reproducir(meta, datos, registros, anterior, escala)
    casos = reunir_casos(versiones, escala)
    filas = [detalle for detalle, *_ in casos]
    lamina(casos, ampliar=False)
    lamina(casos, ampliar=True)
    with (CARPETA / "angulos.csv").open("w", encoding="utf8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)

    resultados = {}
    for nombre, version in versiones.items():
        v = version["validacion"]
        giros = v["por_zona"][RETIRADA]["zonas"]["giros"]
        resultados[nombre] = {"pasos_cortos_en_giros": giros["cortos"], "pasos_en_giros": giros["pasos"],
                              "exactitud_balanceada_juez_pct": v["juez_total"][RETIRADA]["exactitud_balanceada_pct"],
                              "exactitud_balanceada_hexagonos_pct": v["juez_hexagonos"][RETIRADA]["exactitud_balanceada_pct"],
                              "puntuaciones_reproducidas": v["puntuaciones_reproducidas"]}
    assert (resultados["con_limite"]["pasos_cortos_en_giros"]
            - resultados["sin_limite"]["pasos_cortos_en_giros"]
            == sum(f["pasos_cortos_retirados"] for f in filas))
    resumen = {"particion": retirada.temporal.GRUPO, "dispositivo": "cpu",
               "validacion": resultados, "casos": filas,
               "prueba_geometrica": "APROBADA",
               "examen_formal": "NO EJECUTADO", "revision_externa": "NO EJECUTADA"}
    retirada.giros.guardar_json(CARPETA / "medicion.json", resumen)
    salida = ["CPU, validación. Prueba geométrica APROBADA."]
    for nombre, r in resultados.items():
        salida.append(f"{nombre}: {r['puntuaciones_reproducidas']} puntuaciones reproducidas, "
                      f"juez {r['exactitud_balanceada_juez_pct']:.2f} %, "
                      f"{r['pasos_cortos_en_giros']} de {r['pasos_en_giros']} pasos cortos en giros.")
    salida.append("Dibujo   Trazo    Doblez retirado   Giro neto       Giro acumulado")
    for f in filas:
        salida.append(f"{f['dibujo']}   {f['trazo'] + 1:>5}   {f['angulo_en_punto_deg']:>13.2f}°  "
                      f"{f['giro_neto_con_punto_deg']:>10.2f}°  "
                      f"{f['giro_acumulado_con_punto_deg']:>10.2f}° → {f['giro_acumulado_sin_punto_deg']:.2f}°")
    salida.append("Examen formal NO EJECUTADO. Revisión externa NO EJECUTADA.")
    texto = "\n".join(salida) + "\n"
    (CARPETA / "salida.txt").write_text(texto, encoding="utf8")
    print(texto, end="")


if __name__ == "__main__":
    main()
