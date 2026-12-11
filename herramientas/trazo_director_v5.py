"""Director 3D con el ajuste de puntas de aristas visibles de una caja sola."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trazo_director_v4 as v4
from trazo_aristas_cubo import PincelAristas as Pincel

Taller = v4.Taller
leer_guion = v4.leer_guion
pintar = v4.pintar
td = v4.td


def dibujar_guion(guion, lado_px=480, camara=None, taller=None, pincel=None):
    if pincel is None:
        pincel = Pincel()
    return v4.dibujar_guion(guion, lado_px, camara, taller, pincel)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("accion", choices=["dibujar"])
    ap.add_argument("entrada", type=Path)
    ap.add_argument("--salida", type=Path, required=True)
    ap.add_argument("--lado", type=int, default=480)
    args = ap.parse_args()
    if not 128 <= args.lado <= 2048:
        ap.error("--lado debe ser de 128 a 2048 píxeles")
    import torch
    torch.set_num_threads(4)
    resultado = dibujar_guion(args.entrada.read_text(encoding="utf-8"), args.lado)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    pintar(resultado).save(args.salida)


if __name__ == "__main__":
    main()
