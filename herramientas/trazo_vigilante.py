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

MODO SUAVE (desde el 2026-11-28, después del tercer apagón; el usuario lo pidió): estos topes NO se pueden subir con opciones,
  solo bajar: cada corrida dura 5 min como máximo, pausa a 72 °C y sigue a 65 °C, se detiene a 78 °C, y si la tarjeta
  pasa de 120 W el vigilante sube el FRENO: una pausita después de cada paso del entrenamiento, para que el consumo
  quede parejo (sin picos). Si aun así pasa de 170 W tres lecturas seguidas, hace una pausa larga. Antes de arrancar espera
  (hasta 10 min) a que la tarjeta baje a 55 °C, así entre corrida y corrida siempre hay un descanso.
  Para entrenar más de 5 min: corridas seguidas que continúan desde el último punto de control.

Código de salida: el del entrenamiento si termina solo; 3 = parado por temperatura; 4 = nvidia-smi falló;
5 = parado por tiempo; 6 = la GPU no estaba libre (no se lanzó nada);
7 = la tarjeta no tiene el tope de 120 W de `nvidia-smi -pl 120` (no se lanzó nada; no reintentar).
"""
import argparse
import csv
import os
import signal
import subprocess
import sys
import time

TOPE_MINUTOS = 5.0
TOPE_TEMP = 78.0
TOPE_TEMP_PAUSA = 72.0
TOPE_TEMP_SIGUE = 65.0
TOPE_WATTS = 120.0
TOPE_LIMITE_TARJETA = 125.0  # el tope de nvidia-smi -pl debe ser 120 W (con margen); si no, no se entrena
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


_ULTIMO_PASO = [None, 0.0, 0.0]   # hora del último paso, freno leído, hora de la última lectura


def _freno():
    """Pausita después de cada paso, proporcional a lo que tardó el paso (freno = 1 -> la GPU trabaja la mitad del
    tiempo). El vigilante sube o baja el freno para que el consumo se quede parejo debajo del tope de watts:
    así no hay picos de 200 W como con las pausas largas. Devuelve los segundos que esperó."""
    ruta = os.environ.get("TRAZO_FRENO")
    ahora = time.time()
    if not ruta:
        return 0.0
    if ahora - _ULTIMO_PASO[2] > 1.0:
        try:
            with open(ruta, encoding="utf-8") as fh:
                _ULTIMO_PASO[1] = float(fh.read().strip() or 0)
        except Exception:  # noqa: BLE001
            pass
        _ULTIMO_PASO[2] = ahora
    espera = 0.0
    if _ULTIMO_PASO[0] is not None and _ULTIMO_PASO[1] > 0:
        torch = sys.modules.get("torch")
        try:
            if torch is not None and torch.cuda.is_initialized():
                torch.cuda.synchronize()   # que el paso de verdad haya terminado en la GPU
        except Exception:  # noqa: BLE001
            pass
        dt = min(time.time() - _ULTIMO_PASO[0], 2.0)
        espera = min(dt * _ULTIMO_PASO[1], 5.0)
        if espera > 0.0005:
            time.sleep(espera)
    _ULTIMO_PASO[0] = time.time()
    return espera


def esperar_si_caliente(max_espera_s=600):
    """Para usar DENTRO del entrenamiento, en cada paso (es barato: solo mira si existe un archivo).
    Hace la pausita del freno y, si el vigilante pidió enfriar, espera sin usar la GPU hasta que baje la temperatura.
    Devuelve los segundos que esperó."""
    espera_freno = _freno()
    bandera = os.environ.get("TRAZO_ENFRIAR")
    if not bandera or not os.path.exists(bandera):
        return espera_freno
    t0 = time.time()
    print("[entrenamiento] la tarjeta está caliente: pausa para enfriar", flush=True)
    while os.path.exists(bandera) and time.time() - t0 < max_espera_s:
        time.sleep(2)
    print(f"[entrenamiento] sigo después de {time.time() - t0:.0f} s de pausa", flush=True)
    _ULTIMO_PASO[0] = time.time()
    return time.time() - t0 + espera_freno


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
    ap.add_argument("--revisar-cada", type=float, default=2.0)
    ap.add_argument("--max-minutos", type=float, default=25.0)
    ap.add_argument("--forzar", action="store_true")
    ap.add_argument("--temp-pausa", type=float, default=80.0, help="desde aquí el entrenamiento hace pausas")
    ap.add_argument("--temp-sigue", type=float, default=75.0, help="aquí deja de hacer pausas")
    ap.add_argument("--max-watts", type=float, default=TOPE_WATTS, help="arriba de esto, pausa")
    ap.add_argument("--temp-arranque", type=float, default=55.0, help="espera a esta temperatura antes de empezar")
    a = ap.parse_args(sys.argv[1:i])
    # Topes del modo suave: solo se pueden bajar.
    a.max_minutos = min(a.max_minutos, TOPE_MINUTOS)
    a.max_temp = min(a.max_temp, TOPE_TEMP)
    a.temp_pausa = min(a.temp_pausa, TOPE_TEMP_PAUSA)
    a.temp_sigue = min(a.temp_sigue, TOPE_TEMP_SIGUE, a.temp_pausa - 3)
    a.max_watts = min(a.max_watts, TOPE_WATTS)
    a.temp_arranque = min(a.temp_arranque, 55.0)
    print(f"[vigilante] modo suave: {a.max_minutos:g} min, pausa {a.temp_pausa:g} °C / sigue {a.temp_sigue:g} °C, "
          f"alto {a.max_temp:g} °C, {a.max_watts:g} W, arranca bajo {a.temp_arranque:g} °C", flush=True)
    cmd = sys.argv[i + 1:]
    if cmd and cmd[0].lower() in ("python", "python.exe", "python3"):
        cmd[0] = sys.executable  # el mismo Python que el vigilante (evita lanzadores intermedios)

    if not a.forzar:
        ok, motivo = gpu_libre()
        print(f"[vigilante] GPU: {motivo}", flush=True)
        if not ok:
            sys.exit(6)

    # Tope de watts de la tarjeta (el usuario lo puso con `nvidia-smi -pl 120` el 2026-11-28 17:35; se borra al
    # reiniciar). Sin él hubo picos de 215 W y la PC se apagó tres veces: si no está, no se entrena (no se salta con --forzar).
    try:
        p = subprocess.run(["nvidia-smi", "--query-gpu=power.limit", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=10)
        limite = float(p.stdout.strip().splitlines()[0])
    except Exception as e:  # noqa: BLE001
        print(f"[vigilante] no pude leer el tope de watts de la tarjeta ({e}): no entreno.", flush=True)
        sys.exit(7)
    print(f"[vigilante] tope de la tarjeta: {limite:g} W", flush=True)
    if limite > TOPE_LIMITE_TARJETA:
        print(f"[vigilante] la tarjeta no tiene el tope de {TOPE_LIMITE_TARJETA:g} W (tiene {limite:g} W; ¿se reinició la PC?). "
              "No entreno: pídele al usuario `nvidia-smi -pl 120` como administrador.", flush=True)
        sys.exit(7)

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

    # Descanso antes de arrancar: que la tarjeta baje a temp_arranque (máx. 10 min).
    te = time.time()
    while True:
        g0 = leer_gpu()
        if g0["temp_c"] <= a.temp_arranque or time.time() - te > 600:
            break
        time.sleep(10)
    if time.time() - te > 5:
        print(f"[vigilante] esperé {time.time() - te:.0f} s a que bajara a {g0['temp_c']:.0f} °C", flush=True)

    t0 = time.time()
    anotar(0, leer_gpu(), "inicio: " + " ".join(cmd))
    flags = subprocess.CREATE_NEW_PROCESS_GROUP if WIN else 0
    bandera = os.path.abspath(a.csv) + ".enfriar"
    if os.path.exists(bandera):
        os.remove(bandera)
    ruta_freno = os.path.abspath(a.csv) + ".freno"
    freno = 0.5   # arranca con freno y lo va ajustando
    with open(ruta_freno, "w", encoding="utf-8") as ff:
        ff.write(f"{freno:.3f}")
    env = dict(os.environ, TRAZO_ENFRIAR=bandera, TRAZO_FRENO=ruta_freno)
    proc = subprocess.Popen(cmd, creationflags=flags, env=env)
    import atexit
    atexit.register(lambda: proc.poll() is None and parar(proc, "el vigilante falló: no dejo el entrenamiento sin cuidar"))
    n_pausas = 0
    altas_w = 0
    pausa_hasta = 0.0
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
        w_ahora = g["potencia_w"] if g["potencia_w"] == g["potencia_w"] else 0.0
        if not os.path.exists(bandera):
            if w_ahora > a.max_watts:
                freno = min(8.0, max(0.25, freno * 1.4))
            elif w_ahora < 0.85 * a.max_watts and g["uso_pct"] > 30:
                freno = freno / 1.15 if freno > 0.05 else 0.0
            with open(ruta_freno, "w", encoding="utf-8") as ff:
                ff.write(f"{freno:.3f}")
        altas_w = altas_w + 1 if w_ahora > a.max_watts + 50 else 0   # el freno no alcanza (o el script no lo usa)
        if not os.path.exists(bandera):
            motivo = None
            if g["temp_c"] >= a.temp_pausa:
                motivo = f"{g['temp_c']:.0f} °C"
            elif altas_w >= 3:
                motivo = f"{w_ahora:.0f} W"
            if motivo:
                open(bandera, "w").close()
                n_pausas += 1
                pausa_hasta = time.time() + 10
                anotar(seg, g, f"ENFRIAR: {motivo}, el entrenamiento hace pausas")
        elif g["temp_c"] <= a.temp_sigue and time.time() >= pausa_hasta:
            os.remove(bandera)
            altas_w = 0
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
            anotar(seg, g, f"freno {freno:.2f}")
            ultimo = seg
    if os.path.exists(bandera):
        os.remove(bandera)
    if os.path.exists(ruta_freno):
        os.remove(ruta_freno)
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
