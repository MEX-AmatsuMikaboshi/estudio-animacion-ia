"""Comprueba T28 con geometría de contactos, triángulos proyectados y los MP4 decodificados."""
import importlib.util
import json
import subprocess
from pathlib import Path

import numpy as np

NIVEL4 = Path(__file__).resolve().parents[2] / "nivel_4_3d"
spec = importlib.util.spec_from_file_location("referencia_t21", NIVEL4 / "lo_que_no_se_ve" / "examen.py")
t21 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t21)
ESQUINAS = t21.CORNERS / 2


class Referencia(t21.Referencia):
    """La cara de la carita compite por profundidad con las otras caras y el piso."""

    def __init__(self, vista, giro):
        super().__init__(vista, 0, "derecha")
        f = vista.figs[0]
        q = vista.cam.a_camara(ESQUINAS @ f.R.T + f.c)
        pixeles = vista.desp + vista.esc * q[:, :2] / q[:, 2:] * [1, -1]
        self.oclusores = [(pixeles[ids], q[ids, 2]) for cara, ids in t21.CARAS.items() if cara != "derecha"]
        self.normal_piso = giro[:, 1]
        self.desnivel_ojo = vista.cam.posicion @ self.normal_piso + .63

    def predecir(self, xy):
        visible, borde = super().predecir(xy)
        idx = np.flatnonzero(visible)
        if len(idx):
            uv = (xy[idx] - self.vista.desp) / self.vista.esc
            rayos = np.column_stack((uv[:, 0], -uv[:, 1], np.ones(len(idx))))
            vertical = rayos @ self.normal_piso
            piso = np.divide(-self.desnivel_ojo, vertical, out=np.full(len(idx), np.inf), where=vertical < -1e-12)
            cara = t21.depth_cara(xy[idx], self.cara, self.depth_cara)
            visible[idx] &= piso >= cara - 1e-9
        return visible, borde


def apoyo(n, figura):
    puntos = ESQUINAS @ figura.R.T + figura.c
    suelo = puntos[np.abs(puntos[:, 1]) <= 1e-9]
    vuelco, resto = divmod(n, 18)
    xs = [vuelco - 1.5] if resto else [vuelco - 2.5, vuelco - 1.5]
    esperado = np.array([[x, 0., z] for x in xs for z in (-.5, .5)])
    distancia = np.linalg.norm(esperado[:, None] - puntos, axis=2).min(axis=1).max()
    return dict(vertices_en_piso=len(suelo), vertices_previstos=len(esperado),
                altura_min_lados=float(puntos[:, 1].min()), error_apoyo_lados=float(distancia))


def examinar_cuadro(n, angulo, azimut, figura, vista, giro, marca, mascara, silueta, grupos, dibujo):
    ref = Referencia(vista, giro)
    muestras = [t21.td.muestras_calcomania(marca.proyectar(t["curva"]), vista.lado_px) for t in marca.trazos]
    xy = np.concatenate(muestras)
    _, visible = marca.clasificar(xy)
    esperado, _ = ref.predecir(xy)
    y, x = np.nonzero(np.asarray(mascara))
    tinta, borde = ref.predecir(np.column_stack((x + .5, y + .5)))
    trazos = [t["xy_t"][:, :2] for t in dibujo]
    segmentos = [l.P for _, lineas in grupos for l in lineas if l.tipo == "contorno"]
    puntos = np.concatenate(trazos)
    error = t21.distancia_al_borde(puntos, np.array([a for a, _ in segmentos]), np.array([b for _, b in segmentos]))
    ancho = float(np.ptp(silueta, axis=0).max())
    angulo_real = np.degrees(np.arctan2(-figura.R[1, 0], figura.R[0, 0])) % 360
    error_angulo = (angulo_real - angulo + 180.) % 360. - 180.
    return dict(cuadro=n, giro_deg=angulo, azimut_deg=azimut, centro=figura.c.tolist(),
                error_angulo_deg=float(abs(error_angulo)), **apoyo(n, figura),
                orientacion=marca.orientacion, orientacion_ref=ref.orientacion,
                muestras=len(xy), muestras_visibles=int(esperado.sum()), desacuerdos=int((visible != esperado).sum()),
                paso_max_px=float(max(np.linalg.norm(np.diff(s, axis=0), axis=1).max() for s in muestras)),
                pixeles_marca=len(x), pixeles_marca_fuera=int((~tinta & (borde > 1.)).sum()),
                error_medio_forma_pct=float(100 * error.mean() / ancho),
                puntos_trazo=len(puntos), trazos=len(dibujo), trazos_de_la_mano=sum(d["por_la_mano"] for d in dibujo))


def regreso(primera, ultima, preparadas, vista_de):
    desplaza = np.array([4., 0., 0.])
    visto, giro = vista_de(primera, 38.)
    primeras, ultimas = [], []
    for m in preparadas:
        a = t21.td.cara_caja(primera, m["cara"])
        b = t21.td.cara_caja(ultima, m["cara"])
        for t in m["trazos"]:
            primeras.append(a.puntos(t["curva"]))
            ultimas.append(b.puntos(t["curva"]) - desplaza)
    a, b = np.concatenate(primeras), np.concatenate(ultimas)
    pa, pb = (visto.cam.proyectar((p - [0., .63, 0.]) @ giro.T) * visto.esc for p in (a, b))
    return dict(puntos=len(a), avance_lados=float(ultima.c[0] - primera.c[0]),
                error_orientacion=float(np.abs(ultima.R - primera.R).max()),
                error_max_lados=float(np.linalg.norm(a - b, axis=1).max()),
                error_max_px=float(np.linalg.norm(pa - pb, axis=1).max()))


def verificar_video(ruta, hashes_fuente):
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
           "stream=width,height,r_frame_rate,avg_frame_rate,nb_read_frames,duration", "-of", "json", str(ruta)]
    datos = json.loads(subprocess.check_output(cmd))["streams"][0]
    salida = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(ruta), "-f", "framemd5", "-"], text=True)
    cuadros = [l.split(",") for l in salida.splitlines() if l and not l.startswith("#")]
    hashes = [c[-1].strip() for c in cuadros]
    pares = sum(a == b for a, b in zip(hashes[::2], hashes[1::2]))
    tiempos = [int(c[2]) for c in cuadros] == list(range(74)) and all(int(c[3]) == 1 for c in cuadros)
    pasa = (datos["r_frame_rate"] == datos["avg_frame_rate"] == "24/1" and int(datos["nb_read_frames"]) == 74
            and tiempos and pares == len(set(hashes_fuente)) == len(set(hashes)) == 37)
    return dict(**datos, pares_identicos=pares, tiempos_consecutivos=tiempos, pasa=pasa,
                sha256_dibujos=hashes_fuente, md5_cuadros=hashes)


def resumir(filas, video, retorno):
    n = np.array([f["cuadro"] for f in filas])
    giros = np.array([f["giro_deg"] for f in filas])
    asientos = np.flatnonzero(n % 18 == 0)
    avances = np.diff([filas[i]["centro"][0] for i in asientos])
    pasos = np.diff(giros).reshape(4, 9)
    ritmo = bool((np.diff(pasos[:, :5]) > 0).all() and (np.diff(pasos[:, 4:]) < 0).all())
    visible = np.array([bool(f["muestras_visibles"]) for f in filas])
    cruces = np.flatnonzero(np.diff(np.r_[False, visible, False]))
    intervalos = [[int(n[a]), int(n[b - 1] + 1)] for a, b in zip(cruces[::2], cruces[1::2], strict=True)]
    abajo_oculta = bool(not visible[n == 18].any())
    desacuerdos_orientacion = sum(f["orientacion"] != f["orientacion_ref"] for f in filas)
    desacuerdos_presencia = sum(bool(f["muestras_visibles"]) != bool(f["pixeles_marca"]) for f in filas)
    desacuerdos = sum(f["desacuerdos"] for f in filas)
    tinta_fuera = sum(f["pixeles_marca_fuera"] for f in filas)
    paso_max = max(f["paso_max_px"] for f in filas)
    apoyo_max = max(f["error_apoyo_lados"] for f in filas)
    suelo_min = min(f["altura_min_lados"] for f in filas)
    angulo_max = max(f["error_angulo_deg"] for f in filas)
    apoyo_pasa = (apoyo_max <= 1e-9 and suelo_min >= -1e-9 and angulo_max <= 1e-9 and ritmo
                  and np.abs(avances - 1.).max() <= 1e-9
                  and all(f["vertices_en_piso"] == f["vertices_previstos"] for f in filas))
    visibilidad_pasa = (len(intervalos) >= 2 and abajo_oculta and visible[0] and visible[-1] and paso_max <= 1 + 1e-9
                        and not (desacuerdos or tinta_fuera or desacuerdos_presencia or desacuerdos_orientacion))
    regreso_pasa = (retorno["error_max_lados"] <= 1e-9 and retorno["error_max_px"] <= 1e-6
                    and retorno["error_orientacion"] <= 1e-9)
    return dict(dibujos=len(filas), asientos=n[asientos].tolist(), avances_lados=avances.tolist(),
                error_apoyo_max_lados=apoyo_max, altura_min_lados=suelo_min, error_angulo_max_deg=angulo_max,
                pasos_primer_vuelco_deg=pasos[0].tolist(), apoyo_pasa=bool(apoyo_pasa),
                visible_en=intervalos, abajo_oculta=abajo_oculta, muestras=sum(f["muestras"] for f in filas),
                desacuerdos=desacuerdos, discrepancias_orientacion=desacuerdos_orientacion,
                discrepancias_presencia=desacuerdos_presencia, pixeles_fuera=tinta_fuera,
                paso_max_muestras_px=paso_max, visibilidad_pasa=bool(visibilidad_pasa), regreso_pasa=regreso_pasa,
                forma_media_max_pct=max(f["error_medio_forma_pct"] for f in filas),
                trazos=sum(f["trazos"] for f in filas), trazos_de_la_mano=sum(f["trazos_de_la_mano"] for f in filas),
                pasa=bool(apoyo_pasa and visibilidad_pasa and regreso_pasa and video["pasa"]))
