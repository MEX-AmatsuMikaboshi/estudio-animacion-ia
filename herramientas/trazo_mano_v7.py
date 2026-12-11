"""trazo_mano_v7.py — LA MANO v7 (T07, intento 4): la mano v5 que SÍ puede aprender a quedarse quieta.

Por qué, en sencillo:
  - En Quick, Draw! la persona a menudo deja el dedo quieto antes de soltar: la pantalla anota un último punto en el
    MISMO píxel. Pasa en el 37,9 % de los trazos de entreno. [MEDIDO: nivel_2_figuras/examen_intento4/ruido_quieto.json]
  - Al preparar los datos (trazo_mano.preparar y trazo_mano_v5.preparar) a cada punto se le suma un ruido de ±0,5 píxel.
    Ese ruido convierte el paso quieto en un "pasito al azar": la meta del último paso mide < 0,05 px solo en el
    0,3 % de los trazos. Si la mano copiara perfecto esas metas, al pasarla a píxeles quedaría quieta el 18 %;
    la mano v5 lo hace el 16–17 %. Es decir: la mano aprendió bien lo que le enseñamos; le enseñamos mal. [MEDIDO: mismo json]
  - La v7 es la MISMA red y los MISMOS datos que la v5, con un solo cambio al cargarlos: en los pasos donde la persona
    NO se movió (desplazamiento 0 en píxeles: el último y, a veces, el primero; en medio no hay), la meta vale 0 exacto.
    El ruido se queda en todos los demás pasos (en T06, intento 3, quitar TODO el ruido dejó los pasos demasiado
    parejos). [DECISIÓN DE DISEÑO]
  - La "nube" de la red tiene un ancho mínimo (exp(-6) en unidades de la red, mucho menos que un píxel), así que puede
    aprender un pico en 0 sin romperse.
  - Sigue desde mano_v5.pt (no toca la v5). La pérdida de "prueba" NO se puede comparar con la de la v5 (cambian las metas).

Comandos (desde la raíz; GPU con el vigilante, corridas de 5 min que continúan solas):
  python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_2_figuras/gpu_entreno_v7.csv
         -- python -I herramientas/trazo_mano_v7.py entrenar --minutos 4.3 --continuar
Archivo: proyectos/02_trazo_natural/nivel_2_figuras/mano_v7.pt
Uso: import trazo_mano_v7 as m7; mano = m7.ManoV7(); trazos = mano.dibujar(guias, semilla=0)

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

PT7 = os.path.join(m5.DIR5, "mano_v7.pt")
_cargar_original = m1.cargar_datos


def cargar_sin_ruido_en_quietos():
    """Igual que trazo_mano.cargar_datos, pero la meta de los pasos sin movimiento real vale 0 exacto."""
    z, xs, ys = _cargar_original()
    T, it, esc = z["trazos"], z["inicio_trazo"], z["escala"]
    n_ult = n_pri = n_medio = 0
    for i in range(len(ys)):
        px = T[it[i]:it[i + 1], :2].astype(np.float64) * float(esc[i])
        cero = np.all(np.abs(np.diff(px, axis=0)) < 1e-3, axis=1)
        if len(cero) != len(ys[i]):
            continue                                       # por si acaso: no tocar lo que no cuadra
        if cero.any():
            ys[i][cero, :2] = 0.0
            n_ult += int(cero[-1])
            n_pri += int(cero[0]) if len(cero) > 1 else 0
            n_medio += int(cero[1:-1].sum())
    del T
    print(f"metas puestas en 0 exacto: {n_ult} últimos pasos, {n_pri} primeros, {n_medio} de en medio "
          f"(de {len(ys)} trazos)", flush=True)
    return z, xs, ys


def entrenar(minutos=4.3, continuar=False):
    import torch
    m1.DATOS = m5.DATOS5
    m4.PT4 = PT7
    m1.cargar_datos = cargar_sin_ruido_en_quietos
    if not continuar or not os.path.exists(PT7):
        shutil.copyfile(m5.PT5, PT7)
        ck = torch.load(PT7, map_location="cpu")
        ck["historia"] = [dict(h, de=h.get("de", "v5")) for h in ck["historia"]]
        ck["inicio_v7"] = ck["paso"]
        torch.save(ck, PT7)
        print(f"mano_v7.pt creada desde mano_v5.pt (paso {ck['paso']}); metas quietas sin ruido", flush=True)
    m4.entrenar(minutos, continuar=True)


class ManoV7(m5.ManoV5):
    def __init__(self, dev=None, ruta=PT7):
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
