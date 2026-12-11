"""Adaptador de la línea digital v2 al regenerador del catálogo."""
from pathlib import Path
import sys

import numpy as np

VOLUMEN = Path(__file__).resolve().parents[1] / "nivel_8_linea_limpia/volumen"
sys.path.insert(0, str(VOLUMEN))
from demostracion import Entintador, cocina, plano_fijo
from muebles_recamara import construir
from trazo_tinta_digital import Peso


def peso_recorte(nombre, linea, tamaño):
    etiqueta = linea.extra["nombre"]
    if nombre.startswith("bote_") and etiqueta == "junta_apoyo":
        return Peso(2.08, True, .16)
    detalle = etiqueta.startswith(("aro_", "junta_")) or (
        nombre.startswith("banca_") and etiqueta.startswith(("veta_", "reflejo_")))
    if nombre.startswith("columpio_cadena_"):
        return Peso(.98 if etiqueta.startswith("eslabon_") else 1.30, False, .20)
    return Peso(.93 if detalle else 1.65, detalle, .34)


class VistasRecamara:
    def __init__(self, guion, escala, semilla, constructor=construir, pesos=peso_recorte):
        self.escala, self.semilla = escala, semilla
        self.piezas, self.medidas = constructor(guion, escala)
        self.pesos = pesos
        self.vertices = np.vstack([p.vertices for p in self.piezas])
        self.opacas = [p for p in self.piezas if not getattr(p, "transparente", False)]
        self.transparentes = [p for p in self.piezas if getattr(p, "transparente", False)]

    def dibujar(self, giro, altura, taller, pincel):
        v = cocina.v
        vista = v.Vista(self.vertices, giro, altura)
        campo = np.degrees(2*np.arctan(v.LADO / (2*vista.escala)))
        plano = plano_fijo(vista.ojo*self.escala, vista.pivote*self.escala, float(campo), (v.LADO, v.LADO))
        plano["semilla"] = self.semilla
        artista = Entintador(taller, pincel)
        captura = {}

        def medir(datos, grupos, plan, dibujo, lado):
            forma = v.td.medir_forma(dibujo, [l for _, guias in grupos for l in guias], lado)
            datos.update(muestras=datos.pop("comparaciones"), forma_media_pct=forma["forma_media_pct"],
                         por_la_mano=sum(d["por_la_mano"] for d in dibujo), trazos=len(dibujo))
            captura["trazos"] = dibujo

        imagen, datos = artista.dibujar(self.opacas, plano, True, self.transparentes,
                                       escala=self.escala, pesos=self.pesos, capturar=medir)
        firma_visible = np.array([datos["guias"].get(p.pieza.nombre, 0) for p in self.piezas])
        return imagen, datos, [], (vista.proyectar(self.vertices), v.LADO, firma_visible), captura
