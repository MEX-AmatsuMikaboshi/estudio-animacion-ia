"""T58. Refuerza el agua del alero y compara ambos cortes de Tarde de lluvia."""
from dataclasses import replace
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generar import Alero, AQUI, CORTE_CALLE, CUADRO, FPS, INICIO_RECAMARA, codificar, cocina, extraer, guardar, ver_video


DIBUJOS_ALERO = 34
CORTE_NUEVO = CORTE_CALLE + DIBUJOS_ALERO
ORIGINAL = AQUI / "tarde_de_lluvia.mp4"
DESTINO = AQUI / "pulido"


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *map(str, args)], check=True)


def firmas(ruta):
    salida = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(ruta), "-f", "framemd5", "-"], text=True)
    return [s.rsplit(",", 1)[-1].strip() for s in salida.splitlines() if not s.startswith("#")]


def reforzar(alero):
    peso_original = alero.lluvia.peso

    def peso(nombre, linea, tamano):
        base = peso_original(nombre, linea, tamano)
        if nombre != "lluvia_alero":
            return base
        etiqueta = linea.extra["nombre"]
        grosor = 3.65 if etiqueta.endswith("_0") else 2.95
        if etiqueta.startswith("borde_"):
            grosor = 2.25
        return replace(base, grosor=grosor)

    alero.lluvia.peso = peso


def hoja(ruta, nueva):
    indices = (47, 63, 76, 92)
    ancho, alto, paso = 456, 256, 470
    imagen = Image.new("RGB", (1900, 647), "white")
    tinta = ImageDraw.Draw(imagen)
    titulo = ImageFont.truetype("arialbd.ttf", 28)
    rotulo = ImageFont.truetype("arial.ttf", 19)
    tinta.text((16, 9), "Tarde de lluvia · el corte hacia la recámara", font=titulo, fill="#111")
    for fila, (nombre, video) in enumerate((("T57 · alero de 4 s", ORIGINAL), ("T58 · alero de 2,83 s", nueva))):
        y = 53 + fila * 290
        tinta.text((16, y), nombre, font=rotulo, fill="#111")
        for i, cuadro in enumerate(extraer(video, indices, ancho, alto)):
            x = 16 + i * paso
            cinta = f"{indices[i] / FPS:.2f} s".replace(".", ",")
            tinta.text((x + ancho, y), cinta, font=rotulo, fill="#333", anchor="ra")
            imagen.paste(cuadro, (x, y + 27))
    imagen.save(ruta)


def comparar_video(ruta, nueva):
    encabezado = ruta.with_name("encabezado.png")
    banda = Image.new("RGB", (1920, 36), "white")
    tinta = ImageDraw.Draw(banda)
    letra = ImageFont.truetype("arial.ttf", 22)
    tinta.text((14, 5), "T57 · alero de 4 s", font=letra, fill="#111")
    tinta.text((974, 5), "T58 · alero de 2,83 s", font=letra, fill="#111")
    banda.save(encabezado)
    filtros = (
        "[0:v]setpts=PTS-STARTPTS,scale=960:540[a];"
        "[1:v]setpts=PTS-STARTPTS,scale=960:540[b];"
        "[a][b]hstack,pad=1920:576:0:36:white[par];[par][2:v]overlay=0:0"
    )
    ffmpeg("-ss", "2.5", "-i", ORIGINAL, "-ss", "2.5", "-i", nueva, "-i", encabezado,
           "-t", "6.25", "-filter_complex", filtros, "-an", "-c:v", "libx264", "-crf", "17",
           "-threads", "3", "-pix_fmt", "yuv420p", "-movflags", "+faststart", ruta)


def main():
    cocina.torch.set_num_threads(2)
    DESTINO.mkdir(exist_ok=True)
    base = firmas(ORIGINAL)
    with TemporaryDirectory(dir=DESTINO, prefix=".render_") as carpeta:
        temporal = Path(carpeta)
        alero = Alero()
        reforzar(alero)
        plano = temporal / "alero.mp4"
        codificar(plano, CUADRO, DIBUJOS_ALERO, FPS, lambda i: alero.dibujar(CORTE_CALLE + i))
        datos = alero.medidas()
        ffmpeg("-i", ORIGINAL, "-t", CORTE_CALLE / FPS, "-an", "-c", "copy", temporal / "calle.mp4")
        ffmpeg("-ss", INICIO_RECAMARA / FPS, "-i", ORIGINAL, "-an", "-c", "copy", temporal / "interiores.mp4")
        lista = temporal / "montaje.txt"
        lista.write_text("file calle.mp4\nfile alero.mp4\nfile interiores.mp4\n", encoding="ascii")
        nueva = temporal / "tarde_de_lluvia_pulido.mp4"
        ffmpeg("-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", "-movflags", "+faststart", nueva)
        hechas = len(base) // 2 - (INICIO_RECAMARA - CORTE_NUEVO)
        formato = ver_video(nueva, *CUADRO, 2 * FPS, hechas)
        pulido = firmas(nueva)
        if base[:2 * CORTE_CALLE] != pulido[:2 * CORTE_CALLE] or base[2 * INICIO_RECAMARA:] != pulido[2 * CORTE_NUEVO:]:
            raise ValueError("Se modificaron cuadros fuera del plano del alero.")
        archivos = [nueva, temporal / "comparacion_de_ritmo.png", temporal / "comparacion_de_ritmo.mp4",
                    temporal / "medidas.json"]
        hoja(archivos[1], nueva)
        comparar_video(archivos[2], nueva)
        guardar(archivos[3], dict(video=formato, alero=datos, cuadros_reutilizados=len(base) - 2 * (INICIO_RECAMARA - CORTE_CALLE),
                                  inicio_alero_s=CORTE_CALLE / FPS, alero_original_s=(INICIO_RECAMARA-CORTE_CALLE) / FPS,
                                  alero_pulido_s=DIBUJOS_ALERO / FPS, entrada_original_s=INICIO_RECAMARA / FPS,
                                  entrada_pulida_s=CORTE_NUEVO / FPS, duracion_pulida_s=hechas / FPS))
        for archivo in archivos:
            archivo.replace(DESTINO / archivo.name)


if __name__ == "__main__":
    main()
