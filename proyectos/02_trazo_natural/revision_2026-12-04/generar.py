"""Compone la revisión de la noche y verifica sus enlaces locales."""

from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageOps


AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parent
ANCHO = 1760
MARGEN = 48
SEPARACION = 34
ANCHO_UTIL = ANCHO - 2 * MARGEN
PAPEL = 247

SERIE = ImageFont.truetype("arialbd.ttf", 23)
TITULO = ImageFont.truetype("georgia.ttf", 59)
ENCABEZADO = ImageFont.truetype("arialbd.ttf", 31)
NOTA = ImageFont.truetype("arial.ttf", 25)


@dataclass(frozen=True)
class Panel:
    titulo: str
    nota: str
    png: str


CORTO_COCINA = "nivel_15_corto/reaccion_en_cadena"
CORTO_ESCUELA = "nivel_15_corto/regreso_de_la_escuela"
LINEA = "nivel_8_linea_limpia"
TIENDITA = "nivel_10_escenas/tiendita"
ARBOL = "escalon_3_organico/arboles_viento"

LAMINAS = (
    ("01_cortos.png", "Los dos cortos", (
        (Panel("Reacción en cadena en la cocina", "Un balón empuja la silla y la silla vuelca un vaso.",
               f"{CORTO_COCINA}/guion_grafico.png"),
         Panel("Regreso de la escuela", "El salón, la estación, la tiendita y el tendedero.",
               f"{CORTO_ESCUELA}/guion_grafico.png")),
        (Panel("El golpe contra la pata", "El balón retrocede cuando la silla se desliza hacia el vaso.",
               f"{CORTO_COCINA}/tira_golpe.png"),),
    )),
    ("02_linea.png", "Sombras, grosor y esquinas", (
        (Panel("Marcas de sombra", "La línea discontinua indica dónde empieza la sombra.",
               f"{LINEA}/sombras/antes_y_despues.png"),
         Panel("Variación de grosor", "La propuesta afina los extremos y da más variedad al centro del trazo.",
               f"{LINEA}/contra_humanos/antes_y_despues.png"),
         Panel("Remates en las esquinas", "La propuesta deja algunas puntas un poco más allá del cruce.",
               f"{LINEA}/contra_humanos/esquinas/antes_y_despues.png")),
    )),
    ("03_lugares.png", "Salón, andén y tiendita", (
        (Panel("El salón", "El pasillo conduce al pizarrón entre pupitres y sillas.",
               "nivel_9_fondos/salon/salon.png"),
         Panel("El andén", "El borde de las vías se lee por los puntos y el resalte de la franja.",
               "nivel_10_escenas/estacion/anden.png")),
        (Panel("La tiendita", "El anaquel y el mostrador dejan el camino por donde rueda la lata.",
               f"{TIENDITA}/tiendita.png"),
         Panel("El vidrio de cerca", "El canto de la puerta y los reflejos dejan leer los envases del fondo.",
               f"{TIENDITA}/vidrio.png")),
    )),
    ("04_materiales.png", "Cartón, mimbre, cuero y útiles", (
        (Panel("Cartón, mimbre y cuero", "Compara el frente de la caja, el tejido de la canasta y las costuras de la bolsa.",
               "nivel_11_materiales/muestrario_3/antes_y_despues.png"),
         Panel("Lo que se lleva a la escuela", "La lona forma pliegues y el PET se hunde. La lonchera conserva el canto.",
               "catalogo_objetos/lamina_escolar.png")),
    )),
    ("05_movimiento.png", "Telas, papel y riego", (
        (Panel("Tendedero", "La sábana ondea, la toalla se mece y la camisa se abre con la ráfaga.",
               "nivel_12_peso_en_movimiento/tendedero/tira.png"),),
        (Panel("Lo que cae del pupitre", "El libro se asienta primero. El cuaderno se abre y las hojas siguen en el aire.",
               "nivel_12_peso_en_movimiento/pupitre/tira.png"),),
        (Panel("Regadera y maceta", "El chorro dobla la planta, deja una trama de humedad y acaba en el plato.",
               "escalon_3_organico/regadera/tira.png"),),
    )),
    ("06_viento_y_lluvia.png", "Árboles y lluvia", (
        (Panel("Tres árboles bajo la misma ráfaga", "Compara 0,00 s, 1,58 s y 1,92 s. Las ramillas del sauce tardan más en volver.",
               f"{ARBOL}/tira.png"),),
        (Panel("Cuatro respuestas a la lluvia", "La lata salpica, la toalla absorbe, la madera encerada escurre y el vidrio guarda un rastro.",
               "nivel_13_interacciones/lluvia_materiales/tira.png"),),
    )),
)


def envolver(texto, ancho):
    lineas = []
    linea = ""
    for palabra in texto.split():
        candidata = f"{linea} {palabra}".lstrip()
        if linea and NOTA.getlength(candidata) > ancho:
            lineas.append(linea)
            linea = palabra
        else:
            linea = candidata
    lineas.append(linea)
    return lineas


def dibujo_gris(ruta, ancho):
    with Image.open(PROYECTO / ruta) as original:
        if "A" in original.getbands() or "transparency" in original.info:
            frontal = original.convert("RGBA")
            blanco = Image.new("RGBA", frontal.size, "white")
            original_gris = Image.alpha_composite(blanco, frontal).convert("L")
        else:
            original_gris = original.convert("L")
    return ImageOps.contain(original_gris, (ancho, 920), Image.Resampling.LANCZOS)


def componer_fila(paneles):
    ancho = (ANCHO_UTIL - SEPARACION * (len(paneles) - 1)) // len(paneles)
    dibujos = [dibujo_gris(panel.png, ancho) for panel in paneles]
    notas = [envolver(panel.nota, ancho) for panel in paneles]
    y_dibujo = 55 + 32 * max(map(len, notas))
    fila = Image.new("L", (ANCHO_UTIL, y_dibujo + max(d.height for d in dibujos)), PAPEL)
    tinta = ImageDraw.Draw(fila)
    for i, (panel, lineas, dibujo) in enumerate(zip(paneles, notas, dibujos, strict=True)):
        x = i * (ancho + SEPARACION)
        if ENCABEZADO.getlength(panel.titulo) > ancho:
            raise ValueError(f"El título no cabe en su columna: {panel.titulo}")
        tinta.text((x, 0), panel.titulo, font=ENCABEZADO, fill=22, anchor="lt")
        for j, linea in enumerate(lineas):
            tinta.text((x, 43 + j * 32), linea, font=NOTA, fill=59, anchor="lt")
        fila.paste(dibujo, (x, y_dibujo))
        tinta.rectangle((x, y_dibujo, x + dibujo.width - 1, y_dibujo + dibujo.height - 1), outline=203)
    return fila


def componer_lamina(ruta, titulo, paneles_por_fila):
    filas = [componer_fila(paneles) for paneles in paneles_por_fila]
    alto = 187 + sum(fila.height for fila in filas) + SEPARACION * (len(filas) - 1) + MARGEN
    hoja = Image.new("L", (ANCHO, alto), PAPEL)
    tinta = ImageDraw.Draw(hoja)
    tinta.text((MARGEN, 32), "TRAZO NATURAL  /  NOCHE DEL 3 AL 4 DE DICIEMBRE", font=SERIE, fill=67, anchor="lt")
    tinta.text((MARGEN, 71), titulo, font=TITULO, fill=17, anchor="lt")
    tinta.line((MARGEN, 153, ANCHO - MARGEN, 153), fill=31, width=3)
    y = 187
    for fila in filas:
        hoja.paste(fila, (MARGEN, y))
        y += fila.height + SEPARACION
    destino = AQUI / ruta
    hoja.save(destino)
    with Image.open(destino) as comprobada:
        comprobada.load()
        if comprobada.mode != "L" or comprobada.size != hoja.size:
            raise ValueError(f"La lámina no conserva su tamaño o escala de grises: {ruta}")
    return list(hoja.size)


def comprobar_video(ruta):
    datos = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height:format=duration", "-of", "json", str(ruta),
    ])
    datos = json.loads(datos)
    pista, = datos["streams"]
    duracion = float(datos["format"]["duration"])
    if duracion <= 0:
        raise ValueError(f"Video sin duración: {ruta}")
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "1", "-i", str(ruta),
        "-map", "0:v:0", "-frames:v", "1", "-f", "null", "-",
    ], check=True)
    return dict(ancho=pista["width"], alto=pista["height"], duracion_s=duracion)


def comprobar_enlaces():
    texto = (AQUI / "LEEME.md").read_text(encoding="utf-8")
    enlaces = re.findall(r"\]\(([^)]+)\)", texto)
    if not enlaces:
        raise ValueError("LEEME.md no tiene enlaces para comprobar.")
    destinos = dict.fromkeys(enlaces)
    imagenes = {}
    videos = {}
    for destino in destinos:
        ruta = AQUI / destino
        if not ruta.is_file() or not ruta.stat().st_size:
            raise FileNotFoundError(f"El enlace no abre o está vacío: {destino}")
        if ruta.suffix.lower() == ".png":
            with Image.open(ruta) as original:
                imagenes[destino] = list(original.size)
                original.verify()
        elif ruta.suffix.lower() == ".mp4":
            videos[destino] = comprobar_video(ruta)
    return dict(enlaces=len(enlaces), destinos=len(destinos), png=imagenes, mp4=videos)


def main():
    laminas = {ruta: componer_lamina(ruta, titulo, filas) for ruta, titulo, filas in LAMINAS}
    comprobacion = comprobar_enlaces()
    salida = dict(laminas_grises=laminas, **comprobacion)
    (AQUI / "verificacion.json").write_text(json.dumps(salida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[MEDIDO] {len(laminas)} láminas grises, {comprobacion['enlaces']} enlaces, "
          f"{comprobacion['destinos']} destinos, {len(comprobacion['png'])} PNG y "
          f"{len(comprobacion['mp4'])} MP4 con el primer fotograma decodificado.")


if __name__ == "__main__":
    main()
