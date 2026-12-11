"""T15 · Desarrollo (NO es el examen): semilla 15. Mide la mano v12 en elipses y cajas con las pruebas 1–3 de
criterio.md, y la nota de los diseñadores del control (lo que saca una persona).

Comando (desde la raíz; solo procesador):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/desarrollo.py
Salida en esta carpeta: desarrollo.json, desarrollo_hoja.png (guía gris + mano) y desarrollo_hoja_mano.png.
"""
import json
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import comun as cm
from comun import e3, tn

SEMILLA = 15
N_ELIPSES, N_CAJAS_1, N_CAJAS_2 = 8, 4, 4


def fuente(t):
    try:
        return ImageFont.truetype("arial.ttf", t)
    except OSError:
        return ImageFont.load_default()


def main():
    import sys
    mano_nombre = sys.argv[1] if len(sys.argv) > 1 else "v12"     # v12 o v13
    sufijo = "" if mano_nombre == "v12" else f"_{mano_nombre}"
    t0 = time.time()
    ref_b = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    ref_d = [b["trazos"] for b in ref_b]
    ctl_d = cm.cargar_opensketch(cm.CONTROL)
    ref = cm.RefOS(ref_d)
    print(f"referencia: {len(ref_d)} bocetos, {len(ref.filas)} trazos; control: {len(ctl_d)} bocetos "
          f"({time.time() - t0:.0f} s)", flush=True)
    nota_ctl = tn.calificar(ctl_d, ref, "control_disenadores")
    print("control (diseñadores):", nota_ctl["total"], flush=True)
    pausas = None
    if "pausas_os" in sys.argv[2:]:
        pausas = cm.usar_pausas_disenadores(ref)
        sufijo += "_pausas_os"
        print("pausas de diseñadores:", pausas, flush=True)
    modelo_dur = None
    if "dur_os" in sys.argv[2:]:
        modelo_dur = cm.modelo_duracion(ref_b)
        sufijo += "_dur_os"
        print("duración de diseñadores:", modelo_dur, flush=True)

    rng = np.random.default_rng(SEMILLA)
    escenas = [cm.escena_elipse(rng) for _ in range(N_ELIPSES)] + \
              [cm.escena_caja(rng, 1) for _ in range(N_CAJAS_1)] + [cm.escena_caja(rng, 2) for _ in range(N_CAJAS_2)]
    dib = e3.Dibujante(semilla=SEMILLA)
    if mano_nombre == "v13":
        from trazo_mano_v13 import ManoV13
        dib.mano = ManoV13()
    filas, hechos = [], []
    for i, esc in enumerate(escenas):
        r = cm.dibujar(esc, SEMILLA * 100 + i, dib, modelo_dur)
        f = dict(escena=esc, **cm.medir_forma(r), mano=dict(dib.ultimo))
        if esc["tipo"] == "caja":
            f["perspectiva"] = cm.medir_perspectiva(r)
        else:
            f["elipse"] = cm.medir_elipse(r)
        filas.append(f)
        hechos.append(r)
        print(i, esc["tipo"], round(f["dist_media_frac"] * 100, 2), "%",
              f.get("perspectiva", f.get("elipse")), flush=True)
    mano = [cm.normalizar(cm.a_tiempo(r["dibujo"])) for r in hechos]
    nota_mano = tn.calificar(mano, ref, f"mano_{mano_nombre}")
    nota_mano_el = tn.calificar(mano[:N_ELIPSES], ref, f"mano_{mano_nombre}_elipses")
    nota_mano_cj = tn.calificar(mano[N_ELIPSES:], ref, f"mano_{mano_nombre}_cajas")
    print(f"mano {mano_nombre}:", nota_mano["total"], "elipses", nota_mano_el["total"], "cajas", nota_mano_cj["total"])

    # hoja
    cols = 4
    filas_h = int(np.ceil(len(hechos) / cols))
    for con_guia, nombre in [(True, f"desarrollo_hoja{sufijo}.png"), (False, f"desarrollo_hoja_mano{sufijo}.png")]:
        im = Image.new("RGB", (cm.CELDA * cols, (cm.CELDA + 20) * filas_h), (255, 255, 255))
        d = ImageDraw.Draw(im)
        for i, r in enumerate(hechos):
            c = Image.new("RGB", (cm.CELDA, cm.CELDA), (255, 255, 255))
            dc = ImageDraw.Draw(c)
            if con_guia:
                e3.pintar_guia(dc, r["lineas"])
            e3.pintar(dc, r["dibujo"])
            x, y = (i % cols) * cm.CELDA, (i // cols) * (cm.CELDA + 20)
            im.paste(c, (x, y))
            d.rectangle([x, y, x + cm.CELDA - 1, y + cm.CELDA - 1], outline=(225, 225, 225))
            fl = filas[i]
            txt = f"{i} {fl['escena']['tipo']} forma {fl['dist_media_frac'] * 100:.2f} %"
            d.text((x + 4, y + cm.CELDA + 3), txt, fill=(80, 80, 80), font=fuente(12))
        im.save(cm.CARPETA / nombre)

    def corto(n):
        return dict(total=n["total"], por_rasgo={k: (v["nota"] if v else None) for k, v in n["por_rasgo"].items()},
                    medianas={k: ((v["mediana"], v["mediana_humana"]) if v else None) for k, v in n["por_rasgo"].items()})
    out = dict(_como="python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py "
                     "proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/desarrollo.py",
               _fecha=time.strftime("%Y-%m-%d %H:%M"), semilla=SEMILLA,
               referencia=dict(personas=cm.REFERENCIA, bocetos=len(ref_d), trazos=len(ref.filas)),
               control=dict(personas=cm.CONTROL, bocetos=len(ctl_d), nota=corto(nota_ctl)),
               mano=mano_nombre, pausas_planeador=pausas or e3.HABITOS["pausa_ms"], modelo_duracion=modelo_dur, **{f"mano_{mano_nombre}": dict(todo=corto(nota_mano), elipses=corto(nota_mano_el),
                                                                 cajas=corto(nota_mano_cj))},
               dibujos=filas, segundos=round(time.time() - t0))
    (cm.CARPETA / f"desarrollo{sufijo}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float),
                                               encoding="utf-8")
    print(f"listo en {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
