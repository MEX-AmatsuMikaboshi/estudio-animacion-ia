"""Comprueba el punto de control en CPU, los trazos exportados y la lectura a ciegas de T05."""
import json
import sys
from pathlib import Path

import numpy as np
import torch

carpeta = Path(__file__).resolve().parent
sys.path.insert(0, str(carpeta.parents[2] / "herramientas"))
import trazo_datos
import trazo_mano


def main():
    resultados = json.loads((carpeta / "resultados.json").read_text(encoding="utf8"))
    modelo = trazo_mano.crear_red()
    guardado = torch.load(carpeta / "mano.pt", map_location="cpu")
    modelo.load_state_dict(guardado["red"])
    optimizador = torch.optim.AdamW(modelo.parameters())
    optimizador.load_state_dict(guardado["opt"])
    assert all(torch.isfinite(p).all() for p in modelo.parameters())
    assert guardado["paso"] == resultados["_mano_paso"]
    print(f"Modelo y optimizador cargados en CPU. Paso {guardado['paso']}.")

    conjunto = trazo_datos.Conjunto(str(carpeta / "trazos_mano_v1_prueba.npz"))
    assert conjunto.n_trazos == resultados["mano_v1_con_pixeles"]["n"] == 400
    for k in range(conjunto.n_trazos):
        puntos = conjunto.trazo(k)
        assert len(puntos) >= 2 and np.isfinite(puntos).all(), k
        assert puntos[0, 2] == 0 and (np.diff(puntos[:, 2]) > 0).all(), k
    print(f"{conjunto.n_trazos} trazos exportados con coordenadas finitas y tiempos crecientes.")
    assert resultados["guias_nuevas"]["n"] == 50
    tiempos = resultados["repeticiones_duracion_ms"]
    assert len(tiempos) == 5 and all(len(set(fila)) == len(fila) == 5 for fila in tiempos)
    print("50 guías nuevas. En cada una de las cinco series cambió la duración en las cinco repeticiones.")

    # Respuestas de la lectura visual de Codex, fijadas antes de abrir la clave.
    elegidos_como_mano = {1, 2, 3, 5, 7, 10, 12, 13, 14, 15, 17, 18}
    clave = json.loads((carpeta / "hoja_a_ciegas_previa_clave.json").read_text(encoding="utf8"))
    assert set(clave) == {str(i) for i in range(1, 25)}
    assert list(clave.values()).count("mano") == list(clave.values()).count("persona") == 12
    aciertos = sum((int(i) in elegidos_como_mano) == (origen == "mano") for i, origen in clave.items())
    print(f"Lectura visual de esta hoja por Codex: {aciertos}/{len(clave)} aciertos.")


if __name__ == "__main__":
    main()
