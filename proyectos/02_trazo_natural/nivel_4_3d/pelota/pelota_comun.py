"""T16 · Piezas de la pelota con su cruz (ecuador y meridiano). Reusa comun.py de T15 (elipse_caja/).

En sencillo:
  - escena_pelota(rng, direccion): sortea una pelota mirando a la izquierda, derecha, arriba, abajo o en diagonal.
  - dibujar_pelota(esc, ...): cerebro de la forma (trazo_espacio3d) -> planeador v2 -> mano. Igual que comun.dibujar.
  - medir_cruz(r): pruebas 2a (ecuador), 2b (meridiano) y 2c (eje) de criterio.md.
  - generar(...): los trazos de la mano para el juez (mismo camino que el examen).
Lo geométrico es [CÁLCULO]; los rangos de sorteo son [DECISIÓN DE DISEÑO] (criterio.md).
"""
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "elipse_caja"))
import comun as cm  # noqa: E402
from comun import e3  # noqa: E402

DIRECCIONES = ["izquierda", "derecha", "arriba", "abajo", "diagonal"]
PT_MANO = AQUI.parent / "elipse_caja" / "mano_v15_c3.pt"


def _sig(rng):
    return float(rng.choice([-1, 1]))


def escena_pelota(rng, direccion):
    """yaw > 0 = mira a la izquierda; pitch > 0 = mira arriba (criterio.md)."""
    if direccion in ("izquierda", "derecha"):
        yaw = (1 if direccion == "izquierda" else -1) * float(rng.uniform(20, 60))
        pitch = _sig(rng) * float(rng.uniform(10, 18))
    elif direccion in ("arriba", "abajo"):
        pitch = (1 if direccion == "arriba" else -1) * float(rng.uniform(20, 45))
        yaw = _sig(rng) * float(rng.uniform(10, 18))
    else:
        yaw = _sig(rng) * float(rng.uniform(25, 50))
        pitch = _sig(rng) * float(rng.uniform(20, 40))
    d = float(rng.uniform(0.7, 1.6))
    c = [float(rng.uniform(-0.4, 0.4)), float(rng.uniform(-0.4, 0.4)), 0.0]
    return dict(tipo="pelota", direccion=direccion, camara=dict(distancia=5.0, altura=0.0), centro=c,
                diametro=d, giro=[yaw, pitch, 0.0])


def escenas_examen(rng, por_direccion=6):
    return [escena_pelota(rng, d) for d in DIRECCIONES for _ in range(por_direccion)]


def lineas_pelota(esc):
    cam = e3.Camara(**esc["camara"])
    d = esc["diametro"]
    fig = e3.Figura("pelota", centro=tuple(esc["centro"]), tam=(d, d, d), giro=tuple(esc["giro"]))
    return e3.lineas_de(fig, cam), cam


def dibujar_pelota(esc, semilla_plan, dibujante, modelo_dur=None):
    lineas, cam = lineas_pelota(esc)
    escala, desp = e3.ajustar(lineas, cm.CELDA)
    todo = np.concatenate([L.P for L in lineas if L.tipo != "construccion"])
    lado = float(max(todo.max(0) - todo.min(0)))
    plan = e3.Planeador(semilla=semilla_plan).planear(lineas, "pelota")
    dib = dibujante.dibujar(plan, lado)
    if modelo_dur is not None:
        cm.ajustar_duraciones(dib, modelo_dur, np.random.default_rng(semilla_plan + 77))
    return dict(lineas=lineas, cam=cam, escala=escala, desp=desp, lado=lado, plan=plan, dibujo=dib)


def _abertura(X):
    A, B = cm.ajustar_elipse(X)
    return float(np.degrees(np.arcsin(min(1.0, B / A))))


def medir_cruz(r):
    out = {}
    for sub in ("ecuador", "meridiano"):
        Xs = [d["xy_t"][:, :2] for d in r["dibujo"] if d["sub"] == sub]
        exacta = [L for L in r["lineas"] if L.sub == sub][0].P
        a0 = _abertura(exacta)
        a = _abertura(np.vstack(Xs)) if Xs else float("nan")
        out[sub] = dict(abertura_dibujada=a, abertura_exacta=a0, diferencia=abs(a - a0), trazos=len(Xs))
    Xs = [d["xy_t"][:, :2] for d in r["dibujo"] if d["sub"] == "eje"]
    L = [L for L in r["lineas"] if L.sub == "eje"][0]
    if Xs:
        _, u = cm._ajuste_recta(np.vstack(Xs))
        ang = cm._ang_mod180(u, L.P[1] - L.P[0])
    else:
        ang = float("nan")
    out["eje"] = dict(angulo=ang, trazos=len(Xs))
    return out


def preparar(ref_b):
    """Pausas y duraciones de diseñador + planeador v2 con repasos medidos (igual que el examen 4 de T15)."""
    ref = cm.RefOS([b["trazos"] for b in ref_b])
    pausas = cm.usar_pausas_disenadores(ref)
    cm.usar_planeador_v2()
    cm.V2["prob_repaso"] = 0.85          # [MEDIDO] elipse_caja/medir_repasos.json
    return ref, pausas, cm.modelo_duracion(ref_b)


def nuevo_dibujante(sem_mano):
    from trazo_mano_v14 import ManoV14
    dib = e3.Dibujante(semilla=sem_mano)
    dib.mano = ManoV14(ruta=PT_MANO)
    return dib


def dibujar_lista(escenas, sem_mano, modelo_dur, dib=None):
    dib = dib or nuevo_dibujante(sem_mano)
    hechos = []
    for i, esc in enumerate(escenas):
        dib.semilla = sem_mano + 10000 * i
        hechos.append(dibujar_pelota(esc, sem_mano + i, dib, modelo_dur))
    return hechos, dib
