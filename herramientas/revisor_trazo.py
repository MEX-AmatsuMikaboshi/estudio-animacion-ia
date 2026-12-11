"""Revisor externo: le pasa los borradores a OTRO modelo para que los critique.

Cómo funciona:
- Un agente del bucle termina un borrador y deja un archivo `pedir_revision.json` en la carpeta del trabajo.
- Entre vuelta y vuelta, `bucle.ps1` corre este programa. Busca todos los `pedir_revision.json`
  dentro de `proyectos/02_trazo_natural/` y le pide la revisión a:
    * Opus 5.5 con esfuerzo xhigh (Claude Code), y
    * GPT-6.2-Astra con esfuerzo xhigh (Codex), en modo de solo lectura.
  Si uno no tiene cuota, usa el otro. Los revisores NO pueden modificar archivos.
- Escribe la crítica en `REVISION_<etapa>_<revisor>_<hora>.md` junto al trabajo y cambia el pedido a
  `pedir_revision.hecho_<hora>.json`, para que la siguiente vuelta corrija según la crítica.

Formato de `pedir_revision.json` (rutas relativas a la raíz del proyecto):
  {
    "tarea": "T01",
    "etapa": "borrador",                       # borrador | correccion | calidad
    "imagenes": ["proyectos/01_guadalupe/piloto/hoja_virgen/hoja_virgen_v1.png"],
    "referencias": ["investigacion/09_guadalupe/referencias/01_tilma_pd.jpg"],
    "leer": ["proyectos/01_guadalupe/piloto/hoja_virgen/NOTAS.md"],
    "contexto": "Qué es el dibujo y qué debe cumplir.",
    "revisor": "auto"                          # auto (los dos) | opus | astra
  }
Los videos no se pueden revisar directo: hay que mandar una tira de cuadros en PNG.

Uso:
  python -I herramientas/revisor_externo.py                 (atiende todos los pedidos pendientes)
  python -I herramientas/revisor_externo.py ruta/pedir_revision.json   (atiende solo ese)
"""
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BUSCAR_EN = RAIZ / "proyectos" / "02_trazo_natural"
CODEX = shutil.which("codex.cmd") or shutil.which("codex")
CLAUDE = shutil.which("claude")
MODELO_CODEX = "gpt-6.2-sol"  # 2026-12-01: solo Codex (Claude dirige, no revisa)
MODELO_CLAUDE = "claude-opus-5-5"
ESFUERZO = "xhigh"
MINUTOS = 40
MAX_IMAGENES = 8
LIMITE = re.compile(r"(?i)(usage limit|hit your (usage )?limit|limit reached|rate.?limit|out of (extra )?usage|quota|429|too many requests)")
EXT_IMAGEN = {".png", ".jpg", ".jpeg", ".webp", ".gif"}

PLANTILLA = """Eres un maestro de dibujo y animador clave de un estudio de anime japonés. Revisas, con ojo exigente,
si unos trazos dibujados por un programa se ven HECHOS A MANO por una persona. **Solo revisas: no modifiques, crees ni borres ningún archivo.**

## El proyecto
Una "escuela de dibujo" para una IA local: aprende a mover la mano como un humano, trazo por trazo, empezando por ejercicios
de niño (líneas, curvas, figuras) antes de dibujar caras. Los trazos NO salen de generadores de imágenes: los produce un
modelo pequeño entrenado con trazos humanos (Quick, Draw!) o un programa con reglas de movimiento de la mano.
Lo MÁS importante es que se vean NATURALES: nada de curvas perfectas, velocidades parejas ni simetrías de computadora.

## Qué revisas
- Tarea: {tarea} · Etapa: {etapa}
- Qué es y qué debe cumplir: {contexto}
- Imágenes a revisar: {imagenes}
- Referencias para comparar (trazos humanos): {referencias}
- Lee también (si te sirve): {leer}
{nota_extra}

## Entrega (en español sencillo, en Markdown)
1. **Veredicto:** `CORREGIR` o `PASA_DE_NIVEL`.
2. **Prueba a ciegas:** si la hoja trae trazos mezclados sin rótulo (humanos y de la máquina), di cuáles crees que son de la máquina y por qué. Luego compara con la clave si la hay.
3. **Calificaciones del 1 al 10:** naturalidad del trazo · variedad (que no salgan todos iguales) · control (que el trazo sí haga la forma pedida) · entradas y salidas (inicio y final del trazo) · ritmo y velocidad (si hay video o tira).
4. **Qué delata a la máquina, del más grave al más leve**, con la zona de la imagen y **cómo arreglarlo de forma concreta** (por ejemplo: "el temblor es demasiado regular: que cambie de frecuencia a lo largo del trazo", "todas las curvas cierran exacto: dejar huecos o encimados de 2 a 8 % del tamaño").
5. **Lo que ya se ve humano y no hay que tocar.**
Sé específico. Nada de consejos genéricos.
"""


def ahora():
    return datetime.now().strftime("%H%M")


def log(msg):
    print(f"[revisor {datetime.now():%H:%M:%S}] {msg}", flush=True)


def matar(p):
    subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)


def correr(cmd, entrada, minutos):
    p = subprocess.Popen(cmd, cwd=str(RAIZ), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    try:
        salida, _ = p.communicate(entrada, timeout=minutos * 60)
        return p.returncode, salida or ""
    except subprocess.TimeoutExpired:
        matar(p)
        try:
            salida, _ = p.communicate(timeout=20)
        except Exception:
            salida = ""
        return -1, (salida or "") + "\n[se pasó del tiempo]"


def revisar_con_astra(prompt, imagenes, tmp):
    if not CODEX:
        return False, "No encontré codex."
    cmd = [CODEX, "exec", "-m", MODELO_CODEX, "-c", f"model_reasoning_effort={ESFUERZO}", "-s", "read-only",
           "--skip-git-repo-check", "-C", str(RAIZ), "-o", str(tmp)]
    for im in imagenes:
        cmd += ["-i", str(im)]
    cmd += ["--", "-"]
    if tmp.exists():
        tmp.unlink()
    codigo, salida = correr(cmd, prompt, MINUTOS)
    if codigo == 0 and tmp.exists() and tmp.stat().st_size > 0:
        texto = tmp.read_text(encoding="utf-8", errors="replace")
        tmp.unlink()
        return True, texto
    return False, salida[-1500:]


def revisar_con_opus(prompt, imagenes):
    if not CLAUDE:
        return False, "No encontré claude."
    lista = "\n".join(f"- {im}" for im in imagenes)
    prompt = prompt + f"\n\nAbre cada imagen con la herramienta Read antes de opinar (rutas completas):\n{lista}\n"
    cmd = [CLAUDE, "-p", "--model", MODELO_CLAUDE, "--effort", ESFUERZO, "--output-format", "json",
           "--allowedTools", "Read,Glob,Grep", "--disallowedTools", "Edit,Write,Bash,NotebookEdit"]
    codigo, salida = correr(cmd, prompt, MINUTOS)
    lineas = [l for l in salida.splitlines() if l.strip().startswith("{")]
    if lineas:
        try:
            d = json.loads(lineas[-1])
            if not d.get("is_error") and d.get("result"):
                return True, d["result"]
            return False, str(d.get("result"))[-1500:]
        except json.JSONDecodeError:
            pass
    return False, salida[-1500:]


def rutas(lista):
    out = []
    for r in lista or []:
        p = (RAIZ / r).resolve() if not Path(r).is_absolute() else Path(r)
        if p.exists():
            out.append(p)
        else:
            log(f"  no existe: {r}")
    return out


def atender(pedido_path):
    pedido_path = Path(pedido_path).resolve()
    carpeta = pedido_path.parent
    try:
        pedido = json.loads(pedido_path.read_text(encoding="utf-8"))
    except Exception as e:
        log(f"Pedido ilegible {pedido_path}: {e}")
        pedido_path.rename(carpeta / f"pedir_revision.ilegible_{ahora()}.json")
        return
    tarea = pedido.get("tarea", "?")
    etapa = pedido.get("etapa", "borrador")
    todas = rutas(pedido.get("imagenes")) + rutas(pedido.get("referencias"))
    nota_extra = ""
    videos = [p for p in todas if p.suffix.lower() not in EXT_IMAGEN]
    imagenes = [p for p in todas if p.suffix.lower() in EXT_IMAGEN][:MAX_IMAGENES]
    if videos:
        nota_extra = "- Nota: me mandaron videos que no puedes ver; revisa solo las imágenes y pide una tira de cuadros si hace falta."
    if not imagenes:
        nota_extra += "\n- No hay imágenes: revisa los archivos de texto que se indican."
    rel = lambda ps: ", ".join(str(p.relative_to(RAIZ)) if str(p).startswith(str(RAIZ)) else str(p) for p in ps) or "(ninguna)"
    prompt = PLANTILLA.format(
        tarea=tarea, etapa=etapa, contexto=pedido.get("contexto", "(sin contexto)"),
        imagenes=rel(rutas(pedido.get("imagenes"))), referencias=rel(rutas(pedido.get("referencias"))),
        leer=", ".join(pedido.get("leer", [])) or "(nada)", nota_extra=nota_extra)

    quien = pedido.get("revisor", "auto")
    orden = ["astra"]   # 2026-12-01: el usuario no quiere gastar Claude en el bucle; "astra" = Codex (MODELO_CODEX)
    queremos = 1
    hechas = 0
    for revisor in orden:
        if hechas >= queremos:
            break
        log(f"{tarea} ({etapa}) en {carpeta.name}: revisa {revisor} con {len(imagenes)} imágenes...")
        t0 = time.time()
        if revisor == "astra":
            ok, texto = revisar_con_astra(prompt, imagenes, carpeta / f"_revision_tmp_{ahora()}.md")
            modelo = f"{MODELO_CODEX} ({ESFUERZO})"
        else:
            ok, texto = revisar_con_opus(prompt, imagenes)
            modelo = f"{MODELO_CLAUDE} ({ESFUERZO})"
        minutos = (time.time() - t0) / 60
        if ok:
            hechas += 1
            destino = carpeta / f"REVISION_{etapa}_{revisor}_{ahora()}.md"
            destino.write_text(
                f"# Revisión de {tarea} · etapa {etapa}\n\n- Revisor: {modelo}\n- Fecha: {datetime.now():%Y-%m-%d %H:%M}\n"
                f"- Imágenes: {rel(imagenes)}\n- Tardó: {minutos:.1f} min\n\n---\n\n{texto}\n", encoding="utf-8")
            log(f"  listo: {destino.name} ({minutos:.1f} min)")
        else:
            motivo = "sin cuota" if LIMITE.search(texto or "") else "error"
            log(f"  {revisor} falló ({motivo}): {(texto or '').strip()[-300:]}")

    if hechas:
        pedido_path.rename(carpeta / f"pedir_revision.hecho_{ahora()}.json")
        return
    pedido["intentos"] = int(pedido.get("intentos", 0)) + 1
    if pedido["intentos"] >= 2:
        (carpeta / f"REVISION_{etapa}_sin_revisor_{ahora()}.md").write_text(
            f"# Revisión de {tarea} · etapa {etapa}\n\nNingún revisor externo tuvo cuota después de 2 intentos.\n"
            "Haz tú una autocrítica honesta con la misma lista (veredicto, calificaciones, problemas con su arreglo) y sigue.\n",
            encoding="utf-8")
        pedido_path.rename(carpeta / f"pedir_revision.sin_revisor_{ahora()}.json")
        log("  sin revisor después de 2 intentos: la siguiente vuelta hará autocrítica.")
    else:
        pedido_path.write_text(json.dumps(pedido, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    if len(sys.argv) > 1:
        pedidos = [Path(sys.argv[1])]
    else:
        pedidos = sorted(BUSCAR_EN.rglob("pedir_revision.json"))
    if not pedidos:
        log("No hay pedidos de revisión.")
        return
    for p in pedidos:
        atender(p)


if __name__ == "__main__":
    main()
