"""Separa las muestras de T45 y guarda tres lecturas independientes por caja."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from http.client import HTTPConnection
import importlib.util
import json
import os
from pathlib import Path
import random
import re
import socket
import sys
from time import monotonic

from PIL import Image

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CARPETA = AQUI / "a_ciegas"
MATERIALES = ("madera", "metal", "vidrio", "tapizado")
ORDEN = (2, 0, 3, 1)


def guardar(ruta, datos):
    temporal = ruta.with_suffix(".tmp")
    temporal.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporal.replace(ruta)


def preparar():
    CARPETA.mkdir(exist_ok=True)
    with Image.open(AQUI.parent / "materiales.png") as original:
        if original.size != (1920, 459):
            raise ValueError(f"Cambió la lámina de T45: {original.size}")
        hoja = Image.new("RGB", (960, 808), "white")
        clave = {}
        for i, indice in enumerate(ORDEN):
            nombre = f"caja_{i+1}.png"
            foto = original.crop((480*indice, 55, 480*(indice+1), 459)).convert("RGB")
            foto.save(CARPETA / nombre)
            hoja.paste(foto, (480*(i%2), 404*(i//2)))
            clave[nombre] = MATERIALES[indice]
    hoja.save(CARPETA / "muestrario_sin_rotulos.png")
    guardar(CARPETA / "clave.json", clave)


def lector_local():
    carpeta = PROYECTO / "nivel_5_movimiento" / "pesos"
    sys.path.insert(0, str(carpeta))
    spec = importlib.util.spec_from_file_location("lector_t29", carpeta / "probar_gemma.py")
    lector = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lector)
    return lector


def pedir(lector, ruta, pregunta, opciones, puerto):
    lector.esperar_si_caliente()
    pausa = Path(os.environ['TRAZO_ENFRIAR'])
    limite = monotonic()+100
    datos = dict(model=lector.MODELO, prompt=pregunta,
                 images=[base64.b64encode(ruta.read_bytes()).decode('ascii')],
                 stream=True, think=False, keep_alive='12s', options=opciones)
    conexion = HTTPConnection('127.0.0.1', puerto, timeout=100)
    conexion.connect()
    canal = conexion.sock
    with ThreadPoolExecutor(max_workers=1) as trabajador:
        consulta = trabajador.submit(lector.recibir, conexion, datos)
        try:
            while True:
                try:
                    return consulta.result(timeout=.4)
                except TimeoutError:
                    if consulta.done():
                        raise
                    if pausa.exists() or monotonic() >= limite:
                        canal.shutdown(socket.SHUT_RDWR)
                        razon = 'límite de tiempo' if not pausa.exists() else 'pausa térmica del vigilante'
                        raise RuntimeError(f'Consulta interrumpida: {razon}') from None
        finally:
            conexion.close()


def consultar(lote, repeticion, capas_gpu, modelo, puerto):
    if 'TRAZO_ENFRIAR' not in os.environ:
        raise SystemExit('Ejecuta esta lectura con trazo_vigilante.py.')
    lector = lector_local()
    lector.MODELO = modelo
    lote_de_tokens = 128 if modelo == 'gemma4:12b' else 32
    lector.OPCIONES = dict(temperature=.35, num_predict=22, num_ctx=2048, num_batch=lote_de_tokens,
                           num_gpu=capas_gpu, num_thread=4)
    etiqueta = "_metal_v2" if repeticion else ""
    if modelo == "gemma3:4b":
        etiqueta += "_gemma3"
    destino = CARPETA / f"respuestas{etiqueta}.json"
    registro = (json.loads(destino.read_text(encoding="utf-8")) if destino.exists()
                else dict(modelo=lector.MODELO, puerto=puerto, opciones=lector.OPCIONES, respuestas=[]))
    if registro["opciones"] != lector.OPCIONES or registro["modelo"] != lector.MODELO:
        raise ValueError("La configuración de Gemma cambió entre intentos.")
    archivos = ["muestra_r2.png"] if repeticion else [f"caja_{i+1}.png" for i in range(4)]
    trabajos = [(archivo, intento) for intento in range(1, 4) for archivo in archivos]
    hechos = {(r['archivo'], r['intento']) for r in registro['respuestas']}
    for archivo, intento in [t for t in trabajos if t not in hechos][:lote]:
        indice = ORDEN.index(MATERIALES.index('metal')) if repeticion else archivos.index(archivo)
        semilla = 46000 + 10*intento + indice
        opciones = list(MATERIALES)
        random.Random(semilla).shuffle(opciones)
        pregunta = ("Identifica el material de la caja dibujada en esta imagen en blanco y negro. "
                    f"Elige entre {', '.join(opciones)}. Si es imposible, di dudoso. "
                    "Escribe una sola palabra en español.")
        literal, tiempos = pedir(lector, CARPETA / archivo, pregunta, dict(lector.OPCIONES, seed=semilla), puerto)
        candidatos = set(re.findall(r"\b(madera|metal|vidrio|tapizado|dudoso)\b", literal.lower()))
        lectura = candidatos.pop() if len(candidatos) == 1 else "ambigua"
        registro["respuestas"].append(dict(archivo=archivo, intento=intento, semilla=semilla,
                                            opciones=opciones, pregunta=pregunta,
                                            literal=literal, lectura=lectura, **tiempos))
        guardar(destino, registro)
        print(f"{archivo} · intento {intento}: {literal.strip()}", flush=True)
    if len(registro["respuestas"]) == len(trabajos):
        clave = (dict.fromkeys(archivos, "metal") if repeticion else
                 json.loads((CARPETA / "clave.json").read_text(encoding="utf-8")))
        registro["aciertos"] = dict.fromkeys(clave.values(), 0)
        for respuesta in registro["respuestas"]:
            esperado = clave[respuesta["archivo"]]
            respuesta.update(esperado=esperado, acierto=respuesta['lectura'] == esperado)
            registro["aciertos"][esperado] += int(respuesta["acierto"])
        guardar(destino, registro)
        print(registro["aciertos"], flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("accion", choices=("preparar", "leer", "repetir"))
    cli.add_argument("--lote", type=int, default=12, choices=range(1, 13))
    cli.add_argument("--capas-gpu", type=int, default=0, choices=range(50))
    cli.add_argument("--modelo", default="gemma4:12b", choices=("gemma4:12b", "gemma3:4b"))
    cli.add_argument("--puerto", type=int, default=11434, choices=(11434, 11435))
    args = cli.parse_args()
    if args.accion == "preparar":
        preparar()
    else:
        consultar(args.lote, args.accion == "repetir", args.capas_gpu, args.modelo, args.puerto)


if __name__ == "__main__":
    main()
