"""Mira (solo lectura) el formato de las etiquetas de partes de U01 y del rearmado. Salida: ver_partes.txt."""
import json
from pathlib import Path

C = Path(__file__).resolve().parent
R = C.parents[2]
out = []
d = json.loads((R / "pruebas/calco_trazos/U01_v4_1/etiquetas_partes.json").read_text(encoding="utf-8"))
out.append(f"etiquetas: {type(d).__name__} {list(d)[:12] if isinstance(d, dict) else len(d)}")
if isinstance(d, dict):
    for k, v in list(d.items())[:8]:
        out.append(f"  {k}: {str(v)[:500]}")
r = json.loads((C / "rearmado_u01.json").read_text(encoding="utf-8"))
out.append(f"rearmado: {list(r)}")
t = r["trazos"][0]
out.append(f"  trazo: { {k: str(v)[:200] for k, v in t.items()} }")
for k, v in r.items():
    if k != "trazos":
        out.append(f"  {k}: {str(v)[:300]}")
v4 = json.loads((R / "pruebas/calco_trazos/U01_v4_1/trazos_v4.json").read_text(encoding="utf-8"))
out.append(f"v4: {list(v4)}")
t = v4["trazos"][0] if "trazos" in v4 else None
out.append(f"  trazo v4: { {k: str(v)[:200] for k, v in t.items()} if t else None}")
(C / "ver_partes.txt").write_text("\n".join(out), encoding="utf-8")
