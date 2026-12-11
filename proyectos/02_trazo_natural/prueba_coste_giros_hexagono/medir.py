"""Prueba pesos locales para los pasos cortos del hexágono en validación."""

import argparse
import csv
from functools import partial
import importlib.util
import json
import os
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
from PIL import Image, ImageDraw

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_zonas_hexagonos"
spec = importlib.util.spec_from_file_location("zonas_hexagonos", ANTERIOR / "medir.py")
zonas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(zonas)
gradual, temporal, control = zonas.gradual, zonas.temporal, zonas.control
ampliar = zonas.cubica.intervalos.bidireccional.ampliar_candidatos
BASE = zonas.cubica.BASE
PESOS = {"giros_32": 32, "giros_64": 64}
ROTULOS = {"personas": "Personas", BASE: "Control 64/16", "giros_32": "Peso 32", "giros_64": "Peso 64"}
GIRO = zonas.ZONAS.index("giros")
CORTES = np.array([0.9, 1, 1.1, 4.9, 5, 5.1]) - zonas.TOL
DIAGNOSTICOS = ("solo_piso_1_px", "solo_piso_5_px_fuera_de_giros", "ambos_pisos")


def puntos_moviles(giros, vecinos):
    moviles = np.r_[False, giros] | np.r_[giros, False]
    moviles[[0, -1]] = False
    for _ in range(vecinos):
        anteriores = moviles.copy()
        moviles[1:] |= anteriores[:-1]
        moviles[:-1] |= anteriores[1:]
        moviles[[0, -1]] = False
    return moviles


def candidatos_giros(original, base, mezcla, fijo, escala, giros, vecinos, *, divisiones=8):
    corte = len(giros)
    moviles = puntos_moviles(giros, vecinos)
    puntos_nuevos = int(moviles.sum() - puntos_moviles(giros, 0).sum())
    tiempos = np.linspace(base[:corte + 1, 2], mezcla[:corte + 1, 2], control.OPCIONES, axis=1)
    tiempos = np.column_stack((tiempos, ampliar(original, tiempos[:, [0, -1]], escala, divisiones=divisiones)))
    posiciones = np.stack([np.interp(tiempos, original[:, 2], eje) for eje in original[:, :2].T], axis=-1)
    desplazamiento = np.linalg.norm(posiciones - mezcla[:corte + 1, None, :2], axis=-1) * escala
    coincide = np.all(posiciones == fijo[:corte + 1, None, :2], axis=-1)
    permitida = (desplazamiento <= gradual.TOPE) & (moviles[:, None] | coincide)
    return tiempos, posiciones, desplazamiento, permitida, moviles, puntos_nuevos


def aristas_movimiento(tiempos, posiciones, escala, i):
    distancia = np.linalg.norm(posiciones[i, None] - posiciones[i - 1, :, None], axis=-1) * escala
    sigue = tiempos[i, None] > tiempos[i - 1, :, None]
    return distancia, sigue & (distancia > 0)


def pisos_del_control(pasos, giros):
    pisos = np.where(pasos >= 1 - zonas.TOL, 1 - zonas.TOL, 0.0)
    pisos[(pasos >= 5 - zonas.TOL) & ~giros] = 5 - zonas.TOL
    return pisos


def ajustar_giros(original, base, mezcla, fijo, escala, giros, pisos=None, ampliar_giro=False):
    corte = temporal.fin_del_movimiento(base)
    assert 0 < corte < control.MAX_PUNTOS and not np.any(giros[corte:])
    giros = giros[:corte]
    tiempos, posiciones, desplazamiento, permitida, moviles, puntos_nuevos = candidatos_giros(
        original, base, mezcla, fijo, escala, giros, ampliar_giro)
    local = np.where(permitida, (desplazamiento / gradual.TOPE) ** 2, np.inf)

    # El peso 16 comprueba que se pueda reconstruir el control con los puntos fijados.
    pesos = np.array([16, *PESOS.values()])[:, None, None]
    opciones = np.arange(tiempos.shape[1])
    variantes = np.arange(len(pesos))[:, None]
    anterior = np.empty((corte + 1, len(pesos), len(opciones)), dtype=np.intp)
    coste = np.broadcast_to(local[0], anterior.shape[1:])
    if pisos is not None:
        pisos_diagnostico = np.stack((np.minimum(pisos, 1 - zonas.TOL), np.where(pisos > 1, pisos, 0), pisos))
        minimo_cortos = np.broadcast_to(np.where(permitida[0], 0, np.inf), (len(DIAGNOSTICOS), len(opciones)))
    for i, giro in enumerate(giros, start=1):
        distancia, aristas_validas = aristas_movimiento(tiempos, posiciones, escala, i)
        subpixel, corto = gradual.separar_grupos(distancia)
        penalizacion = 64 * subpixel + (pesos if giro else 16) * corto
        if pisos is not None:
            # Este cálculo cuenta solo los pasos cortos en giros, sin el resto del coste.
            elegibles = aristas_validas & (distancia >= pisos_diagnostico[:, i - 1, None, None])
            minimo_cortos = np.where(elegibles, minimo_cortos[:, :, None] + (corto if giro else 0), np.inf).min(axis=1)
            minimo_cortos[:, ~permitida[i]] = np.inf
            aristas_validas &= distancia >= pisos[i - 1]
        total = np.where(aristas_validas, coste[:, :, None] + penalizacion, np.inf)
        anterior[i] = total.argmin(axis=1)
        coste = local[i] + total[variantes, anterior[i], opciones]

    elecciones = np.empty(anterior.shape[:2], dtype=np.intp)
    elecciones[corte] = coste.argmin(axis=1)
    columnas = variantes[:, 0]
    assert np.all(np.isfinite(coste[columnas, elecciones[corte]]))
    for i in range(corte, 0, -1):
        elecciones[i - 1] = anterior[i, columnas, elecciones[i]]

    filas = np.arange(corte + 1)
    trazos = {}
    for nombre, eleccion in zip((BASE, *PESOS), elecciones.T, strict=True):
        trazo = fijo.copy()
        trazo[:corte + 1, :2] = posiciones[filas, eleccion]
        assert np.all(np.diff(tiempos[filas, eleccion]) > 0)
        assert np.array_equal(trazo[:corte + 1][~moviles], fijo[:corte + 1][~moviles])
        assert np.array_equal(trazo[corte:], fijo[corte:])
        assert np.array_equal(trazo[:, 2], fijo[:, 2])
        maximo = float(desplazamiento[filas, eleccion].max())
        assert maximo <= gradual.TOPE
        if nombre == BASE:
            assert np.array_equal(trazo, fijo), "El peso de control no reprodujo las posiciones."
        else:
            trazos[nombre] = trazo, maximo
    minimos = {}
    if pisos is not None:
        valores = minimo_cortos.min(axis=1)
        assert np.all(np.isfinite(valores))
        minimos = dict(zip(DIAGNOSTICOS, valores.astype(int).tolist(), strict=True))
    return trazos, minimos, puntos_nuevos


def preparar(meta, datos, registros, restringir=False, ampliar_giro=False):
    for nombre in PESOS:
        datos[nombre] = datos[BASE].copy()
        registros[nombre] = []
    escalas = {f["clave"]: f["escala"] for f in meta["dibujos"]}
    verificacion = {"trazos_hexagono_mano": len(registros[BASE]), "puntos_movidos": dict.fromkeys(PESOS, 0),
                    "trazos_modificados": dict.fromkeys(PESOS, 0), "maximo_desde_mezcla_px": dict.fromkeys(PESOS, 0.0)}
    if restringir:
        verificacion["pasos_protegidos"] = {"al_menos_1_px": 0, "al_menos_5_px_fuera_de_giros": 0}
        verificacion["minimo_pasos_cortos_en_giros"] = dict.fromkeys(DIAGNOSTICOS, 0)
    if ampliar_giro:
        verificacion["puntos_habilitados"] = 0
        verificacion["trazos_con_puntos_habilitados"] = 0
    with np.load(temporal.NIVEL_2 / "dibujos.npz") as archivo:
        for clave, indice, fijo, pasos, etiquetas in registros[BASE]:
            if indice == 0:
                originales = temporal.anterior.dividir_dibujo(archivo[clave])
                for nombre in PESOS:
                    datos[nombre][clave] = list(datos[BASE][clave])
            giros = etiquetas["principal"] == GIRO
            base, mezcla = (datos[n][clave][indice] for n in (control.BASE, control.MEZCLA))
            pisos = None
            if restringir:
                pisos = pisos_del_control(pasos, giros)
                protegidos_1 = pisos > 0
                protegidos_5 = pisos > 1
                verificacion["pasos_protegidos"]["al_menos_1_px"] += int(protegidos_1.sum())
                verificacion["pasos_protegidos"]["al_menos_5_px_fuera_de_giros"] += int(protegidos_5.sum())
            trazos, minimos, puntos_nuevos = ajustar_giros(originales[indice], base, mezcla, fijo, escalas[clave],
                                                          giros, pisos, ampliar_giro)
            if ampliar_giro:
                verificacion["puntos_habilitados"] += puntos_nuevos
                verificacion["trazos_con_puntos_habilitados"] += int(puntos_nuevos > 0)
            if restringir:
                cortos_control = int(gradual.separar_grupos(pasos[giros])[1].sum())
                piso_por_separado = max(minimos["solo_piso_1_px"], minimos["solo_piso_5_px_fuera_de_giros"])
                assert 0 <= piso_por_separado <= minimos["ambos_pisos"] <= cortos_control
                for modo, minimo in minimos.items():
                    verificacion["minimo_pasos_cortos_en_giros"][modo] += minimo
            for nombre, (trazo, maximo) in trazos.items():
                cambiados = np.any(trazo != fijo, axis=1)
                nuevos_pasos = gradual.distancias(trazo, escalas[clave])
                if restringir:
                    assert np.all(nuevos_pasos[protegidos_1] >= 1 - zonas.TOL)
                    assert np.all(nuevos_pasos[protegidos_5] >= 5 - zonas.TOL)
                    assert minimos["ambos_pisos"] <= gradual.separar_grupos(nuevos_pasos[giros])[1].sum()
                assert np.array_equal(nuevos_pasos == 0, pasos == 0)
                intactos = ~(cambiados[:-1] | cambiados[1:])
                assert np.array_equal(nuevos_pasos[intactos], pasos[intactos])
                datos[nombre][clave][indice] = trazo
                registros[nombre].append((clave, indice, trazo, nuevos_pasos, etiquetas))
                verificacion["puntos_movidos"][nombre] += int(cambiados.sum())
                verificacion["trazos_modificados"][nombre] += int(cambiados.any())
                maximos = verificacion["maximo_desde_mezcla_px"]
                maximos[nombre] = max(maximos[nombre], maximo)
    return verificacion


def contar(pasos):
    total = zonas.contar(pasos)
    total["subpixel"] = int(gradual.separar_grupos(pasos)[0].sum())
    grupos = np.searchsorted(CORTES, pasos[pasos > 0], side="right")
    total["bandas_en_los_umbrales"] = np.bincount(grupos, minlength=len(CORTES) + 1)[1:-1].tolist()
    return total


def medir_zonas(registros, *, variantes=PESOS):
    tabla = {}
    for fuente, trazos in registros.items():
        pasos = np.concatenate([r[3] for r in trazos])
        etiquetas = np.concatenate([r[4]["principal"] for r in trazos])
        por_zona = {nombre: contar(pasos[etiquetas == i]) for i, nombre in enumerate(zonas.ZONAS)}
        tabla[fuente] = {"zonas": por_zona, "total": contar(pasos)}
        for campo in ("pasos", "cortos", "subpixel"):
            assert tabla[fuente]["total"][campo] == sum(c[campo] for c in por_zona.values())
    humanos = tabla["personas"]["zonas"]
    for fuente in (BASE, *variantes):
        exceso = {}
        for nombre, c in tabla[fuente]["zonas"].items():
            tasa_humana = humanos[nombre]["cortos_pct"] or 0
            exceso[nombre] = c["cortos"] - tasa_humana * c["pasos"] / 100
        tabla[fuente]["exceso_por_zona"] = exceso
    return tabla


def intervalo_pareado(antes, despues):
    por_dibujo = {}
    for viejo, nuevo in zip(antes, despues, strict=True):
        assert viejo[:2] == nuevo[:2]
        giros = viejo[4]["principal"] == GIRO
        cortos = [int(gradual.separar_grupos(r[3][giros])[1].sum()) for r in (viejo, nuevo)]
        por_dibujo.setdefault(viejo[0], np.zeros(2, dtype=int))
        por_dibujo[viejo[0]] += [cortos[1] - cortos[0], int(giros.sum())]
    diferencias, totales = np.array(list(por_dibujo.values())).T
    replicas = np.random.default_rng(62119).integers(len(totales), size=(10000, len(totales)))
    denominadores = totales[replicas].sum(axis=1)
    assert np.all(denominadores > 0)
    return np.quantile(100 * diferencias[replicas].sum(axis=1) / denominadores, [.025, .975]).tolist()


def transiciones(antes, despues):
    grupos = []
    for trazos in (antes, despues):
        pasos = np.concatenate([r[3] for r in trazos])
        grupo = 1 + np.searchsorted([1 - zonas.TOL, 5 - zonas.TOL], pasos, side="right")
        grupo[pasos == 0] = 0
        grupos.append(grupo)
    etiquetas = np.concatenate([r[4]["principal"] for r in antes])
    cruces = 4 * grupos[0] + grupos[1]
    return {nombre: np.bincount(cruces[etiquetas == i], minlength=16).reshape(4, 4).tolist()
            for i, nombre in enumerate(zonas.ZONAS)}


def verificar_juez(meta, prob, y, ids, carpeta, *, variantes=PESOS):
    ruta = carpeta / "por_trazo.csv"
    control.cuadricula.guardar_probabilidades(meta, prob, y, ids, ruta)
    campos = ("dibujo", "trazo_en_muestra", "figura", "origen", control.BASE, BASE)
    with (ANTERIOR / "por_trazo.csv").open(encoding="utf8", newline="") as a, ruta.open(encoding="utf8", newline="") as b:
        for antes, ahora in zip(csv.DictReader(a), csv.DictReader(b), strict=True):
            assert all(antes[campo] == ahora[campo] for campo in campos)
            if ahora["figura"] != "hexagon" or ahora["origen"] == "persona":
                assert all(ahora[nombre] == ahora[BASE] for nombre in variantes)


def evaluar(tabla, medidas_hex, juez, registros, restringir=False, *, variantes=PESOS):
    base = tabla[BASE]
    evaluacion = {}
    for nombre in variantes:
        nuevo = tabla[nombre]
        intervalo = intervalo_pareado(registros[BASE], registros[nombre])
        pruebas = {
            "menos_pasos_cortos_en_giros": intervalo[1] < 0,
            "menos_exceso_en_hexagono": sum(nuevo["exceso_por_zona"].values()) < sum(base["exceso_por_zona"].values()),
            "sin_mas_subpixel": (nuevo["total"]["subpixel"] <= base["total"]["subpixel"]
                                 and nuevo["zonas"]["giros"]["subpixel"] <= base["zonas"]["giros"]["subpixel"]),
            "sin_mas_exceso_fuera_de_giros": all(
                max(0, nuevo["exceso_por_zona"][z]) <= max(0, base["exceso_por_zona"][z])
                for z in zonas.ZONAS if z != "giros"),
            "frenado": (medidas_hex[nombre]["distancia_ks_a_personas_de_validacion"][gradual.FRENADO]
                        <= medidas_hex[BASE]["distancia_ks_a_personas_de_validacion"][gradual.FRENADO]),
            "forma": medidas_hex[nombre]["forma_error_medio_pct"] <= medidas_hex[BASE]["forma_error_medio_pct"] + .005,
            "juez_fijo": juez[nombre]["exactitud_balanceada_pct"] <= min(60, juez[BASE]["exactitud_balanceada_pct"] + 1),
        }
        if restringir:
            pruebas["giros_mas_cerca_de_personas"] = (abs(nuevo["exceso_por_zona"]["giros"])
                                                     < abs(base["exceso_por_zona"]["giros"]))
        evaluacion[nombre] = {"cambio_en_giros_intervalo_95_pp": intervalo, "pruebas": pruebas,
                              "proponer_examen": all(pruebas.values())}
    return evaluacion


def hojas(meta, datos, registros, elegido, carpeta, restringir, ampliar_giro=False, *,
          variantes=PESOS, rotulos=ROTULOS, titulo_extra=None, semilla=None, referencia_comparacion=BASE):
    receta = temporal.anterior.cargar(temporal.PROYECTO / "prueba_grabacion_5px" / "repetir_nivel_2.py",
                                     "hojas_giros_hexagono")
    if semilla is None:
        semilla = 48191 if ampliar_giro else (39172 if restringir else 19285)
    rng = np.random.default_rng(semilla)
    filas = []
    for origen in ("persona", "mano"):
        candidatas = [f for f in meta["dibujos"] if f["categoria"] == "hexagon" and f["origen"] == origen]
        filas.extend(candidatas[i] for i in rng.choice(len(candidatas), 12, replace=False))
    filas = [filas[i] for i in rng.permutation(len(filas))]
    celdas = [(None, datos[elegido][f["clave"]]) for f in filas]
    ids = list(range(1, len(filas) + 1))
    receta.hoja_gris(celdas, carpeta / "hoja_a_ciegas.png", tam=170, rotulos=[str(i) for i in ids])
    receta.hoja_gris(celdas, carpeta / "hoja_rotulada.png", tam=170,
                    rotulos=[f"{i} · {f['origen'].capitalize()}" for i, f in zip(ids, filas, strict=True)])
    clave = {i: {k: f[k] for k in ("origen", "clave")} for i, f in zip(ids, filas, strict=True)}
    guardar_json(carpeta / "clave.json", clave)

    nombres = (BASE, *variantes)
    registros_por_trazo = {n: {(r[0], r[1]): r for r in registros[n]} for n in nombres}
    candidatas = [r for r in registros[referencia_comparacion]
                  if len(datos[referencia_comparacion][r[0]]) == 1 and (r[4]["principal"] == GIRO).any()]
    def cambio_cortos(r):
        zona = r[4]["principal"] == GIRO if restringir else slice(None)
        despues = registros_por_trazo[elegido][r[:2]][3][zona]
        return contar(despues)["cortos"] - contar(r[3][zona])["cortos"], r[0]

    cambios = sorted(candidatas, key=cambio_cortos)
    ejemplos = [cambios[0], cambios[len(cambios) // 2]]
    descripciones = ("Mayor reducción", "Cambio mediano")
    if restringir and all(cambio_cortos(r)[0] == 0 for r in cambios):
        conteos = {r[:2]: gradual.separar_grupos(r[3][r[4]["principal"] == GIRO])[1].sum() for r in candidatas}
        ordenadas = sorted(candidatas, key=lambda r: (conteos[r[:2]], r[0]))
        con_cortos = [r for r in ordenadas if conteos[r[:2]] > 0] or ordenadas
        ejemplos = [ordenadas[-1], con_cortos[len(con_cortos) // 2]]
        descripciones = ("Más pasos cortos en giros", "Conteo intermedio")
    imagen = Image.new("L", (1060, 755), 255)
    lapiz = ImageDraw.Draw(imagen)
    grande, media, chica = map(temporal.anterior.tipografia, (36, 24, 19))
    titulo = "Distancias mínimas en el hexágono" if restringir else "Pasos cortos en los giros del hexágono"
    if ampliar_giro:
        titulo = "Un punto móvil más a cada lado del giro"
    lapiz.text((34, 24), titulo_extra or titulo, fill=24, font=grande)
    lapiz.text((34, 75), "En giros, la línea gruesa marca pasos de 1 a menos de 5 px. El círculo marca pasos menores de 1 px.",
               fill=57, font=chica)
    columnas = 530 + 320 * (np.arange(len(nombres)) - (len(nombres) - 1) / 2)
    for x, n in zip(columnas, nombres, strict=True):
        lapiz.text((x, 128), rotulos[n], anchor="mt", fill=24, font=media)
    for fila, (ejemplo, descripcion) in enumerate(zip(ejemplos, descripciones, strict=True)):
        trazos = [registros_por_trazo[n][ejemplo[:2]] for n in nombres]
        puntos = np.concatenate([r[2][:, :2] for r in trazos])
        centro = (puntos.min(axis=0) + puntos.max(axis=0)) / 2
        zoom = 175 / np.ptp(puntos, axis=0).max()
        y = 280 + fila * 274
        lapiz.text((34, y - 109), descripcion, fill=57, font=chica)
        for x, (_, _, trazo, pasos, etiquetas) in zip(columnas, trazos, strict=True):
            muestra = (trazo[:, :2] - centro) * zoom + [x, y]
            subpixel, cortos = gradual.separar_grupos(pasos)
            giros = etiquetas["principal"] == GIRO
            en_giro = cortos & giros
            lapiz.line(list(map(tuple, muestra)), fill=137, width=2)
            for i in np.flatnonzero(en_giro):
                lapiz.line(list(map(tuple, muestra[i:i + 2])), fill=15, width=5)
            for px, py in muestra:
                lapiz.ellipse((px - 1, py - 1, px + 1, py + 1), fill=68)
            for px, py in (muestra[:-1][subpixel & giros] + muestra[1:][subpixel & giros]) / 2:
                lapiz.ellipse((px - 4, py - 4, px + 4, py + 4), outline=20, width=1)
            lapiz.text((x, y + 106), f"{en_giro.sum()} de 1 a <5 px · {(subpixel & giros).sum()} de <1 px",
                       fill=57, anchor="mt", font=chica)
    imagen.save(carpeta / "comparacion.png")
    return [r[0] for r in ejemplos]


def guardar_json(ruta, contenido):
    ruta.write_text(json.dumps(contenido, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def main(restringir=False, ampliar_giro=False):
    carpeta_pisos = CARPETA.parent / "prueba_pisos_giros_hexagono"
    carpeta = carpeta_pisos if restringir else CARPETA
    if ampliar_giro:
        carpeta = CARPETA.parent / "prueba_ampliacion_giros_hexagono"
    temporal.torch.set_num_threads(4)
    meta, validacion = temporal.leer_validacion()
    ajustar = partial(gradual.ajustar, ampliar_candidatos=ampliar,
                      variantes=zonas.VARIANTES, calcular_coste=zonas.cubica.coste)
    datos, _, integridad = gradual.preparar(meta, validacion, ajustar, zonas.VARIANTES)
    anteriores, conteos = zonas.reunir_hexagonos(meta, datos)
    registros = {n: anteriores[n] for n in ("personas", BASE)}
    verificacion = preparar(meta, datos, registros, restringir, ampliar_giro)
    datos = {nombre: datos[nombre] for nombre in (control.BASE, BASE, *PESOS)}
    tabla = medir_zonas(registros)
    previo = json.loads((ANTERIOR / "medicion.json").read_text(encoding="utf8"))
    assert integridad == previo["verificacion"] and conteos == previo["dibujos_hexagonos"]
    for n in ("personas", BASE):
        for z in zonas.ZONAS:
            vieja = previo["mediciones"]["principal"][n]["zonas"][z]
            assert all(tabla[n]["zonas"][z][k] == valor for k, valor in vieja.items())

    comparar_juez = True
    if ampliar_giro:
        texto_pisos = (carpeta_pisos / "medicion.json").read_text(encoding="utf8")
        anterior = json.loads(texto_pisos)["verificacion_variantes"]
        minimos = verificacion["minimo_pasos_cortos_en_giros"]
        previos = anterior["minimo_pasos_cortos_en_giros"]
        assert verificacion["pasos_protegidos"] == anterior["pasos_protegidos"]
        assert all(minimos[modo] <= previos[modo] for modo in DIAGNOSTICOS)
        verificacion["minimos_de_la_zona_anterior"] = previos
        comparar_juez = minimos["ambos_pisos"] < previos["ambos_pisos"]
        print(f"Mínimo con ambos pisos: {previos['ambos_pisos']} → {minimos['ambos_pisos']} pasos.", flush=True)

    juez = juez_hex = medidas_hex = medidas_total = epoca = None
    evaluacion = {}
    puntuaciones = 0
    if comparar_juez:
        examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "examen_t07_giros")
        prob, y, ids, epoca = temporal.pasar_juez(examen, meta, datos)
        verificar_juez(meta, prob, y, ids, carpeta)
        juez = control.cuadricula.comparar(prob, y, ids, BASE)
        puntuaciones = len(y)
        assert epoca == previo["juez_fijo"]["epoca"] and puntuaciones == previo["juez_fijo"]["trazos"]
        assert juez[BASE]["exactitud_balanceada_pct"] == previo["juez_fijo"]["exactitud_balanceada_pct"][BASE]
        mascara_hex = np.array([meta["dibujos"][i]["categoria"] == "hexagon" for i in ids])
        juez_hex = control.cuadricula.comparar({n: v[mascara_hex] for n, v in prob.items()}, y[mascara_hex],
                                               ids[mascara_hex], BASE)
        meta_hex = {"dibujos": [f for f in meta["dibujos"] if f["categoria"] == "hexagon"]}
        medidas_hex = temporal.medidas_independientes(examen, meta_hex, datos)
        medidas_total = temporal.medidas_independientes(examen, meta, datos)
        evaluacion = evaluar(tabla, medidas_hex, juez, registros, restringir)
    distancia = abs if restringir else partial(max, 0)
    elegido = min(PESOS, key=lambda n: (-sum(evaluacion[n]["pruebas"].values()) if comparar_juez else 0,
                                       distancia(tabla[n]["exceso_por_zona"]["giros"]), PESOS[n]))
    ejemplos = hojas(meta, datos, registros, elegido, carpeta, restringir, ampliar_giro)
    cruces = {n: transiciones(registros[BASE], registros[n]) for n in PESOS}
    if restringir:
        for por_zona in cruces.values():
            for zona, matriz in por_zona.items():
                assert matriz[2][1] == matriz[3][1] == 0
                if zona != "giros":
                    assert matriz[3][2] == 0
    guardar_json(carpeta / "medicion.json", {
        "particion": temporal.GRUPO, "dispositivo": "cpu", "dibujos_hexagonos": conteos,
        "dibujos_validacion": len(meta["dibujos"]), "puntuaciones_reproducidas": puntuaciones, "epoca_juez_fijo": epoca,
        "limites_de_bandas_px_con_tolerancia": CORTES.tolist(), "integridad_control": integridad,
        "verificacion_variantes": verificacion, "por_zona": tabla, "juez_total": juez, "juez_hexagonos": juez_hex,
        "medidas_hexagonos": medidas_hex, "medidas_todas": medidas_total, "evaluacion": evaluacion,
        "grupos_filas_control_columnas_variante": ["pausas", "menos_de_1_px", "de_1_a_menos_de_5_px", "desde_5_px"],
        "transiciones_por_zona": cruces,
        "variante_visualizada": elegido, "ejemplos_emparejados": ejemplos,
    })
    resumen = [f"CPU, validación. {puntuaciones} puntuaciones de control reproducidas. Juez fijo: época {epoca}."
               if comparar_juez else "CPU, validación. Forma, frenado y juez fijo NO EJECUTADOS."]
    if restringir:
        protegidos = verificacion["pasos_protegidos"]
        resumen.append(f"Por variante: {protegidos['al_menos_1_px']} pasos protegidos por el piso de 1 px, "
                       f"{protegidos['al_menos_5_px_fuera_de_giros']} por el de 5 px fuera de giros, sin cruces prohibidos.")
        minimos = verificacion["minimo_pasos_cortos_en_giros"]
        resumen.append(f"Mínimos viables de pasos cortos en giros: {minimos['solo_piso_1_px']} con el piso de 1 px, "
                       f"{minimos['solo_piso_5_px_fuera_de_giros']} con el de 5 px y {minimos['ambos_pisos']} con ambos.")
    if ampliar_giro:
        resumen.append(f"Puntos habilitados: {verificacion['puntos_habilitados']} en "
                       f"{verificacion['trazos_con_puntos_habilitados']} trazos.")
    for n, medicion in tabla.items():
        resumen.append(f"{ROTULOS[n]}: {medicion['total']['cortos_pct']:.4f} % de pasos de 1 a <5 px en hexágonos, "
                       f"{medicion['total']['subpixel']} pasos positivos <1 px.")
        for zona, conteo in medicion["zonas"].items():
            resumen.append(f"  {zona}: {conteo['cortos']}/{conteo['pasos']} de 1 a <5 px, "
                           f"{conteo['subpixel']} de <1 px.")
        if comparar_juez and n != "personas":
            m = medidas_hex[n]
            resumen.append(f"  Hexágonos: frenado KS {m['distancia_ks_a_personas_de_validacion'][gradual.FRENADO]:.6f}, "
                           f"forma {m['forma_error_medio_pct']:.6f} %, juez {juez_hex[n]['exactitud_balanceada_pct']:.4f} %. "
                           f"Juez total {juez[n]['exactitud_balanceada_pct']:.4f} %.")
        if n in evaluacion:
            e = evaluacion[n]
            resumen.append(f"  Intervalo del 95 % del cambio en giros: {e['cambio_en_giros_intervalo_95_pp']}. "
                           f"Proponer examen: {e['proponer_examen']}.")
            resumen.append("  " + ", ".join(f"{prueba}={pasa}" for prueba, pasa in e["pruebas"].items()))
    resumen.append("Examen formal y revisión externa NO EJECUTADOS.")
    salida = "\n".join(resumen) + "\n"
    (carpeta / "salida.txt").write_text(salida, encoding="utf8")
    print(salida, end="")


if __name__ == "__main__":
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--restringir", action="store_true", help="Aplica pisos de 1 y 5 px por paso y guarda aparte.")
    argumentos.add_argument("--ampliar-giro", action="store_true", help="Habilita un punto adicional por lado del giro.")
    opciones = argumentos.parse_args()
    if opciones.ampliar_giro and not opciones.restringir:
        argumentos.error("--ampliar-giro requiere --restringir")
    main(opciones.restringir, opciones.ampliar_giro)
