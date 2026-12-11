"""trazo_mano_v2.py — LA MANO v2 (T06, intento 2): la misma red de la mano v1, con otro RITMO de puntos.

Qué cambia, en sencillo:
  - La v1 copiaba los tiempos entre puntos de un trozo cualquiera de trazos humanos pegados uno tras otro.
    Así el PRIMER y el ÚLTIMO intervalo eran como los de en medio (~14 ms). En las personas, el primero dura
    ~54 ms y el último ~32 ms (mediana) [MEDIDO en nivel_1_mano/examen/medicion.json]: la pantalla tarda en
    registrar el segundo punto y la persona se queda quieta un momento antes de levantar el dedo.
    El juez del intento 1 se fijaba en eso (ver nivel_1_mano/examen/diagnostico.json).
  - La v2 escoge, para cada guía, una "plantilla de ritmo": la lista completa de intervalos de UN trazo humano
    de ENTRENAMIENTO (nunca del examen) cuya guía mide parecido (de los 40 más parecidos en largo, uno al azar).
    Usa su primer intervalo, los de en medio en orden y, al levantar la pluma, su último intervalo.
    [DECISIÓN DE DISEÑO]
  - Freno de seguridad: si el trazo ya lleva 3 veces los puntos de su plantilla (+20), la pluma se levanta.
    En el intento 1 un garabato se desbocó hasta 19 347 puntos. [DECISIÓN DE DISEÑO]
  - La red (pesos) es la misma: nivel_1_mano/mano.pt. No se reentrena.

Uso como biblioteca (desde herramientas/):
    import trazo_mano_v2 as m2
    mano = m2.ManoV2()
    trazos = mano.dibujar([guia1, guia2], semilla=0)        # guías (n, 2); salida (m, 3) = x, y, t(ms)

Datos: Google Creative Lab, The Quick, Draw! Dataset (raw), CC BY 4.0,
https://github.com/googlecreativelab/quickdraw-dataset
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trazo_mano as m1  # noqa: E402

N_VECINOS = 40


class ManoV2(m1.Mano):
    def __init__(self, dev=None, ruta=m1.PT):
        super().__init__(dev, ruta)
        z = np.load(m1.DATOS)
        ent = np.flatnonzero(z["parte"] == "entreno")
        T, it = z["trazos"], z["inicio_trazo"]
        ig = z["inicio_guia"]
        self.plantillas = [np.clip(np.diff(T[it[i]:it[i + 1], 2].astype(float)), 1.0, 1000.0) for i in ent]
        self.largo_guia = np.asarray([(ig[i + 1] - ig[i] - 1) * m1.PASO_G for i in ent])
        self._orden = np.argsort(self.largo_guia)
        self._largos_ordenados = self.largo_guia[self._orden]

    def plantilla(self, largo, rng):
        """Intervalos de un trazo humano de entrenamiento con guía de largo parecido."""
        k = int(np.searchsorted(self._largos_ordenados, largo))
        lo = max(0, min(k - N_VECINOS // 2, len(self._orden) - N_VECINOS))
        return self.plantillas[self._orden[lo + int(rng.integers(N_VECINOS))]]

    def dibujar(self, guias, semilla=0, temperatura=1.0, max_factor=4.0):
        torch = self.torch
        rng = np.random.default_rng(semilla)
        G = [m1.remuestrear(g) for g in guias]
        B = len(G)
        mlen = np.asarray([len(g) for g in G])
        Gp = m1.rellenar([g.astype(np.float32) for g in G]).astype(float)
        largo = (mlen - 1) * m1.PASO_G
        planes = [self.plantilla(L, rng) for L in largo]
        tope = np.asarray([3 * len(p) + 20 for p in planes])
        max_pasos = int(max(40, np.max(largo) / 0.004 * max_factor, tope.max()))
        dts = np.zeros((B, max_pasos))
        ultimo_dt = np.zeros(B)
        for b, p in enumerate(planes):
            ultimo_dt[b] = p[-1]
            medio = p[1:-1] if len(p) > 2 else p
            dts[b, 0] = p[0]
            resto = max_pasos - 1
            dts[b, 1:] = np.tile(medio, resto // len(medio) + 1)[:resto]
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
        with torch.no_grad():
            for k in range(max_pasos):
                x = m1.rasgos(Gp, mlen, pos, j, prev_d, prev_dt, dts[:, k], t, primero)
                o, h = self.red(torch.from_numpy(x[:, None, :]).to(self.dev), h)
                pi, mx, my, lsx, lsy, rho, fin = (v[:, 0].cpu().numpy().astype(float) for v in m1.partir(o))
                lp = pi / temperatura
                p = np.exp(lp - lp.max(1, keepdims=True))
                p /= p.sum(1, keepdims=True)
                c = np.asarray([rng.choice(m1.K_MEZCLA, p=p[b]) for b in range(B)])
                r = np.arange(B)
                sx = np.exp(lsx[r, c]) * np.sqrt(temperatura)
                sy = np.exp(lsy[r, c]) * np.sqrt(temperatura)
                ro = rho[r, c]
                z1, z2 = rng.standard_normal(B), rng.standard_normal(B)
                dx = mx[r, c] + sx * z1
                dy = my[r, c] + sy * (ro * z1 + np.sqrt(1 - ro ** 2) * z2)
                d = np.stack([dx, dy], 1) / m1.ESC
                p_fin = 1 / (1 + np.exp(-fin))
                pos = pos + d
                t = t + dts[:, k]
                j = m1.avanzar(Gp, mlen, pos, j)
                for b in np.where(vivo)[0]:
                    salida[b].append(np.array([pos[b, 0], pos[b, 1], t[b]]))
                resto = (mlen - 1 - j) * m1.PASO_G
                en_final += (j >= mlen - 1)
                levanta = (rng.random(B) < p_fin) & (resto < 0.1 * largo + 0.02)   # igual que la v1
                levanta |= en_final > 15
                levanta |= (k + 2) >= tope                                         # freno de seguridad (v2)
                for b in np.where(vivo & levanta)[0]:
                    # ritmo de salida de la plantilla humana: el último intervalo [DECISIÓN DE DISEÑO]
                    if len(salida[b]) >= 3:
                        salida[b][-1][2] = salida[b][-2][2] + ultimo_dt[b]
                vivo &= ~levanta
                prev_d, prev_dt, primero = d, dts[:, k], np.zeros(B)
                if not vivo.any():
                    break
        return [np.asarray(s) for s in salida]
