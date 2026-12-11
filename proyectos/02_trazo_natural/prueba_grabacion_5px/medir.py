"""Mide el filtro de T08 sobre las colecciones guardadas de T06 y T07.

Desde la raíz: python -I proyectos/02_trazo_natural/prueba_grabacion_5px/medir.py
"""
import importlib.util
import json
import os
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CARPETA = Path(__file__).resolve().parent
PROYECTO = CARPETA.parent
NIVEL_1 = PROYECTO / "nivel_1_mano" / "examen_intento4"
NIVEL_2 = PROYECTO / "nivel_2_figuras" / "examen_intento4"
GRUPOS = ("entreno", "validacion", "examen")
MUESTRAS = (
    ("nivel_1", "line", "Línea"),
    ("nivel_1", "zigzag", "Zigzag"),
    ("nivel_2", "circle", "Círculo"),
    ("nivel_2", "star", "Estrella"),
)


def cargar(ruta, nombre):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def trazos_cortados(puntos, inicio):
    return [puntos[a:b] for a, b in zip(inicio[:-1], inicio[1:])]


def nivel_1(grabar, redondear):
    rng_base = np.random.default_rng(9062)
    rng_piso = np.random.default_rng(9062)
    with np.load(NIVEL_1 / "pares.npz") as z:
        assert len(set(z["id"])) == len(z["id"])
        series = {k: trazos_cortados(z[k], z["inicio_" + k]) for k in ("persona", "mano", "continua")}
        for i, (cat, grupo, escala) in enumerate(zip(z["categoria"], z["grupo"], z["escala"])):
            crudo = series["continua"][i]
            base_rehecha = redondear(crudo.astype(float), escala, rng_base).astype(np.float32)
            con_piso = redondear(grabar(crudo, escala), escala, rng_piso).astype(np.float32)
            base = series["mano"][i]
            yield cat, grupo, escala, [series["persona"][i]], [base], [con_piso], np.array_equal(base, base_rehecha)


def dividir_dibujo(puntos):
    cortes = np.flatnonzero(np.diff(puntos[:, 3])) + 1
    return np.split(puntos[:, :3], cortes)


def nivel_2(grabar):
    with np.load(NIVEL_2 / "dibujos.npz") as z:
        meta = json.loads(str(z["meta"]))["dibujos"]
        personas = set()
        for dibujo in meta:
            trazos = dividir_dibujo(z[dibujo["clave"]])
            categoria, grupo, escala = (dibujo[k] for k in ("categoria", "grupo", "escala"))
            if dibujo["origen"] == "persona":
                assert dibujo["id"] not in personas
                personas.add(dibujo["id"])
                yield categoria, grupo, escala, trazos, [], [], None
            else:
                filtrados = [grabar(a, escala).astype(np.float32) for a in trazos]
                yield categoria, grupo, escala, [], trazos, filtrados, None


def resumir(grupo):
    pasos = np.concatenate([np.linalg.norm(np.diff(puntos[:, :2].astype(float), axis=0), axis=1) * escala
                            for puntos, escala in grupo])
    return {
        "trazos": len(grupo),
        "puntos": sum(len(a) for a, _ in grupo),
        "puntos_mediana": float(np.median([len(a) for a, _ in grupo])),
        "pasos_de_1_a_menos_de_5_pct": 100 * float(np.mean((pasos >= 1 - 0.0001) & (pasos < 5 - 0.0001))),
        "pasos_mediana_px": float(np.median(pasos)),
        "trazos_de_menos_de_3_puntos": sum(len(a) < 3 for a, _ in grupo),
        "ultimo_punto_quieto_pct": 100 * float(np.mean([np.array_equal(a[-1, :2], a[-2, :2]) for a, _ in grupo])),
    }


def medir(datos):
    agrupados = defaultdict(list)
    ejemplos = defaultdict(list)
    reproduccion = defaultdict(lambda: {"originales": 0, "iguales_punto_a_punto": 0})
    for cat, grupo, escala, personas, base, filtrados, coincide in datos:
        if coincide is not None:
            reproduccion[grupo]["originales"] += 1
            reproduccion[grupo]["iguales_punto_a_punto"] += int(coincide)
        for nombre, trazos in (("persona", personas), ("mano_original", base), ("mano_5px", filtrados)):
            agrupados[grupo, nombre].extend((a, escala) for a in trazos)
        for a, b in zip(base, filtrados, strict=True):
            assert np.array_equal(a[[0, -1]], b[[0, -1]])
            assert np.all(np.diff(b[:, 2]) >= 0)
        if grupo == "examen" and base:
            diferencia = sum(len(a) for a in base) - sum(len(a) for a in filtrados)
            ejemplos[cat].append((diferencia, base, filtrados))
    por_grupo = {}
    for grupo in GRUPOS:
        fila = {nombre: resumir(agrupados[grupo, nombre]) for nombre in ("persona", "mano_original", "mano_5px")}
        antes, despues = fila["mano_original"]["puntos"], fila["mano_5px"]["puntos"]
        fila["puntos_reducidos_pct"] = 100 * (antes - despues) / antes
        por_grupo[grupo] = fila
    muestras = {}
    for cat, candidatos in ejemplos.items():
        orden = sorted(candidatos, key=lambda muestra: muestra[0])
        _, antes, despues = orden[len(orden) // 2]
        muestras[cat] = antes, despues
    return por_grupo, muestras, dict(reproduccion)


def tipografia(tamano):
    try:
        return ImageFont.truetype("arial.ttf", tamano)
    except OSError:
        return ImageFont.load_default()


def lamina(series):
    img = Image.new("L", (1200, 850), 255)
    lienzo = ImageDraw.Draw(img)
    titulo, texto, nota = tipografia(37), tipografia(23), tipografia(17)
    lienzo.text((55, 30), "Cómo cambia el trazo con el piso de 5 px", font=titulo, fill=22)
    lienzo.text((55, 85), "Cada punto gris es una posición guardada. Las dos columnas muestran el mismo dibujo.",
                font=nota, fill=58)
    lienzo.text((510, 142), "Original", font=texto, fill=22, anchor="mm")
    lienzo.text((890, 142), "Con piso de 5 px", font=texto, fill=22, anchor="mm")
    for fila, (nivel, categoria, rotulo) in enumerate(MUESTRAS):
        antes, despues = series[nivel][categoria]
        xy = np.concatenate(antes)[:, :2]
        minimo, maximo = xy.min(axis=0), xy.max(axis=0)
        centro = (minimo + maximo) / 2
        escala = min(275 / max(0.02, maximo[0] - minimo[0]), 115 / max(0.02, maximo[1] - minimo[1]))
        y = 238 + 159 * fila
        lienzo.line((55, y - 77, 1145, y - 77), fill=220, width=1)
        lienzo.text((55, y - 12), rotulo, font=texto, fill=22)
        for x, trazos in ((510, antes), (890, despues)):
            for a in trazos:
                puntos = (a[:, :2] - centro) * escala + [x, y]
                lienzo.line([tuple(p) for p in puntos], fill=65, width=2)
                for px, py in puntos:
                    lienzo.ellipse((px - 2, py - 2, px + 2, py + 2), fill=132)
    img.save(CARPETA / "comparacion.png")


def main():
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    previo = cargar(PROYECTO / "nivel_3_rasgos" / "examen_intento4" / "preparar.py", "grabacion_t08")
    import trazo_mano

    n1, muestras_1, reproduccion = medir(nivel_1(previo.grabar, trazo_mano.a_pixeles))
    n2, muestras_2, _ = medir(nivel_2(previo.grabar))
    resultado = {
        "piso_px": previo.PISO_PX,
        "orden": {"nivel_1": "filtrar y redondear", "nivel_2": "filtrar puntos ya redondeados"},
        "reproduccion_nivel_1_sin_piso": reproduccion,
        "nivel_1": n1,
        "nivel_2": n2,
    }
    salida = json.dumps(resultado, ensure_ascii=False, indent=2)
    (CARPETA / "medicion.json").write_text(salida + "\n", encoding="utf8")
    print(salida)
    lamina({"nivel_1": muestras_1, "nivel_2": muestras_2})


if __name__ == "__main__":
    main()
