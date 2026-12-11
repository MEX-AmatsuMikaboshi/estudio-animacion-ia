"""Monta el aula, la estación, la tiendita y el tendedero con dibujos existentes."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
sys.path.insert(0, str(PROYECTO / "nivel_8_linea_limpia/volumen"))

from video_linea import ver_video

FPS, ANCHO, ALTO = 24, 1920, 1080
TOPE_LIGERO = 30_000_000
CORTE_TIENDA = 22  # Dibujo 11 del video de T74, expuesto en dos.


@dataclass(frozen=True)
class Toma:
    nombre: str
    archivo: str
    primero: int
    ultimo_exclusivo: int

    @property
    def cuadros(self):
        return self.ultimo_exclusivo-self.primero


TOMAS = (
    Toma("Salón", "nivel_9_fondos/salon/salon.png", 0, 42),
    Toma("Borrador", "nivel_14_efectos/gis/borrador_gis.mp4", 0, 62),
    Toma("Estación", "nivel_10_escenas/estacion/estacion.mp4", 18, 124),
    Toma("Tiendita", "nivel_10_escenas/tiendita/lata.mp4", 0, 88),
    Toma("Tendedero", "nivel_12_peso_en_movimiento/tendedero/tendedero.mp4", 12, 130),
)
PANELES = (
    (0, 0, "El salón vacío", "Los pupitres y las ventanas sitúan la salida."),
    (1, 40, "Cae el borrador", "El polvo de gis se abre después del golpe."),
    (2, 56, "Pasa el tren", "La ráfaga levanta el periódico."),
    (3, 0, "La tiendita", "Las repisas y el mostrador presentan el interior."),
    (3, 44, "Rueda la lata", "La anilla gira hasta que la lata se detiene."),
    (4, 38, "Viento en el tendedero", "La sábana ondea y la toalla tarda en asentarse."),
)
TOTAL = sum(t.cuadros for t in TOMAS)
INICIOS = np.cumsum([0, *(t.cuadros for t in TOMAS[:-1])]).tolist()


def cuadros(ruta, indices, ancho, alto):
    seleccion = "+".join(f"eq(n,{i})" for i in indices)
    datos = subprocess.check_output([
        "ffmpeg", "-v", "error", "-nostdin", "-filter_threads", "1", "-i", str(ruta),
        "-vf", f"select='{seleccion}',scale={ancho}:{alto}:flags=lanczos,format=gray",
        "-threads", "1", "-fps_mode", "passthrough", "-f", "rawvideo", "-",
    ])
    if len(datos) != ancho*alto*len(indices):
        raise ValueError(f"Cuadros incompletos de {ruta.name}: {indices}.")
    return np.frombuffer(datos, np.uint8).reshape(len(indices), alto, ancho)


def guion_grafico(ruta):
    ancho, alto = 432, 243
    hoja = Image.new("L", (1376, 760), 255)
    pincel = ImageDraw.Draw(hoja)
    titular = ImageFont.truetype("arialbd.ttf", 38)
    panel = ImageFont.truetype("arialbd.ttf", 22)
    detalle = ImageFont.truetype("arial.ttf", 17)
    pincel.text((24, 15), "Regreso de la escuela", fill=20, font=titular)
    pincel.text((24, 61), "Guion gráfico", fill=85, font=detalle)
    for i, (indice, fotograma, titulo, nota) in enumerate(PANELES):
        toma = TOMAS[indice]
        x, y = 24+448*(i%3), 103+323*(i//3)
        foto, = cuadros(PROYECTO / toma.archivo, [fotograma], ancho, alto)
        hoja.paste(Image.fromarray(foto), (x, y))
        pincel.rectangle((x-1, y-1, x+ancho, y+alto), outline=199)
        inicio = INICIOS[indice] + (CORTE_TIENDA if i == 4 else 0)
        tiempo = f"{inicio/FPS:.2f} s".replace(".", ",")
        pincel.text((x, y+254), titulo, fill=20, font=panel)
        pincel.text((x+ancho, y+257), tiempo, fill=75, font=detalle, anchor="ra")
        pincel.text((x, y+285), nota, fill=55, font=detalle)
    hoja.save(ruta)


def encode(ruta, entradas, filtros, qp):
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y",
                    "-filter_threads", "2", "-filter_complex_threads", "2",
                    *entradas, *filtros, "-an", "-c:v", "libx264", "-threads", "3",
                    "-qp", str(qp), "-g", "1", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(ruta)], check=True)


def montar(ruta):
    entradas, ramas = [], []
    for i, toma in enumerate(TOMAS):
        origen = PROYECTO / toma.archivo
        if origen.suffix == ".png":
            entradas.extend(["-loop", "1", "-framerate", str(FPS)])
        entradas.extend(["-i", str(origen)])
        ramas.append(f"[{i}:v]trim=start_frame={toma.primero}:end_frame={toma.ultimo_exclusivo},"
                     f"setpts=PTS-STARTPTS,setsar=1,format=yuv420p[s{i}]")
    rótulos = "".join(f"[s{i}]" for i in range(len(TOMAS)))
    ramas.append(f"{rótulos}concat=n={len(TOMAS)}:v=1:a=0[out]")
    encode(ruta, entradas, ["-filter_complex", ";".join(ramas), "-map", "[out]"], 15)


def medir_cortes(ruta):
    muestra = [i+j for i, toma in zip(INICIOS, TOMAS, strict=True) for j in (0, toma.cuadros-1)]
    salida = cuadros(ruta, muestra, 256, 144).astype(np.int16)
    resultado = []
    for i, toma in enumerate(TOMAS):
        origen = PROYECTO / toma.archivo
        indices = [0] if origen.suffix == ".png" else [toma.primero, toma.ultimo_exclusivo-1]
        esperado = cuadros(origen, indices, 256, 144)
        errores = np.abs(salida[2*i:2*i+2]-esperado).mean(axis=(1, 2))
        if errores.max() > 4:
            raise ValueError(f"{toma.nombre} no coincide con los extremos del original: {errores}.")
        resultado.append(dict(toma=toma.nombre, original=toma.archivo, inicio_s=INICIOS[i]/FPS,
                              cuadros=toma.cuadros, primer_origen=toma.primero,
                              fin_origen_exclusivo=toma.ultimo_exclusivo,
                              error_gris_extremos_0_255=errores.tolist()))
    return resultado


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--guion", action="store_true")
    args = parser.parse_args()
    if args.guion:
        guion_grafico(AQUI / "guion_grafico.png")
        return
    with TemporaryDirectory(dir=AQUI, prefix=".montaje_") as carpeta:
        temporal = Path(carpeta)
        guion_grafico(temporal / "guion_grafico.png")
        original = temporal / "regreso_de_la_escuela.mp4"
        ligero = temporal / "regreso_de_la_escuela_ligero.mp4"
        montar(original)
        datos = ver_video(original, ANCHO, ALTO, FPS, TOTAL//2)
        cortes = medir_cortes(original)
        encode(ligero, ["-i", str(original)], [], 29)
        tamaño = ligero.stat().st_size
        if tamaño >= TOPE_LIGERO:
            raise ValueError(f"La copia ligera pesa {tamaño} bytes y debe quedar por debajo de {TOPE_LIGERO}.")
        datos_ligero = ver_video(ligero, ANCHO, ALTO, FPS, TOTAL//2)
        datos_ligero["cortes"] = medir_cortes(ligero)
        medidas = dict(duracion_s=TOTAL/FPS, video=datos, cortes=cortes,
                       bytes_original=original.stat().st_size, bytes_ligero=tamaño,
                       video_ligero=datos_ligero)
        (temporal / "medidas.json").write_text(json.dumps(medidas, ensure_ascii=False, indent=2)+"\n",
                                               encoding="utf-8")
        for archivo in temporal.iterdir():
            archivo.replace(AQUI / archivo.name)
    print(f"{TOTAL} cuadros en {TOTAL/FPS:.3f} s. Copia ligera de {tamaño} bytes.", flush=True)


if __name__ == "__main__":
    main()
