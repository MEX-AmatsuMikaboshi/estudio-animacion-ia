"""trazo_mano_v15.py — LA MANO v15 "de diseñador desde cero" (T15, intento 4, el último).

Por qué, en sencillo:
  - En los intentos 1–3 de T15 el juez reconocía a la mano en el ~85 % de los trazos. La pista más fuerte
    ([MEDIDO], nivel_4_3d/elipse_caja/diagnostico_v14_*.json): la mano pone ~19 puntos por trazo y el diseñador 42.
    La v13 y la v14 arrancaban de la v8, que aprendió de Quick, Draw! (garabatos de ratón con pasos largos), y
    seguir entrenando con diseñadores no le quitó esa costumbre.
  - La v15 es la MISMA red (trazo_mano_v4.crear_red) pero arranca CON PESOS AL AZAR: no copia nada de la v1 ni de
    la v8. Aprende SOLO con los trazos de diseñador al ritmo de la tableta (datos_mano_v14.npz: personas de la
    referencia Professional1–3 y student1–5, con los puntos de hora repetida). Las personas del control NUNCA se
    usan para entrenar. [DECISIÓN DE DISEÑO]

Comandos (desde la raíz):
  python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/gpu_entreno_v15_c1.csv
         -- python -I herramientas/trazo_mano_v15.py entrenar --minutos 4.3
  (cada corrida sigue desde mano_v15.pt; al acabar se copia a mano_v15_cN.pt)
Uso: from trazo_mano_v14 import ManoV14; mano = ManoV14(ruta=".../mano_v15_c3.pt")  (misma clase, otra ruta)

Datos: Gryaditskaya et al., "OpenSketch", ACM ToG (SIGGRAPH Asia) 2019, https://repo-sam.inria.fr/d3/OpenSketch/ .
Licencia [SIN VERIFICAR]: solo medir y entrenar dentro del estudio.
"""
import argparse
import os
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import trazo_mano_v13 as m13  # noqa: E402
import trazo_mano_v4 as m4  # noqa: E402
import trazo_mano_v14 as m14  # noqa: E402

PT15 = os.path.join(m13.DIR13, "mano_v15.pt")


def entrenar(minutos=4.3, semilla=15):
    import torch
    m13.DATOS13 = m14.DATOS14
    m13.PT13 = PT15
    if not os.path.exists(PT15):
        torch.manual_seed(semilla)
        red = m4.crear_red()
        opt = torch.optim.AdamW(red.parameters(), 1e-3, weight_decay=1e-5)
        torch.save({"red": red.state_dict(), "opt": opt.state_dict(), "paso": 0, "epoca": 0, "historia": [],
                    "inicio_v15": "desde cero (pesos al azar, semilla %d)" % semilla}, PT15)
        print(f"mano_v15.pt creada DESDE CERO ({sum(p.numel() for p in red.parameters())} parámetros, semilla {semilla})",
              flush=True)
    # m13.entrenar con continuar=True y PT13 ya existente NO copia la v8: solo sigue desde mano_v15.pt
    m13.entrenar(minutos, continuar=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["entrenar"])
    ap.add_argument("--minutos", type=float, default=4.3)
    a = ap.parse_args()
    entrenar(a.minutos)
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
