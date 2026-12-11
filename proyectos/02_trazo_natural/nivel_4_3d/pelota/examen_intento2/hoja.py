"""Comparación de elipses completas, según criterio.md. La llama correr.py."""
import json

import numpy as np

import pelota_comun as pc


def canonica(trazo):
    xy = trazo[:, :2]
    pasos = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    s = np.r_[0, np.cumsum(pasos)]
    if len(xy) < 6 or s[-1] <= 0:
        return None
    # Eje principal sobre puntos equidistantes, para que una pausa no incline la elipse.
    distancias = np.linspace(0, s[-1], 128)
    muestra = np.column_stack([np.interp(distancias, s, x) for x in xy.T])
    _, ejes = np.linalg.eigh(np.cov(muestra.T))
    eje = ejes[:, -1]
    rotacion = np.array([eje, [-eje[1], eje[0]]])
    puntos = xy @ rotacion.T
    puntos -= (puntos.min(0) + puntos.max(0)) / 2
    ancho, alto = np.ptp(puntos, axis=0)
    if ancho <= 0 or alto <= 0:
        return None
    fase = np.unwrap(np.arctan2(puntos[:, 1] / alto, puntos[:, 0] / ancho))
    vueltas = abs(fase[-1] - fase[0]) / (2 * np.pi)
    if vueltas < .8:
        return None
    lado = pc.cm.CELDA
    puntos = puntos * (.76 * lado / max(ancho, alto)) + lado / 2
    dibujo = [dict(xy_t=np.column_stack([puntos, trazo[:, 2] - trazo[0, 2]]),
                   tipo="construccion", presion=pc.e3.HABITOS["presion_construccion"], pausa_ms=0.)]
    return dibujo, np.array([alto / ancho, vueltas])


def crear(hechos, control, pintor, salida, semilla, filtro=None, omitir_humanos=(), omitir_pelotas=()):
    rng = np.random.default_rng(semilla)
    humanos = []
    for i, b in enumerate(control):
        for j, (trazo, et) in enumerate(zip(b["trazos"], b["etiquetas"])):
            if et not in pc.cm.GRUPO_CONSTR:
                continue
            if (b["persona"], b["objeto"], b["vista"], j) in omitir_humanos:
                continue
            candidato = canonica(trazo)
            if candidato and (filtro is None or filtro(candidato[0])):
                dibujo, rasgos = candidato
                humanos.append((i, j, dibujo, rasgos))
    usados, piezas = set(), []
    for idx in rng.permutation(len(hechos)):
        if idx in omitir_pelotas:
            continue
        sub = ("ecuador", "meridiano")[(len(piezas) // 2) % 2]
        trazo = next(d["xy_t"] for d in hechos[idx]["dibujo"] if d["sub"] == sub)
        candidato = canonica(trazo)
        if candidato is None or (filtro and not filtro(candidato[0])):
            continue
        dibujo, rasgos = candidato
        disponibles = [h for h in humanos if h[0] not in usados]
        if not disponibles:
            break
        i, j, humano, rasgos_h = min(disponibles, key=lambda h: np.linalg.norm(h[3] - rasgos))
        usados.add(i)
        piezas.extend([(dibujo, dict(quien="mano", pelota=int(idx), sub=sub, medidas=rasgos.tolist())),
                       (humano, dict(quien="disenador", persona=control[i]["persona"], objeto=control[i]["objeto"],
                                     vista=control[i]["vista"], trazo=j, medidas=rasgos_h.tolist()))])
        if len(piezas) == 24:
            break
    if not piezas:
        raise ValueError("No se encontró ningún par de elipses completas")
    piezas = [piezas[i] for i in rng.permutation(len(piezas))]
    dibujos = [(d, None) for d, _ in piezas]
    clave = [dict(numero=i, **info) for i, (_, info) in enumerate(piezas, 1)]
    pintor(dibujos, [str(f["numero"]) for f in clave], "hoja_a_ciegas.png")
    pintor(dibujos, [f"{f['numero']} {f['quien']}" for f in clave], "hoja_rotulada.png")
    (salida / "clave.json").write_text(json.dumps(clave, indent=1, ensure_ascii=False), encoding="utf-8")
    return len(piezas)
