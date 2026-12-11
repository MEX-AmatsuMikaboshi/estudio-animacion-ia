"""T09 · El puente, paso 5: EXAMEN de la cara de U01 dibujada por la mano (en el procesador, sin GPU).

Tres versiones de la MISMA cara (mismos 273 trazos rearmados de rearmado_u01.json):
  - "svg_hoy": lo que hace hoy guardar_svg de motor_trazos.py (trazo_naturalidad.tiempo_svg_hoy: 180 ms por trazo a
    velocidad pareja, uno cada 120 ms);
  - "parejo_humano": velocidad pareja a la velocidad mediana de la gente y la pausa mediana de la gente
    (trazo_naturalidad.tiempo_parejo_humano): la mejor velocidad pareja posible;
  LAS TRES EN EL MISMO ORDEN Y DIRECCIÓN (los que planeó cara.py), para que en la hoja a ciegas solo cambie el tiempo
  (en la primera corrida svg_hoy y parejo_humano iban en el orden del archivo y la mano se reconocía por el orden);
  - "mano": la línea de tiempo de cara.py (mano v8 c3, escala 0,46 × cara, curva suave, orden y pausas medidos).
Medidas (todas [MEDIDO] con este script):
  1) naturalidad (trazo_naturalidad.calificar, 0-100) contra la muestra humana de Quick, Draw!;
  2) el juez del nivel 3 (nivel_3_rasgos/examen_intento4/juez_t08.pt, entrenado justo para cazar a la mano v8 c3):
     qué fracción de trazos cree humana, con la "grabación" de Quick, Draw! (piso de 5 px, examen_intento4/preparar.py);
     de referencia, la misma cuenta en trazos humanos de Quick, Draw! que el juez no vio (saltar=2000).
  Como un dibujo de anime no es un garabato de Quick, Draw!, el tamaño importa: se mide con DOS unidades:
     "cara" (el lado de toda la cara = 1, como un dibujo de Quick, Draw!) y "mano" (0,46 × cara = 1, el tamaño al
     que dibujó la mano) [DECISIÓN DE DISEÑO: se reportan las dos, no se escoge la que convenga].
  3) hoja a ciegas: las tres versiones en filas sin nombre y en orden al azar (clave en clave.json): 7 cuadros a la
     misma fracción de su tiempo total + el dibujo terminado con color = velocidad (azul lento, rojo rápido).
Comando (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/examen.py
Salida (en la carpeta examen/): examen.json, hoja_a_ciegas.png, hoja_rotulada.png, clave.json.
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
SALIDA = CARPETA / "examen"
sys.path.insert(0, str(RAIZ / "herramientas"))
sys.path.insert(0, str(CARPETA))
import trazo_juez as tj  # noqa: E402
import trazo_medidas as tm  # noqa: E402
import trazo_naturalidad as tn  # noqa: E402
import cara  # noqa: E402

JUEZ = RAIZ / "proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento4/juez_t08.pt"
PISO_PX = 5.0
SEMILLA = 9500
N_HUMANOS_JUEZ = 3000


def grabar(a, escala, d=PISO_PX):
    """Igual que nivel_3_rasgos/examen_intento4/preparar.py: solo se guarda un punto cada >= 5 px de pantalla."""
    a = np.asarray(a, float)
    if len(a) < 3:
        return a
    p = a[:, :2] * escala
    keep, ult = [0], p[0]
    for i in range(1, len(a) - 1):
        if np.hypot(*(p[i] - ult)) >= d:
            keep.append(i)
            ult = p[i]
    keep.append(len(a) - 1)
    return a[keep]


def versiones(ref):
    trazos, _, tam_img = cara.cargar()
    # las tres versiones en el MISMO orden y dirección (los de la mano, cara.json): así solo cambia el tiempo
    plan = json.loads((CARPETA / "cara.json").read_text(encoding="utf-8"))
    xy = [trazos[k]["P"][::-1] if r else trazos[k]["P"] for k, r in zip(plan["orden"], plan["al_reves"])]
    W = [trazos[k]["W"][::-1] if r else trazos[k]["W"] for k, r in zip(plan["orden"], plan["al_reves"])]
    svg = [np.asarray(a) for a in tn.tiempo_svg_hoy(xy)]
    # velocidad pareja humana: la velocidad de la gente está en "dibujos por segundo"; aquí 1 dibujo = la cara
    todo = np.concatenate(xy)
    lado = float(max(todo.max(0) - todo.min(0)))
    norm = [p / lado for p in xy]
    par = tn.tiempo_parejo_humano(norm, ref)
    par = [np.column_stack([a[:, :2] * lado, a[:, 2]]) for a in par]
    z = np.load(CARPETA / "cara_linea_tiempo.npz")
    n = len([k for k in z.files if k.endswith("_xy")])
    mano = [np.column_stack([z[f"t{i}_xy"], z[f"t{i}_ms"]]).astype(float) for i in range(n)]
    anchos_mano = [z[f"t{i}_ancho"].astype(float) for i in range(n)]
    anchos_svg = [cara.anchos(a[:, :2], P, w) for a, P, w in zip(svg, xy, W)]
    anchos_par = [cara.anchos(a[:, :2], P, w) for a, P, w in zip(par, xy, W)]
    return dict(svg_hoy=(svg, anchos_svg), parejo_humano=(par, anchos_par), mano=(mano, anchos_mano)), lado, tam_img


def normalizar(dib, lado, unidad):
    todo = np.concatenate([a[:, :2] for a in dib])
    c = (todo.min(0) + todo.max(0)) / 2
    return [np.column_stack([(a[:, :2] - c) / unidad, a[:, 2]]) for a in dib]


def p_juez(red, dev, trazos, escala):
    feats = []
    for a in trazos:
        a = tm.limpiar(grabar(a, escala))
        if len(a) >= 3:
            feats.append(tj.rasgos_entrada(a))
    p = tj.predecir(red, feats, dev)
    return dict(trazos=len(p), cree_humano=round(float(np.mean(p > 0.5)), 3), p_media=round(float(np.mean(p)), 3))


def color_vel(C, T, ref_v):
    v = np.hypot(*np.diff(C, axis=0).T) / np.maximum(np.diff(T), 1.0)
    a = np.clip(v / ref_v, 0, 1)
    return [(int(230 * x), int(40 + 40 * (1 - x)), int(230 * (1 - x))) for x in a]


def main():
    t0 = time.time()
    SALIDA.mkdir(exist_ok=True)
    ref = tn.Referencia()
    vers, lado, tam_img = versiones(ref)
    S = cara.ESCALA_REL * lado
    print(f"referencia humana lista; lado {lado:.1f} px ({time.time() - t0:.0f} s)", flush=True)

    import torch
    dev = torch.device("cpu")
    red = tj.crear_red().to(dev)
    red.load_state_dict(torch.load(JUEZ, map_location=dev)["red"])

    res = dict(juez=str(JUEZ.relative_to(RAIZ)), lado_px=round(lado, 1), escala_mano_px=round(S, 1),
               escala_qd_mediana_px=round(ref.escala_mediana, 1), versiones={})
    # referencia: humanos de Quick, Draw! que el juez no vio
    hum = tn.Referencia(por_categoria=N_HUMANOS_JUEZ // 18, semilla=7, saltar=2000)
    trazos_h = [a for d in hum.dibujos for a in d]
    res["humanos_qd_juez"] = p_juez(red, dev, trazos_h, ref.escala_mediana)
    res["humanos_qd_naturalidad"] = tn.calificar(hum.dibujos, ref, "humanos")["total"]
    for nombre, (dib, _) in vers.items():
        r = {}
        for uni_nombre, uni in [("cara", lado), ("mano", S)]:
            d = normalizar(dib, lado, uni)
            cal = tn.calificar([d], ref, nombre)
            r[f"unidad_{uni_nombre}"] = dict(
                naturalidad=cal["total"],
                por_rasgo={k: (v["nota"] if v else None) for k, v in cal["por_rasgo"].items()},
                juez=p_juez(red, dev, d, ref.escala_mediana))
        dur = [a[-1, 2] - a[0, 2] for a in dib]
        r["duracion_total_s"] = round(float(max(a[-1, 2] for a in dib) / 1000), 1)
        r["duracion_trazo_ms_mediana"] = round(float(np.median(dur)), 1)
        res["versiones"][nombre] = r
        print(f"{nombre}: {json.dumps({k: (v['naturalidad'], v['juez']['cree_humano']) for k, v in r.items() if k.startswith('unidad')})}",
              flush=True)

    # hoja a ciegas
    rng = np.random.default_rng(SEMILLA)
    nombres = list(vers)
    letras = ["A", "B", "C"]
    perm = rng.permutation(len(nombres))
    clave = {letras[i]: nombres[perm[i]] for i in range(len(nombres))}
    try:
        fuente = ImageFont.truetype("arial.ttf", 14)
        grande = ImageFont.truetype("arial.ttf", 20)
    except OSError:
        fuente = grande = ImageFont.load_default()
    zoom = 0.45
    tam = (int(tam_img[0] * zoom), int(tam_img[1] * zoom))
    fr = [0.05, 0.15, 0.3, 0.45, 0.6, 0.8, 1.0]
    cab, rot = 30, 18

    def hoja(rotulos):
        M = 95
        H = Image.new("RGB", (M + tam[0] * (len(fr) + 1), cab + len(letras) * (tam[1] + rot)), (255, 255, 255))
        dh = ImageDraw.Draw(H)
        dh.text((8, 6), "La misma cara dibujada de tres maneras. Cuadros a la misma fracción del tiempo total de cada "
                        "una; el último, terminado con color = velocidad (azul lento, rojo rápido).", fill=(0, 0, 0),
                font=fuente)
        for f_, L_ in enumerate(letras):
            dib, an = vers[clave[L_]]
            T = [a[:, 2] for a in dib]
            total = max(t[-1] for t in T)
            linea = [(a[:, :2], a[:, 2], w) for a, w in zip(dib, an)]
            y = cab + f_ * (tam[1] + rot)
            dh.text((8, y + tam[1] // 2 - 10), rotulos[L_], fill=(0, 0, 0), font=grande)
            Lz = cara.Lienzo(linea, tam, zoom)
            for c_, fx in enumerate(fr):
                H.paste(Lz.hasta(fx * total), (M + c_ * tam[0], y))
                dh.rectangle([M + c_ * tam[0], y, M + (c_ + 1) * tam[0] - 1, y + tam[1] - 1], outline=(225, 225, 225))
                dh.text((M + 4 + c_ * tam[0], y + tam[1] + 2), f"{int(fx * 100)} %", fill=(90, 90, 90), font=fuente)
            # velocidad
            vs = np.concatenate([np.hypot(*np.diff(a[:, :2], axis=0).T) / np.maximum(np.diff(a[:, 2]), 1.0)
                                 for a in dib if len(a) > 1])
            ref_v = float(np.percentile(vs, 95))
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
    nombres_bonitos = dict(svg_hoy="SVG hoy", parejo_humano="parejo", mano="mano")
    hoja({L_: nombres_bonitos[clave[L_]][:7] for L_ in letras}).save(SALIDA / "hoja_rotulada.png")
    (SALIDA / "clave.json").write_text(json.dumps(clave, ensure_ascii=False, indent=1), encoding="utf-8")
    (SALIDA / "examen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "versiones"}, ensure_ascii=False), flush=True)
    print(f"listo en {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
