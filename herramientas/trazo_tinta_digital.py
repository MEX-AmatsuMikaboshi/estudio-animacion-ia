"""Pasada de línea limpia con peso local y puntas afinadas para T41."""
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw

from trazo_linea_limpia import Estilo, agrupar_boceto, arco, pasar_en_limpio
from trazo_linea_limpia_v2 import tras_el_corte


@dataclass(frozen=True)
class Peso:
    grosor: float
    detalle: bool = False
    luz: float = .26


def perfilar(linea, gestos, peso, escala, volumen, direccion_luz):
    xy, ancho = pasar_en_limpio(linea, gestos, Estilo(peso.grosor, (0, 0, 0),
                                                     curva=linea.sub != "arista"), escala)
    s = arco(xy)
    if s[-1] < .10:
        return xy, ancho
    centro, semiejes = volumen
    mundo = linea.P3
    profundidad = np.clip((mundo-centro) / semiejes, -1, 1)
    lado = profundidad @ direccion_luz
    perfil = np.interp(s/s[-1], arco(linea.P)/arco(linea.P)[-1], lado)
    ancho *= 1 - peso.luz * perfil
    if peso.detalle and not linea.cerrada:
        distancia_punta = np.minimum(s, s[-1]-s) * escala
        u = np.clip(distancia_punta / min(18, .28*s[-1]*escala), 0, 1)
        ancho *= .28 + .72*u*u*(3-2*u)
    # Las muestras a medio píxel también unen los trazos subpíxel.
    finas = np.linspace(0, s[-1], min(24000, int(np.ceil(s[-1]*escala/.50))+1))
    xy = np.column_stack([np.interp(finas, s, eje) for eje in xy.T])
    return xy, np.interp(finas, s, ancho)


def pintar(grupos, plan, boceto, auditoria, omisiones, pesos, volumenes, direccion_luz,
           lado, salida, profundidad_de_guia, banda):
    imagen = Image.new("RGB", (salida, salida), "white")
    gestos = agrupar_boceto(plan, boceto)
    escala, ss = salida/lado, 3
    registro = []
    for pieza, lineas in grupos:
        nombre = pieza.nombre
        for linea in lineas:
            peso = pesos(nombre, linea)
            xy, ancho = perfilar(linea, gestos[nombre, linea.extra["nombre"]], peso,
                                 escala, volumenes[nombre], direccion_luz)
            if arco(xy)[-1] < .10:
                continue
            margen = ancho.max()*escala/2 + 2
            lo = np.maximum(0, np.floor(xy.min(0)*escala - margen)).astype(int)
            hi = np.minimum(salida, np.ceil(xy.max(0)*escala + margen)).astype(int)
            tam = tuple(hi - lo)
            if min(tam) <= 0:
                continue
            xy_local = xy * escala - lo
            dentro = ((xy_local >= -margen) & (xy_local <= np.asarray(tam)+margen)).all(1)
            capa = Image.new("L", tuple(n*ss for n in tam))
            pincel = ImageDraw.Draw(capa)
            for (x, y), r in zip(xy_local[dentro]*ss, ancho[dentro]*(escala*ss/2), strict=True):
                pincel.ellipse((x-r, y-r, x+r, y+r), fill=255)
            alpha = np.asarray(capa.resize(tam, Image.Resampling.LANCZOS)).copy()
            y, x = np.nonzero(alpha)
            centros = (np.column_stack((x, y)) + lo + .5) / escala
            if len(centros) == 0:
                continue
            puntos = profundidad_de_guia(centros, linea, auditoria.vista)
            libre = auditoria.libres(puntos, nombre, "tinta", omisiones.get(nombre, ()))
            if linea.extra.get("cortes"):
                libre &= ~tras_el_corte(centros, linea, ancho.max()/2 + 1/escala, True)
            alpha[y[~libre], x[~libre]] = 0
            imagen.paste((0, 0, 0), tuple(lo), Image.fromarray(alpha))
            en_cuadro = libre & (y+lo[1] >= banda[0]) & (y+lo[1] < banda[1])
            if en_cuadro.any():
                mitad = max(len(ancho)//2, 1)
                centro_grosor = np.median(ancho[mitad//2:mitad+mitad//2+1])
                registro.append(dict(pieza=nombre, guia=linea.extra["nombre"], detalle=peso.detalle,
                                     grosor_min_px=float(ancho[dentro].min()*escala),
                                     grosor_max_px=float(ancho[dentro].max()*escala),
                                     pixeles_tinta=int(np.count_nonzero(en_cuadro)),
                                     puntas_relativas=(list((ancho[[0, -1]]/centro_grosor).astype(float))
                                                       if peso.detalle and not linea.cerrada else None)))
    return imagen, registro
