"""Comprobaciones de la prueba (encargo 34). Uso, desde la raíz del estudio:
    python -I proyectos/02_trazo_natural/prueba_claude_objetos/comprobar.py
Revisa tamaños, que al repetir una vista salga idéntica y que no se cargue nada de la tarjeta gráfica."""
import hashlib
import json
import os
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import generar  # noqa: E402  (pone CUDA_VISIBLE_DEVICES=-1 antes de todo)
from PIL import Image  # noqa: E402

res = {}
tamanos = {}
for f in ["lamina_antes_despues.png", "sala.png"] + [f"{o}/{v}.png" for o in ("sofa", "mesa_centro", "mesa", "estufa")
                                                    for v in ("ojos_34", "otro_34", "arriba")]:
    tamanos[f] = Image.open(AQUI / f).size
res["tamanos"] = tamanos
res["vistas_de_1600_o_mas"] = all(w >= 1600 for f, (w, h) in tamanos.items() if "/" in f)
res["sala_1920x1080"] = tamanos["sala.png"] == (1920, 1080)
h0 = hashlib.sha256((AQUI / "sofa/ojos_34.png").read_bytes()).hexdigest()
img, _ = generar.vista("sofa", 3, "ojos_34")
tmp = AQUI / "_repeticion.png"
img.save(tmp)
h1 = hashlib.sha256(tmp.read_bytes()).hexdigest()
tmp.unlink()
res["misma_imagen_al_repetir_sofa_ojos"] = h0 == h1
res["torch_cargado"] = "torch" in sys.modules
res["CUDA_VISIBLE_DEVICES"] = os.environ.get("CUDA_VISIBLE_DEVICES")
(AQUI / "comprobaciones.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, indent=1, ensure_ascii=False))
