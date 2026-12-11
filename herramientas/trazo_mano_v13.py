"""trazo_mano_v13.py — LA MANO v13 "de diseñador" (T15): la mano v8 c3 que sigue aprendiendo con trazos de OpenSketch.

Por qué, en sencillo:
  - En el desarrollo de T15 (proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/desarrollo.json, [MEDIDO]) la mano v12,
    que aprendió de garabatos de Quick, Draw! (ratón o dedo), sacó 65,2 contra diseñadores; un diseñador del control
    saca 85,9. La diferencia grande: el diseñador arranca lento y TERMINA RÁPIDO (levanta el lápiz en movimiento;
    velocidad final 1,16 de la media contra 0,11 de la mano), su punto más rápido va al 75 % del trazo (mano: 45 %),
    tiene un ganchito al empezar (23° contra 4°) y tiembla unas 3 veces menos.
  - La v13 es la MISMA red (la de la v4 a la v8) y arranca de nivel_3_rasgos/mano_v8_c3.pt (no la toca). Sigue
    aprendiendo SOLO con trazos de diseñadores de las personas de la referencia de T15 (Professional1–3 y student1–5).
    Las personas del control (Professional4–6, student6–9) NUNCA se usan para entrenar. [DECISIÓN DE DISEÑO]
  - Unidades: la mano dibuja en unidades donde 1 = 0,46 × el lado de la figura (la escala del puente que usa
    trazo_espacio3d.Dibujante). Aquí 1 unidad = 0,46 × el lado del boceto completo (solo trazos de construcción,
    ocultas y contorno). [DECISIÓN DE DISEÑO]
  - Sin el ruido de ±0,5 píxel de Quick, Draw!: la tableta de OpenSketch no redondea a píxeles. Los pasos quietos
    van a 0 exacto, como en la v7.
  - Reparto: por boceto, con una regla fija (md5 de persona/objeto/vista): cubetas 0–8 aprender, 9 vigilar.

Comandos (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py herramientas/trazo_mano_v13.py preparar
  python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/gpu_entreno_v13.csv
         -- python -I herramientas/trazo_mano_v13.py entrenar --minutos 4.3 --continuar
Archivos: proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/datos_mano_v13.npz y mano_v13.pt.
Uso: from trazo_mano_v13 import ManoV13; mano = ManoV13(); trazos = mano.dibujar(guias, semilla=0)
     (es la v12 con la red v13: mismas correcciones de seguridad, en CPU).

Datos: Gryaditskaya, Sypesteyn, Hoftijzer, Pont, Durand y Bousseau, "OpenSketch: A Richly-Annotated Dataset of
Product Design Sketches", ACM ToG (SIGGRAPH Asia) 2019, https://repo-sam.inria.fr/d3/OpenSketch/ .
Licencia [SIN VERIFICAR]: solo medir y entrenar dentro del estudio.
"""
import argparse
import hashlib
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import trazo_mano as m1  # noqa: E402
import trazo_mano_v4 as m4  # noqa: E402
import trazo_mano_v7 as m7  # noqa: E402
import trazo_mano_v8 as m8  # noqa: E402
import trazo_medidas as tm  # noqa: E402

DIR13 = os.path.join(m1.RAIZ, "proyectos", "02_trazo_natural", "nivel_4_3d", "elipse_caja")
DATOS13 = os.path.join(DIR13, "datos_mano_v13.npz")
PT13 = os.path.join(DIR13, "mano_v13.pt")
ESCALA_REL = 0.46
MAX_LARGO = 24.0        # el Dibujante no da guías más largas


def cubeta(clave):
    return int(hashlib.md5(clave.encode()).hexdigest(), 16) % 10


def preparar():
    sys.path.insert(0, DIR13)
    import comun as cm
    t0 = time.time()
    bocetos = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    trazos, guias, parte, escalas, etq = [], [], [], [], []
    for b in bocetos:
        nombre = "prueba" if cubeta(f"{b['persona']}/{b['objeto']}/{b['vista']}") == 9 else "entreno"
        for e, a in zip(b["etiquetas"], b["trazos"]):
            a = tm.limpiar(a).astype(float)
            a[:, :2] /= ESCALA_REL
            if len(a) < 4 or len(a) > m1.MAX_PUNTOS:
                continue
            L = tm.largo(a)
            if L < 0.03 or L > MAX_LARGO:
                continue
            a[:, 2] -= a[0, 2]
            trazos.append(a)
            guias.append(m1.guia_de(a))
            parte.append(nombre)
            escalas.append(ESCALA_REL * b["escala_px"])
            etq.append(e)
    S = len(trazos)
    print(f"{len(bocetos)} bocetos, {S} trazos ({parte.count('entreno')} para aprender) ({time.time() - t0:.0f} s)",
          flush=True)
    lon = np.asarray([len(a) for a in trazos])
    mlen = np.asarray([len(g) for g in guias])
    X, Y = [], []
    for b0 in range(0, S, 4000):
        sl = slice(b0, min(b0 + 4000, S))
        Gp = m1.rellenar(guias[sl])
        Pp = m1.rellenar([a[:, :2] for a in trazos[sl]])
        ml = mlen[sl]
        J = np.zeros((len(ml), Pp.shape[1]), np.int64)
        j = np.zeros(len(ml), np.int64)
        for t in range(Pp.shape[1]):
            j = m1.avanzar(Gp, ml, Pp[:, t].astype(float), j)
            J[:, t] = j
        for q, s in enumerate(range(sl.start, sl.stop)):
            a, n = trazos[s], lon[s]
            p = a[:, :2]
            d = np.diff(p, axis=0)
            dt = np.maximum(np.diff(a[:, 2]), 1.0)
            prev_d = np.vstack([[0, 0], d[:-1]])
            prev_dt = np.concatenate([[0.0], dt[:-1]])
            primero = np.zeros(n - 1)
            primero[0] = 1
            Gs = Gp[q:q + 1]
            x = m1.rasgos(np.broadcast_to(Gs, (n - 1,) + Gs.shape[1:]), np.full(n - 1, ml[q]), p[:-1], J[q, :n - 1],
                          prev_d, prev_dt, dt, a[:-1, 2], primero)
            fin = np.zeros(n - 1)
            fin[-1] = 1
            X.append(x.astype(np.float32))
            Y.append(np.column_stack([d * m1.ESC, fin]).astype(np.float32))
        del Gp, Pp, J
        print(f"  rasgos de entrada {sl.stop}/{S} ({time.time() - t0:.0f} s)", flush=True)
    Xp, ini = m1.empacar(X)
    Yp, _ = m1.empacar(Y)
    Tp, ini_t = m1.empacar([a.astype(np.float32) for a in trazos])
    Gq, ini_g = m1.empacar([g.astype(np.float32) for g in guias])
    dts = np.concatenate([np.diff(trazos[s][:, 2]) for s in range(S) if parte[s] == "entreno"])
    np.savez_compressed(DATOS13, X=Xp, Y=Yp, inicio=ini, trazos=Tp, inicio_trazo=ini_t, guias=Gq, inicio_guia=ini_g,
                        parte=np.asarray(parte), categoria=np.asarray(etq, np.int16),
                        escala=np.asarray(escalas, np.float32), dts=dts.astype(np.float32),
                        categorias=np.asarray([f"opensketch_{i}" for i in range(27)]))
    print(f"guardado {os.path.relpath(DATOS13, m1.RAIZ)}: {S} trazos, {len(Xp)} pasos ({time.time() - t0:.0f} s)",
          flush=True)


def entrenar(minutos=4.3, continuar=False):
    import torch
    m1.DATOS = DATOS13
    m4.PT4 = PT13
    m1.cargar_datos = m7.cargar_sin_ruido_en_quietos       # usa m1.DATOS (= DATOS13) por dentro
    # FRENO TAMBIÉN EN LA VIGILANCIA: m4.entrenar llama al freno solo en los lotes de aprender. Con tan pocos datos
    # (una época dura ~1 s), los lotes de vigilar (256, sin freno) dieron picos de 150–216 W en la corrida 1
    # (gpu_entreno_v13.csv). Aquí cada lote de vigilar (los que piden max_pasos = 10**6) pasa antes por el freno.
    from trazo_vigilante import esperar_si_caliente
    lote_original = m1.lote

    def lote_con_freno(xs, ys, idx, rng, max_pasos=250):
        if max_pasos >= 10 ** 6:
            esperar_si_caliente()
        return lote_original(xs, ys, idx, rng, max_pasos)

    m1.lote = lote_con_freno
    if not continuar or not os.path.exists(PT13):
        shutil.copyfile(os.path.join(m8.DIR8, "mano_v8_c3.pt"), PT13)
        ck = torch.load(PT13, map_location="cpu")
        ck["historia"] = [dict(h, de=h.get("de", "v8")) for h in ck["historia"]]
        ck["inicio_v13"] = ck["paso"]
        torch.save(ck, PT13)
        print(f"mano_v13.pt creada desde mano_v8_c3.pt (paso {ck['paso']}); con trazos de diseñadores", flush=True)
    m4.entrenar(minutos, continuar=True)


def _mano_v12():
    from trazo_mano_v12 import ManoV12
    return ManoV12


class ManoV13(_mano_v12()):
    """La v12 (mismas correcciones de seguridad, CPU) con la red v13 y el freno de seguridad de los diseñadores."""

    def __init__(self, ruta=PT13, **kw):
        viejo = m8.DATOS8
        m8.DATOS8 = DATOS13
        try:
            super().__init__(ruta=ruta, **kw)
        finally:
            m8.DATOS8 = viejo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["preparar", "entrenar"])
    ap.add_argument("--minutos", type=float, default=4.3)
    ap.add_argument("--continuar", action="store_true")
    a = ap.parse_args()
    if a.accion == "preparar":
        preparar()
    else:
        entrenar(a.minutos, a.continuar)
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
