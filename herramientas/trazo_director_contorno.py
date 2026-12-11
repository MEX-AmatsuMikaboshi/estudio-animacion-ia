"""Opción de contorno limpio para escenas 3D del director v2."""
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import trazo_director_v2 as td

PERFIL = (Path(__file__).resolve().parents[1] / "proyectos" / "02_trazo_natural" /
          "nivel_4_3d" / "contorno_limpio" / "opensketch_repasos.json")


def _arco(puntos):
    return np.r_[0., np.cumsum(np.linalg.norm(np.diff(puntos, axis=0), axis=1))]


def _en_arco(puntos, s, marcas):
    return np.column_stack([np.interp(marcas, s, eje) for eje in puntos.T])


def _unitarios(vectores):
    return vectores / np.maximum(np.linalg.norm(vectores, axis=-1, keepdims=True), 1e-12)


def _vecino_en_trazo(puntos, original):
    vectores = np.diff(original, axis=0)
    origenes = original[:-1]
    delta = puntos[:, None, :] - origenes
    largo2 = np.einsum("ij,ij->i", vectores, vectores)
    u = np.einsum("nki,ki->nk", delta, vectores) / np.maximum(largo2, 1e-12)
    cercanos = origenes + np.clip(u, 0, 1)[..., None] * vectores
    distancia2 = np.sum((puntos[:, None, :] - cercanos) ** 2, axis=-1)
    i = np.argmin(distancia2, axis=1)
    return cercanos[np.arange(len(puntos)), i], _unitarios(vectores[i])


def _acotar_desvio(puntos, vecinos, limite):
    dif = puntos - vecinos
    distancia = np.linalg.norm(dif, axis=1)
    puntos[:] = vecinos + dif * np.minimum(1., limite / np.maximum(distancia, 1e-12))[:, None]


def _muestras_de_linea(linea):
    s = _arco(linea.P)
    marcas = np.linspace(0, s[-1], int(np.clip(np.ceil(s[-1]) + 1, 2, 2048)))
    xy = _en_arco(linea.P, s, marcas)
    return cKDTree(xy), _unitarios(np.gradient(xy, axis=0))


def _recoger_plan(taller, grupos, semilla):
    """Mantiene el planeador v2, registra el origen y acorta el traslape entre tramos."""
    clase = td.e3.Planeador
    metodo, partir = clase._piezas_a_trazos, td.e3._partir
    prob = taller.cm.V2["prob_repaso"]

    def con_origen(self, forma, linea, vueltas, pluma, lado, lienzo, tipo):
        trazos = metodo(self, forma, linea, vueltas, pluma, lado, lienzo, tipo)
        for t in trazos:
            t.linea = linea
        return trazos

    def partir_corto(p, largo, rng, traslape):
        return partir(p, largo, rng, min(traslape, 2.0))

    clase._piezas_a_trazos = con_origen
    td.e3._partir = partir_corto
    taller.cm.V2["prob_repaso"] = 0.
    try:
        return td.planear_escena(grupos, semilla)
    finally:
        taller.cm.V2["prob_repaso"] = prob
        td.e3._partir = partir
        clase._piezas_a_trazos = metodo


class ContornoLimpio:
    def __init__(self, perfil=PERFIL, limite=.08):
        datos = json.loads(Path(perfil).read_text(encoding="utf-8"))
        self.medidas = datos["grupos"]["prof_presentation"]["0.005"]
        self.limite = limite

    def planear_escena(self, taller, grupos, semilla):
        """Aplica el mismo criterio a siluetas, aristas y curvas visibles de cualquier pieza 3D."""
        base, lado = _recoger_plan(taller, grupos, semilla)
        lineas = [l for _, ls in grupos for l in ls if l.tipo == "contorno"]
        otras = {id(l): _muestras_de_linea(l) for l in lineas}
        rng = np.random.default_rng(td._semilla(semilla, "contorno limpio"))
        repetidos = {}
        for i, t in enumerate(base):
            if t.tipo != "contorno":
                continue
            minimo, maximo = t.guia.min(0), t.guia.max(0)
            t.vecinas = [(a, tang) for k, (a, tang) in otras.items() if k != id(t.linea)
                         and (minimo <= a.maxes + 8).all() and (maximo >= a.mins - 8).all()]
            s = _arco(t.guia)
            # En la tinta final, conserva los acentos para tramos amplios y aislados.
            if s[-1] < max(18., .08 * lado) or rng.random() >= self.medidas["repasos_por_100_base"] / 100:
                continue
            c = self.medidas["cobertura_anterior"]
            fraccion = rng.triangular(c["p25"], c["p50"], c["p75"])
            inicio = rng.uniform(.04, max(.04, .96 - fraccion))
            marcas = np.linspace(inicio, min(.99, inicio + fraccion), 42) * s[-1]
            p = _en_arco(t.guia, s, marcas)
            if all(np.mean(a.query(p)[0] < 4.) < .18 for a, _ in t.vecinas):
                dif = np.gradient(p, axis=0)
                normal = _unitarios(dif[:, [1, 0]] * [-1, 1])
                d = self.medidas["distancia_lados"]
                distancia = lado * rng.triangular(d["p25"], d["p50"], d["p75"]) * rng.choice([-1, 1])
                presion = .55 * t.presion
                guia = p + normal * distancia
                if rng.random() < .5:
                    guia = guia[::-1]
                repaso = td.e3.Trazo(guia, t.tipo, t.sub, presion, t.velocidad_px_s, td.e3._pausa(rng))
                repaso.linea = t.linea
                repaso.pieza = t.pieza
                repetidos[i] = repaso
        if self.limite is not None:
            contornos = sum(t.tipo == "contorno" for t in base)
            tope = int(contornos * self.limite)
            if len(repetidos) > tope:
                elegidos = rng.choice(list(repetidos), tope, replace=False)
                repetidos = {i: repetidos[i] for i in elegidos}
        plan = []
        for i, t in enumerate(base):
            plan.append(t)
            if i in repetidos:
                repaso = repetidos[i]
                repaso.repaso_de = len(plan) - 1
                plan.append(repaso)
        return plan, lado

    def ajustar_dibujo(self, dibujo, plan, lado):
        """Conserva espacio entre aristas físicas cercanas y mantiene el repaso junto a su trazo."""
        limite = lado * self.medidas["distancia_lados"]["p90"]
        for d, t in zip(dibujo, plan, strict=True):
            d["repaso"] = hasattr(t, "repaso_de")
            p = d["xy_t"][:, :2]
            if d["repaso"]:
                original = dibujo[t.repaso_de]["xy_t"][:, :2]
                cercano, _ = _vecino_en_trazo(p, original)
                _acotar_desvio(p, cercano, limite)
            elif self.limite is not None and getattr(t, "vecinas", ()):
                cercano, tangente = _vecino_en_trazo(p, t.guia)
                separacion = np.full(len(p), np.inf)
                for arbol, tang in t.vecinas:
                    dist, i = arbol.query(cercano)
                    paralela = np.abs(np.sum(tangente * tang[i], axis=1)) >= .94
                    al_lado = np.abs(np.sum((arbol.data[i] - cercano) * tangente, axis=1)) <= .55 * dist
                    separacion = np.minimum(separacion, np.where(paralela & al_lado, dist, np.inf))
                cotas = np.interp(separacion, [0, 2, 5, 8], [.45, .65, 1.4, 4.])
                cerca = separacion < 8
                _acotar_desvio(p, cercano, np.where(cerca, cotas, np.inf))

    def dibujar_guion(self, guion, lado_px=720, camara=None, taller=None, semilla=None):
        limpio, piezas, avisos = td.leer_guion(guion)
        if limpio["modo"] != "3d":
            raise ValueError("El contorno limpio se usa con un guion 3D.")
        taller = taller or td.Taller("3d")
        semilla = limpio["semilla"] if semilla is None else semilla
        camara = dict(limpio["camara"], **(camara or {}))
        vista = td.mirar(piezas, camara, lado_px)
        grupos = td.lineas_escena(piezas, vista)
        plan, lado = self.planear_escena(taller, grupos, semilla)
        marcas = []
        if limpio.get("calcomanias"):
            marcas = td.situar_calcomanias(
                td.preparar_calcomanias(limpio["calcomanias"], taller, semilla), piezas, vista)
        dibujo, info = taller.dibujar(plan, lado, semilla + 5000)
        self.ajustar_dibujo(dibujo, plan, lado)
        lineas = [l for _, ls in grupos for l in ls]
        return dict(dibujo=dibujo, lineas=lineas, guion=limpio, avisos=avisos, camara=camara,
                    lado=lado, taller=taller, marcas=marcas,
                    medidas=dict(mano=taller.mano, **info, **td.medir_forma(dibujo, lineas, lado),
                                 tiempo_de_dibujo_s=round(td._tiempo_total(dibujo) / 1000, 1)))
