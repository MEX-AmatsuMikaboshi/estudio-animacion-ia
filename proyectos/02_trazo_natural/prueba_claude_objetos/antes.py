"""Dibuja la versión ANTERIOR (la del catálogo) en las mismas tres cámaras que la nueva.

Solo lee el catálogo: importa su regenerador y su guion, y guarda las imágenes aquí.
Corre en procesador. Uso, desde la raíz del estudio:
    python -I proyectos/02_trazo_natural/prueba_claude_objetos/antes.py [objeto ...]
"""
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[_v] = "4"

import json
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
CATALOGO = AQUI.parent / "catalogo_objetos"
sys.path.insert(0, str(CATALOGO))
sys.path.insert(0, str(AQUI))

from vistas_comunes import VISTAS  # noqa: E402

ESCALA_SALIDA = 1600


def main():
    import torch
    torch.set_num_threads(4)
    from PIL import Image
    import generar as g

    objetos = sys.argv[1:] or list(VISTAS)
    for nombre in objetos:
        guion = json.loads((CATALOGO / nombre / "guion.json").read_text(encoding="utf-8"))
        vistas = g.Vistas(guion)
        destino = AQUI / nombre / "anterior"
        destino.mkdir(parents=True, exist_ok=True)
        # La cámara del catálogo se ajusta a la caja del modelo viejo; se guarda para usar la misma.
        import numpy as np
        vert = np.asarray(vistas.objeto.vertices, float) * guion["mm_por_unidad"]
        pivote = (vert.min(0) + vert.max(0)) / 2
        radio = float(np.linalg.norm(vert - pivote, axis=1).max())
        (destino / "camara.json").write_text(json.dumps(dict(
            pivote_mm=pivote.round(3).tolist(), radio_mm=round(radio, 3),
            caja_min_mm=vert.min(0).round(3).tolist(), caja_max_mm=vert.max(0).round(3).tolist()),
            indent=2), encoding="utf-8")
        for clave, (giro, altura) in VISTAS[nombre].items():
            imagen = vistas.tomar(giro, altura)[0].convert("L")
            imagen.save(destino / f"{clave}_nativa.png")
            grande = imagen.resize((ESCALA_SALIDA, ESCALA_SALIDA), Image.LANCZOS)
            grande.save(destino / f"{clave}.png")
            print(nombre, clave, giro, altura, imagen.size, flush=True)


if __name__ == "__main__":
    main()
