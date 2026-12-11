"""T17. Genera el examen y las imágenes con la mano v15 c3 en el procesador."""
import argparse
import json
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from solidos import (AQUI, COLOR, MANO_EXAMEN, PRESION_OCULTA, SEM_EXAMEN, TIPOS, cm, dibujar, dibujar_lista,
                     e3, escenas, medir, nuevo_dibujante, preparar, proyectar)

NOMBRES = {"cilindro": "Cilindro", "cono": "Cono", "piramide": "Pirámide"}
ETIQUETAS = {"construccion": 5, "contorno": 0, "oculta": 3}
COMANDO = "python -I -B ../../nivel_2_figuras/cpu.py correr.py"
BLANCO = (255, 255, 255)


def guardar(nombre, datos):
    (AQUI / nombre).write_text(json.dumps(datos, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def fuente(tam):
    try:
        return ImageFont.truetype("arial.ttf", tam)
    except OSError:
        return ImageFont.load_default()


def cuadro(dibujo, pix=cm.CELDA):
    im = Image.new("RGB", (3 * pix, 3 * pix), BLANCO)
    zoom = 3 * pix / cm.CELDA
    e3.pintar(ImageDraw.Draw(im), dibujo, zoom=zoom, grosor=2.3, colores=COLOR)
    return im.resize((pix, pix), Image.Resampling.LANCZOS)


def hoja(dibujos, textos, archivo, columnas=3, pix=cm.CELDA):
    filas = (len(dibujos) + columnas - 1) // columnas
    alto = pix + 27
    im = Image.new("RGB", (pix * columnas, alto * filas), BLANCO)
    dr = ImageDraw.Draw(im)
    for i, (d, texto) in enumerate(zip(dibujos, textos, strict=True)):
        x, y = i % columnas * pix, i // columnas * alto
        im.paste(d if isinstance(d, Image.Image) else cuadro(d, pix), (x, y))
        dr.text((x + pix / 2, y + pix + 6), texto, anchor="mt", font=fuente(16), fill=(65, 69, 77))
        if i // columnas < filas - 1:
            dr.line((x + 10, y + alto - 1, x + pix - 10, y + alto - 1), fill=(235, 235, 238))
    im.save(AQUI / archivo)


def recorte(b, rng):
    """Misma selección que T15, con idéntica tinta por tipo para los dos grupos."""
    tr, et = b["trazos"], b["etiquetas"]
    for _ in range(200):
        lado = float(rng.uniform(.35, .60))
        a = tr[int(rng.integers(len(tr)))]
        lo = a[int(rng.integers(len(a))), :2] - lado / 2
        dentro = [(a, e) for a, e in zip(tr, et)
                  if np.all((a[:, :2] >= lo) & (a[:, :2] <= lo + lado), axis=1).mean() >= .7]
        if len(dentro) < 6:
            continue
        dibujo = []
        for a, e in dentro:
            tipo = "construccion" if e in cm.GRUPO_CONSTR else "oculta" if e in cm.GRUPO_OCULTAS else "contorno"
            presion = PRESION_OCULTA if tipo == "oculta" else e3.HABITOS[f"presion_{tipo}"]
            xy = ((a[:, :2] - lo) * (.76 / lado) + .12) * cm.CELDA
            dibujo.append(dict(xy_t=np.column_stack((xy, a[:, 2] - a[0, 2])), tipo=tipo,
                               pausa_ms=0., presion=presion))
        return dibujo, [*lo.tolist(), lado]
    return None, None


def ciegas(hechos, control):
    rng = np.random.default_rng(SEM_EXAMEN + 5)
    piezas = []
    for tipo in TIPOS:
        candidatos = [i for i, r in enumerate(hechos) if r["escena"]["tipo"] == tipo]
        tomados = 0
        for i in rng.permutation(candidatos):
            r = hechos[i]
            trazos = cm.normalizar([d["xy_t"] for d in r["dibujo"]])
            etiquetas = [ETIQUETAS[d["tipo"]] for d in r["dibujo"]]
            dibujo, zona = recorte(dict(trazos=trazos, etiquetas=etiquetas), rng)
            if dibujo:
                piezas.append((dibujo, dict(quien="mano", figura=tipo, dibujo=int(i) + 1, zona=zona)))
                tomados += 1
            if tomados == 4:
                break
    comparables = []
    for i in rng.permutation(len(control)):
        b = control[i]
        dibujo, zona = recorte(b, rng)
        if dibujo:
            info = {k: b[k] for k in ("persona", "objeto", "vista")}
            comparables.append((dibujo, dict(quien="disenador", zona=zona, **info)))
    if len(piezas) != 12 or len(comparables) < 12:
        raise ValueError("No se obtuvieron los doce recortes requeridos de cada grupo")
    # Empareja por cantidad de trazos y cantidad de contornos fuertes para reducir pistas de composición.
    humanos = []
    for dibujo, _ in piezas:
        fuertes = sum(d["tipo"] == "contorno" for d in dibujo)
        j = min(range(len(comparables)), key=lambda i: (abs(len(comparables[i][0]) - len(dibujo)) +
                abs(sum(d["tipo"] == "contorno" for d in comparables[i][0]) - fuertes)))
        humanos.append(comparables.pop(j))
    piezas.extend(humanos)
    piezas = [piezas[i] for i in rng.permutation(len(piezas))]
    clave = [dict(numero=i, trazos=len(d), **info) for i, (d, info) in enumerate(piezas, 1)]
    dibujos = [d for d, _ in piezas]
    hoja(dibujos, [str(f["numero"]) for f in clave], "hoja_a_ciegas.png", columnas=6, pix=230)
    hoja(dibujos, [f"{f['numero']} · {'Mano' if f['quien'] == 'mano' else 'Diseñador'}" for f in clave],
         "hoja_rotulada.png", columnas=6, pix=230)
    guardar("clave.json", clave)


def angulos(valores, umbral):
    validos = [v for v in valores if v is not None]
    return dict(media=float(np.mean(validos)) if validos else None,
                peor=max(validos, default=None), dentro=sum(v <= umbral for v in validos),
                total=len(valores), sin_ajuste=len(valores) - len(validos))


def resumen_perspectiva(filas):
    salidas = {}
    for tipo in (*TIPOS, "todos"):
        grupo = [f["perspectiva"] for f in filas if tipo == "todos" or f["escena"]["tipo"] == tipo]
        rectas = angulos([d["grados"] for f in grupo for d in f["rectas"]], 2)
        fugas = angulos([d for f in grupo for d in f["fugas"].values()], 5)
        elipses = angulos([d["diferencia"] for f in grupo for d in f["elipses"].values()], 5)
        pasa = (rectas["media"] is not None and rectas["media"] <= 2 and not rectas["sin_ajuste"] and
                all(p["dentro"] >= .90 * p["total"] and not p["sin_ajuste"] for p in (fugas, elipses)))
        salidas[tipo] = dict(rectas=rectas, fugas=fugas, elipses=elipses, pasa=pasa)
    return salidas


def examen(referencia, ref, duraciones):
    t0 = time.monotonic()
    control = cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True)
    hechos, filas = [], []
    for i, r in enumerate(dibujar_lista(escenas(SEM_EXAMEN, 4), MANO_EXAMEN, duraciones), 1):
        hechos.append(r)
        fila = medir(r)
        filas.append(fila)
        print(f"{i}/36 {r['escena']['tipo']} {r['escena']['altura']}: forma {fila['forma']['media']:.2%}", flush=True)
    notas = np.array([f["forma"]["media"] for f in filas])
    forma = dict(media=float(notas.mean()), peor=float(notas.max()), peor_dibujo=int(notas.argmax()) + 1,
                 pasa=bool(notas.mean() <= .02 and notas.max() <= .05 and not any(f["forma"]["ausentes"] for f in filas)))
    perspectiva = resumen_perspectiva(filas)
    muestras = [cm.normalizar(cm.a_tiempo(r["dibujo"])) for r in hechos]
    nat = cm.tn.calificar(muestras, ref, "mano_v15_c3_solidos")
    test = cm.tn.calificar([b["trazos"] for b in control], ref, "control_disenadores")
    naturalidad = dict(total=nat["total"], control=test["total"], pasa=nat["total"] >= 80,
                       por_rasgo={k: v["nota"] if v else None for k, v in nat["por_rasgo"].items()})
    ocultas = [f["visibilidad"] for f in filas]
    nivel = dict(_como=f"{COMANDO} examen", semilla_escenas=SEM_EXAMEN, semilla_mano=MANO_EXAMEN,
                 forma=forma, perspectiva=perspectiva, naturalidad=naturalidad,
                 visibilidad=dict(puntos_rayo=sum(v["puntos_rayo"] for v in ocultas),
                                  desacuerdos=sum(v["desacuerdos"] for v in ocultas),
                                  trazos_ocultos=sum(v["trazos_ocultos"] for v in ocultas),
                                  todos_antes_del_contorno=all(v["antes_del_contorno"] for v in ocultas),
                                  grosor_max_relativo=max(v["grosor_max_relativo"] for v in ocultas)),
                 trazos_total=sum(f["trazos"] for f in filas), trazos_red=sum(f["trazos_red"] for f in filas),
                 bocetos_referencia=len(referencia), bocetos_control=len(control), dibujos=filas,
                 segundos=round(time.monotonic() - t0, 2))
    guardar("examen.json", nivel)
    titulo = lambda r: f"{NOMBRES[r['escena']['tipo']]} · {r['escena']['altura']}"
    hoja([r["dibujo"] for r in hechos], [f"{i} · {titulo(r)}" for i, r in enumerate(hechos, 1)],
         "hoja_examen.png", columnas=6, pix=220)
    ciegas(hechos, control)
    print("Forma:", forma, "\nPerspectiva:", perspectiva, "\nNaturalidad:", naturalidad, flush=True)


def marco_fijo(vistas, llenado):
    todo = np.concatenate([L.P for r in vistas for L in r["lineas"]])
    lo, hi = todo.min(0), todo.max(0)
    escala = llenado * cm.CELDA / max(hi - lo)
    return escala, cm.CELDA / 2 - escala * (lo + hi) / 2


def vistas(duraciones):
    dibujos, titulos = [], []
    mano = nuevo_dibujante(36000)
    for i, tipo in enumerate(TIPOS):
        ajustes = (("desde arriba", 31., 28.), ("altura media", 15., 36.), ("desde abajo", -29., -26.))
        lista = [proyectar(dict(tipo=tipo, tam=(1.15, 1.35, 1.15), giro=(yaw, 0., 0.),
                                distancia=4.6, elevacion=elevacion)) for _, elevacion, yaw in ajustes]
        marco = marco_fijo(lista, .85)
        for j, (r, (nombre, _, _)) in enumerate(zip(lista, ajustes)):
            mano.semilla = 36000 + 7 * i + j
            dibujos.append(dibujar(r, mano.semilla, mano, duraciones, marco)["dibujo"])
            titulos.append(f"{NOMBRES[tipo]} · {nombre}")
    hoja(dibujos, titulos, "hoja_vistas.png")


def giros(duraciones):
    medidas = {}
    vueltas = np.arange(48) * (360 / 48)
    for i, tipo in enumerate(TIPOS):
        semilla = 37000 + 1000 * i
        mano = nuevo_dibujante(semilla)
        lista = [proyectar(dict(tipo=tipo, tam=(1., 1.42, 1.), giro=(float(a), 26., 0.),
                                distancia=4.6, elevacion=20.0)) for a in vueltas]
        marco = marco_fijo(lista, .86)
        cuadros, fichas = [], []
        for a, r in zip(vueltas, lista):
            r = dibujar(r, semilla, mano, duraciones, marco)
            d = r["dibujo"]
            cuadros.append(cuadro(d, 420))
            fichas.append(dict(grados=float(a), trazos=len(d), red=sum(s["por_la_mano"] for s in d),
                               ocultos=sum(s["tipo"] == "oculta" for s in d)))
        cuadros[0].save(AQUI / f"{tipo}_girando.gif", save_all=True, append_images=cuadros[1:],
                        loop=0, duration=90, disposal=2)
        muestra = np.linspace(0, 42, 9, dtype=int)
        hoja([cuadros[j].resize((220, 220), Image.Resampling.LANCZOS) for j in muestra],
             [f"{vueltas[j]:g}°" for j in muestra], f"tira_{tipo}.png", pix=220)
        medidas[tipo] = dict(semilla_mano=semilla, cuadros=fichas)
        print(f"{NOMBRES[tipo]}: {len(cuadros)} cuadros", flush=True)
    guardar("giros.json", dict(_como=f"{COMANDO} giros", solidos=medidas))


def desarrollo(duraciones):
    hechos = list(dibujar_lista(escenas(17, 1), 16000, duraciones))
    filas = [medir(r) for r in hechos]
    guardar("desarrollo.json", dict(_como=f"{COMANDO} desarrollo", dibujos=filas, perspectiva=resumen_perspectiva(filas)))
    hoja([r["dibujo"] for r in hechos], [f"{NOMBRES[r['escena']['tipo']]} · {r['escena']['altura']}" for r in hechos],
         "desarrollo.png")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fase", choices=("desarrollo", "examen", "vistas", "giros"))
    fase = p.parse_args().fase
    referencia = cm.cargar_opensketch(cm.REFERENCIA, con_etiquetas=True)
    ref, _, duraciones = preparar(referencia)
    if fase == "desarrollo":
        desarrollo(duraciones)
    elif fase == "examen":
        examen(referencia, ref, duraciones)
    elif fase == "vistas":
        vistas(duraciones)
    else:
        giros(duraciones)


if __name__ == "__main__":
    main()
