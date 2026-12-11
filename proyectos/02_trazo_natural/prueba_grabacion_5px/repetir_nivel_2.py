"""Repite la receta del juez de T07 con el filtro aplicado a una copia.

Ver RESULTADO.md para los tres comandos (preparar, entrenar y evaluar).
"""
import argparse
import hashlib
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir

DESTINO = medir.CARPETA / "nivel_2"
RUTA = DESTINO / "dibujos.npz"
ORIGINALES = medir.NIVEL_2 / "dibujos.npz"


def preparar():
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    grabar = medir.cargar(medir.PROYECTO / "nivel_3_rasgos" / "examen_intento4" / "preparar.py", "filtro_t08").grabar
    excepciones = dict.fromkeys(medir.GRUPOS, 0)
    modificados = 0
    with np.load(ORIGINALES) as z:
        guardar = {k: z[k] for k in z.files}
        for dibujo in json.loads(str(guardar["meta"]))["dibujos"]:
            if dibujo["origen"] != "mano":
                continue
            clave = dibujo["clave"]
            puntos = guardar[clave]
            trazos = np.split(puntos, np.flatnonzero(np.diff(puntos[:, 3])) + 1)
            filtrados = []
            for tramo in trazos:
                filtrado = grabar(tramo, dibujo["escala"]).astype(tramo.dtype)
                if len(filtrado) < 3:
                    excepciones[dibujo["grupo"]] += 1
                    filtrado = tramo
                assert np.array_equal(filtrado[[0, -1]], tramo[[0, -1]])
                assert np.all(np.diff(filtrado[:, 2]) >= 0)
                modificados += len(filtrado) != len(tramo)
                filtrados.append(filtrado)
            guardar[clave] = np.concatenate(filtrados)
    temporal = RUTA.with_name("dibujos_temporal.npz")
    np.savez_compressed(temporal, **guardar)
    temporal.replace(RUTA)
    print(f"Trazos con menos puntos: {modificados}. Trazos conservados por tener menos de tres: {excepciones}.")


def verificar():
    cuenta = Counter()
    with np.load(ORIGINALES) as original, np.load(RUTA) as copia:
        assert original.files == copia.files and np.array_equal(original["meta"], copia["meta"])
        for dibujo in json.loads(str(original["meta"]))["dibujos"]:
            clave = dibujo["clave"]
            if dibujo["origen"] == "persona":
                assert np.array_equal(original[clave], copia[clave])
                cuenta["dibujos humanos idénticos"] += 1
                continue
            guia = dibujo["guia"]
            assert np.array_equal(original[guia], copia[guia])
            cuenta["guías idénticas"] += 1
            anteriores, posteriores = original[clave], copia[clave]
            assert np.array_equal(np.unique(anteriores[:, 3]), np.unique(posteriores[:, 3]))
            for antes, despues in zip(medir.dividir_dibujo(anteriores), medir.dividir_dibujo(posteriores), strict=True):
                assert len(despues) >= 3 and np.array_equal(antes[[0, -1]], despues[[0, -1]])
                assert np.array_equal(antes[np.searchsorted(antes[:, 2], despues[:, 2])], despues)
                cuenta["trazos conservados con puntos originales y extremos intactos"] += 1
                cuenta["trazos con menos puntos"] += len(despues) < len(antes)
    print(json.dumps(cuenta, ensure_ascii=False, indent=2))


def hoja_gris(celdas, ruta, columnas=6, tam=150, rotulos=None):
    sobres = 3
    lado = tam * sobres
    filas = (len(celdas) + columnas - 1) // columnas
    imagen = Image.new("L", (columnas * lado, filas * lado), 255)
    lapiz = ImageDraw.Draw(imagen)
    letra = medir.tipografia(14 * sobres)
    for i, (_, trazos) in enumerate(celdas):
        x, y = (i % columnas) * lado, (i // columnas) * lado
        lapiz.rectangle((x, y, x + lado - 1, y + lado - 1), outline=217, width=sobres)
        if rotulos is not None:
            lapiz.text((x + 9 * sobres, y + 5 * sobres), rotulos[i], font=letra, fill=90)
        xy = np.concatenate(trazos)[:, :2]
        minimo, maximo = xy.min(axis=0), xy.max(axis=0)
        centro = (minimo + maximo) / 2
        escala = lado * 0.69 / max((maximo - minimo).max(), 1e-6)
        for trazo in trazos:
            puntos = (trazo[:, :2] - centro) * escala + [x + lado * 0.5, y + lado * 0.55]
            lapiz.line([tuple(p) for p in puntos], width=2 * sobres, fill=24, joint="curve")
    imagen.resize((columnas * tam, filas * tam), Image.Resampling.LANCZOS).save(ruta)


def escribir_base(nombre, datos):
    (DESTINO / ("base_" + nombre)).write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf8")


def entrenar_cpu(examen, continuar, minutos):
    import torch

    iniciado = time.monotonic()
    torch.set_num_threads(4)
    torch.manual_seed(examen.SEMILLA)
    huella = hashlib.sha256(examen.RUTA.read_bytes()).hexdigest()
    red = examen.juez.crear_red()
    opt = torch.optim.AdamW(red.parameters(), lr=0.001)
    perdida = torch.nn.BCEWithLogitsLoss()
    meta, dibujos = examen.leer()
    ent, y, _ = examen.muestras(meta, dibujos, "entreno")
    val, yv, _ = examen.muestras(meta, dibujos, "validacion")
    historia, mejor = [], -1.0
    if continuar:
        punto = torch.load(examen.CARPETA / "ultimo.pt", map_location="cpu", weights_only=True)
        assert punto["dibujos_sha256"] == huella
        red.load_state_dict(punto["red"])
        opt.load_state_dict(punto["opt"])
        historia, mejor = punto["historia"], punto["mejor"]
        torch.set_rng_state(punto["azar_cpu"])
    print(f"CPU, {len(y)} trazos de entreno y {len(yv)} de validación, desde época {len(historia) + 1}.", flush=True)
    for epoca in range(len(historia) + 1, examen.EPOCAS + 1):
        if time.monotonic() - iniciado >= 60 * minutos:
            print("Se alcanzó el tiempo. Continuar desde el último punto de control.", flush=True)
            break
        rng = np.random.default_rng(examen.SEMILLA + epoca)
        red.train()
        suma = 0.0
        for idx in np.array_split(rng.permutation(len(ent)), int(np.ceil(len(ent) / 64))):
            x, largo = examen.juez.lote(ent, idx, rng, True)
            loss = perdida(red(x, largo), torch.from_numpy(y[idx]))
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(red.parameters(), 1)
            opt.step()
            suma += loss.item() * len(idx)
        p = examen.juez.predecir(red, val, torch.device("cpu"), tam=64)
        nota = float(examen.balanceada(p, yv))
        historia.append(dict(epoca=epoca, perdida=suma / len(y), exactitud_validacion_balanceada=nota))
        if nota > mejor:
            mejor = nota
            examen.guardar(dict(red=red.state_dict(), epoca=epoca, dibujos_sha256=huella), "juez_t07.pt")
        examen.guardar(dict(red=red.state_dict(), opt=opt.state_dict(), historia=historia, mejor=mejor,
                            dibujos_sha256=huella, azar_cpu=torch.get_rng_state()), "ultimo.pt")
        examen.escribir("entrenamiento.json", historia)
        print(f"Época {epoca}/{examen.EPOCAS}: validación {nota:.4f}, pérdida {suma / len(y):.4f}.", flush=True)


def comparar_cpu(examen):
    """Remuestrea los mismos dibujos en las dos versiones para estimar el cambio."""
    import torch

    torch.set_num_threads(4)
    cpu = torch.device("cpu")
    red = examen.juez.crear_red()
    predicciones = []
    for nombre, ruta in (("base_cpu", ORIGINALES), ("cpu", RUTA)):
        registro = json.loads((DESTINO / nombre / "entrenamiento.json").read_text(encoding="utf8"))
        assert [fila["epoca"] for fila in registro] == list(range(1, examen.EPOCAS + 1))
        examen.RUTA = ruta
        ck = torch.load(DESTINO / nombre / "juez_t07.pt", map_location=cpu, weights_only=True)
        assert hashlib.sha256(ruta.read_bytes()).hexdigest() == ck["dibujos_sha256"]
        meta, dibujos = examen.leer()
        trazos, origen, dibujo = examen.muestras(meta, dibujos, "examen")
        red.load_state_dict(ck["red"])
        aciertos = (examen.juez.predecir(red, trazos, cpu, tam=64) > 0.5) == (origen > 0.5)
        predicciones.append((origen, dibujo, aciertos))
    origen, dibujo, base = predicciones[0]
    origen_filtrado, dibujo_filtrado, filtro = predicciones[1]
    assert np.array_equal(origen, origen_filtrado) and np.array_equal(dibujo, dibujo_filtrado)
    rng = np.random.default_rng(7211)
    cambios = []
    for grupo in (0, 1):
        select = origen == grupo
        muestras = dibujo[select]
        ids, local = np.unique(muestras, return_inverse=True)
        conteos = np.bincount(local)
        delta = filtro[select].astype(int) - base[select]
        aciertos = np.bincount(local, weights=delta)
        indices = rng.integers(0, len(ids), size=(5000, len(ids)))
        cambios.append(aciertos[indices].sum(axis=1) / conteos[indices].sum(axis=1))
    control = 100 * (base[origen == 1].mean() + base[origen == 0].mean()) / 2
    variante = 100 * (filtro[origen == 1].mean() + filtro[origen == 0].mean()) / 2
    for nombre, nota in (("base_cpu", control), ("cpu", variante)):
        medicion = json.loads((DESTINO / nombre / "medicion.json").read_text(encoding="utf8"))
        assert np.isclose(nota, 100 * medicion["exactitud_juez_balanceada"], atol=1e-9, rtol=0)
    salida = {
        "juez_original_pct": float(control),
        "juez_filtrado_pct": float(variante),
        "cambio_en_puntos_porcentuales": float(variante - control),
        "intervalo_95_del_cambio": np.quantile(50 * (cambios[0] + cambios[1]), [.025, .975]).tolist(),
        "dibujos_remuestreados_por_replica": len(np.unique(dibujo)),
        "replicas": 5000,
    }
    datos = json.dumps(salida, ensure_ascii=False, indent=2)
    (DESTINO / "comparacion_cpu.json").write_text(datos + "\n", encoding="utf8")
    print(datos)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("accion", choices=("preparar", "verificar", "entrenar", "entrenar_cpu", "evaluar", "evaluar_cpu",
                                       "evaluar_base", "comparar_cpu"))
    ap.add_argument("--continuar", action="store_true")
    ap.add_argument("--base", action="store_true", help="entrena o evalúa el control sin filtro con la misma receta de CPU")
    ap.add_argument("--minutos", type=float, default=8.0, help="tiempo de entrenamiento CPU entre puntos de control")
    args = ap.parse_args()
    if args.base and args.accion not in ("entrenar_cpu", "evaluar_cpu"):
        ap.error("--base se usa con entrenar_cpu o evaluar_cpu")
    DESTINO.mkdir(exist_ok=True)
    if args.accion == "preparar":
        preparar()
        return
    if args.accion == "verificar":
        verificar()
        return
    if args.accion == "entrenar" and not os.environ.get("TRAZO_FRENO"):
        ap.error("El entrenamiento requiere el vigilante de la GPU.")
    if args.accion != "entrenar":
        os.environ["CUDA_VISIBLE_DEVICES"] = ""
    examen = medir.cargar(medir.NIVEL_2 / "examen.py", "examen_t07")
    if args.accion == "comparar_cpu":
        comparar_cpu(examen)
        return
    if args.accion == "evaluar_base":
        examen.hojas = lambda *args: None
        examen.escribir = escribir_base
        examen.evaluar()
        return
    examen.CARPETA = DESTINO
    examen.RUTA = RUTA
    if args.accion in ("entrenar_cpu", "evaluar_cpu"):
        examen.CARPETA = DESTINO / ("base_cpu" if args.base else "cpu")
        examen.CARPETA.mkdir(exist_ok=True)
        if args.base:
            examen.RUTA = ORIGINALES
            examen.hojas = lambda *args: None
    if args.accion == "entrenar":
        examen.entrenar(args.continuar)
    elif args.accion == "entrenar_cpu":
        entrenar_cpu(examen, args.continuar, args.minutos)
    else:
        import hoja_figuras

        hoja_figuras.hoja = hoja_gris
        if not args.base:
            montar = examen.hojas

            def hojas_solo_contorno_en_circulos(meta, dibujos):
                muestra = [m for m in meta["dibujos"] if m["categoria"] != "circle" or len(dibujos[m["clave"]]) == 1]
                montar({**meta, "dibujos": muestra}, dibujos)

            examen.hojas = hojas_solo_contorno_en_circulos
        examen.evaluar()


if __name__ == "__main__":
    main()
