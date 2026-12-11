"""Regenera únicamente las dos vueltas de la caja con carita, con el director v5 en CPU."""
from functools import partial
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import continuidad as c

sys.path.insert(0, str(c.NIVEL / "objetos_reales"))
import trazo_director_v5 as v5
import vuelta

np, m = c.np, c.m
DESTINO = c.AQUI / "director_v5"


def verificar_continuidad_previa():
    datos = m.leer(c.AQUI / "continuidad.json")
    assert datos["resumen"]["v4"]["naturalidad"]["total"] - datos["resumen"]["ajuste"]["naturalidad"]["total"] <= 1
    for t in datos["tramos"]:
        antes, ajuste = t["v4"], t["ajuste"]
        assert ajuste["huecos_puntas_radio_2_px"] < antes["huecos_puntas_radio_2_px"], t["tramo"]
        assert ajuste["max_salto_punta_radio_3_px"][0] <= antes["max_salto_punta_radio_3_px"][0] + 1, t["tramo"]
        assert ajuste["max_salto_tinta_pp"][0] <= antes["max_salto_tinta_pp"][0] + 10, t["tramo"]


def generar(nombre, guion, camaras, exam, dibujantes, cm, referencia):
    historico = m.leer(c.NIVEL / "version_noche_1dic" / nombre / "mediciones.json")
    antes = historico["cuadros"]
    filas, imagenes, posiciones = [], [], []
    movimientos = {n: [] for n in dibujantes}
    for numero, (previo, camara) in enumerate(zip(antes, camaras, strict=True), 1):
        assert (previo["cuadro"], previo["camara"]) == (numero, camara)
        fila, imgs, movs, puntos = c.evaluar(guion, previo, exam, dibujantes)
        ajuste = fila["ajuste"]
        assert ajuste["forma_media_pct"] <= 2, (numero, ajuste["forma_media_pct"])
        for clave in ("trazos", "por_la_mano", "de_un_toque"):
            assert ajuste["cuenta"][clave] == previo["v4"][clave], (numero, clave)
        filas.append(fila)
        imagenes.append(imgs["ajuste"])
        posiciones.append(puntos)
        for n in dibujantes:
            movimientos[n].append(movs[n])
        if numero == 1 or numero % 10 == 0:
            print(f"{nombre} · cuadro {numero}", flush=True)
    retorno = float(np.linalg.norm(posiciones[0] - posiciones[-1], axis=1).max())
    assert retorno <= 1e-9, (nombre, retorno)
    estados = [f["ajuste"]["estado_carita"] for f in filas]
    visible = [estado in ("libre", "parcial") for estado in estados]
    ocultos = [i for i, aparece in enumerate(visible, 1) if not aparece]
    vuelve = [i for i in range(2, len(visible) + 1) if visible[i - 1] and not visible[i - 2]]
    for clave, medicion in (("ocultos", ocultos), ("reaparece", vuelve)):
        assert medicion == historico["comprobacion"][clave], (clave, medicion)
    resumen = {n: dict(naturalidad=cm.tn.calificar(movimientos[n], referencia),
                      muestras_aristas=sum(f[n]["muestras_aristas"] for f in filas),
                      muestras_carita=sum(f[n]["muestras_carita"] for f in filas),
                      peor_forma_media_pct=max(f[n]["forma_media_pct"] for f in filas),
                      trazos_mano=sum(f[n]["cuenta"]["por_la_mano"] for f in filas),
                      trazos_motor=sum(f[n]["cuenta"]["de_un_toque"] for f in filas),
                      continuidad=c.comparar_cuadros(filas, n)) for n in dibujantes}
    assert resumen["v4"]["naturalidad"]["total"] - resumen["ajuste"]["naturalidad"]["total"] <= 1, nombre
    carpeta = DESTINO / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    seleccion = sorted(set(np.linspace(1, len(imagenes), 8).round().astype(int)) | set(vuelve))
    vuelta.hoja(carpeta / "tira.png", [imagenes[i - 1] for i in seleccion],
                [f"Cuadro {i} · {'Visible' if visible[i - 1] else 'Oculta'}" for i in seleccion], 4, 245)
    formatos = vuelta.exportar(carpeta, imagenes)
    vuelta.guardar(carpeta / "mediciones.json", dict(resumen=resumen, ocultos=ocultos, reaparece=vuelve,
                   retorno_px=retorno, formatos=formatos, cuadros=filas))
    print(f"{nombre} exportado · {formatos['mp4_cuadros']} dibujos · carita reaparece {vuelve}", flush=True)


def main():
    verificar_continuidad_previa()
    c.torch.set_num_threads(1)
    exam = m.cargar("examen_cubo", c.NIVEL / "lo_que_no_se_ve" / "examen.py")
    taller = v5.Taller()
    dibujantes = dict(v4=partial(m.v4.dibujar_guion, taller=taller, pincel=m.v4.Pincel()),
                      ajuste=partial(v5.dibujar_guion, taller=taller))
    referencia = c.referencia_opensketch(taller)
    nombres = {"vuelta_360": "cubo", "camara_subiendo": "cubo_subiendo"}
    for giro, guion, camaras in exam.caminos():
        if giro in nombres:
            generar(nombres[giro], guion, camaras, exam, dibujantes, taller.cm, referencia)


if __name__ == "__main__":
    main()
