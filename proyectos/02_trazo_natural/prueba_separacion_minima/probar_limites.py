"""Compara topes de desplazamiento para la separación mínima, en la misma validación."""

import importlib.util
import json
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("separacion_minima", CARPETA / "medir.py")
control = importlib.util.module_from_spec(spec)
spec.loader.exec_module(control)

import numpy as np
from PIL import Image, ImageDraw

temporal = control.temporal
LIMITES = (2.5, 5., 10.)
PESOS_SUBPIXEL = (2, 8)
CORTOS = "pasos_de_1_a_menos_de_5_pct"


def proporcion_subpixel(medicion):
    return 100 * medicion["mayores_de_0_menores_de_1_px"] / medicion["total"]


def lamina(datos, peor, elegido, meta):
    clave, i = peor["dibujo"], peor["trazo_desde_cero"]
    fila = next(f for f in meta["dibujos"] if f["clave"] == clave)
    j = peor["punto_desde_cero"]
    trazos = [datos[nombre][clave][i] for nombre in (control.MEZCLA, control.FIJO, elegido)]
    puntos = np.concatenate([trazo[:, :2] for trazo in trazos])
    centro = (puntos.max(axis=0) + puntos.min(axis=0)) / 2
    zoom = 275 / np.ptp(puntos, axis=0).max()
    imagen = Image.new("L", (1130, 510), 255)
    lienzo = ImageDraw.Draw(imagen)
    grande, media, chica = map(temporal.anterior.tipografia, (37, 24, 19))
    lienzo.text((35, 26), "El punto que más se movió con el piso de 5 píxeles", fill=24, font=grande)
    figura = temporal.CATEGORIAS[fila["categoria"]]
    lienzo.text((35, 80), f"{figura} · El anillo marca el mismo punto de la secuencia en las tres versiones.",
                fill=57, font=chica)
    limite = elegido.split("_")[1].replace("p", ",")
    rotulos = ("Mezcla del 25 %", "Piso sin tope", f"Piso con tope de {limite} px")
    for cx, rotulo, trazo in zip((190, 565, 940), rotulos, trazos, strict=True):
        lienzo.text((cx, 134), rotulo, anchor="mt", fill=26, font=media)
        muestra = (trazo[:, :2] - centro) * zoom + (cx, 310)
        lienzo.line([tuple(xy) for xy in muestra], fill=141, width=2)
        for x, y in muestra:
            lienzo.ellipse((x - 2, y - 2, x + 2, y + 2), fill=28)
        x, y = muestra[j]
        lienzo.ellipse((x - 9, y - 9, x + 9, y + 9), outline=24, width=2)
        delta = float(np.linalg.norm(trazo[j, :2] - trazos[0][j, :2]) * fila["escala"])
        texto = f"Distancia desde la mezcla: {delta:.2f} px".replace(".", ",")
        lienzo.text((cx, 474), texto, anchor="mt", fill=57, font=chica)
    imagen.save(CARPETA / "mayor_desplazamiento.png")


def main():
    temporal.torch.set_num_threads(4)
    examen = temporal.anterior.cargar(temporal.NIVEL_2 / "examen.py", "examen_t07")
    meta, validacion = temporal.leer_validacion()
    datos, sin_tope = control.preparar(meta, validacion)
    estadisticas = {}
    for limite in LIMITES:
        serie, verificacion = control.preparar(meta, validacion, limite_px=limite)
        fijo, acoplado = (f"tope_{limite:g}_{tiempo}".replace(".", "p") for tiempo in ("fijo", "recorrido"))
        datos.update({fijo: serie[control.FIJO], acoplado: serie[control.ACOPLADO]})
        estadisticas[fijo] = verificacion
        assert verificacion["puntos"] == sin_tope["puntos"] and verificacion["pausas"] == sin_tope["pausas"]
    for peso in PESOS_SUBPIXEL:
        serie, verificacion = control.preparar(meta, validacion, limite_px=5., peso_subpixel=peso)
        nombre = f"tope_5_fijo_peso_subpixel_{peso}"
        datos[nombre] = serie[control.FIJO]
        estadisticas[nombre] = verificacion
        assert verificacion["puntos"] == sin_tope["puntos"] and verificacion["pausas"] == sin_tope["pausas"]
    prob, y, ids, epoca = temporal.pasar_juez(examen, meta, datos)
    juez = control.cuadricula.comparar(prob, y, ids, control.MEZCLA)
    medidas = temporal.medidas_independientes(examen, meta, datos)
    pasos = control.cuadricula.pasos_adicionales(meta, datos)
    previa = json.loads((CARPETA / "medicion.json").read_text(encoding="utf8"))
    for nombre, antes in previa["juez"].items():
        assert juez[nombre] == antes and medidas[nombre] == previa["medidas_mano"][nombre]
    distancias_personas = np.concatenate([
        np.linalg.norm(np.diff(a[:, :2], axis=0), axis=1) * f["escala"]
        for f in meta["dibujos"] if f["origen"] == "persona" for a in datos[control.BASE][f["clave"]]
    ])
    referencia_humana = previa["medidas_personas"][CORTOS]
    referencia_subpixel = 100 * float(np.mean((distancias_personas > 0) &
                                             (distancias_personas < 1 - control.TOLERANCIA_PX)))
    elegido = min(estadisticas, key=lambda nombre: abs(medidas[nombre][CORTOS] - referencia_humana))
    elegido_dos_grupos = min(estadisticas, key=lambda nombre: (
        abs(medidas[nombre][CORTOS] - referencia_humana) + abs(proporcion_subpixel(pasos[nombre]) - referencia_subpixel)
    ))
    resultado = {"particion": temporal.GRUPO, "epoca_juez_fijo": epoca, "referencia_humana_pct": referencia_humana,
                 "referencia_humana_subpixel_pct": referencia_subpixel, "pasos_personas": len(distancias_personas),
                 "verificacion_sin_tope": sin_tope, "verificacion_por_tope": estadisticas,
                 "juez": juez, "medidas_mano": medidas, "pasos": pasos, "version_en_lamina": elegido,
                 "version_en_hoja": elegido_dos_grupos}
    (CARPETA / "limites.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    control.cuadricula.guardar_probabilidades(meta, prob, y, ids, CARPETA / "limites_por_trazo.csv")
    lamina(datos, sin_tope["mayor_desplazamiento"], elegido, meta)
    control.hojas(meta, datos[elegido_dos_grupos], prefijo="tope_", semilla=53823)
    lineas = [f"Validación en CPU. Juez fijo (época {epoca}). Referencia humana de 1 a <5 px: "
              f"{referencia_humana:.2f} %, subpíxel: {referencia_subpixel:.2f} %."]
    for nombre, medida in medidas.items():
        frenado = medida["distancia_ks_a_personas_de_validacion"][control.intervalos.FRENADO]
        lineas.append(f"{nombre}: juez {juez[nombre]['exactitud_balanceada_pct']:.2f} %, "
                      f"AUC {juez[nombre]['auc_persona_vs_mano']:.3f}, frenado {frenado:.3f}, "
                      f"forma {medida['forma_error_medio_pct']:.3f} %, pasos de 1 a <5 px {medida[CORTOS]:.2f} %, "
                      f"subpíxel {proporcion_subpixel(pasos[nombre]):.2f} %")
    lineas.append(f"Lámina: {elegido}. Hoja a ciegas: {elegido_dos_grupos}. Examen formal NO EJECUTADO.")
    salida = "\n".join(lineas) + "\n"
    (CARPETA / "salida_limites.txt").write_text(salida, encoding="utf8")
    print(salida, end="")


if __name__ == "__main__":
    main()
