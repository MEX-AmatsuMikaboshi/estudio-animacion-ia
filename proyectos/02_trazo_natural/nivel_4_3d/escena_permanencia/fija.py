"""Primera prueba de T24. Una pelota rueda detrás de una caja con cámara fija."""
import json
import os
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np
import torch
from PIL import Image, ImageChops, ImageDraw

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent / "objetos_reales"), str(AQUI.parents[3] / "herramientas")]
import mallas
import vuelta as v
from trazo_director_contorno import ContornoLimpio

td = v.td
CUADROS = 97
VERTICES = np.array([[-1, -1, -1], [+1, -1, -1], [+1, +1, -1], [-1, +1, -1],
                     [-1, -1, +1], [+1, -1, +1], [+1, +1, +1], [-1, +1, +1]])
CARAS = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (3, 7, 6, 2), (0, 1, 5, 4))
TRIANGULOS = [(a, b, c) for i, j, k, l in CARAS for a, b, c in ((i, j, k), (i, k, l))]


def a_escena(puntos, vista):
    return puntos @ vista.giro + vista.pivote


def figura(pieza, vista):
    centro = (pieza.centro - vista.pivote) @ vista.giro.T
    f = td.e3.Figura(pieza.figura, centro=centro, tam=td._tam_e3(pieza))
    f.R = vista.giro @ td.e3._rot(pieza.giro, 0, 0)
    return f


def lineas_contorno(pieza, vista):
    lineas = td.e3.lineas_de(figura(pieza, vista), vista.cam, n_curva=721)
    return [l for l in lineas if l.tipo == "contorno"]


def caja_en_papel(caja, vista, comprobar):
    lineas = []
    for l in lineas_contorno(caja, vista):
        p = a_escena(l.P3, vista)
        muestras = np.linspace(p[0], p[-1], 80)
        visibles = comprobar(muestras)
        assert visibles.all()
        lineas.extend(v.fragmentos(muestras, visibles, vista, l.sub))
    return lineas


def trazar(taller, perfil, pieza, lineas, semilla):
    if not lineas:
        return Image.new("RGB", (v.LADO, v.LADO), "white"), (0, 0)
    plan, lado = perfil.planear_escena(taller, [(pieza, lineas)], semilla)
    dibujo, cuenta = taller.dibujar(plan, lado, semilla + 5000)
    perfil.ajustar_dibujo(dibujo, plan, lado)
    im, _ = v.pintar(dibujo, [t.linea for t in plan])
    return im, (cuenta["trazos"], cuenta["por_la_mano"])


def marca_esfera(centro, radio, angulo):
    t = np.deg2rad(np.linspace(-42, 47, 161))
    x, y = .23 * np.cos(t * 1.2), np.sin(t)
    z = -np.sqrt(1 - x ** 2 - y ** 2)
    base = radio * np.column_stack((x, y, z))
    return centro + base @ td.e3._rot(0, 0, angulo).T


def libre_en_esfera(p, centro, radio, ojo):
    """Raíz de entrada del rayo para comprobar la visibilidad de la marca."""
    direccion, o = p - ojo, ojo - centro
    a = np.einsum("ij,ij->i", direccion, direccion)
    b = direccion @ o
    c = o @ o - radio ** 2
    entrada = (-b - np.sqrt(np.maximum(b ** 2 - a * c, 0))) / a
    return entrada >= 1 - 1e-6


def cambios(oculta):
    return [(int(a), int(b)) for a, b in v.td._corridas(np.asarray(oculta, bool))]


def main():
    torch.set_num_threads(5)
    guion = json.loads((AQUI / "caja_y_pelota.json").read_text(encoding="utf-8"))
    limpio, (caja, pelota), _ = td.leer_guion(guion)
    radio = pelota.ancho / 2
    salida = float(pelota.base[0])
    ruta = np.linspace(salida, -salida, CUADROS)
    vertices = caja.centro + VERTICES * np.asarray(td._tam_e3(caja)) / 2
    encuadre = np.vstack((vertices, pelota.centro - radio, pelota.centro + radio,
                          pelota.centro - radio + [-2 * salida, 0, 0],
                          pelota.centro + radio + [-2 * salida, 0, 0]))
    vista = v.Vista(encuadre, limpio["camara"]["vuelta"], limpio["camara"]["altura"])
    tr = vertices[np.asarray(TRIANGULOS)]
    rayos, caras = mallas.Rayos(tr, vista.ojo), mallas.CarasProyectadas(tr, vista)
    contadores = dict(muestras=0, desacuerdos=0)

    def comprobar(puntos):
        a, b = rayos.libres(puntos), caras.libres(puntos)
        contadores["muestras"] += len(a)
        contadores["desacuerdos"] += int(np.count_nonzero(a != b))
        assert np.array_equal(a, b)
        return a

    mascara_caja = Image.new("L", (v.LADO, v.LADO))
    sensor = ImageDraw.Draw(mascara_caja)
    for triangulo in tr:
        sensor.polygon(list(map(tuple, vista.proyectar(triangulo))), fill=255)
    caja_ocupa = np.asarray(mascara_caja) > 0
    max_fondo_caja = float(vista.a_camara(vertices)[:, 2].max())
    perfil, taller = ContornoLimpio(), td.Taller("3d")
    semilla = limpio["semilla"]
    en_papel = caja_en_papel(caja, vista, comprobar)
    base, cuenta_caja = trazar(taller, perfil, caja, en_papel, semilla)
    caja_centro_px = float(vista.proyectar(caja.centro[None])[0, 0])
    imagenes, filas = [], []
    for i, x in enumerate(ruta):
        antes = contadores["muestras"]
        pelota.base[0] = x
        c = pelota.centro
        assert abs(c[1] - radio) <= 1e-12
        assert vista.a_camara(c[None])[0, 2] - radio > max_fondo_caja
        angulo = float(np.rad2deg(-(x - salida) / radio))
        l, = lineas_contorno(pelota, vista)
        p = a_escena(l.P3, vista)
        visible = comprobar(p)
        lineas = v.fragmentos(p, visible, vista, "silueta", cerrada=True)
        m = marca_esfera(c, radio, angulo)
        frente = np.einsum("ij,ij->i", m - c, vista.ojo - m) >= 0
        assert np.array_equal(frente, libre_en_esfera(m, c, radio, vista.ojo))
        marca_libre = comprobar(m) & frente
        lineas.extend(v.fragmentos(m, marca_libre, vista, "silueta", nombre="marca giratoria"))
        dibujo, cuenta = trazar(taller, perfil, pelota, lineas, semilla + 7)
        dibujo.paste("white", mask=mascara_caja)
        imprime = np.asarray(dibujo)[:, :, 0] < 220
        assert not (imprime & caja_ocupa).any()
        _, columnas = np.nonzero(imprime)
        cuadro = ImageChops.darker(base, dibujo)
        if not visible.any() and not marca_libre.any():
            assert ImageChops.difference(cuadro, base).getbbox() is None
        filas.append(dict(cuadro=i, x=float(x), giro=angulo, centro_px=vista.proyectar(c[None])[0].tolist(),
                          silueta_visible=int(visible.sum()), marca_visible=int(marca_libre.sum()),
                          muestras=contadores["muestras"] - antes, trazos_pelota=cuenta[0], de_la_mano=cuenta[1],
                          pixeles_pelota=len(columnas),
                          centro_tinta_x=float(columnas.mean()) if len(columnas) else None))
        imagenes.append(cuadro)
    geo = cambios([row["silueta_visible"] == 0 and row["marca_visible"] == 0 for row in filas])
    tinta = cambios([row["pixeles_pelota"] == 0 for row in filas])
    assert len(geo) == len(tinta) == 1, (geo, tinta)
    (a, b), = tinta
    assert 0 < a <= b - 2 and b < CUADROS - 1
    assert max(abs(g - t) for g, t in zip(geo[0], tinta[0])) <= 1, (geo, tinta)
    assert filas[a - 1]["centro_tinta_x"] < caja_centro_px < filas[b + 1]["centro_tinta_x"]
    saltos = np.diff([f["centro_px"][0] for f in filas])
    assert 0 < saltos.min() <= saltos.max() <= 6.
    resumen = dict(cuadros=CUADROS, ocultos_geometria=geo[0], ocultos_tinta=tinta[0], vuelve_en=b + 1,
                   salto_max_px=float(saltos.max()), trazos_caja=cuenta_caja[0], mano_caja=cuenta_caja[1],
                   trazos_pelota=sum(f["trazos_pelota"] for f in filas),
                   mano_pelota=sum(f["de_la_mano"] for f in filas), **contadores)
    indices = sorted({0, 15, a - 8, a - 4, a - 1, a, (a + b) // 2, b, b + 1, b + 4, 81, 96})
    v.hoja(AQUI / "tira_fija.png", [imagenes[j] for j in indices],
           [f"Cuadro {j}" for j in indices], 4, 245)
    carpeta = AQUI / "fija"
    carpeta.mkdir(exist_ok=True)
    resumen["formatos"] = v.exportar(carpeta, imagenes)
    v.guardar(AQUI / "fija_mediciones.json", dict(resumen=resumen, cuadros=filas))
    print(json.dumps(resumen, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
