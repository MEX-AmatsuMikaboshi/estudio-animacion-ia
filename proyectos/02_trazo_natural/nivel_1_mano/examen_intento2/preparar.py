"""Prepara los pares del examen T06, intento 2 (mano v2). Igual que ../examen/preparar.py, con tres cambios:
  1) dibuja con trazo_mano_v2.ManoV2 (ritmo de entrada y salida de una plantilla humana de entrenamiento);
  2) excluye también los 3 800 dibujos del intento 1 (y todos sus trazos hermanos);
  3) otras semillas, para que los dibujos de examen sean nuevos.
Ejecutar desde el vigilante (usa la GPU para dibujar). Ver RESULTADO.md.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[3] / "herramientas"))
import trazo_datos as datos  # noqa: E402
import trazo_mano as mano  # noqa: E402
import trazo_mano_v2 as mano2  # noqa: E402
import trazo_medidas as medidas  # noqa: E402
from trazo_vigilante import esperar_si_caliente  # noqa: E402


def huella(a):
    return hashlib.sha256(a.astype("<f4", copy=False).tobytes()).digest()


def seleccionar():
    with np.load(mano.DATOS) as archivo:
        t, i = archivo["trazos"], archivo["inicio_trazo"]
        vistos = {huella(t[a:b]) for a, b in zip(i[:-1], i[1:])}
    with np.load(CARPETA.parent / "examen" / "pares.npz") as z1:
        seleccionados = set(str(k) for k in z1["id"])          # dibujos del intento 1: fuera
    n_previos = len(seleccionados)
    rng = np.random.default_rng(7061)
    humanos, ids, categorias, grupos, escalas = [], [], [], [], []
    for cat in mano.CATS:
        c = datos.Conjunto(cat)
        orden = iter(rng.permutation(c.n_dibujos))
        for grupo, cuota in [("entreno", 650), ("validacion", 120), ("examen", 180)]:
            n = 0
            for d in orden:
                kid = str(c.ids[d])
                if not kid or kid in seleccionados:
                    continue
                hermanos = [medidas.limpiar(a) for a in c.dibujo(d)]
                for a in hermanos:
                    a[:, 2] -= a[0, 2]
                if any(huella(a) in vistos for a in hermanos):
                    continue
                aptos = [a for a in hermanos if 4 <= len(a) <= mano.MAX_PUNTOS and medidas.largo(a) >= 0.03]
                if not aptos:
                    continue
                a = aptos[rng.integers(len(aptos))]
                seleccionados.add(kid)
                vistos.update(huella(s) for s in hermanos)
                humanos.append(a)
                ids.append(kid)
                categorias.append(cat)
                grupos.append(grupo)
                escalas.append(c.escala[d])
                n += 1
                if n == cuota:
                    break
            if n != cuota:
                raise ValueError(f"Solo hay {n}/{cuota} dibujos disponibles para {cat}/{grupo}")
            print(cat, grupo, n, flush=True)
    print("Excluidos por ser del intento 1:", n_previos, flush=True)
    return humanos, ids, categorias, grupos, escalas


def main():
    humanos, ids, cats, grupos, escalas = seleccionar()
    guias = [mano.guia_de(a) for a in humanos]
    modelo = mano2.ManoV2()
    generados = []
    for i in range(0, len(guias), 64):
        esperar_si_caliente()
        generados.extend(modelo.dibujar(guias[i:i + 64], semilla=7820 + i))
        if i % 512 == 0:
            print(f"Generados {len(generados)} de {len(guias)}", flush=True)
    rng = np.random.default_rng(7062)
    pixeles = [mano.a_pixeles(a, e, rng) for a, e in zip(generados, escalas)]
    salida = dict(id=ids, categoria=cats, grupo=grupos, escala=escalas, paso_mano=modelo.ck["paso"])
    for nombre, lista in [("persona", humanos), ("guia", guias), ("continua", generados), ("mano", pixeles)]:
        salida[nombre], salida["inicio_" + nombre] = mano.empacar([a.astype(np.float32) for a in lista])
    tmp = CARPETA / "pares_temporal.npz"
    np.savez_compressed(tmp, **salida)
    tmp.replace(CARPETA / "pares.npz")
    print("Pares guardados. Dibujos únicos:", len(set(ids)), flush=True)


if __name__ == "__main__":
    main()
