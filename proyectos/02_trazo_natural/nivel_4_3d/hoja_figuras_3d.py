"""T14 · Hoja de las 5 figuras en 3 ángulos: la guía calculada en gris y la mano v12 encima.

Comando (desde la raíz; en el procesador, sin GPU):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/hoja_figuras_3d.py
Salida (en esta carpeta):
  hoja_figuras_3d.png        guía en gris + la mano encima (construcción azul grisácea, contorno negro)
  hoja_figuras_3d_mano.png   lo mismo sin la guía (como se vería el boceto)
  tira_caja.png              la caja dibujándose (8 cuadros a tiempos reales)
  hoja_figuras_3d.json       por celda: trazos, cuántos hizo la mano, cuántos se repitieron, desvío máximo, tiempo
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
sys.path.insert(0, str(RAIZ / "herramientas"))
import trazo_espacio3d as e3  # noqa: E402

CELDA = 300
SEMILLA = 1400
FIGURAS = [
    ("caja", dict(tam=(1.0, 0.8, 1.2))),
    ("pelota", dict(tam=(1.0, 1.0, 1.0))),
    ("cilindro", dict(tam=(0.9, 1.3, 0.9))),
    ("cono", dict(tam=(1.0, 1.3, 1.0))),
    ("piramide", dict(tam=(1.0, 1.1, 1.0))),
]
# 3 ángulos: desde arriba, a la altura de los ojos y desde abajo [DECISIÓN DE DISEÑO]
VISTAS = [
    ("desde arriba", dict(distancia=5.0, altura=1.7), (30.0, 0.0, 0.0)),
    ("altura de los ojos", dict(distancia=5.0, altura=0.25), (-25.0, 12.0, 0.0)),
    ("desde abajo", dict(distancia=5.0, altura=-1.5), (62.0, -8.0, 12.0)),
]


def fuente(t):
    try:
        return ImageFont.truetype("arial.ttf", t)
    except OSError:
        return ImageFont.load_default()


def desvio(dibujo, plan):
    """Distancia (px) de cada punto de la mano a la guía de su trazo (guía densa, un punto cada 0,5 px como mucho).
    Devuelve (máximo, media)."""
    peor, todas = 0.0, []
    for d, t in zip(dibujo, plan):
        H, G = d["xy_t"][:, :2], t.guia
        partes = []
        for i in range(len(G) - 1):
            n = int(np.ceil(np.hypot(*(G[i + 1] - G[i])) / 0.5)) + 1
            partes.append(np.linspace(G[i], G[i + 1], max(n, 2))[:-1])
        G = np.vstack(partes + [G[-1:]])
        for a in range(0, len(H), 200):
            dd = np.hypot(H[a:a + 200, None, 0] - G[None, :, 0], H[a:a + 200, None, 1] - G[None, :, 1]).min(1)
            peor = max(peor, float(dd.max()))
            todas.append(dd)
    return peor, float(np.concatenate(todas).mean())


def main():
    t0 = time.time()
    dib = e3.Dibujante(semilla=SEMILLA)
    cab, rot = 34, 22
    W, Hh = CELDA * len(VISTAS), cab + (CELDA + rot) * len(FIGURAS)
    hoja = Image.new("RGB", (W, Hh), (255, 255, 255))
    hoja2 = Image.new("RGB", (W, Hh), (255, 255, 255))
    f, fg = fuente(13), fuente(15)
    for im, txt in [(hoja, "Guía calculada (gris) y la mano v12 encima: construcción en azul grisáceo, contorno en negro"),
                    (hoja2, "Solo la mano v12 (sin guía): construcción suave primero, contorno firme después")]:
        ImageDraw.Draw(im).text((8, 8), txt, fill=(0, 0, 0), font=fg)
    info = []
    guardado = {}
    for fi, (tipo, kw) in enumerate(FIGURAS):
        for vi, (nombre, kcam, giro) in enumerate(VISTAS):
            cam = e3.Camara(**kcam)
            fig = e3.Figura(tipo, giro=giro, **kw)
            lineas = e3.lineas_de(fig, cam)
            esc, desp = e3.ajustar(lineas, CELDA)
            todo = np.concatenate([L.P for L in lineas if L.tipo != "construccion"])
            lado = float(max(todo.max(0) - todo.min(0)))
            plan = e3.Planeador(semilla=SEMILLA + 10 * fi + vi).planear(lineas, tipo)
            dibujo = dib.dibujar(plan, lado)
            x0, y0 = vi * CELDA, cab + fi * (CELDA + rot)
            celda = Image.new("RGB", (CELDA, CELDA), (255, 255, 255))
            dr = ImageDraw.Draw(celda)
            e3.pintar_guia(dr, lineas)
            total = e3.pintar(dr, dibujo)
            hoja.paste(celda, (x0, y0))
            celda2 = Image.new("RGB", (CELDA, CELDA), (255, 255, 255))
            e3.pintar(ImageDraw.Draw(celda2), dibujo)
            hoja2.paste(celda2, (x0, y0))
            for im in (hoja, hoja2):
                d = ImageDraw.Draw(im)
                d.rectangle([x0, y0, x0 + CELDA - 1, y0 + CELDA - 1], outline=(225, 225, 225))
                d.text((x0 + 4, y0 + CELDA + 3), f"{tipo} · {nombre} · giro {giro[0]:.0f}/{giro[1]:.0f}/{giro[2]:.0f}",
                       fill=(80, 80, 80), font=f)
            fuga = e3.error_fuga(lineas, cam, esc, desp) if tipo in ("caja", "piramide") else []
            n_c = sum(1 for t in plan if t.tipo == "construccion")
            dmax, dmed = desvio(dibujo, plan)
            info.append(dict(figura=tipo, vista=nombre, giro=giro, camara=kcam, trazos=len(plan),
                             construccion=n_c, contorno=len(plan) - n_c,
                             **{k: v for k, v in dib.ultimo.items() if k != "trazos"},
                             desvio_max_px=round(dmax, 2), desvio_medio_px=round(dmed, 2),
                             desvio_medio_frac_lado=round(dmed / lado, 4), lado_px=round(lado, 1),
                             tiempo_total_s=round(total / 1000, 1),
                             orden=[f"{t.tipo}:{t.sub}" for t in plan][:12],
                             peor_error_fuga_px=max([x.get("peor_distancia_px", 0.0) for x in fuga], default=None)))
            guardado[(tipo, vi)] = (lineas, dibujo, total)
            print(f"{tipo:9s} {nombre:19s} {len(plan):3d} trazos, mano {dib.ultimo['por_la_mano']}, "
                  f"repetidos por vuelta {dib.ultimo['fuera_de_guia_por_vuelta']} ({time.time() - t0:.0f} s)",
                  flush=True)
    hoja.save(CARPETA / "hoja_figuras_3d.png")
    hoja2.save(CARPETA / "hoja_figuras_3d_mano.png")

    # tira: la caja (vista 1) dibujándose
    lineas, dibujo, total = guardado[("caja", 0)]
    n = 8
    tira = Image.new("RGB", (CELDA * 4, (CELDA + rot) * 2), (255, 255, 255))
    dt = ImageDraw.Draw(tira)
    for i in range(n):
        tt = total * (i + 1) / n
        c = Image.new("RGB", (CELDA, CELDA), (255, 255, 255))
        e3.pintar(ImageDraw.Draw(c), dibujo, hasta_ms=tt)
        x, y = (i % 4) * CELDA, (i // 4) * (CELDA + rot)
        tira.paste(c, (x, y))
        dt.rectangle([x, y, x + CELDA - 1, y + CELDA - 1], outline=(225, 225, 225))
        dt.text((x + 4, y + CELDA + 3), f"{tt / 1000:.1f} s", fill=(80, 80, 80), font=f)
    tira.save(CARPETA / "tira_caja.png")
    (CARPETA / "hoja_figuras_3d.json").write_text(json.dumps(dict(semilla=SEMILLA, celda_px=CELDA, celdas=info),
                                                             ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"listo en {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
