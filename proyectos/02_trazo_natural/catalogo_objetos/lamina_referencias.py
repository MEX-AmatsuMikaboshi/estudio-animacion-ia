"""Lámina en gris: los cuatro objetos medidos en dibujos de referencia junto a los que ya tenía el catálogo.

Toma una casilla de la hoja de 24 vistas de cada entrada (no vuelve a dibujar nada).
Desde la raíz del estudio: python -I -B -X utf8 proyectos/02_trazo_natural/catalogo_objetos/lamina_referencias.py
"""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from generar import td

CASILLA, ALTO_CASILLA, ESCALA = 236, 260, 1.45
# (entrada, fila, columna de la hoja, nota)
NUEVAS = (
    ("silla_respaldo_alto", 1, 0, "1081 mm · respaldo inclinado 10°"),
    ("mesa_terraza", 0, 0, "faldón alto · ojo a la altura del tablero"),
    ("taza_asa_d", 1, 0, "asa en \"D\" cargada arriba"),
    ("taza_labio_grueso", 1, 0, "labio de 10.8 mm · banda pareja"),
)
ANTES = (
    ("silla_barrotes", 1, 0, "900 mm · respaldo recto"),
    ("mesa", 1, 0, "1250 × 750 mm · sin faldón"),
    ("taza_jarro", 1, 0, "asa de elipse"),
    ("taza", 1, 0, "baja y ancha · pared de 6 mm"),
)


def casilla(entrada, fila, columna):
    with Image.open(AQUI / entrada / "hoja_vistas.png") as hoja:
        x, y = columna*CASILLA, fila*ALTO_CASILLA
        recorte = hoja.convert("L").crop((x, y, x+CASILLA, y+CASILLA))
    lado = round(CASILLA*ESCALA)
    return recorte.resize((lado, lado), Image.LANCZOS)


def main():
    lado = round(CASILLA*ESCALA)
    ancho, alto_fila = 4*lado+5*24, lado+92
    lamina = Image.new("L", (ancho, 120+2*alto_fila+40), 255)
    papel = ImageDraw.Draw(lamina)
    papel.text((30, 26), "Aprendido de dibujos de referencia", font=td._fuente(36), fill=20)
    papel.text((30, 72), "Arriba, lo nuevo: medidas sacadas de la reconstrucción 3D, dibujado con nuestra mano. "
               "Abajo, lo que ya tenía el catálogo.", font=td._fuente(18), fill=70)
    for f, (titulo, entradas) in enumerate((("Nuevo", NUEVAS), ("Lo que ya teníamos", ANTES))):
        arriba = 120+f*alto_fila
        papel.text((30, arriba), titulo, font=td._fuente(22), fill=40)
        for c, (entrada, fila, columna, nota) in enumerate(entradas):
            izquierda = 24+c*(lado+24)
            lamina.paste(casilla(entrada, fila, columna), (izquierda, arriba+26))
            nombre = json.loads((AQUI / entrada / "guion.json").read_text(encoding="utf-8"))["nombre"]
            if len(nombre) > 34:
                nombre = nombre[:nombre.rfind(" ", 0, 34)] + "…"
            papel.text((izquierda+6, arriba+lado+30), nombre, font=td._fuente(19), fill=25)
            papel.text((izquierda+6, arriba+lado+56), nota, font=td._fuente(16), fill=85)
    lamina.save(AQUI / "lamina_referencias.png")
    print("lámina lista:", lamina.size)


if __name__ == "__main__":
    main()
