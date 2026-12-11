"""Planos nuevos de T57, con la lluvia y los efectos de línea del estudio."""
from dataclasses import replace
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parents[1]
EFECTOS = BASE/'nivel_14_efectos'
sys.path.insert(0, str(EFECTOS))

import escenas as e
from linea_v2 import Entintador, plano_fijo

FPS = 12
CUADRO = (1920, 1080)


def cargar_efecto(carpeta):
    spec = spec_from_file_location(f'efecto_{carpeta}', EFECTOS/carpeta/'generar.py')
    modulo = module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class Alero:
    def __init__(self, cuadro=CUADRO):
        self.lluvia = cargar_efecto('lluvia_calle')
        self.escena = self.lluvia.Escena()
        self.general = self.escena.plano
        ojo = self.general['ojo_inicio']
        self.escena.plano = plano_fijo(ojo, [1000, 2345, 2350], 20, cuadro)
        self.escena.plano['semilla'] = self.general['semilla']
        vista = self.lluvia.calle.cocina.Vista(self.escena.plano, 0, self.lluvia.ESCALA)
        pendientes = []
        for grupos in self.escena.lluvia(3.5):
            p = vista.proyectar(np.vstack([g.puntos for g in grupos])).reshape(-1, 2, 2)
            pendientes.extend(p[:, 1, 0]-p[:, 0, 0])
        # Después del espejo, la punta inferior debe ir a la derecha de la superior.
        if float(np.median(pendientes)) <= 0:
            raise ValueError('La lluvia no conserva el sentido de pantalla establecido.')
        self.mediana_inclinacion = float(np.median(pendientes))

    def dibujar(self, i):
        foto = self.escena.dibujar(i)
        return foto.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    def medidas(self):
        a = self.escena.datos_seco
        registros = self.escena.registros
        comparaciones = a['comparaciones']+sum(d['comparaciones'] for d in registros)
        desacuerdos = a['desacuerdos']+sum(d['desacuerdos'] for d in registros)
        escurrimientos = sum(bool(d['guias'].get('lluvia_alero')) for d in registros)
        if desacuerdos or escurrimientos < len(registros)*.5:
            raise ValueError(dict(desacuerdos=desacuerdos, alero=escurrimientos))
        return dict(comparaciones=comparaciones, desacuerdos=desacuerdos,
                    dibujos_escurrimiento=escurrimientos, viento_hacia_derecha=True,
                    pendiente_mediana_px=self.mediana_inclinacion)


class Cocina:
    def __init__(self, cuadro=CUADRO):
        modelo = e.cocina()
        anterior = modelo.plano['servicios'][0]['taza']
        taza = e.grupo(modelo, 'taza_1')
        delta = np.array([-422.-anterior[0], modelo.plano['cubierta_y']-
                          min(p.vertices[:, 1].min() for p in taza)*e.ESCALA, 1065.-anterior[1]])
        self.taza = e.traslado(taza, delta)
        self.delta = delta/e.ESCALA
        self.agua, medir_agua = e.agua(cuadro)
        self.vapor, _ = e.vapor(cuadro)
        original, piezas, _ = self.agua(0)
        self.agua_medidas = medir_agua(4.5)
        self.agua_medidas.pop('datos')
        tablero = next(p for p in piezas if p.pieza.nombre == 'encimera_der')
        huella = np.vstack([p.vertices for p in self.taza])*e.ESCALA
        suelo, borde = tablero.vertices.min(0)*e.ESCALA, tablero.vertices.max(0)*e.ESCALA
        self.margen = float(np.min(np.minimum(huella.min(0)-suelo, borde-huella.max(0))[[0, 2]]))
        self.apoyo = float(abs(huella[:, 1].min()-borde[1]))
        if self.margen <= 0 or self.apoyo > 1e-7:
            raise ValueError(dict(apoyo=self.apoyo, margen=self.margen))
        ojo = original['ojo_inicio']
        self.planos = [plano_fijo(ojo, [-663., 1063., 1073.], 42.5, cuadro),
                       plano_fijo(ojo, [-586., 1026., 1081.], 30, cuadro)]
        for plano in self.planos:
            plano['mueble_xz'] = original['mueble_xz']
            plano['semilla'] = original['semilla']
        self.mano = Entintador()

    def vapor_continuo(self, t):
        # Cada grupo sale de la misma taza. El siguiente grupo comienza antes de que acabe el anterior.
        guias = []
        for ciclo in range(-1, int(t/3.18)+1):
            fase = t+.21-3.18*ciclo
            if not 0. <= fase < 4.02:
                continue
            _, _, extras = self.vapor(fase)
            for extra in extras[1:]:
                guias.extend(replace(g, puntos=g.puntos+self.delta, nombre=f'{ciclo}_{g.nombre}')
                             for g in extra.trazos)
        return guias

    def dibujar(self, toma, i):
        t = i/FPS
        _, piezas, extras = self.agua(t)
        _, _, vapor_base = self.vapor(0)
        te = [replace(g, puntos=g.puntos+self.delta) for g in vapor_base[0].trazos]
        vapor = self.vapor_continuo(t)
        efectos = [*extras, e.Lineas('te_superficie', te)]
        if vapor:
            efectos.append(e.Lineas('efecto_vapor', vapor))
        plano = self.planos[toma]
        foto, datos = self.mano.dibujar([*piezas, *self.taza], plano, True, efectos,
                                       escala=e.ESCALA, pesos=e.pesos)
        return foto, {k: datos[k] for k in ('guias', 'comparaciones', 'desacuerdos')}


class Recamara:
    def __init__(self, dibujo_inicial, cuadro=CUADRO):
        self.vela = cargar_efecto('vela')
        self.escena = self.vela.Escena(cuadro)
        self.escena.plan.update(plano_fijo([910, 1400, -1690], [-252, 1252, 1480], 49, cuadro),
                                semilla=self.escena.plan['semilla'])
        self.mano = Entintador()
        self.dibujo_inicial = dibujo_inicial

    def dibujar(self, i):
        t = (self.dibujo_inicial+i)/FPS
        trazos = []
        for j in range(8):
            bajo = 1194+(192*j-(825+47*(j%3))*t)%907
            alto = bajo+70+11*(j%3)
            y0, y1 = max(bajo, 1260), min(alto, 2014)
            if y0 >= y1:
                continue
            x = -1252+72*j-.19*(bajo-1260)
            puntos = [[x-.19*(y-bajo), y, 1829] for y in (y0, y1)]
            trazos.append(self.vela.linea(puntos, self.escena.escala, f'gota_ventana_{j}'))
        extras = [e.Lineas('lluvia_en_ventana', trazos)] if trazos else []
        foto, datos = self.escena.dibujar(self.mano, i, extras)
        return foto, {k: datos[k] for k in ('guias', 'comparaciones', 'desacuerdos')}
