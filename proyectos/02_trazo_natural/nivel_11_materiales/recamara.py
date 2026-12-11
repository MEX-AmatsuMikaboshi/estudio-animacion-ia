"""Recámara de T45. Dibuja por lotes y reúne el video después de liberar la mano."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parent
ANTERIOR = PROYECTO / "nivel_9_fondos/recamara"


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def guardar(ruta, datos):
    temporal = ruta.with_suffix(".tmp")
    temporal.write_text(json.dumps(datos, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    temporal.replace(ruta)


def ensamblar(plano, anterior):
    import numpy as np
    from cama import ESCALA, Tela, bloque, cama_blanda
    from construir_cocina import distancia_cajas, limites
    from cocina_volumen import trasladar
    from ensambles import giro_y
    from linea_v2 import cocina

    grupos, alturas, contactos = anterior.ensamble(plano)

    def catalogo(nombre):
        return leer(cocina.CATALOGO / nombre / "guion.json")["parametros"]

    def colocar(nombre, piezas):
        x, z = plano["muebles"][nombre]
        grupos[nombre] = [trasladar(p, np.array([x, 0, z])/ESCALA, "") for p in piezas]

    p = catalogo("cama")
    piezas, cama = cama_blanda(p, base_nueva=True)
    med = {g.pieza.nombre: limites([g], ESCALA) for g in piezas}
    c = med["cama_colchon_blando"]
    laterales = [med[f"cama_costado_{s}"] for s in (-1, 1)]
    frente = med["cama_frente"]
    cama["base"] = dict(
        hueco_izq_mm=float(c[0, 0]-laterales[0][1, 0]),
        hueco_der_mm=float(laterales[1][0, 0]-c[1, 0]),
        hueco_pie_mm=float(c[0, 2]-frente[1, 2]),
        hundimiento_entre_costados_mm=float(laterales[1][1, 1]-c[0, 1]))
    if min(cama["base"].values()) <= 0:
        raise ValueError(f"El colchón debe entrar entre los costados: {cama['base']}")
    if (any(a["triangulos_interiores"] for a in cama["tela"]["contactos"].values())
            or cama["tela"]["cruces_propios"]["pares_con_cruce"]):
        raise ValueError(f"La cobija atraviesa la cama nueva: {cama['tela']['contactos']}")
    colocar("cama", piezas)

    p = catalogo("buro")
    w, d, h = (p[k] for k in ("ancho", "fondo", "alto"))
    e, nivel, frente = 20, h*.63, -d/2
    plano_frontal = frente+2
    hueco = 4
    piso_cajon, techo_cajon = nivel+hueco, h-e-hueco

    def pieza(nombre, centro, tamaño, radio=3):
        return bloque("buro_"+nombre, centro, tamaño, radio, ESCALA)

    lados = [pieza(f"costado_{s}", [s*(w-e)/2, (h-e)/2, 0], [e, h-e, d]) for s in (-1, 1)]
    cubierta = pieza("cubierta", [0, h-e/2, 0], [w, e, d], 4)
    cuerpo = [*lados, cubierta,
              pieza("travesano", [0, nivel-e/2, 0], [w-2*e, e, d-2]),
              pieza("repisa", [0, 88, 2], [w-2*e, e, d-22]),
              pieza("trasera", [0, (h-e)/2, d/2-e/2], [w-2*e, h-e, e])]
    y = (piso_cajon+techo_cajon)/2
    frente_cajon = pieza("frente_cajon", [0, y, plano_frontal+e/2],
                        [w-2*(e+hueco), techo_cajon-piso_cajon, e])
    tirador = pieza("tirador", [0, y+14, plano_frontal-7], [116, 14, 14], 5)
    tirador_z = limites([tirador], ESCALA)[1, 2]
    extremos_lados, extremos_cubierta = limites(lados, ESCALA), limites([cubierta], ESCALA)
    datos_buro = dict(apertura_mm=plano["buro_apertura_mm"], holgura_panel_mm=hueco,
                      retranqueo_panel_mm=plano_frontal-frente,
                      desalineacion_cubierta_mm=float(np.abs(extremos_lados[:, 0]-extremos_cubierta[:, 0]).max()),
                      error_contacto_tirador_mm=float(abs(tirador_z-plano_frontal)))
    colocar("buro", [*cuerpo, frente_cajon, tirador])

    angulo = -36
    silla = []
    for q in catalogo("silla_barrotes")["piezas"]:
        nombre = q["nombre"]
        x, y, z = q["en"]
        ancho, alto, largo = q["tam"]
        radio = min(4, min(q["tam"])*.18)
        if nombre == "asiento":
            z += 17
            radio = 10
        elif nombre == "travesano_superior":
            radio = 7
        elif nombre.startswith("barrote"):
            ancho -= 3
            y -= 3
            alto += 2
        centro = np.array([x, y+alto/2, z]) @ giro_y(angulo).T
        silla.append(bloque("silla_"+nombre, centro, [ancho, alto, largo], radio, ESCALA, giro=angulo))
    delantera = np.array([0, 398, -208]) @ giro_y(angulo).T
    silla.append(bloque("silla_faldon_delantero", delantera, [332, 38, 24], 4, ESCALA, giro=angulo))
    colocar("silla", silla)

    cajas = {n: limites(ps, ESCALA) for n, ps in grupos.items()}
    apoyo = {n: float(b[0, 1]-alturas[n]) for n, b in cajas.items()}
    pared = {n: float(min(plano["pared_z"]-b[1, 2], b[0, 0]-plano["pared_x"])) for n, b in cajas.items()}
    formas = {}
    for nombre, lista in grupos.items():
        cajas_locales = []
        for parte in lista:
            if isinstance(parte, Tela):
                caras = parte.triangulos*ESCALA
                cajas_locales.extend(np.stack((caras.min(1), caras.max(1)), axis=1))
            else:
                cajas_locales.append(limites([parte], ESCALA))
        formas[nombre] = np.asarray(cajas_locales)

    def distancia_entre_grupos(a, b):
        pa, pb = formas[a][:, None], formas[b][None, :]
        delta = np.maximum(np.maximum(pa[:, :, 0]-pb[:, :, 1], pb[:, :, 0]-pa[:, :, 1]), 0)
        return float(np.linalg.norm(delta, axis=2).min())

    espacios = {f"{a}/{b}": distancia_entre_grupos(a, b) for i, a in enumerate(grupos)
                for b in list(grupos)[i+1:] if set((a, b)) not in ({"buro", "lampara_buro"}, {"buro", "celular"})}
    if max(map(abs, apoyo.values())) > 1e-7 or min(*pared.values(), *espacios.values()) <= 0:
        raise ValueError(dict(apoyo=apoyo, pared=pared, espacios=espacios))
    contactos.update(apoyos_mm=apoyo, distancias_entre_objetos_mm=espacios, holgura_paredes_mm=pared)
    contactos["ensambles"].update(cama=cama, buro=datos_buro,
                                 silla=dict(piezas=len(silla), faldon_delantero=True))
    return grupos, alturas, contactos


def dibujar_lote(plano, carpeta, inicio, fin):
    import importlib.util

    sys.path.insert(0, str(AQUI))
    from cama import Entintador, cocina, peso_cama
    from linea_v2 import plano_en

    spec = importlib.util.spec_from_file_location("recamara_t43", ANTERIOR / "generar.py")
    anterior = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(anterior)
    cocina.torch.set_num_threads(2)
    grupos, alturas, contactos = ensamblar(plano, anterior)
    anterior.marcar_apoyos(grupos, alturas)
    guardar(carpeta / "contactos.json", contactos)
    piezas = [p for ps in grupos.values() for p in ps]
    fondo = anterior.lineas_del_cuarto(plano)
    mano = Entintador()

    def pesos(nombre, linea, tamaño):
        if nombre.startswith(("cama_colchon", "cama_almohada", "cama_cobija")):
            return peso_cama(nombre, linea, tamaño)
        return anterior.peso_recamara(nombre, linea, tamaño)

    for k in range(inicio, fin):
        png, json_ruta = carpeta / f"{k:03}.png", carpeta / f"{k:03}.json"
        if png.is_file() and json_ruta.is_file():
            continue
        vista = plano_en(plano, k/(plano["dibujos"]-1))
        imagen, datos = mano.dibujar(piezas, vista, True, [fondo], pesos=pesos)
        entintadas = {t["pieza"] for t in datos["trazos"]}
        datos["grupos_entintados"] = {n: sum(p.pieza.nombre in entintadas for p in ps) for n, ps in grupos.items()}
        temporal = png.with_suffix(".tmp")
        imagen.save(temporal, format="PNG")
        temporal.replace(png)
        guardar(json_ruta, datos)
        print(f"Recámara: dibujo {k+1}/{plano['dibujos']}", flush=True)


def codificar(plano, carpeta):
    from PIL import Image, ImageDraw, ImageFont

    sys.path.insert(0, str(PROYECTO / "nivel_8_linea_limpia/volumen"))
    from video_linea import ver_video

    n, fps = plano["dibujos"], plano["dibujos_por_segundo"]
    cuadros = [leer(carpeta / f"{i:03}.json") for i in range(n)]
    desacuerdos = sum(c["desacuerdos"] for c in cuadros)
    comparaciones = sum(c["comparaciones"] for c in cuadros)
    if desacuerdos or not comparaciones:
        raise ValueError(f"Visibilidad: {desacuerdos} desacuerdos en {comparaciones} comparaciones.")
    if any(not all(c["grupos_entintados"].values()) for c in cuadros):
        raise ValueError("Algún mueble no aparece en la toma.")
    with TemporaryDirectory(dir=AQUI, prefix=".recamara_") as d:
        temp = Path(d)
        mp4 = temp / "recamara.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-framerate", str(fps),
                        "-i", str(carpeta/"%03d.png"), "-an", "-vf", f"fps={2*fps}", "-c:v", "libx264",
                        "-threads", "2", "-pix_fmt", "yuv420p", "-qp", "17", "-g", "1", "-movflags",
                        "+faststart", str(mp4)], check=True)
        video = ver_video(mp4, *plano["cuadro"], fps*2, n)
        png = carpeta / f"{n//2:03}.png"
        shutil.copyfile(png, temp/"recamara.png")
        hoja = Image.new("RGB", (1600, 494), "white")
        texto = ImageDraw.Draw(hoja)
        for i, (titulo, ruta) in enumerate([("Recámara anterior", ANTERIOR/"recamara.png"),
                                             ("Recámara con los ajustes de T45", png)]):
            with Image.open(ruta) as original:
                imagen = original.convert("RGB")
            imagen.thumbnail((790, 446), Image.Resampling.LANCZOS)
            hoja.paste(imagen, (i*800+5, 42))
            texto.text((i*800+16, 8), titulo, fill="black", font=ImageFont.truetype("arial.ttf", 23))
        hoja.save(temp/"recamara_antes_y_despues.png")
        guardar(temp/"medidas_recamara.json",
                dict(plano=plano, contactos=leer(carpeta/"contactos.json"), comparaciones=comparaciones,
                     desacuerdos=desacuerdos, video=video, cuadros=cuadros))
        for archivo in temp.iterdir():
            archivo.replace(AQUI / archivo.name)
    print(f"Recámara comprobada: {n*2} cuadros, {comparaciones} pruebas de visibilidad.", flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--lote", nargs=2, type=int, metavar=("INICIO", "FIN"))
    cli.add_argument("--previa", action="store_true")
    args = cli.parse_args()
    plano = leer(ANTERIOR/"plano.json")
    plano["buro_apertura_mm"] = 0
    fuentes = [AQUI / n for n in ("recamara.py", "cama.py", "tela.py")]
    fuentes += [ANTERIOR/"generar.py", ANTERIOR/"plano.json"]
    fuentes += [PROYECTO/"catalogo_objetos"/n/"guion.json"
                for n in ("cama", "buro", "lampara_buro", "ropero", "celular", "silla_barrotes")]
    firma = sha256(b"".join(p.read_bytes() for p in fuentes)).hexdigest()[:12]
    carpeta = AQUI / f".cuadros_{firma}"
    carpeta.mkdir(exist_ok=True)
    n = plano["dibujos"]
    if args.lote is not None:
        inicio, fin = args.lote
        if not 0 <= inicio < fin <= n:
            cli.error("El lote debe quedar dentro de los dibujos del plano.")
        dibujar_lote(plano, carpeta, inicio, fin)
        return
    if args.previa:
        dibujar_lote(plano, carpeta, n//2, n//2+1)
        print(carpeta / f"{n//2:03}.png")
        return
    for i in range(0, n, 8):
        fin = min(n, i+8)
        if all((carpeta/f"{k:03}.png").is_file() and (carpeta/f"{k:03}.json").is_file()
               for k in range(i, fin)):
            continue
        argumentos = [sys.executable, "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()),
                      "--lote", str(i), str(fin)]
        subprocess.run(argumentos, check=True)
    codificar(plano, carpeta)


if __name__ == "__main__":
    main()
