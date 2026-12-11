"""Regenera T49 con nuevas líneas para el algodón y el satén."""

from pathlib import Path
import sys


AQUI = Path(__file__).resolve().parent
ORIGINALES = AQUI.parent
RECORTE = (262, 62, 474, 285)
sys.path.insert(0, str(ORIGINALES))

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

from generar import CUADRO, ESCALA, PAÑOS, PLANO, Entintador, Peso, cocina, colgar, curva, dobladillo, guardar, peso, silla, superficie


def rasgos(tipo, paño, malla, escala):
    detalles = [dobladillo(malla, escala, paño.orilla)] if paño.orilla else []

    def añadir(nombre, x, y):
        detalles.append(curva(superficie(malla, escala, x, y), nombre, False, "arista"))

    t = np.linspace(0, 1, 37)
    if tipo == "algodon":
        tramos = ((.22, .11, .32, .057), (.50, .17, .39, -.060), (.74, .35, .55, .050),
                  (.30, .47, .66, -.069), (.57, .54, .75, .061), (.79, .65, .85, -.043),
                  (.18, .72, .88, .049))
        for i, (u, inicio, fin, amplitud) in enumerate(tramos):
            x = u + amplitud * (t + .75 * np.sin(np.pi * t))
            añadir(f"arruga_{i}", x, inicio + (fin - inicio) * t)
        coser = np.linspace(.045, .955, 37)
        añadir("costura", coser, .933 + .006 * np.sin(coser * 5.))
    else:
        for i, (u, inicio, fin, curva_suave) in enumerate(((.19, .06, .88, .055), (.46, .13, .95, .038),
                                                           (.72, .03, .89, .072))):
            x = u - curva_suave * (t**2 + .24 * t) + .009 * np.sin(np.pi * t)
            y = inicio + (fin - inicio) * t
            añadir(f"pliegue_largo_{i}", x, y)
            for k, (a, b) in enumerate(((.06 + .03 * i, .40 + .04 * i), (.56 + .04 * i, .97))):
                parte = (t >= a) & (t <= b)
                añadir(f"corte_brillo_{i}_{k}", x[parte] + .060 + .015 * t[parte], y[parte])
    return detalles


def peso_tela(nombre, linea, tamanio):
    guia = linea.extra["nombre"]
    if nombre == "paño_algodon" and guia.startswith("arruga_"):
        return Peso(.84, True, .23)
    if nombre == "paño_saten" and guia.startswith("pliegue_largo_"):
        return Peso(1.08, True, .33)
    if nombre == "paño_saten" and guia.startswith("corte_brillo_"):
        return Peso(1.59, True, .40)
    return peso(nombre, linea, tamanio)


def abrir(ruta):
    with Image.open(ruta) as original:
        return original.convert("RGB")


def medidas_y_dibujo(tipo, entintador, piezas, apoyo, original):
    tela, registro = colgar(tipo, apoyo, piezas, ESCALA, rasgos_de_tela=rasgos)
    if (registro["cruces_propios"]["pares_con_cruce"] or
            any(d["triangulos_interiores"] for d in registro["contactos"].values())):
        raise ValueError(f"{tipo}: se detectó cruce entre caras.")
    imagen, tinta = entintador.dibujar([*piezas, tela], PLANO, True, escala=ESCALA, pesos=peso_tela)
    if tinta["desacuerdos"] or not tinta["comparaciones"]:
        raise ValueError(f"{tipo}: discrepancia de visibilidad.")

    visibles = {d["guia"] for d in tinta["trazos"] if d["pieza"] == tela.pieza.nombre}
    grupos = ("arruga_",) if tipo == "algodon" else ("pliegue_largo_", "corte_brillo_")
    longitudes = {}
    for prefijo in grupos:
        guias = [g for g in tela.detalles if g.nombre.startswith(prefijo)]
        visibles_grupo = [g for g in guias if any(n.startswith(g.nombre + "_") or n == g.nombre for n in visibles)]
        if len(visibles_grupo) != len(guias):
            raise ValueError(f"{tipo}: quedaron guías de {prefijo} ocultas.")
        tramos = [float(np.linalg.norm(np.diff(g.puntos, axis=0), axis=1).sum() * ESCALA) for g in guias]
        longitudes[prefijo] = dict(guias_visibles=len(visibles_grupo), menor_mm=min(tramos), mayor_mm=max(tramos))
    viejo = abrir(original)
    diferencia = ImageChops.difference(imagen, viejo).getbbox()
    if (diferencia is None or diferencia[0] < RECORTE[0] or diferencia[1] < RECORTE[1]
            or diferencia[2] > RECORTE[2] or diferencia[3] > RECORTE[3]):
        raise ValueError(f"{tipo}: la diferencia se salió del encuadre de la tela: {diferencia}.")
    registro.update(comparaciones=tinta["comparaciones"], desacuerdos=tinta["desacuerdos"],
                    lineas=longitudes, cambio_px=diferencia, camara=PLANO)
    return imagen, registro


def lamina(corregidas):
    original = abrir(ORIGINALES / "cinco_telas.png")
    hoja = Image.new("RGB", (original.width, 1440), "white")
    hoja.paste(original, (0, 0))
    for tipo, imagen in corregidas.items():
        x = 32 + list(PAÑOS).index(tipo) * CUADRO[0]
        hoja.paste(imagen.crop(RECORTE), (x + RECORTE[0], 105 + RECORTE[1]))

    texto = ImageDraw.Draw(hoja)
    titulo = ImageFont.truetype("arialbd.ttf", 45)
    rotulo = ImageFont.truetype("arial.ttf", 31)
    texto.line((32, 783, hoja.width-32, 783), fill="#aaa", width=2)
    for j, (tipo, nueva) in enumerate(corregidas.items()):
        izquierda = 40 + j * (hoja.width // 2)
        texto.text((izquierda, 811), PAÑOS[tipo].titulo, fill="black", font=titulo)
        for i, imagen in enumerate((abrir(ORIGINALES / f"{tipo}.png"), nueva)):
            x = izquierda + i * 738
            texto.text((x + 21, 881), ("Antes", "Después")[i], fill="black", font=rotulo)
            caja = (x, 938, x + 700, 1395)
            texto.rectangle(caja, outline="#ccc", width=2)
            recorte = imagen.crop(RECORTE)
            recorte = recorte.resize((407, 428), Image.Resampling.LANCZOS)
            hoja.paste(recorte, (x + 147, 951))
    hoja.save(AQUI / "cinco_telas_corregidas.png", optimize=True)


def main():
    cocina.torch.set_num_threads(2)
    entintador = Entintador()
    piezas, apoyo = silla()
    corregidas, medidas = {}, {}
    for tipo in ("algodon", "saten"):
        original = ORIGINALES / f"{tipo}.png"
        corregidas[tipo], medidas[tipo] = medidas_y_dibujo(tipo, entintador, piezas, apoyo, original)
        print(tipo, medidas[tipo]["comparaciones"], medidas[tipo]["lineas"], flush=True)
    if medidas["saten"]["lineas"]["pliegue_largo_"]["menor_mm"] <= medidas["algodon"]["lineas"]["arruga_"]["mayor_mm"]:
        raise ValueError("Se cruzan los rangos de longitud de los pliegues largos y las arrugas cortas.")
    lamina(corregidas)
    guardar(AQUI / "medidas.json", medidas)


if __name__ == "__main__":
    main()
