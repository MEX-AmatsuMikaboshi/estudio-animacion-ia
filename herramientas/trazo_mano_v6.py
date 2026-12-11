"""trazo_mano_v6.py — LA MANO v6 (T07, intento 3): la mano v5 que practica MÁS EL FINAL de cada trazo.

Por qué, en sencillo:
  - En el examen del nivel 2 (intento 1) el juez se delataba sobre todo en el FINAL del trazo: si a todos los trazos
    se les quitan los 3 últimos puntos, el juez baja de 69,9 % a 63,7 %; si se quitan los 3 primeros, solo a 68,2 %.
    [MEDIDO: proyectos/02_trazo_natural/nivel_2_figuras/examen/donde_mira.py → donde_mira.json]
  - La mano v5 se queda quieta en el último punto el 16 % de las veces; la persona, el 32 %. [MEDIDO: examen/diagnostico.json]
  - La v6 es la MISMA red y los MISMOS datos que la v5. Solo cambia el peso de cada paso al aprender: los últimos
    6 pasos de cada trazo (cuando la ventana de 250 pasos sí incluye el final de verdad) pesan 4 veces más.
    [DECISIÓN DE DISEÑO: 6 pasos y 4 veces; no hay fuente, se mide en validación]
  - El aprendizaje sigue desde mano_v5.pt (no toca la v5). Ojo: la pérdida de "prueba" que imprime NO se puede comparar
    con la de la v5, porque ahora también va pesada.

Comandos (desde la raíz; GPU con el vigilante, corridas de 5 min que continúan solas):
  python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_2_figuras/gpu_entreno_v6.csv
         -- python -I herramientas/trazo_mano_v6.py entrenar --minutos 4.3 --continuar
Archivo: proyectos/02_trazo_natural/nivel_2_figuras/mano_v6.pt
Uso: import trazo_mano_v6 as m6; mano = m6.ManoV6(); trazos = mano.dibujar(guias, semilla=0)

Datos: Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0,
https://github.com/googlecreativelab/quickdraw-dataset
"""
import argparse
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_mano as m1  # noqa: E402
import trazo_mano_v4 as m4  # noqa: E402
import trazo_mano_v5 as m5  # noqa: E402

PT6 = os.path.join(m5.DIR5, "mano_v6.pt")
ULTIMOS = 6
PESO = 4.0
_lote_original = m1.lote


def lote_con_final(xs, ys, idx, rng, max_pasos=250):
    """Igual que trazo_mano.lote, pero la máscara M lleva PESO en los últimos ULTIMOS pasos de cada trazo
    (solo si la ventana termina en el final real del trazo: la marca 'fin' del último paso vale 1)."""
    X, Y, M = _lote_original(xs, ys, idx, rng, max_pasos)
    Mn = M.numpy().copy()
    Yn = Y.numpy()
    for k in range(Mn.shape[0]):
        n = int(Mn[k].sum())
        if n and Yn[k, n - 1, 2] > 0.5:
            Mn[k, max(0, n - ULTIMOS):n] = PESO
    import torch
    return X, Y, torch.from_numpy(Mn)


def entrenar(minutos=4.3, continuar=False):
    import torch
    m1.DATOS = m5.DATOS5
    m4.PT4 = PT6
    m1.lote = lote_con_final
    if not continuar or not os.path.exists(PT6):
        shutil.copyfile(m5.PT5, PT6)
        ck = torch.load(PT6, map_location="cpu")
        ck["historia"] = [dict(h, de=h.get("de", "v5")) for h in ck["historia"]]
        ck["inicio_v6"] = ck["paso"]
        torch.save(ck, PT6)
        print(f"mano_v6.pt creada desde mano_v5.pt (paso {ck['paso']}); final x{PESO:g} en los últimos {ULTIMOS} pasos", flush=True)
    m4.entrenar(minutos, continuar=True)


class ManoV6(m5.ManoV5):
    def __init__(self, dev=None, ruta=PT6):
        super().__init__(dev=dev, ruta=ruta)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["entrenar"])
    ap.add_argument("--minutos", type=float, default=4.3)
    ap.add_argument("--continuar", action="store_true")
    a = ap.parse_args()
    entrenar(a.minutos, a.continuar)
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
