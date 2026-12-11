"""Prueba en validación la influencia de los tiempos de entrada y salida."""
from pathlib import Path
import sys

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import examen as ex


def main():
    torch.set_num_threads(4)
    dev = torch.device("cpu")
    red = ex.juez.crear_red()
    ultimo = torch.load(ex.CARPETA / "ultimo.pt", map_location=dev)
    red.load_state_dict(ultimo["red"])
    torch.optim.AdamW(red.parameters()).load_state_dict(ultimo["opt"])
    red.load_state_dict(torch.load(ex.CARPETA / "juez_t06.pt", map_location=dev)["red"])
    with np.load(ex.CARPETA / "pares.npz") as z:
        val = np.flatnonzero(z["grupo"] == "validacion")
        personas = ex.por_trazo(z, "persona")
        maquinas = ex.por_trazo(z, "mano")
        guias = ex.por_trazo(z, "guia")
        error_max = max(abs(ex.error_forma(maquinas[i], guias[i]) - ex.mano.error_guia(maquinas[i], guias[i]))
                        for i in val[:16])
    # Intercambio diagnóstico: conserva todas las posiciones y los intervalos
    # interiores. La versión que dibuja en producción carece de estos tiempos.
    originales, cambiados = [], []
    for i in val:
        h, m = personas[i], maquinas[i]
        dh, dm = np.diff(h[:, 2]), np.diff(m[:, 2])
        modificado = m.copy()
        if len(dm) >= 2:
            dm[[0, -1]] = dh[[0, -1]]
            modificado[1:, 2] = m[0, 2] + np.cumsum(dm)
        originales.append(ex.juez.rasgos_entrada(m))
        cambiados.append(ex.juez.rasgos_entrada(modificado))
    def clasificar(feats):
        return ex.juez.predecir(red, feats, dev, tam=64) > .5

    antes, despues = clasificar(originales), clasificar(cambiados)
    res = dict(n=len(val), falsas_humanas_antes=int(antes.sum()), falsas_humanas_despues=int(despues.sum()),
               cambiaron_a_humana=int((~antes & despues).sum()), cambiaron_a_mano=int((antes & ~despues).sum()),
               ultima_epoca=len(ultimo["historia"]), diferencia_max_error_en_16_pares=error_max)
    ex.escribir("diagnostico.json", res)
    print(res)


if __name__ == "__main__":
    main()
