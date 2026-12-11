"""Compara y exporta el pintado de libro, silla y carrito con las cámaras de T23 y T25."""
import argparse
from contextlib import ExitStack
import hashlib
import os
from pathlib import Path
import sys
from unittest.mock import patch

os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np
from PIL import Image, ImageChops, ImageDraw
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parent
OBJETOS = BASE / "objetos_reales"
sys.path[:0] = [str(BASE / "contorno_limpio"), str(OBJETOS), str(AQUI.parents[3] / "herramientas")]
from comparar import cargar, normalizar
import t25
from trazo_uniones import ContornoConUniones, ContornoLimpio, Uniones, pintar

td, v, torch = t25.td, t25.v, t25.torch
NOMBRES = ("libro", "silla", "carrito")
VARIANTES = ("vigente", "afinada")


class Escena:
    def __init__(self, nombre, taller):
        self.nombre, self.taller = nombre, taller
        self.libro = nombre == "libro"
        self.objeto = cargar("libro").Libro(taller) if self.libro else t25.Objeto(nombre)
        self.semilla = self.objeto.semilla
        self.giro = v.GIRO_INICIAL if self.libro else self.objeto.giro

    def vista(self, perfil, giro, altura, entrada=False, capturar=False):
        captura = {}

        def planear(taller, grupos, semilla, prob):
            plan, lado = perfil.planear_escena(taller, grupos, semilla)
            captura["grupos"] = grupos
            return plan, lado

        def plan_t25(taller, grupos, semilla):
            captura["grupos"] = grupos
            return plan_original(taller, grupos, semilla)

        def ajustar(dibujo, plan, lado):
            ajustar_original(dibujo, plan, lado)
            if capturar:
                captura.update(dibujo=dibujo, lado=lado)

        def dibujar_libro(plan, lado, semilla):
            dibujo, cuenta = dibujar_original(plan, lado, semilla)
            ajustar(dibujo, plan, lado)
            return dibujo, cuenta

        plan_original, ajustar_original = perfil.planear_escena, perfil.ajustar_dibujo
        dibujar_original = self.taller.dibujar
        with ExitStack() as opciones:
            if isinstance(perfil, ContornoConUniones):
                opciones.enter_context(patch.object(td.e3, "pintar", pintar))
            if self.libro:
                opciones.enter_context(patch.object(v, "planear", planear))
                opciones.enter_context(patch.object(self.taller, "dibujar", dibujar_libro))
                salida = self.objeto.imagen(giro % 360, altura, entrada)
            else:
                if capturar:
                    opciones.enter_context(patch.object(perfil, "planear_escena", plan_t25))
                    opciones.enter_context(patch.object(perfil, "ajustar_dibujo", ajustar))
                salida = self.objeto.dibujar(giro, altura, self.taller, perfil, entrada)
        imagen, datos, intro, regreso = salida
        errores = datos["desacuerdos"]
        assert (sum(errores.values()) if isinstance(errores, dict) else errores) == 0
        assert datos["forma_media_pct"] <= 2
        return imagen, datos, intro, regreso, captura

    def camino(self):
        return v.camino() if self.libro else self.objeto.camino()


def zonas(geometria):
    mascaras = {}
    for tipo, puntos in geometria.centros.items():
        origen = np.zeros((v.LADO, v.LADO), bool)
        if puntos:
            xy = np.rint(puntos).astype(int)
            validos = np.all((xy >= 0) & (xy < v.LADO), axis=1)
            x, y = xy[validos].T
            origen[y, x] = True
        radio = 5 if tipo == "esquinas" else 3
        mascaras[tipo] = distance_transform_edt(~origen) <= radio if origen.any() else origen
    mascaras["union"] = mascaras["esquinas"] | mascaras["paralelas"]
    return mascaras


class Cortes:
    """Usa el criterio de dos bandas de T23 y conserva el resultado junto a las uniones."""
    def __init__(self, geometria, regiones):
        lineas = geometria.lineas
        centros = np.concatenate([l.xy for l in lineas])
        tangentes = np.concatenate([l.tangente for l in lineas])
        ids = np.repeat(np.arange(len(lineas)), [len(l.xy) for l in lineas])
        self.offsets = np.arange(-6, 6.01, .25)
        normal = tangentes[:, [1, 0]] * [-1, 1]
        self.cortes = centros[:, None, :] + self.offsets[None, :, None] * normal[:, None, :]
        self.aislados = np.ones(len(centros), bool)
        for i in range(len(lineas)):
            propias = ids == i
            otras = centros[~propias]
            if len(otras):
                x = self.cortes[propias][:, 4:-4]
                d, _ = cKDTree(otras).query(x.reshape(-1, 2))
                self.aislados[propias] = ~np.any(d.reshape(x.shape[:2]) < 1.25, axis=1)
        x, y = np.clip(np.rint(centros).astype(int), 0, v.LADO - 1).T
        self.regiones = {k: m[y, x] for k, m in regiones.items()}

    def medir(self, canal):
        xy = self.cortes
        bandas = map_coordinates(canal.astype(float), [xy[..., 1], xy[..., 0]], order=1, cval=255) < 140
        empieza = bandas[:, :-1] & bandas[:, 1:]
        hueco = ~bandas[:, :-2] & ~bandas[:, 1:-1] & ~bandas[:, 2:]
        anterior = np.maximum.accumulate(empieza, axis=1)
        posterior = np.maximum.accumulate(empieza[:, ::-1], axis=1)[:, ::-1]
        dobles = np.any(hueco[:, 2:-2] & anterior[:, :-5] & posterior[:, 5:], axis=1)
        falta = ~np.any(bandas[:, np.abs(self.offsets) <= 3], axis=1)
        return dict(cortes=len(bandas), aislados=int(self.aislados.sum()),
                    dobles_aislados=int((dobles & self.aislados).sum()),
                    cerca_por_region={k: int(m.sum()) for k, m in self.regiones.items()},
                    dobles_por_region={k: int((dobles & m).sum()) for k, m in self.regiones.items()},
                    dobles_previstos_en_union=int((dobles & self.regiones["union"] & ~self.aislados).sum()),
                    sin_tinta=int(falta.sum()), sin_tinta_en_union=int((falta & self.regiones["union"]).sum()))


def medir(imagen, regiones, cortes):
    canal = np.asarray(imagen)[:, :, 0]
    return dict(**cortes.medir(canal), regiones={
        k: dict(area=int(m.sum()), oscuros=int((canal[m] < 140).sum()),
                carga=float((255 - canal[m]).sum() / 255)) for k, m in regiones.items()})


def sumar(filas):
    datos = {k: sumar([f[k] for f in filas]) if isinstance(filas[0][k], dict)
             else sum(f[k] for f in filas) for k in filas[0]}
    return datos


def indices(datos):
    def pct(n, d):
        return 100 * n / max(1, d)

    return dict(dobles_aislados_pct=pct(datos["dobles_aislados"], datos["aislados"]),
                dobles_por_region_pct={k: pct(n, datos["cerca_por_region"][k])
                                      for k, n in datos["dobles_por_region"].items()},
                sin_tinta_pct=pct(datos["sin_tinta"], datos["cortes"]),
                sin_tinta_en_union_pct=pct(datos["sin_tinta_en_union"], datos["cerca_por_region"]["union"]))


def firma(dibujo):
    digest = hashlib.sha256()
    for d in dibujo:
        digest.update(d["xy_t"].tobytes())
        digest.update(np.array([d["presion"], d["pausa_ms"], d["repaso"]], dtype="<f8").tobytes())
    return digest.hexdigest()


def detalle(antes, despues, geometria, tipo):
    candidatos = np.asarray(geometria.centros[tipo]).reshape(-1, 2)
    if not len(candidatos):
        return 0, [im.crop((184, 184, 296, 296)) for im in (antes, despues)]
    x, y = np.clip(np.rint(candidatos).astype(int), 0, v.LADO - 1).T
    canal = (255 - np.asarray(antes)[:, :, 0]).astype(float)
    xe, ye = np.clip(x, 6, v.LADO - 7), np.clip(y, 6, v.LADO - 7)
    sumas = sum(canal[ye + j, xe + i] for i in range(-4, 5) for j in range(-4, 5)
                if i * i + j * j <= 16)
    k = int(np.argmax(sumas))
    a, b = int(x[k]), int(y[k])
    caja = (a - 50, b - 50, a + 50, b + 50)
    return int(sumas[k]), [im.crop(caja) for im in (antes, despues)]


def hojas(ejemplos):
    lienzo = Image.new("RGB", (1200, 990), "white")
    dr = ImageDraw.Draw(lienzo)
    for fila, (nombre, vistas) in enumerate(ejemplos.items()):
        y = fila * 330
        dr.text((12, y + 8), nombre.capitalize(), fill=(0, 0, 0), font=td._fuente(24))
        for par, (tipo, dato) in enumerate(vistas.items()):
            _, giro, altura, detalles, completas = dato
            x = 600 * par
            etiqueta = "Esquina" if tipo == "esquinas" else "Aristas y arcos próximos"
            dr.text((x + 12, y + 47), f"{etiqueta} · Giro {giro}° · Altura {altura}°",
                    fill=(62, 66, 72), font=td._fuente(16))
            for i, (crop, vista) in enumerate(zip(detalles, completas, strict=True)):
                xx = x + i * 300
                lienzo.paste(crop.resize((198, 198), Image.Resampling.NEAREST), (xx + 2, y + 76))
                lienzo.paste(vista.resize((98, 98), Image.Resampling.LANCZOS), (xx + 200, y + 126))
                dr.text((xx + 12, y + 284), VARIANTES[i].capitalize(), fill=(62, 66, 72), font=td._fuente(16))
    lienzo.save(AQUI / "antes_y_despues.png")
    rng = np.random.default_rng(21)
    imagenes, rotulos, clave = [], [], {}
    for nombre, vistas in ejemplos.items():
        for tipo, (_, giro, altura, pares, _) in vistas.items():
            for i in rng.permutation(2):
                rotulo = str(len(imagenes) + 1)
                imagenes.append(pares[i].resize((226, 226), Image.Resampling.NEAREST))
                rotulos.append(rotulo)
                clave[rotulo] = dict(objeto=nombre, zona=tipo, giro=giro, altura=altura, variante=VARIANTES[i])
    v.hoja(AQUI / "uniones_a_ciegas.png", imagenes, rotulos, 4, 226)
    v.guardar(AQUI / "clave.json", clave)


def comparar(escenas, perfiles, presion, referencia, solo_carrito=False):
    resumen, ejemplos = {}, {}
    for escena in escenas:
        muestras, rasgos, selecciones = [], [[], []], {}
        for altura in v.ALTURAS:
            for paso in range(0, 360, 45):
                giro = (escena.giro + paso) % 360
                salidas = [escena.vista(p, giro, altura, capturar=True) for p in perfiles]
                firmas = [firma(s[4]["dibujo"]) for s in salidas]
                assert firmas[0] == firmas[1], (escena.nombre, giro, altura)
                assert salidas[0][1]["forma_media_pct"] == salidas[1][1]["forma_media_pct"]
                geometria = perfiles[1].uniones
                regiones = zonas(geometria)
                cortes = Cortes(geometria, regiones)
                fila = dict(giro=giro, altura=altura, firma_movimiento=firmas[0],
                            forma_pct=salidas[0][1]["forma_media_pct"], controles={})
                imagenes = [s[0] for s in salidas]
                for i, (im, datos, _, _, cap) in enumerate(salidas):
                    rasgos[i].append(normalizar(cap["dibujo"], cap["lado"]))
                    fila["controles"][VARIANTES[i]] = dict(
                        medidas=medir(im, regiones, cortes), muestras_visibilidad=datos["muestras"],
                        desacuerdos=datos["desacuerdos"])
                for tipo in ("esquinas", "paralelas"):
                    fuerza, recortes = detalle(*imagenes, geometria, tipo)
                    if tipo not in selecciones or fuerza > selecciones[tipo][0]:
                        selecciones[tipo] = (fuerza, giro, altura, recortes, imagenes)
                muestras.append(fila)
        ejemplos[escena.nombre] = selecciones
        totales = {}
        for i, variante in enumerate(VARIANTES):
            m = sumar([f["controles"][variante]["medidas"] for f in muestras])
            nota = escena.taller.cm.tn.calificar(rasgos[i], referencia)
            totales[variante] = dict(**m, **indices(m), naturalidad=nota)
        x, y = (totales[k] for k in VARIANTES)
        carga_x, carga_y = (d["regiones"]["union"]["carga"] for d in (x, y))
        reduccion = 100 * (carga_x - carga_y) / carga_x
        delta_dobles = y["dobles_aislados_pct"] - x["dobles_aislados_pct"]
        delta_falta = y["sin_tinta_pct"] - x["sin_tinta_pct"]
        supera = reduccion >= 5 and delta_dobles <= .5 and delta_falta <= .5
        resumen[escena.nombre] = dict(semilla=escena.semilla, vistas=muestras, totales=totales,
                                      reduccion_carga_pct=reduccion, delta_dobles_pp=delta_dobles,
                                      delta_sin_tinta_pp=delta_falta, criterio_numerico=supera)
        print(escena.nombre, {
            "carga_pct": round(reduccion, 2),
            "dobles_pp": round(delta_dobles, 2),
            "sin_tinta_pp": round(delta_falta, 2),
            "naturalidad": [t["naturalidad"]["total"] for t in (x, y)],
            "criterio_numerico": supera,
        }, flush=True)
    if not solo_carrito:
        hojas(ejemplos)
    salida = "comparacion_carrito_arcos.json" if solo_carrito else "comparacion.json"
    v.guardar(AQUI / salida, dict(presion=presion, aros_con_tono_suave=solo_carrito, objetos=resumen))


def revisar_costado(escena, perfiles):
    """Amplía las ruedas en los giros laterales donde se superponen sus arcos."""
    giros = (80, 85, 90, 105)
    lienzo = Image.new("RGB", (len(perfiles) * v.LADO, 150 * len(giros)), "white")
    dr = ImageDraw.Draw(lienzo)
    filas = []
    for fila, giro in enumerate(giros):
        salidas = [escena.vista(p, giro, 0, capturar=True) for p in perfiles]
        base = salidas[0]
        geometria = perfiles[1].uniones
        regiones = zonas(geometria)
        r = np.asarray(base[0])[:, :, 0]
        y = np.flatnonzero(np.any(r < 215, axis=1))
        arriba = max(0, int(y[-1]) - 99)
        for mascara in regiones.values():
            mascara[:arriba] = False
        cortes = Cortes(geometria, regiones)
        datos = {}
        for i, (im, _, _, _, _) in enumerate(salidas):
            x, y = i * v.LADO, fila * 150
            variante = (*VARIANTES, "aros con tono suave")[i]
            dr.text((x + 12, y + 8), f"{giro}° · {variante.capitalize()}",
                    fill=(62, 66, 72), font=td._fuente(18))
            lienzo.paste(im.crop((0, arriba, v.LADO, arriba + 112)), (x, y + 32))
            datos[variante] = medir(im, regiones, cortes)
        filas.append(dict(giro=giro, datos=datos))
    lienzo.save(AQUI / "ruedas_de_costado.png")
    v.guardar(AQUI / "ruedas_de_costado.json", filas)


def exportar(escena, perfil):
    imagenes, filas, comienzos, regresos = [], [], {}, {}
    for i, (fase, giro, altura) in enumerate(escena.camino()):
        imagen, datos, previa, testigo, _ = escena.vista(perfil, giro, altura, entrada=i == 0)
        if i == 0:
            intro = previa
            assert previa and ImageChops.difference(previa[-1], imagen).getbbox() is None, escena.nombre
        if fase.startswith("vuelta "):
            comienzos.setdefault(altura, (testigo, imagen))
        if fase.startswith("regreso"):
            antes, im0 = comienzos[altura]
            if escena.libro:
                xy0, lado, vis0 = antes
                xy, _, vis = testigo
                assert vis0 == vis
            else:
                xy0, xy, lado = antes, testigo, datos["lado_px"]
            assert ImageChops.difference(im0, imagen).getbbox() is None
            regresos[fase] = float(100 * np.linalg.norm(xy - xy0, axis=1).max() / lado)
            assert regresos[fase] <= 1
        imagenes.append(imagen)
        filas.append(dict(cuadro=i, fase=fase, giro=giro, altura=altura, **{
            k: dato for k, dato in datos.items() if k not in ("giro", "altura")}))
        if i % 48 == 0:
            print(escena.nombre, "cuadro", i, flush=True)
    ocultamientos = None if escena.libro else t25.comprobar_piezas(escena.objeto, filas)
    destino = AQUI / escena.nombre
    destino.mkdir(exist_ok=True)
    indices = (0, 17, 35, 54, 72, 84, 97, 114, 133, 151, 169, 189)
    if escena.nombre == "carrito":
        indices = (0, 11, 12, 13, 16, 35, 54, 84, 97, 133, 169, 189)
    rotulos = [f"Giro {filas[i]['giro'] % 360:.0f}° · Altura {filas[i]['altura']:.0f}°" for i in indices]
    v.hoja(destino / "tira.png", [imagenes[i] for i in indices], rotulos, 4, 245)
    formatos = v.exportar(destino, intro + imagenes + [imagenes[-1]] * 12)
    resumen = dict(formatos=formatos, regresos_pct=regresos, ocultamientos=ocultamientos,
                   comprobaciones=sum(sum(m.values()) if isinstance(m, dict) else m
                                      for m in (f["muestras"] for f in filas)),
                   peor_forma_pct=max(f["forma_media_pct"] for f in filas))
    v.guardar(destino / "vuelta.json", dict(resumen=resumen, cuadros=filas))
    print(escena.nombre, resumen, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--videos", nargs="+", choices=NOMBRES,
                      help="Regenera solo los objetos seleccionados después de mirar las hojas.")
    modo.add_argument("--costado", action="store_true", help="Compara las ruedas en cuatro giros laterales.")
    modo.add_argument("--carrito-arcos", action="store_true", help="Mide el carrito con el tono suave en los aros.")
    modo.add_argument("--video-carrito-arcos", action="store_true", help="Regenera la vuelta del carrito con el tono suave.")
    args = parser.parse_args()
    torch.set_num_threads(4)
    taller = td.Taller("3d")
    datos = t25.leer(AQUI / "opensketch_uniones.json")
    presion = datos["grupos"]["profesionales"]["por_tolerancia"]["0.012"]["presion_entrada"]["p50"]
    perfil = ContornoConUniones(presion, atenuar_arcos=args.carrito_arcos or args.video_carrito_arcos)
    if args.costado:
        revisar_costado(Escena("carrito", taller),
                        (ContornoLimpio(), perfil, ContornoConUniones(presion, atenuar_arcos=True)))
        return
    if args.videos or args.video_carrito_arcos:
        archivo = "comparacion_carrito_arcos.json" if args.video_carrito_arcos else "comparacion.json"
        resultados = t25.leer(AQUI / archivo)["objetos"]
        for nombre in args.videos or ("carrito",):
            if not resultados[nombre]["criterio_numerico"]:
                parser.error(f"{nombre} no cumple el criterio numérico.")
            exportar(Escena(nombre, taller), perfil)
        return
    cm = taller.cm
    bocetos = cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True)
    contornos = [[tr for tr, e in zip(b["trazos"], b["etiquetas"], strict=True) if e in cm.GRUPO_CONTORNO]
                 for b in bocetos]
    nombres = ("carrito",) if args.carrito_arcos else NOMBRES
    comparar([Escena(n, taller) for n in nombres], (ContornoLimpio(), perfil), presion, cm.RefOS(contornos),
             solo_carrito=args.carrito_arcos)


if __name__ == "__main__":
    main()
