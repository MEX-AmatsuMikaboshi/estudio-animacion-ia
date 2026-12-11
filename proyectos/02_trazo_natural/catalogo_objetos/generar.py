"""Regenera una entrada del catálogo con el director v6 en CPU."""
import argparse
from contextlib import nullcontext
from copy import deepcopy
import importlib.util
import json
from math import isfinite
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from taza.generar import cm, diagnostico, director, exportar, pintar_trazos, td, v

import numpy as np
from PIL import Image, ImageChops
import torch
import trazo_director_v3 as motor_3d

NIVEL = AQUI.parent / "nivel_4_3d"
OBJETOS = NIVEL / "objetos_reales"
sys.path.insert(0, str(NIVEL / "escena_permanencia"))
CRITERIOS = dict(error_forma_pct=2, error_cierre_pct=1, desacuerdos_permitidos=0)
CONSTRUCTORES_LINEA_V2 = ("muebles_recamara", "mobiliario_calle", "muebles_sala", "materiales",
                         "muebles_salon", "muebles_estacion", "muebles_tiendita", "utiles_escolares",
                         "lavanderia", "referencias_estudiadas")


def cargar_modulo(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def convertir_medidas(parametros, factor):
    """Convierte las medidas lineales. Los ángulos y coordenadas de las marcas son locales."""
    salida = deepcopy(parametros)
    for p in salida.get("piezas", []):
        for campo in ("tam", "en"):
            if campo in p:
                p[campo] = [round(x * factor, 12) for x in p[campo]]
        if "perfil" in p:
            p["perfil"] = [[round(x * factor, 12) for x in punto] for punto in p["perfil"]]
    if "diametro_superior" in salida:
        salida["diametro_superior"] = {n: round(d * factor, 12) for n, d in salida["diametro_superior"].items()}
    if "etiqueta" in salida:
        salida["etiqueta"]["alturas"] = [round(x * factor, 12) for x in salida["etiqueta"]["alturas"]]
    return salida


class Vistas:
    def __init__(self, guion):
        self.nombre = guion["id"]
        self.constructor = guion["constructor"]
        self.semilla = guion["semilla"]
        self.taller, self.pincel = director.Taller(), director.Pincel()
        self.escala = guion["mm_por_unidad"]
        if guion["unidad"] != "mm" or not isfinite(self.escala) or self.escala <= 0:
            raise ValueError("La escala de trabajo debe ser positiva y expresarse en milímetros.")
        cam = guion["camara"]
        self.alturas = cam["alturas_hoja"]
        self.altura_final = cam.get("altura_final")
        self.giro = cam["giro_inicial"]
        self.fps = cam["dibujos_por_segundo"]
        self.paso_vuelta = cam.get("paso_vuelta", 5)
        self.vuelta_alta_unica = cam.get("vuelta_alta_unica", False)
        if (len(self.alturas) != 3 or not -80 <= self.alturas[0] < self.alturas[1] < self.alturas[2] <= 80
                or not isfinite(self.giro) or type(self.fps) is not int or not 1 <= self.fps <= 24
                or type(self.semilla) is not int or not 0 <= self.semilla < 2**32 - 5000
                or type(self.paso_vuelta) is not int or self.paso_vuelta not in (5, 10)
                or type(self.vuelta_alta_unica) is not bool):
            raise ValueError("Revisa las alturas de cámara, los cuadros por segundo, la semilla y el paso de la vuelta.")
        self.giro %= 360
        if self.altura_final is not None and not self.alturas[-1] < self.altura_final < 90:
            raise ValueError("La altura final debe quedar entre la órbita alta y los 90 grados.")
        self.camara = dict(vuelta=self.giro, altura=self.alturas[1], distancia=cam.get("distancia", 4.4))
        self.parametros = convertir_medidas(guion["parametros"], 1 / self.escala)
        self.plano = dict(self.parametros, modo="3d", semilla=self.semilla, camara=self.camara)
        self.construir()

    def construir(self):
        if self.constructor == "balon_paneles":
            self.ex = cargar_modulo("examen_balon", OBJETOS / "balon" / "examen.py")
            self.radio = self.parametros["radio"] / self.escala
            if not isfinite(self.radio) or not .05 <= self.radio <= 10:
                raise ValueError("El radio del balón debe ser positivo y estar dentro de la escala del director.")
            with patch.multiple(self.ex, RADIO=self.radio, SEMILLA=self.semilla), patch.object(v, "guardar"):
                self.objeto = self.ex.Balon(self.taller)
        elif self.constructor == "libro_calcomanias":
            self.ex = cargar_modulo("examen_libro", OBJETOS / "libro" / "examen.py")
            # Libro.imagen lee las piezas y las marcas ya preparadas en su constructor.
            self.objeto = self.ex.Libro.__new__(self.ex.Libro)
            self.objeto.guion, self.objeto.piezas, _ = td.leer_guion(self.plano)
            self.objeto.taller = self.taller
            self.objeto.semilla = self.semilla
            self.objeto.marcas = td.preparar_calcomanias(self.objeto.guion["calcomanias"], self.taller, self.semilla)
        elif self.constructor == "piezas_t25":
            import t25
            with patch.object(t25, "leer", return_value=self.plano):
                self.objeto = t25.Objeto(self.nombre)
        elif self.constructor == "cubierto":
            from cubiertos import Cubierto
            self.objeto = Cubierto(self.nombre, self.parametros, self.escala, self.semilla)
        elif self.constructor == "cepillo_flexible":
            from cepillo_catalogo import CepilloCatalogo
            self.objeto = CepilloCatalogo(guion_parametros=self.parametros, semilla=self.semilla)
        elif self.constructor == "ensamble_catalogo":
            from ensambles import Ensamble
            self.objeto = Ensamble(self.nombre, self.parametros, self.escala, self.semilla)
        elif self.constructor in CONSTRUCTORES_LINEA_V2:
            from vistas_recamara import VistasRecamara
            guion_local = dict(id=self.nombre, parametros=self.parametros)
            if self.constructor == "mobiliario_calle":
                from mobiliario_calle import construir
                self.objeto = VistasRecamara(guion_local, self.escala, self.semilla, constructor=construir)
            elif self.constructor == "muebles_sala":
                from muebles_sala import construir
                self.objeto = VistasRecamara(guion_local, self.escala, self.semilla, constructor=construir)
            elif self.constructor == "materiales":
                from materiales import construir, peso
                self.objeto = VistasRecamara(guion_local, self.escala, self.semilla, constructor=construir, pesos=peso)
            elif self.constructor == "muebles_salon":
                from muebles_salon import construir, peso
                self.objeto = VistasRecamara(guion_local, self.escala, self.semilla, constructor=construir, pesos=peso)
            elif self.constructor == "muebles_estacion":
                from muebles_estacion import construir, peso
                self.objeto = VistasRecamara(guion_local, self.escala, self.semilla, constructor=construir, pesos=peso)
            elif self.constructor == "muebles_tiendita":
                from muebles_tiendita import construir, peso
                self.objeto = VistasRecamara(guion_local, self.escala, self.semilla, constructor=construir, pesos=peso)
            elif self.constructor == "utiles_escolares":
                from utiles_escolares import construir, peso
                self.objeto = VistasRecamara(guion_local, self.escala, self.semilla, constructor=construir, pesos=peso)
            elif self.constructor == "lavanderia":
                from lavanderia import construir, peso
                self.objeto = VistasRecamara(guion_local, self.escala, self.semilla, constructor=construir, pesos=peso)
            elif self.constructor == "referencias_estudiadas":
                from referencias_estudiadas import construir, peso
                self.objeto = VistasRecamara(guion_local, self.escala, self.semilla, constructor=construir, pesos=peso)
                if self.parametros.get("banda_pareja") == 2:
                    from banda_medida import DibujoConBanda
                    self.objeto = DibujoConBanda(self.objeto, self.parametros)
            else:
                self.objeto = VistasRecamara(guion_local, self.escala, self.semilla)
        elif self.constructor == "perfil_revolucion":
            self.ex = cargar_modulo("examen_perfil", NIVEL / "revolucion" / "examen.py")
            limpio, self.piezas, _, self.perfiles = director.leer_guion(self.plano)
            if len(self.piezas) != 1 or len(self.perfiles) != 1:
                raise ValueError("Este constructor del catálogo admite una sola pieza de revolución.")
            self.camara = limpio["camara"]
        else:
            raise ValueError(f"Constructor de catálogo desconocido: {self.constructor}")

    def camino(self):
        if self.vuelta_alta_unica:
            for i in range(16):
                yield "vuelta desde arriba", self.giro + i * 22.5, self.alturas[2]
            yield "regreso desde arriba", self.giro + 360, self.alturas[2]
            return
        ruta = td.camino_vuelta(v0=self.giro, alto_bajo=self.alturas[1], alto_alto=self.alturas[2],
                               cenital=self.altura_final or max(self.alturas[2], 85.0), paso=self.paso_vuelta)
        fase_anterior = None
        for fase, giro, altura in ruta:
            if fase == "subiendo" and fase_anterior != fase:
                yield "regreso a la altura", self.giro + 360, self.alturas[1]
            if fase == "hasta arriba" and fase_anterior != fase:
                giro_alto = next(g for f, g, _ in ruta if f == "vuelta desde arriba")
                yield "regreso desde arriba", giro_alto + 360, self.alturas[2]
                if self.altura_final is None:
                    return
            yield fase, giro, altura
            fase_anterior = fase

    def tomar(self, giro, altura, intro=False):
        # Se reducen las vueltas al mismo azimut para que el cierre sea reproducible.
        giro = round(giro % 360, 9)
        captura = {}
        ajustar = self.pincel.ajustar_dibujo

        def ajustar_y_medir(dibujo, plan, lado):
            ajustar(dibujo, plan, lado)
            captura["trazos"] = dibujo

        def dibujar_y_ajustar(plan, lado, semilla):
            dibujo, cuenta = dibujar(plan, lado, semilla)
            ajustar_y_medir(dibujo, plan, lado)
            return dibujo, cuenta

        with patch.object(td.e3, "pintar", pintar_trazos):
            if self.constructor in ("balon_paneles", "libro_calcomanias"):
                dibujar = self.taller.dibujar
                atributos = dict(RADIO=self.radio, SEMILLA=self.semilla) if self.constructor == "balon_paneles" else {}
                with (patch.object(v, "planear", side_effect=lambda t, g, s, p: self.pincel.planear_escena(t, g, s)),
                      patch.object(self.taller, "dibujar", side_effect=dibujar_y_ajustar),
                      patch.multiple(self.ex, **atributos) if atributos else nullcontext()):
                    imagen, datos, prefacio, retorno = self.objeto.imagen(giro, altura, prefacio=intro)
            elif self.constructor == "piezas_t25":
                with patch.object(self.pincel, "ajustar_dibujo", side_effect=ajustar_y_medir):
                    imagen, datos, prefacio, retorno = self.objeto.dibujar(giro, altura, self.taller, self.pincel, prefacio=intro)
                retorno = (retorno, datos["lado_px"], None)
            elif self.constructor in ("cubierto", "cepillo_flexible", "ensamble_catalogo"):
                imagen, datos, prefacio, retorno, captura = self.objeto.dibujar(
                    giro, altura, self.taller, self.pincel, prefacio=intro)
            elif self.constructor in CONSTRUCTORES_LINEA_V2:
                imagen, datos, prefacio, retorno, captura = self.objeto.dibujar(giro, altura, self.taller, self.pincel)
            else:
                imagen, datos, prefacio, retorno, captura = self.tomar_perfil(altura, intro)
        contorno = [d for d in captura["trazos"] if d["tipo"] == "contorno"]
        naturalidad = cm.normalizar(cm.a_tiempo(contorno)) if contorno else []
        for campo in ("muestras", "desacuerdos"):
            if isinstance(datos[campo], dict):
                datos[campo + "_por_dominio"] = datos[campo]
                datos[campo] = sum(datos[campo].values())
        return imagen, datos, prefacio, retorno, naturalidad

    def tomar_perfil(self, altura, intro):
        # El perfil gira alrededor de su propio eje. A una altura dada, cualquier azimut da la misma vista.
        r = motor_3d.dibujar_vista(self.piezas, self.perfiles, dict(self.camara, altura=altura),
                                   v.LADO, self.taller, self.pincel, self.semilla)
        with patch.object(self.ex.director, "pintar", director.pintar):
            datos = self.ex.medir(r)
        datos["muestras"] = datos["comparaciones"]
        imagen = director.pintar(r)
        puntos = np.concatenate([l.P for _, lineas in r["grupos"] for l in lineas if l.tipo == "contorno"])
        total = td._tiempo_total(r["dibujo"])
        prefacio = [director.pintar(r, hasta_ms=total * j / 30) for j in range(1, 31)] if intro else []
        return imagen, datos, prefacio, (puntos, r["ancho"], None), dict(trazos=r["dibujo"])


def generar(guion, salida, solo_hoja):
    vistas = Vistas(guion)
    cache, dibujos = {}, {}

    def tomar(giro, altura, intro=False):
        angulo = 0. if vistas.constructor == "perfil_revolucion" else round(giro % 360, 9)
        clave = (angulo, altura)
        if clave not in cache or intro:
            imagen, datos, prefacio, retorno, trazos = vistas.tomar(giro, altura, intro)
            cache[clave] = imagen, datos, retorno, prefacio
            if trazos:
                dibujos[clave] = trazos
        imagen, datos, retorno, prefacio = cache[clave]
        return imagen, dict(datos, giro=giro, altura=altura), retorno, prefacio

    def titulo(d):
        return f"Giro {d['giro'] % 360:g}°  ·  Altura {d['altura']:.1f}°"

    def guardar_hoja(nombre, imagenes, titulos, columnas, tamaño):
        ruta = salida / nombre
        v.hoja(ruta, imagenes, titulos, columnas, tamaño)
        if vistas.constructor in ("muebles_sala", "materiales", "muebles_salon", "muebles_estacion",
                                   "muebles_tiendita", "utiles_escolares", "lavanderia", "referencias_estudiadas"):
            with Image.open(ruta) as hoja:
                gris = hoja.convert("L")
            gris.save(ruta)

    imagenes, hoja = [], []
    for altura in vistas.alturas:
        for paso in range(8):
            imagen, datos, _, _ = tomar(vistas.giro + 45 * paso, altura)
            imagenes.append(imagen)
            hoja.append(datos)
    guardar_hoja("hoja_vistas.png", imagenes, [titulo(d) for d in hoja], 8, 236)
    print(f"{vistas.nombre}: 24 vistas listas.", flush=True)
    if solo_hoja:
        v.guardar(salida / "prueba_hoja.json", dict(guion=guion, hoja=hoja))
        return True

    imagenes, cuadros, inicios, retornos = [], [], {}, {}
    for i, (fase, giro, altura) in enumerate(vistas.camino()):
        imagen, datos, regreso, intro = tomar(giro, altura, intro=(i == 0))
        if i == 0:
            prefacio = intro
        if fase.startswith("vuelta"):
            inicios.setdefault(altura, (imagen, regreso))
        if fase.startswith("regreso"):
            primera, (puntos, lado, visibles) = inicios[altura]
            otros, _, otros_visibles = regreso
            retornos[fase] = dict(error_pct=float(100 * np.linalg.norm(puntos - otros, axis=1).max() / lado),
                                  misma_visibilidad=bool(np.array_equal(visibles, otros_visibles)),
                                  imagen_identica=ImageChops.difference(primera, imagen).getbbox() is None)
        imagenes.append(imagen)
        cuadros.append(dict(datos, cuadro=i, fase=fase))
        if i % 36 == 0:
            print(f"{vistas.nombre}: dibujo {i} de la vuelta.", flush=True)
    seleccion = np.linspace(0, len(cuadros) - 1, 12, dtype=int)
    guardar_hoja("tira.png", [imagenes[i] for i in seleccion], [titulo(cuadros[i]) for i in seleccion], 4, 245)
    formato = exportar(salida, prefacio + imagenes + [imagenes[-1]] * vistas.fps, vistas.fps)
    todas = hoja + cuadros
    resumen = dict(vistas_hoja=len(hoja), vistas_vuelta=len(cuadros), vistas_distintas=len(cache),
                   muestras=sum(d["muestras"] for _, d, _, _ in cache.values()),
                   desacuerdos=sum(d["desacuerdos"] for _, d, _, _ in cache.values()),
                   peor_forma_media_pct=max(d["forma_media_pct"] for d in todas), retorno=retornos,
                   trazos=sum(d["trazos"] for d in todas), de_la_mano=sum(d["por_la_mano"] for d in todas),
                   video=formato)
    # Los dibujos exportados ya no se necesitan al cargar el control humano.
    cache.clear()
    imagenes.clear()
    inicios.clear()
    del imagen, regreso, primera, prefacio, intro
    diagnosticos = diagnostico(list(dibujos.values()), guion["nombre"], "mano")
    cierres_esperados = 1 if vistas.vuelta_alta_unica else 2
    pruebas = dict(forma=resumen["peor_forma_media_pct"] <= CRITERIOS["error_forma_pct"],
                   visibilidad=0 < resumen["muestras"] and resumen["desacuerdos"] == 0,
                   cierre=len(retornos) == cierres_esperados and all(r["error_pct"] <= CRITERIOS["error_cierre_pct"]
                                                     and r["misma_visibilidad"] and r["imagen_identica"]
                                                     for r in retornos.values()),
                   video=formato["valido"], naturalidad_medida=diagnosticos["naturalidad"]["total"] is not None)
    if vistas.altura_final is not None and cuadros[-1].get("centro_fondo_visible") is not None:
        muestra = [d for d in cuadros if d["fase"] == "vuelta a la altura"]
        resumen["centro_fondo_visible_al_inicio"] = any(d["centro_fondo_visible"] for d in muestra)
        resumen["centro_fondo_visible_al_final"] = cuadros[-1]["centro_fondo_visible"]
        pruebas["fondo_oculto_a_la_altura_y_visible_desde_arriba"] = (
            not resumen["centro_fondo_visible_al_inicio"] and resumen["centro_fondo_visible_al_final"])
    estados = {p: "APROBADA" if pasa else "FALLIDA" for p, pasa in pruebas.items()}
    estados["revision_externa"] = "NO EJECUTADA"
    geometria = (vistas.objeto.medidas if vistas.constructor in
                 ("cubierto", "cepillo_flexible", "ensamble_catalogo", *CONSTRUCTORES_LINEA_V2) else {})
    v.guardar(salida / "examen.json", dict(guion=guion, mano=vistas.taller.mano, director="v6", criterios=CRITERIOS,
              pruebas=estados, resumen=resumen, geometria=geometria, diagnosticos=diagnosticos, hoja=hoja, vuelta=cuadros))
    print(json.dumps(dict(pruebas=estados, resumen=resumen, naturalidad=diagnosticos["naturalidad"]["total"]),
                     ensure_ascii=False), flush=True)
    return all(pruebas.values())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("guion", type=Path)
    ap.add_argument("--salida", type=Path)
    ap.add_argument("--solo-hoja", action="store_true")
    args = ap.parse_args()
    salida = args.salida or args.guion.parent
    salida.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(4)
    guion = json.loads(args.guion.read_text(encoding="utf-8"))
    with TemporaryDirectory(prefix=".trazo_", dir=salida.resolve()) as borrador:
        temporal = Path(borrador)
        completa = generar(guion, temporal, args.solo_hoja)
        for ruta in sorted(temporal.iterdir(), key=lambda p: p.name == "examen.json"):
            nombre = ruta.name
            if args.solo_hoja and nombre == "hoja_vistas.png" and (salida / "examen.json").is_file():
                nombre = "hoja_previa.png"
            ruta.replace(salida / nombre)
    if not completa:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
