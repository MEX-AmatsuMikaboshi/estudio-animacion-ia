"""T12, intento 4. La mano v8 c3 tal cual, con correcciones SOLO en los pasos que lo necesitan.

En sencillo:
  - Cada paso lo propone la red v8 c3 con los mismos sorteos que la v8 (tiempo, avance y fin).
  - La posición propuesta se deja INTACTA, salvo que se fuera a más de 4,5 % del lado de la parte de la
    guía permitida (esa es la única corrección de posición; se recorta a ese margen).
  - El avance por la guía (qué punto "persigue" la mano) usa la misma búsqueda de la v8, pero no puede
    saltarse una esquina (límite de `trazo_mano_v9.limite_de_avance`). Esto cambia lo que la red mira,
    no dónde dibuja.
  - Si la red pide levantar el lápiz y aún falta guía, se le niega (sigue dibujando).
  - Si la mano lleva 7 pasos sin avanzar y aún falta guía, el punto que persigue avanza uno, pero la
    posición NO se mueve (la v9/v10 la ponían encima de la guía: eso era un salto de máquina).
  - Diferencias con la v9: no hay proyección continua del avance, no hay "imán" a la guía en el atasco,
    y la regla de levantar es la de la v8 más la condición de haber llegado.
Todos los umbrales son [DECISIÓN DE DISEÑO] (los mismos de la v9 para comparar).
Solo CPU. Uso: from trazo_mano_v12 import ManoV12; mano = ManoV12(); trazos = mano.dibujar(guias, semilla=0)
mano.conteo_ultimo_lote dice cuántos pasos se corrigieron y por qué.
"""
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trazo_mano as m1
import trazo_mano_v4 as m4
import trazo_mano_v8 as m8
from trazo_mano_v9 import limite_de_avance

MARGEN = .045      # fracción del lado: más lejos que esto de la guía permitida, se recorta
ATASCO = 7         # pasos sin avanzar antes de mover el punto perseguido


class ManoV12(m8.ManoV8):
    def __init__(self, dev=None, ruta=None, margen=MARGEN, negar_levantar=True):
        if dev is not None and torch.device(dev).type != "cpu":
            raise ValueError("La mano v12 se evalúa en CPU.")
        if ruta is None:
            ruta = Path(m8.DIR8) / "mano_v8_c3.pt"
        super().__init__(dev=torch.device("cpu"), ruta=ruta)
        self.margen = margen
        self.negar_levantar = negar_levantar   # False = diagnóstico: levanta como la v8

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
        B = len(curvas)
        r = np.arange(B)
        mlen = np.asarray([len(g) for g in curvas])
        G = m1.rellenar([g.astype(np.float32) for g in curvas]).astype(float)   # igual que la v4/v8
        largo = (mlen - 1) * m1.PASO_G
        lado = np.array([max(.05, np.ptp(g, axis=0).max()) for g in curvas])
        limites = np.zeros(G.shape[:2], dtype=int)
        for i, g in enumerate(curvas):
            limites[i, :len(g)] = limite_de_avance(g, lado[i])
        tope = np.asarray([3 * len(self.plantilla(L, rng)) + 20 for L in largo])
        # tope duro de pasos (memoria): el de la v8, con techo de 10000
        max_pasos = min(10000, int(max(40, np.max(largo) / 0.004 * max_factor, tope.max())))
        pos = G[:, 0].copy()
        j = np.zeros(B, np.int64)
        prev_d = np.zeros((B, 2))
        prev_dt = np.zeros(B)
        t = np.zeros(B)
        primero = np.ones(B)
        vivo = np.ones(B, bool)
        salida = [[np.array([pos[b, 0], pos[b, 1], 0.0])] for b in range(B)]
        h = None
        en_final = np.zeros(B, int)
        quieto = np.zeros(B, int)
        conteo = dict(pasos=0, posicion_recortada=0, avance_frenado_en_esquina=0,
                      levantar_negado=0, atascos=0, levantar_por_tope_duro=0)
        with torch.no_grad():
            for k in range(max_pasos):
                x = m1.rasgos(G, mlen, pos, j, prev_d, prev_dt, np.zeros(B), t, primero)
                o, h = self.red(torch.from_numpy(x[:, None, :]), h)
                # 1) el tiempo (mismos sorteos que la v4/v8)
                lq = torch.log_softmax(self.red.sal_dt(o)[:, 0] / temp_dt, -1).numpy().astype(float)
                q = np.exp(lq)
                q /= q.sum(1, keepdims=True)
                caja = np.asarray([rng.choice(m4.NB, p=q[b]) for b in range(B)])
                dt = m4.sortear_dt(caja, rng)
                # 2) el paso
                sal = self.red.paso(o, torch.from_numpy(dt[:, None].astype(np.float32)))
                pi, mx, my, lsx, lsy, rho, fin = (v[:, 0].numpy().astype(float) for v in m1.partir(sal))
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
                propuesta = pos + d
                pide_parar = rng.random(B) < p_fin

                # 3) avance como la v8, sin pasar la esquina
                tope_j = np.minimum(limites[r, j], mlen - 1)
                cand = np.minimum(j[:, None] + np.arange(m1.VENTANA + 1)[None, :], tope_j[:, None])
                gc = G[r[:, None], cand]
                dpt = np.linalg.norm(gc - propuesta[:, None], axis=2)
                nuevo = cand[r, dpt.argmin(1)]
                libre = m1.avanzar(G, mlen, propuesta, j)
                conteo["avance_frenado_en_esquina"] += int((vivo & (libre > nuevo)).sum())

                # 4) solo si la propuesta se aleja de la guía permitida, se recorta
                ini = np.maximum(j - 1, 0)
                segs = np.minimum(ini[:, None] + np.arange(m1.VENTANA + 2)[None, :], np.maximum(tope_j - 1, 0)[:, None])
                base = G[r[:, None], segs]
                vec = G[r[:, None], segs + 1] - base
                u = np.clip(((propuesta[:, None] - base) * vec).sum(2) / np.maximum((vec ** 2).sum(2), 1e-14), 0, 1)
                centros = base + u[..., None] * vec
                dist = np.linalg.norm(propuesta[:, None] - centros, axis=2)
                cerc = dist.argmin(1)
                centro = centros[r, cerc]
                dmin = dist[r, cerc]
                lejos = dmin > self.margen * lado
                factor = np.where(lejos, self.margen * lado / np.maximum(dmin, 1e-12), 1.0)
                nueva = centro + (propuesta - centro) * factor[:, None]
                conteo["posicion_recortada"] += int((vivo & lejos).sum())

                # 5) atasco: avanza el punto perseguido, no la posición
                quieto = np.where(nuevo == j, quieto + 1, 0)
                atasco = (quieto >= ATASCO) & (nuevo < mlen - 1)
                nuevo = np.where(atasco, nuevo + 1, nuevo)
                quieto = np.where(atasco, 0, quieto)
                conteo["atascos"] += int((vivo & atasco).sum())

                conteo["pasos"] += int(vivo.sum())
                prev_d = nueva - pos
                pos = nueva
                t = t + dt
                j = nuevo
                for b in np.flatnonzero(vivo):
                    salida[b].append(np.array([pos[b, 0], pos[b, 1], t[b]]))
                resto = (mlen - 1 - j) * m1.PASO_G
                en_final += (j >= mlen - 1)
                llego = (resto < .065 * lado) & (np.linalg.norm(pos - G[r, mlen - 1], axis=1) < .075 * lado)
                quiere = (pide_parar & (resto < 0.1 * largo + 0.02)) | (en_final > 15) | ((k + 2) >= tope)
                conteo["levantar_negado"] += int((vivo & quiere & ~llego).sum())
                levanta = quiere & llego if self.negar_levantar else quiere
                if k + 1 >= max_pasos:
                    conteo["levantar_por_tope_duro"] += int(vivo.sum())
                vivo &= ~levanta
                prev_dt, primero = dt, np.zeros(B)
                if not vivo.any():
                    break
        self.conteo_ultimo_lote = conteo
        return [np.asarray(s) for s in salida]
