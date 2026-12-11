"""Verifica los archivos y cuenta los cuadros realmente guardados. Uso: python -I -B verificar.py."""
from collections import Counter
from hashlib import sha256
import json
from math import isclose
from pathlib import Path

from PIL import Image, ImageSequence

AQUI = Path(__file__).resolve().parent


def leer(nombre):
    return json.loads((AQUI / nombre).read_text(encoding="utf-8"))


def png(nombre):
    with Image.open(AQUI / nombre) as im:
        im.load()
        assert im.format == "PNG" and im.convert("L").getextrema()[0] < 100, nombre
        return im.size


def main():
    examen = leer("examen.json")
    assert len(examen["dibujos"]) == 36
    assert sorted(Counter((f["escena"]["tipo"], f["escena"]["altura"]) for f in examen["dibujos"]).values()) == [4] * 9
    assert examen["visibilidad"]["todos_antes_del_contorno"]
    assert examen["visibilidad"]["grosor_max_relativo"] < 1
    clave = leer("clave.json")
    assert [f["numero"] for f in clave] == list(range(1, 25))
    assert Counter(f["quien"] for f in clave) == {"mano": 12, "disenador": 12}
    assert Counter(f["figura"] for f in clave if f["quien"] == "mano") == {"cilindro": 4, "cono": 4, "piramide": 4}
    apuesta = set(leer("apuesta_codex.json")["mano"])
    assert len(apuesta) == 12 and apuesta <= set(range(1, 25))
    errores = [f["numero"] for f in clave if (f["numero"] in apuesta) != (f["quien"] == "mano")]
    nombres = ("hoja_vistas.png", "hoja_examen.png", "hoja_a_ciegas.png", "hoja_rotulada.png")
    hojas = {nombre: png(nombre) for nombre in nombres}
    with Image.open(AQUI / "hoja_a_ciegas.png") as ciega, Image.open(AQUI / "hoja_rotulada.png") as rotulada:
        assert ciega.size == rotulada.size
        for y in range(0, ciega.height, 257):
            zona = (0, y, ciega.width, y + 230)
            assert ciega.crop(zona).tobytes() == rotulada.crop(zona).tobytes()

    giros = {}
    for figura, datos in leer("giros.json")["solidos"].items():
        cuadros = datos["cuadros"]
        assert [f["grados"] for f in cuadros] == [7.5 * i for i in range(48)]
        with Image.open(AQUI / f"{figura}_girando.gif") as im:
            assert im.format == "GIF" and im.info["loop"] == 0 and im.size == (420, 420)
            distintos, ms = set(), 0
            for cuadro in ImageSequence.Iterator(im):
                rgba = cuadro.convert("RGB")
                assert rgba.convert("L").getextrema()[0] < 100
                distintos.add(sha256(rgba.tobytes()).hexdigest())
                ms += cuadro.info["duration"]
            assert im.n_frames == len(distintos) == 48 and ms == 4320
        assert all(0 < f["red"] <= f["trazos"] for f in cuadros)
        n_red = sum(f["red"] for f in cuadros)
        n_trazos = sum(f["trazos"] for f in cuadros)
        giros[figura] = dict(cuadros=len(cuadros), cuadros_distintos=len(distintos), duracion_ms=ms,
                             trazos_red=n_red, trazos_total=n_trazos, tira=png(f"tira_{figura}.png"))
    juez = leer("juez_cpu.json")
    assert [f["epoca"] for f in juez["historia"]] == [1, 2, 3, 4]
    assert juez["semilla_examen"] == examen["semilla_escenas"]
    assert juez["prueba"]["mano"] == examen["trazos_total"]
    assert juez["dibujos_examen"] == len(examen["dibujos"]) and juez["dibujos_entrenamiento"] == 108
    exactitud = (juez["acierto_humanos"] + juez["acierto_mano"]) / 2
    assert isclose(exactitud, juez["exactitud_equilibrada"])
    assert juez["umbral"] == .60 and juez["estado"] == ("APROBADA" if exactitud <= .60 else "FALLIDA")
    assert (AQUI / "juez_cpu.pt").stat().st_size > 0
    informe = dict(_como="python -I -B verificar.py", vistas=len(examen["dibujos"]), recortes=len(clave),
                   lectura_local=dict(aciertos=len(clave) - len(errores), errores=errores), hojas=hojas, giros=giros,
                   juez=dict(epocas=len(juez["historia"]), exactitud_equilibrada=exactitud, estado=juez["estado"]))
    (AQUI / "verificacion.json").write_text(json.dumps(informe, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(informe, ensure_ascii=False))


if __name__ == "__main__":
    main()
