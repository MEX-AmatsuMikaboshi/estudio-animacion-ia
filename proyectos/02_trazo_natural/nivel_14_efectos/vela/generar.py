"""T56. Anima la vela y el paño de la recámara dibujando guías en 3D."""
import argparse
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parents[1]
LUGARES = BASE / 'nivel_11_materiales/lugares'
sys.path[:0] = [str(AQUI.parent), str(BASE/'catalogo_objetos'), str(LUGARES)]

from escenas import Lineas
from apoyos_t52 import tira_guion
from ensambles import curva
from linea_v2 import Entintador, codificar, guardar, leer, plano_fijo, ver_video, extraer, cocina
from materiales import peso_material
from tela import Tela, cruces_de_tela, dobladillo
from telas_lugares import auditar, pared_trasera
from trazo_tinta_digital import Peso
from vela.modelo import construir

FPS = 12
CUADRO = (1920, 1080)
DIBUJOS = 78
TIRA = (1, 17, 27, 33, 37, 44, 55, 74)
VIENTO = 1.45
APAGA = 2.83
HUMO = 2.96


def suave(x):
    u = np.clip(x, 0, 1)
    return u*u*(3-2*u)


def soplo(t):
    return suave((t-VIENTO)/.76)*(1-suave((t-2.92)/1.46))


def linea(p, escala, nombre, cerrar=False):
    return curva(np.asarray(p)/escala, nombre, cerrar, 'arista')


class Escena:
    def __init__(self, cuadro):
        spec = spec_from_file_location('lugares_t46', LUGARES/'generar.py')
        lugares = module_from_spec(spec)
        spec.loader.exec_module(lugares)
        cuarto, piezas, self.fondo, self.escala, peso, _ = lugares.recamara()
        self.reposo = piezas[-1].vertices.reshape(25, 25, 3)*self.escala
        self.presillas = [g for g in piezas[-1].detalles if g.nombre.startswith('presilla_')]
        # La vela ocupa el sitio de la lámpara en esta escena.
        self.piezas = [p for p in piezas[:-1] if not p.pieza.nombre.startswith('lampara_')]
        tablero = next(p for p in self.piezas if p.pieza.nombre == 'buro_cubierta')
        bajo, alto = tablero.vertices.min(0)*self.escala, tablero.vertices.max(0)*self.escala
        self.centro = np.array([343., alto[1], 1470.])
        guion = leer(BASE/'catalogo_objetos/vela/guion.json')['parametros']
        vela, self.apoyo = construir(guion, self.escala, self.centro)
        self.mecha = np.array(self.apoyo['punta_mecha_mm'])
        r = guion['diametro_plato']/2
        self.apoyo['margen_al_canto_buro_mm'] = float(np.min(np.minimum(
            self.centro[[0, 2]]-bajo[[0, 2]], alto[[0, 2]]-self.centro[[0, 2]]))-r)
        self.apoyo['error_plato_buro_mm'] = float(abs(self.apoyo['apoyo_plato_mm']-alto[1]))
        self.vela = vela
        self.plan = plano_fijo([980, 1090, -1690], [235, 834, 1525], 24.5, cuadro)
        self.plan['semilla'] = 5650
        self.peso_base = peso_material(peso)
        self.u, self.v = np.meshgrid(np.linspace(0, 1, 25), np.linspace(0, 1, 25))
        self.obstaculos = [*self.piezas, *self.vela, pared_trasera(cuarto['pared_z'], 1600, self.escala)]

    def cortina(self, t):
        u, v = self.u, self.v
        pulso = soplo(t-.24*v)
        nueva = self.reposo.copy()
        nueva[:, :, 0] += v**2*76*pulso
        nueva[:, :, 1] += v**2*25*pulso*(.79+.21*np.sin(8*u-3*t))
        nueva[:, :, 2] -= v**1.6*pulso*(58+19*np.sin(8*u-4*t+4*v))
        return nueva

    def paño(self, malla):
        guias = [dobladillo(malla, self.escala, .32), *self.presillas]
        guias += [linea(malla[inicio:-2, c], self.escala, f'pliegue_tela_{c}')
                  for c, inicio in ((3, 1), (6, 4), (10, 2), (14, 5), (18, 1), (21, 3))]
        return Tela('cortina', malla, guias, self.escala)

    def efecto(self, t):
        if t < APAGA:
            s = np.linspace(0, 1, 41)
            pulso = soplo(t-.29)
            se_apaga = suave((t-2.54)/(APAGA-2.54))
            altura = (27+3.2*np.sin(13*t)+1.9*np.sin(25*t+.6)+8*pulso)*(1-.94*se_apaga)
            ancho = (7.3+2*pulso)*(1-.82*se_apaga)
            giro = 2.4*np.sin(10*t)+30*pulso+13*se_apaga
            eje = giro*s**1.7 + 2.2*np.sin(5*s+t*8)*s*(1-s)
            radio = ancho*np.sin(np.pi*s)**.86*(1-.39*s)
            izq = np.column_stack((eje-radio, s*altura, -.12*s*giro))
            der = np.column_stack((eje+radio*(.86+.22*np.sin(8*s+t*8)), s*altura, -.12*s*giro))
            exterior = np.concatenate((izq, der[-2:0:-1]), axis=0)+self.mecha
            guias = [linea(exterior, self.escala, 'contorno_llama', True)]
            w = s[8:23]
            interior = np.column_stack((giro*w**1.7-1.35, w*altura, -.12*w*giro-.9))+self.mecha
            if se_apaga < .65:
                guias.append(linea(interior, self.escala, 'lengua_llama'))
            return ('llama', guias, float(giro), float(altura))
        if HUMO <= t < 5.95:
            edad = t-HUMO
            alto = min(180., 37+78*edad)
            inicio = .62*suave((edad-1.03)/1.91)
            fin = 1-.19*suave((edad-1.64)/1.27)
            s = np.linspace(inicio, fin, 75)
            x = (62*s+23*s*np.sin(9*s-5*t)+11*s*np.sin(17*s-2.3*t))
            y = alto*s + 4*s*np.sin(8*s+t*2)
            z = -15*s-9*s*np.cos(8*s-4*t)
            principal = np.column_stack((x, y, z))+self.mecha
            segmentos = [(0, len(s))] if edad < 1.56 else [(0, 32), (38, 57), (64, len(s))]
            guias = [linea(principal[a:b], self.escala, f'hilo_{j}')
                      for j, (a, b) in enumerate(segmentos)]
            if .29 < edad < 1.69:
                tramo = principal[32:59]+np.column_stack((s[32:59]*8, s[32:59]*2.3, -s[32:59]))
                guias.append(linea(tramo, self.escala, 'eco_humo'))
            return ('humo', guias, float(x[-1]), float(y[-1]))
        return ('apagada', [], 0., 0.)

    def peso(self, nombre, linea, tamaño):
        guia = linea.extra['nombre']
        if nombre == 'efecto_llama':
            return Peso(1.66 if guia == 'contorno_llama' else .92, True, .46)
        if nombre == 'efecto_humo':
            return Peso(.58 if guia == 'eco_humo' else .98, True, .57)
        if nombre.startswith('vela_'):
            return Peso(1.02 if guia.startswith('aro_') else 1.85, True, .32)
        return self.peso_base(nombre, linea, tamaño)

    def dibujar(self, mano, i, extras=()):
        t = i/FPS
        paño = self.paño(self.cortina(t))
        etapa, lineas, _, _ = self.efecto(t)
        guias = [*self.fondo, *extras]
        if lineas:
            guias.append(Lineas(f'efecto_{etapa}', lineas))
        return mano.dibujar([*self.piezas, paño, *self.vela], self.plan, True, guias,
                            escala=self.escala, pesos=self.peso)

    def medir(self):
        desplazamientos, anclas, cruces_propios, cruces_solidos = [], [], 0, {}
        poses_auditadas = 0
        for i in range(4*(DIBUJOS-1)+1):
            malla = self.cortina(i/(4*FPS))
            delta = np.linalg.norm(malla-self.reposo, axis=2)
            desplazamientos.append(float(delta.max()))
            anclas.append(float(delta[0].max()))
            if i % 16 == 0 or i in (109, 129, 4*(DIBUJOS-1)):
                poses_auditadas += 1
                tela = self.paño(malla)
                cruces_propios += cruces_de_tela(tela.triangulos*self.escala)['pares_con_cruce']
                for nombre, datos in auditar(tela, self.obstaculos, self.escala).items():
                    if datos['triangulos_interiores']:
                        cruces_solidos[nombre] = cruces_solidos.get(nombre, 0)+datos['triangulos_interiores']
        if max(anclas) > 1e-8 or cruces_propios or cruces_solidos or self.apoyo['margen_al_canto_buro_mm'] <= 0:
            raise ValueError(dict(anclas=max(anclas), cruces_propios=cruces_propios,
                                  cruces_con_solidos=cruces_solidos, contacto=self.apoyo))
        return dict(instantes=len(anclas), poses_auditadas=poses_auditadas, deriva_anclas_mm=max(anclas),
                    desplazamiento_maximo_mm=max(desplazamientos), cruces_propios=cruces_propios,
                    cruces_con_solidos=sum(cruces_solidos.values()), contacto=self.apoyo,
                    inicio_soplo_s=VIENTO, apagado_s=APAGA, inicio_humo_s=HUMO,
                    sentido_x_soplo=1, cera_sha256=sha256(self.vela[1].vertices.tobytes()).hexdigest(),
                    cuadros=[dict(etapa=e, desvio_x_mm=x, alto_mm=y)
                             for i in range(DIBUJOS) for e, _, x, y in [self.efecto(i/FPS)]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--previa', nargs='+', type=int, choices=range(DIBUJOS))
    args = parser.parse_args()
    cocina.torch.set_num_threads(2)
    escena = Escena((1280, 720) if args.previa else CUADRO)
    mano = Entintador()
    if args.previa:
        destino = AQUI/'previas'
        destino.mkdir(exist_ok=True)
        for i in args.previa:
            imagen, datos = escena.dibujar(mano, i)
            imagen.save(destino/f'{i:03d}.png')
            print(i, datos['guias'], flush=True)
        return
    medidas = escena.medir()
    cuentas = []

    def render(i):
        imagen, datos = escena.dibujar(mano, i)
        if datos['desacuerdos'] or not datos['guias'].get('vela_cera'):
            raise ValueError(f'Falló la visibilidad de la vela en el dibujo {i}.')
        cuentas.append({k: datos[k] for k in ('comparaciones', 'desacuerdos', 'guias')})
        return imagen

    with TemporaryDirectory(dir=AQUI, prefix='.render_') as temporal:
        tmp = Path(temporal)
        ruta = tmp/'vela.mp4'
        codificar(ruta, CUADRO, DIBUJOS, FPS, render)
        video = ver_video(ruta, *CUADRO, 2*FPS, DIBUJOS)
        visibles = {nombre: sum(f'efecto_{nombre}' in c['guias'] for c in cuentas)
                    for nombre in ('llama', 'humo')}
        for nombre, n in visibles.items():
            if n != sum(c['etapa'] == nombre for c in medidas['cuadros']):
                raise ValueError(f'Hay cuadros donde se pierde el efecto {nombre}.')
        if any(not c['guias'].get('cortina') for c in cuentas):
            raise ValueError('La cortina se sale del plano.')
        tira_guion(tmp/'tira.png', extraer(ruta, TIRA, 480, 270), TIRA, FPS)
        extraer(ruta, (32,), *CUADRO)[0].save(tmp/'vela.png')
        guardar(tmp/'medidas.json', dict(video=video, escena=medidas, efectos_visibles=visibles,
                                         comparaciones=sum(c['comparaciones'] for c in cuentas),
                                         desacuerdos=sum(c['desacuerdos'] for c in cuentas),
                                         por_dibujo=cuentas, tira_dibujos=TIRA))
        for archivo in tmp.iterdir():
            archivo.replace(AQUI / archivo.name)


if __name__ == '__main__':
    main()
