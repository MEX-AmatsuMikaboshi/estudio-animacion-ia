"""Desde pelota: python -I ../../nivel_2_figuras/cpu.py examen_intento3/medir_borde_eliptico.py"""
from collections import Counter
from dataclasses import dataclass
import json

import numpy as np
from scipy.spatial import cKDTree

from medir_borde import AQUI, contabilizar, circulo, guardar, largo, muestra, pc, resumen

FASES = np.linspace(0., 2 * np.pi, 513)
UNIDAD = np.column_stack([np.cos(FASES), np.sin(FASES)])
TOLERANCIAS = (.03, .05, .07)


@dataclass
class Apoyo:
    indice: int
    centro: np.ndarray
    ejes: np.ndarray
    giro: np.ndarray
    recorrido: np.ndarray
    arbol: cKDTree

    @property
    def diametro(self):
        return float(self.recorrido[-1] / np.pi)

    @property
    def proporcion(self):
        return float(self.ejes[0] / self.ejes[1])

    def distancia(self, p):
        return self.arbol.query(p)[0] / self.diametro

    def fase(self, p):
        q = ((p - self.centro) @ self.giro) / self.ejes
        return np.unwrap(np.arctan2(q[:, 1], q[:, 0]))

    def avance(self, p):
        extremos = self.fase(p)[[0, -1]]
        vueltas, fase = np.divmod(extremos, 2 * np.pi)
        s = vueltas * self.recorrido[-1] + np.interp(fase, FASES, self.recorrido)
        return abs(s[1] - s[0])


def apoyo_eliptico(i, xy):
    if len(xy) < 8 or np.ptp(xy, axis=0).min() < 15:
        return None
    p = muestra(xy)
    centro_inicial = p.mean(0)
    escala = float(np.ptp(p, axis=0).max())
    x, y = ((p - centro_inicial) / escala).T
    matriz = np.column_stack([x*x, 2*x*y, y*y, x, y])
    (a, b, c, d, e), _, rango, _ = np.linalg.lstsq(matriz, np.ones(len(p)), rcond=None)
    cuadratica = np.array([[a, b], [b, c]])
    valores, giro = np.linalg.eigh(cuadratica)
    if rango != 5 or valores[0] <= 0 or valores[0] / valores[1] < .55**2:
        return None
    desplazamiento = np.linalg.solve(cuadratica, [-d/2, -e/2])
    ejes = escala * np.sqrt((1 + desplazamiento @ cuadratica @ desplazamiento) / valores)[::-1]
    giro = giro[:, ::-1]
    centro = centro_inicial + escala * desplazamiento
    perimetro = centro + (UNIDAD * ejes) @ giro.T
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(perimetro, axis=0), axis=1))]
    apoyo = Apoyo(i, centro, ejes, giro, s, cKDTree(perimetro))
    f = apoyo.fase(p)
    if apoyo.diametro < 24 or abs(f[-1] - f[0]) < .85 * 2*np.pi:
        return None
    if np.quantile(apoyo.distancia(p), .9) > .06:
        return None
    return apoyo


def candidatos(lineas, etiquetas, apoyos):
    for i, (xy, etiqueta) in enumerate(zip(lineas, etiquetas)):
        if etiqueta not in (0, 24):
            continue
        longitud = largo(xy)
        if longitud <= 0:
            continue
        p = muestra(xy)
        mejor = None
        for a in apoyos:
            if i == a.indice or np.linalg.norm(p[0] - a.centro) > a.ejes[1] + .12 * a.diametro:
                continue
            error = float(np.quantile(a.distancia(p), .90))
            if error <= .07 and (mejor is None or error < mejor[0]) and a.avance(p) >= .65 * longitud:
                mejor = error, a.indice, a.centro, a.diametro
        if mejor is not None:
            yield i, xy, p, longitud, mejor


def medir(bocetos):
    proporciones = {"0.55": {str(t): [] for t in TOLERANCIAS}, "0.75": {"0.05": []}}
    apoyos_totales, etiquetas = Counter(), Counter()
    for b in bocetos:
        lineas = [a[:, :2] * b["escala_px"] for a in b["trazos"]]
        apoyos = [a for i, xy in enumerate(lineas) if (a := apoyo_eliptico(i, xy)) is not None]
        n_circulos = sum(circulo(xy) is not None for xy in lineas)
        n_elipses = len(apoyos)
        n_redondas = sum(a.proporcion >= .75 for a in apoyos)
        for k, n in (("circulos", n_circulos), ("elipses", n_elipses), ("elipses_075", n_redondas)):
            apoyos_totales[k] += n
            apoyos_totales[k + "_dibujos"] += int(n > 0)
        etiquetas.update(b["etiquetas"])
        id_boceto = "/".join(b[k] for k in ("persona", "objeto", "vista"))
        for clave, por_tol in proporciones.items():
            seleccion = [a for a in apoyos if a.proporcion >= float(clave)]
            pares = list(candidatos(lineas, b["etiquetas"], seleccion))
            for tolerancia, grupo in por_tol.items():
                filas = contabilizar(pares, float(tolerancia))
                if filas:
                    grupo.append(dict(id=id_boceto, trazos=filas))
    return proporciones, dict(apoyos_totales), {k: etiquetas[k] for k in (0, 24)}


def main():
    bocetos = pc.cm.cargar_opensketch(pc.cm.REFERENCIA, con_etiquetas=True)
    grupos, apoyos, etiquetas = medir(bocetos)
    base = json.loads((AQUI / "medicion.json").read_text(encoding="utf-8"))["intento2"]
    mediana_base = base["largo_mediana_por_dibujo"]
    referencia = {p: {k: resumen(g) for k, g in gr.items()} for p, gr in grupos.items()}
    pruebas = [resultado for por_tol in referencia.values() for resultado in por_tol.values()]
    muestra_suficiente = all(r["dibujos"] >= 8 and len(r.get("personas", [])) >= 3 for r in pruebas)
    diferencias = [r["largo_mediana_por_dibujo"] / mediana_base - 1
                   for r in pruebas if r["dibujos"]]
    patron = all(d > .20 for d in diferencias) or all(d < -.20 for d in diferencias)
    informe = dict(bocetos_consultados=len(bocetos), etiquetas_contorno=etiquetas, apoyos=apoyos,
                   referencia=referencia, intento2=base, pasa_a_desarrollo=muestra_suficiente and patron)
    guardar("medicion_eliptica.json", informe)
    guardar("muestras_elipticas.json", grupos)
    print(json.dumps(informe, ensure_ascii=False, indent=1), flush=True)


if __name__ == "__main__":
    main()
