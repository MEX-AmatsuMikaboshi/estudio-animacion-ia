"""Reproduce las vueltas anteriores y verifica el director v4 contra ellas, en CPU."""
import argparse
from copy import copy
import importlib.util
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np
from PIL import Image, ImageChops, ImageDraw
import torch

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parent
OBJETOS = BASE / "objetos_reales"
sys.path[:0] = [str(AQUI.parents[3] / "herramientas"), str(OBJETOS), str(BASE / "escena_permanencia")]
import orbital
import fija as fija_original
import t25
import trazo_director_v4 as director
import vuelta as v
from trazo_director_contorno import ContornoLimpio
from trazo_uniones import ContornoConUniones

td = director.td
NOMBRES = {"cubo": "Cubo con carita", "taza": "Taza", "balon": "Balón",
           "orbital": "Pelota detrás de la caja", "silla": "Silla"}
GIROS_CUBO = {"cubo": "vuelta_360", "cubo_subiendo": "camara_subiendo", "dos_cubos": "dos_cubos"}
PERFILES = ("florero", "vaso", "foco")
EXTRAS = ("cubo_subiendo", "dos_cubos", "libro", "fija", "mesa", "botella", "carrito", *PERFILES)
INDICES = (0, 17, 35, 54, 72, 84, 97, 114, 133, 151, 169, 189)


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def igual(a, b, claves):
    for k in claves:
        assert a[k] == b[k], (k, a[k], b[k])


def cero(n):
    return not any(n.values()) if isinstance(n, dict) else n == 0


def normalizar(dibujo, lado, firme):
    salida, tiempo = [], 0.
    for d in dibujo:
        if firme and d["tipo"] != "contorno":
            continue
        xy_t = d["xy_t"].copy()
        xy_t[:, :2] /= lado
        xy_t[:, 2] += tiempo + d["pausa_ms"]
        tiempo = float(xy_t[-1, 2])
        salida.append(xy_t)
    return salida


def eventos(visibles, indices):
    return dict(ocultos=[i for i, visible in zip(indices, visibles, strict=True) if not visible],
                reaparece=[indices[j] for j in range(1, len(visibles)) if visibles[j] and not visibles[j - 1]])


class Prueba:
    def __init__(self, nombre, anterior, nuevo, referencia):
        self.nombre, self.talleres, self.referencia = nombre, (anterior, nuevo), referencia
        self.carpeta = AQUI / nombre
        self.carpeta.mkdir(exist_ok=True)
        self.pincel = director.Pincel()
        self.filas, self.imagenes, self.ejemplos = [], [], {}
        self.movimiento = [[], []]
        self.intro, self.cierre = [], []

    def registrar(self, fila, variantes, seleccion):
        pares = []
        for i, (imagen, datos, dibujo, lado) in enumerate(variantes):
            assert cero(datos["desacuerdos"]) and datos["forma_media_pct"] <= 2, datos
            firmes = self.nombre in GIROS_CUBO or self.nombre in PERFILES
            self.movimiento[i].append(normalizar(dibujo, lado, firmes))
            pares.append(imagen)
        n_pix = int(np.count_nonzero(np.any(np.asarray(pares[0]) != np.asarray(pares[1]), axis=2)))
        fila.update(antes=variantes[0][1], v4=variantes[1][1], pixeles_distintos=n_pix)
        self.filas.append(fila)
        self.imagenes.append(pares[1])
        if seleccion or "maximo" not in self.ejemplos or n_pix > self.ejemplos["maximo"][0]:
            ejemplo = (n_pix, fila["cuadro"], *pares)
            if seleccion:
                self.ejemplos[fila["cuadro"]] = ejemplo
            if "maximo" not in self.ejemplos or n_pix > self.ejemplos["maximo"][0]:
                self.ejemplos["maximo"] = ejemplo
        if len(self.filas) % 48 == 1:
            print(self.nombre, "cuadro", fila["cuadro"], flush=True)

    def terminar(self, seleccion, **verificacion):
        totales = {}
        for i, k in enumerate(("antes", "v4")):
            filas = [f[k] for f in self.filas]
            resumen = {a: sum(f[a] for f in filas) for a in ("trazos", "por_la_mano", "de_un_toque")}
            assert resumen["por_la_mano"] + resumen["de_un_toque"] == resumen["trazos"]
            for clave in ("muestras", "desacuerdos"):
                valores = [f[clave] for f in filas]
                resumen[clave] = ({d: sum(x[d] for x in valores) for d in valores[0]}
                                  if isinstance(valores[0], dict) else sum(valores))
            resumen.update(motor_pct=100 * resumen["de_un_toque"] / resumen["trazos"],
                           peor_forma_media_pct=max(f["forma_media_pct"] for f in filas),
                           forma_media_pct=float(np.mean([f["forma_media_pct"] for f in filas])),
                           naturalidad=self.talleres[0].cm.tn.calificar(self.movimiento[i], self.referencia))
            if "repasos" in filas[0]:
                resumen["repasos"] = sum(f["repasos"] for f in filas)
            if "tinta_fuera_guia" in filas[0]:
                resumen["tinta_fuera_guia"] = sum(f["tinta_fuera_guia"] for f in filas)
            totales[k] = resumen
        comparacion, rotulos = [], []
        maximo = self.ejemplos["maximo"][1]
        orden = sorted({i for i in self.ejemplos if i != "maximo"} | {maximo})
        for i in orden:
            _n, _i, antes, despues = self.ejemplos.get(i, self.ejemplos["maximo"])
            comparacion.extend((antes, despues))
            rotulos.extend((f"Anterior · cuadro {i}", f"Director v4 · cuadro {i}"))
        v.hoja(self.carpeta / "comparacion.png", comparacion, rotulos, 2, 330)
        v.hoja(self.carpeta / "tira.png", [self.imagenes[i] for i in seleccion],
               [f"Cuadro {self.filas[i]['cuadro']}" for i in seleccion], 4, 245)
        formatos = v.exportar(self.carpeta, self.intro + self.imagenes + self.cierre)
        verificacion.update(cuadros_con_cambio=sum(f["pixeles_distintos"] > 0 for f in self.filas),
                            max_pixeles_distintos=self.ejemplos["maximo"][0])
        salida = dict(resumen=totales, comprobacion=verificacion, formatos=formatos, cuadros=self.filas)
        v.guardar(self.carpeta / "mediciones.json", salida)
        print(self.nombre, [(k, t["de_un_toque"], t["trazos"], t["peor_forma_media_pct"],
                            t["naturalidad"]["total"]) for k, t in totales.items()], verificacion, flush=True)


def cubo(prueba):
    carpeta = BASE / "lo_que_no_se_ve"
    ex = cargar("examen_cubo", carpeta / "examen.py")
    nombre, guion, cams = next((n, g, c) for n, g, c in ex.caminos() if n == GIROS_CUBO[prueba.nombre])
    historico = leer(carpeta / f"{nombre}_cuadros.json")
    estados, posiciones = [], []
    seleccion = sorted(set(np.linspace(0, len(cams) - 1, 8).round().astype(int)) |
                        {i for i, _ in ex.marcar_eventos(nombre, historico)})
    for i, cam in enumerate(cams):
        previo = historico[i]
        anterior, nuevo = prueba.talleres
        a = td.dibujar_guion(guion, v.LADO, cam, anterior)
        b = director.dibujar_guion(guion, v.LADO, cam, nuevo, prueba.pincel)
        lista = [l for _, ls in b["grupos"] for l in ls]
        igual(a["medidas"], previo["mano_cubos"], ("trazos", "por_la_mano", "forma_media_pct"))
        for l, m in zip(a["lineas"], lista, strict=True):
            assert (l.tipo, l.sub) == (m.tipo, m.sub)
            np.testing.assert_allclose(l.P, m.P, rtol=0, atol=1e-9)
        variantes = []
        for r, d, lado in ((a, a["medidas"], a["lado"]), (b, b["info"], b["ancho"])):
            marca, = r["marcas"]
            ref = ex.referencia(marca.vista)
            datos, puntos = ex.examinar(marca, ref)
            tinta = ex.comprobar_tinta(r["marcas"], ref)
            igual(datos, previo, ("estado", "orientacion", "orientacion_ref"))
            assert tinta["pixeles_firmes"] == previo["tinta"]["pixeles_firmes"]
            assert not tinta["firmes_fuera_franja"] and not tinta["tinta_normal_tenue"]
            assert [t["corte_interior"] for t in datos["trazos"]] == [t["corte_interior"] for t in previo["trazos"]]
            assert not any(t["desacuerdos_por_pasos"] for t in datos["trazos"])
            d = dict(d)
            d.update(td.medir_forma(r["dibujo"], lista, lado))
            d.update(muestras=sum(t["puntos"] for t in datos["trazos"]) + tinta["pixeles_firmes"],
                     desacuerdos=sum(t["desacuerdos"] for t in datos["trazos"])
                     + tinta["firmes_fuera_franja"], estado=datos["estado"], tinta=tinta)
            if r is b:
                im = director.pintar(r, ss=ex.SS, grosor=ex.GROSOR, color_calcomania=ex.TINTA_MARCA)
            else:
                im = td.pintar_cuadro(r, v.LADO, ss=ex.SS, grosor=ex.GROSOR, color_calcomania=ex.TINTA_MARCA)
            variantes.append((im, d, r["dibujo"], lado))
        posiciones.append(np.concatenate(puntos))
        estados.append(datos["estado"])
        prueba.registrar(dict(cuadro=previo["cuadro"], camara=cam), variantes, i in seleccion[::3])
    retorno = float(np.linalg.norm(posiciones[0] - posiciones[-1], axis=1).max())
    assert retorno < 1e-9
    visibles = [estado in ("libre", "parcial") for estado in estados]
    prueba.terminar(seleccion, **eventos(visibles, list(range(1, len(estados) + 1))), retorno_px=retorno,
                   cortes_interiores=sum(any(t["corte_interior"] for t in f["trazos"]) for f in historico))


def objeto_real(prueba):
    nombre = prueba.nombre
    ex = cargar(f"examen_{nombre}", OBJETOS / nombre / "examen.py")
    origen_anterior = "uniones" if nombre == "libro" else "contorno_limpio"
    historico = leer(BASE / origen_anterior / nombre / "vuelta.json")
    viejo, nuevo = prueba.talleres
    libro = nombre == "libro"
    perfil_anterior = ContornoConUniones(prueba.pincel.presion) if libro else ContornoLimpio()
    pinceles = (perfil_anterior, prueba.pincel)
    taza = nombre == "taza"
    if taza:
        piezas = ex.g.geometria()
    elif libro:
        objeto = ex.Libro(viejo)
    else:
        with patch.object(v, "guardar"):
            objeto = ex.Balon(viejo)
    inicio, retornos = {}, {}
    for i, (fase, giro, altura) in enumerate(v.camino(ex.ALTURA_VUELTA_ALTA if taza else v.ALTURAS[-1])):
        previo = historico["cuadros"][i]
        giro_guardado = "giro" if libro else "vuelta"
        igual(previo, {"cuadro": i, "fase": fase, giro_guardado: giro, "altura": altura},
              ("cuadro", "fase", giro_guardado, "altura"))
        variantes = []
        if taza:
            grupos, test = ex.preparar(piezas, giro, altura)
        for k, (taller, pincel) in enumerate(zip(prueba.talleres, pinceles, strict=True)):
            pintor = director.pintar_trazos if k or libro else td.e3.pintar
            captura = {}

            def planear(taller_actual, grupos, semilla, prob):
                plan, lado = pincel.planear_escena(taller_actual, grupos, semilla)
                captura.update(plan=plan, lado=lado)
                return plan, lado

            original = taller.dibujar

            def dibujar(plan, lado, semilla):
                dibujo, cuenta = original(plan, lado, semilla)
                pincel.ajustar_dibujo(dibujo, plan, lado)
                captura["dibujo"] = dibujo
                return dibujo, cuenta

            with patch.object(v, "planear", planear), patch.object(taller, "dibujar", dibujar), patch.object(td.e3, "pintar", pintor):
                if taza:
                    im, d, dibujo, origen = ex.dibujar(taller, grupos, .15)
                    d.update(test, tinta_fuera_guia=ex.medir_tinta(im, grupos)["oscuros_a_mas_2px"])
                    if i == 0 and k:
                        total = td._tiempo_total(dibujo)
                        prueba.intro = [v.pintar(dibujo, origen, total * j / 30)[0] for j in range(1, 31)]
                    regreso = grupos
                    claves = ("fondo_centro_visible", "guias")
                else:
                    objeto.taller = taller
                    im, d, previa, regreso = objeto.imagen(giro % 360 if libro else giro, altura,
                                                           prefacio=i == 0 and k == 1)
                    if previa:
                        prueba.intro = previa
                    claves = ("marcas_visibles",) if libro else ("aristas_visibles", "aristas_parciales")
            igual(d, previo, ("muestras", "desacuerdos", "cortes", *claves))
            if not k:
                igual(d, previo, ("trazos", "por_la_mano", "forma_media_pct"))
            elif not taza:
                np.testing.assert_array_equal(regreso[2], mascara_anterior)
            if not k and not taza:
                mascara_anterior = regreso[2]
            d["repasos"] = sum(t["repaso"] for t in captura["dibujo"])
            variantes.append((im, d, captura["dibujo"], captura["lado"]))
        if fase.startswith("vuelta "):
            inicio.setdefault(altura, regreso)
        if fase.startswith("regreso"):
            if taza:
                error = ex.regreso(inicio[altura], regreso)
            else:
                p, lado, vis = inicio[altura]
                q, _, vis2 = regreso
                np.testing.assert_array_equal(vis, vis2)
                error = float(100 * np.linalg.norm(p - q, axis=1).max() / lado)
            assert error < 1e-9
            retornos[fase] = error
        prueba.registrar(dict(cuadro=i, fase=fase, giro=giro, altura=altura), variantes, i in (0, 24, 100, 181))
    if taza:
        eventos_taza = {parte: eventos([any(g["a_la_vista"] for n, g in f["v4"]["guias"].items()
                                           if n.startswith(parte)) for f in prueba.filas], list(range(len(prueba.filas))))
                        for parte in ("asa_", "fondo")}
    else:
        eventos_taza = {}
    prueba.cierre = [prueba.imagenes[-1]] * 12
    prueba.terminar(INDICES, regresos_pct=retornos, partes=eventos_taza)


def escena_con_profundidad(prueba):
    nombre = prueba.nombre
    mesa = nombre == "mesa"
    objeto = nombre in ("silla", "botella", "carrito")
    uniones = nombre in ("silla", "carrito")
    if objeto:
        escena = t25.Objeto(nombre)
        origen = "uniones" if uniones else "objetos_reales"
        historico = leer(BASE / origen / nombre / "vuelta.json")
        perfil_anterior = (ContornoConUniones(prueba.pincel.presion, atenuar_arcos=nombre == "carrito")
                           if uniones else ContornoLimpio())
        ruta = escena.camino()
    else:
        escena = orbital.Mesa() if mesa else orbital.PelotaYCaja()
        historico = leer(BASE / "escena_permanencia" / nombre / "mediciones.json")
        perfil_anterior = ContornoLimpio()
        ruta = ((nombre, float(g), float(h)) for g, h in zip(escena.giros, escena.alturas, strict=True))
        omisiones = ({p.nombre: (p.nombre,) for p in escena.cajas + escena.taza} if mesa
                     else {"caja": ("caja",), "pelota": ("pelota",)})
    inicio, retornos = {}, {}
    for i, (fase, giro, altura) in enumerate(ruta):
        previo = historico["cuadros"][i]
        igual(previo, dict(cuadro=i, giro=giro, altura=altura), ("cuadro", "giro", "altura"))
        variantes = []
        for k, (taller, pincel) in enumerate(zip(prueba.talleres, (perfil_anterior, prueba.pincel), strict=True)):
            captura = {}
            ajustar_original = pincel.ajustar_dibujo

            def ajustar(dibujo, plan, lado):
                ajustar_original(dibujo, plan, lado)
                captura.update(dibujo=dibujo, lado=lado)

            pintor = director.pintar_trazos if k or uniones else td.e3.pintar
            with patch.object(pincel, "ajustar_dibujo", ajustar), patch.object(td.e3, "pintar", pintor):
                if objeto:
                    im, d, intro, posiciones = escena.dibujar(giro, altura, taller, pincel, prefacio=i == 0 and k == 1)
                    if intro:
                        prueba.intro = intro
                    assert (d["visibles"] == previo["visibles"] and
                            d["tapados"]["guias"] == previo["tapados"]["guias"])
                else:
                    if mesa:
                        grupos, aud, geometria, colores = escena.preparar(i)
                        posiciones = aud.vista.proyectar(escena.encuadre)
                    else:
                        grupos, aud, geometria = escena.preparar(i)
                        colores = None
                    im, d = orbital.dibujar(taller, pincel, grupos, aud, escena.semilla, omisiones, colores)
                    igual(geometria, previo, ("detalle",) if mesa else ("pelota", "caja"))
                    d.update(geometria)
            assert d["muestras"]["guias"] == previo["muestras"]["guias"]
            if not k:
                igual(d, previo, ("trazos", "por_la_mano", "muestras", "forma_media_pct"))
            variantes.append((im, d, captura["dibujo"], captura["lado"]))
        if objeto and fase.startswith("vuelta "):
            inicio.setdefault(altura, (posiciones, im))
        if objeto and fase.startswith("regreso"):
            antes, primero = inicio[altura]
            assert ImageChops.difference(primero, im).getbbox() is None
            retornos[fase] = float(100 * np.linalg.norm(antes - posiciones, axis=1).max() / d["lado_px"])
        if mesa and i == 0:
            comienzo = (posiciones, im)
        prueba.registrar(dict(cuadro=i, fase=fase, giro=giro, altura=altura), variantes,
                         i in ((0, 12, 49, 64) if objeto else (24, 30, 43, 89, 90)))
    filas = [dict(f["v4"], **{k: f[k] for k in ("fase", "giro", "altura", "cuadro")})
             if objeto else f["v4"] for f in prueba.filas]
    if objeto:
        assert all(x < 1e-9 for x in retornos.values())
        eventos_escena = t25.comprobar_piezas(escena, filas)
        assert eventos_escena == historico["resumen"]["ocultamientos"]
        prueba.cierre = [prueba.imagenes[-1]] * 12
        seleccion = INDICES
    elif mesa:
        retorno = float(np.linalg.norm(posiciones - comienzo[0], axis=1).max())
        assert retorno < 1e-9 and ImageChops.difference(comienzo[1], im).getbbox() is None
        assert all({p for p, n in f["pixeles"].items() if n} ==
                   {p for p, n in a["pixeles"].items() if n} for f, a in zip(filas, historico["cuadros"], strict=True))
        eventos_escena = dict(retorno_px=retorno)
        seleccion = tuple(range(0, 97, 9)) + (96,)
    else:
        eventos_escena = escena.comprobar(filas)
        previo = historico["resumen"]
        for clave in ("ocultos_geometria", "ocultos_tinta"):
            intervalos = [list(tramo) for tramo in eventos_escena[clave]]
            assert intervalos == previo[clave], (clave, intervalos, previo[clave])
        igual(eventos_escena, previo, ("reaparece",))
        seleccion = (0, 12, 24, 33, 42, 43, 45, 60, 85, 87, 90, 96)
    prueba.terminar(seleccion, eventos=eventos_escena, regresos_pct=retornos)


def revolucion(prueba):
    carpeta = BASE / "revolucion"
    sys.path.insert(0, str(carpeta))
    ex = cargar("examen_revolucion", carpeta / "examen.py")
    guion = ex.guion(prueba.nombre)
    historico = leer(carpeta / prueba.nombre / "vuelta.json")
    resultados, inicios, retornos = {}, {}, {}
    anterior = ContornoConUniones(.52)
    limpio, piezas, _, perfiles = director.leer_guion(guion)
    semilla, cam = limpio["semilla"], limpio["camara"]
    for i, (fase, giro, altura) in enumerate(v.camino()):
        previo = historico["cuadros"][i]
        variantes = []
        for k, (taller, pincel) in enumerate(zip(prueba.talleres, (anterior, prueba.pincel), strict=True)):
            clave = (k, altura)
            if clave not in resultados:
                r = director.v3.dibujar_vista(piezas, perfiles, dict(cam, vuelta=giro, altura=altura), v.LADO,
                                               taller, pincel, semilla)
                uniones = director.pintar if k else director.v3.pintar
                with patch.object(ex.director, "pintar", uniones):
                    d = ex.medir(r)
                d["muestras"] = d["comparaciones"]
                im = uniones(r)
                resultados[clave] = (im, d, r)
            im, d, r = resultados[clave]
            igual(d, previo, ("muestras_visibles_por_anillo", "centro_fondo_visible", "comparaciones", "desacuerdos"))
            if not k:
                igual(d, previo, ("trazos", "por_la_mano", "forma_media_pct"))
            assert d["distancia_max_perimetro_a_tinta_px"] <= 5 and d["pico_trazo_base_pct"] <= 2
            variantes.append((ex.anotar(im, giro, altura), d, r["dibujo"], r["ancho"]))
        if fase.startswith("vuelta "):
            inicios.setdefault(altura, im)
        if fase.startswith("regreso"):
            assert ImageChops.difference(inicios[altura], im).getbbox() is None
            retornos[fase] = 0.
        if i == 0:
            total = td._tiempo_total(r["dibujo"])
            prueba.intro = [director.pintar(r, hasta_ms=total * j / 30) for j in range(30)]
            prueba.intro.append(director.pintar(r, hasta_ms=total + 1e-6))
        prueba.registrar(dict(cuadro=i, fase=fase, giro=giro, altura=altura), variantes, i in (0, 69, 101, 189))
    prueba.cierre = [prueba.imagenes[-1]] * 12
    visible = [bool(f["v4"]["centro_fondo_visible"]) for f in prueba.filas]
    prueba.terminar(INDICES, regresos_px=retornos, fondo=eventos(visible, list(range(len(visible)))) if any(visible) else None)


def camara_fija(prueba):
    ex = fija_original
    escena = orbital.PelotaYCaja()
    guion = leer(ex.AQUI / "caja_y_pelota.json")
    camara = guion["camara"]
    vista = v.Vista(escena.encuadre, camara["vuelta"], camara["altura"])
    historico = leer(ex.AQUI / "fija_mediciones.json")
    caja, pelota = escena.caja, escena.pelota
    triangulos = orbital.vertices_caja(caja)[np.asarray(ex.TRIANGULOS)]
    rayos = ex.mallas.Rayos(triangulos, vista.ojo)
    caras = ex.mallas.CarasProyectadas(triangulos, vista)
    mascara = Image.new("L", (v.LADO, v.LADO))
    dr = ImageDraw.Draw(mascara)
    for triangulo in triangulos:
        dr.polygon(list(map(tuple, vista.proyectar(triangulo))), fill=255)
    muestras = 0

    def comprobar(puntos):
        nonlocal muestras
        a, b = rayos.libres(puntos), caras.libres(puntos)
        np.testing.assert_array_equal(a, b)
        muestras += len(a)
        return a

    def toma(taller, perfil, pieza, lineas, semilla):
        if not lineas:
            return Image.new("RGB", (v.LADO, v.LADO), "white"), [], 0, 0.
        plan, lado = perfil.planear_escena(taller, [(pieza, lineas)], semilla)
        dibujo, cuenta = taller.dibujar(plan, lado, semilla + 5000)
        perfil.ajustar_dibujo(dibujo, plan, lado)
        im, _ = v.pintar(dibujo, [t.linea for t in plan])
        forma = td.medir_forma(dibujo, lineas, lado)["forma_media_pct"]
        return im, dibujo, cuenta["de_un_toque"], forma

    perfiles = (ContornoLimpio(), prueba.pincel)
    pinturas = (td.e3.pintar, director.pintar_trazos)
    opciones = list(zip(prueba.talleres, perfiles, pinturas, strict=True))
    guias_caja = ex.caja_en_papel(caja, vista, comprobar)
    muestras_caja = muestras
    base = []
    for taller, perfil, pintar in opciones:
        with patch.object(td.e3, "pintar", pintar):
            base.append(toma(taller, perfil, caja, guias_caja, escena.semilla))
    for i, x in enumerate(escena.ruta):
        anterior = historico["cuadros"][i]
        pelota.base[0] = x
        centro = pelota.centro
        l, = ex.lineas_contorno(pelota, vista)
        puntos = ex.a_escena(l.P3, vista)
        antes = muestras
        libre = comprobar(puntos)
        guias = v.fragmentos(puntos, libre, vista, "silueta", cerrada=True)
        giro = float(np.rad2deg(-(x - escena.inicio) / escena.radio))
        marca = ex.marca_esfera(centro, escena.radio, giro)
        frente = np.einsum("ij,ij->i", marca - centro, vista.ojo - marca) >= 0
        np.testing.assert_array_equal(frente, ex.libre_en_esfera(marca, centro, escena.radio, vista.ojo))
        visible = comprobar(marca) & frente
        guias.extend(v.fragmentos(marca, visible, vista, "silueta", nombre="marca giratoria"))
        igual(anterior, dict(silueta_visible=int(libre.sum()), marca_visible=int(visible.sum()), muestras=muestras - antes),
              ("silueta_visible", "marca_visible", "muestras"))
        variantes = []
        for k, ((taller, perfil, pintar), (im_caja, d_caja, motor_caja, forma_caja)) in enumerate(zip(opciones, base, strict=True)):
            with patch.object(td.e3, "pintar", pintar):
                im, dibujo, motor, forma = toma(taller, perfil, pelota, guias, escena.semilla + 7)
            im.paste("white", mask=mascara)
            tinta = int(np.count_nonzero(np.asarray(im)[:, :, 0] < 220))
            if k == 0:
                assert tinta == anterior["pixeles_pelota"] and len(dibujo) == anterior["trazos_pelota"]
                assert len(dibujo) - motor == anterior["de_la_mano"]
            d_cuadro = d_caja + dibujo
            datos = dict(trazos=len(d_cuadro), por_la_mano=len(d_cuadro) - motor_caja - motor,
                         de_un_toque=motor_caja + motor, muestras=muestras - antes + (muestras_caja if i == 0 else 0),
                         desacuerdos=0, forma_media_pct=max(forma_caja, forma), pixeles_pelota=tinta)
            variantes.append((ImageChops.darker(im_caja, im), datos, d_cuadro, v.LADO))
        prueba.registrar(dict(cuadro=i, x=float(x), giro=giro), variantes, i in (15, 28, 44, 54, 67))
    ocultos = ex.cambios([not f["v4"]["pixeles_pelota"] for f in prueba.filas])
    assert [list(r) for r in ocultos] == [historico["resumen"]["ocultos_tinta"]]
    prueba.terminar((0, 15, 21, 25, 28, 29, 41, 53, 54, 58, 81, 96),
                   reaparece=[b + 1 for _, b in ocultos])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("objeto", nargs="*", metavar="OBJETO", help=", ".join((*NOMBRES, *EXTRAS)))
    args = ap.parse_args()
    nombres = args.objeto or NOMBRES
    if any(n not in NOMBRES and n not in EXTRAS for n in nombres):
        ap.error("Objetos disponibles: " + ", ".join((*NOMBRES, *EXTRAS)))
    torch.set_num_threads(4)
    nuevo = director.Taller()
    anterior = copy(nuevo)
    anterior.rescate = None  # Comparte la misma mano en memoria; usa el dibujante anterior.
    cm = nuevo.cm
    control = cm.cargar_opensketch(cm.CONTROL, con_etiquetas=True)
    referencia = cm.RefOS([[p for p, e in zip(b["trazos"], b["etiquetas"], strict=True)
                           if e in cm.GRUPO_CONTORNO] for b in control])
    for nombre in nombres:
        prueba = Prueba(nombre, anterior, nuevo, referencia)
        if nombre in GIROS_CUBO:
            cubo(prueba)
        elif nombre in ("taza", "balon", "libro"):
            objeto_real(prueba)
        elif nombre in PERFILES:
            revolucion(prueba)
        elif nombre == "fija":
            camara_fija(prueba)
        else:
            escena_con_profundidad(prueba)


if __name__ == "__main__":
    main()
