"""Prepara pares del examen T06. Ejecutar desde el vigilante. Ver RESULTADO.md."""
import hashlib
import sys
from pathlib import Path

import numpy as np

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA.parents[3] / "herramientas"))
import trazo_datos as datos
import trazo_mano as mano
import trazo_medidas as medidas
from trazo_vigilante import esperar_si_caliente


def huella(a):
    return hashlib.sha256(a.astype("<f4", copy=False).tobytes()).digest()


def seleccionar():
    # Los pares de T05 no guardan el ID original. Su contenido sí permite
    # excluir TODOS los trazos hermanos al reconocer uno solo del dibujo.
    with np.load(mano.DATOS) as archivo:
        t, i = archivo["trazos"], archivo["inicio_trazo"]
        vistos = {huella(t[a:b]) for a, b in zip(i[:-1], i[1:])}
    rng = np.random.default_rng(6061)
    humanos, ids, categorias, grupos, escalas = [], [], [], [], []
    seleccionados = set()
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
    return humanos, ids, categorias, grupos, escalas


def main():
    humanos, ids, cats, grupos, escalas = seleccionar()
    guias = [mano.guia_de(a) for a in humanos]
    modelo = mano.Mano()
    generados = []
    for i in range(0, len(guias), 64):
        esperar_si_caliente()
        generados.extend(modelo.dibujar(guias[i:i + 64], semilla=6820 + i))
        if i % 512 == 0:
            print(f"Generados {len(generados)} de {len(guias)}", flush=True)
    rng = np.random.default_rng(6062)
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
