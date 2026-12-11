"""trazo_mano_v4.py — LA MANO v4 (T06, intento 4): la mano decide SU PROPIO TIEMPO, punto por punto.

Por qué, en sencillo:
  - En las manos v1 a v3 el tiempo entre puntos venía de afuera (copiado de trazos humanos) y la red solo
    decidía cuánto moverse en ese tiempo. Pero la pantalla de Quick, Draw! anota un punto CUANDO la pluma se
    mueve: el tiempo y el movimiento van juntos. [MEDIDO en nivel_1_mano/examen_intento3/paso_y_tiempo.json]
    en la persona el largo del paso casi no sigue al intervalo (correlación −0,08); en la mano v2 sí (+0,09).
  - La v4 hace dos preguntas en cada paso, en este orden:
      1) ¿cuánto tiempo pasa hasta el siguiente punto?  (una de 80 cajitas: 1, 2, ..., 60 ms, y de 60 a 3000 ms
         en 20 cajitas que crecen); se sortea una.
      2) sabiendo ese tiempo, ¿cuánto se mueve y si ya levanta?  (la misma "nube" de 20 gaussianas de la v1).
    Así aprende juntos el ritmo y el movimiento, como los registra la pantalla. [DECISIÓN DE DISEÑO]
  - La entrada ya NO trae el intervalo de este paso (columna 20 de los datos v1 en cero); sí trae el anterior
    y el tiempo acumulado, que ahora salen de la propia mano.
  - Datos: los mismos pares de la v1 (nivel_1_mano/datos_mano.npz). La red arranca con la entrada y la GRU de la
    v1 (mano.pt) para aprender más rápido; las dos cabezas son nuevas. [DECISIÓN DE DISEÑO]
  - Al dibujar se conservan las reglas de la v1/v2 para levantar (no lejos del final; 15 pasos en el final;
    freno de seguridad de 3× los puntos de un trazo humano de largo parecido + 20).

Comandos (desde la raíz; el entrenamiento SIEMPRE con el vigilante):
  python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/gpu_entreno_v4.csv
         -- python -I herramientas/trazo_mano_v4.py entrenar --minutos 15 [--continuar]
Archivo: nivel_1_mano/mano_v4.pt (no toca los de la v1 a v3).
Uso: import trazo_mano_v4 as m4; mano = m4.ManoV4(); trazos = mano.dibujar(guias, semilla=0)

Datos: Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0,
https://github.com/googlecreativelab/quickdraw-dataset
"""
import argparse
import os
import signal
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_mano as m1  # noqa: E402
import trazo_mano_v2 as m2  # noqa: E402

PT4 = os.path.join(m1.DIR_M, "mano_v4.pt")
COL_DT = 20                                   # columna del intervalo de este paso en los rasgos de la v1
# cajitas de tiempo (ms): una por cada entero de 1 a 60, luego 20 cajitas logarítmicas de 60 a 3000
BORDES = np.concatenate([np.arange(0.5, 60.6, 1.0), np.geomspace(60.5, 3000.0, 21)[1:]])
NB = len(BORDES) - 1                          # 80


def caja_de(dt_ms):
    return np.clip(np.searchsorted(BORDES, np.clip(dt_ms, 1.0, 2999.0)) - 1, 0, NB - 1)


def sortear_dt(caja, rng):
    """Un tiempo dentro de la cajita: entero exacto si es de 1 a 60 ms; si no, al azar (log) y redondeado."""
    lo, hi = BORDES[caja], BORDES[caja + 1]
    u = rng.random(len(caja))
    v = np.exp(np.log(lo) + u * (np.log(hi) - np.log(lo)))
    return np.where(caja < 60, caja + 1.0, np.round(v))


def rasgos_dt(dt_ms):
    """Lo que la cabeza del paso sabe del tiempo elegido (en la misma escala que la v1)."""
    import torch
    return torch.stack([torch.log(dt_ms) / 5.0, dt_ms / 1000.0 * m1.ESC], -1)


def crear_red():
    import torch.nn as nn
    import torch

    class Mano4(nn.Module):
        def __init__(self, h=256):
            super().__init__()
            self.ent = nn.Sequential(nn.Linear(m1.N_RASGOS, 128), nn.GELU())
            self.gru = nn.GRU(128, h, num_layers=2, batch_first=True, dropout=0.1)
            self.sal_dt = nn.Sequential(nn.Linear(h, 256), nn.GELU(), nn.Linear(256, NB))
            self.sal = nn.Sequential(nn.Linear(h + 2, 256), nn.GELU(), nn.Linear(256, 6 * m1.K_MEZCLA + 1))

        def forward(self, x, h0=None):
            o, h = self.gru(self.ent(x), h0)
            return o, h

        def paso(self, o, dt_ms):
            return self.sal(torch.cat([o, rasgos_dt(dt_ms)], -1))

    return Mano4()


def entrenar(minutos=15.0, continuar=False, guardar_cada=120.0, tam_lote=128, semilla=0):
    """Copia del bucle de trazo_mano.entrenar, con la pérdida del tiempo añadida."""
    import torch
    from trazo_vigilante import esperar_si_caliente
    assert torch.cuda.is_available(), "PyTorch no ve CUDA"
    dev = torch.device("cuda:0")
    torch.cuda.set_per_process_memory_fraction(0.6, 0)
    torch.manual_seed(semilla)
    rng = np.random.default_rng(semilla)
    t_c = time.time()
    z, xs, ys = m1.cargar_datos()
    parte = z["parte"]
    ent = np.where(parte == "entreno")[0]
    val = np.where(parte == "prueba")[0]
    print(f"datos: {len(ent)} trazos para entrenar, {len(val)} para vigilar ({time.time() - t_c:.0f} s)", flush=True)
    red = crear_red().to(dev)
    print("parámetros de la mano v4:", sum(p.numel() for p in red.parameters()), "| tarjeta:", torch.cuda.get_device_name(0), flush=True)
    opt = torch.optim.AdamW(red.parameters(), 1e-3, weight_decay=1e-5)
    historia, paso, epoca = [], 0, 0
    if continuar and os.path.exists(PT4):
        ck = torch.load(PT4, map_location=dev)
        red.load_state_dict(ck["red"])
        opt.load_state_dict(ck["opt"])
        historia, paso, epoca = ck["historia"], ck["paso"], ck["epoca"]
        print(f"continúo desde el paso {paso} (época {epoca})", flush=True)
    else:
        v1 = torch.load(m1.PT, map_location=dev)["red"]
        propio = red.state_dict()
        copiados = [k for k in v1 if (k.startswith("ent.") or k.startswith("gru.")) and k in propio]
        propio.update({k: v1[k] for k in copiados})
        red.load_state_dict(propio)
        print(f"arranco con {len(copiados)} tensores de la v1 (entrada y GRU)", flush=True)

    def guardar(motivo):
        torch.save({"red": red.state_dict(), "opt": opt.state_dict(), "paso": paso, "epoca": epoca,
                    "historia": historia}, PT4)
        print(f"punto de control guardado: paso {paso}, {motivo}", flush=True)

    def al_parar(*_):
        guardar("me pidieron parar")
        sys.stdout.flush()
        os._exit(0)

    signal.signal(signal.SIGBREAK if hasattr(signal, "SIGBREAK") else signal.SIGINT, al_parar)
    ce = torch.nn.CrossEntropyLoss(reduction="none")

    def perdidas(X, Y, M):
        dt_ms = (X[..., COL_DT] * 1000.0 / m1.ESC).clamp(1.0, 2999.0)
        caja = torch.from_numpy(caja_de(dt_ms.cpu().numpy())).to(dev)
        X = X.clone()
        X[..., COL_DT] = 0.0
        o, _ = red(X)
        nll, bce = m1.perdida(red.paso(o, dt_ms), Y, M)
        lt = ce(red.sal_dt(o).reshape(-1, NB), caja.reshape(-1)).reshape(M.shape)
        return nll, bce, (lt * M).sum() / M.sum().clamp(min=1)

    lon = np.asarray([min(len(xs[i]), 250) for i in ent])
    t0 = ultimo = time.time()
    pausa, fin = 0.0, False
    while not fin:
        orden = ent[np.argsort(lon + rng.uniform(0, 6, len(ent)))]
        lotes = [orden[b:b + tam_lote] for b in range(0, len(orden), tam_lote)]
        rng.shuffle(lotes)
        red.train()
        s = np.zeros(3)
        cuenta = 0
        for idx in lotes:
            pausa += esperar_si_caliente()
            X, Y, M = (v.to(dev) for v in m1.lote(xs, ys, idx, rng))
            nll, bce, lt = perdidas(X, Y, M)
            loss = nll + bce + lt
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(red.parameters(), 1.0)
            opt.step()
            paso += 1
            s += [nll.item(), bce.item(), lt.item()]
            cuenta += 1
            if time.time() - ultimo > guardar_cada:
                guardar(f"cada {guardar_cada:.0f} s")
                ultimo = time.time()
            if time.time() - t0 - pausa > minutos * 60:
                fin = True
                break
        epoca += 1
        red.eval()
        v = np.zeros(3)
        nb = 0
        with torch.no_grad():
            for b in range(0, len(val), 256):
                X, Y, M = (q.to(dev) for q in m1.lote(xs, ys, val[b:b + 256], rng, 10 ** 6))
                v += [q.item() for q in perdidas(X, Y, M)]
                nb += 1
        s = [float(q) for q in s / max(cuenta, 1)]
        v = [float(q) for q in v / nb]
        historia.append({"epoca": epoca, "paso": paso, "nll_entreno": s[0], "fin_entreno": s[1], "tiempo_entreno": s[2],
                         "nll_prueba": v[0], "fin_prueba": v[1], "tiempo_prueba": v[2],
                         "minutos": round((time.time() - t0) / 60, 2)})
        print(f"época {epoca}: nll {s[0]:.3f} (prueba {v[0]:.3f})  levantar {s[1]:.4f} ({v[1]:.4f})  "
              f"tiempo {s[2]:.3f} ({v[2]:.3f})  {(time.time() - t0) / 60:.1f} min", flush=True)
        for g in opt.param_groups:
            g["lr"] = max(g["lr"] * 0.9, 1e-4)
    guardar(f"fin; {pausa:.0f} s en pausa para enfriar")


class ManoV4(m2.ManoV2):
    """Usa las plantillas de la v2 solo para el freno de seguridad; el tiempo lo decide la red."""

    def __init__(self, dev=None, ruta=PT4):
        import torch
        self.torch = torch
        self.dev = dev or torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        if self.dev.type == "cuda":
            torch.cuda.set_per_process_memory_fraction(0.6, 0)
        self.red = crear_red().to(self.dev)
        self.ck = torch.load(ruta, map_location=self.dev)
        self.red.load_state_dict(self.ck["red"])
        self.red.eval()
        z = np.load(m1.DATOS)
        ent = np.flatnonzero(z["parte"] == "entreno")
        T, it, ig = z["trazos"], z["inicio_trazo"], z["inicio_guia"]
        self.plantillas = [np.clip(np.diff(T[it[i]:it[i + 1], 2].astype(float)), 1.0, 1000.0) for i in ent]
        self.largo_guia = np.asarray([(ig[i + 1] - ig[i] - 1) * m1.PASO_G for i in ent])
        self._orden = np.argsort(self.largo_guia)
        self._largos_ordenados = self.largo_guia[self._orden]

    def dibujar(self, guias, semilla=0, temperatura=1.0, max_factor=4.0, temp_dt=1.0):
        torch = self.torch
        rng = np.random.default_rng(semilla)
        G = [m1.remuestrear(g) for g in guias]
        B = len(G)
        mlen = np.asarray([len(g) for g in G])
        Gp = m1.rellenar([g.astype(np.float32) for g in G]).astype(float)
        largo = (mlen - 1) * m1.PASO_G
        tope = np.asarray([3 * len(self.plantilla(L, rng)) + 20 for L in largo])
        max_pasos = int(max(40, np.max(largo) / 0.004 * max_factor, tope.max()))
        pos = Gp[:, 0].copy()
        j = np.zeros(B, np.int64)
        prev_d = np.zeros((B, 2))
        prev_dt = np.zeros(B)
        t = np.zeros(B)
        primero = np.ones(B)
        vivo = np.ones(B, bool)
        salida = [[np.array([pos[b, 0], pos[b, 1], 0.0])] for b in range(B)]
        h = None
        en_final = np.zeros(B, int)
        r = np.arange(B)
        with torch.no_grad():
            for k in range(max_pasos):
                x = m1.rasgos(Gp, mlen, pos, j, prev_d, prev_dt, np.zeros(B), t, primero)
                o, h = self.red(torch.from_numpy(x[:, None, :]).to(self.dev), h)
                # 1) el tiempo
                lq = torch.log_softmax(self.red.sal_dt(o)[:, 0] / temp_dt, -1).cpu().numpy().astype(float)
                q = np.exp(lq)
                q /= q.sum(1, keepdims=True)
                caja = np.asarray([rng.choice(NB, p=q[b]) for b in range(B)])
                dt = sortear_dt(caja, rng)
                # 2) el paso, sabiendo el tiempo
                sal = self.red.paso(o, torch.from_numpy(dt[:, None].astype(np.float32)).to(self.dev))
                pi, mx, my, lsx, lsy, rho, fin = (v[:, 0].cpu().numpy().astype(float) for v in m1.partir(sal))
                lp = pi / temperatura
                p = np.exp(lp - lp.max(1, keepdims=True))
                p /= p.sum(1, keepdims=True)
                c = np.asarray([rng.choice(m1.K_MEZCLA, p=p[b]) for b in range(B)])
                sx = np.exp(lsx[r, c]) * np.sqrt(temperatura)
                sy = np.exp(lsy[r, c]) * np.sqrt(temperatura)
                ro = rho[r, c]
                z1, z2 = rng.standard_normal(B), rng.standard_normal(B)
                dx = mx[r, c] + sx * z1
                dy = my[r, c] + sy * (ro * z1 + np.sqrt(1 - ro ** 2) * z2)
                d = np.stack([dx, dy], 1) / m1.ESC
                p_fin = 1 / (1 + np.exp(-fin))
                pos = pos + d
                t = t + dt
                j = m1.avanzar(Gp, mlen, pos, j)
                for b in np.where(vivo)[0]:
                    salida[b].append(np.array([pos[b, 0], pos[b, 1], t[b]]))
                resto = (mlen - 1 - j) * m1.PASO_G
                en_final += (j >= mlen - 1)
                levanta = (rng.random(B) < p_fin) & (resto < 0.1 * largo + 0.02)   # igual que la v1
                levanta |= en_final > 15
                levanta |= (k + 2) >= tope                                         # freno de seguridad (v2)
                vivo &= ~levanta
                prev_d, prev_dt, primero = d, dt, np.zeros(B)
                if not vivo.any():
                    break
        return [np.asarray(s) for s in salida]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["entrenar"])
    ap.add_argument("--minutos", type=float, default=15)
    ap.add_argument("--continuar", action="store_true")
    a = ap.parse_args()
    entrenar(a.minutos, a.continuar)
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
