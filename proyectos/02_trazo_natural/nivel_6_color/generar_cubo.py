"""Colorea el giro con cámara que sube del cubo de T21, con su marca original."""
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

AQUI = Path(__file__).resolve().parent
T21 = AQUI.parent / "nivel_4_3d" / "lo_que_no_se_ve"
sys.path.insert(0, str(AQUI))
from generar_taza import catalogo, medir_retorno
from pintar_color import FONDO, LUZ, MUESTRAS, UMBRAL_BRILLO, UMBRAL_SOMBRA
from pintar_color import componer, medir_mascara, posiciones, rasterizar, reducir, tono, unitarios

especificacion = importlib.util.spec_from_file_location("examen_t21", T21 / "examen.py")
cubo = importlib.util.module_from_spec(especificacion)
especificacion.loader.exec_module(cubo)

director = catalogo.director
LADO = cubo.LADO
SALIDA = AQUI / "cubo"
PALETA = np.array([(216, 158, 105), (149, 97, 82), (249, 213, 150)], dtype=np.uint8)
ARISTA = (79, 51, 42)
MARCA = (112, 47, 33)


def malla_cubo(pieza):
    """Reutiliza las caras orientadas que comprueba T21."""
    vertices = (cubo.CORNERS * [pieza.ancho, pieza.alto, pieza.fondo] / 2) + pieza.centro
    caras = np.array(list(cubo.CARAS.values()))
    indices = np.concatenate([caras[:, [0, 1, 2]], caras[:, [0, 2, 3]]])
    triangulos = vertices[indices]
    normales = unitarios(np.cross(triangulos[:, 1] - triangulos[:, 0], triangulos[:, 2] - triangulos[:, 0]))
    return vertices, triangulos, normales


def colorear(vista, triangulos, normales):
    inv, _, caras = rasterizar(vista, triangulos, np.arange(len(triangulos)), LADO)
    y, x = np.nonzero(caras >= 0)
    puntos = posiciones(vista, (x + .5) / MUESTRAS, (y + .5) / MUESTRAS, 1 / inv[y, x], LADO)
    tonos = tono(normales[caras[y, x]], puntos, vista.ojo, True)
    rgb = np.empty((*inv.shape, 3), dtype=np.uint8)
    rgb[:] = FONDO
    rgb[y, x] = PALETA[tonos]
    return reducir(rgb, LADO), caras, np.bincount(tonos, minlength=3)


def generar():
    _, guion, ruta = next(x for x in cubo.caminos() if x[0] == "camara_subiendo")
    conservado = (T21 / "cubo.json").read_text(encoding="utf-8")
    _, (pieza,), _, _ = director.leer_guion(conservado)
    if guion["camara"]["distancia"] != 4.4 or pieza.giro != 0:
        raise ValueError("La cámara y malla de esta prueba siguen el guion del cubo T21.")
    vertices, triangulos, normales = malla_cubo(pieza)
    videos, filas = [], []
    inicio = None
    taller, pincel = director.Taller(), director.Pincel()
    for i, camara in enumerate(ruta):
        r = director.dibujar_guion(conservado, LADO, camara, taller, pincel)
        vista = catalogo.v.Vista(vertices, camara["vuelta"], camara["altura"])
        vista_del_director = r["vista"]
        fig = vista_del_director.figs[0]
        limites = cubo.CORNERS * np.array(fig.tam) / 2
        proy = vista_del_director.cam.proyectar(fig.mundo(limites)) * vista_del_director.esc + vista_del_director.desp
        error_proy = float(np.abs(proy - vista.proyectar(vertices)).max())
        capa, caras, tonos = colorear(vista, triangulos, normales)
        tinta = director.pintar(dict(r, marcas=[]), solo_firme=True, ss=cubo.SS, grosor=cubo.GROSOR)
        imagen = componer(capa, tinta, tinta=ARISTA)
        marca, _ = director.td.pintar_calcomanias(r["marcas"], LADO, cubo.SS, cubo.GROSOR)
        imagen.paste(MARCA, mask=marca)
        referencia = cubo.referencia(vista_del_director)
        med_marca = cubo.comprobar_tinta(r["marcas"], referencia)
        rayos = catalogo.Rayos(triangulos, vista.ojo)
        muestras, desacuerdos = medir_mascara(vista, caras, rayos, LADO)
        filas.append(dict(cuadro=i, giro=camara["vuelta"], altura=camara["altura"], muestras=muestras,
                          desacuerdos=desacuerdos, error_vertices_px=error_proy, tonos=tonos.tolist(),
                          pixeles_carita=med_marca["pixeles_firmes"],
                          pixeles_carita_fuera_de_cara=med_marca["firmes_fuera_franja"]))
        videos.append(imagen)
        capas = (capa, marca.convert("RGB"), imagen)
        if i == 0:
            inicio = capas
    retorno = medir_retorno(inicio, capas)
    retorno["carita"] = retorno.pop("tinta")
    nivel = [f["cuadro"] for f in filas if f["pixeles_carita"]]
    oculta = [f["cuadro"] for f in filas if not f["pixeles_carita"]]
    conteo = np.sum([f["tonos"] for f in filas], axis=0)
    formato = catalogo.exportar(SALIDA, videos, cubo.FPS)
    resumen = dict(muestras_de_mascara=sum(f["muestras"] for f in filas),
                   desacuerdos=sum(f["desacuerdos"] for f in filas),
                   peor_error_vertices_px=max(f["error_vertices_px"] for f in filas),
                   primer_oculto=oculta[0] if oculta else None,
                   ultimo_oculto=oculta[-1] if oculta else None,
                   reaparece=oculta[-1] + 1 if oculta and oculta[-1] < len(filas) - 1 else None,
                   vistas_con_carita=len(nivel), vistas_sin_carita=len(oculta),
                   pixeles_carita_fuera_de_cara=sum(f["pixeles_carita_fuera_de_cara"] for f in filas),
                   subpixeles_base_sombra_brillo=conteo.tolist(), retorno=retorno, video=formato)
    pruebas = dict(
        mascara=not resumen["desacuerdos"],
        registro_del_trazo=resumen["peor_error_vertices_px"] < 1e-8,
        carita_se_oculta_y_regresa=(0 in nivel and len(filas) - 1 in nivel
                                  and bool(oculta) and len(oculta) == oculta[-1] - oculta[0] + 1
                                  and not resumen["pixeles_carita_fuera_de_cara"]),
        tres_tonos=bool(np.all(conteo > 0)),
        retorno=all(n == 0 for n in retorno.values()),
        video=formato["valido"],
    )
    seleccion = sorted({0, 6, 12, 18, 24, 30, 36, 42, 48, 54, len(filas) - 1}
                       | ({oculta[0], oculta[-1] + 1} if oculta and oculta[-1] < len(filas) - 1 else set()))
    catalogo.v.hoja(SALIDA / "tira.png", [videos[i] for i in seleccion],
                    [f"{i:03d}   Giro {filas[i]['giro']:.0f}°   {'Marca visible' if i in nivel else 'Marca oculta'}"
                     for i in seleccion], 4, 222)
    estados = {k: "APROBADA" if v else "FALLIDA" for k, v in pruebas.items()}
    estados["preferencia_visual_del_usuario"] = "NO EJECUTADA"
    catalogo.v.guardar(SALIDA / "examen.json", dict(guion=guion, luz=LUZ.tolist(), paleta=PALETA.tolist(),
        umbrales=dict(sombra=UMBRAL_SOMBRA, brillo=UMBRAL_BRILLO),
        fondo=FONDO, arista=ARISTA, marca=MARCA, muestras_por_pixel=MUESTRAS ** 2,
        pruebas=estados, resumen=resumen, cuadros=filas))
    print(json.dumps(dict(pruebas=estados, resumen=resumen), ensure_ascii=False), flush=True)
    if not all(pruebas.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    catalogo.torch.set_num_threads(4)
    generar()
