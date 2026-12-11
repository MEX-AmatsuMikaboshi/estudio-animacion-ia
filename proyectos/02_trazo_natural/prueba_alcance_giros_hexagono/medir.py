"""Mide qué pasos cortos se pueden alargar sin perder un recorrido completo."""

import csv
from functools import partial
import importlib.util
from itertools import product
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CARPETA = Path(__file__).resolve().parent
PROYECTO = CARPETA.parent
spec = importlib.util.spec_from_file_location("coste_giros", PROYECTO / "prueba_coste_giros_hexagono" / "medir.py")
giros_locales = importlib.util.module_from_spec(spec)
spec.loader.exec_module(giros_locales)

zonas = giros_locales.zonas
gradual, temporal, control = giros_locales.gradual, giros_locales.temporal, giros_locales.control
UMBRAL = 5 - zonas.TOL
MODOS = (*giros_locales.DIAGNOSTICOS, "sin_pisos")


def alcance(distancias, aristas, cortos, permitida):
    """Los costes finitos marcan candidatos alcanzables desde cada extremo."""
    prefijos = np.full(permitida.shape, np.inf)
    sufijos = np.full(permitida.shape, np.inf)
    prefijos[0, permitida[0]] = 0
    sufijos[-1, permitida[-1]] = 0
    for i in range(len(aristas)):
        coste = prefijos[i, :, None] + cortos[i]
        prefijos[i + 1] = np.where(aristas[i], coste, np.inf).min(axis=0)
    for i in range(len(aristas) - 1, -1, -1):
        coste = cortos[i] + sufijos[i + 1, None, :]
        sufijos[i] = np.where(aristas[i], coste, np.inf).min(axis=1)

    minimo = prefijos[-1].min()
    assert np.isfinite(minimo) and minimo == sufijos[0].min()
    costes = np.where(aristas, prefijos[:-1, :, None] + cortos + sufijos[1:, None, :], np.inf)
    assert np.all(costes.min(axis=(1, 2)) == minimo)
    maximos = np.where(np.isfinite(costes), distancias, -np.inf).max(axis=(1, 2))
    minimos_al_alargar = np.where(distancias >= UMBRAL, costes, np.inf).min(axis=(1, 2))
    return int(minimo), maximos, minimos_al_alargar, prefijos, sufijos


def recuperar(i, mascara, aristas, cortos, prefijos, sufijos):
    """Reconstruye un recorrido con el menor número de pasos cortos dado ese paso."""
    costes = np.where(aristas[i] & mascara, prefijos[i, :, None] + cortos[i] + sufijos[i + 1, None, :], np.inf)
    assert np.isfinite(costes.min())
    eleccion = np.full(len(aristas) + 1, -1, dtype=int)
    eleccion[i:i + 2] = np.unravel_index(costes.argmin(), costes.shape)
    for j in range(i - 1, -1, -1):
        siguiente = eleccion[j + 1]
        coste = prefijos[j] + cortos[j, :, siguiente]
        eleccion[j] = np.where(aristas[j, :, siguiente], coste, np.inf).argmin()
    for j in range(i + 1, len(aristas)):
        previo = eleccion[j]
        coste = cortos[j, previo] + sufijos[j + 1]
        eleccion[j + 1] = np.where(aristas[j, previo], coste, np.inf).argmin()
    indices = np.arange(len(aristas)), eleccion[:-1], eleccion[1:]
    assert np.all(aristas[indices]) and cortos[indices].sum() == costes.min()
    return eleccion


def comprobar_por_enumeracion():
    distancias = np.array([[[2, 3], [9, 9]], [[6, 2], [8, 3]], [[2, 9], [6, 9]]], dtype=float)
    permitida = np.array([[1, 0], [1, 1], [1, 1], [1, 0]], dtype=bool)
    aristas = permitida[:-1, :, None] & permitida[1:, None, :]
    aristas[2, 0, 0] = False
    cortos = (distancias >= 1 - zonas.TOL) & (distancias < UMBRAL)
    caminos = []
    for camino in product(range(2), repeat=4):
        indices = np.arange(3), camino[:-1], camino[1:]
        if aristas[indices].all():
            caminos.append((distancias[indices], cortos[indices].sum()))
    minimo, maximos, alargar, prefijos, sufijos = alcance(distancias, aristas, cortos, permitida)
    assert minimo == min(coste for _, coste in caminos)
    assert np.array_equal(maximos, np.max([pasos for pasos, _ in caminos], axis=0))
    esperado = [min((c for pasos, c in caminos if pasos[i] >= UMBRAL), default=np.inf) for i in range(3)]
    assert np.array_equal(alargar, esperado)
    assert distancias[1].max() == 8 and maximos[1] == 3
    camino = recuperar(2, distancias[2] >= UMBRAL, aristas, cortos, prefijos, sufijos)
    assert tuple(camino) in {(0, 0, 1, 0), (0, 1, 1, 0)}
    coste_posicion = np.array([[0, 0], [0, 1], [0, 1], [0, 0]], dtype=float)
    camino = recuperar_minimo(aristas, cortos, minimo, prefijos, sufijos, coste_posicion)
    viables = []
    for opciones in product(range(2), repeat=4):
        indices = np.arange(3), opciones[:-1], opciones[1:]
        if aristas[indices].all() and cortos[indices].sum() == minimo:
            viables.append(coste_posicion[np.arange(4), opciones].sum())
    assert coste_posicion[np.arange(4), camino].sum() == min(viables)


def recuperar_minimo(validas, cortos, minimo, prefijos, sufijos, coste_posicion):
    """Entre recorridos con el mínimo de pasos cortos, mueve los puntos lo menos posible."""
    optimas = validas & (prefijos[:-1, :, None] + cortos + sufijos[1:, None, :] == minimo)
    coste = np.where(prefijos[0] == 0, coste_posicion[0], np.inf)
    previas = np.empty(coste_posicion.shape, dtype=np.intp)
    for i, aristas in enumerate(optimas, start=1):
        opciones = np.where(aristas, coste[:, None], np.inf)
        previas[i] = opciones.argmin(axis=0)
        coste = opciones.min(axis=0) + coste_posicion[i]
    assert np.isfinite(coste.min())
    camino = np.empty(len(optimas) + 1, dtype=np.intp)
    camino[-1] = coste.argmin()
    for i in range(len(optimas), 0, -1):
        camino[i - 1] = previas[i, camino[i]]
    indices = np.arange(len(optimas)), camino[:-1], camino[1:]
    assert np.all(validas[indices]) and cortos[indices].sum() == minimo
    return camino


def medir_trazo(original, base, mezcla, fijo, pasos, giros, escala, *, divisiones=8, preferir_pasos=(), vecinos=1):
    corte = temporal.fin_del_movimiento(base)
    assert 0 < corte < control.MAX_PUNTOS and not np.any(giros[corte:])
    assert np.array_equal(pasos > 0, np.arange(len(pasos)) < corte)
    tiempos, xy, desplazamiento, permitida, moviles, habilitados = giros_locales.candidatos_giros(
        original, base, mezcla, fijo, escala, giros[:corte], vecinos, divisiones=divisiones)
    distancias, aristas = map(np.stack, zip(*(giros_locales.aristas_movimiento(tiempos, xy, escala, i)
                                            for i in range(1, corte + 1)), strict=True))
    aristas &= permitida[:-1, :, None] & permitida[1:, None, :]
    cortos = gradual.separar_grupos(distancias)[1] & giros[:corte, None, None]
    pisos = giros_locales.pisos_del_control(pasos[:corte], giros[:corte])
    restricciones = (np.minimum(pisos, 1 - zonas.TOL), np.where(pisos > 1, pisos, 0), pisos, np.zeros_like(pisos))
    minimos, maximos = {}, {}
    for modo, umbrales in zip(MODOS, restricciones, strict=True):
        validas = aristas & (distancias >= umbrales[:, None, None])
        minimo, mayores, al_alargar, prefijos, sufijos = alcance(distancias, validas, cortos, permitida)
        minimos[modo], maximos[modo] = minimo, mayores
        if modo == "ambos_pisos":
            ambos = validas, al_alargar, prefijos, sufijos

    pasos_cortos = gradual.separar_grupos(pasos[:corte])[1] & giros[:corte]
    total_corto = int(pasos_cortos.sum())
    assert minimos["ambos_pisos"] <= total_corto
    assert np.all(maximos["ambos_pisos"] >= pasos[:corte])
    for modo in MODOS[:2]:
        assert np.all(maximos["ambos_pisos"] <= maximos[modo])
        assert np.all(maximos[modo] <= maximos["sin_pisos"])

    validas, al_alargar, prefijos, sufijos = ambos
    filas = []
    for i in np.flatnonzero(pasos_cortos):
        puede = bool(maximos["ambos_pisos"][i] >= UMBRAL)
        assert puede == np.isfinite(al_alargar[i])
        diferencia = int(al_alargar[i]) - total_corto if puede else None
        filas.append({
            "desde_punto": int(i), "control_px": float(pasos[i]),
            **{f"max_px_{m}": float(maximos[m][i]) for m in MODOS},
            "llega_a_5_px": puede, "cortos_extra_si_llega": diferencia,
        })

    def reconstruir(opciones):
        alternativa = fijo.copy()
        alternativa[:corte + 1, :2] = xy[np.arange(corte + 1), opciones]
        pasos_nuevos = gradual.distancias(alternativa, escala)
        assert np.array_equal(alternativa[:corte + 1][~moviles], fijo[:corte + 1][~moviles])
        assert np.array_equal(alternativa[corte:], fijo[corte:]) and np.array_equal(alternativa[:, 2], fijo[:, 2])
        assert np.all(np.diff(tiempos[np.arange(corte + 1), opciones]) > 0)
        assert np.all(desplazamiento[np.arange(corte + 1), opciones] <= gradual.TOPE)
        assert np.all(pasos_nuevos[:corte] >= pisos)
        assert np.array_equal(pasos_nuevos == 0, pasos == 0)
        return alternativa, pasos_nuevos

    ejemplo = None
    if filas:
        fila = max(filas, key=lambda f: (f["llega_a_5_px"] and f["desde_punto"] in preferir_pasos,
                                        priorizar_ejemplo(f)))
        i = fila["desde_punto"]
        meta_px = UMBRAL if fila["llega_a_5_px"] else maximos["ambos_pisos"][i]
        opciones = recuperar(i, distancias[i] >= meta_px, validas, cortos, prefijos, sufijos)
        alternativa, pasos_nuevos = reconstruir(opciones)
        assert pasos_nuevos[i] >= meta_px
        cortos_nuevos = gradual.separar_grupos(pasos_nuevos)[1] & giros
        ejemplo = fila, fijo, alternativa, escala, float(pasos_nuevos[i]), total_corto, int(cortos_nuevos.sum())
        if fila["llega_a_5_px"]:
            assert ejemplo[-1] - total_corto == fila["cortos_extra_si_llega"]

    mejor = None
    minimo = minimos["ambos_pisos"]
    if minimo < total_corto:
        coste = np.sum((xy - fijo[:corte + 1, None, :2]) ** 2, axis=2) * escala ** 2
        opciones = recuperar_minimo(validas, cortos, minimo, prefijos, sufijos, coste)
        mejor = reconstruir(opciones)
        assert gradual.separar_grupos(mejor[1][giros])[1].sum() == minimo

    return filas, minimos, habilitados, ejemplo, mejor


def priorizar_ejemplo(fila):
    diferencia = fila["cortos_extra_si_llega"]
    return fila["llega_a_5_px"], -(diferencia or 0), fila["max_px_ambos_pisos"] - fila["control_px"]


def lamina(resumen, ejemplo):
    fila, fijo, nuevo, escala, distancia, cortos_viejos, cortos_nuevos = ejemplo
    imagen = Image.new("L", (1120, 540), 255)
    tinta = ImageDraw.Draw(imagen)
    titulo, subtitulo, texto = map(temporal.anterior.tipografia, (36, 24, 19))
    tinta.text((42, 26), "Hasta dónde llegan los pasos del giro", font=titulo, fill=25)
    tinta.text((42, 78), "Hexágonos de validación · recorrido completo con ambos pisos de distancia", font=texto, fill=55)
    rotulos = ("Quedan por debajo de 5 px", "Pueden llegar a 5 px, uno por vez")
    cantidades = resumen["quedan_cortos"], resumen["pueden_alargarse"]
    for y, rotulo, n in zip((166, 267), rotulos, cantidades, strict=True):
        tinta.text((42, y), rotulo, font=subtitulo, fill=30)
        tinta.rectangle((42, y + 37, 414, y + 58), fill=235)
        ancho = round(n * 372 / resumen["pasos_cortos_control"])
        if ancho:
            tinta.rectangle((42, y + 37, 42 + ancho, y + 58), fill=64)
        tinta.text((430, y + 48), str(n), anchor="lm", font=subtitulo, fill=30)
    tinta.text((42, 381), "La distancia se mide entre dos puntos.", font=texto, fill=55)
    tinta.text((42, 410), "A la derecha se muestra el mismo paso", font=texto, fill=55)
    tinta.text((42, 436), "con dos recorridos posibles.", font=texto, fill=55)
    i = fila["desde_punto"]
    centro = fijo[i:i + 2, :2].mean(axis=0)
    for x, rotulo, trazo, largo in ((515, "Control", fijo, fila["control_px"]), (806, "Alternativa", nuevo, distancia)):
        tinta.text((x + 136, 146), rotulo, anchor="mt", font=subtitulo, fill=25)
        detalle = Image.new("L", (272, 210), 247)
        dibujo = ImageDraw.Draw(detalle)
        puntos = (trazo[:, :2] - centro) * escala * 11 + [136, 105]
        dibujo.line([tuple(p) for p in puntos[max(0, i - 6):i + 8]], fill=132, width=3)
        dibujo.line([tuple(p) for p in puntos[i:i + 2]], fill=20, width=5)
        for px, py in puntos[i:i + 2]:
            dibujo.ellipse((px - 5, py - 5, px + 5, py + 5), fill=20)
        imagen.paste(detalle, (x, 186))
        tinta.text((x + 136, 409), f"{zonas.formato(largo)} px", anchor="mt", font=subtitulo, fill=25)
    tinta.text((796, 462), f"Pasos cortos del trazo: {cortos_viejos} → {cortos_nuevos}", anchor="mt", font=texto, fill=55)
    imagen.save(CARPETA / "alcance.png")


def main():
    comprobar_por_enumeracion()
    temporal.torch.set_num_threads(4)
    meta, validacion = temporal.leer_validacion()
    ajustar = partial(gradual.ajustar, ampliar_candidatos=giros_locales.ampliar,
                      variantes=zonas.VARIANTES, calcular_coste=zonas.cubica.coste)
    datos, _, integridad = gradual.preparar(meta, validacion, ajustar, zonas.VARIANTES)
    registros, conteos = zonas.reunir_hexagonos(meta, datos)
    anterior = json.loads((PROYECTO / "prueba_ampliacion_giros_hexagono" / "medicion.json").read_text(encoding="utf8"))
    assert integridad == anterior["integridad_control"] and conteos == anterior["dibujos_hexagonos"]
    assert len(meta["dibujos"]) == anterior["dibujos_validacion"] and temporal.GRUPO == anterior["particion"]
    escalas = {f["clave"]: f["escala"] for f in meta["dibujos"]}
    filas, ejemplo = [], None
    minimos = dict.fromkeys(MODOS, 0)
    puntos = trazos_ampliados = 0
    mano = registros[giros_locales.BASE]
    with np.load(temporal.NIVEL_2 / "dibujos.npz") as archivo:
        for clave, indice, fijo, pasos, etiquetas in mano:
            if indice == 0:
                originales = temporal.anterior.dividir_dibujo(archivo[clave])
            base, mezcla = (datos[n][clave][indice] for n in (control.BASE, control.MEZCLA))
            giros = etiquetas["principal"] == giros_locales.GIRO
            medidos, minimos_trazo, nuevos, testigo, mejor = medir_trazo(
                originales[indice], base, mezcla, fijo, pasos, giros, escalas[clave]
            )
            assert mejor is None
            for fila in medidos:
                fila.update(dibujo=clave, trazo=indice)
            filas.extend(medidos)
            for modo in MODOS:
                minimos[modo] += minimos_trazo[modo]
            puntos += nuevos
            trazos_ampliados += nuevos > 0
            if testigo is not None and (ejemplo is None or priorizar_ejemplo(testigo[0]) > priorizar_ejemplo(ejemplo[0])):
                ejemplo = testigo

    verificacion = anterior["verificacion_variantes"]
    assert puntos == verificacion["puntos_habilitados"] and trazos_ampliados == verificacion["trazos_con_puntos_habilitados"]
    assert len(mano) == verificacion["trazos_hexagono_mano"]
    assert all(minimos[m] == verificacion["minimo_pasos_cortos_en_giros"][m] for m in MODOS[:-1])
    assert len(filas) == anterior["por_zona"][giros_locales.BASE]["zonas"]["giros"]["cortos"] == minimos["ambos_pisos"]
    pueden = [f for f in filas if f["llega_a_5_px"]]
    limitados = [f for f in filas if not f["llega_a_5_px"]]
    causa = {m: sum(f[f"max_px_{m}"] >= UMBRAL for f in limitados) for m in MODOS if m != "ambos_pisos"}
    reparto_extra = {k: sum(f["cortos_extra_si_llega"] == k for f in pueden)
                     for k in sorted({f["cortos_extra_si_llega"] for f in pueden})}
    resumen = {
        "particion": temporal.GRUPO, "dispositivo": "cpu", "dibujos_validacion": len(meta["dibujos"]),
        "hexagonos": conteos, "trazos_mano": len(mano), "puntos_habilitados": puntos,
        "trazos_ampliados": trazos_ampliados, "umbral_px_con_tolerancia": UMBRAL,
        "minimos_por_modo": minimos, "pasos_cortos_control": len(filas), "pueden_alargarse": len(pueden),
        "quedan_cortos": len(limitados), "cortos_extra_al_alargar": reparto_extra,
        "limitados_que_llegan_a_5_px_al_relajar_pisos": causa,
        "maximo_de_los_limitados_px": max((f["max_px_ambos_pisos"] for f in limitados), default=None),
        "enumeracion": "APROBADA", "resultado": "DIAGNÓSTICO", "examen_formal": "NO EJECUTADO",
        "ejemplo": {**ejemplo[0], "distancia_alternativa_px": ejemplo[-3],
                    "cortos_del_trazo_control": ejemplo[-2], "cortos_del_trazo_alternativa": ejemplo[-1]},
    }
    with (CARPETA / "por_paso.csv").open("w", encoding="utf8", newline="") as archivo:
        campos = ["dibujo", "trazo", *[campo for campo in filas[0] if campo not in ("dibujo", "trazo")]]
        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(filas)
    giros_locales.guardar_json(CARPETA / "medicion.json", resumen)
    lamina(resumen, ejemplo)
    salida = (
        f"CPU, validación. {len(mano)} trazos de la mano en {conteos['mano']} hexágonos.\n"
        f"Puntos habilitados: {puntos} en {trazos_ampliados} trazos. Mínimos: {minimos}.\n"
        f"Pasos cortos en el control: {len(filas)}. Llegan a 5 px: {len(pueden)}. Quedan cortos: {len(limitados)}.\n"
        f"Pasos cortos extra al alargar un paso: {reparto_extra}.\n"
        f"Limitados que llegan a 5 px al relajar los pisos: {causa}.\n"
        "Comprobación por enumeración y reproducción de mínimos APROBADAS.\n"
        "Forma, frenado, juez fijo, examen formal y revisión externa NO EJECUTADOS.\n"
    )
    (CARPETA / "salida.txt").write_text(salida, encoding="utf8")
    print(salida, end="")


if __name__ == "__main__":
    main()
