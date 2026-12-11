"""T09 · El puente, corrección 1: EXAMEN v2 de la cara (en el procesador, sin GPU). Usa la salida de cara_v2.py.

Qué cambia contra examen.py (revisiones del 2026-11-28, examen/REVISION_borrador_*.md):
  - Cuatro versiones, TODAS en el orden por partes de cara_v2 y pintadas con el MISMO pintor (cara_v2.Lienzo2):
      svg_hoy            180 ms por trazo a velocidad pareja, uno cada 120 ms (lo de hoy);
      parejo_humano      velocidad pareja con la velocidad y la pausa medianas de la gente (el rival de antes; el
                         revisor dijo que está "cojo": casi todos sus trazos quedan en el mínimo de 50 ms);
      parejo_mano        RIVAL JUSTO (revisión 4.7 de Opus y punto 2 de Astra): MISMO inicio, MISMA duración y
                         MISMAS pausas que la mano, pero velocidad pareja dentro de cada trazo. Solo cambia la forma
                         de la velocidad dentro del trazo;
      mano               la mano v8 c3 (cara_v2).
  - Grosor: se cuentan los pixeles negros del dibujo terminado al 100 % (meta del revisor: que no difieran > 3 %).
  - Naturalidad con las dos unidades ("cara" y "mano") y la regla FIJADA ANTES de ver los números: para decir que
    pasa, tienen que pasar LAS DOS (≥ 80) [DECISIÓN DE DISEÑO, pedida por el revisor]. Además se da la naturalidad
    "sin temblor de Quick, Draw!" (sin temblor_rms ni picos_por_unidad), porque una línea en limpio tiembla menos que
    un garabato y el temblor ya se comparó contra U01 en temblor_u01.py (revisión 4.7) — se reporta APARTE, no
    sustituye a la otra.
  - El juez del nivel 3 ya no se usa: el revisor confirmó que aquí está descalibrado (NO EJECUTADA).
  - Hoja a ciegas: 4 filas sin nombre en orden al azar (clave en v2/examen/clave.json).
Comando (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/examen_v2.py
Salida: v2/examen/ (examen.json, hoja_a_ciegas.png, hoja_rotulada.png, clave.json).
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
V2 = CARPETA / "v2"
SALIDA = V2 / "examen"
sys.path.insert(0, str(RAIZ / "herramientas"))
sys.path.insert(0, str(CARPETA))
import trazo_naturalidad as tn  # noqa: E402
import cara as c1  # noqa: E402
import cara_v2 as c2  # noqa: E402
from examen import normalizar, color_vel  # noqa: E402

SEMILLA = 9700
QUITAR_TEMBLOR = ("temblor_rms", "picos_por_unidad")


def pareja(C, t0, dur, paso=1.0):
    P = c1.m1.remuestrear(np.asarray(C, float), paso=paso)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    return np.column_stack([P, t0 + dur * s / max(s[-1], 1e-6)])


def versiones(ref):
    trazos, _, tam_img = c2.cargar()
    plan = json.loads((V2 / "cara.json").read_text(encoding="utf-8"))
    xy = [trazos[k]["P"][::-1] if r else trazos[k]["P"] for k, r in zip(plan["orden"], plan["al_reves"])]
    W = [trazos[k]["W"][::-1] if r else trazos[k]["W"] for k, r in zip(plan["orden"], plan["al_reves"])]
    todo = np.concatenate(xy)
    lado = float(max(todo.max(0) - todo.min(0)))
    svg = [np.asarray(a) for a in tn.tiempo_svg_hoy(xy)]
    par = tn.tiempo_parejo_humano([p / lado for p in xy], ref)
    par = [np.column_stack([a[:, :2] * lado, a[:, 2]]) for a in par]
    z = np.load(V2 / "cara_linea_tiempo.npz")
    n = len([k for k in z.files if k.endswith("_xy")])
    mano = [np.column_stack([z[f"t{i}_xy"], z[f"t{i}_ms"]]).astype(float) for i in range(n)]
    an_mano = [z[f"t{i}_ancho"].astype(float) for i in range(n)]
    pm = [pareja(P, a[0, 2], a[-1, 2] - a[0, 2]) for P, a in zip(xy, mano)]
    an = lambda V: [c1.anchos(a[:, :2], P, w) for a, P, w in zip(V, xy, W)]  # noqa: E731
    return dict(svg_hoy=(svg, an(svg)), parejo_humano=(par, an(par)), parejo_mano=(pm, an(pm)),
                mano=(mano, an_mano)), lado, tam_img


def main():
    t0 = time.time()
    SALIDA.mkdir(parents=True, exist_ok=True)
    ref = tn.Referencia()
    vers, lado, tam_img = versiones(ref)
    S = c1.ESCALA_REL * lado
    res = dict(lado_px=round(lado, 1), escala_mano_px=round(S, 1), regla="pasa solo si las dos unidades dan >= 80",
               juez="NO EJECUTADA (el juez del nivel 3 está descalibrado para anime; ver revisión)", versiones={})
    hum = tn.Referencia(por_categoria=3000 // 18, semilla=7, saltar=2000)
    cal_h = tn.calificar(hum.dibujos, ref, "humanos")
    res["humanos_qd_naturalidad"] = cal_h["total"]
    for nombre, (dib, an) in vers.items():
        r = {}
        for uni_nombre, uni in [("cara", lado), ("mano", S)]:
            cal = tn.calificar([normalizar(dib, lado, uni)], ref, nombre)
            por = {k: (v["nota"] if v else None) for k, v in cal["por_rasgo"].items()}
            sin = [v for k, v in por.items() if v is not None and k not in QUITAR_TEMBLOR]
            r[f"unidad_{uni_nombre}"] = dict(naturalidad=cal["total"],
                                             sin_temblor_qd=round(float(np.mean(sin)), 1) if sin else None,
                                             por_rasgo=por)
        r["pasa_80_en_las_dos"] = bool(all(r[f"unidad_{u}"]["naturalidad"] is not None and
                                           r[f"unidad_{u}"]["naturalidad"] >= 80 for u in ("cara", "mano")))
        dur = [a[-1, 2] - a[0, 2] for a in dib]
        r["duracion_total_s"] = round(float(max(a[-1, 2] for a in dib) / 1000), 1)
        r["duracion_trazo_ms_mediana"] = round(float(np.median(dur)), 1)
        im = c2.Lienzo2([(a[:, :2], a[:, 2], w) for a, w in zip(dib, an)], tuple(tam_img), 1.0).hasta(1e12)
        r["pixeles_negros"] = int((np.asarray(im.convert("L")) < 128).sum())
        res["versiones"][nombre] = r
        print(f"{nombre}: cara {r['unidad_cara']['naturalidad']} (sin temblor {r['unidad_cara']['sin_temblor_qd']}), "
              f"mano {r['unidad_mano']['naturalidad']} (sin temblor {r['unidad_mano']['sin_temblor_qd']}), "
              f"negros {r['pixeles_negros']}", flush=True)
    negros = [v["pixeles_negros"] for v in res["versiones"].values()]
    res["grosor_diferencia_max_pct"] = round(100 * (max(negros) - min(negros)) / max(min(negros), 1), 2)

    rng = np.random.default_rng(SEMILLA)
    nombres = list(vers)
    letras = ["A", "B", "C", "D"]
    perm = rng.permutation(len(nombres))
    clave = {letras[i]: nombres[perm[i]] for i in range(len(nombres))}
    try:
        fuente = ImageFont.truetype("arial.ttf", 14)
        grande = ImageFont.truetype("arial.ttf", 20)
    except OSError:
        fuente = grande = ImageFont.load_default()
    zoom = 0.4
    tam = (int(tam_img[0] * zoom), int(tam_img[1] * zoom))
    fr = [0.05, 0.15, 0.3, 0.45, 0.6, 0.8, 1.0]
    cab, rot = 30, 18

    def hoja(rotulos):
        M = 95
        H = Image.new("RGB", (M + tam[0] * (len(fr) + 1), cab + len(letras) * (tam[1] + rot)), (255, 255, 255))
        dh = ImageDraw.Draw(H)
        dh.text((8, 6), "La misma cara dibujada de cuatro maneras, mismo orden. Cuadros a la misma fracción del tiempo "
                        "total; el último, terminado con color = velocidad (azul lento, rojo rápido; misma escala en "
                        "las cuatro).", fill=(0, 0, 0), font=fuente)
        # misma escala de color para todas: p95 de la velocidad de todas juntas
        vs = np.concatenate([np.hypot(*np.diff(a[:, :2], axis=0).T) / np.maximum(np.diff(a[:, 2]), 1.0)
                             for d, _ in vers.values() for a in d if len(a) > 1])
        ref_v = float(np.percentile(vs, 95))
        for f_, L_ in enumerate(letras):
            dib, an = vers[clave[L_]]
            total = max(a[-1, 2] for a in dib)
            y = cab + f_ * (tam[1] + rot)
            dh.text((8, y + tam[1] // 2 - 10), rotulos[L_], fill=(0, 0, 0), font=grande)
            Lz = c2.Lienzo2([(a[:, :2], a[:, 2], w) for a, w in zip(dib, an)], tam, zoom)
            for c_, fx in enumerate(fr):
                H.paste(Lz.hasta(fx * total), (M + c_ * tam[0], y))
                dh.rectangle([M + c_ * tam[0], y, M + (c_ + 1) * tam[0] - 1, y + tam[1] - 1], outline=(225, 225, 225))
                dh.text((M + 4 + c_ * tam[0], y + tam[1] + 2), f"{int(fx * 100)} %", fill=(90, 90, 90), font=fuente)
            im = Image.new("RGB", tam, (255, 255, 255))
            di = ImageDraw.Draw(im)
            for a in dib:
                if len(a) < 2:
                    continue
                cols = color_vel(a[:, :2], a[:, 2], ref_v)
                for i in range(len(a) - 1):
                    di.line([(a[i, 0] * zoom, a[i, 1] * zoom), (a[i + 1, 0] * zoom, a[i + 1, 1] * zoom)], fill=cols[i],
                            width=2)
            x = M + len(fr) * tam[0]
            H.paste(im, (x, y))
            dh.rectangle([x, y, x + tam[0] - 1, y + tam[1] - 1], outline=(225, 225, 225))
            dh.text((x + 4, y + tam[1] + 2), "velocidad", fill=(90, 90, 90), font=fuente)
        return H

    hoja({L_: L_ for L_ in letras}).save(SALIDA / "hoja_a_ciegas.png")
    bonitos = dict(svg_hoy="SVG hoy", parejo_humano="parejo", parejo_mano="par.mano", mano="mano")
    hoja({L_: bonitos[clave[L_]] for L_ in letras}).save(SALIDA / "hoja_rotulada.png")
    (SALIDA / "clave.json").write_text(json.dumps(clave, ensure_ascii=False, indent=1), encoding="utf-8")
    (SALIDA / "examen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"grosor: diferencia máx {res['grosor_diferencia_max_pct']} %; humanos {res['humanos_qd_naturalidad']}; "
          f"listo en {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
