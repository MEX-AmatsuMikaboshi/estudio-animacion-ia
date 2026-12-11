"""Regenera la calle por lotes y verifica el MP4 después de liberar la mano."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
sys.path.insert(0, str(PROYECTO / "nivel_8_linea_limpia/volumen"))
from video_linea import ver_video


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def carpeta_de_lotes():
    c = PROYECTO / "catalogo_objetos"
    rutas = [AQUI / n for n in ("generar.py", "movimiento.py", "plano.json")]
    rutas += [c / n / "guion.json" for n in ("puerta", "alcantarilla", "bote_basura", "balon")]
    rutas.append(c / "mobiliario_calle.py")
    version = sha256()
    for ruta in rutas:
        version.update(ruta.read_bytes())
    return AQUI / f".cuadros_{version.hexdigest()[:12]}"


def dibujar_lotes(carpeta, n):
    def pendientes():
        return [i for i in range(n) if not all((carpeta / f"{i:03}.{ext}").is_file() for ext in ("json", "png"))]

    sin_avance = 0
    while faltan := pendientes():
        inicio = faltan[0]
        comando = [sys.executable, "-I", "-B", "-X", "utf8", str(AQUI / "generar.py"),
                   "--lote", str(inicio), str(min(inicio+6, n)), "--salida-lote", str(carpeta)]
        ejecucion = subprocess.run(comando)
        if ejecucion.returncode:
            sin_avance = sin_avance + 1 if pendientes() == faltan else 0
            if sin_avance >= 2:
                raise RuntimeError(f"Dos lotes fallaron sin avance. Se conservaron los dibujos en {carpeta.name}.")
            print(f"Lote interrumpido con código {ejecucion.returncode}. Se conservan los dibujos terminados.", flush=True)


def tira(ruta, mp4, indices, fps):
    w, h = 384, 216
    seleccion = "+".join(f"eq(n,{2*i})" for i in indices)
    datos = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf",
                                     f"select='{seleccion}',scale={w}:{h}:flags=lanczos",
                                     "-threads", "1", "-fps_mode", "passthrough", "-pix_fmt", "rgb24",
                                     "-f", "rawvideo", "-"])
    tamaño = w*h*3
    if len(datos) != tamaño*len(indices):
        raise ValueError("Faltan dibujos al decodificar la tira.")
    hoja = Image.new("RGB", (4*w+30, 2*(h+28)+6), "white")
    texto = ImageDraw.Draw(hoja)
    fuente = ImageFont.truetype("arial.ttf", 15)
    for k, i in enumerate(indices):
        x, y = (k % 4)*(w+10), (k // 4)*(h+28)
        hoja.paste(Image.frombytes("RGB", (w, h), datos[k*tamaño:(k+1)*tamaño]), (x, y))
        texto.text((x+6, y+h+2), f"{i/fps:.2f} s", fill="black", font=fuente)
    hoja.save(ruta)


def completar(plano, carpeta):
    n, fps = plano["dibujos"], plano["dibujos_por_segundo"]
    datos = leer(carpeta / "escena.json")
    cuadros = [leer(carpeta / f"{i:03}.json") for i in range(n)]
    comparaciones = sum(d["comparaciones"] for d in cuadros)
    desacuerdos = sum(d["desacuerdos"] for d in cuadros)
    if desacuerdos or not comparaciones:
        raise ValueError(f"Visibilidad: {desacuerdos} desacuerdos en {comparaciones} comparaciones.")
    corte = plano["corte"]
    if not all(any(k.startswith(prefijo) for k in d["guias"])
               for prefijo in ("puerta_", "tapa_", "bote_", "cuarto_canto")
               for d in cuadros[:corte]):
        raise ValueError("Falta una pieza del fondo en la toma general.")
    dibujos_quietos = [d["dibujo"] for d in cuadros if d["fase"] == "reposo"]
    firmas_reposo = {sha256((carpeta / f"{i:03}.png").read_bytes()).hexdigest() for i in dibujos_quietos}
    if len(firmas_reposo) != 1 or len(dibujos_quietos) < 2:
        raise ValueError("Los dibujos del reposo deben ser idénticos durante la espera final.")

    with TemporaryDirectory(dir=AQUI, prefix=".video_") as temporal:
        salida = Path(temporal)
        ruta = salida / "calle_balon.mp4"
        comando = ["ffmpeg", "-v", "error", "-y", "-threads", "2", "-framerate", str(fps), "-i",
                   str(carpeta / "%03d.png"), "-an", "-vf", f"fps={2*fps}", "-c:v", "libx264",
                   "-threads", "2", "-pix_fmt", "yuv420p", "-qp", "17", "-g", "1", "-movflags", "+faststart", str(ruta)]
        subprocess.run(comando, check=True)
        video = ver_video(ruta, *plano["cuadro"], 2*fps, n)
        movimiento = datos["movimiento"]
        indices = [2, corte-1, round(movimiento["despegue_s"]*fps), round(movimiento["primer_impacto_s"]*fps),
                   *[round(r["cima_s"]*fps) for r in movimiento["rebotes"]],
                   round((movimiento["asienta_s"]+.45)*fps), n-6]
        if indices != sorted(set(indices)):
            raise ValueError(f"La tira requiere ocho dibujos distintos en orden temporal: {indices}.")
        tira(salida / "tira.png", ruta, indices, fps)
        (salida / "calle.png").write_bytes((carpeta / "005.png").read_bytes())
        datos.update(video=video, comparaciones=comparaciones, desacuerdos=desacuerdos,
                     reposo=dict(dibujos=len(dibujos_quietos), firmas_distintas=len(firmas_reposo)), cuadros=cuadros)
        (salida / "medidas.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)
    print(f"Video comprobado: {2*n} cuadros, {comparaciones} comparaciones, {desacuerdos} desacuerdos.")


if __name__ == "__main__":
    plano = leer(AQUI / "plano.json")
    carpeta = carpeta_de_lotes()
    dibujar_lotes(carpeta, plano["dibujos"])
    completar(plano, carpeta)
