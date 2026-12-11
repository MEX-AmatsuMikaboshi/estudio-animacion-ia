"""Consulta Gemma local con cinco hojas anónimas y guarda las respuestas literales."""
import base64
import http.client
import json
import os
import re
import socket
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from pathlib import Path
from time import monotonic

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[3] / "herramientas")]

from comprobar import guardar
from trazo_vigilante import esperar_si_caliente

MODELO = "gemma4:12b"
OPCIONES = dict(temperature=.2, num_predict=80, num_ctx=2048, num_batch=128, num_gpu=18, num_thread=6)
TIEMPO_MAXIMO_S = 125
PREGUNTA = ("La imagen muestra hojas de espaciado de tres pelotas del mismo tamaño. "
            "Basándote solo en la imagen, ordénalas de más pesada a más ligera. "
            "Responde en una línea con las tres posiciones (Izquierda, Centro, Derecha) "
            "en el orden que elijas, separadas por >.")


def recibir(conexion, datos):
    conexion.request("POST", "/api/generate", body=json.dumps(datos), headers={"Content-Type": "application/json"})
    with conexion.getresponse() as respuesta:
        if respuesta.status != 200:
            raise RuntimeError(f"Ollama devolvió {respuesta.status}: {respuesta.read(4096).decode(errors='replace')}")
        salida = []
        while renglon := respuesta.readline(131072):
            evento = json.loads(renglon)
            if "error" in evento:
                raise RuntimeError(evento["error"])
            salida.append(evento.get("response", ""))
            if evento.get("done"):
                return "".join(salida), {k: evento.get(k) for k in ("done_reason", "total_duration", "load_duration", "eval_count")}
    raise RuntimeError("Ollama cerró la consulta antes de enviar su confirmación final")


def consultar(imagen, semilla):
    esperar_si_caliente()
    pausa = Path(os.environ["TRAZO_ENFRIAR"])
    datos = dict(model=MODELO, prompt=PREGUNTA, images=[base64.b64encode(imagen.read_bytes()).decode("ascii")],
                 stream=True, think=False, keep_alive="15s",
                 options=dict(OPCIONES, seed=semilla))
    conexion = http.client.HTTPConnection("127.0.0.1", 11434, timeout=TIEMPO_MAXIMO_S)
    conexion.connect()
    canal = conexion.sock
    limite = monotonic() + TIEMPO_MAXIMO_S
    with ThreadPoolExecutor(max_workers=1) as trabajador:
        llamada = trabajador.submit(recibir, conexion, datos)
        try:
            while True:
                try:
                    return llamada.result(timeout=.4)
                except TimeoutError:
                    if llamada.done():
                        raise
                    if pausa.exists() or monotonic() >= limite:
                        canal.shutdown(socket.SHUT_RDWR)
                        razon = "el vigilante ordenó enfriar" if pausa.exists() else f"pasaron {TIEMPO_MAXIMO_S} segundos"
                        raise RuntimeError(f"Consulta interrumpida: {razon}") from None
        finally:
            conexion.close()


def interpretar(literal):
    posiciones = re.findall(r"\b(izquierda|centro|derecha)\b", literal, re.IGNORECASE)
    return [posicion.capitalize() for posicion in posiciones] if len(posiciones) == 3 and len(set(map(str.lower, posiciones))) == 3 else []


def main():
    if "TRAZO_ENFRIAR" not in os.environ:
        raise SystemExit("Ejecuta la prueba a través de herramientas/trazo_vigilante.py")
    carpeta = AQUI / "a_ciegas"
    destino = carpeta / "respuestas.json"
    imagenes = sorted(carpeta.glob("hoja_*.png"))
    assert len(imagenes) == 5
    configuracion = dict(modelo=MODELO, pregunta=PREGUNTA, opciones=OPCIONES, semilla_base=29000)
    registro = json.loads(destino.read_text(encoding="utf-8")) if destino.exists() else dict(**configuracion, respuestas=[])
    assert all(registro[k] == v for k, v in configuracion.items())
    for i, imagen in enumerate(imagenes, 1):
        if any(r["archivo"] == imagen.name for r in registro["respuestas"]):
            continue
        literal, tiempos = consultar(imagen, 29000 + i)
        registro["respuestas"].append(dict(archivo=imagen.name, semilla=29000 + i, literal=literal,
                                           orden_leido=interpretar(literal), **tiempos))
        guardar(destino, registro)
        print(f"Consulta {i}: {literal.strip()}", flush=True)
    # La clave solo se abre después de guardar las cinco respuestas.
    clave = json.loads((carpeta / "clave.json").read_text(encoding="utf-8"))
    for respuesta in registro["respuestas"]:
        respuesta["orden_correcto"] = clave[respuesta["archivo"]]["correcta"]
        respuesta["acierto"] = respuesta["orden_leido"] == respuesta["orden_correcto"]
    registro["aciertos"] = sum(r["acierto"] for r in registro["respuestas"])
    guardar(destino, registro)
    print(f"Órdenes completos correctos: {registro['aciertos']}/{len(imagenes)}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc(file=sys.stdout)
        sys.exit(1)
