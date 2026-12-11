"""Reencuadra y vuelve a entintar la escena del refrigerador de T39."""
from copy import copy
import importlib.util
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

from cocina_volumen import (GuíasDeCuarto, RADIOS_MUEBLES, colocar_refrigerador, cuarto, puntos_llave,
                            refrigerador, refrigerador_original, taza_redonda)
from construir_cocina import limites
from demostracion import AQUI, CATALOGO, ESCALA, PROYECTO, cocina, guardar, leer, plano_fijo
from ensambles import giro_y
from profundidad import Guia
from video_linea import ver_video


ORIGEN = PROYECTO / "nivel_10_escenas/cocina_refri"
spec = importlib.util.spec_from_file_location("escena_t39", ORIGEN / "generar.py")
t39 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t39)

CAMARA_GENERAL = ([2650, 2030, -4650], [-165, 740, 120], 45)
CAMARA_MEDIO = ([1950, 1450, -1330], [1190, 822, 880], 42)
CAMARA_INTERIOR = ([2200, 1210, -1330], [1090, 602, 933], 46)


def medir_llave(antes, despues, anterior, ajustado):
    marcas = puntos_llave(antes)
    medida = {}
    for nombre, escena in (("antes", antes), ("despues", despues)):
        cuello = next(p for p in escena.grupos["fregadero"][0] if p.pieza.nombre.endswith("llave_cuello"))
        xyz = cuello.vertices * escena.escala
        boca = xyz[np.isclose(xyz[:, 1], marcas[3, 1]) & (abs(xyz[:, 2]-marcas[3, 2]) < 26.)]
        eje_boca = .5*(boca.min(0)+boca.max(0))
        medida[nombre] = dict(alto_mm=float(xyz[:, 1].max()-marcas[0, 1]),
                              alcance_mm=float(marcas[0, 2]-eje_boca[2]),
                              despeje_mm=float(eje_boca[1]-marcas[0, 1]),
                              diametro_salida_mm=float(np.ptp(boca[:, 0])))
    for nombre, plano in (("camara_anterior", anterior), ("camara_nueva", ajustado)):
        vista = cocina.Vista(plano, 0, ESCALA)
        x, y = (vista.proyectar(marcas/ESCALA) * plano["cuadro"][0]/cocina.v.LADO).T
        medida[nombre] = dict(campo_grados=plano["campo_horizontal_grados"],
                              alto_px=float(abs(y[1]-y[0])), alcance_horizontal_px=float(abs(x[2]-x[0])),
                              relacion_proyectada=float(abs((y[1]-y[0])/(x[2]-x[0]))),
                              centro_fuera_de_eje_px=float(abs(x[0]-plano["cuadro"][0]/2)))
    if max(abs(medida["despues"][k]-v) for k, v in zip(("alto_mm", "alcance_mm", "despeje_mm"),
                                                        (378., 234., 184.), strict=True)) > .15:
        raise ValueError(f"La llave se aparta de las cotas de Delta: {medida['despues']}.")
    return medida


class Interior:
    def __init__(self, escena, nuevo):
        self.nuevo = nuevo
        self.escena = escena
        self.escala = escena.escala
        self.ubicacion = escena.plano["refrigerador_xz"]
        self.parametros = escena.cargar("refrigerador")["parametros"]
        self.otras_piezas = [p for p in escena.piezas if not p.pieza.nombre.startswith("refrigerador_")]
        self.fijas, self.cerrada, datos = self.cajas(0.)
        self.eje = np.asarray(datos["eje_mm"]) + [self.ubicacion[0], 0., self.ubicacion[1]]
        nombre = "entrepaño_vidrio_2" if nuevo else "frigo_entrepaño_2"
        receptor = next(p for p in self.fijas if p.pieza.nombre.endswith(nombre))
        soporte = limites([receptor], self.escala)
        sitio = np.asarray(self.ubicacion, dtype=float) + [35, -205.]
        if nuevo:
            taza, self.medidas_taza = taza_redonda(escena.cargar("taza_te"), "taza_interior", sitio,
                                                  soporte[1, 1], 30, self.escala)
        else:
            taza = escena.taza("taza_te", "taza_interior", sitio, soporte[1, 1], 30)
        self.taza = taza
        inferior, superior = limites(taza, self.escala)
        margen = np.minimum(inferior-soporte[0], soporte[1]-superior)[[0, 2]].min()
        self.apoyo = dict(error_mm=float(abs(inferior[1]-soporte[1, 1])), margen_tablero_mm=float(margen))
        if margen <= 0 or self.apoyo["error_mm"] > .01:
            raise ValueError(f"La taza queda fuera de su repisa: {self.apoyo}")

    def cajas(self, angulo):
        p = dict(self.parametros, apertura_enfriador_grados=angulo)
        if self.nuevo:
            fijas, puerta, datos = refrigerador(p, self.escala)
        else:
            piezas, datos = refrigerador_original(p, self.escala)
            puerta = [p for p in piezas if "refrigerador_"+p.pieza.nombre in t39.MOVILES]
            fijas = [p for p in piezas if "refrigerador_"+p.pieza.nombre not in t39.MOVILES]
            datos = datos["enfriador"]
        return (colocar_refrigerador(fijas, self.ubicacion, self.escala),
                colocar_refrigerador(puerta, self.ubicacion, self.escala), datos)

    def puerta(self, angulo):
        if angulo == 0:
            return self.cerrada
        eje = self.eje / self.escala
        rot = giro_y(angulo)

        def mover(puntos):
            return (puntos-eje) @ rot.T + eje

        resultado = []
        for p in self.cerrada:
            actual = copy(p)
            actual.vertices = mover(p.vertices)
            if isinstance(p, cocina.Caja):
                actual.pieza = copy(p.pieza)
                actual.pieza.base = mover(p.pieza.base)
                actual.pieza.giro += angulo
            else:
                actual.triangulos = mover(p.triangulos)
                def guias(vista, inicial=p):
                    ojo = copy(vista)
                    ojo.ojo = (vista.ojo-eje) @ rot + eje
                    return [Guia(mover(g.puntos), g.sub, g.nombre, g.cerrada) for g in inicial.guias(ojo)]
                actual.guias = guias
            resultado.append(actual)
        return resultado

    def cuadro(self, angulo, cocina_entera):
        otras = self.otras_piezas if cocina_entera else []
        return [*self.fijas, *self.taza, *self.puerta(angulo), *otras]

    def destellos(self, angulo):
        if not self.nuevo or t39.luz(angulo) < .38:
            return []
        x, z = self.ubicacion
        y = self.parametros["alto"]*.698 - 102.
        origen = np.array([x+70., y-13., z+self.parametros["fondo_caja"]/2-59.])
        paredes = [[[dx, -21., 0.], [dx*1.43, -43., -2.]] for dx in (-59., 59.)]
        paredes += [[[0., -21., -6.], [0., -47., -13.]]]
        return [GuíasDeCuarto("luz", [np.asarray(p)+origen for p in paredes], self.escala)]

    def revisar_barrido(self, apertura):
        static = [(p.pieza.nombre, p.vertices*self.escala) for p in [*self.fijas, *self.taza]]
        static += [(n, t39.esquinas(limites(p, self.escala)))
                   for n, (p, _) in self.escena.grupos.items() if n != "refrigerador"]
        muestras = 1 + int(np.ceil(apertura*4))
        vertices = [(p.pieza.nombre, p.vertices*self.escala) for p in self.cerrada]
        radio = max(np.linalg.norm((v-self.eje)[:, [0, 2]], axis=1).max() for _, v in vertices)
        menor = (np.inf, 0., "", "")
        for angulo in np.linspace(0., apertura, muestras):
            giro = giro_y(angulo)
            ejes = np.vstack((np.eye(2), giro[np.ix_([0, 2], [0, 2])].T))
            for nombre, p in vertices:
                rotada = (p-self.eje) @ giro.T + self.eje
                for fijo, q in static:
                    min_y = max(rotada[:, 1].min()-q[:, 1].max(), q[:, 1].min()-rotada[:, 1].max())
                    if min_y >= menor[0]:
                        continue
                    hueco = t39.holgura(rotada, q, ejes)
                    menor = min(menor, (hueco, float(angulo), nombre, fijo))
        cota = float(menor[0]-radio*np.radians(apertura/(2*(muestras-1))))
        return dict(muestras=muestras, holgura_mm=float(menor[0]), angulo_grados=menor[1],
                    piezas=[menor[2], menor[3]], cota_continua_mm=cota,
                    menor_punto_sobre_piso_mm=float(min(p[:, 1].min() for _, p in vertices)))


def planos_de_rodaje():
    guion = leer(ORIGEN / "planos.json")
    for plano, (ojo, mira, campo) in zip(guion["planos"], (CAMARA_GENERAL, CAMARA_MEDIO, CAMARA_INTERIOR),
                                        strict=True):
        plano.update(ojo=ojo, mira=mira, campo=campo)
    return guion


def tira_video(ruta, indices):
    indices = sorted(indices)
    filtro = "+".join(f"eq(n,{2*i})" for i in indices)
    datos = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(ruta), "-vf",
                                     f"select='{filtro}',scale=640:360:flags=lanczos", "-threads", "1",
                                     "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    tamaño = 640*360*3
    if len(datos) != tamaño*len(indices):
        raise ValueError("No se pudieron leer todos los cuadros de la tira.")
    hoja = Image.new("RGB", (1920, 2*398), "white")
    texto = ImageDraw.Draw(hoja)
    for j, i in enumerate(indices):
        imagen = Image.frombytes("RGB", (640, 360), datos[j*tamaño:(j+1)*tamaño])
        x, y = (j % 3)*640, (j // 3)*398
        hoja.paste(imagen, (x, y))
        texto.text((x+16, y+365), f"{i/12:.2f} s", fill="black", font=cocina.v.td._fuente(20))
    hoja.save(AQUI / "tira_refrigerador.png")


def rodar(entintador, interior, guion, previa=None):
    fps = guion["dibujos_por_segundo"]
    dibujos = guion["planos"][-1]["fin"]
    plano = interior.escena.plano
    ancho, alto = plano["cuadro"]
    apoyo = interior.apoyo
    barrido = interior.revisar_barrido(guion["apertura_grados"])
    if barrido["cota_continua_mm"] <= 0 or barrido["menor_punto_sobre_piso_mm"] <= 0.:
        raise ValueError(f"La comprobación continua de la puerta falló: {barrido}.")
    cuarto_entero = cuarto(plano, interior.escala)
    datos = []
    with TemporaryDirectory(dir=AQUI, prefix=".rodaje_") as temporal:
        ruta = Path(temporal) / "refrigerador_en_linea.mp4"
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ancho}x{alto}",
               "-r", str(fps), "-i", "pipe:0", "-an", "-vf", f"fps={2*fps}", "-c:v", "libx264", "-threads", "2",
               "-pix_fmt", "yuv420p", "-qp", "17", "-g", "1", "-movflags", "+faststart", str(ruta)]
        video = subprocess.Popen(cmd, stdin=subprocess.PIPE) if previa is None else None
        anterior = None
        try:
            for i in range(dibujos) if previa is None else previa:
                p = next(p for p in guion["planos"] if p["inicio"] <= i < p["fin"])
                angulo = t39.apertura(i, guion["apertura_grados"])
                fija = {**plano, **plano_fijo(p["ojo"], p["mira"], p["campo"], (ancho, alto))}
                clave = (p["inicio"], angulo)
                if clave != anterior:
                    piezas = interior.cuadro(angulo, cocina_entera=True)
                    extras = [cuarto_entero, *interior.destellos(angulo)]
                    imagen, medidas = entintador.dibujar(piezas, fija, True, extras)
                    anterior = clave
                if video:
                    video.stdin.write(imagen.tobytes())
                else:
                    imagen.save(AQUI / f"previa_cuadro_{i:02}.png")
                datos.append(dict(i=i, plano=p["nombre"], apertura=angulo, calculado=medidas))
                print(f"Cuadro {i+1:02}/{dibujos} · {p['nombre']} · {angulo:.2f} grados", flush=True)
        finally:
            if video:
                video.stdin.close()
                if video.wait() != 0:
                    raise RuntimeError("FFmpeg no terminó de escribir el video.")
        resumen = dict(taza_apoyada=apoyo, puerta=barrido, radios_mobiliario_mm=RADIOS_MUEBLES,
                       taza=interior.medidas_taza, comparaciones=sum(d["calculado"]["comparaciones"] for d in datos),
                       desacuerdos=sum(d["calculado"]["desacuerdos"] for d in datos))
        visible = [any(t["pieza"].startswith("taza_interior") for t in d["calculado"]["trazos"]) for d in datos]
        resumen["taza_visible_por_plano"] = {p["nombre"]: sum(v for v, d in zip(visible, datos, strict=True)
                                                               if d["plano"] == p["nombre"])
                                             for p in guion["planos"]}
        if previa is None:
            try:
                corte_medio, corte_final = (p["inicio"] for p in guion["planos"][1:])
                if any(visible[:corte_medio]) or not all(visible[corte_final:]) or not any(visible[corte_medio:corte_final]):
                    raise ValueError("La taza debe aparecer al abrir la puerta y leerse en el plano final.")
                resumen["formato"] = ver_video(ruta, ancho, alto, 2*fps, dibujos)
                tira_video(ruta, [0, 12, 19, 26, 27, 37])
            except Exception:
                ruta.replace(AQUI / ".refrigerador_pendiente.mp4")
                guardar(AQUI / ".medidas_pendientes.json", dict(resumen=resumen, guion=guion, cuadros=datos))
                raise
            ruta.replace(AQUI / ruta.name)
        guardar(AQUI / ("medidas_escena.json" if previa is None else "medidas_previa.json"),
                dict(resumen=resumen, guion=guion, cuadros=datos))
    print(resumen, flush=True)
