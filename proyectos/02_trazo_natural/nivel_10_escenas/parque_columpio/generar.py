"""Dibuja y mide en CPU el columpio, el poste y las hojas del parque."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy.integrate import solve_ivp


AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
ANTERIOR = AQUI.parent / "parque_viento"
spec = spec_from_file_location("parque_t51", ANTERIOR / "generar.py")
parque = module_from_spec(spec)
spec.loader.exec_module(parque)

from columpio.modelo import Columpio
from poste_luz.modelo import construir as construir_poste
from viento import separacion_cajas


ESCALA = parque.ESCALA
CUADRO = parque.CUADRO
FPS = 12
DIBUJOS = 79
CORTE = 18
COLUMPIO = (1070., 0., 2380.)
POSTE = (3220., 0., 1495.)
G = 9.81
FRENO = .68
INICIO_RAFAGA = .25
FIN_RAFAGA = 1.10


class Vaiven:
    def __init__(self, radio_mm):
        self.radio_m = radio_mm / 1000
        solucion = solve_ivp(self.derivada, (0., (DIBUJOS-1)/FPS), (0., 0.),
                             max_step=1/120, rtol=1e-9, atol=1e-11, dense_output=True)
        if not solucion.success:
            raise ValueError(solucion.message)
        self.estado = solucion.sol

    def derivada(self, t, estado):
        angulo, velocidad = estado
        fase = np.clip((t-INICIO_RAFAGA)/(FIN_RAFAGA-INICIO_RAFAGA), 0., 1.)
        empuje = 2.15 * np.sin(np.pi*fase)**2
        return velocidad, empuje - G/self.radio_m*np.sin(angulo) - 2*FRENO*velocidad


def peso(nombre, linea, tamanio):
    P = parque.calle.Peso
    etiqueta = linea.extra["nombre"]
    if nombre.startswith("columpio_cadena"):
        return P(1.24 if etiqueta.startswith("eslabon") else 1.52, False, .20)
    if nombre.startswith(("columpio_", "poste_")):
        detalle = etiqueta.startswith(("aro", "borde"))
        return P(.98 if detalle else 1.93, detalle, .24)
    return parque.peso(nombre, linea, tamanio)


class Escena:
    def __init__(self):
        piezas, self.extras, _, self.hojas, _ = parque.construir_escena()
        catalogo = parque.calle.cocina.CATALOGO
        guion = parque.calle.leer(catalogo / "columpio/guion.json")
        guion_poste = parque.calle.leer(catalogo / "poste_luz/guion.json")
        self.columpio = Columpio(guion["parametros"], ESCALA, COLUMPIO)
        self.vaiven = Vaiven(self.columpio.radio_giro)
        self.marco = self.columpio.marco()
        self.poste, _ = construir_poste(guion_poste, ESCALA, POSTE)
        self.fijas = [*piezas, *self.marco, *self.poste]
        self.entintador = parque.calle.Entintador()
        self.planos = (
            parque.plano_fijo([3900, 1650, -5850], [560, 1590, 1580], 54, CUADRO),
            parque.plano_fijo([4980, 1250, -2930], [830, 1170, 2270], 30, CUADRO),
        )
        self.datos = []

    def medir(self):
        tiempos = np.arange(round((DIBUJOS-1)/FPS*240)+1) / 240
        angulos, velocidades = self.vaiven.estado(tiempos)
        exteriores = [p for p in self.fijas if p.pieza.nombre.startswith(("banca_", "bote_", "poste_"))]
        exteriores = [parque.calle.limites([p], ESCALA) for p in exteriores]
        copa = [p for p in self.fijas if p.pieza.nombre.startswith("arbol_")]
        caja_arbol = parque.calle.limites(copa, ESCALA)
        caja_marco = parque.calle.limites(self.marco, ESCALA)
        caja_poste = parque.calle.limites(self.poste, ESCALA)
        patas = [parque.calle.limites([p], ESCALA) for p in self.marco if "pata" in p.pieza.nombre]
        suelo = np.inf
        separacion = separacion_cajas(caja_marco, caja_arbol)
        separacion_hojas = np.inf
        separacion_copa = np.inf
        error_longitud = 0.
        a0, b0 = self.columpio.uniones(0.)
        referencia = np.linalg.norm(a0-b0, axis=1)
        for t, angulo in zip(tiempos, angulos, strict=True):
            a, b = self.columpio.uniones(angulo)
            error_longitud = max(error_longitud, float(np.abs(np.linalg.norm(a-b, axis=1)-referencia).max()))
            caja_asiento = parque.calle.limites([self.columpio.asiento(angulo)], ESCALA)
            caja_cadenas = np.array([np.minimum(a.min(0), b.min(0))-11, np.maximum(a.max(0), b.max(0))+11])
            caja_movil = np.array([np.minimum(caja_asiento[0], caja_cadenas[0]), np.maximum(caja_asiento[1], caja_cadenas[1])])
            suelo = min(suelo, float(caja_asiento[0, 1]))
            separacion = min(separacion, *(separacion_cajas(caja_movil, caja) for caja in [*patas, *exteriores, caja_arbol]))
            cajas_hojas = []
            for hoja in self.hojas:
                puntos = hoja.pose(t).reshape(-1, 3)
                caja = np.array([puntos.min(0), puntos.max(0)])
                cajas_hojas.append(caja)
                separacion_hojas = min(separacion_hojas, *(separacion_cajas(caja, otro) for otro in
                                                          [caja_marco, caja_movil, *exteriores]))
                separacion_copa = min(separacion_copa, float((puntos@hoja.normal-hoja.plano).min()))
                if caja[0, 1] < -1e-7:
                    raise ValueError("Una hoja cruza el suelo.")
            separacion_hojas = min(separacion_hojas, separacion_cajas(*cajas_hojas))
        separacion = min(separacion, *(separacion_cajas(caja_marco, caja) for caja in exteriores),
                         separacion_cajas(caja_poste, caja_arbol))
        tension_peso = np.cos(angulos) + self.vaiven.radio_m * velocidades**2 / G
        velocidad_signo = np.sign(velocidades)
        indices = np.where((velocidad_signo[1:]*velocidad_signo[:-1] < 0) & (tiempos[1:] > FIN_RAFAGA))[0]+1
        picos = np.abs(np.degrees(angulos[indices]))
        apoyos = dict(patas=[float(c[0, 1]) for c in patas], poste=float(caja_poste[0, 1]))
        if (min(suelo, separacion, separacion_hojas, tension_peso.min()) <= 0 or separacion_copa < -1e-7
                or error_longitud > 1e-8 or max(abs(x) for x in [*apoyos["patas"], apoyos["poste"]]) > 1e-8
                or len(picos) < 3 or np.any(np.diff(picos) >= 0) or picos[-1] >= 1.):
            raise ValueError(f"Criterios de movimiento o apoyos fuera de rango: {suelo}, {separacion}, {separacion_hojas}, {picos}, {apoyos}.")
        return dict(instantes=len(tiempos), frecuencia_hz=240, cruces_en_volumenes_auditados=0,
                    radio_giro_mm=self.columpio.radio_giro, piso_asiento_min_mm=suelo,
                    holgura_min_mm=separacion, holgura_hojas_min_mm=separacion_hojas, salida_copa_min_mm=separacion_copa,
                    apoyos_mm=apoyos, largo_cadenas_mm=referencia.tolist(), error_largo_mm=error_longitud,
                    tension_min_fraccion_peso=float(tension_peso.min()), picos_grados=picos.tolist(),
                    tiempos_picos_s=tiempos[indices].tolist(), angulo_final_grados=float(np.degrees(angulos[-1])),
                    duracion_s=DIBUJOS/FPS, hojas=[dict(salida_s=h.inicio, llegada_s=h.aterrizaje) for h in self.hojas])

    def dibujar(self, i):
        t = i/FPS
        toma = int(i >= CORTE)
        plano = dict(self.planos[toma], semilla=5461)
        hojas = [parque.hoja_entintada(h, t) for h in self.hojas]
        angulo, _ = self.vaiven.estado(t)
        movil = self.columpio.movil(angulo)
        imagen, datos = self.entintador.dibujar([*self.fijas, *movil, *hojas], plano, True,
                                               self.extras, escala=ESCALA, pesos=peso)
        if not datos["comparaciones"] or datos["desacuerdos"] or not datos["guias"].get("columpio_asiento"):
            raise ValueError(f"Falla de visibilidad en el dibujo {i}: {datos['desacuerdos']}.")
        datos.pop("trazos")
        self.datos.append(dict(dibujo=i, toma=toma, angulo_grados=float(np.degrees(angulo)), **datos))
        return imagen


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modo = cli.add_mutually_exclusive_group()
    modo.add_argument("--previa", nargs="+", type=int)
    modo.add_argument("--medir", action="store_true")
    args = cli.parse_args()
    parque.calle.cocina.torch.set_num_threads(2)
    escena = Escena()
    if args.previa:
        for i in args.previa:
            if not 0 <= i < DIBUJOS:
                cli.error(f"Dibujo fuera de rango: {i}.")
            escena.dibujar(i).save(AQUI / f".previa_{i:02}.png")
        return
    datos = escena.medir()
    if args.medir:
        print(datos, flush=True)
        return
    with TemporaryDirectory(dir=AQUI, prefix=".render_") as temporal:
        salida = Path(temporal)
        ruta = salida / "parque_columpio.mp4"

        def cuadro(i):
            imagen = escena.dibujar(i)
            if i == 15:
                imagen.save(salida / "parque.png")
            if i % 12 == 0:
                print(f"Columpio: dibujo {i} de {DIBUJOS}.", flush=True)
            return imagen

        parque.codificar(ruta, CUADRO, DIBUJOS, FPS, cuadro)
        datos.update(video=parque.ver_video(ruta, *CUADRO, FPS*2, DIBUJOS), cuadros=escena.datos,
                     comparaciones=sum(d["comparaciones"] for d in escena.datos),
                     desacuerdos=sum(d["desacuerdos"] for d in escena.datos))
        parque.tira(salida / "tira.png", ruta, [0, 12, 17, 20, 29, 39, 58, 78], FPS)
        parque.calle.guardar(salida / "medidas.json", datos)
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)
    print(datos["comparaciones"], datos["desacuerdos"], flush=True)


if __name__ == "__main__":
    main()
