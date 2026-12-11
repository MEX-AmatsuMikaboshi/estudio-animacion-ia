"""24 vistas y vuelta completa de una taza hueca, en CPU."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent), str(AQUI.parents[4] / "herramientas")]
import dibujar as base
import geometria as g
import mallas
import vuelta as v

td = v.td
SILUETAS = ("base", "borde_exterior", "borde_interior", "fondo", "lado_1", "lado_2")
ALTURA_VUELTA_ALTA = 62


def preparar(piezas, giro, altura):
    vista = v.Vista(np.vstack([m.vertices for m in piezas]), giro, altura)
    triangulos = np.concatenate([m.triangulos for m in piezas])
    rayos = mallas.Rayos(triangulos, vista.ojo)
    caras = mallas.CarasProyectadas(triangulos, vista)
    nombres = list(SILUETAS)
    if vista.ojo[1] <= g.ALTURA:
        nombres.remove("fondo")
    if np.linalg.norm(vista.ojo[[0, 2]]) <= g.RADIO_EXTERIOR:
        del nombres[-2:]
    guias = base.guias(vista.ojo)
    grupos, datos = [], {}
    total = desacuerdos = fronteras = 0
    asas = [f"asa_{i + 1}" for i in range(len(guias[1]))]
    for pieza, curvas, etiquetas in zip(("cuerpo", "asa"), guias, (nombres, asas)):
        lineas = []
        polo = td.Pieza(pieza, "cilindro", 1, 1, 1)
        for nombre, (p, sub, cerrada) in zip(etiquetas, curvas, strict=True):
            muestras = base.densificar(p, vista.proyectar)
            libres = rayos.libres(muestras)
            referencia = caras.libres(muestras)
            desacuerdos += int(np.count_nonzero(libres != referencia))
            fronteras += int(np.count_nonzero(libres[1:] != libres[:-1]))
            total += len(muestras)
            datos[nombre] = dict(muestras=len(muestras), a_la_vista=int(libres.sum()))
            lineas.extend(v.fragmentos(muestras, libres, vista, sub, cerrada, nombre=nombre))
        grupos.append((polo, lineas))
    interior = np.array([[0, g.GROSOR_FONDO, 0]])
    fondo = bool(rayos.libres(interior)[0])
    desacuerdos += int(fondo != caras.libres(interior)[0])
    return grupos, dict(muestras=total + 1, desacuerdos=desacuerdos, cortes=fronteras,
                       fondo_centro_visible=fondo, guias=datos)


def dibujar(taller, grupos, prob_repaso):
    plan, lado = v.planear(taller, grupos, base.SEMILLA, prob_repaso)
    trazos, cuenta = taller.dibujar(plan, lado, base.SEMILLA + 5000)
    origen = [t.linea for t in plan]
    lineas = [l for _, grupo in grupos for l in grupo]
    im, cortados = v.pintar(trazos, origen)
    datos = dict(**cuenta, **td.medir_forma(trazos, lineas, lado), pixeles_recortados_3x=cortados)
    return im, datos, trazos, origen


def medir_tinta(im, grupos):
    esqueleto = Image.new("1", (v.LADO, v.LADO))
    dr = ImageDraw.Draw(esqueleto)
    for _, lineas in grupos:
        for l in lineas:
            dr.line(list(map(tuple, l.P)), fill=1, width=1)
    oscuro = np.asarray(im)[:, :, 0] < 140
    distancia = distance_transform_edt(~np.asarray(esqueleto, dtype=bool))
    return dict(pixeles_oscuros=int(oscuro.sum()), oscuros_a_mas_2px=int((oscuro & (distancia > 2)).sum()))


def comparar(taller):
    piezas = g.geometria()
    ims, filas, rotulos = [], [], []
    for giro, altura in base.VISTAS:
        grupos, _ = preparar(piezas, giro, altura)
        for prob in (.85, .15):
            im, m, _, _ = dibujar(taller, grupos, prob)
            ims.append(im)
            rotulos.append(f"{giro}° / {altura}°  ·  repasos {prob:.0%}")
            filas.append(dict(giro=giro, altura=altura, prob_repaso=prob, **m, **medir_tinta(im, grupos)))
    v.hoja(AQUI / "antes_despues_repasos.png", ims, rotulos, 2, 300)
    v.guardar(AQUI / "comparacion_repasos.json", filas)


def regreso(primera, segunda):
    a, b = ([l for _, grupo in muestra for l in grupo] for muestra in (primera, segunda))
    if len(a) != len(b):
        raise RuntimeError("El contorno de la taza cambió de composición en el regreso.")
    pts = np.concatenate([l.P for l in a])
    errores = []
    for l, m in zip(a, b):
        if l.extra["nombre"] != m.extra["nombre"] or len(l.P) != len(m.P):
            raise RuntimeError("El arco de la taza cambió en el regreso.")
        errores.append(np.linalg.norm(l.P - m.P, axis=1).max())
    return float(100 * max(errores) / np.ptp(pts, axis=0).max())


def medir_alturas(piezas):
    """Aísla la altura necesaria para ver el centro del fondo en toda la vuelta."""
    vertices = np.vstack([m.vertices for m in piezas])
    triangulos = np.concatenate([m.triangulos for m in piezas])
    centro = [0, g.GROSOR_FONDO, 0]
    filas = []
    for altura in (55, 58, 60, ALTURA_VUELTA_ALTA):
        ojos = [v.Vista(vertices, giro, altura).ojo for giro in range(0, 360, 5)]
        visibles = sum(g.primer_cruce(ojo, centro, triangulos) >= 1 - mallas.MARGEN for ojo in ojos)
        filas.append(dict(altura=altura, a_la_vista=visibles, giros=len(ojos)))
    v.guardar(AQUI / "desarrollo_altura.json", filas)


def examen(taller):
    piezas = g.geometria()
    medir_alturas(piezas)
    imagenes, filas, titulos = [], [], []
    for altura in (*v.ALTURAS[:2], ALTURA_VUELTA_ALTA):
        for vuelta in range(v.GIRO_INICIAL, v.GIRO_INICIAL + 360, 45):
            grupos, tapado = preparar(piezas, vuelta, altura)
            im, medida, _, _ = dibujar(taller, grupos, .15)
            imagenes.append(im)
            filas.append(dict(vuelta=vuelta, altura=altura, **medida, **tapado))
            titulos.append(f"Giro {vuelta}°  ·  Altura {altura}°")
    v.hoja(AQUI / "hoja_vistas.png", imagenes, titulos, 8, 236)
    v.guardar(AQUI / "vistas.json", filas)

    imagenes, titulos, giros, inicio = [], [], [], {}
    retornos = {}
    for i, (fase, vuelta, altura) in enumerate(v.camino(alto_alto=ALTURA_VUELTA_ALTA)):
        grupos, tapado = preparar(piezas, vuelta, altura)
        im, medidas, trazos, origen = dibujar(taller, grupos, .15)
        if i == 0:
            total = td._tiempo_total(trazos)
            prefacio = [v.pintar(trazos, origen, total * (j + 1) / 30)[0] for j in range(30)]
        if fase in ("vuelta a la altura", "vuelta desde arriba") and altura not in inicio:
            inicio[altura] = grupos
        if fase.startswith("regreso"):
            retornos[fase] = regreso(inicio[altura], grupos)
        imagenes.append(im)
        giros.append(dict(cuadro=i, fase=fase, vuelta=vuelta, altura=altura, **medidas, **tapado))
        titulos.append(f"Giro {vuelta % 360:.0f}°  ·  Altura {altura:.0f}°")
        if i % 24 == 0:
            print(json.dumps(dict(cuadro=i, **medidas, **tapado), ensure_ascii=False), flush=True)
    indices = (0, 17, 35, 54, 72, 84, 97, 114, 133, 151, 169, 189)
    v.hoja(AQUI / "tira.png", [imagenes[i] for i in indices], [titulos[i] for i in indices], 4, 245)
    formatos = v.exportar(AQUI, prefacio + imagenes + [imagenes[-1]] * 12)
    resumen = dict(hoja=v.resumen(filas), giro=v.resumen(giros), retorno_pct=retornos, formatos=formatos,
                   mano=taller.mano)
    v.guardar(AQUI / "vuelta.json", dict(resumen=resumen, cuadros=giros))
    print(json.dumps(resumen, ensure_ascii=False), flush=True)
    assert all(f["forma_media_pct"] <= 2 and f["desacuerdos"] == 0 for f in filas + giros)
    assert all(x <= 1 for x in retornos.values())
    assert not any(f["fondo_centro_visible"] for f in filas + giros if f["altura"] <= 0)
    assert all(f["fondo_centro_visible"] for f in filas + giros if f["altura"] >= ALTURA_VUELTA_ALTA)
    nivel = [f for f in giros if f["altura"] == 0]
    assert any(not any(k.startswith("asa") and m["a_la_vista"] for k, m in f["guias"].items()) for f in nivel)
    assert any(any(k.startswith("asa") and m["a_la_vista"] for k, m in f["guias"].items()) for f in nivel)


def main():
    import torch

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--solo-comparacion", action="store_true")
    args = ap.parse_args()
    torch.set_num_threads(5)
    taller = td.Taller("3d")
    comparar(taller)
    if not args.solo_comparacion:
        examen(taller)


if __name__ == "__main__":
    main()
