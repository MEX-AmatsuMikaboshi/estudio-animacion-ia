"""Director 3D con repasos limitados, uniones suaves y rescate de trazos con la mano."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trazo_director_v3 as v3
from trazo_respaldo_motor import DibujanteConRescate
from trazo_uniones import ContornoConUniones, pintar as pintar_trazos

td = v3.td
leer_guion = v3.leer_guion
MEDIDAS_UNIONES = (Path(__file__).resolve().parents[1] / "proyectos" / "02_trazo_natural" /
                  "nivel_4_3d" / "uniones" / "opensketch_uniones.json")


class Taller(td.Taller):
    """Conserva los puntos de las calcomanías y recupera los trazos del dibujo 3D."""

    def __init__(self, modo="3d"):
        super().__init__(modo)
        self.rescate = DibujanteConRescate(self.dib) if modo == "3d" else None

    def dibujar(self, trazos, lado, semilla):
        if self.rescate is None:
            return super().dibujar(trazos, lado, semilla)
        self.rescate.semilla = semilla
        dibujo = self.rescate.dibujar(trazos, lado)
        for d, t in zip(dibujo, trazos, strict=True):
            d["pieza"] = getattr(t, "pieza", "")
        if dibujo:
            self.cm.ajustar_duraciones(dibujo, self.modelo_dur, np.random.default_rng(semilla + 77))
        return dibujo, dict(self.rescate.ultimo)


class Pincel(ContornoConUniones):
    def __init__(self):
        # ContornoLimpio fija el límite de T23. La presión se midió en T11.
        medidas = json.loads(MEDIDAS_UNIONES.read_text(encoding="utf-8"))
        presion = medidas["grupos"]["profesionales"]["por_tolerancia"]["0.012"]["presion_entrada"]["p50"]
        super().__init__(presion, atenuar_arcos=True)


def dibujar_guion(guion, lado_px=480, camara=None, taller=None, pincel=None):
    limpio, piezas, avisos, perfiles = leer_guion(guion)
    if limpio["modo"] == "2d":
        return dict(td.dibujar_guion(guion, lado_px, camara, taller), lado_px=lado_px)
    taller, pincel = taller or Taller(), pincel or Pincel()
    r = v3.dibujar_vista(piezas, perfiles, dict(limpio["camara"], **(camara or {})), lado_px,
                         taller, pincel, limpio["semilla"])
    if limpio.get("calcomanias"):
        marcas = td.preparar_calcomanias(limpio["calcomanias"], taller, limpio["semilla"])
        r["marcas"] = v3.situar_marcas(marcas, piezas, r["vista"], r["solidos"])
    return dict(r, guion=limpio, avisos=avisos)


def pintar(resultado, hasta_ms=None, solo_firme=False, construccion=False, ss=3, grosor=2.4,
           color_calcomania=None):
    if "vista" not in resultado:
        return td.pintar_cuadro(resultado, resultado["lado_px"], ss=ss, grosor=grosor, hasta_ms=hasta_ms)
    lado = resultado["vista"].lado_px
    dibujo = resultado["dibujo"]
    if solo_firme:
        dibujo = [d for d in dibujo if d["tipo"] == "contorno"]
    colores = {"contorno": (29, 30, 35), "construccion": (204, 211, 222)} if resultado["solidos"] else None
    im = Image.new("RGB", (lado * ss, lado * ss), "white")
    pintar_trazos(ImageDraw.Draw(im), dibujo, zoom=ss, grosor=grosor, hasta_ms=hasta_ms, colores=colores)
    im = im.resize((lado, lado), Image.Resampling.LANCZOS)
    if resultado["marcas"]:
        inicio = None if hasta_ms is None else hasta_ms - td._tiempo_total(dibujo)
        firme, tenue = td.pintar_calcomanias(resultado["marcas"], lado, ss, grosor, inicio,
                                               construccion and not solo_firme)
        tinta = color_calcomania or (25, 25, 30)
        im.paste(tinta, mask=tenue)
        im.paste(tinta, mask=firme)
    return im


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
    r = dibujar_guion(args.entrada.read_text(encoding="utf-8"), args.lado)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    pintar(r).save(args.salida)


if __name__ == "__main__":
    main()
