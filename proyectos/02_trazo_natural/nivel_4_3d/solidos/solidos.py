"""T17. Escenas, dibujo y mediciones de los tres sólidos, según criterio.md."""
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "pelota"))
sys.path.insert(0, str(AQUI.parent / "pelota" / "examen_intento2"))
from arcos import partir, unir
from pelota_comun import cm, e3, nuevo_dibujante, preparar
from trazo_director import cuanto_adentro

TIPOS = ("cilindro", "cono", "piramide")
ALTURAS = {"arriba": (24, 37), "media": (13, 18), "abajo": (-34, -23)}
SEM_EXAMEN, MANO_EXAMEN = 1717, 17000
SEM_JUEZ, MANO_JUEZ = 2717, 27000
COLOR = {"contorno": (25, 27, 32), "construccion": (159, 167, 182), "oculta": (189, 195, 206)}
PRESION_OCULTA = 0.65 * e3.HABITOS["presion_construccion"]


def escenas(semilla, por_altura):
    rng = np.random.default_rng(semilla)
    for tipo in TIPOS:
        for altura, rango in ALTURAS.items():
            for i in range(por_altura):
                d, h = rng.uniform(.8, 1.45), rng.uniform(.85, 1.6)
                fondo = d * rng.uniform(.85, 1.15) if tipo == "piramide" else d
                giro = [rng.uniform(14, 33) * (-1 if i % 2 else 1), *rng.uniform(-3, 3, 2)]
                yield dict(tipo=tipo, altura=altura, elevacion=float(rng.uniform(*rango)),
                           distancia=float(rng.uniform(4.1, 5.4)), tam=[float(d), float(h), float(fondo)],
                           giro=[float(ang) for ang in giro])


def proyectar(esc):
    b = np.radians(esc["elevacion"])
    d = esc["distancia"]
    # La matriz de Camara necesita el ángulo opuesto al de la posición orbital
    # para que la recta cámara-centro coincida con el eje óptico.
    cam = e3.Camara(distancia=d * np.cos(b), altura=d * np.sin(b), inclinacion=-esc["elevacion"])
    fig = e3.Figura(esc["tipo"], tam=tuple(esc["tam"]), giro=tuple(esc["giro"]))
    if not np.allclose(cam.a_camara(fig.c), [0., 0., d]):
        raise ValueError("La cámara debe apuntar al centro del sólido")
    todas = e3.lineas_de(fig, cam, n_curva=512)
    completas = [L for L in todas if L.tipo == "construccion" and L.sub == "elipse"]
    lineas = []
    for L in todas:
        if L.tipo == "construccion" and L.sub == "elipse":
            continue
        if L.sub == "andamio" and L.extra.get("de") == "oculta":
            continue
        L.extra["indice"] = len(lineas)
        if L.sub == "elipse":
            y = float(((L.P3 - fig.c) @ fig.R[:, 1]).mean())
            L.extra["borde"] = "tapa" if y > 0 else "base"
        lineas.append(L)
    for L, nombre in zip(completas, ("base", "tapa")):
        L.extra["borde"] = nombre
    return dict(fig=fig, cam=cam, lineas=lineas, elipses=completas)


class PlaneadorSolidos(e3.Planeador):
    ORDEN = {
        "cilindro": [("construccion", "eje"), ("oculta", "elipse"),
                     ("contorno", "silueta"), ("contorno", "elipse")],
        "cono": [("construccion", "eje"), ("oculta", "elipse"),
                 ("contorno", "silueta"), ("contorno", "elipse")],
        "piramide": [("construccion", "andamio"), ("construccion", "diagonal"), ("construccion", "eje"),
                     ("oculta", "arista"), ("contorno", "arista")],
    }

    def _piezas_a_trazos(self, forma, L, v, pluma, lado, lienzo, tipo):
        if tipo == "oculta":
            P = L.P
            if pluma is not None and np.linalg.norm(P[-1] - pluma) < np.linalg.norm(P[0] - pluma):
                P = P[::-1]
            vel = e3.HABITOS["vel_construccion_lienzo_s"] * lienzo
            trazos = [e3.Trazo(P, tipo, L.sub, PRESION_OCULTA * self.rng.uniform(.9, 1.1), vel)]
        else:
            trazos = super()._piezas_a_trazos(forma, L, v, pluma, lado, lienzo, tipo)
        if tipo == "contorno" and len(L.P) == 2:
            # Los laterales y aristas terminan junto a otros bordes. Acota el sobrepaso
            # del planeador en el sentido longitudinal. El desplazamiento lateral y
            # el pulso que dibuja la red conservan su variación.
            inicio, fin = L.P
            d = fin - inicio
            proyecciones = [(t.guia - inicio) @ d / (d @ d) for t in trazos]
            lo = min(u.min() for u in proyecciones)
            hi = max(u.max() for u in proyecciones)
            if hi > lo:
                corto, largo = np.clip(lo, -.025, .005), np.clip(hi, .995, 1.025)
                for t, u in zip(trazos, proyecciones):
                    v = corto + (u - lo) * (largo - corto) / (hi - lo)
                    t.guia = t.guia + (v - u)[:, None] * d
        for t in trazos:
            t.linea = L.extra["indice"]
        return trazos


def dibujar(r, semilla_plan, mano, duraciones, marco=None):
    lineas = r["lineas"]
    if marco is None:
        escala, desp = e3.ajustar(lineas, cm.CELDA)
    else:
        escala, desp = marco
        for L in lineas:
            L.P = L.P * escala + desp
    for L in r["elipses"]:
        L.P = L.P * escala + desp
    contorno = np.concatenate([L.P for L in lineas if L.tipo != "construccion"])
    lado = float(np.ptp(contorno, axis=0).max())
    plan = PlaneadorSolidos(semilla_plan).planear(lineas, r["fig"].tipo)
    dibujo = mano.dibujar(plan, lado)

    # Cuando una guía larga acabó en el respaldo, se ofrece en tramos a la misma red.
    grupos, piezas = [], []
    for t, d in zip(plan, dibujo):
        if d["por_la_mano"] or e3._largo(t.guia) <= .5 * lado:
            continue
        trozos = partir(t, lado)
        grupos.append((d, len(piezas), len(piezas) + len(trozos)))
        piezas.extend(trozos)
    if piezas:
        semilla = mano.semilla
        mano.semilla += 217
        recuperados = mano.dibujar(piezas, lado)
        mano.semilla = semilla
        for d, ini, fin in grupos:
            if all(p["por_la_mano"] for p in recuperados[ini:fin]):
                d["xy_t"] = unir(piezas[ini:fin], recuperados[ini:fin])
                d["por_la_mano"] = True

    cm.ajustar_duraciones(dibujo, duraciones, np.random.default_rng(semilla_plan + 77))
    for t, d in zip(plan, dibujo):
        d["linea"] = t.linea
        H = d["xy_t"]
        if not np.isfinite(H).all() or np.any(np.diff(H[:, 2]) < 0):
            raise ValueError(f"Trazo con coordenadas o tiempo inválidos: {t.linea}")
    r.update(escala=escala, desp=desp, lado=lado, dibujo=dibujo)
    return r


def dibujar_lista(lista, semilla, duraciones):
    mano = nuevo_dibujante(semilla)
    for i, esc in enumerate(lista):
        mano.semilla = semilla + 100000 * i
        r = dibujar(proyectar(esc), semilla + i, mano, duraciones)
        r["escena"] = esc
        yield r


def medir_forma(r, puntos):
    distancias = []
    for i, X in puntos.items():
        L = r["lineas"][i]
        if L.tipo == "construccion" and len(L.P) == 2:
            distancias.append(cm._dist_recta(X, L.P))
        else:
            distancias.append(cm._dist_poli(X, cm._denso(L.P)))
    d = np.concatenate(distancias) / r["lado"]
    return dict(media=float(d.mean()), p95=float(np.percentile(d, 95)),
                ausentes=sorted(set(range(len(r["lineas"]))) - puntos.keys()))


def fuga(r, rectas, indices, direccion=None, punto=None):
    if not all(i in rectas for i in indices):
        return None
    c, u = np.array([rectas[i] for i in indices]).transpose(1, 0, 2)
    if punto is None:
        punto = r["cam"].punto_de_fuga(direccion)
    if punto is None:
        orientadas = np.where((u @ u[0])[:, None] < 0, -u, u)
        L = r["lineas"][indices[0]]
        return cm._ang_mod180(orientadas.mean(0), L.P[-1] - L.P[0])
    punto = punto * r["escala"] + r["desp"]
    centro = r["cam"].proyectar(r["fig"].c[None])[0] * r["escala"] + r["desp"]
    normales = np.column_stack([-u[:, 1], u[:, 0]])
    est, _, rango, _ = np.linalg.lstsq(normales, (normales * c).sum(1), rcond=None)
    return cm._ang_mod180(est - centro, punto - centro) if rango == 2 else None


def abertura(X):
    if len(X) < 6 or np.ptp(X, axis=0).min() <= 0:
        return None
    try:
        mayor, menor = cm.ajustar_elipse(X)
    except np.linalg.LinAlgError:
        return None
    if not (np.isfinite(mayor) and np.isfinite(menor) and 0 < menor <= mayor):
        return None
    return float(np.degrees(np.arcsin(menor / mayor)))


def perspectiva(r, puntos):
    lineas, fig = r["lineas"], r["fig"]
    indices = [i for i, L in enumerate(lineas) if L.sub in ("arista", "eje", "silueta") and len(L.P) == 2]
    rectas = {i: cm._ajuste_recta(puntos[i]) for i in indices
              if i in puntos and len(puntos[i]) >= 2 and np.ptp(puntos[i], axis=0).max() > 0}
    angulos = [dict(linea=i, subtipo=lineas[i].sub, grados=cm._ang_mod180(rectas[i][1], np.diff(lineas[i].P, axis=0)[0])
                    if i in rectas else None) for i in indices]

    fugas = {}
    eje = [i for i in indices if lineas[i].sub == "eje"]
    lados = [i for i in indices if lineas[i].sub == "silueta" or 4 in lineas[i].extra.get("vertices", ())]
    if fig.tipo == "piramide":
        for k, nombre in ((0, "base_ancho"), (2, "base_fondo")):
            direccion = fig.R[:, k]
            par = [i for i in indices if lineas[i].sub == "arista" and i not in lados
                   and np.linalg.norm(np.cross(direccion, lineas[i].direccion3d)) < 1e-8]
            fugas[nombre] = fuga(r, rectas, par, direccion=direccion) if len(par) == 2 else None
    if fig.tipo == "cilindro":
        fugas["vertical"] = fuga(r, rectas, eje + lados, direccion=fig.R[:, 1]) if len(lados) == 2 else None
    else:
        punta = r["cam"].proyectar(fig.mundo([[0, fig.tam[1] / 2, 0]]))[0]
        n = 2 if fig.tipo == "cono" else 4
        fugas["punta"] = fuga(r, rectas, eje + lados, punto=punta) if len(lados) == n else None

    elipses = {}
    for L in r["elipses"]:
        nombre = L.extra["borde"]
        grupo = [i for i, B in enumerate(lineas) if B.extra.get("borde") == nombre]
        dib = abertura(np.concatenate([puntos[i] for i in grupo])) if grupo and all(i in puntos for i in grupo) else None
        exacta = abertura(L.P)
        elipses[nombre] = dict(exacta=exacta, dibujada=dib,
                               diferencia=abs(exacta - dib) if exacta is not None and dib is not None else None)
    return dict(rectas=angulos, fugas=fugas, elipses=elipses)


def visibilidad(r):
    dibujo, lineas = r["dibujo"], r["lineas"]
    contorno = [i for i, d in enumerate(dibujo) if d["tipo"] == "contorno"]
    ocultos = [i for i, d in enumerate(dibujo) if d["tipo"] == "oculta"]
    desacuerdos, muestras = 0, 0
    for L in lineas:
        if L.tipo == "construccion" or L.sub == "silueta":
            continue
        P = L.P3
        if len(P) == 2:
            P = np.linspace(P[0], P[1], 11)[1:-1]
        else:
            # Cerca de la tangencia, un contacto rasante se puede clasificar de ambas maneras.
            margen = max(1, round(.05 * len(P)))
            P = P[margen:-margen]
        profundidad = cuanto_adentro(P, r["cam"], [r["fig"]], eps=1e-5)
        desacuerdos += int(np.count_nonzero((profundidad > 1e-4) != (L.tipo == "oculta")))
        muestras += len(P)
    return dict(puntos_rayo=muestras, desacuerdos=desacuerdos, trazos_ocultos=len(ocultos),
                antes_del_contorno=not ocultos or max(ocultos) < min(contorno),
                grosor_max_relativo=max((dibujo[i]["presion"] for i in ocultos), default=0) /
                min(dibujo[i]["presion"] for i in contorno))


def medir(r):
    grupos = {}
    for d in r["dibujo"]:
        grupos.setdefault(d["linea"], []).append(d["xy_t"][:, :2])
    puntos = {i: np.concatenate(grupo) for i, grupo in grupos.items()}
    return dict(escena=r["escena"], forma=medir_forma(r, puntos), perspectiva=perspectiva(r, puntos),
                visibilidad=visibilidad(r), trazos=len(r["dibujo"]),
                trazos_red=sum(d["por_la_mano"] for d in r["dibujo"]))
