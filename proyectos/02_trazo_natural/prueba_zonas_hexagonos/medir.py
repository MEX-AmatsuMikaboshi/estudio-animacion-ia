"""Localiza los pasos cortos del hexágono sobre un recorrido común de referencia."""
import csv
import importlib.util
import json
import os
from functools import partial
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
from PIL import Image, ImageDraw

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_transicion_cubica_1px"
spec = importlib.util.spec_from_file_location("transicion_cubica", ANTERIOR / "medir.py")
cubica = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cubica)
gradual = cubica.gradual
temporal = gradual.temporal
control = gradual.control

REGLAS = {"principal": (8, 35), "estrecha": (6, 30), "amplia": (10, 40)}
ZONAS = ("giros", "lados", "extremos", "pausas")
VARIANTES = {nombre: cubica.VARIANTES[nombre] for nombre in (cubica.BASE, "cubica_0.1", "cubica_0.25")}
FUENTES = ("personas", *VARIANTES)
ROTULOS = ("Personas", "Control 64/16", "±0,10 px", "±0,25 px")
CORTES = np.arange(5, 51) / 10
TOL = control.TOLERANCIA_PX


def etiquetar(puntos, recorrido, centros, pausas, radio, grados):
    # Interpola la geometría por distancia recorrida, incluso si hubo puntos repetidos.
    unicos = np.r_[True, np.diff(recorrido) > 0]
    con_apoyo = ~pausas & (centros >= radio) & (centros <= recorrido[-1] - radio)
    estaciones = centros[con_apoyo, None] + np.array([-radio, 0, radio])
    xy = np.stack([np.interp(estaciones, recorrido[unicos], eje[unicos]) for eje in puntos.T], axis=-1)
    entrada, salida = np.diff(xy, axis=1).transpose(1, 0, 2)
    producto = (entrada * salida).sum(axis=1)
    cruz = entrada[:, 0] * salida[:, 1] - entrada[:, 1] * salida[:, 0]
    assert np.all(np.any(entrada != 0, axis=1) & np.any(salida != 0, axis=1))
    angulo = np.rad2deg(np.arctan2(np.abs(cruz), producto))
    zonas = np.full(len(centros), ZONAS.index("extremos"))
    zonas[pausas] = ZONAS.index("pausas")
    zonas[con_apoyo] = np.where(angulo >= grados, ZONAS.index("giros"), ZONAS.index("lados"))
    return zonas


def reunir_hexagonos(meta, datos):
    registros = {fuente: [] for fuente in FUENTES}
    dibujos = dict.fromkeys(("persona", "mano"), 0)
    with np.load(temporal.NIVEL_2 / "dibujos.npz") as archivo:
        for fila in meta["dibujos"]:
            if fila["categoria"] != "hexagon":
                continue
            clave, origen, escala = (fila[campo] for campo in ("clave", "origen", "escala"))
            dibujos[origen] += 1
            es_persona = origen == "persona"
            fuentes = {"personas": control.BASE} if es_persona else {n: n for n in VARIANTES}
            referencia = datos[control.BASE if es_persona else control.MEZCLA][clave]
            originales = temporal.anterior.dividir_dibujo(archivo[clave])
            for indice, (original, indices) in enumerate(zip(originales, referencia, strict=True)):
                puntos = original[:, :2].astype(float) * escala
                recorrido = np.r_[0, np.cumsum(gradual.distancias(original.astype(float), escala))]
                if es_persona:
                    assert np.array_equal(original, indices)
                    pausas = np.diff(recorrido) == 0
                    estaciones = recorrido
                else:
                    corte = temporal.fin_del_movimiento(indices)
                    assert np.all(np.diff(original[:, 2]) > 0)
                    pausas = np.arange(len(indices) - 1) >= corte
                    estaciones = np.interp(indices[:, 2], original[:, 2], recorrido)
                centros = (estaciones[:-1] + estaciones[1:]) / 2
                zonas = {n: etiquetar(puntos, recorrido, centros, pausas, *r) for n, r in REGLAS.items()}
                for fuente, version in fuentes.items():
                    trazo = datos[version][clave][indice]
                    assert np.array_equal(trazo[:, 2], indices[:, 2])
                    pasos = gradual.distancias(trazo, escala)
                    assert np.array_equal(pasos == 0, pausas)
                    registros[fuente].append((clave, indice, trazo, pasos, zonas))
    return registros, dibujos


def contar(pasos):
    positivos = pasos[pasos > 0]
    grupos = np.searchsorted(CORTES - TOL, positivos, side="right")
    franjas = np.bincount(grupos, minlength=len(CORTES) + 1)[1:-1]
    cortos = int(gradual.separar_grupos(pasos)[1].sum())
    assert cortos == franjas[5:].sum()
    return {
        "pasos": len(pasos),
        "en_movimiento": len(positivos),
        "cortos": cortos,
        "cortos_pct": 100 * cortos / len(pasos) if len(pasos) else None,
        "franjas": franjas.tolist(),
        "franjas_pct": (100 * franjas / len(positivos)).tolist() if len(positivos) else None,
    }


def medir(registros, previo):
    mediciones = {}
    for regla in REGLAS:
        tabla = {}
        for fuente, trazos in registros.items():
            pasos = np.concatenate([trazo[3] for trazo in trazos])
            etiquetas = np.concatenate([trazo[4][regla] for trazo in trazos])
            zonas = {n: contar(pasos[etiquetas == i]) for i, n in enumerate(ZONAS)}
            total = contar(pasos)
            assert len(pasos) == sum(z["pasos"] for z in zonas.values())
            assert total["cortos"] == sum(z["cortos"] for z in zonas.values())
            assert np.array_equal(total["franjas"], np.sum([z["franjas"] for z in zonas.values()], axis=0))
            antes = previo[fuente]
            assert total["en_movimiento"] == antes["en_movimiento"]
            assert total["cortos_pct"] == antes["de_1_a_menos_de_5_pct"]
            assert total["franjas"][:20] == antes["cuentas"]
            tabla[fuente] = {"total": total, "zonas": zonas}

        humanos = tabla["personas"]["zonas"]
        for fuente in VARIANTES:
            zonas = tabla[fuente]["zonas"]
            esperados = {n: zonas[n]["pasos"] * humanos[n]["cortos_pct"] / 100 for n in ZONAS[:-1]}
            esperados["pausas"] = 0.0
            exceso = {n: zonas[n]["cortos"] - esperados[n] for n in ZONAS}
            exceso_positivo = sum(max(0, valor) for valor in exceso.values())
            tabla[fuente]["exceso"] = exceso
            tabla[fuente]["esperados_con_tasa_humana"] = esperados
            tabla[fuente]["fraccion_de_exceso_positivo"] = {
                n: max(0, valor) / exceso_positivo if exceso_positivo else 0.0 for n, valor in exceso.items()
            }
        mediciones[regla] = tabla
    return mediciones


def comprobar_juez(meta, datos):
    examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "examen_t07_zonas")
    fuentes = {nombre: datos[nombre] for nombre in (control.BASE, *VARIANTES)}
    prob, y, ids, epoca = temporal.pasar_juez(examen, meta, fuentes)
    ruta = CARPETA / "por_trazo.csv"
    control.cuadricula.guardar_probabilidades(meta, prob, y, ids, ruta)
    campos = ("dibujo", "trazo_en_muestra", "figura", "origen", control.BASE, *VARIANTES)
    with (ANTERIOR / "por_trazo.csv").open(encoding="utf8", newline="") as a, ruta.open(encoding="utf8", newline="") as b:
        antes, ahora = csv.DictReader(a), csv.DictReader(b)
        for previa, nueva in zip(antes, ahora, strict=True):
            assert all(previa[c] == nueva[c] for c in campos)
    juez = control.cuadricula.comparar(prob, y, ids, control.BASE)
    previo = json.loads((ANTERIOR / "medicion.json").read_text(encoding="utf8"))
    assert epoca == previo["epoca_juez_fijo"] and len(np.unique(ids)) == previo["dibujos"]
    tasas = {n: juez[n]["exactitud_balanceada_pct"] for n in VARIANTES}
    assert tasas == {n: previo["juez"][n]["exactitud_balanceada_pct"] for n in VARIANTES}
    return {"epoca": epoca, "trazos": len(y), "dibujos": len(np.unique(ids)), "exactitud_balanceada_pct": tasas}


def formato(numero, decimales=2):
    return f"{numero:.{decimales}f}".replace(".", ",")


def lamina_tasas(tabla):
    imagen = Image.new("L", (1080, 650), 255)
    tinta = ImageDraw.Draw(imagen)
    grande, mediana, chica = map(temporal.anterior.tipografia, (36, 24, 19))
    tinta.text((50, 30), "Pasos cortos en los hexágonos", fill=24, font=grande)
    tinta.text((50, 83), "Pasos de 1 a menos de 5 px por cada 100 pasos de la zona", fill=45, font=chica)
    izquierda, derecha, arriba, abajo = 98, 1030, 206, 517
    tonos = (34, 88, 147, 201)
    for i, (rotulo, gris) in enumerate(zip(ROTULOS, tonos, strict=True)):
        x = 52 + i * 243
        tinta.rectangle((x, 131, x + 24, 150), fill=gris)
        tinta.text((x + 35, 141), rotulo, anchor="lm", fill=32, font=chica)
    maximo = max(tabla[f]["zonas"][z]["cortos_pct"] for f in FUENTES for z in ZONAS[:-1])
    techo = max(10, int(np.ceil((maximo + 2) / 10)) * 10)
    for valor in range(0, techo + 1, 10):
        y = abajo - (abajo - arriba) * valor / techo
        tinta.line((izquierda, y, derecha, y), fill=212, width=1)
        tinta.text((85, y), f"{valor} %", anchor="rm", fill=38, font=chica)
    for j, zona in enumerate(ZONAS[:-1]):
        centro = 238 + j * 308
        for i, (fuente, gris) in enumerate(zip(FUENTES, tonos, strict=True)):
            tasa = tabla[fuente]["zonas"][zona]["cortos_pct"]
            x = centro + (i - 1.5) * 66
            y = abajo - (abajo - arriba) * tasa / techo
            tinta.rectangle((x - 23, y, x + 23, abajo), fill=gris)
            tinta.text((x, y - 7), formato(tasa, 1), anchor="mb", fill=25, font=chica)
        tinta.text((centro, abajo + 17), zona.capitalize(), anchor="mt", fill=24, font=mediana)
    tinta.text((50, 605), "Giro desde 35° medido con 8 px a cada lado. Los extremos se miden aparte.", fill=50, font=chica)
    imagen.save(CARPETA / "tasas_por_zona.png")


def lamina_recorridos(registros):
    rng = np.random.default_rng(517)
    muestras = {}
    for fuente in ("personas", cubica.BASE):
        trazos = registros[fuente]
        claves, cuentas = np.unique([r[0] for r in trazos], return_counts=True)
        candidatas = set(claves[cuentas == 1])
        muestras[fuente] = sorted(r[0] for r in trazos if r[0] in candidatas and np.any(r[4]["principal"] == 0))
    humana, mano = (str(rng.choice(claves)) for claves in muestras.values())
    imagen = Image.new("L", (1190, 520), 255)
    tinta = ImageDraw.Draw(imagen)
    grande, mediana, chica = map(temporal.anterior.tipografia, (36, 24, 18))
    tinta.text((42, 26), "Dónde caen los pasos cortos", fill=24, font=grande)
    tinta.text((42, 77), "Los tres dibujos de la mano usan el mismo hexágono. Los círculos marcan pasos de 1 a <5 px.",
               fill=47, font=chica)
    for i, (fuente, rotulo) in enumerate(zip(FUENTES, ROTULOS, strict=True)):
        clave = humana if fuente == "personas" else mano
        _, _, trazo, pasos, zonas = next(r for r in registros[fuente] if r[0] == clave)
        xy = trazo[:, :2]
        centro_x = 157 + i * 292
        zoom = 218 / np.ptp(xy, axis=0).max()
        posiciones = (xy - (xy.min(axis=0) + xy.max(axis=0)) / 2) * zoom + [centro_x, 289]
        tinta.text((centro_x, 135), rotulo, anchor="mt", fill=24, font=mediana)
        for k, zona in enumerate(zonas["principal"]):
            if zona != 3:
                tinta.line(list(map(tuple, posiciones[k:k + 2])), fill=(30, 135, 198)[zona], width=(5, 2, 3)[zona])
        cortos = gradual.separar_grupos(pasos)[1]
        for x, y in (posiciones[:-1][cortos] + posiciones[1:][cortos]) / 2:
            tinta.ellipse((x - 5, y - 5, x + 5, y + 5), outline=28, width=2)
        cuantos = int(cortos.sum())
        rotulo_cortos = "1 paso corto" if cuantos == 1 else f"{cuantos} pasos cortos"
        tinta.text((centro_x, 422), rotulo_cortos, anchor="mt", fill=50, font=chica)
    tinta.text((42, 474), "Giros en negro grueso, lados en gris y extremos en gris claro.", fill=47, font=chica)
    imagen.save(CARPETA / "recorridos_por_zona.png")
    return {"personas": humana, "mano": mano, "semilla": 517}


def main():
    temporal.torch.set_num_threads(4)
    meta, validacion = temporal.leer_validacion()
    ajustar = partial(gradual.ajustar, ampliar_candidatos=cubica.intervalos.bidireccional.ampliar_candidatos,
                      variantes=VARIANTES, calcular_coste=cubica.coste)
    datos, maximos, verificacion = gradual.preparar(meta, validacion, ajustar, VARIANTES)
    previo = json.loads((ANTERIOR / "medicion.json").read_text(encoding="utf8"))
    assert maximos == {n: previo["desplazamientos_maximos_px"][n] for n in VARIANTES}
    assert verificacion == previo["verificacion"]
    juez = comprobar_juez(meta, datos)
    registros, dibujos = reunir_hexagonos(meta, datos)
    bandas_previas = json.loads((ANTERIOR / "detalle.json").read_text(encoding="utf8"))["bandas"]["hexagon"]
    mediciones = medir(registros, bandas_previas)
    principal = mediciones["principal"]
    dominantes = [z for z in ZONAS[:-1] if all(
        tabla[f]["fraccion_de_exceso_positivo"][z] > .5 for tabla in mediciones.values() for f in VARIANTES
    )]
    lamina_tasas(principal)
    ejemplos = lamina_recorridos(registros)
    resultados = {
        "particion": temporal.GRUPO, "dispositivo": "cpu", "dibujos_hexagonos": dibujos,
        "verificacion": verificacion, "juez_fijo": juez, "reglas_radio_px_y_angulo_grados": REGLAS,
        "cortes_nominales_px": CORTES.tolist(), "tolerancia_px": TOL,
        "mediciones": mediciones, "zonas_dominantes": dominantes, "ejemplos": ejemplos,
    }
    (CARPETA / "medicion.json").write_text(json.dumps(resultados, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    lineas = [
        f"CPU, validación: {juez['dibujos']} dibujos, {juez['trazos']} puntuaciones previas reproducidas.",
        f"Hexágonos: {dibujos['persona']} de personas y {dibujos['mano']} de la mano.",
    ]
    for fuente, rotulo in zip(FUENTES, ROTULOS, strict=True):
        valores = principal[fuente]
        resumen = ", ".join(f"{z} {v['cortos']}/{v['pasos']} ({formato(v['cortos_pct'])} %)"
                            for z, v in valores["zonas"].items() if z != "pausas")
        lineas.append(f"{rotulo}: {formato(valores['total']['cortos_pct'])} % del hexágono. {resumen}.")
        if fuente != "personas":
            fracciones = ", ".join(f"{z} {formato(100 * valores['fraccion_de_exceso_positivo'][z], 1)} %"
                                  for z in ZONAS[:-1])
            lineas.append(f"  Reparto del exceso positivo: {fracciones}. Juez fijo {formato(juez['exactitud_balanceada_pct'][fuente])} %.")
    lineas += [f"Zona dominante con las tres reglas: {', '.join(dominantes) or 'ninguna'}.", "Examen formal NO EJECUTADO."]
    salida = "\n".join(lineas) + "\n"
    (CARPETA / "salida.txt").write_text(salida, encoding="utf8")
    print(salida, end="")


if __name__ == "__main__":
    main()
