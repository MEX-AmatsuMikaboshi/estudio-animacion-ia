"""prueba_gpu.py — entrenamiento de juguete (1 minuto) para probar PyTorch en la Quadro GP100 y el vigilante.

- Dice qué tarjeta ve PyTorch y comprueba una multiplicación de matrices en GPU contra la CPU.
- Entrena una red chica (unos 0.5 M de parámetros) con datos al azar durante --segundos.
- Guarda un punto de control (.pt) cada --guardar-cada segundos y al recibir Ctrl+Break; --continuar sigue desde él.

Comando (a través del vigilante):
  python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_0_datos/prueba_gpu_vigilante.csv -- python -I proyectos/02_trazo_natural/nivel_0_datos/prueba_gpu.py --segundos 60
"""
import argparse
import os
import signal
import sys
import time

import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "herramientas"))
from trazo_vigilante import esperar_si_caliente  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--segundos", type=float, default=60)
    ap.add_argument("--guardar-cada", type=float, default=20)
    ap.add_argument("--continuar", action="store_true")
    ap.add_argument("--pt", default=os.path.join(AQUI, "prueba_gpu.pt"))
    a = ap.parse_args()

    assert torch.cuda.is_available(), "PyTorch no ve CUDA"
    dev = torch.device("cuda:0")
    print("tarjeta:", torch.cuda.get_device_name(0), "| capacidad", torch.cuda.get_device_capability(0),
          "| torch", torch.__version__, flush=True)
    g = torch.Generator().manual_seed(0)
    A, B = torch.randn(512, 512, generator=g), torch.randn(512, 512, generator=g)
    err = (A.to(dev) @ B.to(dev)).cpu().sub(A @ B).abs().max().item()
    print(f"multiplicación de matrices GPU vs CPU: error máximo {err:.2e} ({'bien' if err < 1e-2 else 'MAL'})", flush=True)

    red = torch.nn.Sequential(torch.nn.Linear(64, 512), torch.nn.GELU(), torch.nn.Linear(512, 512), torch.nn.GELU(),
                              torch.nn.Linear(512, 64)).to(dev)
    opt = torch.optim.Adam(red.parameters(), 1e-3)
    paso = 0
    if a.continuar and os.path.exists(a.pt):
        ck = torch.load(a.pt, map_location=dev)
        red.load_state_dict(ck["red"])
        opt.load_state_dict(ck["opt"])
        paso = ck["paso"]
        print("continúo desde el paso", paso, flush=True)
    print("parámetros:", sum(p.numel() for p in red.parameters()), flush=True)

    def guardar(motivo):
        torch.save({"red": red.state_dict(), "opt": opt.state_dict(), "paso": paso}, a.pt)
        print(f"punto de control guardado (paso {paso}, {motivo})", flush=True)

    def al_parar(*_):
        guardar("me pidieron parar")
        sys.exit(0)

    signal.signal(signal.SIGBREAK if hasattr(signal, "SIGBREAK") else signal.SIGINT, al_parar)
    W = torch.randn(64, 64, device=dev) / 8
    t0 = ultimo = time.time()
    pausa_total = 0.0
    while time.time() - t0 - pausa_total < a.segundos:
        pausa_total += esperar_si_caliente()
        x = torch.randn(4096, 64, device=dev)
        loss = torch.nn.functional.mse_loss(red(x), torch.tanh(x @ W))
        opt.zero_grad()
        loss.backward()
        opt.step()
        paso += 1
        if paso % 2000 == 0:
            torch.cuda.synchronize()
            print(f"paso {paso}  pérdida {loss.item():.5f}  {time.time() - t0:.0f} s", flush=True)
        if time.time() - ultimo > a.guardar_cada:
            guardar("cada %ds" % a.guardar_cada)
            ultimo = time.time()
    guardar(f"fin; {pausa_total:.0f} s en pausa para enfriar")


if __name__ == "__main__":
    main()
