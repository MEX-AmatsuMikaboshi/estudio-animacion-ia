"""Genera las láminas de la revisión T91 y comprueba los enlaces locales."""

import csv
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REVISION = Path(__file__).resolve().parent
PROYECTO = REVISION.parent
RAIZ = REVISION.parents[2]
REFERENCIAS = RAIZ / "investigacion" / "17_referencias_anime"
MEDIDOR = PROYECTO / "estudio_referencias" / "medidor_v1"
PRIVADAS = REFERENCIAS / "estudios" / "revision_T91"
INFORME = REVISION / "verificacion.txt"
AREAS = (
    "cocina", "comedor", "baño", "recámara", "sala", "escuela",
    "tienda", "calle", "estación", "jardín o campo", "otro",
)

# Tonos para las cinco categorías y para la malla superpuesta de T88.
TONOS_T88 = {
    (30, 37, 42): 28,       # Contorno
    (49, 92, 122): 58,      # Interior
    (155, 76, 99): 88,      # Cerca de oculta
    (147, 98, 35): 118,     # Detalle
    (119, 119, 119): 154,   # Sin pareja
    (0, 136, 153): 92,      # Modelo 3D
}


def leer_csv(nombre):
    with (REFERENCIAS / nombre).open(encoding="utf-8-sig", newline="") as archivo:
        return list(csv.DictReader(archivo))


def contar_imagenes():
    fuentes = leer_csv("fuentes.csv")
    origen = {fila["id"]: fila["archivo"].split("/")[0] for fila in fuentes}
    imagenes = {}
    for fila in leer_csv("indice_por_areas.csv"):
        id_imagen = fila["id"]
        datos = (fila["area"], fila["estado"], fila["hoja"])
        if imagenes.setdefault(id_imagen, datos) != datos:
            raise ValueError(f"Clasificación contradictoria para {id_imagen}")

    if len(origen) != len(fuentes) or origen.keys() != imagenes.keys():
        raise ValueError("El inventario y el índice tienen identificadores distintos")
    if any(estado != "revisada" or not hoja for _, estado, hoja in imagenes.values()):
        raise ValueError("El índice contiene imágenes pendientes de revisar")

    conteo = Counter((area, origen[id_imagen]) for id_imagen, (area, _, _) in imagenes.items())
    if {area for area, _ in conteo} != set(AREAS) or set(origen.values()) != {"ghibli", "libres"}:
        raise ValueError("El índice tiene áreas o procedencias imprevistas")
    hojas = len({hoja for _, _, hoja in imagenes.values()})
    return conteo, len(imagenes), hojas


def numero(valor):
    return f"{valor:,}".replace(",", " ")


def tipografia(tamano, negrita=False):
    nombre = "seguisb.ttf" if negrita else "segoeui.ttf"
    windows = Path("C:/Windows/Fonts") / nombre
    if windows.is_file():
        return ImageFont.truetype(str(windows), tamano)
    return ImageFont.load_default(size=tamano)


def inventario(conteo, total, hojas):
    lienzo = Image.new("L", (1120, 758), 249)
    dibujo = ImageDraw.Draw(lienzo)
    titulo, texto, enfasis, nota = (tipografia(42, True), tipografia(22),
                                   tipografia(22, True), tipografia(19))
    dibujo.text((52, 40), "Referencias de estudio por área", font=titulo, fill=24)
    dibujo.text((55, 105), f"{numero(total)} imágenes revisadas en {hojas} hojas de contacto",
                font=texto, fill=68)
    dibujo.line((55, 159, 1065, 159), fill=194)
    dibujo.text((58, 180), "Área", font=enfasis, fill=24)
    dibujo.text((772, 180), "Ghibli", anchor="ra", font=enfasis, fill=24)
    dibujo.text((943, 180), "Otras fuentes", anchor="ra", font=enfasis, fill=24)
    dibujo.text((1060, 180), "Total", anchor="ra", font=enfasis, fill=24)
    maximo = max(conteo[area, "ghibli"] + conteo[area, "libres"] for area in AREAS)

    for indice, area in enumerate(AREAS):
        y = 236 + indice * 38
        ghibli = conteo[area, "ghibli"]
        otras = conteo[area, "libres"]
        dibujo.text((58, y), area.capitalize(), anchor="lm", font=texto, fill=34)
        largo_ghibli = round(440 * ghibli / maximo)
        largo_total = round(440 * (ghibli + otras) / maximo)
        dibujo.rectangle((232, y - 8, 232 + largo_ghibli - 1, y + 8), fill=55)
        if largo_total > largo_ghibli:
            dibujo.rectangle((232 + largo_ghibli, y - 8, 232 + largo_total - 1, y + 8), fill=154)
        dibujo.text((772, y), str(ghibli), anchor="rm", font=texto, fill=46)
        dibujo.text((943, y), str(otras), anchor="rm", font=texto, fill=46)
        dibujo.text((1060, y), str(ghibli + otras), anchor="rm", font=enfasis, fill=24)

    dibujo.line((55, 661, 1065, 661), fill=194)
    dibujo.text((55, 684), "Cada imagen se cuenta una vez por su área principal.",
                font=nota, fill=64)
    dibujo.text((55, 710), "Fuente: inventario e índice de T86 · 5 de diciembre de 2026",
                font=nota, fill=64)
    destino = REVISION / "inventario_por_areas.png"
    lienzo.save(destino)
    return destino


def laminas_del_medidor():
    fichas = json.loads((MEDIDOR / "referencias.json").read_text(encoding="utf-8"))
    PRIVADAS.mkdir(parents=True, exist_ok=True)
    for ficha in fichas:
        id_imagen = ficha["id"]
        origen = REFERENCIAS / "estudios" / ficha["objeto"] / id_imagen / "lamina.png"
        destino = PRIVADAS / f"{id_imagen}.png"

        with Image.open(origen) as original:
            pixeles = np.asarray(original.convert("RGB"))
            gris = np.array(original.convert("L"))
        # La categoría ya gris solo se recolorea en el panel de tramos y su leyenda.
        panel_y_leyenda = np.zeros(gris.shape, dtype=bool)
        panel_y_leyenda[80:516, 899:1184] = True
        panel_y_leyenda[537:540, 23:600] = True
        for color, tono in TONOS_T88.items():
            coincide = np.all(pixeles == color, axis=2)
            if color == (119, 119, 119):
                coincide &= panel_y_leyenda
            gris[coincide] = tono

        Image.fromarray(gris).save(destino)
        yield destino


def verificar(conteo, laminas):
    texto = (REVISION / "LEEME.md").read_text(encoding="utf-8")
    for area in AREAS:
        ghibli = conteo[area, "ghibli"]
        otras = conteo[area, "libres"]
        fila = f"| {area.capitalize()} | {ghibli} | {otras} | {ghibli + otras} |"
        if fila not in texto:
            raise ValueError(f"El recuento del LEEME difiere del índice en {area}")

    enlaces = re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", texto)
    locales = {(REVISION / ruta).resolve() for ruta in enlaces if "://" not in ruta}
    if INFORME not in locales:
        raise ValueError("Falta enlazar el informe de verificación")
    entradas_locales = locales - {INFORME}
    for ruta in entradas_locales:
        if not ruta.is_file():
            raise FileNotFoundError(ruta)

    for lamina in laminas:
        if lamina.resolve() not in locales:
            raise ValueError(f"Falta enlazar {lamina.name}")
        with Image.open(lamina) as imagen:
            if imagen.format != "PNG" or imagen.mode != "L":
                raise ValueError(f"Se esperaba una lámina PNG en gris: {lamina.name}")
            imagen.load()

    return len(entradas_locales), len({ruta for ruta in enlaces if "://" in ruta})


def main():
    conteo, total, hojas = contar_imagenes()
    graficado = inventario(conteo, total, hojas)
    medidor = list(laminas_del_medidor())
    propuesta = PROYECTO / "estudio_referencias" / "reglas_v1"
    laminas = [graficado, *medidor, propuesta / "lamina.png",
               REFERENCIAS / "estudios" / "lamina_propuesta_T89_privada.png"]
    locales, externos = verificar(conteo, laminas)
    ghibli = sum(conteo[area, "ghibli"] for area in AREAS)
    salida = (
        f"APROBADA · Inventario local: {total} imágenes únicas revisadas, "
        f"{ghibli} de Ghibli y {total - ghibli} de otras fuentes, {hojas} hojas previas.\n"
        f"APROBADA · Las {len(AREAS)} filas del LEEME coinciden con el índice por área.\n"
        f"APROBADA · {len(laminas)} láminas PNG en gris, válidas y enlazadas. "
        f"{len(medidor)} pertenecen al medidor privado.\n"
        f"APROBADA · {locales} destinos locales comprobados. "
        f"{externos} destinos externos revisados por separado.\n"
    )
    INFORME.write_text(salida, encoding="utf-8")
    print(salida, end="")


if __name__ == "__main__":
    main()
