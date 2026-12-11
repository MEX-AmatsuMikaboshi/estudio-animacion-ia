"""T09 · El puente, paso 4a: ¿en qué ORDEN dibuja la gente una cara y cuánto se PAUSA entre trazos? [MEDIDO]

La investigación (T01, investigacion/14_trazo_natural/curriculo_propuesto.md) no encontró fuente para el orden de
dibujo de una cara ("contorno primero, luego ojos…" queda [SIN VERIFICAR]) y propuso medirlo en `face` de Quick, Draw!.
Eso hace este script. Datos: datos/quickdraw_raw/face.ndjson (Google Creative Lab, The Quick, Draw! Dataset,
https://github.com/googlecreativelab/quickdraw-dataset, CC BY 4.0); solo recognized = true y de 3 trazos o más.

Qué mide (cada dibujo se lleva a tamaño 1 = su lado mayor):
  - tamaño de cada trazo = lado mayor de su caja;
  - ¿el primer trazo es el más grande? (el contorno);
  - correlación de Spearman, dentro de cada dibujo, entre el número de trazo y: su tamaño, su altura (y del centro) y
    su x; se da la mediana entre dibujos (negativa con el tamaño = de grande a chico; positiva con y = de arriba abajo);
  - cercanía: salto medio entre el final de un trazo y el inicio del siguiente, contra el mismo salto con los trazos
    barajados (si es mucho menor, la gente encadena trazos vecinos);
  - pausas (ms) entre el fin de un trazo y el inicio del siguiente, por tamaño del salto (para sortearlas después).
Tope: MAX_DIBUJOS dibujos.
Comando (desde la raíz): python -I proyectos/02_trazo_natural/puente_anime/orden_cara_qd.py
Salida: orden_cara_qd.json (en esta carpeta).
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
DATOS = RAIZ / "proyectos/02_trazo_natural/datos/quickdraw_raw/face.ndjson"
MAX_DIBUJOS = 6000
SEMILLA = 9300
BORDES_SALTO = [0.0, 0.05, 0.15, 0.3, 0.6, 10.0]


def main():
    rng = np.random.default_rng(SEMILLA)
    dibujos = []
    with open(DATOS, encoding="utf-8") as f:
        for linea in f:
            try:
                d = json.loads(linea)
            except json.JSONDecodeError:
                continue          # el último renglón puede venir cortado (se bajaron ~30 MB)
            if not d.get("recognized") or len(d["drawing"]) < 3:
                continue
            dibujos.append(d["drawing"])
            if len(dibujos) >= MAX_DIBUJOS:
                break
    r_tam, r_y, r_x, primero_mayor, pos_mayor, salto_real, salto_baraja = [], [], [], [], [], [], []
    pausas = [[] for _ in range(len(BORDES_SALTO) - 1)]
    pausa_tras_mayor, pausa_otras = [], []
    n_trazos = []
    for dib in dibujos:
        T = [np.asarray(s, float).T for s in dib if len(s[0]) >= 1]     # (n, 3): x, y, t
        if len(T) < 3:
            continue
        todo = np.concatenate([a[:, :2] for a in T])
        lo, hi = todo.min(0), todo.max(0)
        esc = max(float(max(hi - lo)), 1.0)
        tam = np.array([float(max(a[:, :2].max(0) - a[:, :2].min(0))) / esc for a in T])
        cy = np.array([float((a[:, 1].min() + a[:, 1].max()) / 2 - lo[1]) / esc for a in T])
        cx = np.array([float((a[:, 0].min() + a[:, 0].max()) / 2 - lo[0]) / esc for a in T])
        idx = np.arange(len(T))
        n_trazos.append(len(T))
        if np.ptp(tam) > 0:
            r_tam.append(spearmanr(idx, tam)[0])
        if np.ptp(cy) > 0:
            r_y.append(spearmanr(idx, cy)[0])
        if np.ptp(cx) > 0:
            r_x.append(spearmanr(idx, cx)[0])
        k_mayor = int(np.argmax(tam))
        primero_mayor.append(k_mayor == 0)
        pos_mayor.append(k_mayor / (len(T) - 1))
        ini = np.array([a[0, :2] for a in T]) / esc
        fin = np.array([a[-1, :2] for a in T]) / esc
        saltos = np.hypot(*(ini[1:] - fin[:-1]).T)
        salto_real.append(float(saltos.mean()))
        p = rng.permutation(len(T))
        salto_baraja.append(float(np.hypot(*(ini[p][1:] - fin[p][:-1]).T).mean()))
        for k in range(len(T) - 1):
            pa = float(T[k + 1][0, 2] - T[k][-1, 2])
            if not (0 <= pa <= 20000):
                continue
            b = int(np.searchsorted(BORDES_SALTO, saltos[k], side="right") - 1)
            b = min(max(b, 0), len(pausas) - 1)
            pausas[b].append(pa)
            (pausa_tras_mayor if k == k_mayor else pausa_otras).append(pa)

    def cuant(v):
        v = np.asarray(v, float)
        return dict(n=int(len(v)), p10=round(float(np.percentile(v, 10)), 1), p25=round(float(np.percentile(v, 25)), 1),
                    mediana=round(float(np.median(v)), 1), p75=round(float(np.percentile(v, 75)), 1),
                    p90=round(float(np.percentile(v, 90)), 1))

    res = dict(
        fuente="Google Creative Lab, The Quick, Draw! Dataset (face, raw, recognized), CC BY 4.0",
        dibujos=len(n_trazos), trazos_por_dibujo=cuant(n_trazos),
        spearman_orden_contra_tamano=dict(mediana=round(float(np.nanmedian(r_tam)), 3),
                                          media=round(float(np.nanmean(r_tam)), 3)),
        spearman_orden_contra_y=dict(mediana=round(float(np.nanmedian(r_y)), 3), media=round(float(np.nanmean(r_y)), 3)),
        spearman_orden_contra_x=dict(mediana=round(float(np.nanmedian(r_x)), 3), media=round(float(np.nanmean(r_x)), 3)),
        primer_trazo_es_el_mayor=round(float(np.mean(primero_mayor)), 3),
        posicion_del_mayor_0_a_1=cuant(pos_mayor),
        salto_medio=dict(real=round(float(np.mean(salto_real)), 3), barajado=round(float(np.mean(salto_baraja)), 3)),
        pausa_ms_por_salto={f"{BORDES_SALTO[i]:g}-{BORDES_SALTO[i + 1]:g}": cuant(v) for i, v in enumerate(pausas)
                            if len(v) >= 20},
        pausa_ms_tras_el_mayor=cuant(pausa_tras_mayor), pausa_ms_otras=cuant(pausa_otras),
        nota=("Spearman por dibujo entre el número de trazo (0, 1, 2…) y el tamaño / y / x; se da la mediana entre "
              "dibujos. y crece hacia abajo. Salto = distancia del final de un trazo al inicio del siguiente, en "
              "unidades del dibujo. Pausas guardadas por salto para sortearlas en cara.py."),
    )
    # guardar las pausas crudas por salto (para sortear), con tope
    res["_pausas_crudas"] = {f"{BORDES_SALTO[i]:g}-{BORDES_SALTO[i + 1]:g}": [round(x) for x in v[:4000]]
                             for i, v in enumerate(pausas) if len(v) >= 20}
    (CARPETA / "orden_cara_qd.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if not k.startswith("_")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
    sys.stdout.flush()
