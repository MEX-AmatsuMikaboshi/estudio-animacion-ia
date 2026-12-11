"""Variante experimental de la línea digital ajustada con OpenSketch (T70)."""
from zlib import crc32

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

from trazo_linea_limpia import agrupar_boceto, arco
from trazo_linea_limpia_v2 import tras_el_corte
from trazo_tinta_digital import perfilar


def ajustar_perfil(linea, peso, xy, ancho, clave):
    s = arco(xy)
    if s[-1] < .10:
        return xy, ancho
    u = s/s[-1]
    fase = (clave % 67) * (2*np.pi/67)
    impulso = np.sin(2*np.pi*u+fase)*(.16 if peso.detalle else .26)
    ancho *= 1+impulso
    if not linea.cerrada and not linea.extra.get("cortes"):
        if not peso.detalle and linea.extra.get("nombre") != "junta_apoyo":
            inicio = np.clip(u/.13, 0., 1.)
            fin = np.clip((1-u)/.14, 0., 1.)
            ancho *= (.69+.31*inicio*inicio*(3-2*inicio)) * (.59+.41*fin*fin*(3-2*fin))
    return xy, ancho


def detalle_omitido(nombre, linea, peso, largo_px, profundidad, umbrales, salida, clave):
    if not nombre.startswith("cuarto_") or not peso.detalle or linea.cerrada:
        return False
    cercano, lejano = umbrales
    if lejano <= cercano or profundidad <= cercano:
        return False
    t = np.clip((profundidad-cercano)/(lejano-cercano), 0, 1)
    return largo_px < .062 * salida * t and clave % 4 != 0


def umbrales_del_lugar(grupos, vista):
    z = np.concatenate([vista.a_camara(l.P3)[:, 2] for _, lineas in grupos for l in lineas])
    return np.quantile(z, [.48, .83])


def ajustes_de_union(grupos, pesos, escala):
    """Afloja puntas que se encuentran en ángulo sin desplazar sus guías."""
    puntas = []
    todas = []
    for pieza, lineas in grupos:
        for linea in lineas:
            if pesos(pieza.nombre, linea).detalle:
                continue
            todas.append(linea.P)
            if linea.cerrada:
                continue
            for extremo, xy in enumerate((linea.P, linea.P[::-1])):
                recorrido = arco(xy)*escala
                if recorrido[-1] < 26:
                    continue
                interior = np.array([np.interp(8, recorrido, eje) for eje in xy.T])
                tangente = interior-xy[0]
                norma = np.linalg.norm(tangente)
                if norma*escala >= 5:
                    cortada = any(np.linalg.norm(p-xy[0])*escala <= 3
                                  for p, _ in linea.extra.get("cortes", ()))
                    puntas.append((pieza.nombre, linea.extra["nombre"], extremo, xy[0]*escala,
                                   tangente/norma, cortada))
    if not puntas:
        return {}
    lado = float(np.ptp(np.vstack(todas), axis=0).max()*escala)
    retiro = min(2.8, .0046*lado)
    avance = min(1.8, .0025*lado)
    xy = np.array([p[3] for p in puntas])
    parejas = cKDTree(xy).query_pairs(7., output_type="ndarray")
    unidos = {}
    for i, j in sorted(parejas, key=lambda par: np.linalg.norm(xy[par[0]]-xy[par[1]])):
        a, b = puntas[i], puntas[j]
        if a[:2] == b[:2] or a[:3] in unidos or b[:3] in unidos or abs(a[4]@b[4]) > .80:
            continue
        clave = crc32(f"{a[0]}/{a[1]}/{b[0]}/{b[1]}".encode("utf-8"))
        if clave % 5 == 0:
            continue
        if clave % 2:
            a, b = b, a
        if b[5] and not a[5]:
            a, b = b, a
        unidos[a[:3]] = retiro
        unidos[b[:3]] = -avance if not b[5] and clave % 7 else 0.
    return unidos


def mover_puntas(xy, ancho, principio, final, escala):
    if not principio and not final:
        return xy, ancho
    s = arco(xy)
    fin = s[-1]
    x0, x1 = principio/escala, fin-final/escala
    if x1 <= x0:
        return xy, ancho
    q = np.r_[x0, s[(s > x0) & (s < x1)], x1]
    puntos = np.column_stack([np.interp(q, s, eje) for eje in xy.T])
    for i, largo in ((0, x0), (-1, fin-x1)):
        if largo < 0:
            dentro = xy[1] if i == 0 else xy[-2]
            tangente = dentro-xy[i]
            norma = np.linalg.norm(tangente)
            if norma > 1e-8:
                puntos[i] += largo*tangente/norma
    return puntos, np.interp(q, s, ancho)


def pintar(grupos, plan, boceto, auditoria, omisiones, pesos, volumenes, direccion_luz,
           lado, salida, profundidad_de_guia, banda, *, ajuste=True, escena=False, captura=None):
    imagen = Image.new("RGB", (salida, salida), "white")
    gestos = agrupar_boceto(plan, boceto)
    escala, ss = salida/lado, 3
    registro = []
    umbrales = umbrales_del_lugar(grupos, auditoria.vista) if ajuste and escena and grupos else (0., 0.)
    uniones = ajustes_de_union(grupos, pesos, escala) if ajuste else {}
    for pieza, lineas in grupos:
        nombre = pieza.nombre
        for linea in lineas:
            peso = pesos(nombre, linea)
            xy, ancho = perfilar(linea, gestos[nombre, linea.extra["nombre"]], peso,
                                 escala, volumenes[nombre], direccion_luz)
            if arco(xy)[-1] < .10:
                continue
            clave = crc32(f'{nombre}/{linea.extra["nombre"]}'.encode("utf-8"))
            z = float(np.median(auditoria.vista.a_camara(linea.P3)[:, 2])) if escena else 0.
            if ajuste and escena and detalle_omitido(nombre, linea, peso, arco(xy)[-1]*escala, z,
                                                    umbrales, salida, clave):
                if captura is not None:
                    captura["omitidos"].append((nombre, linea.extra["nombre"], z))
                continue
            if ajuste:
                xy, ancho = ajustar_perfil(linea, peso, xy, ancho, clave)
                id_linea = (nombre, linea.extra["nombre"])
                puntas = [uniones.get((*id_linea, extremo), 0.) for extremo in (0, 1)]
                xy, ancho = mover_puntas(xy, ancho, *puntas, escala)
                if captura is not None and any(puntas):
                    captura["puntas_modificadas"].append((*id_linea, *puntas))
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
                if captura is not None:
                    hasta = banda[1]
                    dentro_cuadro = ((xy[:, 0]*escala >= 0) & (xy[:, 0]*escala < salida)
                                     & (xy[:, 1]*escala >= banda[0]) & (xy[:, 1]*escala < hasta))
                    indices = np.flatnonzero(dentro_cuadro)
                    for trozo in np.split(indices, np.flatnonzero(np.diff(indices) != 1)+1):
                        if len(trozo) < 2:
                            continue
                        pantalla = xy[trozo]*escala-[0, banda[0]]
                        centros = profundidad_de_guia(pantalla/escala+[0, banda[0]/escala], linea,
                                                      auditoria.vista)
                        distancia = auditoria.vista.a_camara(centros)[:, 2]
                        captura["trazos"].append((pantalla, peso.detalle, distancia))
                mitad = max(len(ancho)//2, 1)
                centro_grosor = np.median(ancho[mitad//2:mitad+mitad//2+1])
                registro.append(dict(pieza=nombre, guia=linea.extra["nombre"], detalle=peso.detalle,
                                     grosor_min_px=float(ancho[dentro].min()*escala),
                                     grosor_max_px=float(ancho[dentro].max()*escala),
                                     pixeles_tinta=int(np.count_nonzero(en_cuadro)),
                                     puntas_relativas=(list((ancho[[0, -1]]/centro_grosor).astype(float))
                                                       if peso.detalle and not linea.cerrada else None)))
    return imagen, registro
