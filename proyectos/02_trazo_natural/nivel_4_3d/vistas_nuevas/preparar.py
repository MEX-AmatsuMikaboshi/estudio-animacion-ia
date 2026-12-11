"""Sortea los guiones de T18 y las 24 cámaras de cada uno, antes de dibujar."""
import json
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
SEMILLA = 1818
ALTURAS = {"arriba": (30, 47), "ojos": (-4, 4), "abajo": (-38, -22)}


def guardar(nombre, datos):
    (AQUI / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def leer(nombre):
    return json.loads((AQUI / nombre).read_text(encoding="utf-8"))


def antecedentes():
    """Recoge las cámaras y medidas numéricas archivadas de T14–T17 y del director."""
    angulos = {round(float(a), 4) for a in range(-90, 361)}
    tamanos = {round(i / 100, 4) for i in range(1, 501)}
    archivos = []
    claves_angulo = {"vuelta", "altura", "elevacion", "inclinacion", "incl", "grados", "yaw", "pitch", "roll", "giro"}
    claves_tamano = {"tam", "ancho", "alto", "fondo", "diametro", "lado"}

    def numeros(valor):
        if isinstance(valor, (float, int)) and not isinstance(valor, bool):
            yield round(float(valor), 4)
        elif isinstance(valor, list):
            for v in valor:
                yield from numeros(v)

    def recorrer(datos):
        if isinstance(datos, dict):
            for k, v in datos.items():
                if k in claves_angulo:
                    for a in numeros(v):
                        angulos.update((a, round(a % 360, 4)))
                if k in claves_tamano:
                    tamanos.update(numeros(v))
                recorrer(v)
        elif isinstance(datos, list):
            for v in datos:
                recorrer(v)

    director = PROYECTO / "director"
    nivel = AQUI.parent
    previos = [*nivel.glob("*.json")]
    for carpeta in ("elipse_caja", "pelota", "solidos"):
        previos.extend((nivel / carpeta).rglob("*.json"))
    for ruta in [*sorted(director.rglob("*.json")), *sorted(previos)]:
        recorrer(json.loads(ruta.read_text(encoding="utf-8-sig")))
        archivos.append(ruta.relative_to(PROYECTO).as_posix())
    return angulos, tamanos, archivos


def sortear(rng, rango, usados):
    for _ in range(1000):
        v = round(float(rng.uniform(*rango)), 4)
        if v not in usados:
            usados.add(v)
            return v
    raise ValueError(f"No hay valores nuevos en {rango}")


def main():
    angulos, tamanos, archivos = antecedentes()
    rng = np.random.default_rng(SEMILLA)

    def tam(a, b):
        return sortear(rng, (a, b), tamanos)

    ancho, fondo = tam(1.25, 1.62), tam(.8, 1.08)
    diametro = tam(.77, .97)
    escenas = {
        "casita": [dict(nombre="muros", figura="caja", tam=[ancho, tam(.76, .98), fondo]),
                   dict(nombre="techo", figura="piramide", sobre="muros",
                        tam=[tam(ancho + .12, ancho + .24), tam(.55, .76), tam(fondo + .1, fondo + .23)])],
        "torre": [dict(nombre="cuerpo", figura="cilindro", diametro=diametro, alto=tam(1.16, 1.54)),
                  dict(nombre="remate", figura="cono", sobre="cuerpo",
                       diametro=tam(diametro + .10, diametro + .19), alto=tam(.61, .8))],
    }
    vistas = {}
    for nombre, piezas in escenas.items():
        distancia = round(float(rng.uniform(3.7, 4.6)), 4)
        vistas[nombre] = [dict(fila=fila, sector=i + 1,
                              vuelta=sortear(rng, (45 * i + 6, 45 * (i + 1) - 6), angulos),
                              altura=sortear(rng, rango, angulos))
                          for fila, rango in ALTURAS.items() for i in range(8)]
        ojos = vistas[nombre][8]
        guardar(f"{nombre}.json", dict(modo="3d", piezas=piezas, semilla=SEMILLA,
                                       camara=dict(vuelta=ojos["vuelta"], altura=ojos["altura"], distancia=distancia)))
    guardar("vistas_sorteadas.json", dict(semilla=SEMILLA, precision_decimales=4, archivos_comparados=archivos,
                                           interpretacion="Coincidencia numérica a cuatro decimales en archivos 3D; "
                                           "no mide la cercanía visual a otros ángulos.", vistas=vistas))


if __name__ == "__main__":
    main()
