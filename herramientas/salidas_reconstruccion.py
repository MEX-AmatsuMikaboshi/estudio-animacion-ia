"""Láminas, vuelta en video y comparación de una silla reconstruida (CPU).

Uso: python -I -B herramientas/salidas_reconstruccion.py G0256

Privado (con píxeles de la referencia): investigacion/17_referencias_anime/estudios/reconstruccion/<id>/
Público (solo nuestros dibujos y medidas): proyectos/02_trazo_natural/estudio_referencias/reconstruccion_v1/<id>/
"""
import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import torch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reconstruir_silla as R

CATALOGO = R.RAIZ / "proyectos" / "02_trazo_natural" / "catalogo_objetos"
NOMBRES = {
    "G0256": ("Silla de Kiki", "Kiki · imagen 006"),
    "G0254": ("Silla blanca de Kiki", "Kiki · imagen 004"),
    "G0319": ("Silla de Arrietty", "Arrietty · imagen 019"),
    "G1129": ("Mesa de Porco Rosso", "Porco Rosso · imagen 001"),
}


def referencia(ident):
    refs = json.loads((R.RAIZ / "proyectos/02_trazo_natural/estudio_referencias/medidor_v1/referencias.json")
                      .read_text(encoding="utf-8"))
    return next(r for r in refs if r["id"] == ident)


def azimut(modelo):
    """Giro de órbita que mira la silla desde donde estaba la cámara de la imagen."""
    with torch.no_grad():
        c = modelo.c()
    return -math.degrees(math.atan2(float(c["cx"]), float(c["cz"])))
FUENTE = "C:/Windows/Fonts/segoeui.ttf"
FUENTE_B = "C:/Windows/Fonts/segoeuib.ttf"


def letra(t, negrita=False):
    try:
        return ImageFont.truetype(FUENTE_B if negrita else FUENTE, t)
    except OSError:
        return ImageFont.load_default()


def cam_np(modelo, escala=1.0, origen=(0, 0), centro=(960.0, 519.0)):
    with torch.no_grad():
        C, der, arr, fwd, f = R.base_camara(modelo.c())
    return (C.numpy(), der.numpy(), arr.numpy(), fwd.numpy(), float(f) * escala), \
        ((centro[0] - origen[0]) * escala, (centro[1] - origen[1]) * escala)


def geom_modelo(modelo):
    g, _ = R.piezas_np(modelo)
    return g


def vista(geom, giro, altura, tam=(640, 860), distancia=3300, objetivo=(0, 470, 0), focal=1950, grueso=2,
          color=(35, 35, 35), lienzo=None, extras=()):
    cam = R.camara_orbita(giro, altura, distancia, objetivo, focal)
    return R.dibujar_lineas(geom, cam, tam, grueso=grueso, color=color, lienzo=lienzo, extras=extras)


def titulo(im, texto, sub=None):
    d = ImageDraw.Draw(im)
    d.text((16, 10), texto, fill=(20, 20, 20), font=letra(24, True))
    if sub:
        d.text((16, 42), sub, fill=(90, 90, 90), font=letra(17))
    return im


def pegar(fila, separacion=12, fondo=(246, 245, 242)):
    w = sum(i.width for i in fila) + separacion * (len(fila) + 1)
    h = max(i.height for i in fila) + 2 * separacion
    hoja = Image.new("RGB", (w, h), fondo)
    x = separacion
    for i in fila:
        hoja.paste(i, (x, separacion))
        x += i.width + separacion
    return hoja


def apilar(filas, separacion=0, fondo=(246, 245, 242)):
    w = max(f.width for f in filas)
    h = sum(f.height for f in filas) + separacion * (len(filas) - 1)
    hoja = Image.new("RGB", (w, h), fondo)
    y = 0
    for f in filas:
        hoja.paste(f, (0, y))
        y += f.height + separacion
    return hoja


def marco(im, borde=(215, 213, 208)):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width - 1, im.height - 1], outline=borde, width=1)
    return im


def lamina_privada(ident, modelo, info, anot, priv, extras):
    imagen = Image.open(R.RAIZ / anot["imagen"]).convert("RGB")
    centro_img = (imagen.width / 2, imagen.height / 2)
    x0, y0, x1, y1 = referencia(ident)["rectangulo"]
    m = 0.08 * max(x1 - x0, y1 - y0)
    region = tuple(int(v) for v in (max(x0 - m, 0), max(y0 - m, 0), min(x1 + m, imagen.width), min(y1 + m, imagen.height)))
    x0, y0, x1, y1 = region
    k = max(1, round(1000 / (y1 - y0)))
    tam = ((x1 - x0) * k, (y1 - y0) * k)
    recorte = imagen.crop(region).resize(tam, Image.LANCZOS)
    encima = R.superponer(modelo, imagen, region, k, centro_img, None, ocultas=False, grueso=2.2)
    cam, centro = cam_np(modelo, k, (x0, y0), centro_img)
    g = geom_modelo(modelo)
    propio = R.dibujar_lineas(g, cam, tam, centro_px=centro, grueso=2, extras=extras)
    giro = azimut(modelo)
    otro = vista(g, giro + 180, 10, tam=tam, focal=1700 * tam[1] / 1080, extras=extras)
    nombre, sub = NOMBRES.get(ident, (ident, ""))
    paneles = []
    for im, t, s_ in ((recorte, "Dibujo de Ghibli", sub),
                      (encima, "Nuestro modelo encima", "aristas visibles en azul"),
                      (propio, "El modelo solo", "misma cámara, dibujado por nosotros"),
                      (otro, "El lado que no se ve", "del otro lado; sale por simetría")):
        cab = Image.new("RGB", (im.width, 74), (255, 255, 255))
        titulo(cab, t, s_)
        paneles.append(marco(apilar([cab, im])))
    hoja = pegar(paneles)
    pie = Image.new("RGB", (hoja.width, 120), (246, 245, 242))
    d = ImageDraw.Draw(pie)
    aj = info["ajuste"]
    t = aj["tinta"]
    borde = "tinta" if referencia(ident).get("tipo", "linea") == "linea" else "frontera de color"
    d.text((16, 8), f"{ident} · {nombre} · {info['obra']} · reconstrucción v1", fill=(20, 20, 20), font=letra(24, True))
    d.text((16, 44), (f"Marcas: error medio {aj['rms_marcas_px']} px · Líneas del modelo a ≤2 px de la {borde}: "
                      f"{100 * t['cerca_2px']:.0f} % (mediana {t['mediana_px']:.1f} px) · {borde.capitalize()} explicada: "
                      f"{100 * t['tinta_explicada']:.0f} %"), fill=(60, 60, 60), font=letra(18))
    d.text((16, 74), info["escala"].replace("[SUPUESTO] ", "Escala supuesta: ") + ". Estudio privado; no se publica. " + info["fuente"],
           fill=(110, 110, 110), font=letra(16))
    apilar([hoja, pie]).save(priv / "lamina.png")


def medidas_catalogo(guion):
    piezas = {p["nombre"]: p for p in guion["parametros"]["piezas"]}
    asiento = piezas["asiento"]
    alto_asiento = asiento["en"][1] + asiento["tam"][1]
    alto_total = max(p["en"][1] + p["tam"][1] for p in piezas.values())
    patas = [p for n, p in piezas.items() if n.startswith("pata")]
    pata = min(min(p["tam"][0], p["tam"][2]) for p in patas) if patas else None
    return dict(alto_asiento=alto_asiento, alto_total=alto_total, ancho=asiento["tam"][0],
                fondo=asiento["tam"][2], grueso_asiento=asiento["tam"][1], pata=pata, inclinacion=0.0)


def comparacion(info, g_kiki, pub, nombre_silla="Silla de Kiki", giro=-37, extras=()):
    m = info["medidas"]
    lf = info["lectura_facil"]
    kiki = dict(alto_asiento=lf["alto_asiento_mm"], alto_total=lf["alto_total_mm"], ancho=lf["ancho_asiento_mm"],
                fondo=lf["fondo_asiento_mm"], grueso_asiento=m["ts"]["valor"],
                pata=min(m["lb_x"]["valor"], m["lb_z"]["valor"], m["lf_x"]["valor"], m["lf_z"]["valor"]),
                inclinacion=lf["respaldo_inclinacion_grados"])
    nuestras = {}
    geoms = {}
    for nombre, carpeta in (("Nuestra silla", "silla"), ("Nuestra silla de barrotes", "silla_barrotes")):
        guion = json.loads((CATALOGO / carpeta / "guion.json").read_text(encoding="utf-8"))
        nuestras[nombre] = medidas_catalogo(guion)
        geoms[nombre] = R.geometria_catalogo(guion)
    # dibujos a la misma escala y con las mismas cámaras
    vistas_ = ((giro, 6, "Como en Ghibli"), (150, 8, "De frente"), (-90, 3, "De lado"))
    filas = []
    for nombre, g, color in ((f"{nombre_silla} (reconstruida)", g_kiki, (25, 95, 150)),
                             ("Nuestra silla", geoms["Nuestra silla"], (40, 40, 40)),
                             ("Nuestra silla de barrotes", geoms["Nuestra silla de barrotes"], (40, 40, 40))):
        celdas = []
        for giro, alt, t in vistas_:
            im = vista(g, giro, alt, tam=(420, 560), focal=1250, color=color, extras=extras if color != (40, 40, 40) else ())
            cab = Image.new("RGB", (420, 40), (255, 255, 255))
            ImageDraw.Draw(cab).text((12, 8), t, fill=(90, 90, 90), font=letra(18))
            celdas.append(marco(apilar([cab, im])))
        nom = Image.new("RGB", (220, celdas[0].height), (246, 245, 242))
        dd = ImageDraw.Draw(nom)
        y = 20
        for parte in nombre.replace(" de ", "\nde ").replace(" (", "\n(").split("\n"):
            dd.text((14, y), parte, fill=color, font=letra(22, True))
            y += 32
        filas.append(pegar([nom] + celdas))
    dibujo = apilar(filas)

    # tabla de proporciones (todo dividido entre el alto del asiento, para comparar justo)
    renglones = [("Alto del asiento", "alto_asiento", "mm"), ("Alto total", "alto_total", "mm"),
                 ("Ancho del asiento", "ancho", "mm"), ("Fondo del asiento", "fondo", "mm"),
                 ("Grueso del asiento", "grueso_asiento", "mm"), ("Grueso de pata (lo más delgado)", "pata", "mm"),
                 ("Respaldo inclinado hacia atrás", "inclinacion", "°")]
    tabla = Image.new("RGB", (dibujo.width, 70 + 44 * (len(renglones) + 1)), (255, 255, 255))
    d = ImageDraw.Draw(tabla)
    d.text((16, 12), "Medidas (escala: asiento de Ghibli a 45 cm, supuesto)  ·  entre paréntesis: proporción respecto al alto del asiento",
           fill=(20, 20, 20), font=letra(20, True))
    cols = [16, 470, 800, 1130]
    y = 60
    for x, t in zip(cols, ("", nombre_silla, "Nuestra silla", "Nuestra silla de barrotes")):
        d.text((x, y), t, fill=(60, 60, 60), font=letra(19, True))
    y += 44
    for nombre_r, clave, unidad in renglones:
        d.text((cols[0], y), nombre_r, fill=(30, 30, 30), font=letra(19))
        for x, med in zip(cols[1:], (kiki, nuestras["Nuestra silla"], nuestras["Nuestra silla de barrotes"])):
            v = med[clave]
            if v is None:
                txt = "—"
            elif unidad == "°":
                txt = f"{v:.0f}°"
            else:
                txt = f"{v:.0f} mm  ({v / med['alto_asiento']:.2f})"
            d.text((x, y), txt, fill=(25, 95, 150) if x == cols[1] else (40, 40, 40), font=letra(19))
        y += 44
    apilar([dibujo, tabla]).save(pub / "comparacion.png")
    return kiki, nuestras


def comparacion_mesa(info, g_ref, pub, nombre_mesa, giro=30):
    m = info["medidas"]
    lf = info["lectura_facil"]
    ref = dict(alto=lf["alto_tablero_mm"], ancho=lf["ancho_tablero_mm"], fondo=lf["fondo_tablero_mm"],
               grueso=m["ts"]["valor"], pata=min(m["lb_x"]["valor"], m["lf_x"]["valor"]),
               faldon=m["ha"]["valor"], vuelo=m["s_ox"]["valor"])
    guion = json.loads((CATALOGO / "mesa" / "guion.json").read_text(encoding="utf-8"))
    piezas = {p["nombre"]: p for p in guion["parametros"]["piezas"]}
    t = piezas["tablero"]
    patas = [p for n, p in piezas.items() if n.startswith("pata")]
    pata = min(min(p["tam"][0], p["tam"][2]) for p in patas)
    xs = [p["en"][0] for p in patas]
    nuestra = dict(alto=t["en"][1] + t["tam"][1], ancho=t["tam"][0], fondo=t["tam"][2], grueso=t["tam"][1],
                   pata=pata, faldon=0.0, vuelo=(t["tam"][0] - (max(xs) - min(xs) + pata)) / 2)
    g_nuestra = R.geometria_catalogo(guion)
    vistas_ = ((giro, 6, "Como en Ghibli"), (25, 28, "Desde arriba"), (90, 4, "De lado"))
    filas = []
    for nombre, g, color in ((f"{nombre_mesa} (reconstruida)", g_ref, (25, 95, 150)),
                             ("Nuestra mesa", g_nuestra, (40, 40, 40))):
        celdas = []
        for gi, alt, tt in vistas_:
            im = vista(g, gi, alt, tam=(520, 440), distancia=4300, objetivo=(0, 370, 0), focal=1250, color=color)
            cab = Image.new("RGB", (520, 40), (255, 255, 255))
            ImageDraw.Draw(cab).text((12, 8), tt, fill=(90, 90, 90), font=letra(18))
            celdas.append(marco(apilar([cab, im])))
        nom = Image.new("RGB", (220, celdas[0].height), (246, 245, 242))
        dd = ImageDraw.Draw(nom)
        y = 20
        for parte in nombre.replace(" de ", "\nde ").replace(" (", "\n(").split("\n"):
            dd.text((14, y), parte, fill=color, font=letra(22, True))
            y += 32
        filas.append(pegar([nom] + celdas))
    dibujo = apilar(filas)
    renglones = [("Alto", "alto"), ("Ancho del tablero", "ancho"), ("Fondo del tablero", "fondo"),
                 ("Grueso del tablero", "grueso"), ("Grueso de pata", "pata"), ("Alto del faldón", "faldon"),
                 ("Vuelo del tablero a los lados", "vuelo")]
    tabla = Image.new("RGB", (dibujo.width, 70 + 44 * (len(renglones) + 1)), (255, 255, 255))
    d = ImageDraw.Draw(tabla)
    d.text((16, 12), "Medidas (escala: tablero de Ghibli a 72 cm, supuesto)  ·  entre paréntesis: proporción respecto al alto",
           fill=(20, 20, 20), font=letra(20, True))
    cols = [16, 520, 900]
    y = 60
    for x, tt in zip(cols, ("", nombre_mesa, "Nuestra mesa")):
        d.text((x, y), tt, fill=(60, 60, 60), font=letra(19, True))
    y += 44
    for nombre_r, clave in renglones:
        d.text((cols[0], y), nombre_r, fill=(30, 30, 30), font=letra(19))
        for x, med in zip(cols[1:], (ref, nuestra)):
            v = med[clave]
            d.text((x, y), f"{v:.0f} mm  ({v / med['alto']:.2f})", fill=(25, 95, 150) if x == cols[1] else (40, 40, 40),
                   font=letra(19))
        y += 44
    apilar([dibujo, tabla]).save(pub / "comparacion.png")
    return ref, {"Nuestra mesa": nuestra}


def hoja_y_vuelta(g, pub, nombre_silla="Silla de Kiki", giro0=-37, extras=(), objetivo=(0, 470, 0), distancia=3300):
    celdas = []
    for giro, alt in ((round(giro0), 5), (0, 5), (60, 5), (150, 8), (-90, 3), (90, 3), (round(giro0), 35), (150, 40)):
        im = vista(g, giro, alt, tam=(380, 500), focal=1150, extras=extras, objetivo=objetivo, distancia=distancia)
        cab = Image.new("RGB", (380, 36), (255, 255, 255))
        ImageDraw.Draw(cab).text((10, 6), f"Giro {giro}° · altura {alt}°", fill=(90, 90, 90), font=letra(17))
        celdas.append(marco(apilar([cab, im])))
    hoja = apilar([pegar(celdas[:4]), pegar(celdas[4:])])
    cab = Image.new("RGB", (hoja.width, 60), (246, 245, 242))
    titulo(cab, f"{nombre_silla} · reconstrucción 3D · 8 vistas (dibujo nuestro, sin píxeles de Ghibli)")
    apilar([cab, hoja]).save(pub / "hoja_vistas.png")
    cuadros = []
    for i in range(120):
        giro = giro0 + 3 * i
        alt = 6 + 10 * math.sin(math.radians(3 * i))
        cuadros.append(vista(g, giro, alt, tam=(640, 760), focal=1500, extras=extras, objetivo=objetivo,
                             distancia=distancia))
    R.video(cuadros, pub / "vuelta.mp4", fps=24)


def principal(ident):
    priv = R.PRIVADO / ident
    pub = R.PUBLICO / ident
    info = json.loads((pub / "modelo.json").read_text(encoding="utf-8"))
    anot = json.loads((priv / "anotaciones.json").read_text(encoding="utf-8"))
    d = torch.load(priv / "modelo.pt")
    modelo = R.Modelo(d["p"], d["c"], d.get("diseno"))
    imagen = Image.open(R.RAIZ / anot["imagen"])
    extras = R.levantar_calado(modelo, anot, (imagen.width / 2, imagen.height / 2))
    g = geom_modelo(modelo)
    nombre = NOMBRES.get(ident, (ident, ""))[0]
    giro = azimut(modelo)
    lamina_privada(ident, modelo, info, anot, priv, extras)
    print("lámina privada", flush=True)
    es_mesa = info.get("objeto") == "mesa"
    if es_mesa:
        kiki, nuestras = comparacion_mesa(info, g, pub, nombre, giro)
    else:
        kiki, nuestras = comparacion(info, g, pub, nombre, giro, extras)
    (pub / "comparacion.json").write_text(json.dumps(dict(referencia=kiki, nuestras=nuestras), ensure_ascii=False,
                                                     indent=1), encoding="utf-8")
    print("comparación", flush=True)
    if es_mesa:
        hoja_y_vuelta(g, pub, nombre, giro, extras, objetivo=(0, 360, 0), distancia=3000)
    else:
        hoja_y_vuelta(g, pub, nombre, giro, extras)
    print("hoja y vuelta", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    principal(ap.parse_args().id)


def dice(m):
    if m["estado"] == "medido":
        return "sí"
    if m["estado"] == "supuesto":
        return f"**no**: [SUPUESTO] {m.get('supuesto_de', '')}"
    return "**poco** (lo completa una suposición suave)"


def tabla_medidas(info):
    filas = ["| Parte | Medida | Valor | Error típico | ¿Lo dice el dibujo? |", "|---|---|---:|---:|---|"]
    for n, m in info["medidas"].items():
        u = f" {m['unidad']}" if m["unidad"] else ""
        filas.append(f"| {m['grupo']} | {m['que_es']} | {m['valor']}{u} | ±{m['error_tipico']}{u} | "
                     f"{dice(m)} |")
    return "\n".join(filas)
