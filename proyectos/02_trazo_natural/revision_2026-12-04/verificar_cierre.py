"""Comprueba los destinos locales y los PNG enlazados en el cierre T99."""

from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from PIL import Image


AQUI = Path(__file__).resolve().parent
BUCLE = AQUI.parent / "bucle"
DOCUMENTOS = ("RESUMEN.md", "REVISAR_EN_LA_MANANA.md")


def comprobar_documento(documento):
    texto = documento.read_text(encoding="utf-8")
    enlaces = 0
    imagenes = 0
    for destino in re.findall(r"\]\(([^)\n]+)\)", texto):
        referencia = urlsplit(destino)
        if referencia.scheme or referencia.netloc or not referencia.path:
            continue
        ruta = documento.parent / unquote(referencia.path)
        if not ruta.is_file() or not ruta.stat().st_size:
            raise FileNotFoundError(f"{documento.name}: {destino}")
        enlaces += 1
        if ruta.suffix.lower() == ".png":
            with Image.open(ruta) as imagen:
                imagen.verify()
            imagenes += 1
    if not enlaces:
        raise ValueError(f"{documento.name} no contiene enlaces locales")
    return f"{documento.name}: {enlaces} enlaces locales y {imagenes} PNG comprobados."


if __name__ == "__main__":
    salida = "\n".join(comprobar_documento(BUCLE / nombre) for nombre in DOCUMENTOS)
    (AQUI / "verificacion_cierre.txt").write_text(salida + "\n", encoding="utf-8")
    print(salida)
