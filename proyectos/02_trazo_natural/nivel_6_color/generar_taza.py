"""Colorea la vuelta de la taza T31 con el mismo dibujo y cámara, en CPU."""
import argparse
import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

AQUI = Path(__file__).resolve().parent
CATALOGO = AQUI.parent / "catalogo_objetos" / "taza"
sys.path[:0] = [str(AQUI), str(CATALOGO)]
import generar as catalogo
from pintar_color import (CERAMICA, EXTERIOR, FONDO, LUZ, MUESTRAS, NOMBRES, PISO, TINTA,
                          UMBRAL_BRILLO, UMBRAL_SOMBRA, capa_taza, componer, huecos,
                          medir_mascara, superficies_taza, unitarios)

LADO = catalogo.v.LADO
SALIDA = AQUI / "taza"
CLAVES_TRAZO = ("trazos", "por_la_mano", "forma_media_pct", "forma_p95_pct", "pixeles_recortados_3x")


def comprobar_pared(taza, vista, pintura, regio):
    """Sondea la pared en dos lugares fijos del objeto, cuando miran a cámara."""
    horizontal = unitarios(LUZ * [1, 0, 1])
    puntos = taza.radio_exterior * np.array([horizontal, -horizontal]) + [0, taza.alto / 2, 0]
    filas = {}
    for nombre, p, n, esperado in zip(("iluminado", "en_sombra"), puntos, (horizontal, -horizontal),
                                      ((0, 2), (1,)), strict=True):
        if n @ unitarios(vista.ojo - p) <= .45:
            continue
        x, y = np.floor(vista.proyectar(p[None])[0]).astype(int)
        muestra = regio[y * MUESTRAS:(y + 1) * MUESTRAS, x * MUESTRAS:(x + 1) * MUESTRAS]
        color = pintura.getpixel((int(x), int(y)))
        filas[nombre] = {"rgb": color, "coincide": bool(
            np.all(muestra == EXTERIOR) and any(tuple(CERAMICA[EXTERIOR, t]) == color for t in esperado)
        )}
    return filas


def medir_retorno(primero, actual):
    return {nombre: int(np.count_nonzero(np.any(np.asarray(a) != np.asarray(b), axis=2)))
            for nombre, a, b in zip(("sin_tinta", "tinta", "compuesto"), primero, actual, strict=True)}


def generar(piloto):
    destino = SALIDA / "piloto" if piloto else SALIDA
    destino.mkdir(parents=True, exist_ok=True)
    guion = json.loads((CATALOGO / "guion.json").read_text(encoding="utf-8"))
    original = json.loads((CATALOGO / "examen.json").read_text(encoding="utf-8"))["vuelta"]
    taza = catalogo.Taza.desde_guion(guion)
    cuerpo, asa = taza.mallas()
    vertices = np.vstack((cuerpo.vertices, asa.vertices))
    triangulos = np.concatenate((cuerpo.triangulos, asa.triangulos))
    superficies = superficies_taza(cuerpo, asa)
    cam = guion["camara"]
    ruta = catalogo.camino(cam["giro_inicial"], cam["alturas_hoja"][-1])
    taller, pincel = catalogo.director.Taller(), catalogo.director.Pincel()
    seleccion = sorted({0, 11, 24, 35, 47, 59, 72, 84, 104, 125, 151, len(ruta) - 1})
    ejemplo = {0, 35, len(ruta) - 1}
    muestra = {0, 11, 35, 72, 104, len(ruta) - 1} if piloto else set(range(len(ruta)))

    inicios, retornos, videos, filas, imagenes, rotulos, comparativa = {}, {}, [], [], [], [], []
    for i, (fase, giro, altura) in enumerate(ruta):
        if i not in muestra:
            continue
        vista = catalogo.v.Vista(vertices, giro, altura)
        grupos, med = catalogo.preparar(taza, vertices, triangulos, giro, altura)
        tinta, mano, _, _ = catalogo.dibujar(taller, pincel, grupos, guion["semilla"])
        capa, regiones, tonos = capa_taza(taza, vista, triangulos, superficies, LADO)
        imagen = componer(capa, tinta)
        rayos = catalogo.Rayos(triangulos, vista.ojo)
        puntos, desacuerdos = medir_mascara(vista, regiones, rayos, LADO)
        pared = comprobar_pared(taza, vista, capa, regiones)
        prev = original[i]
        comparables = ("fase", "giro", "altura")
        previo = (tuple(prev[k] for k in comparables) == (fase, giro, altura)
                  and all(mano[k] == prev[k] for k in CLAVES_TRAZO))
        sueltas = (capa, tinta, imagen)
        if fase.startswith("vuelta"):
            inicios.setdefault(altura, sueltas)
        if fase.startswith("regreso"):
            retornos[fase] = medir_retorno(inicios[altura], sueltas)
        if piloto or i in seleccion:
            imagenes.append(imagen)
            rotulos.append(f"{i:03d}   Giro {giro % 360:.0f}°   Altura {altura:.0f}°")
        if i in ejemplo:
            comparativa.extend((tinta, capa, imagen))
        videos.append(imagen)
        hueco = huecos(regiones)
        filas.append(dict(cuadro=i, fase=fase, giro=giro, altura=altura,
                          manchas=tonos.tolist(), pixeles_muestreados=puntos,
                          desacuerdos=desacuerdos, huecos_area_px=hueco,
                          piso_px=float(np.count_nonzero(regiones == PISO) / MUESTRAS ** 2),
                          fondo_centro_geom_visible=med["fondo_centro_visible"], pared=pared,
                          coincide_linea_catalogo=previo, **{k: mano[k] for k in CLAVES_TRAZO}))
        if piloto or i % 24 == 0:
            print(f"Dibujo {i:03d}, tonos {tonos.tolist()}, huecos {hueco}, desacuerdos {desacuerdos}.",
                  flush=True)

    catalogo.v.hoja(destino / "tira.png", imagenes, rotulos, 4, 240)
    catalogo.v.hoja(destino / "capas.png", comparativa,
                    [f"{i:03d}   {capa}" for i in sorted(ejemplo)
                     for capa in ("Trazo del catálogo", "Relleno", "Relleno con trazo")], 3, 300)
    if piloto:
        print(json.dumps(retornos, ensure_ascii=False), flush=True)
        return

    fps = cam["dibujos_por_segundo"]
    formato = catalogo.exportar(destino, videos, fps)
    altos = [f for f in filas if f["fase"] == "vuelta desde arriba"]
    nivel = [f for f in filas if f["fase"] == "vuelta a la altura"]
    puntos = sum(f["pixeles_muestreados"] for f in filas)
    desacuerdos = sum(f["desacuerdos"] for f in filas)
    huecos_laterales = [f for f in nivel if f["huecos_area_px"]]
    tonos = np.sum([f["manchas"] for f in filas], axis=0)
    pared = {p: [f["pared"][p]["coincide"] for f in filas if p in f["pared"]]
             for p in ("iluminado", "en_sombra")}
    pruebas = {
        "mascara_contra_rayos": desacuerdos == 0,
        "hueco_asa": bool(huecos_laterales),
        "interior": all(f["piso_px"] > 0 and f["fondo_centro_geom_visible"] for f in altos)
                    and all(f["piso_px"] == 0 and not f["fondo_centro_geom_visible"] for f in nivel),
        "luz_fija": all(p and all(p) for p in pared.values()),
        "tres_tonos": bool(np.all(tonos > 0)),
        "retorno": len(retornos) == 2 and all(n == 0 for r in retornos.values() for n in r.values()),
        "trazo_de_catalogo": all(f["coincide_linea_catalogo"] for f in filas),
        "video": formato["valido"],
    }
    resumen = dict(muestras_de_mascara=puntos, desacuerdos=desacuerdos,
                   vistas_nivel=len(nivel), vistas_altas=len(altos),
                   vistas_con_hueco_a_nivel=len(huecos_laterales),
                   hueco_mayor_px=max((f["huecos_area_px"][0] for f in huecos_laterales), default=0),
                   paredes_sondeadas={p: len(v) for p, v in pared.items()},
                   errores_sondas_pared={p: len(v) - sum(v) for p, v in pared.items()},
                   subpixeles_base_sombra_brillo=tonos.tolist(), pixeles_distintos_en_retornos=retornos,
                   cuadros_con_trazo_de_catalogo=sum(f["coincide_linea_catalogo"] for f in filas),
                   trazos=sum(f["trazos"] for f in filas), trazos_mano=sum(f["por_la_mano"] for f in filas),
                   peor_forma_media_pct=max(f["forma_media_pct"] for f in filas), video=formato)
    estados = {k: "APROBADA" if v else "FALLIDA" for k, v in pruebas.items()}
    estados["preferencia_visual_del_usuario"] = "NO EJECUTADA"
    catalogo.v.guardar(destino / "examen.json", dict(guion=guion, luz=LUZ.tolist(),
        umbrales=dict(sombra=UMBRAL_SOMBRA, brillo=UMBRAL_BRILLO),
        paleta={n: rgb.tolist() for n, rgb in zip(NOMBRES, CERAMICA, strict=True)},
        fondo=FONDO, tinta=TINTA, muestras_por_pixel=MUESTRAS ** 2,
        pruebas=estados, resumen=resumen, cuadros=filas))
    print(json.dumps(dict(pruebas=estados, resumen=resumen), ensure_ascii=False), flush=True)
    if not all(pruebas.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    opciones = argparse.ArgumentParser(description=__doc__)
    opciones.add_argument("--piloto", action="store_true", help="Dibuja seis vistas para revisar las capas.")
    args = opciones.parse_args()
    catalogo.torch.set_num_threads(4)
    with patch.object(catalogo.td.e3, "pintar", catalogo.pintar_trazos):
        generar(args.piloto)
