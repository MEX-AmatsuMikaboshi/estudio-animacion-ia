"""Compara costes por intervalos con el gradual, en validación y CPU."""

import csv
import importlib.util
import json
from functools import partial
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_coste_gradual_bidireccional"
spec = importlib.util.spec_from_file_location("coste_bidireccional", ANTERIOR / "medir.py")
bidireccional = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bidireccional)
gradual = bidireccional.gradual
control = gradual.control
TOL = control.TOLERANCIA_PX
GRADUAL = "gradual_256"
HEXAGONO = "hexagon"
CORTES = np.array([0.9, 1, 1.1, 2, 3, 4, 4.9, 5, 5.1]) - TOL

# En los empates, el orden de inserción antepone el menor coste total.
PESOS = sorted((peso * razon, peso) for peso in (.25, 1, 4, 16) for razon in (.25, 1, 4))
PESOS.sort(key=sum)
INTERVALOS = {f"intervalo_{a:g}_{b:g}": (0, a, b) for a, b in PESOS}
VARIANTES = {GRADUAL: (256, 0, 0), **INTERVALOS}


def coste(distancia, peso_gradual, diminuto, corto):
    menor_de_uno, entre_uno_y_cinco = gradual.separar_grupos(distancia)
    return (gradual.coste_gradual(distancia, peso_gradual, 0)
            + diminuto * menor_de_uno + corto * entre_uno_y_cinco)


def reproducir_control(resultado):
    previo = json.loads((ANTERIOR / "medicion.json").read_text(encoding="utf8"))
    for seccion in ("comparacion", "juez", "medidas_mano", "pasos", "desplazamientos_maximos_px"):
        assert resultado[seccion][GRADUAL] == previo[seccion][GRADUAL], seccion
    assert resultado["verificacion"] == previo["verificacion"]

    columnas = ("dibujo", "trazo_en_muestra", "figura", "origen", GRADUAL)
    def puntuaciones(ruta):
        with ruta.open(encoding="utf8", newline="") as archivo:
            return [tuple(fila[campo] for campo in columnas) for fila in csv.DictReader(archivo)]

    filas = puntuaciones(CARPETA / "por_trazo.csv")
    assert filas == puntuaciones(ANTERIOR / "por_trazo.csv")
    return len(filas)


def contar_bandas(filas, dibujos):
    pasos = np.concatenate([gradual.distancias(trazo, f["escala"])
                            for f in filas for trazo in dibujos[f["clave"]]])
    positivos = pasos[pasos > 0]
    posiciones = np.searchsorted(CORTES, positivos, side="right")
    bandas = np.bincount(posiciones, minlength=len(CORTES) + 1)
    return {"total": len(pasos), "en_movimiento": len(positivos), "cuentas": bandas.tolist()}


def medir_bandas(meta, datos):
    por_grupo = {}
    for grupo in ("todas", HEXAGONO):
        filas = [f for f in meta["dibujos"] if grupo == "todas" or f["categoria"] == grupo]
        personas = [f for f in filas if f["origen"] == "persona"]
        mano = [f for f in filas if f["origen"] == "mano"]
        por_grupo[grupo] = {
            "personas": contar_bandas(personas, datos[control.BASE]),
            **{nombre: contar_bandas(mano, datos[nombre])
               for nombre in (control.MEZCLA, *VARIANTES)},
        }
    return por_grupo


def mostrar_hexagono(meta, datos, elegido):
    ejemplos = []
    for fila in meta["dibujos"]:
        if fila["categoria"] != HEXAGONO or fila["origen"] != "mano":
            continue
        clave, escala = fila["clave"], fila["escala"]
        dibujos = [datos[nombre][clave] for nombre in (GRADUAL, elegido)]
        cuentas = []
        for dibujo in dibujos:
            pasos = np.concatenate([gradual.distancias(trazo, escala) for trazo in dibujo])
            cuentas.append(tuple(int(banda.sum()) for banda in gradual.separar_grupos(pasos)))
        testimonios = np.concatenate([trazo[:, :2] for dibujo in dibujos for trazo in dibujo])
        anchos = np.ptp(testimonios, axis=0)
        if anchos.min() < .65 * anchos.max():
            continue
        diferencia = sum(cuentas[0]) - sum(cuentas[1])
        ejemplos.append((diferencia, clave, dibujos, cuentas, testimonios, escala))
    ejemplos.sort(key=lambda f: f[:2])
    _, clave, dibujos, cuentas, puntos, escala = ejemplos[len(ejemplos) // 2]
    centro = (puntos.min(axis=0) + puntos.max(axis=0)) / 2
    zoom = 223 / np.ptp(puntos, axis=0).max()

    imagen = Image.new("L", (1010, 505), 255)
    tinta = ImageDraw.Draw(imagen)
    titulo, medio, chico = map(gradual.temporal.anterior.tipografia, (38, 25, 19))
    tinta.text((37, 27), "Los pasos cortos en un hexágono", fill=24, font=titulo)
    tinta.text((37, 83), "Mismo dibujo y mismos tiempos. Los segmentos gruesos miden menos de 5 px.",
               fill=57, font=chico)
    for x, nombre, dibujo, cuenta in zip(
            (260, 750), ("Coste gradual", "Coste por intervalos"), dibujos, cuentas, strict=True):
        tinta.text((x, 135), nombre, anchor="mt", fill=24, font=medio)
        for trazo in dibujo:
            muestra = (trazo[:, :2] - centro) * zoom + [x, 292]
            tinta.line([tuple(pt) for pt in muestra], fill=147, width=2)
            paso = gradual.distancias(trazo, escala)
            for k in np.flatnonzero((paso > 0) & (paso < 5 - TOL)):
                tinta.line([tuple(pt) for pt in muestra[k:k + 2]], fill=24, width=5)
            for px, py in muestra:
                tinta.ellipse((px - 2, py - 2, px + 2, py + 2), fill=52)
        tinta.text((x, 444), f"{cuenta[0]} de menos de 1 px   ·   {cuenta[1]} de 1 a <5 px",
                   anchor="mt", fill=57, font=chico)
    imagen.save(CARPETA / "hexagono.png")
    return {"clave": clave, "pasos_por_grupo": dict(zip((GRADUAL, elegido), cuentas, strict=True))}


def main():
    ajustar = partial(gradual.ajustar, ampliar_candidatos=bidireccional.ampliar_candidatos,
                      variantes=VARIANTES, calcular_coste=coste)
    resultado, meta, datos = gradual.main(
        carpeta=CARPETA, ajustar_trazo=ajustar, rotulo="Coste por intervalos",
        semilla=12651, rutas_excluidas=(gradual.CARPETA / "clave.json", ANTERIOR / "clave.json"),
        variantes=VARIANTES, elegibles=INTERVALOS,
    )
    reproducidos = reproducir_control(resultado)
    elegido = resultado["variante_visualizada"]
    detalle = {
        "costes_por_variante": VARIANTES,
        "control_reproducido_en_trazos": reproducidos,
        "limites_de_bandas_px": CORTES.tolist(),
        "bandas": medir_bandas(meta, datos),
        "hexagono_en_lamina": mostrar_hexagono(meta, datos, elegido),
    }
    (CARPETA / "detalle.json").write_text(json.dumps(detalle, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf8")
    salida = f"Control gradual reproducido en {reproducidos} puntuaciones por trazo.\n"
    with (CARPETA / "salida.txt").open("a", encoding="utf8") as archivo:
        archivo.write(salida)
    print(salida, end="")


if __name__ == "__main__":
    main()
