"""Láminas de comparación y rincón de sala (encargo 34). Lo llama generar.py al final."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import modelos
import motor
from vistas_comunes import NOMBRES_VISTA, VISTAS, Camara

AQUI = Path(__file__).resolve().parent
OBJETOS = {"sofa": "Sofá", "mesa_centro": "Mesa de\ncentro", "mesa": "Mesa de\ncomedor", "estufa": "Estufa"}
FUENTE = "C:/Windows/Fonts/segoeui.ttf"
FUENTE_B = "C:/Windows/Fonts/segoeuib.ttf"


def fuente(t, negrita=False):
    try:
        return ImageFont.truetype(FUENTE_B if negrita else FUENTE, t)
    except OSError:
        return ImageFont.load_default()


def antes(obj, clave):
    """La vista vieja, en el mismo cuadro que la nueva (mismo ángulo y escala; el centro se corre
    igual que el de la nueva si el cuadro es más alto)."""
    from generar import LADO, MARCO
    alto, mover = MARCO[obj]
    vieja = Image.open(AQUI / obj / "anterior" / f"{clave}.png").convert("L")
    lienzo = Image.new("L", (LADO, alto), 255)
    lienzo.paste(vieja, (0, (alto - LADO) // 2 + mover))
    return lienzo


def despues(obj, clave):
    return Image.open(AQUI / obj / f"{clave}.png").convert("L")


def caja_union(imgs, margen=40):
    cajas = []
    for im in imgs:
        a = np.asarray(im)
        f = np.nonzero((a < 235).any(1))[0]
        c = np.nonzero((a < 235).any(0))[0]
        if len(f):
            cajas.append((c[0], f[0], c[-1], f[-1]))
    x0 = max(0, min(b[0] for b in cajas) - margen)
    y0 = max(0, min(b[1] for b in cajas) - margen)
    x1 = min(imgs[0].width, max(b[2] for b in cajas) + margen)
    y1 = min(imgs[0].height, max(b[3] for b in cajas) + margen)
    return x0, y0, x1, y1


def encajar(im, ancho, alto):
    im = im.copy()
    im.thumbnail((ancho, alto), Image.LANCZOS)
    fondo = Image.new("L", (ancho, alto), 255)
    fondo.paste(im, ((ancho - im.width) // 2, (alto - im.height) // 2))
    return fondo


def lamina_antes_despues():
    col, fila, rot, cab = 1000, 760, 300, 150
    W = rot + 2 * col + 40
    H = cab + 4 * fila + 90
    hoja = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(hoja)
    d.text((40, 30), "Antes y después · mismo ángulo y mismo tamaño", font=fuente(54, True), fill=20)
    d.text((40, 98), "Izquierda: el catálogo actual. Derecha: la versión nueva (solo línea, sin color).",
           font=fuente(32), fill=70)
    d.text((rot + col // 2 - 60, cab - 10), "ANTES", font=fuente(34, True), fill=90)
    d.text((rot + col + col // 2 - 85, cab - 10), "DESPUÉS", font=fuente(34, True), fill=20)
    for i, (obj, nombre) in enumerate(OBJETOS.items()):
        y = cab + 40 + i * fila
        a, b = antes(obj, "ojos_34"), despues(obj, "ojos_34")
        caja = caja_union([a, b])
        d.multiline_text((40, y + fila // 2 - 110), nombre, font=fuente(44, True), fill=20, spacing=4)
        d.text((40, y + fila // 2 + 20), "3/4 a la altura\nde los ojos", font=fuente(28), fill=90)
        hoja.paste(encajar(a.crop(caja), col - 30, fila - 30), (rot, y))
        hoja.paste(encajar(b.crop(caja), col - 30, fila - 30), (rot + col, y))
        d.line([(rot + col - 10, y + 20), (rot + col - 10, y + fila - 40)], fill=200, width=3)
        if i:
            d.line([(40, y - 10), (W - 40, y - 10)], fill=215, width=2)
    hoja.save(AQUI / "lamina_antes_despues.png")


def comparacion(obj):
    claves = list(VISTAS[obj])
    col, fila, cab = 760, 640, 120
    W = 220 + 3 * col
    H = cab + 2 * fila + 30
    hoja = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(hoja)
    d.text((30, 25), f"{OBJETOS[obj].replace(chr(10), ' ')} · las tres vistas, antes y después",
           font=fuente(44, True), fill=20)
    for j, clave in enumerate(claves):
        a, b = antes(obj, clave), despues(obj, clave)
        caja = caja_union([a, b])
        x = 220 + j * col
        d.text((x + 20, cab - 40), NOMBRES_VISTA[clave], font=fuente(28, True), fill=60)
        hoja.paste(encajar(a.crop(caja), col - 20, fila - 20), (x, cab))
        hoja.paste(encajar(b.crop(caja), col - 20, fila - 20), (x, cab + fila))
    d.text((30, cab + fila // 2 - 20), "ANTES", font=fuente(36, True), fill=110)
    d.text((30, cab + fila + fila // 2 - 20), "DESPUÉS", font=fuente(36, True), fill=20)
    d.line([(30, cab + fila - 5), (W - 30, cab + fila - 5)], fill=210, width=2)
    hoja.save(AQUI / obj / "comparacion.png")


def versiones(obj):
    """Las correcciones en orden, a la altura de los ojos."""
    rutas = sorted((AQUI / obj / "versiones").glob("v*_ojos_34.png"))
    imgs = [antes(obj, "ojos_34")] + [Image.open(r).convert("L") for r in rutas]
    nombres = ["catálogo"] + [r.name.split("_")[0] for r in rutas]
    caja = caja_union(imgs)
    col, fila = 700, 560
    hoja = Image.new("L", (col * len(imgs), fila + 80), 255)
    d = ImageDraw.Draw(hoja)
    for k, (im, n) in enumerate(zip(imgs, nombres)):
        hoja.paste(encajar(im.crop(caja), col - 20, fila - 10), (k * col, 70))
        d.text((k * col + 20, 15), n, font=fuente(36, True), fill=30)
    hoja.save(AQUI / obj / "versiones" / "correcciones.png")


# ----------------------------------------------------------------------------- sala

def sala(v_sofa=3, v_mesa=3):
    """Rincón de sala: el sofá contra la pared y la mesa de centro enfrente, un poco chueca."""
    partes = []
    for p in modelos.sofa(v_sofa):
        p.nombre = "sofa_" + p.nombre
        partes.append(p.transformar(None, (0, 0, 0)))
    for p in modelos.mesa_centro(v_mesa):
        p.nombre = "mc_" + p.nombre
        # la mesa se movió de su lugar: 5° girada y corrida hacia la izquierda [causa: uso]
        partes.append(p.transformar(motor.rot_y(-5), (-90, 0, -900)))
    # cuarto: piso, dos paredes y zoclo; líneas finas porque son fondo
    pared_z = 520
    piso = motor.caja("cuarto_piso", (-5000, -20, -4000), (1500, 0, pared_z), fondo=True, peso=.6)
    pared = motor.caja("cuarto_pared", (-5000, 0, pared_z), (1500, 2600, pared_z + 20), fondo=True, peso=.6)
    # la pared de la derecha tapaba el brazo del sofá desde esta cámara: solo pared del fondo y piso
    zoclo = motor.caja("cuarto_zoclo", (-5000, 0, pared_z - 12), (3000, 80, pared_z), fondo=True, peso=.7)
    pared.V[:, 0] = np.where(pared.V[:, 0] > 0, 3000, pared.V[:, 0])
    for l in pared.lineas:
        l.P[:, 0] = np.where(l.P[:, 0] > 0, 3000, l.P[:, 0])
    piso.V[:, 0] = np.where(piso.V[:, 0] > 0, 3000, piso.V[:, 0])
    for l in piso.lineas:
        l.P[:, 0] = np.where(l.P[:, 0] > 0, 3000, l.P[:, 0])
    # una ventana en la pared del fondo, a la izquierda: marco de madera y repisa (fondo, línea fina)
    ventana = motor.caja("cuarto_ventana", (-2350, 850, pared_z - 25), (-1250, 1650, pared_z), fondo=True, peso=.7)
    ventana.lineas.append(motor.Linea(np.array([(-1800, 880, pared_z - 25.5), (-1800, 1620, pared_z - 25.5)]),
                                      "costura", .9, False, N1=(0, 0, -1)))
    C = motor.rect_redondo(1040, 740, 0.0)
    P = np.stack([C[:, 0] - 1800, C[:, 1] + 1250, np.full(len(C), pared_z - 25.5)], 1)
    ventana.lineas.append(motor.Linea(np.vstack([P, P[:1]]), "costura", .9, False, N1=(0, 0, -1), cerrada=True))
    repisa = motor.caja("cuarto_repisa", (-2400, 820, pared_z - 70), (-1200, 850, pared_z), fondo=True, peso=.7)
    partes += [ventana, repisa]
    # tapete bajo la mesa: tela gruesa con una franja tejida (una línea paralela a la orilla)
    tap = motor.caja("tapete", (-800, 0, -1250), (650, 8, -420), peso=.9, sin_base=True)
    C = motor.rect_redondo(1450 - 120, 830 - 120, 0.0)
    P = np.stack([C[:, 0] - 75, np.full(len(C), 8.5), C[:, 1] - 835], 1)
    tap.lineas.append(motor.Linea(np.vstack([P, P[:1]]), "costura", .9, False, N1=(0, 1, 0), cerrada=True))
    tap.transformar(motor.rot_y(-3), (0, 0, 0))
    partes += [piso, pared, zoclo, tap]
    cam = Camara((-350, 650, -350), 1450, 22, 16, 1920, alto=1080, mover=(-60, 10))
    contactos = tuple("sofa_" + c for c in modelos.CONTACTOS["sofa"])
    img, datos = motor.dibujar(partes, cam, grosor=.95, contactos=contactos)
    img.save(AQUI / "sala.png")
    return datos


def todas():
    for obj in OBJETOS:
        if (AQUI / obj / "ojos_34.png").exists():
            comparacion(obj)
            versiones(obj)
    if all((AQUI / o / "ojos_34.png").exists() for o in OBJETOS):
        lamina_antes_despues()
    datos = sala()
    (AQUI / "registro_sala.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    print("láminas y sala listas", datos, flush=True)
