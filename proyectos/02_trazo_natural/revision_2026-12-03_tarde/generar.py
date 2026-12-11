"""Reúne las pruebas de la tarde a partir de los originales del estudio."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageOps

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parent
T52 = "nivel_13_interacciones"
T53 = "nivel_14_efectos"
T54 = "nivel_10_escenas/parque_columpio"
T59 = "escalon_3_organico/peso"
T62 = "nivel_12_peso_en_movimiento/tres_vasos"
T63 = "nivel_12_peso_en_movimiento/periodico"
T65 = "nivel_11_materiales/reflejos"
LLUVIA = "nivel_15_corto/tarde_de_lluvia"
VIENTO = "nivel_15_corto/manana_de_viento"
PERRO = "../../investigacion/14_trazo_natural/perro"

MARGEN = 32
ANCHO, ALTO = 496, 279
SALTO = ANCHO+15
PAPEL = 2*MARGEN+2*SALTO+ANCHO


@dataclass(frozen=True)
class Muestra:
    nombre: str
    video: str
    original: str
    dibujos: tuple[int, ...]
    pies: tuple[str, ...]


INTERACCIONES = (
    Muestra("El libro y el celular hunden la cama", f"{T52}/cama/cama.mp4", f"{T52}/cama/tira.png", (4, 7, 37),
            ("El libro cae", "La cobija se hunde", "El celular hunde el borde")),
    Muestra("La pluma se desliza al abrir el cajón", f"{T52}/cajon/cajon.mp4", f"{T52}/cajon/tira.png", (0, 14, 30),
            ("Cajón cerrado", "Los objetos se desplazan", "El cajón queda abierto")),
    Muestra("La silla empuja el mantel", f"{T52}/mantel/mantel.mp4", f"{T52}/mantel/tira.png", (7, 20, 31),
            ("Se acerca el respaldo", "El dobladillo sube", "El paño vuelve poco a poco")),
    Muestra("El libro hunde el cojín del sofá", f"{T52}/sala/sala_interacciones.mp4", f"{T52}/sala/tira.png", (4, 13, 28),
            ("El libro cae", "El cojín cede", "El libro queda apoyado")),
    Muestra("La mesa arruga la alfombra", f"{T52}/sala/sala_interacciones.mp4", "nivel_9_fondos/sala/sala.png", (35, 49, 64),
            ("La pata empieza a avanzar", "Se levanta una arruga", "La arruga permanece")),
)
EFECTOS = (
    Muestra("El grifo llena un vaso", f"{T53}/agua/agua.mp4", f"{T53}/agua/tira.png", (6, 19, 40),
            ("Se abre el grifo", "Sube el agua", "El chorro se corta")),
    Muestra("El vapor de la taza", f"{T53}/vapor/vapor.mp4", f"{T53}/vapor/tira.png", (5, 20, 41),
            ("Nace una voluta", "Sube y se tuerce", "Se deshace en el aire")),
    Muestra("La lluvia moja la calle", f"{T53}/lluvia_calle/lluvia_calle.mp4", f"{T53}/lluvia_calle/tira.png", (2, 21, 47),
            ("Banqueta seca", "Primeras ondas", "Lluvia en varias capas")),
    Muestra("La corriente apaga la vela", f"{T53}/vela/vela.mp4", f"{T53}/vela/tira.png", (17, 33, 44),
            ("La llama parpadea", "El viento inclina la llama", "Sube un hilo de humo")),
)
MOVIMIENTO = (
    Muestra("El columpio vacío", f"{T54}/parque_columpio.mp4", f"{T54}/tira.png", (18, 32, 70),
            ("El asiento sube", "El asiento vuelve", "El movimiento se apaga")),
    Muestra("El árbol con viento", f"{T59}/arbol.mp4", f"{T59}/arbol_tira.png", (0, 19, 34),
            ("Copa en reposo", "Las puntas se doblan", "La copa vuelve")),
    Muestra("Una gota dobla la margarita", f"{T59}/margarita.mp4", f"{T59}/margarita_tira.png", (11, 15, 23),
            ("La gota se acerca", "El tallo cede", "La flor recupera su altura")),
    Muestra("Tres vasos, tres caídas", f"{T62}/tres_vasos.mp4", f"{T62}/tira.png", (18, 68, 116),
            ("Plástico · rebota", "Vidrio · se rompe", "Metal · rebote corto")),
    Muestra("El periódico se abre con el viento", f"{T63}/periodico.mp4", f"{T63}/tira.png", (12, 22, 48),
            ("La hoja plegada gira", "Se pega contra el bote", "Resbala a la banqueta")),
)

GRANDE = ImageFont.truetype("arialbd.ttf", 36)
TITULO = ImageFont.truetype("arialbd.ttf", 24)
TEXTO = ImageFont.truetype("arial.ttf", 19)


def leer(ruta):
    return json.loads((BASE/ruta).read_text(encoding="utf-8"))


def cuadros(video, dibujos):
    ruta = BASE/video
    filtro = "+".join(f"eq(n,{2*i})" for i in dibujos)
    datos = subprocess.check_output(["ffmpeg", "-v", "error", "-threads", "1", "-i", str(ruta),
                                     "-vf", f"select='{filtro}',scale={ANCHO}:{ALTO}:flags=lanczos",
                                     "-threads", "1", "-fps_mode", "passthrough", "-f", "rawvideo",
                                     "-pix_fmt", "gray", "-"])
    tam = ANCHO*ALTO
    if len(datos) != tam*len(dibujos):
        raise ValueError(f"Faltan fotogramas en {ruta.name}: {dibujos}.")
    return [Image.frombytes("L", (ANCHO, ALTO), datos[i:i+tam]) for i in range(0, len(datos), tam)]


def pagina(titulo, alto, subtitulo=None):
    hoja = Image.new("L", (PAPEL, alto), 255)
    texto = ImageDraw.Draw(hoja)
    texto.text((MARGEN, 18), titulo, fill=19, font=GRANDE)
    if subtitulo:
        texto.text((MARGEN, 64), subtitulo, fill=65, font=TEXTO)
    return hoja, texto


def recuadro(hoja, pincel, foto, x, y):
    hoja.paste(foto, (x, y))
    pincel.rectangle((x, y, x+foto.width-1, y+foto.height-1), outline=206)


def lamina(ruta, titulo, muestras):
    alto_fila = ALTO+89
    hoja, texto = pagina(titulo, 86+len(muestras)*alto_fila, "Tres momentos de cada prueba")
    for j, m in enumerate(muestras):
        y = 98+j*alto_fila
        texto.text((MARGEN, y), m.nombre, fill=26, font=TITULO)
        for i, (foto, pie) in enumerate(zip(cuadros(m.video, m.dibujos), m.pies, strict=True)):
            x = MARGEN+i*SALTO
            recuadro(hoja, texto, foto, x, y+34)
            texto.text((x+3, y+ALTO+43), pie, fill=47, font=TEXTO)
    hoja.save(AQUI/ruta)


def cortos():
    lluvia = leer(f"{LLUVIA}/planos.json")
    pulido = leer(f"{LLUVIA}/pulido/medidas.json")
    lluvia[1] = dict(lluvia[1], dibujos=round(pulido["alero_pulido_s"]*12))
    pasos = []
    inicio = 0
    for p in lluvia:
        pasos.append(inicio + min(p["muestra"], p["dibujos"]-1))
        inicio += p["dibujos"]
    viento = leer(f"{VIENTO}/planos.json")
    for salida, titulo, video, planos, indices in (
        ("01_tarde_de_lluvia.png", "Tarde de lluvia", f"{LLUVIA}/pulido/tarde_de_lluvia_pulido.mp4",
         [p["nombre"] for p in lluvia], pasos),
        ("02_manana_de_viento.png", "Mañana de viento en el parque", f"{VIENTO}/manana_de_viento.mp4",
         [p["titulo"] for p in viento], [p["testigo"] for p in viento]),
    ):
        hoja, texto = pagina(titulo, 754, "Un fotograma por plano, en orden de aparición")
        for i, (foto, nombre, indice) in enumerate(zip(cuadros(video, indices), planos, indices, strict=True)):
            x, y = MARGEN+(i % 3)*SALTO, 99+(i//3)*(ALTO+50)
            recuadro(hoja, texto, foto, x, y)
            texto.text((x+3, y+ALTO+8), nombre, fill=35, font=TEXTO)
            tiempo = f"{indice/12:.2f}".replace(".", ",")
            texto.text((x+ANCHO-3, y+ALTO+8), f"{tiempo} s", anchor="rt", fill=77, font=TEXTO)
        hoja.save(AQUI/salida)


def reflejos():
    with Image.open(BASE/T65/"antes_y_despues.png") as original:
        original.convert("L").save(AQUI/"06_reflejos.png")


def perro():
    with Image.open(BASE/PERRO/"construccion_perro.png") as imagen:
        hoja = ImageOps.contain(imagen.convert("L"), (PAPEL, 1200), Image.Resampling.LANCZOS)
        hoja.save(AQUI/"07_perro.png")


def resumen():
    lineas = ["# Revisión de la tarde del 3 de diciembre", "",
              "Los dos cortos abren la revisión. Las demás láminas reúnen las pruebas de telas, agua y viento. "
              "La última contiene la propuesta de construcción del perro, pendiente de tu decisión.", "",
              "## Los cortos", "",
              f"- **Tarde de lluvia.** La lluvia pasa de la calle a la recámara y la cocina. "
              f"[Tira de la revisión](01_tarde_de_lluvia.png) · [Video pulido](../{LLUVIA}/pulido/tarde_de_lluvia_pulido.mp4) "
              f"· [Video anterior](../{LLUVIA}/tarde_de_lluvia.mp4) · [Guion gráfico original](../{LLUVIA}/guion_grafico.png).",
              f"- **Mañana de viento en el parque.** Una hoja guía la mirada del árbol al columpio y termina junto a la margarita. "
              f"[Tira de la revisión](02_manana_de_viento.png) · [Video](../{VIENTO}/manana_de_viento.mp4) "
              f"· [Guion gráfico original](../{VIENTO}/guion_grafico.png).", ""]
    for titulo, ruta, muestras in (("Objetos y telas", "03_interacciones.png", INTERACCIONES),
                                  ("Agua, lluvia y fuego", "04_efectos.png", EFECTOS),
                                  ("Viento, peso y rebote", "05_movimiento.png", MOVIMIENTO)):
        lineas.extend([f"## {titulo}", "", f"[Abrir la lámina]("+ruta+").", ""])
        for m in muestras:
            lineas.append(f"- **{m.nombre}.** [Original](../{m.original}) · [Video](../{m.video}).")
        lineas.append("")
    lineas.extend(["## Los reflejos", "",
                   f"El lavabo aparece en el espejo, el bote se refleja en el charco y la ventana conserva unas líneas tenues. "
                   f"[Lámina](06_reflejos.png) · [Original](../{T65}/antes_y_despues.png) · [Video del charco](../{T65}/charco.mp4).", "",
                   "## La propuesta del perro", "",
                   f"La hoja muestra el perro de perfil y de tres cuartos, además del orden de apoyo de las patas. "
                   f"La propuesta compara tres tipos de cuerpo. "
                   f"[Lámina](07_perro.png) · [Original](../{PERRO}/construccion_perro.png) "
                   f"· [Propuesta e investigación](../{PERRO}/PROPUESTA.md).", "",
                   "## Regenerar las láminas", "", "Desde la raíz del estudio.", "", "```powershell",
                   "python -I -B -X utf8 proyectos/02_trazo_natural/revision_2026-12-03_tarde/generar.py", "```", ""])
    contenido = "\n".join(lineas)
    enlaces = re.findall(r"\]\(([^)]+)\)", contenido)
    faltantes = [ruta for ruta in enlaces if not (AQUI/ruta).is_file()]
    if faltantes:
        raise FileNotFoundError(f"Enlaces incompletos: {faltantes}")
    (AQUI/"LEEME.md").write_text(contenido, encoding="utf-8")
    print(f"{len(enlaces)} enlaces verificados", flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pruebas-previas", action="store_true", help="Prepara las láminas con las pruebas T52–T63.")
    args = cli.parse_args()
    lamina("03_interacciones.png", "Objetos y telas", INTERACCIONES)
    lamina("04_efectos.png", "Agua, lluvia y fuego", EFECTOS)
    lamina("05_movimiento.png", "Viento, peso y rebote", MOVIMIENTO)
    perro()
    if not args.pruebas_previas:
        cortos()
        reflejos()
        resumen()


if __name__ == "__main__":
    main()
