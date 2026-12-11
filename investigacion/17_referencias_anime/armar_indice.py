"""Arma las hojas privadas y pasa las observaciones de Codex a un índice consultable."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import re

from PIL import Image, ImageDraw, ImageFont
from PIL.PngImagePlugin import PngInfo


BASE = Path(__file__).resolve().parent
HOJAS = BASE / 'hojas_contacto'
AREAS = dict(zip('KDBRSETCNJO', ('cocina', 'comedor', 'baño', 'recámara', 'sala',
                                'escuela', 'tienda', 'calle', 'estación', 'jardín o campo', 'otro')))
TRAZO = {'l': 'con línea visible', 'f': 'pintado sin línea aparente', 'd': 'indeterminado'}
CLARIDAD = {'A': 'grande y claro', 'B': 'parcial o encuadre difícil', 'C': 'chico'}
NOMBRES = {'canasta': 'cesta', 'cuenco': 'tazón', 'lavamanos': 'lavabo', 'librero': 'estantería'}
POR_HOJA = 48


def leer_csv(nombre):
    with (BASE / nombre).open(encoding='utf-8-sig', newline='') as archivo:
        return list(csv.DictReader(archivo))


def leer_fuentes():
    filas = leer_csv('fuentes.csv')
    registradas = {fila['id'] for fila in filas}
    if (BASE / 'fuentes_libres.csv').is_file():
        filas.extend(fila for fila in leer_csv('fuentes_libres.csv') if fila['id'] not in registradas)
    return sorted(filas, key=lambda fila: fila['id'])


def hojas_contacto(fuentes, solo_hoja, incluir_parcial):
    HOJAS.mkdir(exist_ok=True)
    fuente = ImageFont.truetype('arial.ttf', 16)
    for prefijo, nombre in [('G', 'ghibli'), ('L', 'libres')]:
        grupo = [fila for fila in fuentes if fila['id'].startswith(prefijo)]
        for inicio in range(0, len(grupo), POR_HOJA):
            numero = inicio // POR_HOJA + 1
            if solo_hoja is not None and solo_hoja != numero:
                continue
            filas = grupo[inicio:inicio + POR_HOJA]
            if len(filas) < POR_HOJA and not incluir_parcial:
                continue
            ruta = HOJAS / f'{nombre}_{numero:02}.png'
            ultimo = filas[-1]['id']
            if ruta.exists():
                with Image.open(ruta) as existente:
                    if existente.info.get('ultimo_id') == ultimo:
                        continue
            ancho, alto, columnas = 184, 131, 8
            lineas = (len(filas) + columnas - 1) // columnas
            lienzo = Image.new('L', (ancho * columnas, alto * lineas), 238)
            dibujo = ImageDraw.Draw(lienzo)
            for i, fila in enumerate(filas):
                x, y = i % columnas * ancho, i // columnas * alto
                with Image.open(BASE / fila['archivo']) as imagen:
                    mini = imagen.convert('L')
                    mini.thumbnail((ancho - 10, alto - 24), Image.Resampling.LANCZOS)
                    lienzo.paste(mini, (x + (ancho - mini.width) // 2, y + 3))
                dibujo.text((x + 5, y + alto - 22), fila['id'], font=fuente, fill=0)
            temporal = ruta.with_suffix('.tmp')
            metadatos = PngInfo()
            metadatos.add_text('ultimo_id', ultimo)
            lienzo.save(temporal, format='PNG', optimize=True, pnginfo=metadatos)
            temporal.replace(ruta)
            print(f'{ruta.relative_to(BASE)}: {len(filas)} imágenes')


def leer_observaciones(fuentes):
    ruta = BASE / 'observaciones_visuales.txt'
    ids = {fila['id'] for fila in fuentes}
    cuadros = {}
    if not ruta.exists():
        return cuadros
    for linea in ruta.read_text(encoding='utf-8-sig').splitlines():
        if not linea or linea.startswith('#'):
            continue
        cuadro, area, *objetos = linea.split()
        if cuadro not in ids or cuadro in cuadros:
            raise ValueError(f'Identificador desconocido o repetido: {cuadro}')
        entradas = []
        for objeto in objetos:
            nombre, marca = objeto.rsplit(':', 1)
            tipo, claridad = marca
            entradas.append((NOMBRES.get(nombre, nombre).replace('_', ' '), tipo, claridad))
        cuadros[cuadro] = AREAS[area], entradas
    return cuadros


def indice(fuentes):
    observadas = leer_observaciones(fuentes)
    areas = Counter()
    objetos = defaultdict(dict)
    columnas = ('id', 'archivo', 'obra_o_autor', 'fuente', 'url', 'estado', 'area',
                'objeto', 'representacion', 'claridad', 'hoja')
    with (BASE / 'indice_por_areas.csv').open('w', encoding='utf-8-sig', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas)
        escritor.writeheader()
        for imagen in fuentes:
            cuadro = imagen['id']
            area, entradas = observadas.get(cuadro, ('', []))
            estado = 'revisada' if cuadro in observadas else 'pendiente de revisar'
            prefijo = 'ghibli' if cuadro.startswith('G') else 'libres'
            hoja = f'hojas_contacto/{prefijo}_{(int(cuadro[1:]) - 1) // POR_HOJA + 1:02}.png'
            base = {campo: imagen[campo] for campo in columnas[:5]}
            base.update(estado=estado, area=area, hoja=hoja if (BASE / hoja).exists() else '')
            if area:
                areas[area] += 1
            if not entradas:
                escritor.writerow(base)
            for objeto, tipo, claridad in entradas:
                escritor.writerow({**base, 'objeto': objeto, 'representacion': TRAZO[tipo],
                                   'claridad': CLARIDAD[claridad]})
                if cuadro in objetos[objeto]:
                    raise ValueError(f'Objeto repetido en {cuadro}: {objeto}')
                objetos[objeto][cuadro] = (claridad, tipo, imagen['archivo'])
    lineas = [
        '# Referencias de objetos y fondos por área', '',
        f'[MEDIDO] {len(fuentes)} imágenes guardadas, {len(observadas)} revisadas y '
        f'{len(fuentes) - len(observadas)} pendientes de mirar.', '',
        'El [índice CSV](indice_por_areas.csv) tiene una fila por objeto identificado. '
        'Una fila sin objeto en una imagen revisada indica que en la miniatura no se distinguió '
        'ningún objeto de estudio. Las imágenes pendientes llevan el área vacía.', '',
        'La clasificación corresponde a lo que se ve. «Con línea visible» y «pintado sin línea '
        'aparente» describen el acabado, aunque la imagen aplanada no muestra cómo se separaron las capas. '
        'La marca «indeterminado» conserva los casos en que el acabado no se pudo distinguir.', '',
        '## Imágenes revisadas por área', '', '| Área | Imágenes |', '|---|---:|',
    ]
    lineas.extend(f'| {area} | {areas[area]} |' for area in AREAS.values())
    lineas.extend(['', '## Objetos y candidatos para medir', '',
                  'Hasta 10 por objeto. Se muestran los casos grandes y claros primero, con preferencia '
                  'por los de línea visible. Los casos parciales aparecen con † y requieren confirmación '
                  'a tamaño completo. El orden entre casos equivalentes sigue la numeración.', '',
                  '| Objeto | Imágenes | Grandes y claros | Candidatos |', '|---|---:|---:|---|'])
    for objeto, cuadros in sorted(objetos.items()):
        destacados = sorted((claridad, 'lfd'.index(tipo), cuadro, ruta)
                           for cuadro, (claridad, tipo, ruta) in cuadros.items() if claridad != 'C')
        enlaces = ', '.join(f'[{cuadro}{"†" if claridad == "B" else ""}](<{ruta}>)'
                            for claridad, _, cuadro, ruta in destacados[:10])
        grandes = sum(claridad == 'A' for claridad, _, _ in cuadros.values())
        lineas.append(f'| {objeto} | {len(cuadros)} | {grandes} | {enlaces or "—"} |')
    lineas.extend(['', '## Hojas privadas de contacto', ''])
    lineas.extend(f'- [{ruta.stem}](hojas_contacto/{ruta.name})' for ruta in sorted(HOJAS.glob('*.png')))
    (BASE / 'indice.md').write_text('\n'.join(lineas) + '\n', encoding='utf-8')
    print(f'Índice: {len(fuentes)} originales, {len(observadas)} revisados, '
          f'{sum(len(cuadros) for cuadros in objetos.values())} objetos por imagen')


def verificar(fuentes):
    ids = {fila['id'] for fila in fuentes}
    rutas = {fila['archivo'] for fila in fuentes}
    if len(fuentes) != len(ids) or len(fuentes) != len(rutas):
        raise ValueError('Hay identificadores o rutas de origen repetidos')
    total = 0
    for fila in fuentes:
        ruta = BASE / fila['archivo']
        datos = ruta.read_bytes()
        if len(datos) != int(fila['bytes']) or sha256(datos).hexdigest() != fila['sha256']:
            raise ValueError(f'El archivo no coincide con el manifiesto: {ruta}')
        with Image.open(ruta) as imagen:
            imagen.load()
        total += len(datos)
    if total > 3_000_000_000:
        raise ValueError('Se superó el tope de 3 GB')
    grupos = defaultdict(list)
    for fila in fuentes:
        grupos[fila['id'][0]].append(fila['id'])
    hojas = list(HOJAS.glob('*.png'))
    hojas_esperadas = {}
    for prefijo, nombre in [('G', 'ghibli'), ('L', 'libres')]:
        lista = grupos[prefijo]
        esperada = [f'{prefijo}{i + 1:04d}' for i in range(len(lista))]
        if lista != esperada:
            raise ValueError(f'El grupo {prefijo} tiene un salto o se guardó fuera de orden')
        for inicio in range(0, len(lista), POR_HOJA):
            numero = inicio // POR_HOJA + 1
            ultimo = lista[min(inicio + POR_HOJA, len(lista)) - 1]
            hojas_esperadas[HOJAS / f'{nombre}_{numero:02}.png'] = ultimo
    if set(hojas) != set(hojas_esperadas):
        raise ValueError('La carpeta de hojas no coincide con el inventario')
    for ruta, ultimo in hojas_esperadas.items():
        with Image.open(ruta) as imagen:
            if imagen.mode != 'L' or imagen.info.get('ultimo_id') != ultimo:
                raise ValueError(f'Hoja de contacto con contenido inesperado: {ruta}')
            imagen.verify()
    filas = leer_csv('indice_por_areas.csv')
    if {fila['id'] for fila in filas} != ids:
        raise ValueError('Los identificadores del índice y de las fuentes difieren')
    if any(not (BASE / fila['hoja']).is_file() for fila in filas):
        raise ValueError('Hay hojas pendientes de generar')
    observadas = leer_observaciones(fuentes)
    previstas = leer_csv('plan_ghibli.csv')
    plan_por_id = {fila['id']: fila for fila in previstas}
    faltan = plan_por_id.keys() - ids
    if len(previstas) != len(plan_por_id) or len({fila['url'] for fila in previstas}) != len(previstas):
        raise ValueError('El plan oficial contiene duplicados')
    for fila in fuentes:
        if fila['id'].startswith('G'):
            esperada = plan_por_id.get(fila['id'])
            if not esperada or any(fila[campo] != esperada[campo] for campo in ('archivo', 'fuente', 'url', 'condicion')):
                raise ValueError(f'La fuente registrada difiere del plan: {fila["id"]}')
    enlaces_locales = 0
    for nombre in ('indice.md', 'licencias.md', 'pendientes_para_el_usuario.md', 'para_comprar.md'):
        contenido = (BASE / nombre).read_text(encoding='utf-8')
        for destino in re.findall(r'\]\(<?([^\s<>]+?)>?\)', contenido):
            if '://' in destino:
                continue
            if not (BASE / destino).is_file():
                raise ValueError(f'{nombre} enlaza a un archivo ausente: {destino}')
            enlaces_locales += 1
    print(f'APROBADA (integridad local): {len(fuentes)} imágenes, {total} bytes, {len(hojas)} hojas')
    print(f'Desglose: Ghibli {len(grupos["G"])}/{len(previstas)}, libres {len(grupos["L"])}')
    print(f'Pendientes de descargar de Ghibli: {len(faltan)}; revisión visual: {len(observadas)}/{len(ids)}')
    print(f'Enlaces internos comprobados: {enlaces_locales}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paso', choices=('hojas', 'indice', 'verificar'))
    parser.add_argument('--numero', type=int)
    parser.add_argument('--incluir-parcial', action='store_true')
    opciones = parser.parse_args()
    fuentes = leer_fuentes()
    if opciones.paso == 'hojas':
        hojas_contacto(fuentes, opciones.numero, opciones.incluir_parcial)
    elif opciones.paso == 'indice':
        indice(fuentes)
    else:
        verificar(fuentes)


if __name__ == '__main__':
    main()
