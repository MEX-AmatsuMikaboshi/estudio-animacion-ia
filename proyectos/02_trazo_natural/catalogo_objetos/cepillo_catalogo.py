"""Adaptación del cepillo de T32 a las vistas y medidas en milímetros de T31."""
import importlib.util
from pathlib import Path

import numpy as np


RUTA = Path(__file__).resolve().parents[1] / "nivel_5_movimiento" / "interacciones" / "generar.py"
spec = importlib.util.spec_from_file_location("cepillo_t32", RUTA)
t32 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t32)


class CepilloCatalogo:
    def __init__(self, guion_parametros, semilla):
        p = guion_parametros
        en_cm = {k: (np.asarray(p[k], dtype=float) / 10).tolist()
                 for k in ("perfil_longitudinal", "raices", "largos", "radio_cerda")}
        self.modelo = t32.c.Cepillo({"parametros": en_cm})
        self.pose = self.modelo.recto()
        self.semilla = semilla
        self.vertices = np.vstack((self.modelo.vertices, self.pose.cerdas[:, -1]))
        self.medidas = dict(largo_cuerpo_mm=float(np.ptp(self.modelo.vertices[:, 0]) * 10),
                            ancho_cabezal_mm=float(np.ptp(self.modelo.vertices[:, 2]) * 10),
                            cerdas=len(self.modelo.largos), largo_cerda_mm=[min(p["largos"]), max(p["largos"])],
                            diametro_cerda_mm=2 * p["radio_cerda"])

    def dibujar(self, giro, altura, taller, pincel, prefacio=False):
        vista = t32.v.Vista(self.vertices, giro, altura)
        dibujante = t32.Dibujo(self.modelo, self.semilla, taller, pincel)
        imagen, resultado, _, entrada, trazos = dibujante.escena(self.pose, vista, prefacio=prefacio)
        forma = resultado["forma"]["cepillo"]
        datos = dict(resultado["tinta"], forma_media_pct=forma["media_pct"],
                     muestras=resultado["visibilidad"], desacuerdos=resultado["desacuerdos"],
                     cerdas_pintadas=resultado["cerdas_pintadas"], origen_tinta=resultado["origen_tinta"])
        retorno = vista.proyectar(self.vertices), resultado["lado_proyectado_px"], None
        return imagen, datos, entrada, retorno, dict(trazos=trazos)
