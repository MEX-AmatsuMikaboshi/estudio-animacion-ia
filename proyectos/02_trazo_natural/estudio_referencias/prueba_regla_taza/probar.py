"""Prueba E-01: la misma taza nuestra con cada regla encendida y apagada por separado.

Reglas: `banda_pareja` (banda del labio observada en Ghibli, G0339A/B) y `union_asa` (orillas donde el asa
sale de la pared, decisión nuestra). No cambia el modelo ni las cámaras; las vistas no se retocan a mano.
Desde la raíz del estudio:
    python -I -B -X utf8 proyectos/02_trazo_natural/estudio_referencias/prueba_regla_taza/probar.py
Escribe solo en esta carpeta. Solo procesador.
"""
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw

AQUI = Path(__file__).resolve().parent
CATALOGO = AQUI.parents[1] / "catalogo_objetos"
sys.path.insert(0, str(CATALOGO))
from generar import Vistas, td  # noqa: E402
import torch  # noqa: E402

VERSIONES = (("sin reglas", 0, 0), ("solo banda del labio", 1, 0), ("solo unión del asa", 0, 1), ("las dos", 1, 1),
             ("las dos, banda medida en la vista", 2, 1))
# banda_pareja = 2: misma regla (banda de enfrente = 0.65 de la de los lados), pero el aplastado se busca con
# la proyección de cada vista, en vez de la fórmula calibrada con las tazas de Arrietty. Solo vive en esta prueba;
# el catálogo no cambia. [CÁLCULO]
ALTURAS = (0, 20, 45)
GIRO_LADO = 345.0
ASA_DESVIO = 35.0  # grados entre el asa y la cámara en la vista "asa hacia la cámara"
TINTA = 140


def aplastado_medido(self, ojo):
    """Devuelve el aplastado ya calculado con la proyección de la vista (ver `aplastado_por_vista`)."""
    return self.f_vista


def aplastado_por_vista(objeto, p, giro, altura):
    """Aplastado con el que, ya proyectada, la banda de enfrente mide 0.65 de la de un lado. [CÁLCULO]"""
    from referencias_estudiadas import BANDA_FRENTE_ENTRE_LADO, APLASTAR_MINIMO
    vista = vista_de(objeto, giro, altura)
    cuerpo, e = objeto.piezas[0], objeto.escala
    ojo = vista.ojo*e
    eje = np.arctan2(ojo[2], ojo[0])
    u = np.array([np.cos(eje), 0, np.sin(eje)])
    w = np.array([-np.sin(eje), 0, np.cos(eje)])
    r_in, r_out, y = cuerpo.orillas["labio_adentro"][0], cuerpo.boca, cuerpo.alto
    centro = np.array([0, y, 0])

    def px(punto):
        return vista.proyectar(punto[None]/e)[0]

    lado = np.linalg.norm(px(centro+r_out*w)-px(centro+r_in*w))
    meta = BANDA_FRENTE_ENTRE_LADO*lado

    def frente(f):
        return np.linalg.norm(px(centro+r_out*u)-px(centro+f*r_in*u))
    if frente(1.0) >= meta:
        return 1.0
    bajo, alto_f = APLASTAR_MINIMO, 1.0
    for _ in range(40):
        f = (bajo+alto_f)/2
        if frente(f) < meta:
            alto_f = f
        else:
            bajo = f
    return float((bajo+alto_f)/2)


def calibrar_en_dibujo(vs, p, giro, altura, pasos=12, tolerancia=.03):
    """Busca el aplastado midiendo el dibujo terminado: banda de enfrente / banda más angosta de los lados = 0.65.

    Empieza con el cálculo por proyección y luego ajusta por bisección sobre lo que mide el dibujo, que es
    como se midió la regla en G0339A/B (px en el dibujo). Cada intento es un dibujo completo, sin retoque."""
    from referencias_estudiadas import BANDA_FRENTE_ENTRE_LADO, APLASTAR_MINIMO
    cuerpo = vs.objeto.piezas[0]
    cuerpo.f_vista = aplastado_por_vista(vs.objeto, p, giro, altura)
    bajo, alto_f, mejor = APLASTAR_MINIMO, 1.0, None
    for _ in range(pasos):
        imagen, datos, _, _, captura = vs.objeto.dibujar(giro, altura, vs.taller, vs.pincel)
        b = medir_banda(imagen, vs.objeto, p, giro, altura)
        razon = b.get("frente_entre_lado") if b else None
        if razon is None:
            return imagen, datos, captura
        error = razon-BANDA_FRENTE_ENTRE_LADO
        if mejor is None or abs(error) < abs(mejor[0]):
            mejor = error, cuerpo.f_vista, (imagen, datos, captura)
        if abs(error) <= tolerancia or cuerpo.f_vista >= 1 and error < 0:
            break
        if error > 0:  # banda de enfrente demasiado ancha: aplastar menos
            bajo = cuerpo.f_vista
        else:
            alto_f = cuerpo.f_vista
        cuerpo.f_vista = (bajo+alto_f)/2
    cuerpo.f_vista = mejor[1]
    cuerpo.ultimo_aplastado = mejor[1]
    return mejor[2]


def vista_de(objeto, giro, altura):
    from vistas_recamara import cocina
    return cocina.v.Vista(objeto.vertices, giro, altura)


def giro_asa(objeto):
    """Giro con el que el ojo queda a ASA_DESVIO grados del asa (+X), mirando sus dos uniones."""
    mejor = None
    for g in np.arange(0, 360, .5):
        o = vista_de(objeto, g, 20).ojo
        az = np.degrees(np.arctan2(o[2], o[0]))
        d = abs((az-ASA_DESVIO+180) % 360-180)
        if mejor is None or d < mejor[0]:
            mejor = d, float(g)
    return mejor[1]


def corridas(valores):
    """Centros de los tramos con tinta a lo largo de una línea de muestras."""
    centros, dentro = [], None
    for i, t in enumerate(valores):
        if t and dentro is None:
            dentro = i
        if not t and dentro is not None:
            centros.append((dentro+i-1)/2)
            dentro = None
    if dentro is not None:
        centros.append((dentro+len(valores)-1)/2)
    return centros


def muestrear(tinta, a, b, n):
    puntos = a[None]+np.linspace(0, 1, n)[:, None]*(b-a)[None]
    x = np.clip(np.round(puntos[:, 0]).astype(int), 0, tinta.shape[1]-1)
    y = np.clip(np.round(puntos[:, 1]).astype(int), 0, tinta.shape[0]-1)
    return tinta[y, x], np.linalg.norm(b-a)/(n-1)


def medir_banda(imagen, objeto, p, giro, altura):
    """Ancho de la banda del labio (entre las dos orillas de la boca), en px, al frente y a cada lado."""
    if altura <= 0:
        return None
    vista = vista_de(objeto, giro, altura)
    e = objeto.escala
    ojo = vista.ojo*e
    eje = np.arctan2(ojo[2], ojo[0])
    R, H = p["radio_boca"], p["alto"]

    def px(x, z):
        return vista.proyectar(np.array([[x, H, z]])/e)[0]

    centro = px(0, 0)
    tinta = np.asarray(imagen.convert("L")) < TINTA
    salida = {}
    frente = px(R*np.cos(eje), R*np.sin(eje))
    paso_frente = (frente-centro)/np.linalg.norm(frente-centro)
    linea, dpx = muestrear(tinta, centro+.35*(frente-centro), frente+6*paso_frente, 400)
    c = corridas(linea)
    salida["frente_px"] = round((c[-1]-c[-2])*dpx, 2) if len(c) >= 2 else None
    for nombre, signo in (("lado_izq_px", 1), ("lado_der_px", -1)):
        lado = px(R*np.cos(eje+signo*np.pi/2), R*np.sin(eje+signo*np.pi/2))
        paso = (lado-centro)/np.linalg.norm(lado-centro)
        linea, dpx = muestrear(tinta, lado+6*paso, centro+.6*(lado-centro), 400)
        c = corridas(linea)
        salida[nombre] = round((c[1]-c[0])*dpx, 2) if len(c) >= 2 else None
    lados = [v for k, v in salida.items() if k.startswith("lado") and v]
    if salida["frente_px"] and lados:
        salida["frente_entre_lado"] = round(salida["frente_px"]/min(lados), 3)
    return salida


def densos(xy, paso=1.):
    xy = np.asarray(xy)[:, :2]
    salida = [xy[0]]
    for a, b in zip(xy[:-1], xy[1:]):
        n = max(1, int(np.ceil(np.linalg.norm(b-a)/paso)))
        salida.extend(a+(b-a)*k/n for k in range(1, n+1))
    return np.array(salida)


def puntas_abiertas(trazos, objeto, p, giro, altura, radio=22, toque=3.):
    """Puntas de línea del asa cerca de sus uniones que no tocan ninguna otra línea (quedan en el aire)."""
    from referencias_estudiadas import bezier, controles_asa
    vista = vista_de(objeto, giro, altura)
    eje, _ = bezier(controles_asa(p), np.array([0., 1.]))
    uniones = vista.proyectar(np.column_stack([eje[:, 0], eje[:, 1], np.zeros(2)])/objeto.escala)
    lineas = [densos(t["xy_t"]) for t in trazos if len(t["xy_t"]) >= 2]
    abiertas = 0
    for i, (t, d) in enumerate(zip([t for t in trazos if len(t["xy_t"]) >= 2], lineas)):
        if not t["pieza"].endswith("_asa"):
            continue
        for punta in (d[0], d[-1]):
            if np.linalg.norm(uniones-punta, axis=1).min() > radio:
                continue
            otras = np.vstack([l for j, l in enumerate(lineas) if j != i])
            if np.linalg.norm(otras-punta, axis=1).min() > toque:
                abiertas += 1
    return abiertas


def main():
    torch.set_num_threads(4)
    base = json.loads((AQUI / "taza_nuestra.json").read_text(encoding="utf-8"))
    vistas_dibujo = Vistas(base)
    giro_frente = giro_asa(vistas_dibujo.objeto)
    columnas = [("de lado", GIRO_LADO, a) for a in ALTURAS] + [("asa a la cámara", giro_frente, a) for a in ALTURAS]
    (AQUI / "vistas").mkdir(exist_ok=True)
    resultados, imagenes = [], {}
    for nombre, banda, union in VERSIONES:
        guion = json.loads(json.dumps(base))
        guion["parametros"].update(banda_pareja=banda, union_asa=union)
        guion["parametros"]["banda_pareja"] = min(banda, 1)
        vs = Vistas(guion)
        p = guion["parametros"]
        if banda == 2:
            import types
            cuerpo = vs.objeto.piezas[0]
            cuerpo.aplastado = types.MethodType(aplastado_medido, cuerpo)
        for tipo, giro, altura in columnas:
            if banda == 2:
                imagen, datos, captura = calibrar_en_dibujo(vs, p, giro, altura)
            else:
                imagen, datos, _, _, captura = vs.objeto.dibujar(giro, altura, vs.taller, vs.pincel)
            r_aplastado = getattr(vs.objeto.piezas[0], "ultimo_aplastado", None)
            archivo = f"vistas/b{banda}_u{union}_{'lado' if tipo == 'de lado' else 'asa'}_{altura:02d}.png"
            imagen.convert("L").save(AQUI / archivo)
            imagenes[(nombre, tipo, altura)] = imagen.convert("L")
            resultados.append(dict(version=nombre, banda_pareja=banda, union_asa=union, vista=tipo,
                                   giro=round(giro, 1), altura=altura, archivo=archivo,
                                   banda=medir_banda(imagen, vs.objeto, p, giro, altura),
                                   puntas_abiertas_asa=puntas_abiertas(captura["trazos"], vs.objeto, p, giro, altura),
                                   aplastado=r_aplastado if banda and altura > 0 else None,
                                   forma_media_pct=datos.get("forma_media_pct"), desacuerdos=datos.get("desacuerdos")))
            print(nombre, tipo, altura, "listo", flush=True)
    # ¿Encender una regla mueve las demás líneas? Píxeles distintos contra "sin reglas".
    for r in resultados:
        a = imagenes[("sin reglas", r["vista"], r["altura"])]
        b = imagenes[(r["version"], r["vista"], r["altura"])]
        dif = np.asarray(ImageChops.difference(a, b)) > 40
        r["px_distintos_vs_sin_reglas"] = int(dif.sum())
        caja = ImageChops.difference(a, b).point(lambda x: 255 if x > 40 else 0).getbbox()
        r["zona_distinta_px"] = list(caja) if caja else None
    (AQUI / "medidas.json").write_text(json.dumps(dict(guion=base, giro_asa=giro_frente, vistas=resultados),
                                                  ensure_ascii=False, indent=1), encoding="utf-8")
    lamina(imagenes, columnas, resultados)


def lamina(imagenes, columnas, resultados):
    lado = 250
    margen_izq, arriba = 210, 150
    ancho = margen_izq+len(columnas)*(lado+12)+20
    alto = arriba+len(VERSIONES)*(lado+58)+60
    hoja = Image.new("L", (ancho, alto), 255)
    papel = ImageDraw.Draw(hoja)
    papel.text((24, 20), "Prueba E-01 · la misma taza nuestra, cada regla encendida y apagada", font=td._fuente(30), fill=20)
    papel.text((24, 62), "Filas: versiones. Columnas: altura de la cámara (0°, 20°, 45°), de lado y con el asa hacia la cámara. "
               "Debajo: banda frente/lado (px) y puntas del asa en el aire.", font=td._fuente(16), fill=70)
    por = {(r["version"], r["vista"], r["altura"]): r for r in resultados}
    for c, (tipo, _, altura) in enumerate(columnas):
        x = margen_izq+c*(lado+12)
        papel.text((x+6, arriba-34), f"{tipo} · {altura}°", font=td._fuente(18), fill=30)
    for f, (nombre, _, _) in enumerate(VERSIONES):
        y = arriba+f*(lado+58)
        papel.text((24, y+lado//2-12), nombre, font=td._fuente(20), fill=20)
        for c, (tipo, _, altura) in enumerate(columnas):
            x = margen_izq+c*(lado+12)
            img = imagenes[(nombre, tipo, altura)]
            hoja.paste(img.resize((lado, lado), Image.LANCZOS), (x, y))
            papel.rectangle((x, y, x+lado-1, y+lado-1), outline=200)
            r = por[(nombre, tipo, altura)]
            b = r["banda"]
            texto = "banda: no se ve la boca" if not b else (
                f"banda {b['frente_px']}/{min(v for k, v in b.items() if k.startswith('lado') and v)} px"
                if b.get("frente_entre_lado") else "banda: sin medir")
            papel.text((x+4, y+lado+4), texto, font=td._fuente(15), fill=60)
            papel.text((x+4, y+lado+24), f"puntas en el aire: {r['puntas_abiertas_asa']}", font=td._fuente(15), fill=60)
    hoja.save(AQUI / "lamina_prueba_regla.png")
    print("lámina lista:", hoja.size)


if __name__ == "__main__":
    main()
