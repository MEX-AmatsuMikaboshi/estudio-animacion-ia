# vigilar_powershell.py - Prueba cada N minutos si Windows PowerShell arranca y si el disco D: responde.
#
# Por que: el 2026-12-05 y 12-06 PowerShell se trabo al arrancar tres veces (cada powershell.exe nuevo
# se congelaba con 0 % de CPU, justo antes de revisar las unidades). La causa encontrada fue el disco
# de respaldo D: con NTFS danado (chkdsk D: /f el 2026-12-06). Este vigia comprueba que no vuelva a pasar.
#
# Anota en herramientas/powershell_salud.log. Si algo se traba, guarda los eventos de Windows en
# herramientas/powershell_salud_eventos/. Nunca espera sin limite: cada prueba tiene su tope y, si se
# traba, el vigia la abandona y sigue (version 1 se colgo junto con PowerShell la madrugada del 6).
#
# Uso:  python -I herramientas/vigilar_powershell.py --hasta "2026-12-07 09:00" --cada 10

import argparse
import datetime as dt
import subprocess
import threading
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
LOG = RAIZ / "powershell_salud.log"
EVENTOS = RAIZ / "powershell_salud_eventos"


def anotar(texto):
    linea = f"[{dt.datetime.now():%Y-%m-%d %H:%M:%S}] {texto}"
    print(linea, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(linea + "\n")


def correr(cmd, segundos, esperado):
    """Corre cmd en un hilo aparte. Devuelve (ok, segundos). Si no termina a tiempo, lo abandona."""
    resultado = {}

    def trabajo():
        try:
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
            resultado["p"] = p
            salida = p.stdout.read()
            p.wait()
            resultado["salida"] = salida
        except Exception as e:  # noqa: BLE001
            resultado["error"] = str(e)

    inicio = time.time()
    h = threading.Thread(target=trabajo, daemon=True)
    h.start()
    h.join(segundos)
    seg = time.time() - inicio
    if h.is_alive():
        p = resultado.get("p")
        if p is not None:
            try:
                p.kill()  # no se espera: un proceso trabado en el disco puede tardar en morir
            except Exception:  # noqa: BLE001
                pass
        return False, seg
    return esperado in resultado.get("salida", b""), seg


def guardar_eventos():
    EVENTOS.mkdir(exist_ok=True)
    sello = f"{dt.datetime.now():%Y-%m-%d_%H%M}"
    for registro in ["System", "Application", "Windows PowerShell"]:
        nombre = registro.replace(" ", "_")
        destino = EVENTOS / f"{sello}_{nombre}.txt"
        hilo = threading.Thread(
            target=lambda r=registro, d=destino: d.write_bytes(subprocess.run(
                ["wevtutil", "qe", r, "/c:60", "/rd:true", "/f:text"], capture_output=True).stdout),
            daemon=True)
        hilo.start()
        hilo.join(60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hasta", required=True, help='"AAAA-MM-DD HH:MM"')
    ap.add_argument("--cada", type=float, default=10, help="minutos entre pruebas")
    ap.add_argument("--espera", type=float, default=45, help="segundos maximos por prueba")
    a = ap.parse_args()
    hasta = dt.datetime.strptime(a.hasta, "%Y-%m-%d %H:%M")
    anotar(f"vigia v2 iniciado; prueba PowerShell y D: cada {a.cada:g} min hasta {hasta:%Y-%m-%d %H:%M}")
    estado_previo = (True, True)
    while dt.datetime.now() < hasta:
        ps_ok, ps_seg = correr(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", "'ok'"],
                               a.espera, b"ok")
        d_ok, d_seg = correr(["cmd.exe", "/c", "dir", "/b", "D:\\"], a.espera, b"Respaldos")
        estado = (ps_ok, d_ok)
        texto = (f"PowerShell {'ok' if ps_ok else 'TRABADO'} ({ps_seg:.1f} s) | "
                 f"disco D: {'ok' if d_ok else 'NO RESPONDE'} ({d_seg:.1f} s)")
        if estado != estado_previo and not all(estado):
            anotar(texto + "  <- CAMBIO: guardo eventos de Windows")
            guardar_eventos()
        elif estado != estado_previo:
            anotar(texto + "  <- volvio a la normalidad")
        else:
            anotar(texto)
        estado_previo = estado
        time.sleep(a.cada * 60)
    anotar("vigia terminado")


if __name__ == "__main__":
    main()
