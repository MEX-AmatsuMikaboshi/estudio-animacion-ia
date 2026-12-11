"""T85. Compara el sauce de T81 con el mismo sauce de follaje agrupado."""
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import generar as t81  # El generador original fija CPU antes de importar PyTorch.

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont


RECORTE = (0, 216, t81.PANEL, 870)
CUADRO = (2 * t81.PANEL, 792)
INDICE_LAMINA = 19
TITULOS = ("Antes · Hojas sueltas", "Después · Hojas agrupadas")
PARTICIONES = ((0, 3, 8, 12, 16), (1, 5, 9, 13, 17), (0, 4, 7, 11, 16),
               (0, 3, 7, 10, 14, 17), (1, 4, 8, 13, 16))


class TallerMedido(t81.Taller):
    def dibujar(self, trazos, lado, semilla):
        dibujo, cuenta = super().dibujar(trazos, lado, semilla)
        self.trazos_por_guia = Counter()
        self.mano_por_guia = Counter()
        self.guias_con_gesto = set()
        for trazo, registro in zip(trazos, dibujo, strict=True):
            indice = int(trazo.linea.extra["nombre"])
            self.trazos_por_guia[indice] += 1
            if registro["por_la_mano"]:
                self.mano_por_guia[indice] += 1
                if not registro.get("repaso"):
                    self.guias_con_gesto.add(indice)
        return dibujo, cuenta


def contar(taller, indices):
    trazos = sum(taller.trazos_por_guia[i] for i in indices)
    mano = sum(taller.mano_por_guia[i] for i in indices)
    con_gesto = len(taller.guias_con_gesto.intersection(indices))
    return dict(guias=len(indices), guias_con_gesto_en_tinta=con_gesto, trazos=trazos, por_la_mano=mano,
                porcentaje=100 * mano / trazos)


def agrupar_hojas(ramilla, hojas, indice, rng):
    """Dibuja contornos abiertos, con extremos separados y hojas visibles aquí y allá."""
    tonos = ramilla.gris
    x_rama, y_rama = ramilla.puntos.T
    centro = np.array([hoja.puntos[0, 1] for hoja in hojas])

    def guia(y0, y1, u, desplazamiento, grosor, gris, muestras):
        y = y0 + (y1 - y0) * np.asarray(u)
        x = np.interp(y, y_rama, x_rama) + desplazamiento
        return t81.Guia(t81.curva(np.column_stack((x, y)), muestras), grosor, gris,
                        cortina=ramilla.cortina)

    particion = PARTICIONES[indice % len(PARTICIONES)]
    follaje = []
    for j, (inicio, fin) in enumerate(zip(particion[:-1], particion[1:], strict=True)):
        y0 = centro[inicio] - rng.uniform(0, 5)
        y1 = min(y_rama[-1] + 2, centro[fin - 1] + rng.uniform(9, 21))
        fuerza = rng.uniform(.81, 1.17) * (1 - .29 * (inicio / 16))
        lado = (-1) ** (indice + j) if rng.random() < .39 else np.sign(x_rama[0] - 321)
        ancho = rng.uniform(9, 19) * fuerza
        if indice % 4 == 3:
            gris = tonos - rng.integers(2, 19)
        else:
            gris = tonos + rng.integers(9, 34)

        # Un pequeño regreso forma la punta de una hoja. El extremo largo se afina al bajar.
        pico = rng.uniform(.32, .49)
        caída = rng.uniform(.66, .84)
        u = [0, .18, pico, pico - rng.uniform(.018, .042), pico + .11, caída, 1]
        perfil = np.array([.10, .58, 1., .76, .49, .58, rng.uniform(-.02, .28)])
        if rng.random() < .36 and j < len(particion) - 2:
            u[5:5] = [caída + .04, caída - .01]
            perfil = np.insert(perfil, 5, [rng.uniform(.73, .90), .56])
        perfil[1:-1] *= rng.uniform(.82, 1.15, len(perfil) - 2)
        follaje.append(guia(y0, y1, u, lado * ancho * perfil,
                             rng.uniform(1.03, 1.41), int(gris), 42))

        # Un arco por dentro sitúa el grupo; queda abierto por arriba y por abajo.
        acento = rng.uniform(6, 15) * fuerza
        follaje.append(guia(y0 + rng.uniform(0, 15), y0 + (y1 - y0) * rng.uniform(.53, .89),
                             [0, .25, .56, .86, 1, .81],
                             lado * acento * np.array([.04, -.43, -.72, -.93, -1.03, -.44]),
                             rng.uniform(.80, 1.16), int(gris + 19), 32))

        if rng.random() < .83:
            # Una hoja aislada interrumpe el borde largo, sobre todo cerca del nacimiento.
            n = rng.integers(inicio, fin)
            hoja = hojas[n]
            puntos = hoja.puntos[:rng.integers(14, 19)]
            follaje.append(t81.Guia(puntos, rng.uniform(.86, 1.14), int(gris + 10),
                                     cortina=ramilla.cortina))

    return follaje


def preparar_comparacion():
    guias, apoyos, puntas = t81.construir_sauce()
    grupos = {}
    madera = []
    for i, guia in enumerate(guias):
        if guia.cortina is None:
            madera.append(i)
        else:
            grupos.setdefault(guia.cortina, []).append(i)
    if len(grupos) != 24 or any(len(indices) != 18 for indices in grupos.values()):
        raise ValueError("Cambió la estructura del sauce de T81.")

    taller = TallerMedido()
    antes, cuenta_antes = t81.preparar(guias, taller, 8121)
    identidad = json.loads((AQUI.parent / "medidas.json").read_text(encoding="utf-8"))
    if cuenta_antes != identidad["trazos"]["sauce"]:
        raise ValueError(f"La cuenta original de T81 no coincide: {cuenta_antes}.")
    ramillas = [indices[0] for indices in grupos.values()]
    hojas = [i for indices in grupos.values() for i in indices[1:]]
    estructura = contar(taller, madera + ramillas)
    hojas_antes = contar(taller, hojas)

    rng = np.random.default_rng(8504)
    follaje, largos = [], []
    for indice, indices in enumerate(grupos.values()):
        ramilla, *hojas_del_grupo = (guias[i] for i in indices)
        salida = agrupar_hojas(ramilla, hojas_del_grupo, indice, rng)
        follaje.extend(salida)
        largos.append(len(salida))
    tinta, _ = t81.preparar(follaje, taller, 8121)
    hojas_despues = contar(taller, range(len(follaje)))

    # Se vuelven a usar literalmente los trazos base, con su gesto y su posición en el dibujo.
    despues = [antes[i] for i in madera]
    inicio = 0
    for ramilla, largo in zip(ramillas, largos, strict=True):
        despues.append(antes[ramilla])
        despues.extend(tinta[inicio:inicio + largo])
        inicio += largo

    medidas = {}
    for nombre, hojas in (("antes", hojas_antes), ("despues", hojas_despues)):
        total = {k: estructura[k] + hojas[k]
                 for k in ("guias", "guias_con_gesto_en_tinta", "trazos", "por_la_mano")}
        total["porcentaje"] = 100 * total["por_la_mano"] / total["trazos"]
        medidas[nombre] = dict(total=total, follaje=hojas)
    return antes, despues, apoyos, puntas, taller.mano, dict(estructura_compartida=estructura, **medidas)


def comprobar_movimiento(antes, despues, apoyos, puntas):
    tiempos = np.linspace(0, (t81.DIBUJOS - 1) / t81.FPS, 193)
    deriva = max(float(np.abs(t81.mover(apoyos, t, "sauce") - apoyos).max()) for t in tiempos)
    puntos, cortinas = zip(*puntas, strict=True)
    desplazamiento = max(abs(t81.mover(p[None, :], t, "sauce", c)[0, 0] - p[0])
                         for t in tiempos for p, c in zip(puntos, cortinas, strict=True))
    variantes = {}
    for nombre, dibujo in (("antes", antes), ("despues", despues)):
        # Se comprueba la tinta del follaje, no solo su guía. Las raíces tocan el suelo por diseño.
        margen = min(t81.SUELO - float((t81.mover(xy, t, "sauce", guia.cortina)[:, 1] + radios).max())
                     for t in tiempos for guia, xy, radios, _ in dibujo if guia.cortina is not None)
        variantes[nombre] = dict(margen_follaje_sobre_suelo_px=margen)
        if margen <= 0:
            raise ValueError(f"El follaje de {nombre} tocó el suelo.")
    if deriva != 0:
        raise ValueError("Se movió el apoyo del sauce.")
    return dict(instantes=len(tiempos), ramillas_compartidas=len(puntas),
                deriva_apoyos_px=deriva, desplazamiento_maximo_punta_ramilla_px=float(desplazamiento),
                **variantes)


def pareja(antes, despues, indice):
    paneles = [t81.pintar(tinta, "sauce", indice / t81.FPS) for tinta in (antes, despues)]
    a, b, c, d = RECORTE
    for panel in paneles:
        x0, y0, x1, y1 = ImageChops.invert(panel).getbbox()
        if not (a < x0 < x1 < c and b < y0 < y1 < d):
            raise ValueError(f"El encuadre corta el sauce en el dibujo {indice}.")
    return [panel.crop(RECORTE) for panel in paneles]


def plantilla(ancho, alto, titulo, subtitulo):
    lienzo = Image.new("L", (ancho, alto), 255)
    texto = ImageDraw.Draw(lienzo)
    texto.text((ancho // 2, 12), titulo, fill=39, font=ImageFont.truetype("arial.ttf", 35), anchor="mt")
    texto.text((ancho // 2, 55), subtitulo, fill=87, font=ImageFont.truetype("arial.ttf", 20), anchor="mt")
    for j, rótulo in enumerate(TITULOS):
        x = (2 * j + 1) * ancho // 4
        texto.text((x, 100), rótulo, fill=53, font=ImageFont.truetype("arial.ttf", 24), anchor="mm")
    return lienzo


def componer(base, paneles):
    cuadro = base.copy()
    for j, panel in enumerate(paneles):
        cuadro.paste(panel, (j * t81.PANEL, 123))
    return cuadro


def lamina(salida, paneles):
    tiempo = f"{INDICE_LAMINA / t81.FPS:.2f}".replace(".", ",")
    base = plantilla(CUADRO[0], 1110, "El sauce con las hojas agrupadas", f"Misma ráfaga a los {tiempo} s")
    hoja = componer(base, paneles)
    texto = ImageDraw.Draw(hoja)
    texto.line((50, 790, 1230, 790), fill=200)
    texto.text((640, 810), "Detalle de las ramillas de la izquierda", fill=66,
               font=ImageFont.truetype("arial.ttf", 20), anchor="mt")
    for j, panel in enumerate(paneles):
        detalle = panel.crop((60, 237, 298, 369)).resize((476, 264), Image.Resampling.LANCZOS)
        hoja.paste(detalle, (j*t81.PANEL + 82, 838))
    hoja.save(salida)


def main():
    t81.torch.set_num_threads(3)
    antes, despues, apoyos, puntas, mano, trazos = preparar_comparacion()
    print(json.dumps(trazos, ensure_ascii=False, indent=2), flush=True)
    paneles = pareja(antes, despues, INDICE_LAMINA)
    if sys.argv[1:] == ["--vista-previa"]:
        lamina(AQUI / "lamina.png", paneles)
        return
    if sys.argv[1:]:
        raise SystemExit("Uso: generar.py [--vista-previa]")

    pruebas = comprobar_movimiento(antes, despues, apoyos, puntas)
    videos = plantilla(*CUADRO, "El sauce con la misma ráfaga", "Comparación del movimiento")
    primera = pareja(antes, despues, 0)
    ultima = pareja(antes, despues, t81.DIBUJOS - 1)
    if any(a.tobytes() != b.tobytes() for a, b in zip(primera, ultima, strict=True)):
        raise ValueError("Una versión del sauce no regresó al dibujo inicial.")
    def dibujar(i):
        return componer(videos, pareja(antes, despues, i))

    with TemporaryDirectory(prefix=".t85_", dir=AQUI) as temporal:
        salida = Path(temporal)
        lamina(salida / "lamina.png", paneles)
        video = salida / "sauce_misma_rafaga.mp4"
        t81.codificar(video, CUADRO, t81.DIBUJOS, t81.FPS, dibujar)
        verificacion = t81.ver_video(video, *CUADRO, 2 * t81.FPS, t81.DIBUJOS)
        indices = (0, 9, 14, 19, 23, 27, 34, 48)
        fotos = t81.extraer(video, indices, *CUADRO)
        t81.tira_guion(salida / "tira.png", fotos, indices, t81.FPS)
        t81.guardar(salida / "medidas.json", dict(
            mano=mano,
            gpu=False, control_trazos=trazos, movimiento=pruebas,
            tiempos_dibujo_s=[i / t81.FPS for i in range(t81.DIBUJOS)],
            indice_lamina=INDICE_LAMINA, retorno_identico=True, recorte=RECORTE, video=verificacion))
        for archivo in salida.iterdir():
            archivo.replace(AQUI / archivo.name)


if __name__ == "__main__":
    main()
