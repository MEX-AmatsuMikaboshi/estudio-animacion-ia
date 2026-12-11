"""Mide continuidad de aristas y uniones en cuatro tramos del cubo con cámara ascendente."""
import argparse
from functools import partial
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir_aristas as m
from trazo_aristas_cubo import PincelAristas

np, torch = m.np, m.torch
AQUI, NIVEL = m.AQUI, m.NIVEL
TRAMOS = ((4, 8), (15, 22), (26, 30), (44, 48))
VERSIONES = ("v4", "ajuste")
RADIO_UNION = 5


def carga_uniones(imagen, aristas):
    esquinas = {}
    for a in aristas:
        if a["ocultacion"]:
            continue
        for i, punto in zip(a["vertices"], (a["inicio"], a["fin"]), strict=True):
            xy, aristas_visibles = esquinas.setdefault(i, (punto, []))
            aristas_visibles.append(a["vertices"])
    oscuridad = np.asarray(imagen).mean(axis=2) < m.OSCURO
    uniones = {}
    for i, (punto, aristas_visibles) in esquinas.items():
        if len(aristas_visibles) < 2:
            continue
        x, y = np.asarray(punto)
        x0, y0 = np.maximum(0, np.ceil([x - RADIO_UNION, y - RADIO_UNION]).astype(int))
        x1, y1 = np.minimum(imagen.size, np.floor([x + RADIO_UNION, y + RADIO_UNION]).astype(int) + 1)
        dx, dy = np.meshgrid(np.arange(x0, x1) - x, np.arange(y0, y1) - y)
        disco = dx ** 2 + dy ** 2 <= RADIO_UNION ** 2
        oscuros = int((oscuridad[y0:y1, x0:x1] & disco).sum())
        pixeles = int(disco.sum())
        uniones[str(i)] = dict(aristas=sorted(aristas_visibles), oscuros=oscuros, pixeles=pixeles,
                              cobertura_pct=100 * oscuros / pixeles)
    return uniones


def huecos_de_punta(aristas, campo):
    return {f"{a['vertices'][0]}-{a['vertices'][1]}-{punta}":
            sum(h["largo_px"] for h in a[campo] if h["ubicacion"] == punta)
            for a in aristas if not a["ocultacion"] for punta in ("inicio", "final")}


def comparar_cuadros(filas, nombre):
    suma_huecos = 0.
    puntas, uniones = [], []
    for f in filas:
        r = f[nombre]
        suma_huecos += sum(huecos_de_punta(r["aristas"], "sin_tinta").values())
        puntas.append(huecos_de_punta(r["aristas"], "sin_tinta_radio_3"))
        uniones.append(r["uniones"])
    saltos_punta, saltos_tinta = [], []
    for f, pa, pb, ua, ub in zip(filas[1:], puntas[:-1], puntas[1:], uniones[:-1], uniones[1:], strict=True):
        for id_punta in (k for k in pa if k in pb):
            saltos_punta.append((abs(pb[id_punta] - pa[id_punta]), f["cuadro"], id_punta))
        for vertice, inicio in ua.items():
            fin = ub.get(vertice)
            if fin is not None and inicio["aristas"] == fin["aristas"]:
                salto = abs(fin["cobertura_pct"] - inicio["cobertura_pct"])
                saltos_tinta.append((salto, f["cuadro"], vertice))
    return dict(huecos_puntas_radio_2_px=round(suma_huecos, 2),
                max_salto_punta_radio_3_px=max(saltos_punta), max_salto_tinta_pp=max(saltos_tinta),
                comparaciones_puntas=len(saltos_punta), comparaciones_uniones=len(saltos_tinta),
                pico_tinta_pct=max(u["cobertura_pct"] for cuadro in uniones for u in cuadro.values()))


def hoja(imagenes):
    lado, fila = 232, 258
    panel = m.Image.new("RGB", (8 * lado, 8 * fila), (235, 238, 242))
    rotulos = m.ImageDraw.Draw(panel)
    fuente = m.fuente(17)
    for i, (a, b) in enumerate(TRAMOS):
        for columna, numero in enumerate(range(a, b + 1)):
            for j, nombre in enumerate(VERSIONES):
                x, y = columna * lado, (i * 2 + j) * fila
                rotulos.text((x + 9, y + 5), f"Cuadro {numero} · {nombre}", font=fuente, fill=(26, 35, 44))
                im = imagenes[nombre][numero].resize((lado - 8, lado - 8), m.Image.Resampling.LANCZOS)
                panel.paste(im, (x + 4, y + 26))
    panel.save(AQUI / "continuidad.png")


def evaluar(guion, previo, exam, dibujantes):
    numero = previo["cuadro"]
    fila, imagenes, movimientos = dict(cuadro=numero, camara=previo["camara"]), {}, {}
    for nombre, dibujar in dibujantes.items():
        dibujo = dibujar(guion, 480, previo["camara"])
        im, aristas, muestras = m.medir(dibujo, exam)
        lineas = [l for _, grupo in dibujo["grupos"] for l in grupo]
        forma = m.v4.td.medir_forma(dibujo["dibujo"], lineas, dibujo["ancho"])["forma_media_pct"]
        referencia = exam.referencia(dibujo["vista"])
        marca, = dibujo["marcas"]
        estado, proyecciones = exam.examinar(marca, referencia)
        assert estado["estado"] == previo["v4"]["estado"], numero
        assert all(t["desacuerdos"] == 0 for t in estado["trazos"]), numero
        assert exam.comprobar_tinta(dibujo["marcas"], referencia) == previo["v4"]["tinta"], numero
        firme, _ = m.v4.td.pintar_calcomanias(dibujo["marcas"], 480, exam.SS, exam.GROSOR)
        if nombre == "v4":
            base, base_lineas, base_firme = dibujo, lineas, np.asarray(firme)
            forma_archivada = previo["v4"]["forma_media_pct"]
            assert forma == forma_archivada, (numero, forma, forma_archivada)
            for clave in ("trazos", "por_la_mano", "de_un_toque"):
                assert dibujo["info"][clave] == previo["v4"][clave], (numero, clave)
        else:
            np.testing.assert_array_equal(base_firme, np.asarray(firme))
            for a, b in zip(base_lineas, lineas, strict=True):
                assert (a.tipo, a.sub) == (b.tipo, b.sub), numero
                np.testing.assert_array_equal(a.P, b.P)
            for a, b in zip(base["dibujo"], dibujo["dibujo"], strict=True):
                assert (a["tipo"], a["sub"], a["pausa_ms"]) == (b["tipo"], b["sub"], b["pausa_ms"]), numero
                np.testing.assert_array_equal(a["xy_t"][:, 2], b["xy_t"][:, 2])
                if a["tipo"] != "contorno" or a["sub"] != "arista":
                    np.testing.assert_array_equal(a["xy_t"], b["xy_t"])
        fila[nombre] = dict(aristas=aristas, uniones=carga_uniones(im, aristas), muestras_aristas=muestras,
                            muestras_carita=sum(t["puntos"] for t in estado["trazos"]),
                            forma_media_pct=forma, estado_carita=estado["estado"], cuenta=dibujo["info"])
        imagenes[nombre] = im
        movimientos[nombre] = m.firme_normalizado(dibujo)
    return fila, imagenes, movimientos, np.concatenate(proyecciones)


def referencia_opensketch(taller):
    cm = taller.cm
    control = cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True)
    return cm.RefOS([[p for p, e in zip(b["trazos"], b["etiquetas"], strict=True)
                      if e in cm.GRUPO_CONTORNO] for b in control])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.parse_args()
    torch.set_num_threads(1)
    exam = m.cargar("examen_cubo", NIVEL / "lo_que_no_se_ve" / "examen.py")
    anteriores = m.leer(NIVEL / "version_noche_1dic" / "cubo_subiendo" / "mediciones.json")["cuadros"]
    guion = m.leer(NIVEL / "lo_que_no_se_ve" / "cubo.json")
    taller = m.v4.Taller()
    cm, referencia = taller.cm, referencia_opensketch(taller)
    pinceles = dict(v4=m.v4.Pincel(), ajuste=PincelAristas())
    dibujantes = {n: partial(m.v4.dibujar_guion, taller=taller, pincel=p) for n, p in pinceles.items()}
    filas, imagenes, movimientos = {}, {n: {} for n in VERSIONES}, {n: {} for n in VERSIONES}
    tramos = []
    for a, b in TRAMOS:
        tramo = list(range(a, b + 1))
        for numero in tramo:
            previo = anteriores[numero - 1]
            assert previo["cuadro"] == numero
            filas[numero], imgs, movs, _ = evaluar(guion, previo, exam, dibujantes)
            for n in VERSIONES:
                imagenes[n][numero], movimientos[n][numero] = imgs[n], movs[n]
            print(f"Cuadro {numero} medido", flush=True)
        tramos.append(dict(tramo=[a, b], **{
            n: dict(comparar_cuadros([filas[k] for k in tramo], n),
                    naturalidad=cm.tn.calificar([movimientos[n][k] for k in tramo], referencia))
            for n in VERSIONES}))
    resumen = {n: dict(naturalidad=cm.tn.calificar(list(movimientos[n].values()), referencia),
                       muestras_aristas=sum(f[n]["muestras_aristas"] for f in filas.values()),
                       muestras_carita=sum(f[n]["muestras_carita"] for f in filas.values()),
                       peor_forma_media_pct=max(f[n]["forma_media_pct"] for f in filas.values()))
               for n in VERSIONES}
    m.escribir(AQUI / "continuidad.json", dict(resumen=resumen, tramos=tramos, cuadros=list(filas.values())))
    hoja(imagenes)


if __name__ == "__main__":
    main()
