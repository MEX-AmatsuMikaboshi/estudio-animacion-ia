"""T12. Misma red v8 c3 con control local de deriva durante el muestreo.

El tiempo y el desplazamiento se sortean con la red original. Cada paso
aceptado alimenta el estado siguiente. No se vuelve a dibujar ningún trazo.
Solo CPU. Parámetros del seguimiento: decisiones de diseño de T12.
"""
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trazo_mano as m1
import trazo_mano_v4 as m4
import trazo_mano_v8 as m8


def limite_de_avance(g, lado):
    """No saltar por el interior de una esquina para ganar varios puntos."""
    ultimo = len(g) - 1
    desde = np.arange(len(g))
    limite = np.minimum(desde + m1.VENTANA, ultimo)
    for salto in range(2, min(m1.VENTANA, ultimo) + 1):
        cuerda = g[np.minimum(desde + salto, ultimo)] - g
        norma2 = np.maximum((cuerda ** 2).sum(1), 1e-12)
        for intermedio in range(1, salto):
            rel = g[np.minimum(desde + intermedio, ultimo)] - g
            u = np.clip((rel * cuerda).sum(1) / norma2, 0, 1)
            distancia = np.linalg.norm(rel - u[:, None] * cuerda, axis=1)
            limite = np.where(distancia > .035 * lado, np.minimum(limite, desde + salto - 1), limite)
    return limite


class ManoV9(m8.ManoV8):
    def __init__(self, dev=None, ruta=None):
        if dev is not None and torch.device(dev).type != "cpu":
            raise ValueError("La mano v9 se evalúa en CPU.")
        if ruta is None:
            ruta = Path(m8.DIR8) / "mano_v8_c3.pt"
        super().__init__(dev=torch.device("cpu"), ruta=ruta)

    def dibujar(self, guias, semilla=0, temperatura=1.0, max_factor=4.0, temp_dt=1.0):
        if not guias:
            return []
        if len(guias) > 512 or any(len(g) > 20000 for g in guias):
            raise ValueError("Dividir el lote para respetar el límite de memoria.")
        rng = np.random.default_rng(semilla)
        curvas = []
        for g in guias:
            g = np.asarray(g, dtype=float)
            if len(g) == 0 or not np.isfinite(g).all() or np.linalg.norm(np.diff(g, axis=0), axis=1).sum() > 25:
                raise ValueError("La guía debe ser finita y estar en unidades normalizadas.")
            curvas.append(m1.remuestrear(g))
        G = m1.rellenar(curvas).astype(float)
        B = len(G)
        r = np.arange(B)
        mlen = np.array([len(g) for g in curvas])
        largo = (mlen - 1) * m1.PASO_G
        lado = np.array([max(.05, np.ptp(g, axis=0).max()) for g in curvas])
        limites = np.zeros(G.shape[:2], dtype=int)
        for i, g in enumerate(curvas):
            limites[i, :len(g)] = limite_de_avance(g, lado[i])
        tope = np.array([3 * len(self.plantilla(L, rng)) + 20 for L in largo])
        max_pasos = min(10000, int(max(tope.max(), max_factor * largo.max() / .004, 40)))
        pos = G[:, 0].copy()
        j = np.zeros(B, int)
        prev_d = np.zeros_like(pos)
        prev_dt = np.zeros(B)
        t = np.zeros(B)
        primero = np.ones(B)
        vivo = np.ones(B, bool)
        salida = [[np.r_[p, 0.]] for p in pos]
        h = None
        quieto = np.zeros(B, int)
        en_final = np.zeros(B, int)
        with torch.no_grad():
            for k in range(max_pasos):
                x = m1.rasgos(G, mlen, pos, j, prev_d, prev_dt, np.zeros(B), t, primero)
                o, h = self.red(torch.from_numpy(x[:, None, :]), h)
                # Misma secuencia de sorteos que ManoV4 (heredada por la v8).
                lq = torch.log_softmax(self.red.sal_dt(o)[:, 0] / temp_dt, -1).numpy().astype(float)
                q = np.exp(lq)
                q /= q.sum(1, keepdims=True)
                caja = np.asarray([rng.choice(m4.NB, p=fila) for fila in q])
                dt = m4.sortear_dt(caja, rng)
                sal = self.red.paso(o, torch.from_numpy(dt[:, None].astype(np.float32)))
                pi, mx, my, lsx, lsy, rho, fin = (v[:, 0].numpy().astype(float) for v in m1.partir(sal))
                lp = pi / temperatura
                p = np.exp(lp - lp.max(1, keepdims=True))
                p /= p.sum(1, keepdims=True)
                c = np.asarray([rng.choice(m1.K_MEZCLA, p=fila) for fila in p])
                z1, z2 = rng.standard_normal(B), rng.standard_normal(B)
                ro = rho[r, c]
                dx = mx[r, c] + np.exp(lsx[r, c]) * np.sqrt(temperatura) * z1
                dy = my[r, c] + np.exp(lsy[r, c]) * np.sqrt(temperatura) * (ro*z1 + np.sqrt(1-ro**2)*z2)
                propuesta = pos + np.stack([dx, dy], 1) / m1.ESC

                # Proyectar sobre segmentos próximos, conservando el desplazamiento humano
                # dentro del margen. La proyección continua importa en los detalles diminutos.
                ind = np.minimum(np.maximum(j[:, None] - 1 + np.arange(m1.VENTANA + 1), 0),
                                 np.maximum(limites[r, j] - 1, 0)[:, None])
                base = G[r[:, None], ind]
                vec = G[r[:, None], ind + 1] - base
                u = np.clip(((propuesta[:, None] - base) * vec).sum(2) /
                            np.maximum((vec ** 2).sum(2), 1e-14), 0, 1)
                centros = base + u[..., None] * vec
                dist = np.linalg.norm(propuesta[:, None] - centros, axis=2)
                mejor = dist.argmin(1)
                centro = centros[r, mejor]
                nuevo = np.maximum(j, ind[r, mejor] + (u[r, mejor] >= .5))
                atascado = (quieto >= 7) & (j < mlen-1) & (nuevo == j)
                nuevo = np.where(atascado, j+1, nuevo)
                centro = np.where(atascado[:, None], G[r, nuevo], centro)
                residuo = propuesta - centro
                norma = np.maximum(np.linalg.norm(residuo, axis=1), 1e-10)
                margen = np.where(atascado, .002, .045 * lado)
                nueva_pos = centro + residuo * np.minimum(1, margen / norma)[:, None]
                quieto = np.where(nuevo == j, quieto+1, 0)
                j = nuevo
                prev_d = nueva_pos - pos
                pos = nueva_pos
                t += dt
                for b in np.flatnonzero(vivo):
                    salida[b].append(np.r_[pos[b], t[b]])
                en_final += (j >= mlen-1)
                cerca = ((mlen-1-j)*m1.PASO_G < .065*lado) & (np.linalg.norm(pos-G[r, mlen-1], axis=1) < .075*lado)
                pide_parar = rng.random(B) < 1/(1+np.exp(-fin))
                levanta = cerca & (pide_parar | (en_final > 15) | (k+2 >= tope))
                vivo &= ~levanta
                if not vivo.any():
                    break
                prev_dt, primero = dt, np.zeros(B)
        return [np.asarray(s) for s in salida]

