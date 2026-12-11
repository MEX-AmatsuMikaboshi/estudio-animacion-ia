"""Examina poses, trayectoria y contactos de T30 antes de trazar."""
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from poses import (AL_BORDE, AQUI, GRAVEDAD, MALLAS, RADIO, SUELTA, TODOS, VERTICES,
                   Movimiento, escena, guardar, leer)

MARGEN = 1e-6


def cajas():
    resultado = {}
    for pieza in escena()["piezas"]:
        x, y, z = pieza["en"]
        w, h, d = pieza["tam"]
        resultado[pieza["nombre"]] = (np.array([x - w / 2, y, z - d / 2]),
                                      np.array([x + w / 2, y + h, z + d / 2]))
    return resultado


def cruces(triangulos, minimo, maximo):
    """SAT triángulo/caja: ejes de la caja, normal y nueve productos de aristas."""
    min_tri, max_tri = triangulos.min(1), triangulos.max(1)
    candidatos = np.all((max_tri >= minimo) & (min_tri <= maximo), axis=1)
    t = triangulos[candidatos] - (minimo + maximo) / 2
    if not len(t):
        return 0, 0
    mitad = (maximo - minimo) / 2
    bordes = np.roll(t, -1, axis=1) - t
    normal = np.cross(bordes[:, 0], bordes[:, 1])[:, None, :]
    ejes = np.concatenate((normal, np.cross(bordes[:, :, None], np.eye(3)).reshape(-1, 9, 3)), axis=1)
    alcance = np.abs(ejes) @ mitad
    proyeccion = np.einsum("tpc,tac->tap", t, ejes)
    separadas = (proyeccion.min(2) > alcance + 1e-14) | (proyeccion.max(2) < -alcance - 1e-14)
    return int(np.count_nonzero(~np.any(separadas, axis=1))), len(t)


def vuelo_independiente(movimiento, filas):
    # Integra fuerza constante y giro uniforme como un único sistema.
    def derivada(_, q):
        return (*q[3:6], 0., -GRAVEDAD, 0., q[7], 0.)

    def superficie(_, q):
        x, y, _ = TODOS.T
        return q[1] + (x * np.sin(q[6]) + y * np.cos(q[6])).min()

    # La matriz del cuerpo se reduce aquí a un giro de signo opuesto en X antes del vuelco.
    salida = movimiento.pose(SUELTA)
    dt = .00001
    antes, previo = movimiento.pose(SUELTA - dt), movimiento.pose(SUELTA - 2 * dt)
    w = (salida.vuelco - antes.vuelco) * (2 / dt) - (salida.vuelco - previo.vuelco) / (2 * dt)
    v = (salida.centro - antes.centro) * (2 / dt) - (salida.centro - previo.centro) / (2 * dt)
    superficie.terminal = True
    superficie.direction = -1
    ref = solve_ivp(derivada, (SUELTA, SUELTA + 1), (*salida.centro, *v, salida.vuelco, w),
                    events=superficie, dense_output=True, max_step=.006, atol=1e-12, rtol=1e-12)
    instante = float(ref.t_events[0][0])
    poses = [f for f in filas if f["fase"] in ("caída", "primer golpe")]
    tiempos = [p["tiempo_pose_s"] for p in poses]
    errores = np.linalg.norm(ref.sol(tiempos)[:3].T - [p["centro"] for p in poses], axis=1)
    tiempos_densos = np.linspace(SUELTA, instante, 300)
    trayectoria = [movimiento.caida(t).centro for t in tiempos_densos]
    error = float(np.linalg.norm(ref.sol(tiempos_densos)[:3].T - trayectoria, axis=1).max())
    golpe = next(p for p in poses if p["fase"] == "primer golpe")
    distancia_video = abs(golpe["tiempo_video_s"] - instante)
    return dict(instante_independiente_s=instante, diferencia_calculo_s=abs(movimiento.golpe - instante),
                cuadro=golpe["cuadro"], diferencia_video_s=distancia_video,
                error_max_diametros=max(error, float(errores.max())) / (2 * RADIO),
                rapidez_al_golpe_u_s=float(-ref.sol(instante)[4]),
                rapidez_de_rebote_u_s=float(movimiento.rebote_v))


def main():
    m = Movimiento()
    filas = leer(AQUI / "poses.json")["poses"]
    tiempos = np.unique(np.r_[np.linspace(0., filas[-1]["tiempo_video_s"], 4001),
                              AL_BORDE, SUELTA, m.golpe, m.lado, m.reposo,
                              [f["tiempo_pose_s"] for f in filas]])
    cajas_escena = cajas()
    conteos = {k: dict(candidatos=0, dentro=0, primer_cruce_s=None) for k in cajas_escena}
    alturas, plano = [], []
    suma_triangulos = sum(len(malla.caras) for malla in MALLAS)
    for t in tiempos:
        pose = m.pose(t)
        partes = [pose.transformar(p) for p in VERTICES]
        puntos = np.vstack(partes)
        alturas.append(float(puntos[:, 1].min()))
        if AL_BORDE <= t <= SUELTA:
            plano.append(float(np.linalg.norm(pose.transformar(m.punto_de_apoyo(t)) - m.borde)))
        fuera = [(k, lo, hi) for k, (lo, hi) in cajas_escena.items()
                 if np.all(puntos.max(0) >= lo + MARGEN) and np.all(puntos.min(0) <= hi - MARGEN)]
        if fuera:
            triangulos = np.vstack([p[ma.caras] for p, ma in zip(partes, MALLAS, strict=True)])
            for k, lo, hi in fuera:
                n, candidatos = cruces(triangulos, lo + MARGEN, hi - MARGEN)
                conteos[k]["candidatos"] += candidatos
                conteos[k]["dentro"] += n
                if n and conteos[k]["primer_cruce_s"] is None:
                    conteos[k]["primer_cruce_s"] = float(t)
    alturas = np.asarray(alturas)
    vuelos = (tiempos > m.golpe) & (tiempos < m.lado)
    continuo = tiempos >= m.lado
    referencia = vuelo_independiente(m, filas)
    matriz = np.array([f["giro"] for f in filas])
    centros = np.array([f["centro"] for f in filas])
    rotacion_error = float(np.max(np.abs(matriz @ matriz.transpose(0, 2, 1) - np.eye(3))))
    anclas = VERTICES[1][[0, (len(VERTICES[1]) - 2) - 24]]
    antes = np.linalg.norm(anclas[1] - anclas[0])
    anclas_mundo = centros[:, None] + anclas @ matriz.transpose(0, 2, 1)
    error_anclas = float(np.max(np.abs(np.linalg.norm(np.diff(anclas_mundo, axis=1), axis=2) - antes)))
    rollo = [f for f in filas if f["fase"] in ("lado", "rueda", "reposo")]
    error_avance = max(abs(f["centro"][2] - rollo[0]["centro"][2] - RADIO * f["rollo_rad"]) for f in rollo)
    h_golpe = float(alturas[np.searchsorted(tiempos, m.golpe)])
    controles = dict(sin_cruces=all(v["dentro"] == 0 for v in conteos.values()),
                     en_borde=max(plano) < MARGEN, no_cruza_piso=float(alturas.min()) >= -MARGEN,
                     primer_contacto=abs(h_golpe) < MARGEN and bool(np.all(alturas[tiempos < m.golpe] > 0.)),
                     un_rebote=bool(np.all(alturas[vuelos] > 0.)) and
                     0 < referencia["rapidez_de_rebote_u_s"] < referencia["rapidez_al_golpe_u_s"],
                     apoyada_de_lado=float(np.max(np.abs(alturas[continuo]))) < MARGEN,
                     vuelo=referencia["diferencia_video_s"] < 2 / 24 and referencia["error_max_diametros"] <= .02,
                     taza_rigida=max(rotacion_error, error_anclas) < MARGEN,
                     rodamiento=error_avance < MARGEN)
    datos = dict(estados={k: "APROBADA" if cumple else "FALLIDA" for k, cumple in controles.items()},
                 poses_examinadas=len(tiempos), paso_max_s=float(np.diff(tiempos).max()),
                 triangulos_por_pose=suma_triangulos, cajas=conteos, margen_u=MARGEN, piso_min_u=float(alturas.min()),
                 error_contacto_borde_u=max(plano), altura_primer_golpe_u=h_golpe,
                 altura_max_rebote_u=float(alturas[vuelos].max()), error_anclas_u=error_anclas,
                 error_ortogonalidad=rotacion_error, error_avance_rueda_u=error_avance, referencia=referencia)
    guardar(AQUI / "contactos.json", datos)
    print(datos)
    if not all(controles.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
