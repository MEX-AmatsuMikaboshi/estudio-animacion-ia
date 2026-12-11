# Mira el formato de los calcos U01 (solo lee). Uso: python -I ver_formato.py > ver_formato.txt
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
for ruta in ["pruebas/calco_trazos/U01_v4_1/trazos_v4.json",
             "pruebas/frente_U01/cambio_rasgos/calco_autora/trazos_v4.json",
             "pruebas/frente_U01/cambio_rasgos/con_nuestros_rasgos.json",
             "pruebas/frente_U01/cambio_rasgos/registro.json",
             "pruebas/calco_trazos/U01_v4_1/etiquetas_partes.json"]:
    p = RAIZ / ruta
    d = json.loads(p.read_text(encoding="utf-8"))
    print("=====", ruta, type(d).__name__)
    if isinstance(d, dict):
        for k, v in d.items():
            if isinstance(v, list):
                print(" ", k, "lista de", len(v), "->", json.dumps(v[0], ensure_ascii=False)[:500] if v else "")
            elif isinstance(v, dict):
                print(" ", k, "dict con", list(v.keys())[:15], json.dumps(v, ensure_ascii=False)[:300])
            else:
                print(" ", k, json.dumps(v, ensure_ascii=False)[:200])
    else:
        print("  lista de", len(d), json.dumps(d[0], ensure_ascii=False)[:500])
