"""Genera todos los dibujos de la prueba de Claude (encargo 34), solo con el procesador.

Uso, desde la raíz del estudio:
    python -I proyectos/02_trazo_natural/prueba_claude_objetos/generar.py            # todo
    python -I proyectos/02_trazo_natural/prueba_claude_objetos/generar.py --objetos sofa --versiones 1 2 3
    python -I proyectos/02_trazo_natural/prueba_claude_objetos/generar.py --solo-laminas

Las vistas "antes" salen del catálogo con antes.py (solo lo lee):
    python -I proyectos/02_trazo_natural/prueba_claude_objetos/antes.py
"""
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[_v] = "4"

import argparse
import json
from pathlib import Path
import sys
import time

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import numpy as np
from PIL import Image

import modelos
import motor
from vistas_comunes import NOMBRES_VISTA, VISTAS, Camara

LADO = 1600
VERSIONES_FINALES = {"sofa": 3, "mesa_centro": 3, "mesa": 2, "estufa": 2}
# Marco de cada objeto: (alto del cuadro, corrimiento vertical del centro) para que quepa entero
MARCO = {"sofa": (LADO, 0), "mesa_centro": (LADO, 0), "mesa": (LADO, 0), "estufa": (1800, 150)}


def camara(obj, clave, lado=LADO):
    datos = json.loads((AQUI / obj / "anterior" / "camara.json").read_text(encoding="utf-8"))
    giro, altura = VISTAS[obj][clave]
    alto, mover = MARCO[obj]
    return Camara(datos["pivote_mm"], datos["radio_mm"], giro, altura, lado, alto=alto, mover=(0, mover))


def construir(obj, v):
    return getattr(modelos, obj)(v)


def vista(obj, v, clave):
    cam = camara(obj, clave)
    partes = construir(obj, v)
    img, datos = motor.dibujar(partes, cam, contactos=modelos.CONTACTOS.get(obj))
    return img, datos


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--objetos", nargs="*", default=list(VISTAS))
    ap.add_argument("--versiones", nargs="*", type=int)
    ap.add_argument("--vistas", nargs="*", default=["ojos_34", "otro_34", "arriba"])
    ap.add_argument("--solo-laminas", action="store_true")
    a = ap.parse_args()
    registro = {}
    if not a.solo_laminas:
        for obj in a.objetos:
            versiones = a.versiones or list(range(1, VERSIONES_FINALES[obj] + 1))
            for v in versiones:
                for clave in a.vistas:
                    t0 = time.time()
                    img, datos = vista(obj, v, clave)
                    destino = AQUI / obj / "versiones"
                    destino.mkdir(parents=True, exist_ok=True)
                    img.save(destino / f"v{v}_{clave}.png")
                    if v == VERSIONES_FINALES[obj]:
                        img.save(AQUI / obj / f"{clave}.png")
                    datos["segundos"] = round(time.time() - t0, 1)
                    registro[f"{obj}/v{v}/{clave}"] = datos
                    print(obj, f"v{v}", clave, datos, flush=True)
        ruta = AQUI / "registro_generar.json"
        viejo = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}
        viejo.update(registro)
        ruta.write_text(json.dumps(viejo, indent=1, ensure_ascii=False), encoding="utf-8")
    if (AQUI / "laminas.py").exists():
        import laminas
        laminas.todas()


if __name__ == "__main__":
    main()
