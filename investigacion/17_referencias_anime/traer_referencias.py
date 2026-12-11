"""Descarga reanudable de originales de Ghibli y de fuentes libres verificadas."""

import argparse
import csv
from datetime import date
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path, PurePosixPath
import re
import shutil
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zipfile import ZipFile

from PIL import Image


BASE = Path(__file__).resolve().parent
GHIBLI = 'https://www.ghibli.jp'
CONDICION = '常識の範囲でご自由にお使いください'
TOPE = 3_000_000_000
COLUMNAS = ('id', 'archivo', 'obra_o_autor', 'fuente', 'url', 'condicion',
            'fecha', 'bytes', 'sha256')
PRIORIDAD = ('totoro', 'mimi', 'kimitachi', 'chihiro', 'marnie', 'majo',
             'karigurashi', 'kokurikozaka', 'ponyo', 'omoide')


class Obra(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.enlaces = []
        self.galeria = []
        self.titulo = ''
        self.en_titulo = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        campos = dict(attrs)
        if tag == 'title':
            self.en_titulo = True
        if tag == 'a' and campos.get('href'):
            self.enlaces.append(campos['href'])
            if 'panelarea' in campos.get('class', '').split():
                self.galeria.append(campos['href'])

    def handle_endtag(self, tag):
        if tag == 'title':
            self.en_titulo = False

    def handle_data(self, data):
        if self.en_titulo:
            self.titulo += data


class RedireccionMismoSitio(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        original = urlsplit(req.full_url)
        destino = urlsplit(newurl)
        if (destino.scheme, destino.netloc) != ('https', original.netloc):
            raise ValueError(f'Redirección fuera del sitio de origen: {newurl}')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def leer_url(url, limite, tipo):
    if limite <= 0:
        raise ValueError('Tope de bytes alcanzado')
    peticion = Request(url, headers={'User-Agent': 'Estudio-T86/1.0', 'Accept': tipo})
    with build_opener(RedireccionMismoSitio()).open(peticion, timeout=20) as respuesta:
        if int(respuesta.headers.get('Content-Length') or 0) > limite:
            raise ValueError(f'Archivo mayor al límite ({limite} bytes): {url}')
        datos = respuesta.read(limite + 1)
    if len(datos) > limite:
        raise ValueError(f'Archivo mayor al límite ({limite} bytes): {url}')
    return datos


def leer_html(url):
    return leer_url(url, 2_000_000, 'text/html').decode('utf-8-sig')


def leer_csv(nombre):
    ruta = BASE / nombre
    if not ruta.is_file():
        return []
    with ruta.open(encoding='utf-8-sig', newline='') as archivo:
        return list(csv.DictReader(archivo))


def plan_ghibli():
    if (BASE / 'plan_ghibli.csv').is_file():
        return leer_csv('plan_ghibli.csv')
    enlaces = Obra(leer_html(GHIBLI + '/works/')).enlaces
    rutas = (urlsplit(urljoin(GHIBLI, enlace)) for enlace in enlaces)
    obras = list(dict.fromkeys(ruta.path.split('/')[2] for ruta in rutas
                              if ruta.netloc == 'www.ghibli.jp'
                              and re.fullmatch(r'/works/[a-z0-9_-]+/', ruta.path)))
    if not obras:
        raise ValueError('No se encontraron obras en el índice oficial')
    orden = [obra for obra in PRIORIDAD if obra in obras]
    orden.extend(obra for obra in obras if obra not in orden)
    filas = []
    for obra in orden:
        fuente = f'{GHIBLI}/works/{obra}/'
        html = leer_html(fuente)
        pagina = Obra(html)
        titulo = pagina.titulo.partition(' - スタジオジブリ')[0].strip()
        imagenes = sorted(set(urljoin(fuente, url) for url in pagina.galeria))
        for url in imagenes:
            if not re.fullmatch(GHIBLI.replace('.', r'\.') + r'/gallery/[\w.-]+\.(?:jpe?g|png|webp)', url):
                raise ValueError(f'Enlace de galería inesperado: {url}')
            if CONDICION not in html:
                raise ValueError(f'La galería no muestra la condición esperada: {fuente}')
            nombre = urlsplit(url).path.rsplit('/', 1)[-1]
            filas.append({'id': f'G{len(filas) + 1:04d}', 'archivo': f'ghibli/{obra}/{nombre}',
                          'obra_o_autor': f'{titulo} · Studio Ghibli', 'fuente': fuente,
                          'url': url, 'condicion': CONDICION})
        print(f'Galería {obra}: {len(imagenes)}', flush=True)
        sleep(1)
    destino = BASE / 'plan_ghibli.csv'
    temporal = destino.with_suffix('.tmp')
    with temporal.open('w', encoding='utf-8-sig', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS[:6])
        escritor.writeheader()
        escritor.writerows(filas)
    temporal.replace(destino)
    return filas


def guardar(fila, datos, nombre_manifiesto='fuentes.csv'):
    with Image.open(BytesIO(datos)) as imagen:
        if imagen.format not in ('PNG', 'JPEG', 'WEBP', 'BMP'):
            raise ValueError(f'Formato inesperado: {fila["url"]}')
        imagen.verify()
    destino = BASE / fila['archivo']
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporal = destino.with_suffix('.tmp')
    temporal.write_bytes(datos)
    temporal.replace(destino)
    manifiesto = BASE / nombre_manifiesto
    nuevo = not manifiesto.exists()
    with manifiesto.open('a', encoding='utf-8-sig' if nuevo else 'utf-8', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS)
        if nuevo:
            escritor.writeheader()
        escritor.writerow({**fila, 'fecha': date.today().isoformat(), 'bytes': len(datos),
                           'sha256': sha256(datos).hexdigest()})


def ghibli(max_min):
    from time import monotonic

    fin = monotonic() + max_min * 60
    filas = plan_ghibli()
    previas = {fila['archivo']: fila for fila in leer_csv('fuentes.csv')}
    total = sum(int(fila['bytes']) for fila in previas.values())
    bajadas = 0
    print(f'Plan oficial: {len(filas)} imágenes; {len(previas)} archivos ya registrados', flush=True)
    for fila in filas:
        if monotonic() >= fin:
            print('Pausa: límite de tiempo de esta ejecución', flush=True)
            return
        registrada = previas.get(fila['archivo'])
        if registrada:
            destino = BASE / fila['archivo']
            if not destino.is_file() or destino.stat().st_size != int(registrada['bytes']):
                raise ValueError(f'Archivo previo ausente o de tamaño distinto: {destino}')
            continue
        limite = min(TOPE - total, 20_000_000, shutil.disk_usage(BASE).free)
        datos = leer_url(fila['url'], limite, 'image/*')
        guardar(fila, datos)
        total += len(datos)
        bajadas += 1
        if bajadas % 20 == 0:
            print(f'{bajadas} imágenes nuevas; última {fila["id"]}; {total} bytes acumulados', flush=True)
        sleep(1)
    print(f'Galería completa: {len(filas)} previstas, {bajadas} nuevas; {total} bytes acumulados', flush=True)


def libres():
    filas = leer_csv('plan_libres.csv')
    if not filas:
        raise ValueError('Falta el plan de fuentes libres verificadas')
    manifiesto = 'fuentes_libres.csv'
    previas = {fila['archivo']: fila for fila in leer_csv('fuentes.csv') + leer_csv(manifiesto)}
    total = sum(int(fila['bytes']) for fila in previas.values())
    for entrada in filas:
        base = {clave: entrada[clave] for clave in COLUMNAS[:6]}
        if base['archivo'] in previas:
            continue
        esperadas = int(entrada['paquete'] or 0)
        if esperadas and sum(ruta.startswith(f'{base["archivo"]}/') for ruta in previas) == esperadas:
            continue
        datos = leer_url(base['url'], min(TOPE - total, 25_000_000), '*/*')
        if not entrada['paquete']:
            guardar(base, datos, manifiesto)
            total += len(datos)
        else:
            with ZipFile(BytesIO(datos)) as paquete:
                imagenes = [miembro for miembro in paquete.infolist() if not miembro.is_dir()
                            and '__MACOSX' not in PurePosixPath(miembro.filename).parts
                            and re.fullmatch(r'[A-Za-z0-9_ -]+\.(?:jpe?g|png)', PurePosixPath(miembro.filename).name, re.I)]
                numero = int(base['id'][1:])
                if len(imagenes) != esperadas or esperadas > 40:
                    raise ValueError('El paquete no coincide con la cantidad esperada de fondos')
                for indice, miembro in enumerate(sorted(imagenes, key=lambda x: x.filename)):
                    nombre = PurePosixPath(miembro.filename).name
                    fila = {**base, 'id': f'L{numero + indice:04d}', 'archivo': f'{base["archivo"]}/{nombre}'}
                    if fila['archivo'] in previas:
                        continue
                    if miembro.file_size > min(TOPE - total, 20_000_000):
                        raise ValueError(f'Miembro mayor al límite: {miembro.filename}')
                    imagen = paquete.read(miembro)
                    guardar(fila, imagen, manifiesto)
                    total += len(imagen)
        print(f'Fuente libre: {base["archivo"]}', flush=True)
        sleep(1)


def unir_manifiestos():
    filas = leer_csv('fuentes.csv')
    rutas = {fila['archivo'] for fila in filas}
    filas.extend(fila for fila in leer_csv('fuentes_libres.csv') if fila['archivo'] not in rutas)
    temporal = BASE / 'fuentes.tmp'
    with temporal.open('w', encoding='utf-8-sig', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS)
        escritor.writeheader()
        escritor.writerows(sorted(filas, key=lambda fila: fila['id']))
    temporal.replace(BASE / 'fuentes.csv')
    print(f'{len(filas)} archivos registrados en fuentes.csv')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('grupo', choices=('ghibli', 'libres', 'plan', 'unir'))
    parser.add_argument('--minutos', type=int, default=37)
    opciones = parser.parse_args()
    try:
        if opciones.grupo == 'plan':
            filas = plan_ghibli()
            print(f'{len(filas)} archivos oficiales')
        elif opciones.grupo == 'ghibli':
            alto = BASE / 'ALTO_GHIBLI.txt'
            if alto.exists():
                raise ValueError(alto.read_text(encoding='utf-8').strip())
            ghibli(opciones.minutos)
        elif opciones.grupo == 'libres':
            libres()
        else:
            unir_manifiestos()
    except HTTPError as error:
        if opciones.grupo in ('plan', 'ghibli') and error.code in (403, 429):
            aviso = f'{date.today()} HTTP {error.code} {error.url}\n'
            (BASE / 'ALTO_GHIBLI.txt').write_text(aviso, encoding='utf-8')
        parser.exit(1, f'Detención HTTP {error.code}: {error.url}\n')
    except (OSError, ValueError, URLError) as error:
        parser.exit(1, f'Detención: {error}\n')


if __name__ == '__main__':
    main()
