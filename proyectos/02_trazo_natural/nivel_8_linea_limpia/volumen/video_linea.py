"""Comprueba el formato, la exposición en dos y la ausencia de color del MP4."""
import json
import re
import subprocess


def ver_video(ruta, ancho, alto, fps, dibujos):
    datos = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                     "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames",
                                     "-of", "json", str(ruta)])
    media = json.loads(datos)["streams"][0]
    if (media["width"], media["height"], media["r_frame_rate"], int(media["nb_read_frames"])) != (
            ancho, alto, f"{fps}/1", 2*dibujos):
        raise ValueError(media)
    salida = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(ruta), "-f", "framemd5", "-"], text=True)
    firmas = [fila.rsplit(",", 1)[-1].strip() for fila in salida.splitlines() if not fila.startswith("#")]
    pares = sum(a == b for a, b in zip(firmas[::2], firmas[1::2], strict=True))
    if pares != dibujos:
        raise ValueError(f"Se conservaron {pares} pares de {dibujos}.")
    estadisticas = subprocess.check_output(["ffmpeg", "-v", "error", "-nostdin", "-i", str(ruta), "-an", "-vf",
                                            "signalstats,metadata=print:file=-", "-f", "null", "-"], text=True)
    croma = [int(x) for x in re.findall(r"^lavfi\.signalstats\.(?:UMIN|UMAX|VMIN|VMAX)=(\d+)",
                                       estadisticas, re.MULTILINE)]
    if len(croma) != 8*dibujos or set(croma) != {128}:
        raise ValueError("El MP4 debe tener crominancia neutra en todos los cuadros.")
    return dict(**media, pares_identicos=pares, croma_min=min(croma), croma_max=max(croma))
