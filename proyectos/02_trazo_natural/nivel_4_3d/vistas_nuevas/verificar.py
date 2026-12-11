"""Comprueba los entregables de T18 y escribe un resumen de las mediciones."""
from collections import Counter
from pathlib import Path
from statistics import mean
import subprocess
import sys

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preparar import AQUI, ALTURAS, SEMILLA, antecedentes, guardar, leer


def png(nombre):
    with Image.open(AQUI / nombre) as im:
        im.load()
        assert im.format == "PNG" and im.convert("L").getextrema()[0] < 100, nombre
        return list(im.size)


def main():
    sorteo, examen = leer("vistas_sorteadas.json"), leer("examen.json")
    previos, medidas_previas, archivos = antecedentes()
    assert SEMILLA == sorteo["semilla"] == examen["semilla"] and archivos == sorteo["archivos_comparados"]
    informe = dict(semilla=SEMILLA, archivos_anteriores_comparados=len(archivos),
                   hoja_px=png("hoja_vistas.png"), objetos={})
    for nombre, vistas in examen["vistas"].items():
        assert Counter(v["fila"] for v in vistas) == dict.fromkeys(ALTURAS, 8)
        assert {(v["fila"], v["sector"]) for v in vistas} == {(f, i) for f in ALTURAS for i in range(1, 9)}
        for v, c in zip(vistas, sorteo["vistas"][nombre], strict=True):
            assert all(v["camara"][k] == c[k] for k in ("vuelta", "altura"))
            assert (v["fila"], v["sector"]) == (c["fila"], c["sector"])
            assert c["vuelta"] // 45 + 1 == c["sector"]
            assert ALTURAS[c["fila"]][0] <= c["altura"] <= ALTURAS[c["fila"]][1]
            for a in (c["vuelta"], c["altura"]):
                assert a not in previos
                previos.add(a)
        for p in leer(f"{nombre}.json")["piezas"]:
            for dimension in (p["tam"] if "tam" in p else (p["diametro"], p["alto"])):
                assert dimension not in medidas_previas
                medidas_previas.add(dimension)
        giro = leer(f"giro_{nombre}.json")
        cuadros = giro["cuadros"]
        assert Counter(c["fase"] for c in cuadros) == {"ojos": 30, "subida": 15, "arriba": 30, "bajada": 15}
        assert giro["cuadros_gif"] == giro["cuadros_mp4"] == len(cuadros) == 90
        assert 1 < giro["cuadros_gif_distintos"] <= len(cuadros)
        assert giro["duracion_ms"] == 7500 and all(c["por_la_mano"] > 0 for c in cuadros)
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(AQUI / f"{nombre}_girando.mp4"),
                        "-f", "null", "-"], check=True)
        forma = [v["forma_media_pct"] for v in vistas]
        cobertura = [v["cobertura_p95_pct"] for v in vistas]
        tapado = Counter()
        for v in vistas:
            tapado.update({k: n for k, n in v["tapado"].items() if k != "piezas"})
        acierto = 100 * (1 - tapado["desacuerdos"] / tapado["puntos"])
        ocultos = sum(v["trazos_ocultos"] for v in vistas)
        presion = max(v["max_presion_oculta_relativa"] for v in vistas + cuadros)
        pruebas = dict(forma=max(forma) <= 2 and max(cobertura) <= 5,
                       tapado=acierto >= 99 and tapado["tapados"] > 0 and tapado["firmes_tapados"] == 0,
                       tinta=ocultos > 0 and presion < 1)
        informe["objetos"][nombre] = dict(vistas=len(vistas), forma_promedio_pct=mean(forma),
                                          forma_peor_pct=max(forma), cobertura_peor_p95_pct=max(cobertura),
                                          tapado=dict(tapado, acuerdo_pct=acierto), trazos_ocultos=ocultos,
                                          max_presion_oculta_relativa=presion, pruebas=pruebas,
                                          giro=dict(cuadros=len(cuadros), distintos=giro["cuadros_gif_distintos"],
                                                    duracion_ms=giro["duracion_ms"],
                                                    forma_peor_pct=max(c["forma_media_pct"] for c in cuadros),
                                                    trazos=sum(c["trazos"] for c in cuadros),
                                                    red=sum(c["por_la_mano"] for c in cuadros),
                                                    tira_px=png(f"tira_{nombre}.png")))
    guardar("verificacion.json", informe)
    for nombre, v in informe["objetos"].items():
        print(nombre, v)
    if not all(all(r["pruebas"].values()) for r in informe["objetos"].values()):
        raise SystemExit("Hay pruebas fallidas. Ver verificacion.json.")


if __name__ == "__main__":
    main()
