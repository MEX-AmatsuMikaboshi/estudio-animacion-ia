"""Medidor v1 de referencias privadas sobre objetos rígidos del catálogo (CPU)."""

import argparse
import io
import json
import os
from pathlib import Path
import sys
from dataclasses import dataclass
from functools import lru_cache
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy import ndimage as ndi
from scipy.optimize import minimize
from scipy.spatial import ConvexHull, cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROYECTO = ROOT / "proyectos" / "02_trazo_natural"
INVESTIGACION = ROOT / "investigacion" / "17_referencias_anime"
RESULTADOS = PROYECTO / "estudio_referencias" / "medidor_v1"
CATALOGO = PROYECTO / "catalogo_objetos"
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import calcar_trazos as calcador


def json_local(ruta, valor):
    ruta.write_text(json.dumps(valor, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def mascara(tamano, poligonos, origen):
    plano = Image.new("1", tamano)
    dibujo = ImageDraw.Draw(plano)
    x0, y0 = origen
    for poligono in poligonos:
        dibujo.polygon([(x - x0, y - y0) for x, y in poligono], fill=1)
    return np.asarray(plano)


def en_mascara(m, p):
    x, y = np.rint(p).astype(int).T
    h, w = m.shape
    dentro = (x >= 0) & (x < w) & (y >= 0) & (y < h)
    return dentro & m[np.clip(y, 0, h - 1), np.clip(x, 0, w - 1)]


def denso(p, paso=1., valores=None):
    """Muestreo uniforme por longitud, también para el grosor por punto."""
    p = np.asarray(p, float)
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if s[-1] < .01:
        return p[:1], None if valores is None else valores[:1]
    centro = np.linspace(0., s[-1], max(2, min(4096, int(np.ceil(s[-1] / paso)) + 1)))
    q = np.column_stack([np.interp(centro, s, eje) for eje in p.T])
    return q, None if valores is None else np.interp(centro, s, valores)


def corridas(si):
    return np.flatnonzero(np.diff(np.r_[False, si, False])).reshape(-1, 2)


def calcar_linea(original, seleccion, carpeta):
    entrada = io.BytesIO()
    gris = np.asarray(ImageOps.grayscale(original), float)
    # Aclara los rellenos oscuros o estampados, conservando la ubicación de
    # las depresiones estrechas de luminancia del fotograma.
    fondo = ndi.grey_closing(ndi.gaussian_filter(gris, .55), size=(11, 11))
    tinta = np.clip(247 - 3.5 * (fondo - gris), 0, 247).astype(np.uint8)
    Image.fromarray(tinta).save(entrada, format="PNG")
    entrada.seek(0)
    # El v4 calcula sobre los píxeles originales. Solo guardamos los tramos
    # filtrados abajo, para que el fondo y el borde de la máscara no se calquen.
    with patch.object(Path, "write_text"), patch.object(Image.Image, "save"):
        calco = calcador.calcar_trazos(entrada, carpeta, lado=max(original.size), afinar=False, detalle=.9)
    trazos = []
    for trazo in calco["trazos"]:
        p, anchos = denso(trazo["puntos_px"], valores=trazo.get("anchos_vistos_px", trazo["anchos_px"]))
        for a, b in corridas(en_mascara(seleccion, p)):
            if b - a >= max(7, .017 * max(original.size)):
                trazos.append((p[a:b], anchos[a:b]))
    return trazos


def bordes_pintados(original, seleccion):
    """Frentes de cambio RGB, con supresión de máximos fuera de la dirección del borde."""
    rgb = np.asarray(original, float)
    dx = ndi.gaussian_filter(rgb, sigma=(1.1, 1.1, 0), order=(0, 1, 0))
    dy = ndi.gaussian_filter(rgb, sigma=(1.1, 1.1, 0), order=(1, 0, 0))
    a, b, c = (dx * dx).sum(axis=2), (dy * dy).sum(axis=2), (dx * dy).sum(axis=2)
    angulo = .5 * np.arctan2(2 * c, a - b)
    fuerza = np.sqrt((a + b + np.hypot(a - b, 2 * c)) / 2)
    y, x = np.indices(fuerza.shape)
    vecinos = [
        ndi.map_coordinates(fuerza, [y + s * np.sin(angulo), x + s * np.cos(angulo)], order=1, mode="nearest")
        for s in (-1, 1)
    ]
    maximos = seleccion & (fuerza >= vecinos[0]) & (fuerza >= vecinos[1])
    alta = max(7., float(np.quantile(fuerza[seleccion], .78)))
    borde = ndi.binary_propagation(maximos & (fuerza >= alta), mask=maximos & (fuerza >= .40 * alta),
                                   structure=np.ones((3, 3), bool))
    cc = calcador.cc
    pix, vec = cc.grafo(cc.esqueleto(borde))
    rutas = cc.unir_en_cruces(cc.podar(cc.tramos(pix, vec), vec, ramita=4), tol=2.5)
    return [(denso(np.asarray(ruta)[:, ::-1])[0], None) for ruta in rutas if len(ruta) >= 6]


def preparar(ficha):
    carpeta = INVESTIGACION / "estudios" / ficha["objeto"] / ficha["id"]
    carpeta.mkdir(parents=True, exist_ok=True)
    origen = ficha["rectangulo"][:2]
    with Image.open(INVESTIGACION / ficha["archivo"]) as fuente:
        original = fuente.crop(ficha["rectangulo"]).convert("RGB")
    seleccion = mascara(original.size, ficha["poligonos"], origen)
    if not seleccion.any():
        raise ValueError(f"Recorte vacío: {ficha['id']}")
    dominio = ndi.binary_dilation(seleccion, iterations=2)
    gris = ImageOps.grayscale(original)
    gris = Image.composite(gris, Image.new("L", original.size, 232), Image.fromarray(seleccion))
    gris.save(carpeta / "recorte.png")
    es_linea = ficha["tipo"] == "linea"
    tramos = calcar_linea(original, dominio, carpeta) if es_linea else bordes_pintados(original, dominio)
    detalles = [mascara(original.size, [d["poligono"]], origen) for d in ficha.get("detalles", [])]
    trazos = []
    calco = Image.new("L", original.size, 248)
    dibujo = ImageDraw.Draw(calco)
    for p, anchos in tramos:
        if len(p) < 5:
            continue
        etiquetas = [d["nombre"] for d, m in zip(ficha.get("detalles", []), detalles, strict=True)
                     if en_mascara(m, p).mean() > .6]
        trazos.append(dict(id=f"t{len(trazos) + 1:03d}", puntos_px=np.round(p, 2).tolist(),
                           anchos_px=None if anchos is None else np.round(anchos, 2).tolist(),
                           detalle=etiquetas[0] if etiquetas else None))
        dibujo.line([tuple(q) for q in p], fill=45,
                    width=1 if anchos is None else max(1, int(round(np.median(anchos)))))
    metodo = ("Calcador v4 sobre contraste local, grosor aparente"
              if es_linea else "Fronteras RGB; sin medida de grosor de tinta")
    json_local(carpeta / "calco.json", dict(metodo=metodo, tamano_px=list(original.size), trazos=trazos))
    json_local(carpeta / "fuente.json", ficha)
    calco.save(carpeta / "calco.png")
    print(f"{ficha['id']}: {len(trazos)} segmentos · {metodo}", flush=True)
    return carpeta, gris, seleccion, trazos


@dataclass
class Arista:
    id: str
    pieza: str
    zona: str
    puntos: np.ndarray


class ModeloRigido:
    def proyector(self, camara):
        giro, altura, distancia, ladeo, escala, x, y = camara
        e3 = self.td.e3
        rot = e3._rot(0., -altura, 0.) @ e3._rot(giro, 0., 0.)
        distancia *= self.radio
        ojo = self.centro + np.array([0., 0., -distancia]) @ rot
        c, s = np.cos(np.radians(ladeo)), np.sin(np.radians(ladeo))
        roll = np.array([[c, -s], [s, c]])

        def proyectar(p):
            q = (p - self.centro) @ rot.T
            xy = q[:, :2] * [1., -1.] * (distancia / (q[:, 2] + distancia))[:, None]
            return escala * (xy @ roll.T) + [x, y]

        return ojo, proyectar


class ModeloCajas(ModeloRigido):
    def __init__(self, objeto):
        sys.path.insert(0, str(CATALOGO))
        from generar import Vistas, director

        guion = CATALOGO / objeto / "guion.json"
        generador = Vistas(json.loads(guion.read_text(encoding="utf-8")))
        piezas = generador.objeto.piezas
        if any(p.figura != "caja" for p in piezas):
            raise ValueError(f"{objeto}: se requiere un guion compuesto de cajas")
        self.td = director.td
        e3 = self.td.e3
        bajo, alto, esquinas = self.td._caja_escena(piezas)
        self.centro = (alto + bajo) / 2
        self.radio = np.linalg.norm(esquinas - self.centro, axis=1).max()
        self.alto = float(alto[1] - bajo[1])
        self.figuras = [e3.Figura("caja", centro=p.centro, tam=self.td._tam_e3(p), giro=(p.giro, 0., 0.))
                        for p in piezas]
        self.aristas = []
        self.vertices = []
        self.vertices_con_indice = {}
        for pieza, figura in zip(piezas, self.figuras, strict=True):
            padre = pieza.nombre
            zona = ("patas" if padre.startswith("pata") else
                    "respaldo" if padre.startswith("poste") else padre)
            lineas = [l for l in e3.lineas_de(figura, e3.Camara()) if l.sub == "arista"]
            self.vertices.append(np.unique(np.concatenate([l.P3 for l in lineas]), axis=0))
            self.vertices_con_indice[padre] = {
                v: punto for l in lineas for v, punto in zip(l.extra["vertices"], l.P3, strict=True)
            }
            for l in lineas:
                a, b = l.extra["vertices"]
                self.aristas.append(Arista(f"{padre}/{a}-{b}", padre, zona, l.P3))

    @lru_cache(maxsize=8)
    def muestrear(self, paso):
        puntos, ids = [], []
        for i, arista in enumerate(self.aristas):
            largo = np.linalg.norm(np.diff(arista.puntos, axis=0))
            cantidad = max(3, min(160, int(np.ceil(largo / paso)) + 1))
            puntos.append(np.linspace(*arista.puntos, cantidad))
            ids.extend([i] * cantidad)
        return np.concatenate(puntos), np.array(ids)

    def visible(self, puntos, ojo):
        return ~self.td.tapados(puntos, SimpleNamespace(posicion=ojo), self.figuras)

    def guia(self, camara, paso, precisa=False):
        puntos, ids = self.muestrear(paso)
        ojo, proyectar = self.proyector(camara)
        return proyectar(puntos), ids, self.visible(puntos, ojo), self.aristas

    def poligonos(self, camara):
        _, proyectar = self.proyector(camara)
        for vertices in self.vertices:
            q = proyectar(vertices)
            yield q[ConvexHull(q).vertices]


class ModeloTaza(ModeloRigido):
    def __init__(self):
        sys.path.insert(0, str(CATALOGO))
        from taza.generar import CarasProyectadas, Taza, director

        guion = json.loads((CATALOGO / "taza" / "guion.json").read_text(encoding="utf-8"))
        self.taza = Taza.desde_guion(guion)
        self.CarasProyectadas = CarasProyectadas
        self.td = director.td
        self.alto = self.taza.alto
        self.triangulos = self.mallas()
        vertices = self.triangulos.reshape(-1, 3)
        self.centro = (vertices.min(axis=0) + vertices.max(axis=0)) / 2
        self.radio = np.linalg.norm(vertices - self.centro, axis=1).max()
        self.puntos_de_apoyo = dict(
            boca=(0., self.taza.alto, 0.),
            fondo=(0., 0., 0.),
            extremo_asa=(self.taza.asa.centro_x + self.taza.asa.radio_horizontal + self.taza.asa.radio_tubo,
                         self.taza.asa.centro_y, 0.)
        )
        # Reduce el coste de la búsqueda. El resultado final usa la malla completa.
        marco = sys.modules[Taza.__module__]
        with patch.multiple(marco, N_CUERPO=32, N_CIRCULO_ASA=12, N_TRAMOS_ASA=20):
            self.triangulos_ajuste = self.mallas()

    def mallas(self):
        return np.concatenate([malla.triangulos for malla in self.taza.mallas()])

    @lru_cache(maxsize=48)
    def visibles_por_ojo(self, pose, paso, precisa):
        ojo, proyectar = self.proyector([*pose, 0., 1., 0., 0.])
        hacia = (self.centro - ojo) / np.linalg.norm(self.centro - ojo)
        vista = SimpleNamespace(proyectar=proyectar, a_camara=lambda p: np.c_[p[:, :2], (p - ojo) @ hacia])
        dominio = self.triangulos if precisa else self.triangulos_ajuste
        profundidad = self.CarasProyectadas(dominio, vista)
        aristas, grupos, ids = [], [], []
        for pieza, curvas in zip(("cuerpo", "asa"), self.taza.guias(ojo), strict=True):
            for etiqueta, puntos, subtipo, _ in curvas:
                zona = "boca" if etiqueta.startswith("borde") else pieza
                aristas.append(Arista(etiqueta, pieza, zona, puntos))
                muestras, _ = denso(puntos, paso=paso)
                grupos.append(muestras)
                ids.extend([len(aristas) - 1] * len(muestras))
        mundo = np.concatenate(grupos)
        return mundo, np.array(ids), profundidad.libres(mundo), aristas

    def guia(self, camara, paso, precisa=False):
        mundo, ids, visible, aristas = self.visibles_por_ojo(tuple(camara[:3]), paso, precisa)
        _, proyectar = self.proyector(camara)
        return proyectar(mundo), ids, visible, aristas

    def poligonos(self, camara):
        _, proyectar = self.proyector(camara)
        return proyectar(self.triangulos.reshape(-1, 3)).reshape(-1, 3, 2)


def media_recortada(d, conservar=.90):
    n = max(1, int(conservar * len(d)))
    return float(np.mean(np.partition(d, n - 1)[:n]))


def ajustar(modelo, seleccion, tapado, trazos, ficha):
    ys, xs = np.nonzero(seleccion)
    alto = float(ys.max() - ys.min())
    ancho = float(xs.max() - xs.min())
    centro = np.array([(xs.max() + xs.min()) / 2, (ys.max() + ys.min()) / 2])
    base = alto / modelo.alto
    q = np.concatenate([np.array(t["puntos_px"])[::2] for t in trazos if not t["detalle"]])
    arbol = cKDTree(q)
    anclas = ficha.get("anclas", [])
    destinos = np.array([a["imagen"] for a in anclas], float) - ficha["rectangulo"][:2] if anclas else None
    origenes = []
    for a in anclas:
        if "punto" in a:
            origenes.append(modelo.puntos_de_apoyo[a["punto"]])
        else:
            vertices = modelo.vertices_con_indice[a["pieza"]]
            origenes.append(np.mean([vertices[i] for i in a["vertices"]], axis=0))
    origenes = np.asarray(origenes)
    abertura = ficha.get("inclinacion_boca_deg")
    peso_anclas = .25 if abertura is not None else .65
    limites = np.array([
        [-195., 195.], [-45., 52.], [2.7, 25.], [-17., 17.], [.72 * base, 1.32 * base],
        centro[0] + ancho * np.array([-.30, .30]), centro[1] + alto * np.array([-.20, .20])
    ])

    def costo(cam, con_anclas=True):
        ojo, proyectar = modelo.proyector(cam)
        proyeccion, _, visible, _ = modelo.guia(cam, 3.3 / base)
        p = proyeccion[visible]
        observado = p[~en_mascara(tapado, p)]
        if len(observado) < 25:
            return 1e5
        ida = arbol.query(observado)[0]
        vuelta = cKDTree(observado).query(q)[0]
        margen = np.abs(np.percentile(observado, [0, 100], axis=0) - np.percentile(q, [0, 100], axis=0))
        simetrico = .5 * (media_recortada(ida) + media_recortada(vuelta))
        if not con_anclas:
            return simetrico
        distancia_anclas = np.linalg.norm(proyectar(origenes) - destinos, axis=1).mean() if anclas else 0.
        costo_abertura = 0.
        if abertura is not None:
            hacia_ojo = ojo - modelo.puntos_de_apoyo["boca"]
            grados = np.degrees(np.arctan2(hacia_ojo[1], np.linalg.norm(hacia_ojo[[0, 2]])))
            costo_abertura = max(abertura[0] - grados, grados - abertura[1], 0.) * .004 * ancho
        return (simetrico + .095 * margen.mean() + peso_anclas * distancia_anclas + costo_abertura
                + max(0., .55 - len(observado) / len(p)) * ancho * .2)

    arranques = []
    for giro in range(-180, 180, 30):
        for altura in (1., 22.):
            propuesta = np.array([giro, altura, 8., 0., base, *centro])
            arranques.append((costo(propuesta), propuesta))
    # Arranques en distintos giros, incluidos ambos lados de la silla.
    arranques.sort(key=lambda pareja: pareja[0])
    elegidos = []
    for _, propuesta in arranques:
        if any(abs((propuesta[0] - p[0] + 180) % 360 - 180) < 23 for p in elegidos):
            continue
        elegidos.append(propuesta)
        if len(elegidos) == (6 if ficha["objeto"] == "taza" else 8):
            break
    pruebas = []
    for propuesta in elegidos:
        # Powell usa intervalos locales en las variables de pose para retener
        # alternativas y no volver a buscar todo el giro en cada arranque.
        limites_inicio = limites.copy()
        limites_inicio[0] = propuesta[0] + [-24., 24.]
        prueba = minimize(costo, propuesta, bounds=limites_inicio, method="Powell",
                          options={"maxfev": 220 if ficha["objeto"] == "taza" else 255,
                                   "xtol": .004, "ftol": .003})
        pruebas.append((prueba.fun, prueba.x))
    pruebas.sort(key=lambda pareja: pareja[0])
    _, camara = pruebas[0]
    reproyeccion = None
    if anclas:
        _, proyectar = modelo.proyector(camara)
        reproyeccion = np.linalg.norm(proyectar(origenes) - destinos, axis=1).tolist()
    return camara, float(costo(camara, con_anclas=False)), ancho, pruebas, reproyeccion


def geometria(modelo, camara, tamano, tapado):
    p, ids, visibles, aristas = modelo.guia(camara, 1 / camara[4], precisa=True)
    silueta = Image.new("1", tamano)
    dibujo = ImageDraw.Draw(silueta)
    for q in modelo.poligonos(camara):
        dibujo.polygon([tuple(x) for x in q], fill=1)
    dentro = np.asarray(silueta)
    frontera = dentro ^ ndi.binary_erosion(dentro)
    contorno = ndi.binary_dilation(frontera, iterations=2)
    tipos = np.where(visibles, np.where(en_mascara(contorno, p), "contorno", "interior"), "oculta")
    return p, ids, tipos, en_mascara(tapado, p), aristas


def huecos_en_uniones(aristas, p, ids, visibles, dist, umbral, ancho):
    """Déficit de apoyo en esquinas visibles. La tolerancia lo hace conservador."""
    juntas = {}
    for i, arista in enumerate(aristas):
        if len(arista.puntos) != 2:
            continue
        for extremo, mundo in enumerate(arista.puntos):
            juntas.setdefault((arista.pieza, tuple(mundo)), []).append((i, extremo))
    datos = []
    for (pieza, _), lados in juntas.items():
        elegibles = []
        for i, extremo in lados:
            mismos = np.flatnonzero(ids == i)
            prefijo = mismos if extremo == 0 else mismos[::-1]
            j = prefijo[0]
            si = visibles[prefijo]
            if not visibles[j] or si.sum() < 10:
                continue
            segmento = p[prefijo]
            along = np.linalg.norm(segmento - p[j], axis=1)
            soporte = si & (dist[prefijo] <= umbral)
            if soporte.sum() < max(5, .4 * si.sum()):
                continue
            longitud = along[-1]
            if longitud < 9.:
                continue
            elegibles.append((i, segmento[-1] - segmento[0], along[soporte].min()))
        pares = []
        for i, (a, eje_a, d_a) in enumerate(elegibles):
            for b, eje_b, d_b in elegibles[i + 1:]:
                coseno = np.dot(eje_a, eje_b) / (np.linalg.norm(eje_a) * np.linalg.norm(eje_b))
                if abs(coseno) < .87:
                    pares.append((float(d_a + d_b), a, b))
        if pares:
            hueco, a, b = min(pares)
            datos.append(dict(pieza=pieza, aristas=[aristas[i].id for i in (a, b)],
                              hueco_aparente_px=hueco, hueco_pct_ancho=hueco * 100 / ancho))
    return datos


def radios_observados(ficha, ancho):
    radios = []
    for arco in ficha.get("arcos", []):
        q = np.asarray(arco["puntos"], float)
        media = q.mean(axis=0)
        z = q - media
        cx, cy, k = np.linalg.lstsq(np.c_[2 * z, np.ones(len(z))], (z * z).sum(axis=1), rcond=None)[0]
        radio = float(np.sqrt(k + cx * cx + cy * cy))
        dist = np.linalg.norm(z - [cx, cy], axis=1)
        error = float(np.sqrt(np.mean((dist - radio) ** 2)))
        if np.isfinite(radio) and error <= 1.5:
            radios.append(dict(esquina=arco["nombre"], radio_px=radio, radio_pct_ancho=radio * 100 / ancho,
                              error_radial_px=error, centro_original_px=(media + [cx, cy]).tolist(),
                              puntos_originales=arco["puntos"]))
    return radios


def analizar(modelo, camara, ancho, tamano, tapado, trazos):
    p, ids, tipos, cubiertos, aristas = geometria(modelo, camara, tamano, tapado)
    validos = ~cubiertos & (tipos != "oculta")
    indices = np.flatnonzero(validos)
    arbol = cKDTree(p[validos])
    ocultas = cKDTree(p[~cubiertos & (tipos == "oculta")])
    umbral = max(2.75, .025 * ancho)
    parejas = []
    puntos_utiles = []
    trazo_util = []
    for trazo in trazos:
        q = np.array(trazo["puntos_px"])
        distancia, sitio = arbol.query(q)
        sitio = indices[sitio]
        empareja = distancia <= umbral
        trasera = (ocultas.query(q)[0] <= umbral * .6) & (distancia > umbral * 1.2)
        razon = float(empareja.mean())
        if trazo["detalle"]:
            clase, arista = "detalle", None
        elif razon >= .55:
            valores, veces = np.unique(ids[sitio[empareja]], return_counts=True)
            arista = int(valores[np.argmax(veces)])
            cruce = empareja & (ids[sitio] == arista)
            clase = "contorno" if np.mean(tipos[sitio[cruce]] == "contorno") > .5 else "interior"
        elif trasera.mean() >= .65:
            clase, arista = "cerca de oculta", None
        else:
            clase, arista = "sin pareja", None
        grosor = trazo["anchos_px"]
        parejas.append(dict(id=trazo["id"], clase=clase, arista=aristas[arista].id if arista is not None else None,
                            motivo=trazo["detalle"], longitud_px=float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum()),
                            proporcion_cercana=razon, grosor_px=float(np.median(grosor)) if grosor else None))
        if not trazo["detalle"]:
            puntos_utiles.append(q)
            trazo_util.extend([trazo["id"]] * len(q))
    trazo_util = np.array(trazo_util)
    dist, vecino = cKDTree(np.concatenate(puntos_utiles)).query(p)
    por_arista = []
    for i, arista in enumerate(aristas):
        for tipo in ("contorno", "interior"):
            m = validos & (ids == i) & (tipos == tipo)
            total = int(m.sum())
            if total < 6:
                continue
            d = dist[m]
            soporte = d <= umbral
            tramos_cercanos, muestras = np.unique(trazo_util[vecino[m][soporte]], return_counts=True)
            fraccion = float(soporte.mean())
            por_arista.append(dict(id=arista.id, zona=arista.zona, tipo=tipo, muestras=total,
                                   cobertura=fraccion, estado=("cubierta" if fraccion >= .75 else
                                                               "sin soporte" if fraccion <= .20 else "parcial"),
                                   fragmentos_detectados=tramos_cercanos[muestras >= 3].tolist()))
    zonas = {}
    for zona in sorted({arista.zona for arista in aristas}):
        m = validos & np.isin(ids, [i for i, arista in enumerate(aristas) if arista.zona == zona])
        if m.any():
            zonas[zona] = dict(mediana_px=float(np.median(dist[m])), p90_px=float(np.percentile(dist[m], 90)),
                               mediana_pct_ancho=float(100 * np.median(dist[m]) / ancho), muestras=int(m.sum()))
    cobertura = {}
    for tipo in ("contorno", "interior"):
        m = validos & (tipos == tipo)
        if m.any():
            cobertura[tipo] = {"umbral_px": umbral,
                               "muestras_evaluadas": int(m.sum()),
                               "cobertura": float(np.mean(dist[m] <= umbral)),
                               "cobertura_15_por_mil": float(np.mean(dist[m] <= max(2., .015 * ancho))),
                               "cobertura_40_por_mil": float(np.mean(dist[m] <= max(3., .04 * ancho))),
                               "aristas_por_estado": {estado: sum(a["estado"] == estado and a["tipo"] == tipo
                                                                  for a in por_arista)
                                                       for estado in ("cubierta", "parcial", "sin soporte")}}
    grosores = {}
    for tipo in ("contorno", "interior"):
        w = [t["grosor_px"] for t in parejas if t["clase"] == tipo and t["grosor_px"] is not None
             and t["longitud_px"] >= 15.]
        grosores[tipo] = dict(trozos=len(w), mediana_px=float(np.median(w)) if len(w) >= 5 else None)
    externo, interno = [grosores[tipo]["mediana_px"] for tipo in ("contorno", "interior")]
    fragmentacion = {}
    estados = [a for a in por_arista if a["estado"] == "cubierta"]
    for tipo in ("contorno", "interior"):
        cantidades = [len(a["fragmentos_detectados"]) for a in estados if a["tipo"] == tipo]
        fragmentacion[tipo] = dict(un_fragmento=cantidades.count(1), varios_fragmentos=sum(n > 1 for n in cantidades),
                                   sin_fragmento_largo=cantidades.count(0))
    resultado = dict(cobertura=cobertura, grosores=grosores, fragmentacion=fragmentacion,
                     razon_grosor_contorno_interior=externo / interno if externo and interno else None,
                     por_zona=zonas, aristas=por_arista, trazos=parejas,
                     huecos_en_uniones=huecos_en_uniones(aristas, p, ids, validos, dist, umbral, ancho))
    return resultado, (p, ids, tipos, cubiertos)


COLORES = {"contorno": "#1e252a", "interior": "#315c7a", "cerca de oculta": "#9b4c63",
           "detalle": "#936223", "sin pareja": "#777777"}


def lamina(ficha, carpeta, gris, trazos, guia, medida):
    ancho_panel, alto_panel = 292, 435
    fila = (23, 80)
    lienzo = Image.new("RGB", (4 * ancho_panel + 46, 719), "#f4f4f2")
    d = ImageDraw.Draw(lienzo)
    tipografia = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "arial.ttf"
    titulo, cuerpo, nota, mini = [ImageFont.truetype(str(tipografia), tam) if tipografia.exists()
                                 else ImageFont.load_default(size=tam) for tam in (28, 16, 14, 12)]
    d.text((23, 15), f"{ficha['id']}   {ficha['obra']}", font=titulo, fill="#151515")
    tratamiento = "Línea visible · calco v4" if ficha["tipo"] == "linea" else "Pintura · fronteras entre colores"
    d.text((24, 52), tratamiento + "    /    Estudio privado", font=cuerpo, fill="#414141")
    titulos = ("Recorte", "Calco", "Modelo 3D encima", "Tramos por tipo")
    p, ids, tipo_modelo, tapadas = guia
    visibles = (tipo_modelo != "oculta") & ~tapadas
    lim_inf = np.minimum([0, 0], np.floor(p[visibles].min(axis=0)))
    lim_sup = np.maximum(gris.size, np.ceil(p[visibles].max(axis=0)))
    espacio = lim_sup - lim_inf
    k = min((ancho_panel - 32) / espacio[0], (alto_panel - 46) / espacio[1])
    tamano = (round(gris.width * k), round(gris.height * k))
    p_estilo = dict(zip([t["id"] for t in medida["trazos"]], [t["clase"] for t in medida["trazos"]], strict=True))
    for i, titulo_panel in enumerate(titulos):
        x, y = fila[0] + i * ancho_panel, fila[1]
        d.rectangle((x, y, x + ancho_panel - 10, y + alto_panel), fill="#fcfcfa", outline="#d6d6d4")
        d.text((x + 12, y + 10), titulo_panel, font=cuerpo, fill="#202020")
        pos = np.rint(np.array([x + (ancho_panel - 10 - espacio[0] * k) / 2,
                                y + 35 + (alto_panel - 43 - espacio[1] * k) / 2]) - lim_inf * k).astype(int)
        if i in (0, 2):
            lienzo.paste(gris.resize(tamano, Image.Resampling.LANCZOS), tuple(pos))
        if i == 1:
            with Image.open(carpeta / "calco.png") as calcado:
                lienzo.paste(calcado.resize(tamano, Image.Resampling.LANCZOS), tuple(pos))
        if i == 2:
            for arista in np.unique(ids[visibles]):
                for a, b in corridas(visibles & (ids == arista)):
                    if b - a >= 2:
                        d.line([tuple(xy) for xy in p[a:b] * k + pos], fill="#008899", width=2)
        if i == 3:
            for trazo in trazos:
                q = np.asarray(trazo["puntos_px"]) * k + pos
                d.line([tuple(xy) for xy in q], fill=COLORES[p_estilo[trazo["id"]]], width=2)
    x_leg = 23
    for clase, color in COLORES.items():
        leyenda = clase.capitalize()
        d.line((x_leg, 538, x_leg + 20, 538), fill=color, width=3)
        d.text((x_leg + 25, 527), leyenda, font=nota, fill="#232323")
        x_leg += 44 + int(nota.getlength(leyenda))
    d.line((23, 555, lienzo.width - 31, 555), fill="#d0d0ce", width=1)
    x_col = (24, 243, 458, 715)
    for x, encabezado in zip(x_col, ("Encaje simétrico", "Contorno cercano", "Interior cercano", "Grosor contorno / interior"), strict=True):
        d.text((x, 565), encabezado, font=cuerpo, fill="#252525")
    cobertura = medida["cobertura"]
    razon = medida["razon_grosor_contorno_interior"]
    valores = (f"{medida['costo_recortado_px']:.1f} px",
               f"{100 * cobertura['contorno']['cobertura']:.0f}%" if "contorno" in cobertura else "Sin datos",
               f"{100 * cobertura['interior']['cobertura']:.0f}%" if "interior" in cobertura else "Sin datos",
               f"{razon:.2f}×" if razon is not None else "Sin medida")
    for x, valor in zip(x_col, valores, strict=True):
        d.text((x, 586), valor, font=titulo, fill="#1e1e1e")
    d.text((24, 627), ficha["observacion"], font=nota, fill="#343434")
    d.text((24, 652), "Cercanía geométrica entre calco y modelo. La ausencia de pareja admite diferencias de forma y de extracción.",
           font=nota, fill="#343434")
    d.text((24, 683), ficha["fuente"], font=mini, fill="#424242")
    lienzo.save(carpeta / "lamina.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    fichas = json.loads((RESULTADOS / "referencias.json").read_text(encoding="utf-8"))
    parser.add_argument("--referencia", choices=tuple(f["id"] for f in fichas), action="append")
    args = parser.parse_args()
    modelos, terminadas = {}, []
    for ficha in fichas:
        if not args.referencia or ficha["id"] in args.referencia:
            carpeta, gris, seleccion, trazos = preparar(ficha)
            objeto = ficha["objeto"]
            if objeto not in modelos:
                modelos[objeto] = ModeloTaza() if objeto == "taza" else ModeloCajas(objeto)
            modelo = modelos[objeto]
            tapado = mascara(gris.size, ficha.get("tapado", []), ficha["rectangulo"][:2])
            camara, costo, ancho, pruebas, errores_anclas = ajustar(modelo, seleccion, tapado, trazos, ficha)
            medida, guias = analizar(modelo, camara, ancho, gris.size, tapado, trazos)
            medidas = dict(id=ficha["id"], objeto=objeto, fuente=ficha["url"], ancho_px=ancho, costo_recortado_px=costo,
                           camara=dict(zip(("giro", "altura", "distancia_radios", "ladeo", "escala_px_unidad",
                                            "centro_x_px", "centro_y_px"), camara.tolist(), strict=True)),
                           arranques=[{"costo_objetivo": float(c), "parametros": p.tolist()} for c, p in pruebas],
                           error_anclas_px=errores_anclas,
                           radios_observados=radios_observados(ficha, ancho), **medida)
            json_local(carpeta / "medidas.json", medidas)
            lamina(ficha, carpeta, gris, trazos, guias, medidas)
            terminadas.append(medidas)
            print(f"{ficha['id']}: ajuste {costo:.2f} px · {costo * 100 / ancho:.1f}% del ancho", flush=True)
    if not args.referencia:
        resumen = []
        for d in terminadas:
            resumen.append({k: d[k] for k in ("id", "objeto", "fuente", "ancho_px", "costo_recortado_px", "camara",
                                             "cobertura", "grosores", "razon_grosor_contorno_interior", "por_zona",
                                             "radios_observados", "fragmentacion", "huecos_en_uniones")})
            resumen[-1]["segmentos_por_tipo"] = {tipo: sum(t["clase"] == tipo for t in d["trazos"])
                                                 for tipo in COLORES}
        promedio = {}
        for objeto in modelos:
            casos = [x for x in resumen if x["objeto"] == objeto]
            razones = [x["razon_grosor_contorno_interior"] for x in casos
                       if x["razon_grosor_contorno_interior"] is not None]
            radios = [r["radio_pct_ancho"] for x in casos for r in x["radios_observados"]]
            huecos = [h["hueco_pct_ancho"] for x in casos for h in x["huecos_en_uniones"]]
            promedio[objeto] = {
                "n": len(casos),
                "error_pct_ancho": float(np.mean([100 * x["costo_recortado_px"] / x["ancho_px"] for x in casos])),
                "cobertura_media_por_tipo": {tipo: float(np.mean([x["cobertura"][tipo]["cobertura"] for x in casos
                                                                 if tipo in x["cobertura"]]))
                                             for tipo in ("contorno", "interior")
                                             if any(tipo in x["cobertura"] for x in casos)},
                "desajuste_mediano_pct_ancho_por_zona": {
                    zona: float(np.mean([x["por_zona"][zona]["mediana_pct_ancho"] for x in casos if zona in x["por_zona"]]))
                    for zona in sorted(set().union(*(x["por_zona"] for x in casos)))
                },
                "grosor_razones_validas": len(razones),
                "grosor_razon_media": float(np.mean(razones)) if razones else None,
                "radios_muestra_n": len(radios),
                "radio_medio_pct_ancho": float(np.mean(radios)) if radios else None,
                "uniones_muestra_n": len(huecos),
                "hueco_medio_pct_ancho": float(np.mean(huecos)) if huecos else None,
                "fragmentacion_total": {
                    tipo: {campo: sum(x["fragmentacion"][tipo][campo] for x in casos)
                           for campo in ("un_fragmento", "varios_fragmentos", "sin_fragmento_largo")}
                    for tipo in ("contorno", "interior")
                },
                "segmentos_por_tipo_total": {
                    tipo: sum(x["segmentos_por_tipo"][tipo] for x in casos) for tipo in COLORES
                }
            }
        json_local(RESULTADOS / "medidas.json", dict(referencias=resumen, promedios_por_objeto=promedio))


if __name__ == "__main__":
    main()
