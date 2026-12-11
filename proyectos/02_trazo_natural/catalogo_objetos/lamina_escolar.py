"""Dibuja una lámina en gris con las cuatro entradas de T80."""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageOps

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from generar import Vistas, td, torch


ENTRADAS = (
    ("mochila_lona", "Lona · costuras y pliegues bajo el cierre", 221, 17),
    ("botella_agua_pet", "PET delgado · canto fino y abolladura", 144, 12),
    ("lonchera", "Plástico rígido · tapa con broches", 204, 32),
    ("estuche_lapices", "Tela · cierre, pespunte y extremos blandos", 204, 33),
)


def main():
    torch.set_num_threads(3)
    lamina = Image.new("L", (1280, 1060), 255)
    papel = ImageDraw.Draw(lamina)
    papel.text((58, 37), "Lo que se lleva a la escuela", font=td._fuente(38), fill=20)
    papel.line((58, 103, 1222, 103), fill=176, width=1)
    papel.line((640, 137, 640, 1003), fill=220, width=1)
    papel.line((58, 564, 1222, 564), fill=220, width=1)
    for i, (nombre, detalle, giro, altura) in enumerate(ENTRADAS):
        guion = json.loads((AQUI / nombre / "guion.json").read_text(encoding="utf-8"))
        vistas = Vistas(guion)
        imagen, *_ = vistas.tomar(giro, altura)
        gris = imagen.convert("L")
        caja = ImageOps.invert(gris).point(lambda nivel: 255 if nivel > 12 else 0).getbbox()
        if caja is None:
            raise ValueError(f"No hay líneas en el dibujo de {nombre}.")
        imagen = gris.crop(caja)
        imagen.thumbnail((494, 363), Image.Resampling.LANCZOS)
        izquierda, arriba = 58 + (i % 2) * 600, 122 + (i // 2) * 447
        lamina.paste(imagen, (izquierda + (564-imagen.width)//2, arriba + (367-imagen.height)//2))
        papel.text((izquierda+8, arriba+376), guion["nombre"], font=td._fuente(26), fill=25)
        papel.text((izquierda+8, arriba+410), detalle, font=td._fuente(17), fill=76)
    lamina.save(AQUI / "lamina_escolar.png")


if __name__ == "__main__":
    main()
