"""Regenera en CPU la comparación de T89 a partir de los tres modelos del catálogo."""
import argparse
from collections import defaultdict
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.dont_write_bytecode = True

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps
from scipy.ndimage import binary_erosion, distance_transform_edt
from scipy.spatial import ConvexHull

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CATALOGO = PROYECTO / "catalogo_objetos"
ESTUDIOS = PROYECTO.parents[1] / "investigacion/17_referencias_anime/estudios"
sys.path.insert(0, str(CATALOGO))

from generar import Vistas, torch
from taza.generar import Taza, director, v
from vistas_recamara import Entintador, plano_fijo
from ensambles import Caja
from profundidad import Guia, MallaVisible, vertices_caja
from trazo_linea_limpia import arco
from trazo_tinta_digital import pintar


REFERENCIAS = {
    "silla": ("G0256", "Kiki · imagen 006"),
    "mesa": ("G1129", "Porco Rosso · imagen 001"),
    "taza": ("G0339B", "Arrietty · imagen 039"),
}
ALTURAS = {"silla": 16, "mesa": 23, "taza": 24}
CAPTURA = 640


class CajaCatalogo(Caja):
    def __init__(self, pieza):
        # La caja conserva la posición y las dimensiones obtenidas del guion normal.
        self.pieza = pieza
        self.vertices = vertices_caja(pieza)


class ParteTaza:
    def __init__(self, taza, nombre, indice, malla, escala):
        self.taza, self.indice, self.escala = taza, indice, escala
        self.pieza = director.td.Pieza(nombre, "cilindro", 1, 1, 1)
        self.vertices = malla.vertices / escala
        self.triangulos = malla.triangulos / escala

    def guias(self, vista):
        for nombre, puntos, subtipo, cerrada in self.taza.guias(vista.ojo * self.escala)[self.indice]:
            yield Guia(puntos / self.escala, subtipo, nombre, cerrada)

    def solido(self, vista):
        return MallaVisible(self.triangulos, vista)


def piezas_y_escala(guion):
    if guion["id"] != "taza":
        modelo = Vistas(guion)
        return [CajaCatalogo(pieza) for pieza in modelo.objeto.piezas], modelo.escala
    taza = Taza.desde_guion(guion)
    escala = 44
    piezas = [ParteTaza(taza, nombre, i, malla, escala)
              for i, (nombre, malla) in enumerate(zip(("taza_cuerpo", "taza_asa"), taza.mallas(), strict=True))]
    return piezas, escala


def silueta(piezas, vista, lado):
    """Proyecta únicamente la geometría propia, incluidos los huecos visibles."""
    factor = 3
    mascara = Image.new("1", (lado * factor, lado * factor))
    dibujar = ImageDraw.Draw(mascara)
    for pieza in piezas:
        if isinstance(pieza, Caja):
            xy = vista.proyectar(pieza.vertices)
            poligonos = [xy[ConvexHull(xy).vertices]]
        else:
            poligonos = vista.proyectar(pieza.triangulos.reshape(-1, 3)).reshape(-1, 3, 2)
        for poligono in poligonos:
            dibujar.polygon([tuple(p) for p in poligono * factor], fill=1)
    masa = np.asarray(mascara)
    borde = masa ^ binary_erosion(masa)
    return distance_transform_edt(~borde) / factor, factor


def tipo_de_linea(objeto, linea, distancia, factor):
    etiqueta = linea.extra["nombre"]
    if objeto == "taza" and etiqueta in {"borde_interior", "fondo"}:
        return "detalle"
    xy = np.rint(linea.P * factor).astype(int).clip(0, distancia.shape[0] - 1)
    cerca = distancia[xy[:, 1], xy[:, 0]] <= 1.35
    return "contorno" if cerca.mean() >= .58 else "interior"


def sustituir_esquinas(grupos, tipos, vista, meta):
    """Redondea solo una unión superior donde confluyen dos aristas largas."""
    nuevos, redondeos, omitidas = [], [], []
    for pieza, lineas in grupos:
        if pieza.nombre != "respaldo":
            nuevos.append((pieza, lineas))
            continue
        extremos = defaultdict(list)
        for i, linea in enumerate(lineas):
            for j in (0, -1):
                extremos[tuple(np.round(linea.P3[j], 6))].append((i, j))
        techo = max(p[1] for p in extremos)
        cambio, curvas = {}, []
        for punto, union in extremos.items():
            if not np.isclose(punto[1], techo):
                continue
            largas, conectores = [], []
            for i, j in union:
                linea = lineas[i]
                largo = arco(linea.P)[-1]
                if tipos[id(linea)] == "contorno" and not linea.extra["cortes"] and largo >= 4 * meta:
                    largas.append((i, j))
                elif largo <= meta and not linea.extra["cortes"]:
                    conectores.append(i)
            if len(largas) != 2 or len(largas) + len(conectores) != len(union):
                continue
            pares = [(lineas[i], j) for i, j in largas]
            extremos_uv = np.array([l.P[1 if j == 0 else -2] - l.P[j] for l, j in pares])
            coseno = np.dot(*extremos_uv) / np.prod(np.linalg.norm(extremos_uv, axis=1))
            if not -.84 < coseno < .65:
                continue
            tangente = min(meta, *(.24 * arco(l.P)[-1] for l, _ in pares))
            puntas = []
            for i, j in largas:
                linea = cambio.get(i, lineas[i])
                mundo = linea.P3 if j == 0 else linea.P3[::-1]
                s = arco(vista.proyectar(mundo))
                q = np.array([np.interp(tangente, s, eje) for eje in mundo.T])
                recorte = np.vstack((q, mundo[s > tangente]))
                recorte = recorte if j == 0 else recorte[::-1]
                nueva = replace(linea, P3=recorte, P=vista.proyectar(recorte))
                tipos[id(nueva)] = tipos[id(linea)]
                cambio[i] = nueva
                puntas.append(q)
            u = np.linspace(0, 1, 17)[:, None]
            curva = (1-u)**2 * puntas[0] + 2*u*(1-u) * punto + u**2 * puntas[1]
            nueva = replace(pares[0][0], sub="silueta", P3=curva, P=vista.proyectar(curva),
                            extra={"nombre": f"remate_respaldo_{len(curvas)+1}", "cortes": []})
            curvas.append(nueva)
            tipos[id(nueva)] = "contorno"
            for i in conectores:
                omitidas.append(nombre_de_guia(pieza.nombre, lineas[i]))
                cambio[i] = None
            redondeos.append({"centro_px": vista.proyectar(np.array([punto]))[0].tolist(),
                               "recorte_tangente_px": tangente, "aristas": [l.extra["nombre"] for l, _ in pares]})
        nuevas = [cambio.get(i, linea) for i, linea in enumerate(lineas)]
        nuevos.append((pieza, [l for l in nuevas if l is not None] + curvas))
    return nuevos, redondeos, omitidas


def nombre_de_guia(pieza, linea):
    return f"{pieza}/{linea.extra['nombre']}"


def transformar(objeto, grupos, vista, tipos, ancho):
    """Aplica decisiones locales de T89 sin editar los sólidos ni la cámara."""
    nuevos, redondeos, omitidas = (sustituir_esquinas(grupos, tipos, vista, ancho * .0341)
                                   if objeto == "silla" else (grupos, [], []))
    atenuadas = [nombre_de_guia(pieza.nombre, linea) for pieza, lineas in nuevos
                 for linea in lineas if tipos[id(linea)] == "detalle"]
    return nuevos, {"omitidas": omitidas, "afinadas": atenuadas, "redondeos": redondeos}


def render(objeto, artista, guion, destino, base_sola):
    piezas, escala = piezas_y_escala(guion)
    vertices = np.vstack([pieza.vertices for pieza in piezas])
    giro, altura = guion["camara"]["giro_inicial"], ALTURAS[objeto]
    vista = v.Vista(vertices, giro, altura)
    campo = float(np.degrees(2 * np.arctan(v.LADO / (2 * vista.escala))))
    plano = plano_fijo(vista.ojo * escala, vista.pivote * escala, campo, (CAPTURA, CAPTURA))
    semilla = plano["semilla"] = guion["semilla"]
    medida = {"camara": {"giro": giro, "altura": altura, "campo": campo, "semilla": semilla}}
    img_variante = None

    def ambas(grupos, plan, boceto, auditoria, omisiones, pesos, volumenes, luz, lado, salida, profundidad, banda):
        nonlocal img_variante
        argumentos = (volumenes, luz, lado, salida, profundidad, banda)
        base, registro = pintar(grupos, plan, boceto, auditoria, omisiones, pesos, *argumentos)
        medida["guias_base"] = len(registro)
        if base_sola:
            return base, registro
        distancia, factor = silueta(piezas, auditoria.vista, lado)
        tipos = {id(l): tipo_de_linea(objeto, l, distancia, factor) for _, lineas in grupos for l in lineas}
        ancho = float(np.ptp(auditoria.vista.proyectar(vertices), axis=0)[0])
        nuevos, cambios = transformar(objeto, grupos, auditoria.vista, tipos, ancho)
        medida.update(cambios, ancho_guia_px=ancho)
        if cambios["redondeos"] or cambios["omitidas"]:
            plan, lado_mano = artista.pincel.planear_escena(artista.taller, nuevos, semilla)
            boceto, _ = artista.taller.dibujar(plan, lado_mano, semilla + 5000)
            artista.pincel.ajustar_dibujo(boceto, plan, lado_mano)

        interior = 1.60
        relacion = {"silla": 1.226, "mesa": 4/3, "taza": None}[objeto]

        def peso_propuesto(pieza, linea):
            tipo = tipos[id(linea)]
            peso_base = pesos(pieza, linea)
            if tipo == "detalle":
                return replace(peso_base, grosor=peso_base.grosor * .72, detalle=linea.extra["nombre"] == "fondo")
            if relacion is None:
                return peso_base
            return replace(peso_base, grosor=interior * (relacion if tipo == "contorno" else 1), detalle=False)

        img_variante, registro_var = pintar(nuevos, plan, boceto, auditoria, omisiones, peso_propuesto, *argumentos)
        pesos_propuesta = [{"pieza": pieza.nombre, "guia": l.extra["nombre"], "tipo": tipos[id(l)],
                            "grosor_nominal_px": peso_propuesto(pieza.nombre, l).grosor}
                           for pieza, lineas in nuevos for l in lineas]
        medida.update(guias_propuesta=len(registro_var), relacion_nominal=relacion,
                      cuenta_tipos={tipo: sum(p["tipo"] == tipo for p in pesos_propuesta)
                                    for tipo in ("contorno", "interior", "detalle")},
                      pesos_propuesta=pesos_propuesta)
        return base, registro

    base, datos = artista.dibujar(piezas, plano, True, escala=escala, pintor=ambas)
    base.save(destino / f"{objeto}_base.png")
    if img_variante is not None:
        img_variante.save(destino / f"{objeto}_propuesta.png")
        medida["comparaciones_visibilidad"] = datos["comparaciones"]
        medida["desacuerdos_visibilidad"] = datos["desacuerdos"]
        medida["pixeles_distintos"] = int(np.count_nonzero(np.asarray(base.convert("L")) !=
                                                          np.asarray(img_variante.convert("L"))))
    return medida


def comparable(imagen, propuesta, lado):
    """Encuadra el par con el mismo recorte y el mismo factor."""
    rect = ImageChops.darker(imagen.convert("L"), propuesta.convert("L")).point(lambda i: 255 if i < 212 else 0).getbbox()
    if rect is None:
        raise ValueError("El objeto quedó en blanco.")
    x0, y0, x1, y1 = rect
    marco = (x0-18, y0-18, x1+18, y1+18)
    return [ImageOps.contain(im.crop(marco), (lado, lado), Image.Resampling.LANCZOS)
            for im in (imagen, propuesta)]


def lamina(destino, con_referencias, medidas):
    ancho, margen, columna, fila = (1480 if con_referencias else 1040), 48, 440, 327
    hoja = Image.new("L", (ancho, 1370), 250)
    d = ImageDraw.Draw(hoja)
    fuente = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    titulo = ImageFont.truetype(str(fuente / "segoeuib.ttf"), 40)
    medio = ImageFont.truetype(str(fuente / "segoeuib.ttf"), 23)
    texto = ImageFont.truetype(str(fuente / "segoeui.ttf"), 18)
    d.text((margen, 26), "Tres objetos, dos pasadas de línea", font=titulo, fill=26)
    d.text((margen, 82), "La cámara y el modelo 3D son los mismos en cada par" +
           (" · Copia privada de estudio" if con_referencias else ""), font=texto, fill=78)
    encabezados = ["Línea v2", "Propuesta T89"]
    if con_referencias:
        encabezados.append("Referencia de estudio")
    for i, encabezado in enumerate(encabezados):
        d.text((margen+361+i*columna, 133), encabezado, anchor="mt", font=medio, fill=26)
    notas = {
        "silla": ["Contorno 1,23×"],
        "mesa": ["Contorno 1,33×"],
        "taza": ["Borde interior más fino"],
    }
    for i, (objeto, (referencia, obra)) in enumerate(REFERENCIAS.items()):
        y = 165 + fila*i + (160 if i else 0)
        d.line((margen, y, ancho-margen, y), fill=190, width=1)
        d.text((margen, y+17), objeto.capitalize(), font=medio, fill=26)
        for j, nota in enumerate(notas[objeto]):
            d.text((margen, y+53+j*25), nota, font=texto, fill=70)
        with (Image.open(destino / f"{objeto}_base.png") as base,
              Image.open(destino / f"{objeto}_propuesta.png") as propuesta):
            vistas = comparable(base, propuesta, 304)
            if objeto == "silla" and medidas[objeto]["redondeos"]:
                u, w = (round(x * CAPTURA/v.LADO) for x in medidas[objeto]["redondeos"][0]["centro_px"])
                caja = (u-65, w-17, u+39, w+36)
                acercamientos = [im.crop(caja).resize((208, 106), Image.Resampling.LANCZOS)
                                 for im in (base, propuesta)]
        for j, imagen in enumerate(vistas):
            x = margen+361+j*columna
            hoja.paste(imagen.convert("L"), (x-imagen.width//2, y+11+(304-imagen.height)//2))
        if con_referencias:
            with Image.open(ESTUDIOS / objeto / referencia / "recorte.png") as im:
                recorte = ImageOps.contain(im.convert("L"), (300, 252), Image.Resampling.LANCZOS)
            x = margen+361+2*columna
            hoja.paste(recorte, (x-recorte.width//2, y+12+(252-recorte.height)//2))
            d.text((x, y+275), f"{obra} · {referencia}", anchor="mt", font=texto, fill=70)
    if medidas["silla"]["redondeos"]:
        y = 165 + fila
        d.text((margen, y+29), "Esquina del respaldo", font=texto, fill=70)
        d.text((margen, y+56), "Ampliación 2×", font=texto, fill=70)
        for j, imagen in enumerate(acercamientos):
            x = margen+361+j*columna
            hoja.paste(imagen.convert("L"), (x-imagen.width//2, y+10))
    d.text((margen, 1327), "Propuesta para revisión · Los grosores indicados son valores de pincel.", font=texto, fill=78)
    if con_referencias:
        hoja.save(ESTUDIOS / "lamina_propuesta_T89_privada.png")
    else:
        hoja.save(destino / "lamina.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-silla", action="store_true", help="Guarda solo la línea v2 de la silla.")
    args = parser.parse_args()
    torch.set_num_threads(4)
    artista = Entintador()
    objetos = ("silla",) if args.base_silla else REFERENCIAS
    rutas = {objeto: CATALOGO / objeto / "guion.json" for objeto in objetos}
    huellas = {objeto: sha256(ruta.read_bytes()).hexdigest() for objeto, ruta in rutas.items()}
    resultados = {}
    for objeto, ruta in rutas.items():
        guion = json.loads(ruta.read_text(encoding="utf-8"))
        resultados[objeto] = render(objeto, artista, guion, AQUI, args.base_silla)
        print(f"{objeto}: {resultados[objeto]['guias_base']} guías entintadas en la base", flush=True)
    if args.base_silla:
        return
    for objeto, ruta in rutas.items():
        if sha256(ruta.read_bytes()).hexdigest() != huellas[objeto]:
            raise ValueError(f"El guion de {objeto} cambió durante la prueba.")
        resultados[objeto]["sha256_guion"] = huellas[objeto]
    lamina(AQUI, con_referencias=False, medidas=resultados)
    lamina(AQUI, con_referencias=True, medidas=resultados)
    (AQUI / "medidas.json").write_text(json.dumps(resultados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
