"""Referencia independiente, comprobación de video e imágenes de estudio de T27."""
import json
import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from trazo_director_v5 import td

AQUI = Path(__file__).resolve().parent
GOLPES = (14, 38, 56, 70)
ESTIRADOS = {12, 16, 36, 40, 54, 58, 68}


def centro_referencia(n, variante):
    # Parábolas evaluadas en cuadros, con los ceros y las cimas del criterio.
    if n <= 14:
        alto = Fraction(14 ** 2 - n ** 2, 288)
    elif n <= 38:
        alto = Fraction(12 ** 2 - (n - 26) ** 2, 288)
    elif n <= 56:
        alto = Fraction(9 ** 2 - (n - 47) ** 2, 288)
    else:
        alto = Fraction(7 ** 2 - (n - 63) ** 2, 288)
    vertical = Fraction(1, 2)
    if variante == "B":
        vertical = Fraction(46, 100) if n in GOLPES else Fraction(54, 100) if n in ESTIRADOS else vertical
    return np.array([float(Fraction(2 * n - 70, 32)), float(alto + vertical), 0.])


def area_proyectada(centro, radios, vista):
    """Área de la cónica proyectada por el cuadrático dual, sin muestrear su contorno."""
    c = vista.a_camara(centro[None])[0]
    ejes = vista.a_camara(np.eye(3) + centro) - c
    q_dual = ejes.T @ np.diag(radios ** 2) @ ejes - np.outer(c, c)
    q = np.linalg.inv(q_dual)
    a, b = q[:2, :2], q[:2, 2]
    minimo = q[2, 2] - b @ np.linalg.solve(a, b)
    return float(np.pi / np.sqrt(np.linalg.det(a / -minimo)))


def rayos_libres(puntos, ojo, centro, radios):
    """Intersección de cada rayo con el elipsoide y el plano del suelo."""
    v = puntos - ojo
    o = ojo - centro
    m = np.diag(1 / radios ** 2)
    a = np.einsum("ij,ij->i", v @ m, v)
    b = v @ m @ o
    c = o @ m @ o - 1.
    # Raíz de entrada estable usando el producto de las dos raíces.
    entrada = c / (-b + np.sqrt(np.maximum(0., b * b - a * c)))
    piso = np.full(len(v), np.inf)
    np.divide(-ojo[1], v[:, 1], out=piso, where=v[:, 1] < 0)
    return (entrada >= 1 - 1e-8) & (piso >= 1 - 1e-9)


def medir(n, variante, pieza, radios, giro, vista, linea, dibujo, ancho, info, muestras, im):
    centro = pieza.centro
    esperado = centro_referencia(n, variante)
    y = float(centro[1] - radios[1])
    margen = np.concatenate([linea.P.min(0), np.array(im.size) - 1 - linea.P.max(0)])
    assert margen.min() >= 10, (n, variante, margen)
    origen_piso = np.array([[centro[0], 0., centro[2]]])
    pie = vista.proyectar(origen_piso)[0]
    x = round(pie[0])
    imagen = np.asarray(im)
    pix = imagen[max(0, round(pie[1]) - 12):round(pie[1]) + 13, x - 7:x + 8]
    filas_ink = np.nonzero((pix.max(2) < 100) & (np.ptp(pix, axis=2) < 8))[0]
    y_ink = None if not len(filas_ink) else float(filas_ink.max() + max(0, round(pie[1]) - 12) - pie[1])
    rgb = imagen.astype(np.int16)
    tinta_marca = (rgb[:, :, 1] - rgb[:, :, 0] > 18) & (rgb[:, :, 2] - rgb[:, :, 0] > 18)
    return dict(cuadro=n, centro=centro.tolist(), radios=radios.tolist(), giro_rad=giro,
                camara_grados=vista.vuelta, ojo=vista.ojo.tolist(), centro_px=vista.proyectar(centro[None])[0].tolist(),
                error_centro_D=float(np.linalg.norm(centro - esperado)), volumen_relativo=float(np.prod(radios) / .5 ** 3),
                altura_inferior_D=y, contacto=abs(y) <= 1e-9, piso_px=pie.tolist(),
                diferencia_tinta_piso_px=y_ink, margen_silueta_px=float(margen.min()),
                area_rel_focal=area_proyectada(centro, radios, vista),
                muestras=sum(len(p) for p, _, _ in muestras), visibles=sum(int(v.sum()) for _, v, _ in muestras),
                pixeles_marca=int(tinta_marca.sum()),
                cruces=sum(c for _, _, c in muestras),
                desacuerdos=sum(int(np.count_nonzero(rayos_libres(p, vista.ojo, centro, radios) != v))
                                for p, v, _ in muestras), **td.medir_forma(dibujo, [linea], ancho),
                trazos=info["trazos"], de_la_mano=info["por_la_mano"])


def verificar_video(nombre, fuentes):
    ruta = AQUI / f"{nombre}.mp4"
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
           "stream=width,height,r_frame_rate,avg_frame_rate,nb_read_frames,duration", "-of", "json", str(ruta)]
    datos = json.loads(subprocess.check_output(cmd))["streams"][0]
    md5 = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(ruta), "-f", "framemd5", "-"], text=True)
    cuadros = [l.split(",") for l in md5.splitlines() if l and not l.startswith("#")]
    hashes = [r[-1].strip() for r in cuadros]
    parejas = sum(a == b for a, b in zip(hashes[::2], hashes[1::2], strict=True))
    pts = [int(r[2]) for r in cuadros]
    duraciones = [int(r[3]) for r in cuadros]
    pasa = (datos["r_frame_rate"] == datos["avg_frame_rate"] == "24/1"
            and int(datos["nb_read_frames"]) == len(hashes) == 72
            and pts == list(range(72)) and duraciones == [1] * 72
            and parejas == len(set(fuentes)) == len(set(hashes)) == 36)
    return dict(**datos, pares_decodificados_identicos=parejas, tiempos_consecutivos=pts == list(range(72)),
                pasa=pasa, sha256_dibujos=fuentes, md5_cuadros=hashes)


def hoja_espaciado(filas):
    fondo, tinta = (251, 249, 244), (41, 44, 43)
    gris, verde, naranja = (104, 106, 99), (40, 104, 105), (167, 81, 45)
    etapas = [(167, 81, 45), (37, 103, 106), (108, 92, 144), (94, 118, 67)]
    im = Image.new("RGB", (1650, 620), fondo)
    dr = ImageDraw.Draw(im)
    f = td._fuente
    dr.text((42, 31), "Pelota que rebota", fill=tinta, font=f(40))
    dr.text((44, 90), "Hoja de espaciado de perfil  ·  36 dibujos por versión  ·  24 cuadros/s, en dos", fill=gris, font=f(23))
    for i, (v, nombre) in enumerate((("A", "A · Sin deformación"), ("B", "B · Aplasta y estira"))):
        x0, y0, escala = 422 + 808 * i, 447, 131
        dr.rounded_rectangle((39 + 807 * i, 146, 803 + 807 * i, 515), radius=13, fill=(255, 254, 251), outline=(222, 219, 210))
        dr.text((63 + 807 * i, 167), nombre, fill=tinta, font=f(27))
        dr.line((x0 - 350, y0, x0 + 350, y0), fill=(151, 146, 133), width=2)
        dr.text((x0 - 350, y0 + 12), "Piso", fill=gris, font=f(17))
        d = filas[v]["dibujos"]
        destacados = {*GOLPES, 0, 26, 46, 62}
        for r in sorted(d, key=lambda r: r["cuadro"] in destacados):
            n = r["cuadro"]
            cx, cy, _ = r["centro"]
            rx, ry, _ = r["radios"]
            x, y = x0 + escala * cx, y0 - escala * cy
            color = etapas[sum(n > g for g in GOLPES[:3])]
            fuerte = n in destacados
            suave = tuple(round(a * .26 + 251 * .74) for a in color)
            dr.ellipse((x - escala * rx, y - escala * ry, x + escala * rx, y + escala * ry),
                       outline=color if fuerte else suave, width=2 if fuerte else 1)
            radio = 3 if fuerte else 2
            dr.ellipse((x - radio, y - radio, x + radio, y + radio), fill=color)
            if n in GOLPES:
                dr.line((x, y0 + 2, x, y0 + 23), fill=naranja, width=2)
                dr.text((x, y0 + 34), str(n), fill=naranja, font=f(19), anchor="mt")
            elif fuerte:
                dr.text((x, y - escala * ry - 12), "0" if n == 0 else f"{n}*" if n != 26 else str(n),
                        fill=verde, font=f(18), anchor="mb")
    dr.text((43, 545), "Debajo del piso se indican los golpes. Arriba se indica el inicio y la cima de cada rebote.", fill=gris, font=f(20))
    dr.text((43, 575), "* La cima cae entre dos dibujos de igual altura: 46 y 48, y 62 y 64.", fill=gris, font=f(19))
    im.save(AQUI / "hoja_espaciado.png")


def tira(camara, hojas, filas):
    tomas = (0, 12, 14, 16, 26, 36, 38, 56, 62, 70)
    lado, alto, etiqueta = 225, 216, 24
    im = Image.new("RGB", (5 * lado, 4 * alto + 2 * etiqueta + 29), (252, 251, 248))
    dr = ImageDraw.Draw(im)
    f = td._fuente
    dr.text((12, 7), f"Cámara {'fija' if camara == 'fija' else 'en órbita'} · A arriba, B abajo", font=f(18), fill=(42, 46, 45))
    for i, n in enumerate(tomas):
        x, y = (i % 5) * lado, 29 + (i // 5) * (2 * alto + etiqueta)
        dr.text((x + 12, y + 2), f"Dibujo {n}" + (" · golpe" if n in GOLPES else ""), font=f(16), fill=(82, 79, 72))
        cx = round(filas["A"]["dibujos"][n // 2]["centro_px"][0])
        izq = min(640 - 260, max(0, cx - 130))
        for j, variante in enumerate("AB"):
            origen = hojas[variante][n // 2]
            recorte = origen.crop((izq, 180, izq + 260, 432)).resize((lado - 10, alto - 8), Image.Resampling.LANCZOS)
            im.paste(recorte, (x + 5, y + etiqueta + j * alto))
            dr.rectangle((x + 5, y + etiqueta + j * alto, x + lado - 6, y + etiqueta + (j + 1) * alto - 8), outline=(219, 216, 209))
    im.save(AQUI / f"tira_{camara}.png")
