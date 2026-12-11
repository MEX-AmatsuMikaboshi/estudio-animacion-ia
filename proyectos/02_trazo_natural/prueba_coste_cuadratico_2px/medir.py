"""Compara un coste cuadrático hasta 2 px con el coste 64/16, en CPU."""

import csv
import importlib.util
import json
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
PESOS = (0.25, 1, 4, 16)
NUEVAS = {f"cuadratico_{peso:g}": (peso,) for peso in PESOS}
VARIANTES = {BASE: (0,), **NUEVAS}
FRANJAS = ((0.9, 1), (1, 1.1), (1.9, 2), (2, 2.1))


def coste(distancia, peso):
    return intervalos.coste(distancia, 0, 64, 16) + peso * np.maximum(0, 1 - distancia / 2) ** 2


def reproducir_control(resultado):
    previo = json.loads((ANTERIOR / "medicion.json").read_text(encoding="utf8"))
    for campo in ("comparacion", "juez", "medidas_mano", "pasos", "desplazamientos_maximos_px"):
        assert resultado[campo][BASE] == previo[campo][BASE], campo
    assert resultado["verificacion"] == previo["verificacion"]

    columnas = ("dibujo", "trazo_en_muestra", "figura", "origen", BASE)

    def leer_puntuaciones(carpeta):
        with (carpeta / "por_trazo.csv").open(encoding="utf8", newline="") as archivo:
            return [tuple(fila[campo] for campo in columnas) for fila in csv.DictReader(archivo)]

    filas = leer_puntuaciones(CARPETA)
    assert filas == leer_puntuaciones(ANTERIOR)
    with (CARPETA / "por_trazo.csv").open(encoding="utf8", newline="") as archivo:
        filas_humanas = [fila for fila in csv.DictReader(archivo) if fila["origen"] == "persona"]
    assert filas_humanas
    assert all(all(fila[nombre] == fila[BASE] for nombre in NUEVAS) for fila in filas_humanas)
    return len(filas)


def contar(filas, dibujos):
    pasos = np.concatenate([
        gradual.distancias(trazo, fila["escala"])
        for fila in filas for trazo in dibujos[fila["clave"]]
    ])
    positivos = pasos[pasos > 0]
    _, cortos = gradual.separar_grupos(pasos)
    cuentas = [
        int(np.count_nonzero((positivos >= inicio - intervalos.TOL) & (positivos < fin - intervalos.TOL)))
        for inicio, fin in FRANJAS
    ]
    return {
        "total": len(pasos),
        "en_movimiento": len(positivos),
        "cuentas": cuentas,
        "porcentajes_en_movimiento": [100 * n / len(positivos) for n in cuentas],
        "de_1_a_menos_de_5_pct": 100 * int(cortos.sum()) / len(pasos),
    }


def medir_franjas(meta, datos):
    bandas = {}
    for grupo in ("todas", "hexagon"):
        filas = [f for f in meta["dibujos"] if grupo == "todas" or f["categoria"] == grupo]
        personas = [f for f in filas if f["origen"] == "persona"]
        mano = [f for f in filas if f["origen"] == "mano"]
        bandas[grupo] = {
            "personas": contar(personas, datos[control.BASE]),
            **{nombre: contar(mano, datos[nombre]) for nombre in VARIANTES},
        }
    previo = json.loads((ANTERIOR / "detalle.json").read_text(encoding="utf8"))
    for grupo, fuentes in bandas.items():
        for fuente in ("personas", BASE):
            antes = previo["bandas"][grupo][fuente]
            ahora = fuentes[fuente]
            assert ahora["en_movimiento"] == antes["en_movimiento"]
            assert ahora["cuentas"][:2] == antes["cuentas"][1:3]
    return bandas


def evaluar(resultados, bandas):
    bases = bandas["todas"]
    personas = np.array(bases["personas"]["porcentajes_en_movimiento"])
    distancia_control = np.abs(np.array(bases[BASE]["porcentajes_en_movimiento"]) - personas)
    frenado_control = resultados[BASE]["frenado_ks"]
    pruebas = {}
    for nombre in NUEVAS:
        distancia = np.abs(np.array(bases[nombre]["porcentajes_en_movimiento"]) - personas)
        pruebas[nombre] = {
            "mejora_franja_justo_sobre_1_px": bool(distancia[1] < distancia_control[1]),
            "conserva_o_mejora_ambas_franjas_de_2_px": bool(np.all(distancia[2:] <= distancia_control[2:])),
            "mejora_frenado": resultados[nombre]["frenado_ks"] < frenado_control,
        }
    return pruebas


def decimal(valor):
    return f"{valor:g}".replace(".", ",")


def lamina_franjas(bandas):
    imagen = Image.new("L", (1160, 760), 255)
    tinta = ImageDraw.Draw(imagen)
    titulo, medio, chico = map(gradual.temporal.anterior.tipografia, (38, 24, 19))
    tinta.text((44, 28), "Dónde se acumulan los pasos cortos", fill=24, font=titulo)
    tinta.text((44, 82), "Porcentaje de pasos en movimiento · misma escala en los cuatro paneles",
               fill=63, font=chico)
    fuentes = ["personas", *VARIANTES]
    etiquetas = ["Personas", "Control", *map(decimal, PESOS)]
    tonos = (39, 90, 150, 150, 150, 150)
    escala = max(pct for datos in bandas.values() for pct in datos["porcentajes_en_movimiento"])
    for i, (inicio, fin) in enumerate(FRANJAS):
        x = 44 + (i % 2) * 560
        y = 134 + (i // 2) * 303
        tinta.text((x, y), f"De {decimal(inicio)} a menos de {decimal(fin)} px", fill=27, font=medio)
        valores = [bandas[n]["porcentajes_en_movimiento"][i] for n in fuentes]
        for j, (valor, etiqueta, tono) in enumerate(zip(valores, etiquetas, tonos, strict=True)):
            fila = y + 46 + j * 33
            tinta.text((x, fila), etiqueta, fill=40, font=chico)
            if valor:
                tinta.rectangle((x + 100, fila + 6, x + 100 + max(1, round(295 * valor / escala)), fila + 16),
                                fill=tono)
            cuenta = bandas[fuentes[j]]["cuentas"][i]
            cifra = f"{valor:.3f} %".replace(".", ",")
            tinta.text((x + 405, fila), f"{cifra} · {cuenta}", fill=40, font=chico)
    tinta.text((44, 731), "Control = coste 64/16. Los números indican el peso añadido al coste.",
               fill=66, font=chico)
    imagen.save(CARPETA / "franjas.png")


def main():
    ajustar = partial(gradual.ajustar, ampliar_candidatos=intervalos.bidireccional.ampliar_candidatos,
                      variantes=VARIANTES, calcular_coste=coste)
    resultado, meta, datos = gradual.main(
        carpeta=CARPETA, ajustar_trazo=ajustar, rotulo="Coste cuadrático hasta 2 px (0,25)",
        semilla=67126, rutas_excluidas=(gradual.CARPETA / "clave.json",
                                        intervalos.ANTERIOR / "clave.json", ANTERIOR / "clave.json"),
        variantes=VARIANTES, elegibles=NUEVAS,
    )
    reproducidos = reproducir_control(resultado)
    bandas = medir_franjas(meta, datos)
    pruebas = evaluar(resultado["comparacion"], bandas)
    detalle = {
        "pesos": VARIANTES,
        "control_reproducido_en_trazos": reproducidos,
        "franjas_nominales_px": FRANJAS,
        "tolerancia_px": intervalos.TOL,
        "bandas": bandas,
        "criterios_por_variante": pruebas,
    }
    (CARPETA / "detalle.json").write_text(json.dumps(detalle, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf8")
    lamina_franjas(bandas["todas"])
    lineas = [f"Control 64/16 reproducido en {reproducidos} puntuaciones por trazo."]
    for nombre, grupo in bandas["todas"].items():
        hexagonos = bandas["hexagon"][nombre]["de_1_a_menos_de_5_pct"]
        porcentajes = ", ".join(f"{pct:.2f} %" for pct in grupo["porcentajes_en_movimiento"])
        lineas.append(f"{nombre}: franjas {grupo['cuentas']} ({porcentajes}); "
                      f"hexágonos de 1 a <5 px {hexagonos:.2f} %.")
    for nombre, condiciones in pruebas.items():
        lineas.append(f"{nombre}: " + ", ".join(f"{k}={v}" for k, v in condiciones.items()) + ".")
    salida = "\n".join(lineas) + "\n"
    with (CARPETA / "salida.txt").open("a", encoding="utf8") as archivo:
        archivo.write(salida)
    print(salida, end="")


if __name__ == "__main__":
    main()
