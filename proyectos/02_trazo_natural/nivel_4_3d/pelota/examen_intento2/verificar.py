"""Desde pelota: python -I examen_intento2/verificar.py (después de guardar la apuesta)."""
import json
from math import comb
from pathlib import Path

import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent


def leer(ruta):
    return json.loads((AQUI / ruta).read_text(encoding="utf-8"))


def calificar_hoja(carpeta=Path(".")):
    clave = leer(carpeta / "clave.json")
    apuesta = set(leer(carpeta / "apuesta_codex.json")["mano"])
    mano = {d["numero"] for d in clave if d["quien"] == "mano"}
    assert len(clave) == 24 and len(apuesta) == len(mano) == 12
    assert apuesta <= set(range(1, 25))
    # Con 12 apuestas de mano, k aciertos de mano implican k aciertos de humano.
    k = len(mano & apuesta)
    p = sum(comb(12, t) ** 2 for t in range(13) if abs(t - 6) >= abs(k - 6)) / comb(24, 12)
    return dict(aciertos=2 * k, total=24, p_bilateral=p,
                estado="FALLIDA" if p < .05 else "APROBADA", alcance="lectura local de elipses completas")


def main():
    examen = leer("examen.json")
    previo = leer("../examen/examen.json")
    assert [d["escena"] for d in examen["dibujos"]] == [d["escena"] for d in previo["dibujos"]]
    assert examen["semilla_mano"] == previo["semilla_mano"] == 6000
    judge = leer("juez_cpu_arcos.json")
    assert len(judge["historia"]) == 4
    uso = leer("uso_de_la_red.json")
    with np.load(AQUI / "trazos_mano_juez.npz") as z:
        puntos = np.diff(z["pru_i"])
        assert sum(d["primera_pasada"]["trazos"] for d in uso) == len(puntos)
        assert int((puntos >= 3).sum()) == judge["prueba"]["mano"]
    gif = leer("gif.json")
    with Image.open(AQUI / "pelota_volteando.gif") as im:
        assert im.n_frames == len(gif["cuadros"]) == 16
        for i in range(im.n_frames):
            im.seek(i)
            im.load()
    for png in ("hoja_a_ciegas", "hoja_rotulada", "examen_hoja", "examen_hoja_mano", "tira_pelota"):
        with Image.open(AQUI / (png + ".png")) as im:
            im.verify()
    cruce = leer("diagnostico.json")
    assert max(abs(d["diferencia_reproduccion"]) for d in cruce) < 1e-6
    fuera = {}
    for sub in ("ecuador", "meridiano"):
        fuera[sub] = [i for i, d in enumerate(examen["dibujos"]) if d["cruz"][sub]["diferencia"] > 5]
    formas_gif = [100 * d["dist_media_frac"] for d in gif["cuadros"]]
    dev = leer("desarrollo.json")
    resultado = dict(escenas_identicas=len(uso), fuera_de_tolerancia=fuera,
                     curvas_reintentadas=sum(d["curvas_reintentadas"] for d in uso),
                     arcos_red=sum(d["arcos_red"] for d in uso), arcos_totales=sum(d["arcos"] for d in uso),
                     desarrollo_red=sum(d["arcos_red"] for d in dev), desarrollo_total=sum(d["arcos"] for d in dev),
                     juez=judge["exactitud_equilibrada"], ciegas=calificar_hoja(),
                     aciertos_hoja_adicional=calificar_hoja(Path("comparacion_visual"))["aciertos"],
                     forma_gif_porcentaje=[min(formas_gif), max(formas_gif)])
    print(json.dumps(resultado, ensure_ascii=False, indent=1))
    (AQUI / "verificacion.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
