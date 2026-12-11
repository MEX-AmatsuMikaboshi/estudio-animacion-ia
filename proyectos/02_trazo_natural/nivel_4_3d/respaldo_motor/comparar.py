"""Compara T26 y el rescate en los mismos ángulos, con la misma mano y semillas."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from medir_respaldo import T26, ex, tipo
from trazo_respaldo_motor import DibujanteConRescate


NOMBRES = {"florero": "Florero", "vaso": "Vaso", "foco": "Foco"}
SOLICITUDES = ("antes", "despues")
TITULOS = ("T26", "Con rescate")


def normalizar(dibujo, lado):
    # La misma escala del objeto sirve para ambas variantes.
    tiempo = 0.
    out = []
    for d in dibujo:
        h = d["xy_t"].copy()
        h[:, :2] /= lado
        h[:, 2] += tiempo + d["pausa_ms"]
        tiempo = h[-1, 2]
        out.append(h)
    return out


def referencias(taller):
    cm = taller.cm
    bocetos = cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True)
    firmes = [[p for p, e in zip(b["trazos"], b["etiquetas"], strict=True) if e in cm.GRUPO_CONTORNO]
              for b in bocetos]
    return cm.RefOS([b["trazos"] for b in bocetos]), cm.RefOS(firmes)


def contar(dibujo, plan):
    total, motor = Counter(), Counter()
    for d, t in zip(dibujo, plan, strict=True):
        categoria = tipo(t)
        total[categoria] += 1
        motor[categoria] += not d["por_la_mano"]
    return dict(total=dict(total), motor=dict(motor))


def resumen(filas, nota, nota_firme):
    ret = {k: sum(f[k] * f["peso"] for f in filas) for k in
           ("trazos", "de_un_toque", "por_la_mano", "comparaciones", "desacuerdos")}
    altos = ("forma_media_pct", "forma_p95_pct", "pico_trazo_base_pct", "distancia_max_perimetro_a_tinta_px")
    ret.update({k: max(f[k] for f in filas) for k in altos})
    for grupo in ("total", "motor"):
        cuenta = Counter()
        for f in filas:
            for tipo_trazo, cantidad in f["por_tipo"][grupo].items():
                cuenta[tipo_trazo] += cantidad * f["peso"]
        ret[f"{grupo}_por_tipo"] = dict(cuenta)
    if "cortos_intentados" in filas[0]:
        for k in ("cortos_intentados", "cortos_rescatados", "arcos_intentados", "arcos_rescatados"):
            ret[k] = sum(f[k] * f["peso"] for f in filas)
    ret.update(alturas_distintas=len(filas), vistas=sum(f["peso"] for f in filas),
               motor_pct=100 * ret["de_un_toque"] / ret["trazos"], naturalidad=nota, naturalidad_firme=nota_firme)
    return ret


def probar_objeto(nombre, taller, refs, pintor, variantes):
    guion, piezas, _, perfiles = ex.director.leer_guion(ex.guion(nombre))
    pesos = Counter(float(h) for h in ex.v.ALTURAS for _ in range(8))
    pesos.update(h for _, _, h in ex.v.camino())
    muestras = [([], [], []) for _ in variantes]
    ejemplos, cambios = {}, {}
    for altura in sorted(pesos):
        camara = dict(guion["camara"], altura=altura)
        dibujos = []
        anterior = None
        for dibujante, (filas, todos, tinta) in zip(variantes, muestras, strict=True):
            taller.dib = dibujante
            r = ex.director.dibujar_vista(piezas, perfiles, camara, ex.v.LADO, taller, pintor, guion["semilla"])
            dibujo, plan, lado = r["dibujo"], r["plan"], r["ancho"]
            if anterior is not None:
                assert len(plan) == len(anterior["plan"])
                for t, a, d, b in zip(plan, anterior["plan"], dibujo, anterior["dibujo"], strict=True):
                    np.testing.assert_array_equal(t.guia, a.guia)
                    if "rescate" not in d:
                        assert d["por_la_mano"] == b["por_la_mano"]
                        if not d["repaso"] or "rescate" not in dibujo[t.repaso_de]:
                            np.testing.assert_array_equal(d["xy_t"][:, :2], b["xy_t"][:, :2])
                        # La duración absoluta usa el tamaño dibujado de toda la escena.
                        actual, previo = d["xy_t"][:, 2], b["xy_t"][:, 2]
                        np.testing.assert_allclose(actual / actual[-1], previo / previo[-1])
                    else:
                        assert not b["por_la_mano"] and d["por_la_mano"]
                        assert np.all(np.diff(d["xy_t"][:, 2]) > 0)
                        assert np.isfinite(d["xy_t"]).all()
            anterior = r
            f = ex.medir(r)
            filas.append(dict(altura=altura, peso=pesos[altura], por_tipo=contar(dibujo, plan), **f))
            todos.append(normalizar(dibujo, lado))
            tinta.append(normalizar([d for d in dibujo if d["tipo"] == "contorno"], lado))
            dibujos.append(r)
        # Se conserva una vista de frente y la altura con más línea firme recuperada.
        recuperados = [t for d, t in zip(dibujo, plan, strict=True)
                       if "rescate" in d and d["tipo"] == "contorno"]
        longitud = sum(float(np.linalg.norm(np.diff(t.guia, axis=0), axis=1).sum()) for t in recuperados)
        if altura == 0 or not cambios or longitud > cambios["largo"]:
            imagenes = [ex.director.pintar(r) for r in dibujos]
            if altura == 0:
                ejemplos["frente"] = (altura, imagenes)
            if not cambios or longitud > cambios["largo"]:
                cambios = dict(largo=longitud, altura=altura, imagenes=imagenes, recuperados=recuperados)
    calificar = taller.cm.tn.calificar
    notas = [resumen(filas, calificar(todos, refs[0]), calificar(tinta, refs[1])) for filas, todos, tinta in muestras]
    previos = [json.loads((T26 / nombre / "vistas.json").read_text(encoding="utf-8"))["resumen"],
               json.loads((T26 / nombre / "vuelta.json").read_text(encoding="utf-8"))["resumen"]["vuelta"]]
    for k in ("trazos", "por_la_mano", "comparaciones"):
        assert notas[0][k] == sum(r[k] for r in previos), (nombre, k, notas[0][k], previos)
    for etiqueta, total in zip(SOLICITUDES, notas, strict=True):
        print(nombre, etiqueta, {k: v for k, v in total.items() if k.endswith("pct") or k.endswith("px")},
              "naturales", total["naturalidad"]["total"], total["naturalidad_firme"]["total"], flush=True)
    ejemplos["detalle"] = cambios
    return dict(zip(SOLICITUDES, (dict(resumen=n, alturas=m[0]) for n, m in zip(notas, muestras, strict=True)),
                    strict=True)), ejemplos


def guardar_hojas(ejemplos):
    imagenes, titulos, detalles = [], [], []
    for nombre, ejemplo in ejemplos.items():
        altura, frente = ejemplo["frente"]
        mejor = ejemplo["detalle"]
        for h, par in ((altura, frente), (mejor["altura"], mejor["imagenes"])):
            for titulo, im in zip(TITULOS, par, strict=True):
                imagenes.append(im)
                titulos.append(f"{NOMBRES[nombre]} · {titulo} · {h:.1f}°")
        if not mejor["recuperados"]:
            continue
        t = max(mejor["recuperados"], key=lambda tr: np.ptp(tr.guia, axis=0).max())
        centro = (t.guia.min(0) + t.guia.max(0)) / 2
        largo = int(np.clip(np.ceil(np.ptp(t.guia, axis=0).max()) + 36, 64, 240))
        borde = np.clip(np.floor(centro - largo / 2), 0, ex.v.LADO - largo).astype(int)
        x, y = borde
        caja = (x, y, x + largo, y + largo)
        for etiqueta, im in zip(SOLICITUDES, mejor["imagenes"], strict=True):
            detalles.append((nombre, mejor["altura"], etiqueta, caja, im.crop(caja)))
    ex.v.hoja(AQUI / "antes_y_despues.png", imagenes, titulos, 4, 300)
    if detalles:
        rng = np.random.default_rng(1102)
        orden = rng.permutation(len(detalles))
        filas = [detalles[i] for i in orden]
        letras = [chr(ord("A") + i) for i in range(len(filas))]
        ex.v.hoja(AQUI / "detalle_a_ciegas.png", [im for *_, im in filas], letras, 3, 290)
        ex.v.guardar(AQUI / "clave_detalle.json", {letra: dict(objeto=n, altura=h, variante=var,
                     recorte=[int(v) for v in c]) for letra, (n, h, var, c, _) in zip(letras, filas, strict=True)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("objeto", nargs="?", choices=ex.OBJETOS)
    parser.add_argument("--rescate", choices=("ambos", "cortos", "arcos"), default="ambos")
    args = parser.parse_args()
    import torch
    torch.set_num_threads(4)
    taller, pintor = ex.director.td.Taller("3d"), ex.ContornoConUniones(.52)
    base = taller.dib
    rescate = DibujanteConRescate(base, cortos=args.rescate != "arcos", arcos=args.rescate != "cortos")
    refs = referencias(taller)
    datos, ejemplos = {}, {}
    for nombre in ((args.objeto,) if args.objeto else ex.OBJETOS):
        datos[nombre], ejemplos[nombre] = probar_objeto(nombre, taller, refs, pintor, (base, rescate))
    sufijo = "" if args.objeto is None and args.rescate == "ambos" else f"_{args.objeto or args.rescate}"
    ex.v.guardar(AQUI / f"comparacion{sufijo}.json", datos)
    if not sufijo:
        guardar_hojas(ejemplos)


if __name__ == "__main__":
    main()
