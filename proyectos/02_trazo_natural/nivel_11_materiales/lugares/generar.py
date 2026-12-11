"""Genera los tres lugares en línea v2, un render de 1080p por proceso."""
import argparse
from hashlib import sha256
import importlib.util
from pathlib import Path
import subprocess
import sys

AQUI = Path(__file__).resolve().parent
FONDOS = AQUI.parents[1] / "nivel_9_fondos"
sys.path[:0] = [str(AQUI.parent), str(FONDOS), str(AQUI)]

from cama import Entintador, cocina, peso_cama
from actualizar_fondos import bano_v2, cocina_v2
from cocina_volumen import trasladar
from linea_v2 import guardar, leer, plano_en
from recamara import ensamblar as recamara_t45
from materiales import añadir, boton_metal, madera, peso_material, tubo_metal, vidrio_vaso
from telas_lugares import auditar, apoyos_en_mantel, cortina, mantel, toalla
from ensambles import curva

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REFERENCIAS = dict(bano=FONDOS/"bano/linea_v2/bano.png", cocina=FONDOS/"cocina/linea_v2/cocina.png",
                   recamara=AQUI.parent/"recamara.png")


class Captura:
    """Toma el ensamble de las dos escenas v2 antes de pintarlo."""
    def dibujar(self, piezas, plano, nueva, extras=(), *, escala=350, pesos):
        self.piezas, self.extras, self.escala, self.peso = piezas, extras, escala, pesos
        return None, {"guias": {}}


def escena_v2(construir):
    captura = Captura()
    plano, dibujar, _, _, _ = construir(captura)
    i = plano['dibujos']//2
    vista = plano_en(plano, i/(plano['dibujos']-1))
    dibujar(vista, i)
    return vista, captura.piezas, list(captura.extras), captura.escala, captura.peso


def firma(piezas):
    return sha256(b"".join(p.vertices.tobytes() for p in piezas)).hexdigest()


def bano():
    plano, piezas, extras, escala, peso = escena_v2(bano_v2)
    textiles, datos = toalla(plano, escala)
    tela = textiles[-1]
    datos['contactos'].update(auditar(tela, piezas, escala))
    mapa = {p.pieza.nombre: p for p in piezas}
    caño = mapa['cano']
    antes = firma([caño])
    tubo_metal(caño, 32, [(4, 25, 1, -1), (27, 35, .8, -.5)], escala)
    vidrio_vaso(mapa['vaso'], escala)
    datos['grifo_geometria_igual'] = antes == firma([caño])
    return plano, piezas+textiles, extras, escala, peso, datos


def cocina_con_mantel():
    plano, piezas, extras, escala, peso = escena_v2(cocina_v2)
    mapa = {p.pieza.nombre: p for p in piezas}
    tablero = mapa['mesa_tablero']
    tela, datos, apoyo = mantel(tablero, escala)
    altura_tablero = tablero.vertices[:, 1].max()*escala
    delta = np.array([0, apoyo-altura_tablero, 0])/escala
    objetos = []
    for pieza in piezas:
        if pieza.pieza.nombre.startswith(('taza_', 'plato_', 'cuchara_', 'tenedor_')):
            objetos.append(trasladar(pieza, delta, ""))
    datos['apoyos_sobre_mantel'] = apoyos_en_mantel(tela, objetos, apoyo, escala)
    datos['contactos'].update(auditar(tela, [p for p in piezas if p is not tablero], escala))
    datos['holgura_sobre_piso_mm'] = float(tela.vertices[:, 1].min()*escala - plano['piso']['y'])
    caño = mapa['fregadero_llave_cuello']
    antes = firma([p for p in piezas if p.pieza.nombre.startswith('fregadero_llave_')])
    tubo_metal(caño, 24, [(2, 7, 1, -.32), (9, 21, 1, -.32), (25, 33, 1, -.32)], escala)
    datos['grifo_geometria_igual'] = antes == firma([p for p in piezas if p.pieza.nombre.startswith('fregadero_llave_')])
    for nombre, pieza in mapa.items():
        if nombre.startswith('mesa_pata_'):
            madera(pieza, 2, -1, (1, 0), [(-.21, -.83, .61), (.31, -.60, .41)])
            madera(pieza, 0, 1, (1, 2), [(.22, -.76, .45)])
        if nombre.startswith('refrigerador_') and nombre.endswith('_asa'):
            boton_metal(pieza)
    madera(tablero, 2, -1, (0, 1), [(-.15, -.68, .58)])
    return plano, [*piezas, tela], extras, escala, peso, datos


def recamara():
    spec = importlib.util.spec_from_file_location('base_recamara_t43', FONDOS/'recamara/generar.py')
    anterior = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(anterior)
    plano = leer(FONDOS/'recamara/plano.json')
    plano['buro_apertura_mm'] = 0
    escala = anterior.ESCALA
    grupos, alturas, _ = recamara_t45(plano, anterior)
    anterior.marcar_apoyos(grupos, alturas)
    piezas = [p for grupo in grupos.values() for p in grupo]
    textiles, datos = cortina(plano, escala)
    datos['contactos'].update(auditar(textiles[-1], piezas, escala))
    datos['holgura_sobre_piso_mm'] = float(textiles[-1].vertices[:, 1].min()*escala)
    mapa = {p.pieza.nombre: p for p in piezas}
    madera(mapa['buro_frente_cajon'], 2, -1, (0, 1), [(-.51, -.86, .81), (.57, -.70, .81)])
    madera(mapa['buro_costado_1'], 0, 1, (1, 2), [(-.43, -.73, .66), (.29, -.85, .46)])
    madera(mapa['buro_cubierta'], 1, 1, (0, 2), [(-.65, -.79, .70), (-.31, -.81, .78), (.31, -.83, .80)])
    for nombre in ('ropero_puerta_0', 'ropero_puerta_1'):
        madera(mapa[nombre], 2, -1, (1, 0), [(-.53, -.83, .62), (-.31, -.59, .91),
                                             (.39, -.84, .58), (.66, -.29, .76)])
    madera(mapa['ropero_costado_1'], 0, 1, (1, 2), [(-.46, -.74, .64), (.40, -.52, .77)])
    fondo = anterior.lineas_del_cuarto(plano)
    z = plano['pared_z']-.18
    ventana = [[[x, y, z], [x+w, y+h, z]] for x, y, w, h in (
        (-1308, 1439, 96, 168), (-1270, 1450, 129, 224), (-1200, 1493, 36, 62),
        (-660, 1285, 74, 123), (-618, 1297, 88, 155), (-1398, 1281, 468, 0))]
    añadir(fondo, [curva(np.asarray(m)/escala, f"brillo_vidrio_ventana_{i}", False, "arista")
                   for i, m in enumerate(ventana)])
    # Quitar las dos parejas originales para que el reflejo no se duplique.
    fondo.lineas = fondo.lineas[:-4]

    def peso_base(nombre, linea, tamaño):
        if nombre.startswith(('cama_colchon', 'cama_almohada', 'cama_cobija')):
            return peso_cama(nombre, linea, tamaño)
        return anterior.peso_recamara(nombre, linea, tamaño)

    i = plano['dibujos']//2
    return plano_en(plano, i/(plano['dibujos']-1)), piezas+textiles, [fondo], escala, peso_base, datos


CONSTRUCTORES = dict(bano=bano, cocina=cocina_con_mantel, recamara=recamara)


def comparar(antes, despues, ruta):
    hoja = Image.new('RGB', (1920, 596), 'white')
    tinta = ImageDraw.Draw(hoja)
    letra = ImageFont.truetype('arial.ttf', 27)
    for i, (nombre, foto) in enumerate((('Antes', antes), ('Con telas y materiales', despues))):
        x = 12+950*i
        tinta.text((x+14, 8), nombre, font=letra, fill='black')
        hoja.paste(foto.resize((946, 532), Image.Resampling.LANCZOS), (x, 49))
    hoja.save(ruta)


def verificar(datos):
    cruces = {n: v['triangulos_interiores'] for n, v in datos['contactos'].items()
              if v['triangulos_interiores']}
    propios = datos['cruces_propios']['pares_con_cruce']
    apoyo = datos.get('apoyos_sobre_mantel', {}).get('error_max_mm', 0)
    if cruces or propios or apoyo > .05 or not datos.get('grifo_geometria_igual', True):
        raise ValueError(dict(cruces=cruces, propios=propios, error_apoyo_mm=apoyo))


def render(nombre, solo_medidas):
    cocina.torch.set_num_threads(2)
    plano, piezas, extras, escala, pesos, datos = CONSTRUCTORES[nombre]()
    carpeta = AQUI / nombre
    carpeta.mkdir(exist_ok=True)
    guardar(carpeta/'medidas.json', dict(tela=datos, plano=plano))
    verificar(datos)
    if solo_medidas:
        return
    imagen, tinta = Entintador().dibujar(piezas, plano, True, extras, escala=escala, pesos=peso_material(pesos))
    if tinta['desacuerdos'] or not tinta['comparaciones']:
        raise ValueError(f"Desacuerdos de visibilidad en {nombre}: {tinta['desacuerdos']}")
    nuevas = ('brillo_metal', 'brillo_vidrio', 'canto_vidrio_', 'veta_material')
    guias = [(t['pieza'], t['guia']) for t in tinta['trazos'] if t['guia'].startswith(nuevas)]
    paño = dict(bano='toalla', cocina='mantel', recamara='cortina')[nombre]
    if not guias or not tinta['guias'].get(paño):
        raise ValueError(f"El encuadre de {nombre} no muestra sus guías nuevas.")
    imagen.save(carpeta/f'{nombre}.png')
    with Image.open(REFERENCIAS[nombre]) as antes:
        comparar(antes.convert('RGB'), imagen, carpeta/'antes_y_despues.png')
    guardar(carpeta/'medidas.json', dict(tela=datos, plano=plano, visibilidad=tinta['comparaciones'],
                                         desacuerdos=tinta['desacuerdos'], nuevos_trazos=guias,
                                         trazos_de_tela=tinta['guias'][paño]))
    print(f'{nombre}: {tinta["comparaciones"]} comparaciones, {len(guias)} trazos nuevos de materiales', flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('lugar', choices=(*CONSTRUCTORES, 'todos'))
    cli.add_argument('--solo-medidas', action='store_true')
    args = cli.parse_args()
    if args.lugar == 'todos':
        for nombre in CONSTRUCTORES:
            cmd = [sys.executable, '-I', '-B', '-X', 'utf8', str(Path(__file__).resolve()), nombre]
            subprocess.run(cmd + (['--solo-medidas'] if args.solo_medidas else []), check=True)
    else:
        render(args.lugar, args.solo_medidas)


if __name__ == '__main__':
    main()
