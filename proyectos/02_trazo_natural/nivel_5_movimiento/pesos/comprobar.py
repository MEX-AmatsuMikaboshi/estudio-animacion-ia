"""Referencia numérica de T29 y verificación del MP4 decodificado."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

NOMBRES = ("pesada", "media", "ligera")
GOLPES = dict(pesada=(14, 18), media=(14, 38, 56, 70), ligera=(20, 56, 88, 116))
VECINOS = dict(pesada=(), media=(12, 16, 36, 40, 54, 58), ligera=(18, 22, 54, 58, 86, 90))
RADIO_GOLPE = dict(pesada=.495, media=.46, ligera=.47)
RADIO_ESTIRADO = dict(pesada=.5, media=.54, ligera=.53)


def guardar(ruta, datos):
    temporal = ruta.with_suffix(ruta.suffix + ".tmp")
    temporal.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporal.replace(ruta)


def integrar(duracion, altura, velocidad, k):
    return solve_ivp(lambda t, estado: (estado[1], -2 - k * estado[1]), (0, duracion),
                     (altura, velocidad), rtol=1e-11, atol=1e-12, dense_output=True).sol


def referencia_ligera():
    primero = 5 / 6
    k = brentq(lambda k: integrar(primero, 49 / 72, 0., k)(primero)[0], 0., .5, xtol=1e-13)
    caida = integrar(primero, 49 / 72, 0., k)
    vuelos = [(0, 20, caida)]
    golpes = []
    for inicio, fin in ((20, 56), (56, 88), (88, 116)):
        duracion = (fin - inicio) / 24
        velocidad = brentq(lambda v: integrar(duracion, 0., v, k)(duracion)[0], 0., 3., xtol=1e-13)
        anterior_inicio, _, anterior = vuelos[-1]
        llegada = abs(float(anterior((inicio - anterior_inicio) / 24)[1]))
        vuelo = integrar(duracion, 0., velocidad, k)
        cima = brentq(lambda t: vuelo(t)[1], 0., duracion)
        golpes.append(dict(cuadro=inicio, llegada_D_s=llegada, salida_D_s=velocidad,
                           cima_D=float(vuelo(cima)[0]), cima_cuadro=inicio + 24 * cima))
        vuelos.append((inicio, fin, vuelo))
    golpes.append(dict(cuadro=116, llegada_D_s=abs(float(vuelos[-1][2](28 / 24)[1])), salida_D_s=0.))
    return k, vuelos, golpes


def referencia(nombre, n, vuelos):
    golpes = GOLPES[nombre]
    if n >= golpes[-1]:
        h = 0.
    elif nombre == "ligera":
        inicio, _, solucion = next(v for v in vuelos if v[0] <= n <= v[1])
        h = float(solucion((n - inicio) / 24)[0])
    elif n <= golpes[0]:
        h = (196 - n * n) / 288
    else:
        ini, fin = next((a, b) for a, b in zip(golpes, golpes[1:]) if a <= n <= b)
        h = ((fin - ini) ** 2 / 4 - (n - (ini + fin) / 2) ** 2) / 288
    vertical = RADIO_GOLPE[nombre] if n in golpes else RADIO_ESTIRADO[nombre] if n in VECINOS[nombre] else .5
    return h, vertical


def medir_poses(filas):
    k, vuelos, velocidades = referencia_ligera()
    resumen = {}
    for nombre in NOMBRES:
        poses = filas[nombre]
        golpes = GOLPES[nombre]
        assert [r["cuadro"] for r in poses] == list(range(0, 120, 2))
        assert all(np.isfinite([r["centro_y_D"], *r["radios_D"]]).all() for r in poses)
        errores, radios, volumenes, alturas = [], [], [], []
        for r in poses:
            alto, radio = referencia(nombre, r["cuadro"], vuelos)
            errores.append(abs(r["centro_y_D"] - alto - radio))
            radios.append(abs(r["radios_D"][1] - radio))
            volumenes.append(abs(np.prod(r["radios_D"]) / .125 - 1))
            alturas.append(r["centro_y_D"] - r["radios_D"][1])
        en_piso = [r["cuadro"] for r, h in zip(poses, alturas, strict=True) if abs(h) <= 1e-9]
        contactos = [n for n in en_piso if n <= golpes[-1]]
        assert contactos == list(golpes), (nombre, contactos)
        assert en_piso == [*golpes[:-1], *range(golpes[-1], 120, 2)]
        assert min(alturas) >= -1e-9 and max(errores) <= .02 and max(volumenes) <= 1e-9 and max(radios) <= 1e-9
        cima = max(h for r, h in zip(poses, alturas, strict=True) if golpes[0] < r["cuadro"] < golpes[1])
        resumen[nombre] = dict(contactos=contactos, asentada_desde=golpes[-1], primer_rebote_muestreado_D=cima,
                               error_centro_max_D=max(errores), error_radio_vertical_max_D=max(radios),
                               error_volumen_relativo_max=max(map(float, volumenes)), altura_min_D=min(alturas))
    assert abs(resumen["pesada"]["primer_rebote_muestreado_D"] - 1 / 72) < 1e-9
    assert abs(resumen["media"]["primer_rebote_muestreado_D"] - .5) < 1e-9
    assert resumen["ligera"]["primer_rebote_muestreado_D"] > .5
    assert all(0 <= r["salida_D_s"] < r["llegada_D_s"] for r in velocidades)
    return dict(pelotas=resumen, freno_referencia_1_s=k, golpes_ligera=velocidades)


def verificar_video(ruta):
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
           "stream=width,height,r_frame_rate,avg_frame_rate,nb_read_frames,duration", "-of", "json", str(ruta)]
    datos = json.loads(subprocess.check_output(cmd))["streams"][0]
    md5 = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(ruta), "-f", "framemd5", "-"], text=True)
    cuadros = [linea.split(",") for linea in md5.splitlines() if linea and not linea.startswith("#")]
    hashes = [r[-1].strip() for r in cuadros]
    pares = sum(a == b for a, b in zip(hashes[::2], hashes[1::2], strict=True))
    assert datos["avg_frame_rate"] == datos["r_frame_rate"] == "24/1"
    assert int(datos["nb_read_frames"]) == len(cuadros) == 120 and pares == 60
    assert [int(r[2]) for r in cuadros] == list(range(120)) and all(int(r[3]) == 1 for r in cuadros)
    return dict(**datos, pares_identicos=pares, dibujos_distintos=len(set(hashes)), md5_decodificado=hashes)


if __name__ == "__main__":
    from trayectorias import CUADROS, FRENO, pose

    filas = {nombre: [dict(cuadro=n, centro_y_D=centro, radios_D=radios)
                     for n in CUADROS for centro, radios in (pose(nombre, n),)] for nombre in NOMBRES}
    examen = medir_poses(filas)
    assert abs(FRENO - examen["freno_referencia_1_s"]) < 1e-9
    guardar(AQUI / "trayectorias.json", dict(freno_1_s=FRENO, verificacion=examen, poses=filas))
    print(json.dumps(examen, ensure_ascii=False, indent=2))
