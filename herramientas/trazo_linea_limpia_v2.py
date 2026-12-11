"""Variante de la tinta limpia con el recorte local de extremos en curvas cerradas a medias."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

from trazo_linea_limpia import agrupar_boceto, arco, pasar_en_limpio


def tras_el_corte(centros, linea, radio, recorte_local):
    tapados = np.zeros(len(centros), dtype=bool)
    cortes = linea.extra.get("cortes", ())
    if recorte_local and cortes:
        s = arco(linea.P)
        _, cerca = cKDTree(linea.P).query(centros)
        for punto, direccion in cortes:
            deltas = centros - punto
            extremo = 0 if np.linalg.norm(punto - linea.P[0]) <= np.linalg.norm(punto - linea.P[-1]) else -1
            # Una rama de la misma curva puede volver a pasar junto a la punta.
            # El corte afecta al recorrido inmediato a esa punta.
            margen = min(.55 * radio, s[-1] / 2)
            junto_al_extremo = np.abs(s[cerca] - s[extremo]) <= margen
            tapados |= junto_al_extremo & (deltas @ direccion > 0) & (np.sum(deltas ** 2, axis=1) < radio**2)
    else:
        for punto, direccion in cortes:
            deltas = centros - punto
            tapados |= (deltas @ direccion > 0) & (np.sum(deltas ** 2, axis=1) < radio**2)
    return tapados


def pintar_tinta(grupos, plan, boceto, auditoria, omisiones, estilos, lado, salida, profundidad_de_guia):
    imagen = Image.new("RGB", (salida, salida), "white")
    gestos = agrupar_boceto(plan, boceto)
    escala = salida / lado
    trazos = []
    for pieza, lineas in grupos:
        for linea in lineas:
            estilo = estilos(pieza.nombre, linea)
            nombre = linea.extra["nombre"]
            xy, grosor = pasar_en_limpio(linea, gestos[pieza.nombre, nombre], estilo, escala)
            if arco(xy)[-1] >= .10:
                trazos.append((pieza.nombre, linea, xy, grosor, estilo))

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
        for (x, y), r in zip(centros, radios, strict=True):
            pincel.ellipse((x - r, y - r, x + r, y + r), fill=255)
        alpha = np.array(capa.resize(tam, Image.Resampling.LANCZOS))
        y, x = np.nonzero(alpha)
        centros = (np.column_stack((x, y)) + lo + .5) / escala
        mundo = profundidad_de_guia(centros, linea, auditoria.vista)
        libres = auditoria.libres(mundo, pieza, "tinta", omisiones.get(pieza, ()))
        radio = grosor.max() / 2 + 1 / escala
        recorte_local = pieza == "cano" and linea.sub == "silueta"
        libres &= ~tras_el_corte(centros, linea, radio, recorte_local)
        alpha[y[~libres], x[~libres]] = 0
        imagen.paste(estilo.color, tuple(lo), Image.fromarray(alpha))
    return imagen, trazos
