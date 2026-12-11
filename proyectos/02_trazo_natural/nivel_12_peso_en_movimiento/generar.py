"""Dibuja los planos de T47 por lotes, con la mano y la tinta digital del estudio."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parent
FPS = 12
CUADRO = (1920, 1080)

# Se importan los módulos de render sólo en el proceso que los va a usar.
sys.path[:0] = [str(AQUI), str(PROYECTO / "nivel_11_materiales")]

PLANOS = {
    "almohada": (34, (0, 5, 7, 9, 10, 12, 16, 30)),
    "libro_y_papel": (39, (0, 4, 6, 9, 13, 19, 26, 36)),
    "cortina": (44, (0, 6, 10, 14, 19, 25, 33, 42)),
}


def cargar(nombre):
    modulo = __import__(nombre)
    return modulo.preparar(CUADRO)


def datos_de_tinta(registro):
    return {k: registro[k] for k in ("comparaciones", "desacuerdos", "guias")}


def dibujar(nombre, carpeta, inicio, fin, ligero=False):
    from cama import Entintador, cocina, guardar

    cocina.torch.set_num_threads(2)
    plano, escena, tinta, _ = cargar(nombre)
    if ligero:
        plano = dict(plano, cuadro=(1280, 720))
    mano = Entintador()
    for i in range(inicio, fin):
        piezas, extras = escena(i/FPS)
        imagen, registro = mano.dibujar(piezas, plano, True, extras, pesos=tinta)
        imagen.save(carpeta / f"{i:03}.png")
        guardar(carpeta / f"{i:03}.json", datos_de_tinta(registro))
        print(f"{nombre}: dibujo {i+1}", flush=True)


def producir(nombre, n, indices, mediciones, carpeta):
    sys.path[:0] = [str(PROYECTO / "nivel_8_linea_limpia/volumen"),
                    str(PROYECTO / "nivel_10_escenas/calle_balon")]
    from renderizar import leer, tira, ver_video

    datos = [leer(carpeta / f"{i:03}.json") for i in range(n)]
    comparaciones = sum(r["comparaciones"] for r in datos)
    desacuerdos = sum(r["desacuerdos"] for r in datos)
    if not comparaciones or desacuerdos:
        raise ValueError(f"Visibilidad: {desacuerdos} desacuerdos en {comparaciones} muestras.")
    firmas = [sha256((carpeta / f"{i:03}.png").read_bytes()).hexdigest() for i in range(n)]
    if firmas[-1] != firmas[-2] or len(set(firmas)) < 12:
        raise ValueError("Faltan poses distintas o el reposo final no queda fijo.")

    salida = AQUI / nombre
    with TemporaryDirectory(dir=salida, prefix=".video_") as temporal:
        pendiente = Path(temporal)
        ruta = pendiente / f"{nombre}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-framerate", str(FPS),
                        "-i", str(carpeta / "%03d.png"), "-vf", f"fps={2*FPS}", "-an", "-c:v", "libx264",
                        "-threads", "2", "-pix_fmt", "yuv420p", "-qp", "17", "-g", "1",
                        "-movflags", "+faststart", str(ruta)], check=True)
        video = ver_video(ruta, *CUADRO, 2*FPS, n)
        tira(pendiente / "tira.png", ruta, indices, FPS)
        import json
        informe = dict(video=video, comparaciones=comparaciones, desacuerdos=desacuerdos,
                       poses_distintas=len(set(firmas)), cuadros_tira=list(indices), contacto=mediciones,
                       cuadros=datos)
        (pendiente / "medidas.json").write_text(json.dumps(informe, ensure_ascii=False, indent=2)+"\n",
                                               encoding="utf-8")
        for archivo in pendiente.iterdir():
            archivo.replace(salida / archivo.name)
    print(f"{nombre}: {video['nb_read_frames']} cuadros, {comparaciones} muestras de visibilidad.", flush=True)


def auditar(nombre, n):
    _, _, _, medir = cargar(nombre)
    return medir((n-1)/FPS)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("plano", choices=PLANOS)
    cli.add_argument("--lote", nargs=2, type=int)
    cli.add_argument("--tanteo", nargs="+", type=int)
    cli.add_argument("--solo-geometria", action="store_true")
    cli.add_argument("--salida-lote", type=Path)
    args = cli.parse_args()
    n, indices = PLANOS[args.plano]
    if args.lote:
        inicio, fin = args.lote
        if args.salida_lote is None or not 0 <= inicio < fin <= n or fin-inicio > 12:
            cli.error("El lote necesita una carpeta y de 1 a 12 dibujos dentro del plano.")
        dibujar(args.plano, args.salida_lote, inicio, fin)
        return
    if args.tanteo:
        if not all(0 <= i < n for i in args.tanteo) or len(args.tanteo) > n:
            cli.error("El tanteo sólo admite índices del plano.")
        salida = AQUI / args.plano / ".tanteo"
        salida.mkdir(parents=True, exist_ok=True)
        for i in args.tanteo:
            dibujar(args.plano, salida, i, i+1, ligero=True)
        return
    if args.solo_geometria:
        import json
        print(json.dumps(auditar(args.plano, n), ensure_ascii=False))
        return
    salida = AQUI / args.plano
    salida.mkdir(exist_ok=True)
    # Una carpeta temporal por ejecución evita mezclar poses de distintas versiones.
    with TemporaryDirectory(dir=salida, prefix=".cuadros_") as temporal:
        carpeta = Path(temporal)
        import json
        mediciones = subprocess.check_output([sys.executable, "-I", "-B", "-X", "utf8", __file__,
                                             args.plano, "--solo-geometria"])
        for i in range(0, n, 12):
            subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", __file__, args.plano,
                            "--lote", str(i), str(min(i+12, n)), "--salida-lote", temporal], check=True)
        producir(args.plano, n, indices, json.loads(mediciones), carpeta)


if __name__ == "__main__":
    main()
