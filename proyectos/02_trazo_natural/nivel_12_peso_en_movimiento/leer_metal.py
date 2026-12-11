"""Una lectura del metal, con la primera semilla y pregunta guardadas en T46."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from time import monotonic, sleep
from urllib.request import urlopen

AQUI = Path(__file__).resolve().parent
ANTERIOR = AQUI.parent / "nivel_11_materiales/lugares"
sys.path.insert(0, str(ANTERIOR))

from ciegas import guardar, lector_local, pedir


def esperar_servidor(servidor):
    limite = monotonic()+15
    while servidor.poll() is None and monotonic() < limite:
        try:
            with urlopen("http://127.0.0.1:11435/api/tags", timeout=1) as respuesta:
                return {m["name"] for m in json.load(respuesta)["models"]}
        except OSError:
            sleep(.3)
    raise RuntimeError("Ollama no abrió el puerto local en 15 segundos.")


def main():
    if "TRAZO_ENFRIAR" not in os.environ:
        raise SystemExit("Ejecuta esta lectura con el vigilante de trazo.")
    salida = AQUI / "metal"
    muestra = salida / "caja_sin_rotulo.png"
    destino = salida / "lectura.json"
    if destino.exists():
        raise SystemExit("Esta vuelta ya tiene una lectura registrada.")
    base = json.loads((ANTERIOR / "a_ciegas/respuestas_metal_v2.json").read_text(encoding="utf-8"))
    primera = next(r for r in base["respuestas"] if r["intento"] == 1)
    lector = lector_local()
    lector.MODELO = base["modelo"]
    opciones = dict(base["opciones"], seed=primera["semilla"])
    entorno = dict(os.environ, OLLAMA_HOST="127.0.0.1:11435", OLLAMA_NUM_PARALLEL="1",
                   OLLAMA_MAX_LOADED_MODELS="1", OLLAMA_CONTEXT_LENGTH="1024", OLLAMA_NO_CLOUD="1",
                   LLAMA_ARG_REPACK="0", LLAMA_ARG_IMAGE_MAX_TOKENS="128", CUDA_VISIBLE_DEVICES="-1")
    with (salida / "ollama.log").open("wb") as registro:
        servidor = subprocess.Popen(["ollama", "serve"], env=entorno, creationflags=subprocess.CREATE_NO_WINDOW,
                                    stdout=registro, stderr=subprocess.STDOUT)
        try:
            if lector.MODELO not in esperar_servidor(servidor):
                raise RuntimeError("El modelo no está instalado localmente.")
            literal, tiempos = pedir(lector, muestra, primera["pregunta"], opciones, 11435)
        finally:
            if servidor.poll() is None:
                subprocess.run(["taskkill.exe", "/PID", str(servidor.pid), "/T", "/F"], check=True,
                               stdout=subprocess.DEVNULL)
            servidor.wait(timeout=10)
    candidatos = set(re.findall(r"\b(madera|metal|vidrio|tapizado|dudoso)\b", literal.lower()))
    lectura = candidatos.pop() if len(candidatos) == 1 else "ambigua"
    guardar(destino, dict(modelo=lector.MODELO, archivo=muestra.name, opciones=opciones,
                          pregunta=primera["pregunta"], lectura_anterior=primera["lectura"],
                          lectura=lectura, literal=literal, acierto=lectura == "metal", **tiempos))
    print(f"Lectura única: {lectura}", flush=True)


if __name__ == "__main__":
    main()
