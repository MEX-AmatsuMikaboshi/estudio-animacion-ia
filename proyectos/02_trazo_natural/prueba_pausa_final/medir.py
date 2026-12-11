"""Compara el filtro de T08 con y sin conservar el penúltimo punto quieto."""

import importlib.util
import json
import os
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CARPETA = Path(__file__).resolve().parent
PROYECTO = CARPETA.parent
ANTERIOR = PROYECTO / "prueba_grabacion_5px"
RUTA = CARPETA / "dibujos.npz"
VERSIONES = ("mano_original", "mano_5px", "mano_5px_con_pausa")
ROTULOS = ("Original", "Piso de 5 px", "Piso de 5 px con pausa")
CATEGORIAS = {"circle": "Círculo", "square": "Cuadrado", "triangle": "Triángulo",
              "hexagon": "Hexágono", "star": "Estrella"}


def cargar_medidor_anterior():
    spec = importlib.util.spec_from_file_location("medir_t11_anterior", ANTERIOR / "medir.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def filtrar(trazo, escala, grabar):
    # La columna de índices permite distinguir puntos repetidos también en el tiempo.
    numerado = np.column_stack((trazo, np.arange(len(trazo))))
    indices = grabar(numerado, escala)[:, -1].astype(int)
    penultimo = len(trazo) - 2
    con_pausa = indices
    if len(trazo) >= 3 and indices[-2] != penultimo and np.array_equal(trazo[-2, :2], trazo[-1, :2]):
        con_pausa = np.insert(indices, len(indices) - 1, penultimo)
    return indices, con_pausa


def pausa_ms(trazo):
    return float(trazo[-1, 2] - trazo[-2, 2]) if np.array_equal(trazo[-2, :2], trazo[-1, :2]) else None


def resumir(anterior, trazos):
    pausas = [pausa_ms(trazo) for trazo, _ in trazos]
    positivas = [pausa for pausa in pausas if pausa is not None and pausa > 0]
    return {
        **anterior.resumir(trazos),
        "finales_quietos": sum(pausa is not None for pausa in pausas),
        "finales_quietos_con_tiempo_positivo": len(positivas),
        "finales_quietos_con_tiempo_positivo_pct": 100 * len(positivas) / len(trazos),
        "intervalo_final_quieto_positivo_mediana_ms": float(np.median(positivas)) if positivas else None,
    }


def medir(anterior, grabar):
    grupos, categorias, ejemplos = defaultdict(list), defaultdict(list), defaultdict(list)
    cambios, duraciones = Counter(), defaultdict(list)
    origen = anterior.NIVEL_2 / "dibujos.npz"
    with np.load(origen) as original:
        copia = {clave: original[clave] for clave in original.files}
    meta = json.loads(str(copia["meta"]))["dibujos"]
    for dibujo in meta:
        grupo, categoria, clave, escala = (dibujo[k] for k in ("grupo", "categoria", "clave", "escala"))
        puntos = copia[clave]
        cortes = np.flatnonzero(np.diff(puntos[:, 3])) + 1
        para_juez = []
        for numero, filas in enumerate(np.split(puntos, cortes)):
            trazo = filas[:, :3]
            if dibujo["origen"] == "persona":
                grupos[grupo, "persona"].append((trazo, escala))
                if grupo == "examen":
                    categorias[categoria, "persona"].append((trazo, escala))
                continue

            base, con_pausa = filtrar(trazo, escala, grabar)
            referencias = (trazo, trazo[base], trazo[con_pausa])
            for version, filtrado in zip(VERSIONES, referencias, strict=True):
                grupos[grupo, version].append((filtrado, escala))
                if grupo == "examen":
                    categorias[categoria, version].append((filtrado, escala))
            assert np.array_equal(con_pausa[[0, -1]], [0, len(trazo) - 1])
            assert np.all(np.diff(con_pausa) > 0) and np.all(np.diff(trazo[con_pausa, 2]) >= 0)
            assert len(con_pausa) >= len(base)
            if len(con_pausa) > len(base):
                assert np.array_equal(np.delete(con_pausa, -2), base) and con_pausa[-2] == len(trazo) - 2
                duracion = pausa_ms(trazo)
                assert duracion is not None and duracion >= 0
                duraciones[grupo].append(duracion)
                if grupo == "examen" and duracion > 0:
                    ejemplos[categoria].append((duracion, clave, numero, escala, referencias))

            # Mismo respaldo de la ronda anterior para mantener la muestra del juez.
            cambios[grupo, "rescate_piso"] += len(base) < 3
            cambios[grupo, "rescate_pausa"] += len(con_pausa) < 3
            para_juez.append(filas if len(con_pausa) < 3 else filas[con_pausa])

        if para_juez:
            copia[clave] = np.concatenate(para_juez)

    fuentes = ("persona", *VERSIONES)
    medidas = {
        "piso_px": 5,
        "por_grupo": {
            grupo: {
                **{version: resumir(anterior, grupos[grupo, version]) for version in fuentes},
                "penultimos_recuperados": len(duraciones[grupo]),
                "penultimos_recuperados_con_tiempo_positivo": sum(pausa > 0 for pausa in duraciones[grupo]),
                "tiras_con_respaldo_para_el_juez": {
                    "mano_5px": cambios[grupo, "rescate_piso"],
                    "mano_5px_con_pausa": cambios[grupo, "rescate_pausa"],
                },
            }
            for grupo in anterior.GRUPOS
        },
        "examen_por_categoria": {
            categoria: {version: resumir(anterior, categorias[categoria, version]) for version in fuentes}
            for categoria in CATEGORIAS
        },
    }
    datos_anteriores = json.loads((ANTERIOR / "medicion.json").read_text(encoding="utf8"))["nivel_2"]
    for grupo in anterior.GRUPOS:
        for version in fuentes[:-1]:
            control = datos_anteriores[grupo][version]
            assert all(medidas["por_grupo"][grupo][version][k] == valor for k, valor in control.items())
    medidas["control_reprodujo_todos_los_grupos_y_medidas_anteriores"] = True
    temporal = RUTA.with_name("dibujos_temporal.npz")
    np.savez_compressed(temporal, **copia)
    temporal.replace(RUTA)
    return medidas, ejemplos


def como_entero(numero):
    return f"{numero:.0f}"


def lamina(anterior, ejemplos):
    img = Image.new("L", (1440, 920), 255)
    pluma = ImageDraw.Draw(img)
    grande, medio, chico = [anterior.tipografia(n) for n in (41, 25, 19)]
    pluma.text((54, 34), "El último instante del trazo", font=grande, fill=24)
    pluma.text((54, 91), "Dos ejemplos del examen. Un tramo horizontal en el gráfico indica que la punta se queda quieta.",
               font=chico, fill=62)
    elegidos = []
    for fila, categoria in enumerate(("circle", "star")):
        candidatos = sorted(ejemplos[categoria], key=lambda ejemplo: ejemplo[:3])
        duracion, clave, numero, escala, versiones = candidatos[len(candidatos) // 2]
        elegidos.append({"categoria": categoria, "clave": clave, "trazo_indice": numero, "intervalo_ms": duracion})
        niveles_y = 163 + fila * 352
        pluma.text((54, niveles_y), CATEGORIAS[categoria], font=medio, fill=24)
        pluma.text((54, niveles_y + 180), f"Pausa original\n{como_entero(duracion)} ms", font=chico, fill=62, spacing=5)

        trazo = versiones[0]
        puntos = trazo[:, :2] - trazo[:, :2].min(axis=0)
        puntos *= 103 / np.ptp(puntos, axis=0).max()
        puntos += [62, niveles_y + 51]
        pluma.line([tuple(punto) for punto in puntos], width=2, fill=83, joint="curve")
        px, py = puntos[-1]
        pluma.ellipse((px - 4, py - 4, px + 4, py + 4), fill=24)

        final = trazo[-1]
        antes = max(80., duracion * 2.5)
        for version in versiones:
            inicio = np.searchsorted(version[:, 2], final[2] - antes, side="right") - 1
            antes = max(antes, float(final[2] - version[max(0, inicio), 2]))
        # Los tres paneles de cada figura comparten los mismos ejes.
        series = []
        for version in versiones:
            tiempos = final[2] - version[:, 2]
            recorte = tiempos <= antes
            separacion = np.linalg.norm((version[recorte, :2] - final[:2]) * escala, axis=1)
            series.append((tiempos[recorte], separacion))
        maximo = max(max(distancias) for _, distancias in series) * 1.10
        for columna, (rotulo, (tiempos, distancias)) in enumerate(zip(ROTULOS, series, strict=True)):
            x, ancho = 289 + 382 * columna, 326
            y, alto = niveles_y + 231, 155
            pluma.text((x + ancho / 2, niveles_y + 16), rotulo, anchor="mm", font=medio, fill=24)
            pluma.line((x, y - alto, x, y, x + ancho, y), fill=163, width=2)
            pluma.text((x - 10, y - alto), como_entero(maximo), anchor="rm", font=chico, fill=62)
            pluma.text((x - 10, y), "0", anchor="rm", font=chico, fill=62)
            pluma.text((x - 10, y - alto - 24), "px", anchor="rm", font=chico, fill=62)
            pluma.text((x, y + 13), f"−{como_entero(antes)} ms", font=chico, fill=62)
            pluma.text((x + ancho, y + 13), "0 ms", anchor="rt", font=chico, fill=62)
            coordenadas = list(zip(x + ancho * (1 - tiempos / antes), y - alto * distancias / maximo))
            pluma.line(coordenadas, fill=39, width=3, joint="curve")
            for cx, cy in coordenadas:
                pluma.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=39)

    pluma.line((54, 837, 1386, 837), fill=205, width=1)
    pluma.text((54, 861), "Cada punto es una posición guardada. Los píxeles indican la distancia a la punta cuando acaba el trazo.",
               font=chico, fill=62)
    img.save(CARPETA / "comparacion.png")
    return elegidos


def main():
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    anterior = cargar_medidor_anterior()
    previo = anterior.cargar(PROYECTO / "nivel_3_rasgos" / "examen_intento4" / "preparar.py", "grabar_t08")
    medidas, ejemplos = medir(anterior, previo.grabar)
    medidas["piso_px"] = previo.PISO_PX
    medidas["ejemplos_de_la_lamina"] = lamina(anterior, ejemplos)
    ruta = CARPETA / "medicion.json"
    ruta.write_text(json.dumps(medidas, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    for nombre, datos in medidas["por_grupo"]["examen"].items():
        print(f"{nombre}: {json.dumps(datos, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
