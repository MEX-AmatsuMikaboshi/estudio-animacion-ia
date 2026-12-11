"""Compara una transición cúbica alrededor de 1 px con el salto 64/16."""
import csv
import importlib.util
import json
import math
from functools import partial
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_coste_por_intervalos"
spec = importlib.util.spec_from_file_location("coste_por_intervalos", ANTERIOR / "medir.py")
intervalos = importlib.util.module_from_spec(spec)
spec.loader.exec_module(intervalos)
gradual = intervalos.gradual
control = gradual.control

BASE = "intervalo_64_16"
NUEVAS = {f"cubica_{valor:g}": (valor,) for valor in (0.10, 0.25, 0.50)}
VARIANTES = {BASE: (0,), **NUEVAS}
CORTES = np.arange(5, 26) / 10
FRANJA_DE_1 = 5
OTRAS_FRANJAS = np.arange(len(CORTES) - 1) != FRANJA_DE_1


def coste(distancia, semiancho):
    salto = intervalos.coste(distancia, 0, 64, 16)
    divisor = np.where(semiancho > 0, 2 * semiancho, 1)
    u = np.clip((distancia - 1 + semiancho) / divisor, 0, 1)
    cubico = 64 - 48 * u**2 * (3 - 2 * u)
    cubico = np.where((distancia > 0) & (distancia < 5 - intervalos.TOL), cubico, 0)
    return np.where(semiancho > 0, cubico, salto)


def reproducir_control(resultado):
    previo = json.loads((ANTERIOR / "medicion.json").read_text(encoding="utf8"))
    for campo in ("comparacion", "juez", "medidas_mano", "pasos", "desplazamientos_maximos_px"):
        assert resultado[campo][BASE] == previo[campo][BASE], campo
    assert resultado["verificacion"] == previo["verificacion"]
    columnas = ("dibujo", "trazo_en_muestra", "figura", "origen", BASE)
    with (CARPETA / "por_trazo.csv").open(encoding="utf8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    with (ANTERIOR / "por_trazo.csv").open(encoding="utf8", newline="") as archivo:
        esperadas = [tuple(f[c] for c in columnas) for f in csv.DictReader(archivo)]
    assert [tuple(f[c] for c in columnas) for f in filas] == esperadas
    personas = [fila for fila in filas if fila["origen"] == "persona"]
    assert len(personas) == resultado["trazos_personas"]
    assert all(all(fila[nombre] == fila[BASE] for nombre in NUEVAS) for fila in personas)
    return len(filas)


def contar(filas, dibujos):
    pasos = np.concatenate([
        gradual.distancias(trazo, fila["escala"])
        for fila in filas for trazo in dibujos[fila["clave"]]
    ])
    positivos = pasos[pasos > 0]
    indices = np.searchsorted(CORTES - intervalos.TOL, positivos, side="right")
    cuentas = np.bincount(indices, minlength=len(CORTES) + 1)[1:-1]
    _, cortos = gradual.separar_grupos(pasos)
    return {
        "en_movimiento": len(positivos),
        "cuentas": cuentas.tolist(),
        "porcentajes": (100 * cuentas / len(positivos)).tolist(),
        "de_1_a_menos_de_5_pct": 100 * int(cortos.sum()) / len(pasos),
    }


def medir_franjas(meta, datos):
    bandas = {}
    for grupo in ("todas", "hexagon"):
        filas = [fila for fila in meta["dibujos"] if grupo == "todas" or fila["categoria"] == grupo]
        personas = [fila for fila in filas if fila["origen"] == "persona"]
        mano = [fila for fila in filas if fila["origen"] == "mano"]
        bandas[grupo] = {
            "personas": contar(personas, datos[control.BASE]),
            **{nombre: contar(mano, datos[nombre]) for nombre in VARIANTES},
        }
    previo = json.loads((CARPETA.parent / "prueba_coste_cuadratico_2px" / "detalle.json").read_text(encoding="utf8"))
    for grupo, fuentes in bandas.items():
        for fuente in ("personas", BASE):
            antes = previo["bandas"][grupo][fuente]
            ahora = fuentes[fuente]
            assert ahora["en_movimiento"] == antes["en_movimiento"]
            assert [ahora["cuentas"][i] for i in (4, 5, 14, 15)] == antes["cuentas"]
    return bandas


def evaluar(comparacion, bandas):
    personas = np.array(bandas["personas"]["porcentajes"])
    distancias = {nombre: np.abs(np.array(bandas[nombre]["porcentajes"]) - personas) for nombre in VARIANTES}
    base = distancias[BASE]
    evaluacion = {}
    for nombre, error in distancias.items():
        otras = error[OTRAS_FRANJAS]
        indice = int(np.flatnonzero(OTRAS_FRANJAS)[otras.argmax()])
        evaluacion[nombre] = {
            "distancia_franja_1_pp": float(error[FRANJA_DE_1]),
            "suma_distancias_pp": float(error.sum()),
            "mayor_distancia_en_otra_franja_pp": float(error[indice]),
            "inicio_de_esa_franja_px": float(CORTES[indice]),
        }
        if nombre != BASE:
            evaluacion[nombre]["criterios"] = {
                "acerca_franja_1": bool(error[FRANJA_DE_1] < base[FRANJA_DE_1]),
                "acerca_distribucion": bool(error.sum() < base.sum()),
                "evita_pico_equivalente_en_otra_franja": bool(error[indice] < base[FRANJA_DE_1]),
                "acerca_frenado": comparacion[nombre]["frenado_ks"] < comparacion[BASE]["frenado_ks"],
            }
    return evaluacion


def lamina_franjas(bandas):
    imagen = Image.new("L", (1150, 830), 255)
    tinta = ImageDraw.Draw(imagen)
    titulo, medio, chico = map(gradual.temporal.anterior.tipografia, (37, 24, 18))
    tinta.text((50, 22), "Cómo se reparten los pasos cortos", fill=25, font=titulo)
    tinta.text((50, 75), "Porcentaje de pasos en movimiento por cada décima de píxel", fill=48, font=chico)

    estilos = {
        "personas": ("Personas", 18, 3, "cuadrado"),
        BASE: ("Control 64/16", 55, 3, "circulo"),
        "cubica_0.1": ("±0,10 px", 94, 2, "rombo"),
        "cubica_0.25": ("±0,25 px", 142, 2, "cruz"),
        "cubica_0.5": ("±0,50 px", 177, 2, "circulo"),
    }

    def marca(x, y, tono, forma):
        if forma == "cuadrado":
            tinta.rectangle((x - 4, y - 4, x + 4, y + 4), fill=tono)
        elif forma == "rombo":
            tinta.polygon([(x, y - 5), (x + 5, y), (x, y + 5), (x - 5, y)], fill=tono)
        elif forma == "cruz":
            tinta.line((x - 5, y, x + 5, y), fill=tono, width=2)
            tinta.line((x, y - 5, x, y + 5), fill=tono, width=2)
        else:
            tinta.ellipse((x - 4, y - 4, x + 4, y + 4), fill=255, outline=tono, width=2)

    for i, (etiqueta, tono, grosor, forma) in enumerate(estilos.values()):
        x = 50 + i * 216
        tinta.line((x, 128, x + 38, 128), fill=tono, width=grosor)
        marca(x + 19, 128, tono, forma)
        tinta.text((x + 49, 128), etiqueta, fill=24, font=chico, anchor="lm")

    izquierda, derecha = 112, 1100
    centros = np.arange(len(CORTES) - 1) + .5

    def x_en(decimas):
        return izquierda + (derecha - izquierda) * decimas / 20

    for fila, (grupo, nombre) in enumerate((("todas", "Todas las figuras"), ("hexagon", "Hexágonos"))):
        datos = bandas[grupo]
        superior = 214 + fila * 313
        inferior = superior + 208
        techo = max(1, math.ceil(max(max(d["porcentajes"]) for d in datos.values())))

        def y_en(pct):
            return inferior - (inferior - superior) * pct / techo

        tinta.text((50, superior - 39), nombre, fill=27, font=medio)
        tinta.rectangle((x_en(5), superior, x_en(6), inferior), fill=235)
        for porcentaje in np.linspace(0, techo, 5):
            y = y_en(porcentaje)
            texto = f"{porcentaje:g}".replace(".", ",")
            tinta.text((99, y), f"{texto} %", fill=55, font=chico, anchor="rm")
            tinta.line((izquierda, y, derecha, y), fill=210, width=1)
        for i in range(0, 21, 2):
            x = x_en(i)
            tinta.line((x, inferior, x, inferior + 5), fill=72)
            banda = f"{(5 + i) / 10:.1f}".replace(".", ",")
            tinta.text((x, inferior + 12), banda, fill=55, font=chico, anchor="mt")
        tinta.line((izquierda, superior, izquierda, inferior, derecha, inferior), fill=82, width=1)

        for fuente in reversed(estilos):
            _, tono, grosor, forma = estilos[fuente]
            puntos = [(round(x_en(c)), round(y_en(p))) for c, p in zip(centros, datos[fuente]["porcentajes"], strict=True)]
            tinta.line(puntos, fill=tono, width=grosor)
            for x, y in puntos:
                marca(x, y, tono, forma)

    tinta.text((50, 777), "Longitud del paso en píxeles. La franja gris marca de 1 a menos de 1,1 px.",
               fill=48, font=chico)
    imagen.save(CARPETA / "franjas.png")


def main():
    ajustar = partial(gradual.ajustar, ampliar_candidatos=intervalos.bidireccional.ampliar_candidatos,
                      variantes=VARIANTES, calcular_coste=coste)
    resultado, meta, datos = gradual.main(
        carpeta=CARPETA, ajustar_trazo=ajustar, rotulo="Con transición cúbica",
        semilla=67127, rutas_excluidas=(gradual.CARPETA / "clave.json",
                                      intervalos.ANTERIOR / "clave.json", ANTERIOR / "clave.json",
                                      CARPETA.parent / "prueba_coste_cuadratico_2px" / "clave.json"),
        variantes=VARIANTES, elegibles=NUEVAS,
    )
    reproducidos = reproducir_control(resultado)
    bandas = medir_franjas(meta, datos)
    evaluacion = evaluar(resultado["comparacion"], bandas["todas"])
    detalle = {
        "semianchos_px": VARIANTES,
        "control_reproducido_en_trazos": reproducidos,
        "limites_de_franjas_nominales_px": CORTES.tolist(),
        "tolerancia_px": intervalos.TOL,
        "bandas": bandas,
        "evaluacion": evaluacion,
    }
    (CARPETA / "detalle.json").write_text(json.dumps(detalle, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf8")
    lamina_franjas(bandas)
    lineas = [f"Control 64/16 reproducido en {reproducidos} puntuaciones por trazo."]
    for nombre, grupo in bandas["todas"].items():
        cercano = grupo["cuentas"][FRANJA_DE_1]
        hexagonos = bandas["hexagon"][nombre]["de_1_a_menos_de_5_pct"]
        lineas.append(f"{nombre}: {cercano} pasos en [1; 1,1) px, hexágonos de 1 a <5 px {hexagonos:.2f} %.")
    for nombre, valores in evaluacion.items():
        lineas.append(f"{nombre}: distancia total {valores['suma_distancias_pp']:.4f} pp, "
                      f"pico fuera de [1; 1,1) {valores['mayor_distancia_en_otra_franja_pp']:.4f} pp.")
        if nombre != BASE:
            lineas.append(", ".join(f"{prueba}={valor}" for prueba, valor in valores["criterios"].items()))
    salida = "\n".join(lineas) + "\n"
    with (CARPETA / "salida.txt").open("a", encoding="utf8") as archivo:
        archivo.write(salida)
    print(salida, end="")


if __name__ == "__main__":
    main()
