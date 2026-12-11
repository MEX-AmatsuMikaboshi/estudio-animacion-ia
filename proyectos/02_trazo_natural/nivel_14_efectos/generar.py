"""Dibuja, verifica y exporta los dos efectos de T53 en CPU."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from escenas import agua, vapor, pesos
from apoyos_t52 import tira_guion
from cama import Entintador, cocina, guardar
from linea_v2 import codificar, extraer, ver_video

FPS = 12
CUADRO = (1920, 1080)
PLANOS = {'agua': (agua, 42, (0, 6, 9, 13, 19, 28, 34, 40)),
          'vapor': (vapor, 44, (0, 5, 9, 14, 20, 26, 33, 41))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plano', choices=PLANOS)
    parser.add_argument('--previa', nargs='+', type=int)
    args = parser.parse_args()
    nombre = args.plano
    construir, n, tira = PLANOS[nombre]
    if args.previa and (min(args.previa) < 0 or max(args.previa) >= n or len(args.previa) > n):
        parser.error('La previa sólo acepta dibujos del plano.')
    cocina.torch.set_num_threads(2)
    escena, medir = construir((1280, 720) if args.previa else CUADRO)
    mano = Entintador()
    registros = []

    def dibujar(i):
        plano, piezas, extras = escena(i/FPS)
        imagen, registro = mano.dibujar(piezas, plano, True, extras, pesos=pesos)
        registros.append({k: registro[k] for k in ('comparaciones', 'desacuerdos', 'guias')})
        return imagen

    destino = AQUI / nombre
    if args.previa:
        carpeta = destino / 'previas'
        carpeta.mkdir(parents=True, exist_ok=True)
        for i in args.previa:
            dibujar(i).save(carpeta / f'{i:03d}.png')
            print(f'{nombre}: dibujo {i+1}', flush=True)
        return
    destino.mkdir(exist_ok=True)
    medidas = medir((n-1)/FPS)
    with TemporaryDirectory(dir=destino, prefix='.render_') as temporal:
        carpeta = Path(temporal)
        ruta = carpeta / f'{nombre}.mp4'
        codificar(ruta, CUADRO, n, FPS, dibujar)
        video = ver_video(ruta, *CUADRO, 2*FPS, n)
        desacuerdos = sum(r['desacuerdos'] for r in registros)
        if desacuerdos:
            raise ValueError(f'{nombre}: {desacuerdos} desacuerdos de visibilidad.')
        cantidad_visible = sum(f'efecto_{nombre}' in r['guias'] for r in registros)
        if not 0 < cantidad_visible < n:
            raise ValueError('Faltan etapas visibles o el primer dibujo sin efecto.')
        tira_guion(carpeta / 'tira.png', extraer(ruta, tira, 480, 270), tira, FPS)
        guardar(carpeta / 'medidas.json', dict(video=video, efecto=medidas,
                                               comparaciones=sum(r['comparaciones'] for r in registros),
                                               dibujos_con_efecto=cantidad_visible, desacuerdos=desacuerdos,
                                               cuadros=registros, tira_dibujos=tira))
        for archivo in carpeta.iterdir():
            archivo.replace(destino / archivo.name)


if __name__ == '__main__':
    main()
