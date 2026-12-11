"""Mide la cuota de Codex (límite de 5 h y semanal) leyendo las sesiones que guarda Codex.

Codex escribe en ~/.codex/sessions/AAAA/MM/DD/rollout-*.jsonl un evento "token_count" con
rate_limits.primary (ventana de 5 h) y rate_limits.secondary (semana), en "porcentaje usado".
No gasta tokens: solo lee esos archivos. Lo que se use fuera de esta PC (app en otro equipo, nube)
no aparece aquí.

Uso:
  python -I herramientas/medir_cuota_codex.py                      (estado actual y ventanas de los últimos 10 días)
  python -I herramientas/medir_cuota_codex.py --desde "2026-12-01 00:40"   (solo desde esa hora)
"""
import argparse
import datetime as dt
import glob
import json
import os

BASE = os.path.expanduser("~/.codex/sessions")


def leer(desde):
    filas = []
    dia0 = (desde - dt.timedelta(days=1)).strftime("%Y/%m/%d")
    for f in glob.glob(os.path.join(BASE, "*", "*", "*", "rollout-*.jsonl")):
        rel = os.path.relpath(f, BASE).replace("\\", "/")
        if rel[:10] < dia0:
            continue
        modelo = esfuerzo = None
        with open(f, encoding="utf-8", errors="replace") as h:
            for linea in h:
                if '"turn_context"' in linea:
                    try:
                        p = json.loads(linea).get("payload", {})
                        modelo, esfuerzo = p.get("model", modelo), p.get("effort", esfuerzo)
                    except Exception:
                        pass
                if '"rate_limits"' not in linea:
                    continue
                try:
                    d = json.loads(linea)
                except Exception:
                    continue
                rl = d.get("payload", {}).get("rate_limits") or {}
                pr, se = rl.get("primary"), rl.get("secondary")
                if not pr or not se:
                    continue
                t = dt.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).astimezone().replace(tzinfo=None)
                if t < desde:
                    continue
                filas.append(dict(t=t, h5=pr["used_percent"], sem=se["used_percent"],
                                  r5=dt.datetime.fromtimestamp(pr["resets_at"]) if pr.get("resets_at") else None,
                                  rs=dt.datetime.fromtimestamp(se["resets_at"]) if se.get("resets_at") else None,
                                  plan=rl.get("plan_type"), modelo=f"{modelo}/{esfuerzo}"))
    filas.sort(key=lambda x: x["t"])
    return filas


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", help='"AAAA-MM-DD HH:MM" (hora de la PC)')
    a = ap.parse_args()
    desde = dt.datetime.strptime(a.desde, "%Y-%m-%d %H:%M") if a.desde else dt.datetime.now() - dt.timedelta(days=10)
    filas = leer(desde)
    if not filas:
        print("Sin registros de cuota desde", desde.strftime("%Y-%m-%d %H:%M"))
        return
    f = "%m-%d %H:%M"
    ventanas = {}
    for x in filas:  # resets_at varía unos segundos entre eventos: agrupar si está a menos de 10 min
        clave = next((k for k in ventanas if k and x["r5"] and abs((k - x["r5"]).total_seconds()) < 600), x["r5"])
        ventanas.setdefault(clave, []).append(x)
    print("Ventanas de 5 h (usado):")
    for r5, v in ventanas.items():
        a0, a1 = v[0], v[-1]
        d5, ds = a1["h5"] - a0["h5"], a1["sem"] - a0["sem"]
        prop = f"{ds / d5 * 100:.1f} pts del semanal por ventana completa" if d5 >= 20 else "muy poco para calcular"
        mods = ", ".join(sorted({x["modelo"] for x in v}))
        print(f"  {a0['t']:{f}} -> {a1['t']:{f}} ({(a1['t'] - a0['t']).total_seconds() / 60:.0f} min) | "
              f"5h {a0['h5']:.0f}% -> {a1['h5']:.0f}% | semanal {a0['sem']:.0f}% -> {a1['sem']:.0f}% | {prop} | {mods}")
    u = filas[-1]
    print(f"Último dato ({u['t']:{f}}): 5h {u['h5']:.0f}% usado (reinicia {u['r5']:{f}}), "
          f"semanal {u['sem']:.0f}% usado = {100 - u['sem']:.0f}% libre (reinicia {u['rs']:{f}}), plan {u['plan']}")


if __name__ == "__main__":
    main()
