"""Renderiza los planos de T52 de uno en uno con la mano CPU de la escuela."""
import argparse
from importlib import import_module
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))

from apoyos_t52 import AQUI

FPS = 12
CUADRO = (1920, 1080)
PLANOS = {
    'cama': ('contacto_cama', 39, (0, 4, 7, 12, 17, 20, 27, 37)),
    'cajon': ('cajon', 32, (0, 6, 8, 11, 14, 17, 21, 30)),
    'mantel': ('mantel', 44, (0, 7, 11, 15, 20, 25, 31, 42)),
}


def cargar(plano, cuadro=CUADRO):
    return import_module(PLANOS[plano][0]).preparar(cuadro)


def dibujar(nombre, indices, carpeta, previa=False):
    from cama import Entintador, cocina, guardar

    cocina.torch.set_num_threads(2)
    escena, pesos, _ = cargar(nombre, (1280, 720) if previa else CUADRO)
    mano = Entintador()
    for i in indices:
        plano, piezas, extras = escena(i/FPS)
        foto, registro = mano.dibujar(piezas, plano, True, extras, pesos=pesos)
        foto.save(carpeta / f'{i:03d}.png')
        guardar(carpeta / f'{i:03d}.json', {k: registro[k] for k in ('comparaciones', 'desacuerdos', 'guias')})
        print(f'{nombre}: dibujo {i+1}', flush=True)


def entregar(nombre, cuadros, indices, origen, destino, contacto):
    from PIL import Image
    from apoyos_t52 import tira_guion
    from cama import guardar, leer
    from video_linea import ver_video

    registros = [leer(origen / f'{i:03d}.json') for i in range(cuadros)]
    comparaciones = sum(r['comparaciones'] for r in registros)
    desacuerdos = sum(r['desacuerdos'] for r in registros)
    if not comparaciones or desacuerdos:
        raise ValueError(f'Visibilidad: {desacuerdos} desacuerdos en {comparaciones} comparaciones.')

    ruta = origen / f'{nombre}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-framerate', str(FPS),
                    '-i', str(origen / '%03d.png'), '-vf', f'fps={2*FPS}', '-an', '-c:v', 'libx264',
                    '-threads', '2', '-pix_fmt', 'yuv420p', '-qp', '17', '-g', '1',
                    '-movflags', '+faststart', str(ruta)], check=True)
    video = ver_video(ruta, *CUADRO, 2*FPS, cuadros)
    fotos = []
    for i in indices:
        with Image.open(origen / f'{i:03d}.png') as imagen:
            fotos.append(imagen.copy())
    tira_guion(origen / 'tira.png', fotos, indices, FPS)
    guardar(origen / 'medidas.json', dict(contacto=contacto, video=video, comparaciones=comparaciones,
                                         desacuerdos=desacuerdos, cuadros=registros, tira_dibujos=indices))
    for archivo in (ruta, origen / 'tira.png', origen / 'medidas.json'):
        archivo.replace(destino / archivo.name)
    print(f'{nombre}: {video["nb_read_frames"]} cuadros y {comparaciones} comparaciones.', flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('plano', choices=PLANOS)
    modo = cli.add_mutually_exclusive_group()
    modo.add_argument('--previa', nargs='+', type=int)
    modo.add_argument('--medir', action='store_true')
    modo.add_argument('--lote', nargs=2, type=int)
    cli.add_argument('--carpeta', type=Path)
    args = cli.parse_args()
    nombre = args.plano
    _, n, indices = PLANOS[nombre]
    salida = AQUI / nombre
    if args.medir:
        _, _, medir = cargar(nombre)
        print(json.dumps(medir((n-1)/FPS), ensure_ascii=False))
        return
    if args.lote:
        i, j = args.lote
        if args.carpeta is None or not 0 <= i < j <= n or j-i > 12:
            cli.error('Cada lote necesita una carpeta y un máximo de 12 dibujos del plano.')
        dibujar(nombre, range(i, j), args.carpeta)
        return
    if args.previa:
        if any(not 0 <= i < n for i in args.previa) or len(args.previa) > n:
            cli.error('Los índices deben pertenecer al plano.')
        previa = salida / 'previas'
        previa.mkdir(parents=True, exist_ok=True)
        dibujar(nombre, args.previa, previa, previa=True)
        return
    salida.mkdir(exist_ok=True)
    llamada = [sys.executable, '-I', '-B', '-X', 'utf8', __file__, nombre]
    contacto = json.loads(subprocess.check_output([*llamada, '--medir']))
    if contacto['penetraciones']:
        fallo = salida / 'medidas_fallidas.json'
        fallo.write_text(json.dumps(contacto, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        raise ValueError(f'Falló la geometría de {nombre}. Ver {fallo.name}.')
    with TemporaryDirectory(dir=salida, prefix='.cuadros_') as temporal:
        for i in range(0, n, 12):
            subprocess.run([*llamada, '--lote', str(i), str(min(i+12, n)), '--carpeta', temporal], check=True)
        entregar(nombre, n, indices, Path(temporal), salida, contacto)


if __name__ == '__main__':
    main()
