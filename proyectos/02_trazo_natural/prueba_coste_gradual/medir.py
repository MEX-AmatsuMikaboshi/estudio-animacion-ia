"""Prueba en CPU un coste continuo por cercanía con tiempos fijos."""

import importlib.util
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CARPETA = Path(__file__).resolve().parent
PREVIA = CARPETA.parent / "prueba_separacion_minima"
spec = importlib.util.spec_from_file_location("separacion_minima", PREVIA / "medir.py")
control = importlib.util.module_from_spec(spec)
spec.loader.exec_module(control)
temporal = control.temporal

TOPE = 5.0
PESOS = (0.25, 1, 4, 16, 64, 256)
VARIANTES = {
    f"{familia}_{peso:g}": (peso, extra)
    for familia, extra in (("gradual", 0), ("gradual_subpixel", 4))
    for peso in PESOS
}
CORTOS = "pasos_de_1_a_menos_de_5_pct"
FRENADO = control.intervalos.FRENADO
SEMILLA = 65139


def coste_gradual(distancia, pesos, extras):
    falta_5 = np.maximum(0, 1 - distancia / TOPE) ** 2
    falta_1 = np.maximum(0, 1 - distancia) ** 2
    return pesos * (falta_5 + extras * falta_1)


def ajustar(original, base, mezcla, escala, ampliar_candidatos=None, *,
            variantes=VARIANTES, calcular_coste=coste_gradual):
    corte = temporal.fin_del_movimiento(base)
    if not 0 < corte < control.MAX_PUNTOS:
        raise ValueError(f"Número de pasos en movimiento fuera del rango: {corte}")
    candidatos = np.linspace(base[:corte + 1, 2], mezcla[:corte + 1, 2], control.OPCIONES, axis=1)
    if ampliar_candidatos is not None:
        nuevos = ampliar_candidatos(original, candidatos[:, [0, -1]], escala)
        candidatos = np.column_stack((candidatos, nuevos))
    posiciones = np.stack([
        np.interp(candidatos, original[:, 2], eje) for eje in original[:, :2].T
    ], axis=-1)
    assert np.array_equal(posiciones[:, 0], base[:corte + 1, :2])
    referencia = posiciones[:, control.OPCIONES - 1]
    assert np.array_equal(referencia, mezcla[:corte + 1, :2])
    desplazamientos = np.linalg.norm(posiciones - referencia[:, None], axis=-1) * escala
    local = np.where(desplazamientos <= TOPE, (desplazamientos / TOPE) ** 2, np.inf)

    # La posición elegida para un punto afecta a los dos pasos que lo tocan.
    # Cada variante guarda el mejor recorrido previo para cada posición candidata.
    parametros = np.array(list(variantes.values())).T[:, :, None, None]
    opciones = np.arange(candidatos.shape[1])
    indices_variantes = np.arange(len(variantes))[:, None]
    anterior = np.empty((corte + 1, len(variantes), len(opciones)), dtype=np.intp)
    coste = np.broadcast_to(local[0], (len(variantes), len(opciones)))
    for i in range(1, corte + 1):
        distancia = np.linalg.norm(posiciones[i, None] - posiciones[i - 1, :, None], axis=-1) * escala
        sigue = candidatos[i, None] > candidatos[i - 1, :, None]
        transicion = calcular_coste(distancia, *parametros)
        total = np.where(sigue & (distancia > 0), coste[:, :, None] + transicion, np.inf)
        anterior[i] = total.argmin(axis=1)
        coste = local[i] + total[indices_variantes, anterior[i], opciones]

    elecciones = np.empty(anterior.shape[:2], dtype=np.intp)
    elecciones[corte] = coste.argmin(axis=1)
    columna = indices_variantes[:, 0]
    assert np.all(np.isfinite(coste[columna, elecciones[corte]]))
    for i in range(corte, 0, -1):
        elecciones[i - 1] = anterior[i, columna, elecciones[i]]

    filas = np.arange(corte + 1)
    for nombre, eleccion in zip(variantes, elecciones.T, strict=True):
        trazo = mezcla.copy()
        trazo[:corte + 1, :2] = posiciones[filas, eleccion]
        assert np.array_equal(trazo[0], base[0]) and np.array_equal(trazo[corte:], base[corte:])
        assert np.array_equal(trazo[:, 2], mezcla[:, 2])
        assert np.all(np.diff(candidatos[filas, eleccion]) > 0)
        assert np.all(np.any(np.diff(trazo[:corte + 1, :2], axis=0) != 0, axis=1))
        yield nombre, trazo, float(desplazamientos[filas, eleccion].max())


def preparar(meta, validacion, ajustar_trazo=ajustar, variantes=VARIANTES):
    datos = {control.BASE: validacion[control.BASE], control.MEZCLA: {}, **{n: {} for n in variantes}}
    maximos = dict.fromkeys(variantes, 0.0)
    verificacion = dict(trazos=0, puntos=0, pausas=0)
    with np.load(temporal.NIVEL_2 / "dibujos.npz") as archivo:
        for fila in meta["dibujos"]:
            clave, escala = fila["clave"], fila["escala"]
            bases = datos[control.BASE][clave]
            for nombre, dibujos in datos.items():
                if nombre != control.BASE:
                    dibujos[clave] = bases if fila["origen"] == "persona" else []
            if fila["origen"] == "persona":
                continue
            originales = temporal.anterior.dividir_dibujo(archivo[clave])
            for original, base, parejo in zip(originales, bases, validacion[control.PAREJO][clave], strict=True):
                mezcla = control.intervalos.interpolar(original, base, parejo, .25)
                datos[control.MEZCLA][clave].append(mezcla)
                for nombre, trazo, maximo in ajustar_trazo(original, base, mezcla, escala):
                    assert maximo <= TOPE
                    datos[nombre][clave].append(trazo)
                    maximos[nombre] = max(maximos[nombre], maximo)
                verificacion["trazos"] += 1
                verificacion["puntos"] += len(mezcla)
                verificacion["pausas"] += temporal.fin_del_movimiento(mezcla) < len(mezcla) - 1
    return datos, maximos, verificacion


def distancias(trazo, escala):
    return np.linalg.norm(np.diff(trazo[:, :2], axis=0), axis=1) * escala


def separar_grupos(pasos):
    subpixel = (pasos > 0) & (pasos < 1 - control.TOLERANCIA_PX)
    cortos = (pasos >= 1 - control.TOLERANCIA_PX) & (pasos < 5 - control.TOLERANCIA_PX)
    return subpixel, cortos


def diagnosticar_pasos(meta, datos, elegido):
    grupos = ("menor_de_1_px", "de_1_a_menos_de_5_px", "desde_5_px")
    limites = np.array([1, 2, 3, 4, 4.5, 4.9, 5]) - control.TOLERANCIA_PX
    histogramas = {}
    en_movimiento = {}
    for nombre in ("personas", control.MEZCLA, elegido):
        origen = "persona" if nombre == "personas" else "mano"
        dibujos = datos[control.BASE if nombre == "personas" else nombre]
        pasos = np.concatenate([
            distancias(trazo, f["escala"]) for f in meta["dibujos"]
            if f["origen"] == origen for trazo in dibujos[f["clave"]]
        ])
        positivos = pasos[pasos > 0]
        en_movimiento[nombre] = positivos
        indices = np.searchsorted(limites, positivos, side="right")
        histogramas[nombre] = np.bincount(indices, minlength=len(limites) + 1).tolist()
    antes = en_movimiento[control.MEZCLA]
    despues = en_movimiento[elegido]
    assert antes.shape == despues.shape
    cortes = limites[[0, -1]]
    matriz = np.zeros((len(grupos), len(grupos)), dtype=int)
    np.add.at(matriz, (np.searchsorted(cortes, antes, side="right"),
                       np.searchsorted(cortes, despues, side="right")), 1)
    return {"limites_px": limites.tolist(), "histogramas_de_pasos_positivos": histogramas,
            "grupos_filas_antes_columnas_despues": grupos, "transiciones": matriz.tolist()}


def por_figura(meta, datos, elegido):
    grupos = {}
    for categoria in temporal.CATEGORIAS:
        grupos[categoria] = {}
        for nombre in ("personas", control.MEZCLA, elegido):
            origen = "persona" if nombre == "personas" else "mano"
            dibujos = datos[control.BASE if nombre == "personas" else nombre]
            pasos = np.concatenate([
                distancias(trazo, f["escala"]) for f in meta["dibujos"]
                if f["categoria"] == categoria and f["origen"] == origen for trazo in dibujos[f["clave"]]
            ])
            subpixel, cortos = separar_grupos(pasos)
            grupos[categoria][nombre] = {
                "pasos": len(pasos),
                "subpixel_pct": 100 * float(subpixel.mean()),
                "de_1_a_menos_de_5_pct": 100 * float(cortos.mean()),
            }
    return grupos


def lamina(meta, datos, elegido, carpeta=CARPETA, rotulo="Con coste gradual"):
    imagen = Image.new("L", (1060, 705), 255)
    dibujo = ImageDraw.Draw(imagen)
    grande, media, chica = map(temporal.anterior.tipografia, (38, 25, 19))
    dibujo.text((36, 28), "Cómo se separan los puntos del trazo", fill=24, font=grande)
    dibujo.text((36, 82), "Recorrido en gris. Negro grueso en los pasos de menos de 5 píxeles.", fill=57, font=chica)
    columnas = (440, 805)
    for cx, titulo in zip(columnas, ("Mezcla del 25 %", rotulo), strict=True):
        dibujo.text((cx, 135), titulo, anchor="mt", fill=24, font=media)
    ejemplos = []
    for i, categoria in enumerate(("circle", "star")):
        candidatos = []
        for fila in meta["dibujos"]:
            clave = fila["clave"]
            antes, despues = (datos[n][clave] for n in (control.MEZCLA, elegido))
            if fila["origen"] != "mano" or fila["categoria"] != categoria or len(antes) != 1:
                continue
            ancho, alto = np.ptp(antes[0][:, :2], axis=0)
            if min(ancho, alto) < .65 * max(ancho, alto):
                continue
            grupos = [separar_grupos(distancias(a[0], fila["escala"])) for a in (antes, despues)]
            conteos = [int(subpixel.sum() + cortos.sum()) for subpixel, cortos in grupos]
            candidatos.append((conteos[0] - conteos[1], clave, (antes[0], despues[0]), grupos))
        candidatos.sort(key=lambda f: (f[0], f[1]))
        _, clave, trazos, grupos = candidatos[len(candidatos) // 2]
        puntos = np.concatenate([trazo[:, :2] for trazo in trazos])
        centro = (puntos.min(axis=0) + puntos.max(axis=0)) / 2
        zoom = 175 / np.ptp(puntos, axis=0).max()
        arriba = 180 + i * 253
        dibujo.text((36, arriba + 66), temporal.CATEGORIAS[categoria], fill=24, font=media)
        dibujo.text((36, arriba + 104), f"{len(trazos[0])} puntos", fill=57, font=chica)
        for cx, trazo, (subpixel, cortos) in zip(columnas, trazos, grupos, strict=True):
            muestra = (trazo[:, :2] - centro) * zoom + [cx, arriba + 91]
            dibujo.line([tuple(punto) for punto in muestra], fill=142, width=2)
            for k in np.flatnonzero(subpixel | cortos):
                dibujo.line([tuple(punto) for punto in muestra[k:k + 2]], fill=22, width=5)
            for x, y in muestra:
                dibujo.ellipse((x - 2, y - 2, x + 2, y + 2), fill=45)
            texto = f"{subpixel.sum()} de menos de 1 px  ·  {cortos.sum()} de 1 a <5 px"
            dibujo.text((cx, arriba + 200), texto, anchor="mt", fill=57, font=chica)
        ejemplos.append({"categoria": categoria, "clave": clave, "puntos": len(trazos[0])})
    imagen.save(carpeta / "comparacion.png")
    return ejemplos


def hojas(meta, datos, carpeta=CARPETA, semilla=SEMILLA, rutas_excluidas=()):
    receta = temporal.anterior.cargar(temporal.PROYECTO / "prueba_grabacion_5px" / "repetir_nivel_2.py",
                                     "hoja_coste_gradual")
    excluidos = {
        fila["clave"]
        for ruta in (PREVIA / "clave.json", PREVIA / "tope_clave.json", *rutas_excluidas)
        for fila in json.loads(ruta.read_text(encoding="utf8")).values()
    }
    rng = np.random.default_rng(semilla)
    filas = []
    for origen in ("persona", "mano"):
        for i, categoria in enumerate(temporal.CATEGORIAS):
            candidatas = [f for f in meta["dibujos"] if f["origen"] == origen and f["categoria"] == categoria
                          and f["clave"] not in excluidos]
            filas.extend(candidatas[j] for j in rng.choice(len(candidatas), 3 if i < 2 else 2, replace=False))
    filas = [filas[i] for i in rng.permutation(len(filas))]
    ids = list(range(1, len(filas) + 1))
    celdas = [(None, datos[f["clave"]]) for f in filas]
    receta.hoja_gris(celdas, carpeta / "hoja_a_ciegas.png", tam=172, rotulos=[str(i) for i in ids])
    receta.hoja_gris(celdas, carpeta / "hoja_rotulada.png", tam=172,
                    rotulos=[f"{i} · {f['origen'].capitalize()}" for i, f in zip(ids, filas, strict=True)])
    clave = {i: {k: f[k] for k in ("origen", "categoria", "clave")} for i, f in zip(ids, filas, strict=True)}
    (carpeta / "clave.json").write_text(json.dumps(clave, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def main(carpeta=CARPETA, ajustar_trazo=ajustar, rotulo="Con coste gradual",
         semilla=SEMILLA, rutas_excluidas=(), *, variantes=VARIANTES, elegibles=None):
    temporal.torch.set_num_threads(4)
    examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "examen_t07")
    meta, validacion = temporal.leer_validacion()
    datos, maximos, verificacion = preparar(meta, validacion, ajustar_trazo, variantes)
    prob, y, ids, epoca = temporal.pasar_juez(examen, meta, datos)
    juez = control.cuadricula.comparar(prob, y, ids, control.MEZCLA)
    medidas = temporal.medidas_independientes(examen, meta, datos)
    pasos = control.cuadricula.pasos_adicionales(meta, datos)
    previa = json.loads((PREVIA / "limites.json").read_text(encoding="utf8"))
    for base in (control.BASE, control.MEZCLA):
        assert juez[base] == previa["juez"][base] and medidas[base] == previa["medidas_mano"][base]
        assert pasos[base] == previa["pasos"][base]
    assert verificacion == {k: previa["verificacion_sin_tope"][k] for k in verificacion}
    for cuenta in pasos.values():
        assert cuenta["total"] == verificacion["puntos"] - verificacion["trazos"]
        assert cuenta["quietos"] == verificacion["pausas"]
    referencia = {"subpixel_pct": previa["referencia_humana_subpixel_pct"],
                  CORTOS: previa["referencia_humana_pct"]}
    comparacion = {}
    versiones = (control.BASE, control.MEZCLA, "tope_5_fijo", "tope_5_fijo_peso_subpixel_2",
                 "tope_10_fijo", *variantes)
    for nombre in versiones:
        medida = medidas[nombre] if nombre in datos else previa["medidas_mano"][nombre]
        paso = pasos[nombre] if nombre in datos else previa["pasos"][nombre]
        diagnostico = juez[nombre] if nombre in datos else previa["juez"][nombre]
        subpixel = 100 * paso["mayores_de_0_menores_de_1_px"] / paso["total"]
        comparacion[nombre] = {
            "subpixel_pct": subpixel,
            CORTOS: medida[CORTOS],
            "distancia_a_personas_en_grupos_de_pasos_pp": abs(subpixel - referencia["subpixel_pct"]) +
                                                          abs(medida[CORTOS] - referencia[CORTOS]),
            "frenado_ks": medida["distancia_ks_a_personas_de_validacion"][FRENADO],
            "variacion_velocidad_ks": medida["distancia_ks_a_personas_de_validacion"]["cv_vel"],
            "error_de_forma_pct": medida["forma_error_medio_pct"],
            "juez_pct": diagnostico["exactitud_balanceada_pct"],
            "juez_auc": diagnostico["auc_persona_vs_mano"],
        }
    elegido = min(variantes if elegibles is None else elegibles,
                  key=lambda nombre: comparacion[nombre]["distancia_a_personas_en_grupos_de_pasos_pp"])
    diagnostico = diagnosticar_pasos(meta, datos, elegido)
    resultado = {
        "particion": temporal.GRUPO, "epoca_juez_fijo": epoca, "dibujos": len(np.unique(ids)),
        "trazos_personas": int(y.sum()), "referencia_personas": referencia, "verificacion": verificacion,
        "desplazamientos_maximos_px": maximos, "comparacion": comparacion, "juez": juez,
        "medidas_mano": medidas, "pasos": pasos, "variante_visualizada": elegido,
        "pasos_por_figura": por_figura(meta, datos, elegido), "diagnostico_de_pasos": diagnostico,
        "ejemplos_en_lamina": lamina(meta, datos, elegido, carpeta, rotulo),
    }
    hojas(meta, datos[elegido], carpeta, semilla, rutas_excluidas)
    (carpeta / "medicion.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    control.cuadricula.guardar_probabilidades(meta, prob, y, ids, carpeta / "por_trazo.csv")
    lineas = [f"Validación en CPU. Juez fijo (época {epoca}). {len(y)} trazos en {len(np.unique(ids))} dibujos."]
    for nombre, tabla in comparacion.items():
        lineas.append(
            f"{nombre}: <1 px {tabla['subpixel_pct']:.2f} %, 1 a <5 px {tabla[CORTOS]:.2f} %, "
            f"distancia {tabla['distancia_a_personas_en_grupos_de_pasos_pp']:.2f} pp, "
            f"frenado {tabla['frenado_ks']:.3f}, variación de velocidad {tabla['variacion_velocidad_ks']:.3f}, "
            f"forma {tabla['error_de_forma_pct']:.3f} %, juez {tabla['juez_pct']:.2f} %, AUC {tabla['juez_auc']:.3f}"
        )
    lineas.append(f"Variante visualizada: {elegido}. Examen formal NO EJECUTADO.")
    salida = "\n".join(lineas) + "\n"
    (carpeta / "salida.txt").write_text(salida, encoding="utf8")
    print(salida, end="")
    return resultado, meta, datos


if __name__ == "__main__":
    main()
