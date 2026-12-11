"""T15 intento 2 · Cómo GRABA la tableta de los diseñadores (solo la REFERENCIA; el control no se mira aquí).
[MEDIDO con este script]. Cuenta, punto a punto: tiempo repetido (dt = 0) y posición repetida (paso = 0),
y los largos de las rachas de tiempo repetido.
Comando (desde la raíz):
  python -I proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/medir_tableta.py
Salida: medir_tableta.json
"""
import json

import numpy as np

import comun as cm


def main():
    ref = [a for b in cm.cargar_opensketch(cm.REFERENCIA) for a in b]
    c = dict(dt0_paso0=0, dt0_paso1=0, dt1_paso0=0, dt1_paso1=0)
    rachas, dts = [], []
    for a in ref:
        if len(a) < 3:
            continue
        d = np.diff(a, axis=0)
        dt0 = d[:, 2] <= 0
        p0 = np.hypot(d[:, 0], d[:, 1]) <= 1e-12
        c["dt0_paso0"] += int((dt0 & p0).sum())
        c["dt0_paso1"] += int((dt0 & ~p0).sum())
        c["dt1_paso0"] += int((~dt0 & p0).sum())
        c["dt1_paso1"] += int((~dt0 & ~p0).sum())
        dts.extend(d[~dt0, 2].tolist())
        k = 0
        for v in dt0:
            if v:
                k += 1
            elif k:
                rachas.append(k)
                k = 0
        if k:
            rachas.append(k)
    tot = sum(c.values())
    frac = {k: round(v / tot, 4) for k, v in c.items()}
    dts = np.asarray(dts)
    vals, cuenta = np.unique(np.round(dts), return_counts=True)
    top = sorted(zip(cuenta.tolist(), vals.tolist()), reverse=True)[:10]
    out = dict(trazos=len(ref), pasos=tot, fracciones=frac,
               dt_positivo_ms_percentiles_10_25_50_75_90=[round(float(x), 3) for x in np.percentile(dts, [10, 25, 50, 75, 90])],
               dt_positivo_mas_comunes=[dict(ms=v, veces=n) for n, v in top],
               rachas_dt0=dict(zip(*[[str(x) for x in np.unique(rachas)[:8]],
                                     [int(x) for x in np.unique(rachas, return_counts=True)[1][:8]]])))
    (cm.CARPETA / "medir_tableta.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
