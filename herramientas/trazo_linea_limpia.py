"""Pasada de tinta sobre un boceto de la mano 3D y sus guías visibles."""
from collections import defaultdict
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree


@dataclass(frozen=True)
class Estilo:
    grosor_px: float
    color: tuple = (29, 31, 37)
    curva: bool = True
    afinar: bool = False


def arco(xy):
    return np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]


def remuestrear(xy, paso):
    s = arco(xy)
    cantidad = min(8192, max(2, int(np.ceil(s[-1] / paso)) + 1))
    marcas = np.linspace(0, s[-1], cantidad)
    return np.column_stack([np.interp(marcas, s, eje) for eje in xy.T]), marcas


def agrupar_boceto(plan, dibujo):
    grupos = defaultdict(list)
    for t, d in zip(plan, dibujo, strict=True):
        if not d.get("repaso") and d["por_la_mano"]:
            grupos[t.pieza, t.linea.extra["nombre"]].append(d)
    return grupos


def pasar_en_limpio(linea, gestos, estilo, escala):
    """Sujeta los extremos y conserva una fracción suave del gesto lateral aprendido."""
    original, s = remuestrear(linea.P, .35)
    largo = s[-1]
    if largo < .10:
        return original, np.full(len(original), estilo.grosor_px / escala)
    paso = s[1]
    u = s / largo
    base = original.copy()
    modo = "wrap" if linea.cerrada else "nearest"
    dentro = slice(None, -1) if linea.cerrada else slice(None)
    anclaje = np.sin(np.pi * u) ** .65 if not linea.cerrada else np.ones(len(u))
    if estilo.curva and len(original) >= 8:
        suave = gaussian_filter1d(original[dentro], 1.45 / paso, axis=0, mode=modo)
        if linea.cerrada:
            suave = np.vstack((suave, suave[0]))
        desvio = suave - original
        norma = np.linalg.norm(desvio, axis=1)
        # Una esquina o un regreso agudo conserva su posición. El filtro pule las curvas largas.
        correccion = np.interp(norma, [.12, .32, .60], [1., .80, 0.])
        base += desvio * (correccion * anclaje)[:, None]

    tangente = np.gradient(base, axis=0)
    if linea.cerrada:
        tangente[0] = tangente[-1] = (base[1] - base[-2]) / 2
    normal = tangente[:, [1, 0]] * [-1., 1.]
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)

    gesto_lateral = np.zeros(len(base))
    presion = np.ones(len(base))
    if gestos:
        puntos = np.concatenate([d["xy_t"][:, :2] for d in gestos])
        presiones = np.repeat([d["presion"] for d in gestos], [len(d["xy_t"]) for d in gestos])
        distancia, indice = cKDTree(puntos).query(base)
        peso = np.clip(1. - distancia / 4.5, 0, 1)
        lateral = np.sum((puntos[indice] - base) * normal, axis=1) * peso
        lateral = gaussian_filter1d(lateral[dentro], 2.9 / paso, mode=modo)
        presion_local = gaussian_filter1d((presiones[indice] * peso)[dentro], 3.3 / paso, mode=modo)
        if linea.cerrada:
            lateral, presion_local = np.r_[lateral, lateral[0]], np.r_[presion_local, presion_local[0]]
        # .22 px en el dibujo de trabajo. Las líneas finas retienen menos desplazamiento.
        cota = min(.22, estilo.grosor_px / escala * .19)
        gesto_lateral = cota * np.tanh(.20 * lateral / cota) * anclaje
        presion += .075 * np.clip(presion_local / max(np.median(presiones), 1e-8) - .6, -.7, .8)

    xy = base + normal * gesto_lateral[:, None]
    if linea.cerrada:
        xy[-1] = xy[0]
        presion[-1] = presion[0]
    if not linea.cerrada and estilo.afinar:
        punta = np.minimum(s, largo - s)
        presion *= .68 + .32 * np.clip(punta / 4, 0, 1) ** .75
    return xy, estilo.grosor_px / escala * presion


def pintar_tinta(grupos, plan, boceto, auditoria, omisiones, estilos, lado, salida, profundidad_de_guia):
    """Entinta las guías a resolución final y audita los píxeles que pasan a la imagen."""
    imagen = Image.new("RGB", (salida, salida), "white")
    gestos = agrupar_boceto(plan, boceto)
    escala = salida / lado
    trazos = []
    for pieza, lineas in grupos:
        for linea in lineas:
            nombre = linea.extra["nombre"]
            estilo = estilos(pieza.nombre, linea)
            xy, grosor = pasar_en_limpio(linea, gestos[pieza.nombre, nombre], estilo, escala)
            if arco(xy)[-1] < .10:
                continue
            trazos.append((pieza.nombre, linea, xy, grosor, estilo))

    # Las costuras delicadas van primero. Los contornos prevalecen en las uniones.
    trazos.sort(key=lambda t: t[-1].grosor_px)
    for pieza, linea, xy, grosor, estilo in trazos:
        lo = np.maximum(0, np.floor((xy.min(0) - 3) * escala)).astype(int)
        hi = np.minimum(salida, np.ceil((xy.max(0) + 3) * escala)).astype(int)
        tam = tuple(hi - lo)
        if min(tam) <= 0:
            continue
        ss = 3
        centros = (xy * escala - lo) * ss
        radios = grosor * (escala * ss / 2)
        capa = Image.new("L", tuple(n * ss for n in tam))
        pincel = ImageDraw.Draw(capa)
        # Un disco por muestra une el trazo a cualquier ángulo y permite variar el ancho.
        for (x, y), r in zip(centros, radios, strict=True):
            pincel.ellipse((x - r, y - r, x + r, y + r), fill=255)
        alpha = np.array(capa.resize(tam, Image.Resampling.LANCZOS))
        y, x = np.nonzero(alpha)
        centros = (np.column_stack((x, y)) + lo + .5) / escala
        mundo = profundidad_de_guia(centros, linea, auditoria.vista)
        libres = auditoria.libres(mundo, pieza, "tinta", omisiones.get(pieza, ()))
        for punto, direccion in linea.extra.get("cortes", ()):
            delta = centros - punto
            # El recorte de la punta se limita al radio del pincel más un píxel.
            # Una vuelta de la misma guía puede pasar muy cerca en la boquilla.
            radio = grosor.max() / 2 + 1 / escala
            libres &= ~((delta @ direccion > 0) & (np.sum(delta ** 2, axis=1) < radio ** 2))
        alpha[y[~libres], x[~libres]] = 0
        imagen.paste(estilo.color, tuple(lo), Image.fromarray(alpha))
    return imagen, trazos
