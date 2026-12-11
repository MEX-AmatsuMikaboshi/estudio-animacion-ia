"""Pincel de prueba para las puntas visibles de una caja sola."""
import numpy as np

from trazo_director_v4 import Pincel
from trazo_uniones import curva_suave


class PincelAristas(Pincel):
    """Acota cuánto puede quedarse corta una guía de arista en una esquina."""

    def planear_escena(self, taller, grupos, semilla):
        self.caja_sola = len(grupos) == 1 and grupos[0][0].figura == "caja"
        return super().planear_escena(taller, grupos, semilla)

    def ajustar_dibujo(self, dibujo, plan, lado):
        super().ajustar_dibujo(dibujo, plan, lado)
        if not self.caja_sola:
            return
        por_arista = {}
        for trazo, dibujado in zip(plan, dibujo, strict=True):
            linea = trazo.linea
            if linea.tipo == "contorno" and linea.sub == "arista" and len(linea.P) == 2:
                por_arista.setdefault(linea.extra["vertices"], []).append((trazo, dibujado))

        margen = min(2., .01 * lado)
        for pares in por_arista.values():
            inicio, fin = pares[0][0].linea.P
            largo = np.linalg.norm(fin - inicio)
            if largo <= 2 * margen:
                continue
            eje = (fin - inicio) / largo
            principales = [t for t, _ in pares if not hasattr(t, "repaso_de")]
            if not principales:
                continue
            marcas = (np.concatenate([t.guia for t in principales]) - inicio) @ eje
            primero, ultimo = marcas.min(), marcas.max()
            falta_inicio = max(0., primero - margen)
            falta_fin = max(0., largo - ultimo - margen)
            alcance = min((ultimo - primero) / 2, max(12., 2 * falta_inicio, 2 * falta_fin))
            if alcance <= 0 or (falta_inicio == 0 and falta_fin == 0):
                continue
            # Mueve junta la guía y la tinta. Así la mano conserva la variación y el tiempo del trazo original.
            for trazo, dibujado in pares:
                for puntos in (trazo.guia, dibujado["xy_t"][:, :2]):
                    s = (puntos - inicio) @ eje
                    peso_inicio = curva_suave(1 - (s - primero) / alcance)
                    peso_fin = curva_suave(1 - (ultimo - s) / alcance)
                    puntos += (falta_fin * peso_fin - falta_inicio * peso_inicio)[:, None] * eje
