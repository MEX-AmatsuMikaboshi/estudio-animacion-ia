"""Compara el afinado del labio con la presión de líneas abiertas en OpenSketch."""
import json
from pathlib import Path
import sys

import numpy as np

AQUI = Path(__file__).resolve().parent
DATOS = AQUI.parents[1] / "datos/opensketch"
sys.path.insert(0, str(AQUI.parents[3] / "investigacion/14_trazo_natural/perspectiva"))
from medir_opensketch import trazos_de


def analizar_humanos():
    personas = ("Professional4", "Professional5", "Professional6")
    cocientes, autores, dibujos = [], set(), 0
    for persona in personas:
        bocetos = DATOS / "sketches_json_first_viewpoint" / persona
        rótulos = DATOS / "sketches_labeling_first_viewpoint" / persona
        for archivo in sorted(bocetos.glob("*/view1_presentation.json")):
            etiquetas = rótulos / archivo.parent.name / "strokes_lines_types_view1_presentation.json"
            if not etiquetas.is_file():
                continue
            trazos, _ = trazos_de(archivo, etiquetas)
            if trazos is None:
                continue
            dibujos += 1
            for etiqueta, muestras in trazos:
                if etiqueta not in (0, 1, 2, 24) or len(muestras) < 8:
                    continue
                xy, presión = muestras[:, :2], muestras[:, 2]
                s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
                cuerda = np.linalg.norm(xy[-1]-xy[0])
                if s[-1] < 25 or not .15 <= cuerda/s[-1] <= .98:
                    continue
                medio = np.median(np.interp(np.linspace(.25, .75, 31)*s[-1], s, presión))
                if medio > 0:
                    cocientes.append(presión[[0, -1]] / medio)
                    autores.add(persona)
    return np.asarray(cocientes), sorted(autores), dibujos


def resumen(cocientes):
    if not len(cocientes):
        raise ValueError("No hay trazos abiertos para comparar.")
    q = np.percentile(cocientes, [25, 50, 75], axis=0)
    return dict(trazos=len(cocientes), inicio_q25_q50_q75=q[:, 0].tolist(), fin_q25_q50_q75=q[:, 1].tolist())


def main():
    casos = json.loads((AQUI / "medidas_taza.json").read_text(encoding="utf8"))
    sintéticos = [t["puntas_relativas"] for v in casos["vistas"].values() for t in v["después"]["trazos"]
                  if t["guia"].startswith("labio_") and t["puntas_relativas"] is not None]
    humanos, personas, dibujos = analizar_humanos()
    datos = dict(taza_linea_v2=resumen(sintéticos), opensketch_presion=resumen(humanos),
                 personas=personas, dibujos_leidos=dibujos,
                 alcance="Presión registrada en bocetos de presentación frente a ancho calculado de la tinta. "
                         "La comparación es descriptiva."
                 )
    (AQUI / "diagnostico_humano.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    print(json.dumps(datos, ensure_ascii=True))


if __name__ == "__main__":
    main()
