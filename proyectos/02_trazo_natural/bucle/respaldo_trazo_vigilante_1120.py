"""trazo_vigilante.py — corre un entrenamiento vigilando la tarjeta gráfica (la PC ya se apagó 2 veces por carga).

Qué hace (en sencillo):
  1. Antes de empezar revisa que la GPU esté libre (ningún otro programa de cómputo, ni Ollama, ni memoria ocupada de más).
  2. Lanza el comando (el entrenamiento).
  3. Cada 5 s pregunta a nvidia-smi la temperatura, el consumo, la memoria y el uso; cada 30 s lo anota en un CSV.
  4. DETIENE el entrenamiento si: la tarjeta pasa de 84 °C, nvidia-smi falla, o se pasa del tiempo máximo (25 min).
     Primero le manda Ctrl+Break (para que el entrenamiento guarde su punto de control) y a los 10 s lo mata.

Uso:
  python -I herramientas/trazo_vigilante.py --csv <carpeta>/gpu.csv -- python -I <entrenamiento.py> [args]
Opciones: --max-temp 84  --intervalo 30  --revisar-cada 5  --max-minutos 25  --forzar (no revisa si la GPU está libre)
          --temp-pausa 80 --temp-sigue 75: modo ENFRIAR. Arriba de 80 °C el vigilante crea un archivo bandera
          (su ruta va en la variable de entorno TRAZO_ENFRIAR) y el entrenamiento, si llama a
          trazo_vigilante.esperar_si_caliente() en cada paso, se pausa hasta que la tarjeta baja a 75 °C.
          Así un entrenamiento largo no llega a 84 °C. (En la prueba de T02 la tarjeta subió de 44 a 76 °C en 1 min.)

Código de salida: el del entrenamiento si termina solo; 3 = parado por temperatura; 4 = nvidia-smi falló;
5 = parado por tiempo; 6 = la GPU no estaba libre (no se lanzó nada).
"""
import argparse
import csv
import os
import signal
import subprocess
import sys
import time

CAMPOS = "temperature.gpu,power.draw,memory.used,utilization.gpu,fan.speed,clocks.sm"
WIN = os.name == "nt"


def leer_gpu(timeout=10):
    """Devuelve dict con temp, potencia, memoria, uso, ventilador, reloj. Lanza excepción si nvidia-smi falla."""
    p = subprocess.run(["nvidia-smi", f"--query-gpu={CAMPOS}", "--format=csv,noheader,nounits"],
                       capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError(f"nvidia-smi devolvió {p.returncode}: {p.stderr.strip()}")
    vals = [v.strip() for v in p.stdout.strip().splitlines()[0].split(",")]
    def num(v):
        try:
            return float(v)
        except ValueError:
            return float("nan")
    t, w, m, u, f, c = (num(v) for v in vals)
    if t != t:  # nan
        raise RuntimeError(f"nvidia-smi no dio temperatura: {p.stdout.strip()}")
    return {"temp_c": t, "potencia_w": w, "memoria_mib": m, "uso_pct": u, "ventilador_pct": f, "reloj_mhz": c}


def gpu_libre(max_mem_mib=3000):
    """(libre?, motivo). Revisa procesos de cómputo, Ollama con modelo cargado y memoria ocupada."""
    p = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory", "--format=csv,noheader"],
                       capture_output=True, text=True, timeout=15)
    if p.returncode != 0:
        return False, "nvidia-smi falló al listar procesos"
    procs = [l for l in p.stdout.strip().splitlines() if l.strip()]
    malos, cascarones = [], []
    for l in procs:
        if "python" in l.lower() or "ollama" in l.lower():
            try:
                pid = int(l.split(",")[0])
            except ValueError:
                pid = -1
            (malos if pid < 0 or vivo(pid) else cascarones).append(l)
    if cascarones:
        print("[vigilante] aviso: procesos ya muertos que el controlador aún no suelta (no cuentan): "
              + " | ".join(cascarones), flush=True)
    if malos:
        return False, "hay otro proceso de cómputo VIVO en la GPU: " + " | ".join(malos)
    if WIN:
        tl = subprocess.run(["tasklist", "/FI", "IMAGENAME eq ollama_llama_server.exe"], capture_output=True, text=True)
        if "ollama_llama_server" in tl.stdout.lower():
            return False, "Ollama tiene un modelo cargado (ollama_llama_server.exe)"
    g = leer_gpu()
    if g["memoria_mib"] > max_mem_mib:
        return False, f"la GPU ya tiene {g['memoria_mib']:.0f} MiB ocupados (más de {max_mem_mib})"
    return True, f"libre ({g['memoria_mib']:.0f} MiB ocupados por el escritorio, {g['temp_c']:.0f} °C)"


def memoria_gb(pid):
    """Memoria privada (GB) del proceso y todos sus hijos; 0 si no se puede leer."""
    try:
        import psutil
        p = psutil.Process(pid)
        total = 0
        for q in [p] + p.children(recursive=True):
            try:
                total += q.memory_info().private if hasattr(q.memory_info(), "private") else q.memory_info().rss
            except Exception:  # noqa: BLE001
                pass
        return total / 2**30
    except Exception:  # noqa: BLE001
        return 0.0


def esperar_si_caliente(max_espera_s=600):
    """Para usar DENTRO del entrenamiento, en cada paso (es barato: solo mira si existe un archivo).
    Si el vigilante pidió enfriar, espera sin usar la GPU hasta que baje la temperatura.
    Devuelve los segundos que esperó."""
    bandera = os.environ.get("TRAZO_ENFRIAR")
    if not bandera or not os.path.exists(bandera):
        return 0.0
    t0 = time.time()
    print("[entrenamiento] la tarjeta está caliente: pausa para enfriar", flush=True)
    while os.path.exists(bandera) and time.time() - t0 < max_espera_s:
        time.sleep(2)
    print(f"[entrenamiento] sigo después de {time.time() - t0:.0f} s de pausa", flush=True)
    return time.time() - t0


def vivo(pid):
    """¿El proceso sigue corriendo? En Windows, un proceso puede haber terminado (tiene código de salida)
    pero seguir en la lista de nvidia-smi un rato porque el controlador de la tarjeta no lo ha soltado."""
    if not WIN:
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False
    import ctypes
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    c = ctypes.c_ulong()
    ok = k.GetExitCodeProcess(h, ctypes.byref(c))
    k.CloseHandle(h)
    return bool(ok) and c.value == 259  # 259 = STILL_ACTIVE


def parar(proc, motivo):
    print(f"[vigilante] DETENIENDO el entrenamiento: {motivo}", flush=True)
    try:
        if WIN:
            proc.send_signal(signal.CTRL_BREAK_EVENT)
        else:
            proc.send_signal(signal.SIGINT)
    except Exception as e:  # noqa: BLE001
        print(f"[vigilante] no pude mandar la señal suave: {e}", flush=True)
    for _ in range(10):
        try:
            proc.wait(timeout=1)
            print("[vigilante] el entrenamiento paró con la señal suave", flush=True)
            return True
        except subprocess.TimeoutExpired:
            if not vivo(proc.pid):
                print("[vigilante] el entrenamiento terminó con la señal suave (el controlador de la GPU tarda en soltarlo)", flush=True)
                return True
    # a la fuerza: árbol completo de procesos; luego TerminateProcess directo; se espera hasta 60 s
    if WIN:
        r = subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True, text=True)
        print(f"[vigilante] taskkill: {(r.stdout + r.stderr).strip()}", flush=True)
    for intento in range(6):
        try:
            proc.kill()
        except Exception:  # noqa: BLE001
            pass
        try:
            proc.wait(timeout=10)
            print(f"[vigilante] entrenamiento detenido a la fuerza ({(intento + 1) * 10} s)", flush=True)
            return True
        except subprocess.TimeoutExpired:
            if not vivo(proc.pid):
                print("[vigilante] el proceso ya terminó (el controlador de la GPU tarda en soltarlo; no consume)", flush=True)
                return True
            continue
    print("[vigilante] ¡NO SE PUDO DETENER EL PROCESO! PID", proc.pid, flush=True)
    return False


def main():
    if "--" not in sys.argv:
        print(__doc__)
        sys.exit(2)
    i = sys.argv.index("--")
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--max-temp", type=float, default=84.0)
    ap.add_argument("--max-ram-gb", type=float, default=8.0)  # memoria RAM del entrenamiento y sus hijos (2026-11-28: un proceso llegó a 24 GB y tumbó Windows)
    ap.add_argument("--intervalo", type=float, default=30.0)
    ap.add_argument("--revisar-cada", type=float, default=5.0)
    ap.add_argument("--max-minutos", type=float, default=25.0)
    ap.add_argument("--forzar", action="store_true")
    ap.add_argument("--temp-pausa", type=float, default=80.0, help="desde aquí el entrenamiento hace pausas")
    ap.add_argument("--temp-sigue", type=float, default=75.0, help="aquí deja de hacer pausas")
    a = ap.parse_args(sys.argv[1:i])
    cmd = sys.argv[i + 1:]
    if cmd and cmd[0].lower() in ("python", "python.exe", "python3"):
        cmd[0] = sys.executable  # el mismo Python que el vigilante (evita lanzadores intermedios)

    if not a.forzar:
        ok, motivo = gpu_libre()
        print(f"[vigilante] GPU: {motivo}", flush=True)
        if not ok:
            sys.exit(6)

    os.makedirs(os.path.dirname(os.path.abspath(a.csv)), exist_ok=True)
    nuevo = not os.path.exists(a.csv)
    fh = open(a.csv, "a", newline="", encoding="utf8")
    w = csv.writer(fh)
    if nuevo:
        w.writerow(["hora", "segundos", "temp_c", "potencia_w", "memoria_mib", "uso_pct", "ventilador_pct", "reloj_mhz", "evento"])

    def anotar(seg, g, evento=""):
        g = g or {}
        w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), f"{seg:.0f}"] +
                   [g.get(k, "") for k in ("temp_c", "potencia_w", "memoria_mib", "uso_pct", "ventilador_pct", "reloj_mhz")] + [evento])
        fh.flush()

    t0 = time.time()
    anotar(0, leer_gpu(), "inicio: " + " ".join(cmd))
    flags = subprocess.CREATE_NEW_PROCESS_GROUP if WIN else 0
    bandera = os.path.abspath(a.csv) + ".enfriar"
    if os.path.exists(bandera):
        os.remove(bandera)
    env = dict(os.environ, TRAZO_ENFRIAR=bandera)
    proc = subprocess.Popen(cmd, creationflags=flags, env=env)
    n_pausas = 0
    codigo, ultimo, tmax, wmax = None, 0.0, 0.0, 0.0
    while True:
        time.sleep(a.revisar_cada)
        seg = time.time() - t0
        try:
            g = leer_gpu()
        except Exception as e:  # noqa: BLE001
            anotar(seg, None, f"FALLO nvidia-smi: {e}")
            if not parar(proc, f"nvidia-smi falló ({e})"):
                anotar(time.time() - t0, None, "NO SE PUDO DETENER")
            codigo = 4
            break
        tmax, wmax = max(tmax, g["temp_c"]), max(wmax, g["potencia_w"] if g["potencia_w"] == g["potencia_w"] else 0)
        if g["temp_c"] > a.max_temp:
            anotar(seg, g, f"PARADO: {g['temp_c']:.0f} °C > {a.max_temp:.0f} °C")
            if not parar(proc, f"temperatura {g['temp_c']:.0f} °C"):
                anotar(time.time() - t0, None, "NO SE PUDO DETENER")
            codigo = 3
            break
        if g["temp_c"] >= a.temp_pausa and not os.path.exists(bandera):
            open(bandera, "w").close()
            n_pausas += 1
            anotar(seg, g, f"ENFRIAR: {g['temp_c']:.0f} °C, el entrenamiento hace pausas")
        elif g["temp_c"] <= a.temp_sigue and os.path.exists(bandera):
            os.remove(bandera)
            anotar(seg, g, f"SIGUE: bajó a {g['temp_c']:.0f} °C")
        ram = memoria_gb(proc.pid)
        if ram > a.max_ram_gb:
            anotar(seg, g, f"PARADO: usa {ram:.1f} GB de RAM (máximo {a.max_ram_gb:.0f})")
            if not parar(proc, f"memoria {ram:.1f} GB"):
                anotar(time.time() - t0, None, "NO SE PUDO DETENER")
            codigo = 6
            break
        if seg > a.max_minutos * 60:
            anotar(seg, g, f"PARADO: más de {a.max_minutos} min")
            if not parar(proc, "tiempo máximo"):
                anotar(time.time() - t0, None, "NO SE PUDO DETENER")
            codigo = 5
            break
        if proc.poll() is not None:
            anotar(seg, g, f"terminó solo (código {proc.returncode})")
            codigo = proc.returncode
            break
        if seg - ultimo >= a.intervalo:
            anotar(seg, g)
            ultimo = seg
    if os.path.exists(bandera):
        os.remove(bandera)
    try:
        anotar(time.time() - t0, leer_gpu(), f"fin (código {codigo}, veces que pidió enfriar: {n_pausas})")
    except Exception:  # noqa: BLE001
        pass
    fh.close()
    print(f"[vigilante] fin. código={codigo}  temperatura máxima={tmax:.0f} °C  consumo máximo={wmax:.0f} W  "
          f"duración={time.time() - t0:.0f} s  CSV={a.csv}", flush=True)
    sys.exit(codigo if codigo is not None else 1)


if __name__ == "__main__":
    main()
