"""Mide el efecto de redondear los puntos interpolados, solo en validación y CPU."""

import csv
import importlib.util
import json
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_muestreo_temporal"
spec = importlib.util.spec_from_file_location("medir_muestreo_temporal", ANTERIOR / "medir.py")
temporal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(temporal)

import numpy as np
from PIL import Image, ImageDraw
from scipy.stats import rankdata

BASE, PAREJO = temporal.VERSIONES
CUADRICULA = "parejo_en_cuadricula"
VECINOS = np.array([(1, 0), (-1, 0), (0, 1), (0, -1)])


def volver_a_cuadricula(trazo, corte, escala, origen):
    nuevo = trazo.copy()
    interior_px = (trazo[1:corte, :2] - origen) * escala
    celdas = np.rint(interior_px)
    final = np.rint((trazo[corte, :2] - origen) * escala)
    ajuste_pausa = bool(len(celdas) and np.array_equal(celdas[-1], final))
    if ajuste_pausa:
        # Escoge el punto más cercano fuera de la celda final para conservar el instante de parada.
        opciones = final + VECINOS
        celdas[-1] = opciones[np.argmin(np.sum((opciones - interior_px[-1]) ** 2, axis=1))]
    nuevo[1:corte, :2] = origen + celdas / escala
    for indice in (0, corte):
        # Si coincide una celda, conserva también la representación numérica del extremo.
        celda = np.rint((trazo[indice, :2] - origen) * escala)
        nuevo[1:corte, :2][np.all(celdas == celda, axis=1)] = trazo[indice, :2]
    assert np.array_equal(nuevo[:, 2], trazo[:, 2])
    assert np.array_equal(nuevo[0], trazo[0]) and np.array_equal(nuevo[corte:], trazo[corte:])
    assert temporal.fin_del_movimiento(nuevo) == corte
    return nuevo, ajuste_pausa


def preparar(meta, datos):
    redondeados = {}
    verificacion = {"dibujos_con_cuadricula_verificada": 0, "puntos_interiores": 0,
                    "puntos_al_ajustar_pausa": 0, "trazos_con_pausa_final": 0}
    errores_px = []
    for fila in meta["dibujos"]:
        clave = fila["clave"]
        parejos = datos[PAREJO][clave]
        if fila["origen"] == "persona":
            redondeados[clave] = parejos
            continue
        origen = datos[BASE][clave][0][0, :2]
        escala = fila["escala"]
        redondeados[clave] = []
        for base, parejo in zip(datos[BASE][clave], parejos, strict=True):
            corte = temporal.fin_del_movimiento(base)
            nuevo, ajustado = volver_a_cuadricula(parejo, corte, escala, origen)
            for trazo in (base, nuevo):
                celdas = (trazo[:, :2] - origen) * escala
                assert np.allclose(celdas, np.rint(celdas), rtol=0, atol=1e-4)
            redondeados[clave].append(nuevo)
            distancia_px = np.linalg.norm((nuevo[1:corte, :2] - parejo[1:corte, :2]) * escala, axis=1)
            errores_px.extend(distancia_px)
            verificacion["puntos_interiores"] += len(distancia_px)
            verificacion["puntos_al_ajustar_pausa"] += ajustado
            verificacion["trazos_con_pausa_final"] += corte < len(base) - 1
        verificacion["dibujos_con_cuadricula_verificada"] += 1
    verificacion["desplazamiento_medio_px"] = float(np.mean(errores_px))
    verificacion["desplazamiento_maximo_px"] = float(np.max(errores_px))
    return redondeados, verificacion


def comparar(probabilidades, y, ids, referencia):
    persona, mano = y == 1, y == 0
    n_h, n_m = int(persona.sum()), int(mano.sum())
    _, local = np.unique(ids[mano], return_inverse=True)
    conteos = np.bincount(local)
    replicas = np.random.default_rng(7211).integers(0, len(conteos), size=(5000, len(conteos)))
    acierto_referencia = (probabilidades[referencia][mano] <= .5).astype(int)
    resultados = {}
    for nombre, p in probabilidades.items():
        acierto_mano = p[mano] <= .5
        acierto_persona = float(np.mean(p[persona] > .5))
        cambios = acierto_mano.astype(int) - acierto_referencia
        diferencia = np.bincount(local, weights=cambios)
        remuestreos = 50 * diferencia[replicas].sum(axis=1) / conteos[replicas].sum(axis=1)
        auc = (rankdata(p)[persona].sum() - n_h * (n_h + 1) / 2) / (n_h * n_m)
        resultados[nombre] = {
            "exactitud_balanceada_pct": 50 * (acierto_persona + float(acierto_mano.mean())),
            "persona_identificada_pct": 100 * acierto_persona,
            "mano_identificada_pct": 100 * float(acierto_mano.mean()),
            "auc_persona_vs_mano": float(auc),
            "cambio_en_puntos_vs_referencia": 50 * float(cambios.mean()),
            "intervalo_del_95_pct_por_dibujos_de_mano": np.quantile(remuestreos, [.025, .975]).tolist(),
        }
    return resultados


def pasos_adicionales(meta, datos):
    resultados = {}
    for nombre, dibujos in datos.items():
        pasos = np.concatenate([
            np.linalg.norm(np.diff(trazo[:, :2], axis=0), axis=1) * fila["escala"]
            for fila in meta["dibujos"] if fila["origen"] == "mano" for trazo in dibujos[fila["clave"]]
        ])
        resultados[nombre] = {"total": len(pasos), "quietos": int(np.count_nonzero(pasos == 0)),
                              "mayores_de_0_menores_de_1_px": int(np.count_nonzero((pasos > 0) & (pasos < 1 - 1e-4)))}
    return resultados


def guardar_probabilidades(meta, probabilidades, y, ids, ruta):
    conteos = {}
    with ruta.open("w", newline="", encoding="utf8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(("dibujo", "trazo_en_muestra", "figura", "origen", *probabilidades))
        for pos, i in enumerate(ids):
            fila = meta["dibujos"][i]
            conteos[i] = conteos.get(i, 0) + 1
            assert y[pos] == (fila["origen"] == "persona")
            escritor.writerow((fila["clave"], conteos[i], fila["categoria"], fila["origen"],
                               *(float(p[pos]) for p in probabilidades.values())))


def lamina(meta, datos, claves):
    imagen = Image.new("L", (1290, 774), 255)
    dibujo = ImageDraw.Draw(imagen)
    grande, media, chica = map(temporal.anterior.tipografia, (39, 24, 19))
    dibujo.text((38, 27), "Los mismos puntos antes y después de redondear", fill=24, font=grande)
    dibujo.text((38, 81), "Las dos columnas de la derecha guardan exactamente los mismos instantes.", fill=56, font=chica)
    centros = (300, 659, 1018)
    for cx, rotulo in zip(centros, ("Piso de 5 px con pausa", "Tiempo parejo", "Tiempo parejo en cuadrícula"), strict=True):
        dibujo.text((cx, 137), rotulo, anchor="mt", fill=24, font=media)
    escalas = {f["clave"]: f["escala"] for f in meta["dibujos"]}
    for fila, ejemplo in enumerate(claves):
        clave = ejemplo["clave"]
        trazos = [datos[nombre][clave][0] for nombre in (BASE, PAREJO, CUADRICULA)]
        xys = np.concatenate([a[:, :2] for a in trazos])
        centro = (xys.min(axis=0) + xys.max(axis=0)) / 2
        escala = 168 / np.ptp(xys, axis=0).max()
        arriba = 189 + 220 * fila
        dibujo.text((38, arriba + 66), temporal.CATEGORIAS[ejemplo["categoria"]], fill=24, font=media)
        dibujo.text((38, arriba + 100), f"{len(trazos[0])} puntos", fill=56, font=chica)
        for cx, trazo in zip(centros, trazos, strict=True):
            puntos = (trazo[:, :2] - centro) * escala + [cx, arriba + 85]
            dibujo.line([tuple(p) for p in puntos], fill=139, width=2)
            for x, y in puntos:
                dibujo.ellipse((x - 2, y - 2, x + 2, y + 2), fill=28)

    clave = claves[1]["clave"]
    parejo, cuadricula = (datos[nombre][clave][0] for nombre in (PAREJO, CUADRICULA))
    a = temporal.fin_del_movimiento(parejo)
    origen = datos[BASE][clave][0][0, :2]
    px = (parejo[1:a, :2] - origen) * escalas[clave]
    ajustados = np.rint((cuadricula[1:a, :2] - origen) * escalas[clave])
    i = int(np.argmax(np.linalg.norm(ajustados - px, axis=1)))
    dibujo.text((38, 640), "Ampliación", fill=24, font=media)
    dibujo.text((38, 679), "Un punto de la estrella", fill=56, font=chica)
    for cx, punto in zip(centros[1:], (px[i], ajustados[i]), strict=True):
        for desplazamiento in range(-2, 3):
            x = cx + 22 * desplazamiento
            y = 689 + 22 * desplazamiento
            dibujo.line((x, 645, x, 733), fill=204)
            dibujo.line((cx - 44, y, cx + 44, y), fill=204)
        x, y = (punto - ajustados[i]) * 22 + [cx, 689]
        dibujo.ellipse((x - 4, y - 4, x + 4, y + 4), fill=24)
    imagen.save(CARPETA / "comparacion.png")


def main():
    temporal.torch.set_num_threads(4)
    examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "examen_t07")
    meta, datos = temporal.leer_validacion()
    datos[CUADRICULA], verificacion = preparar(meta, datos)
    probabilidades, y, ids, epoca = temporal.pasar_juez(examen, meta, datos)
    comparacion = comparar(probabilidades, y, ids, PAREJO)
    previo = json.loads((ANTERIOR / "medicion.json").read_text(encoding="utf8"))
    for nombre in temporal.VERSIONES:
        esperado = previo["juez"]["todas"][nombre]["exactitud_balanceada_pct"]
        assert np.isclose(comparacion[nombre]["exactitud_balanceada_pct"], esperado, rtol=0, atol=1e-9)
    resultado = {
        "particion": temporal.GRUPO, "epoca_juez_fijo": epoca, "dibujos_puntuados": len(np.unique(ids)),
        "trazos_persona": int((y == 1).sum()), "trazos_mano": int((y == 0).sum()),
        "referencia_del_cambio": PAREJO, "verificacion": verificacion, "juez": comparacion,
        "medidas_independientes": temporal.medidas_independientes(examen, meta, datos),
        "conteos_de_pasos": pasos_adicionales(meta, datos),
    }
    assert resultado["conteos_de_pasos"][CUADRICULA]["mayores_de_0_menores_de_1_px"] == 0
    lamina(meta, datos, previo["ejemplos_de_la_lamina"])
    guardar_probabilidades(meta, probabilidades, y, ids, CARPETA / "por_trazo.csv")
    texto = json.dumps(resultado, ensure_ascii=False, indent=2) + "\n"
    (CARPETA / "medicion.json").write_text(texto, encoding="utf8")
    print(texto, end="")


if __name__ == "__main__":
    main()
