"""Comprueba las dos tomas y resume cuándo se ve cada parte de la taza."""
import sys
from itertools import groupby
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from poses import AQUI, guardar, leer


def cuadros(filas, oculta):
    periodos = []
    for estado, grupo in groupby(filas, key=oculta):
        ns = [f["cuadro"] for f in grupo]
        if estado:
            periodos.append([ns[0], ns[-1]])
    return periodos


def examinar_toma(nombre, poses):
    datos = leer(AQUI / f"examen_{nombre}.json")
    resumen, filas = datos["resumen"], datos["poses"]
    assert len(filas) == len(poses) == 41
    for f, p in zip(filas, poses, strict=True):
        assert all(f[k] == p[k] for k in p)
    assert all(estado == "APROBADA" for estado in resumen["estados"].values())
    assert (AQUI / f"{nombre}.mp4").is_file() and (AQUI / f"tira_{nombre}.png").is_file()
    assert len(resumen["tira"]) == 8
    visibles_tinta = {
        "asa": lambda f: sum(n for k, n in f["pixeles"].items() if k.startswith("asa/")),
        "interior": lambda f: sum(n for k, n in f["pixeles"].items() if k.endswith("_interior"))
    }
    periodos = {}
    for parte, pixeles in visibles_tinta.items():
        geo = cuadros(filas, lambda f: f[parte] == 0)
        tinta = cuadros(filas, lambda f: pixeles(f) == 0)
        assert all(pixeles(f) == 0 for f in filas if f[parte] == 0)
        periodos[parte] = dict(oculta_en_guias=geo, oculta_en_tinta=tinta,
                               vistas_con_tinta=sum(pixeles(f) > 0 for f in filas))
    if nombre == "orbita":
        for parte in ("asa", "interior"):
            assert any(0 < a <= b < filas[-1]["cuadro"] for a, b in periodos[parte]["oculta_en_guias"])
            assert any(0 < a <= b < filas[-1]["cuadro"] for a, b in periodos[parte]["oculta_en_tinta"])
    return dict(periodos=periodos, comparaciones=sum(resumen["muestras"].values()),
                empates=sum(resumen["empates"].values()), desacuerdos=sum(resumen["desacuerdos"].values()),
                forma_media_max_pct=resumen["peor_forma_media_pct"],
                trazos_taza=sum(f["mano_taza"]["trazos"] for f in filas),
                trazos_de_la_mano=sum(f["mano_taza"]["por_la_mano"] for f in filas),
                pares_identicos=resumen["video"]["pares_identicos"])


def main():
    datos = leer(AQUI / "poses.json")
    apoyos = leer(AQUI / "contactos.json")
    assert all(estado == "APROBADA" for estado in apoyos["estados"].values())
    tomas = {n: examinar_toma(n, datos["poses"]) for n in ("fija", "orbita")}
    suma = {k: sum(t[k] for t in tomas.values()) for k in ("comparaciones", "empates", "desacuerdos")}
    guardar(AQUI / "entrega.json", dict(tomas=tomas, total=suma, poses_identicas=True))
    print(dict(total=suma, tomas=tomas))


if __name__ == "__main__":
    main()
