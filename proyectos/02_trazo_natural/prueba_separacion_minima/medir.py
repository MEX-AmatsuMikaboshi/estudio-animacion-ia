"""Control emparejado de distancia entre puntos en la validación de nivel 2."""

import importlib.util
import json
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
MEZCLAS = CARPETA.parent / "prueba_cuadricula"
TEMPORAL = CARPETA.parent / "prueba_muestreo_temporal"

spec = importlib.util.spec_from_file_location("control_muestreo", TEMPORAL / "medir.py")
temporal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(temporal)

import numpy as np
from PIL import Image, ImageDraw

intervalos = temporal.anterior.cargar(MEZCLAS / "probar_intervalos.py", "mezclas_validacion")
cuadricula = intervalos.cuadricula
BASE, PAREJO = temporal.VERSIONES
MEZCLA = "mezcla_25_pct"
FIJO = "separacion_con_tiempos_de_mezcla"
ACOPLADO = "separacion_con_tiempos_del_recorrido"
PISO_PX = 5.0
TOLERANCIA_PX = 0.0001
OPCIONES = 17
MAX_PUNTOS = 2000


def separar(original, base, mezcla, escala, limite_px=None, peso_subpixel=0):
    corte = temporal.fin_del_movimiento(base)
    piso_base = np.linalg.norm(np.diff(base[:corte + 1, :2], axis=0), axis=1) * escala
    pisos = np.minimum(piso_base, PISO_PX)
    if not 0 < corte < MAX_PUNTOS:
        raise ValueError(f"Número de pasos en movimiento fuera del rango: {corte}")

    tiempos_base = base[:corte + 1, 2]
    tiempos_mezcla = mezcla[:corte + 1, 2]
    candidatos = np.linspace(tiempos_base, tiempos_mezcla, OPCIONES, axis=1)
    posiciones = np.stack([np.interp(candidatos, original[:, 2], eje)
                           for eje in original[:, :2].T], axis=-1)
    assert np.array_equal(posiciones[:, 0], base[:corte + 1, :2])
    assert np.array_equal(posiciones[:, -1], mezcla[:corte + 1, :2])
    coste_local = np.sum(((posiciones - posiciones[:, -1:, :]) * escala) ** 2, axis=-1)
    if limite_px is not None:
        coste_local[coste_local > limite_px ** 2] = np.inf
        # Un paso corto adicional pesa más que todos los desplazamientos admitidos del trazo.
        penalizacion = (corte + 1) * limite_px ** 2 + 1

    # Para cada candidato se guarda la secuencia previa de menor coste.
    anterior = np.zeros(candidatos.shape, dtype=int)
    coste = coste_local[0]
    for i in range(1, corte + 1):
        distancias = np.linalg.norm(posiciones[i, None] - posiciones[i - 1, :, None], axis=-1) * escala
        orden = candidatos[i, None] > candidatos[i - 1, :, None]
        cumple_piso = distancias >= pisos[i - 1] - TOLERANCIA_PX
        if limite_px is None:
            opciones = np.where(orden & cumple_piso, coste[:, None], np.inf)
        else:
            infracciones = ~cumple_piso + peso_subpixel * (distancias < 1 - TOLERANCIA_PX)
            opciones = np.where(orden, coste[:, None] + penalizacion * infracciones, np.inf)
        anterior[i] = opciones.argmin(axis=0)
        coste = coste_local[i] + opciones[anterior[i], np.arange(OPCIONES)]

    elecciones = np.empty(corte + 1, dtype=int)
    elecciones[corte] = coste.argmin()
    assert np.isfinite(coste[elecciones[corte]])
    for i in range(corte, 0, -1):
        elecciones[i - 1] = anterior[i, elecciones[i]]

    filas = np.arange(corte + 1)
    fijo = mezcla.copy()
    fijo[:corte + 1, :2] = posiciones[filas, elecciones]
    acoplado = fijo.copy()
    acoplado[:corte + 1, 2] = candidatos[filas, elecciones]
    pasos = np.linalg.norm(np.diff(fijo[:corte + 1, :2], axis=0), axis=1) * escala
    if limite_px is None:
        assert np.all(pasos >= pisos - TOLERANCIA_PX)
    else:
        assert np.max(np.linalg.norm((fijo[:, :2] - mezcla[:, :2]) * escala, axis=1)) <= limite_px + 1e-9
    for trazo in (fijo, acoplado):
        assert trazo.shape == base.shape and np.array_equal(trazo[0], base[0])
        assert np.array_equal(trazo[corte:], base[corte:])
        assert np.all(np.diff(trazo[:, 2]) > 0) and temporal.fin_del_movimiento(trazo) == corte
    assert np.array_equal(fijo[:, 2], mezcla[:, 2])
    assert np.array_equal(fijo[:, :2], acoplado[:, :2])
    return fijo, acoplado, pisos, pasos


def preparar(meta, datos, limite_px=None, peso_subpixel=0):
    variantes = {nombre: {} for nombre in (MEZCLA, FIJO, ACOPLADO)}
    verificacion = dict(trazos=0, puntos=0, pausas=0, pasos_en_movimiento=0,
                        pasos_con_piso_menor_de_5_px=0, de_esos_al_llegar_al_extremo=0,
                        pasos_en_movimiento_bajo_5_px=0, pasos_bajo_su_piso=0, trazos_con_posiciones_movidas=0)
    desplazamientos = []
    peor = {"distancia_px": -1.0}
    with np.load(temporal.NIVEL_2 / "dibujos.npz") as archivo:
        for fila in meta["dibujos"]:
            clave = fila["clave"]
            bases = datos[BASE][clave]
            if fila["origen"] == "persona":
                for dibujos in variantes.values():
                    dibujos[clave] = bases
                continue
            originales = temporal.anterior.dividir_dibujo(archivo[clave])
            for dibujos in variantes.values():
                dibujos[clave] = []
            for i, (original, base, parejo) in enumerate(zip(originales, bases, datos[PAREJO][clave], strict=True)):
                escala = fila["escala"]
                mezcla = intervalos.interpolar(original, base, parejo, .25)
                fijo, acoplado, pisos, pasos = separar(original, base, mezcla, escala, limite_px, peso_subpixel)
                for nombre, trazo in zip(variantes, (mezcla, fijo, acoplado), strict=True):
                    variantes[nombre][clave].append(trazo)
                bajos = pisos < PISO_PX - TOLERANCIA_PX
                delta = np.linalg.norm((fijo[:, :2] - mezcla[:, :2]) * escala, axis=1)
                punto = int(np.argmax(delta))
                if delta[punto] > peor["distancia_px"]:
                    peor = {"dibujo": clave, "figura": fila["categoria"], "trazo_desde_cero": i,
                            "punto_desde_cero": punto, "distancia_px": float(delta[punto]),
                            "extension_px": float(np.ptp(original[:, :2], axis=0).max() * escala),
                            "tiempo_mezcla_ms": float(mezcla[punto, 2]),
                            "tiempo_en_recorrido_ms": float(acoplado[punto, 2])}
                desplazamientos.extend(delta[1:len(pisos)])
                verificacion["trazos"] += 1
                verificacion["puntos"] += len(base)
                verificacion["pausas"] += len(pisos) < len(base) - 1
                verificacion["pasos_en_movimiento"] += len(pasos)
                verificacion["pasos_con_piso_menor_de_5_px"] += int(bajos.sum())
                verificacion["de_esos_al_llegar_al_extremo"] += int(bajos[-1])
                verificacion["pasos_en_movimiento_bajo_5_px"] += int(np.count_nonzero(pasos < PISO_PX - TOLERANCIA_PX))
                verificacion["pasos_bajo_su_piso"] += int(np.count_nonzero(pasos < pisos - TOLERANCIA_PX))
                verificacion["trazos_con_posiciones_movidas"] += int(np.any(delta > TOLERANCIA_PX))
    verificacion.update(puntos_interiores_movidos=int(np.count_nonzero(np.asarray(desplazamientos) > TOLERANCIA_PX)),
                        desplazamiento_interior_medio_px=float(np.mean(desplazamientos)),
                        desplazamiento_interior_percentil_95_px=float(np.quantile(desplazamientos, .95)),
                        mayor_desplazamiento=peor)
    return {BASE: datos[BASE], **variantes}, verificacion


def dibujar_comparacion(meta, datos):
    previa = json.loads((TEMPORAL / "medicion.json").read_text(encoding="utf8"))
    escalas = {f["clave"]: f["escala"] for f in meta["dibujos"]}
    imagen = Image.new("L", (1060, 705), 255)
    lienzo = ImageDraw.Draw(imagen)
    grande, media, chica = map(temporal.anterior.tipografia, (38, 25, 19))
    lienzo.text((36, 28), "La misma figura con los puntos más separados", fill=24, font=grande)
    lienzo.text((36, 82), "En negro grueso, los pasos con menos de 5 píxeles durante el movimiento.", fill=57, font=chica)
    for cx, nombre in zip((433, 785), ("Mezcla del 25 %", "Con separación mínima"), strict=True):
        lienzo.text((cx, 139), nombre, anchor="mt", fill=24, font=media)
    for i, ejemplo in enumerate(previa["ejemplos_de_la_lamina"]):
        clave = ejemplo["clave"]
        trazos = [datos[nombre][clave][0] for nombre in (MEZCLA, FIJO)]
        puntos = np.concatenate([a[:, :2] for a in trazos])
        centro = (puntos.max(axis=0) + puntos.min(axis=0)) / 2
        zoom = 182 / np.ptp(puntos, axis=0).max()
        arriba = 185 + i * 250
        lienzo.text((36, arriba + 60), temporal.CATEGORIAS[ejemplo["categoria"]], fill=24, font=media)
        lienzo.text((36, arriba + 99), f"{len(trazos[0])} puntos", fill=57, font=chica)
        for cx, trazo in zip((433, 785), trazos, strict=True):
            muestra = (trazo[:, :2] - centro) * zoom + (cx, arriba + 91)
            lienzo.line([tuple(xy) for xy in muestra], fill=136, width=2)
            corte = temporal.fin_del_movimiento(trazo)
            distancias = np.linalg.norm(np.diff(trazo[:corte + 1, :2], axis=0), axis=1) * escalas[clave]
            cortos = np.flatnonzero(distancias < PISO_PX - TOLERANCIA_PX)
            for k in cortos:
                lienzo.line([tuple(xy) for xy in muestra[k:k + 2]], fill=24, width=5)
            for x, y in muestra:
                lienzo.ellipse((x - 2, y - 2, x + 2, y + 2), fill=36)
            lienzo.text((cx, arriba + 202), f"{len(cortos)} pasos cortos", anchor="mt", fill=57, font=chica)
    imagen.save(CARPETA / "comparacion.png")


def hojas(meta, dibujos, prefijo="", semilla=94628):
    receta = temporal.anterior.cargar(temporal.PROYECTO / "prueba_grabacion_5px" / "repetir_nivel_2.py",
                                     "hoja_separacion")
    rng = np.random.default_rng(semilla)
    filas = []
    for origen in ("persona", "mano"):
        for i, categoria in enumerate(temporal.CATEGORIAS):
            candidatas = [f for f in meta["dibujos"] if f["origen"] == origen and f["categoria"] == categoria]
            filas.extend(candidatas[j] for j in rng.choice(len(candidatas), 3 if i < 2 else 2, replace=False))
    filas = [filas[i] for i in rng.permutation(len(filas))]
    celdas = [(None, dibujos[f["clave"]]) for f in filas]
    ids = list(range(1, len(filas) + 1))
    receta.hoja_gris(celdas, CARPETA / f"{prefijo}hoja_a_ciegas.png", tam=172, rotulos=[str(i) for i in ids])
    receta.hoja_gris(celdas, CARPETA / f"{prefijo}hoja_rotulada.png", tam=172,
                    rotulos=[f"{i} · {f['origen'].capitalize()}" for i, f in zip(ids, filas, strict=True)])
    clave = {i: {k: f[k] for k in ("origen", "categoria", "clave")} for i, f in zip(ids, filas, strict=True)}
    (CARPETA / f"{prefijo}clave.json").write_text(json.dumps(clave, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def main():
    temporal.torch.set_num_threads(4)
    examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "examen_t07")
    meta, datos = temporal.leer_validacion()
    datos, verificacion = preparar(meta, datos)
    prob, y, ids, epoca = temporal.pasar_juez(examen, meta, datos)
    juez = cuadricula.comparar(prob, y, ids, MEZCLA)
    medidas = temporal.medidas_independientes(examen, meta, datos)
    pasos = cuadricula.pasos_adicionales(meta, datos)
    previo = json.loads((MEZCLAS / "intervalos.json").read_text(encoding="utf8"))
    for nombre in (BASE, MEZCLA):
        assert medidas[nombre] == previo["medidas_independientes"][nombre]
        assert pasos[nombre] == previo["pasos"][nombre]
        for metrica in ("exactitud_balanceada_pct", "auc_persona_vs_mano"):
            assert juez[nombre][metrica] == previo["juez"][nombre][metrica]
    assert pasos[FIJO]["quietos"] == pasos[MEZCLA]["quietos"] == verificacion["pausas"]
    assert pasos[FIJO] == pasos[ACOPLADO]
    personas = temporal.anterior.resumir([(a, f["escala"]) for f in meta["dibujos"] if f["origen"] == "persona"
                                         for a in datos[BASE][f["clave"]]])
    resultado = {"particion": temporal.GRUPO, "juez_fijo_epoca": epoca, "referencia_del_cambio": MEZCLA,
                 "piso_px": PISO_PX, "opciones_por_punto": OPCIONES, "verificacion": verificacion,
                 "medidas_personas": personas, "medidas_mano": medidas, "pasos": pasos, "juez": juez}
    dibujar_comparacion(meta, datos)
    hojas(meta, datos[FIJO])  # Las dos variantes corregidas tienen el mismo dibujo.
    cuadricula.guardar_probabilidades(meta, prob, y, ids, CARPETA / "por_trazo.csv")
    (CARPETA / "medicion.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    lineas = [f"Validación en CPU. Juez fijo (época {epoca}). {len(y)} trazos en {len(np.unique(ids))} dibujos."]
    for nombre, medida in medidas.items():
        frenado = medida["distancia_ks_a_personas_de_validacion"][intervalos.FRENADO]
        lineas.append(f"{nombre}: juez {juez[nombre]['exactitud_balanceada_pct']:.2f} %, "
                      f"AUC {juez[nombre]['auc_persona_vs_mano']:.3f}, frenado {frenado:.3f}, "
                      f"forma {medida['forma_error_medio_pct']:.3f} %, "
                      f"pasos de 1 a <5 px {medida['pasos_de_1_a_menos_de_5_pct']:.2f} %")
    lineas.append(f"Integridad del control APROBADA. {verificacion['puntos']} puntos y "
                  f"{verificacion['pausas']} pausas finales conservadas. Examen formal NO EJECUTADO.")
    salida = "\n".join(lineas) + "\n"
    (CARPETA / "salida.txt").write_text(salida, encoding="utf8")
    print(salida, end="")


if __name__ == "__main__":
    main()
