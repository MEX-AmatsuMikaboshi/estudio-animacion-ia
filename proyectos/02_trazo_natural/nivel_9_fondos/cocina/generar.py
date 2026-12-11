"""Dibuja la cocina cuadro a cuadro, con el director v6 y sin usar la GPU."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
CATALOGO = PROYECTO / "catalogo_objetos"
sys.path[:0] = [str(AQUI), str(CATALOGO), str(PROYECTO / "nivel_6_color"),
                str(PROYECTO / "nivel_4_3d/escena_permanencia")]

from taza.generar import director, torch, v
from construir_cocina import Cocina, triangulos
from ensambles import Caja
from profundidad import Auditoria, profundidad_de_guia
from trazo_linea_limpia import Estilo, pintar_tinta
import pintar_color as color


class Vista(v.Vista):
    def __init__(self, plano, avance, escala):
        inicio, fin = np.array((plano["ojo_inicio"], plano["ojo_fin"]))
        u = avance**2 * (3 - 2 * avance)
        self.ojo = (inicio + u * (fin - inicio)) / escala
        self.pivote = np.asarray(plano["mira"]) / escala
        direccion = self.pivote - self.ojo
        frente = color.unitarios(direccion)
        derecha = color.unitarios(np.cross([0, 1, 0], frente))
        self.giro = np.stack((derecha, np.cross(frente, derecha), frente))
        self.cam = v.td.e3.Camara(distancia=np.linalg.norm(direccion))
        self.escala = v.LADO / (2*np.tan(np.radians(plano["campo_horizontal_grados"] / 2)))


def estilo(nombre, linea):
    marca = linea.extra["nombre"]
    primer_termino = nombre.startswith(("mesa_", "silla_", "plato_", "taza_"))
    fino = marca.startswith(("aro_", "marca_", "unión", "boca_desague", "fondo", "borde_interior"))
    pared = nombre.startswith(("mueble_", "encimera_"))
    if nombre.startswith(("tenedor", "cuchara")):
        return Estilo(1.20, (69, 82, 78), afinar=True)
    if nombre.startswith("ficus_"):
        interior = marca.endswith(".central") or marca.startswith("peciolo_")
        return Estilo(.82 if interior else 1.35, (57, 78, 54), afinar=interior)
    grosor = 1.08 if fino else (2.15 if primer_termino else 1.67)
    tono = (67, 71, 57) if pared else (37, 49, 45)
    return Estilo(grosor, tono, curva=linea.sub != "arista", afinar=fino)


def sombras(x, z, huellas, receptor):
    total = np.zeros(x.shape, dtype=np.float32)
    medidas = {}
    for nombre, regiones in huellas.items():
        sombra = np.zeros(x.shape, dtype=np.float32)
        for i, (bajo, alto) in enumerate(regiones):
            penumbra = 33 if receptor == "piso" else 8
            intensidad = 36 if receptor == "piso" else 25
            if i == len(regiones)-1 and nombre == "mueble":
                penumbra, intensidad = 45, 24
            if i == 1 and nombre.startswith("plato"):
                penumbra, intensidad = 13, 16
            dx, dz = np.array([x, z]) - ((alto+bajo)/2 + [penumbra*.20, -penumbra*.24]).reshape(
                (2,) + (1,)*x.ndim)
            rx, rz = (alto - bajo) / 2
            if nombre.startswith(("plato", "taza")):
                borde = (np.hypot(dx/rx, dz/rz) - 1).clip(0) * min(rx, rz)
            else:
                borde = np.hypot(np.maximum(abs(dx)-rx, 0), np.maximum(abs(dz)-rz, 0))
            corto = intensidad * np.exp(-(borde / penumbra)**2)
            sombra = np.maximum(sombra, corto)
        total += sombra
        medidas[nombre] = sombra
    return total.clip(0, 64), medidas


def caja_mascara(x, y, centro, tam):
    return (abs(x-centro[0]) <= tam[0]/2) & (abs(y-centro[1]) <= tam[1]/2)


def fondo(vista, escena, inv):
    lado = inv.shape[0]
    pix = (np.arange(lado, dtype=np.float32) + .5 - lado/2) / color.MUESTRAS
    giro = vista.giro.astype(np.float32)
    rayos = giro[2] + pix[None, :, None] / vista.escala*giro[0] - pix[:, None, None] / vista.escala*giro[1]
    ojo = (vista.ojo * escena.escala).astype(np.float32)
    pared, piso = (np.full(inv.shape, np.inf, dtype=np.float32) for _ in range(2))
    np.divide(escena.plano["pared_z"]-ojo[2], rayos[..., 2], where=rayos[..., 2]>1e-6, out=pared)
    np.divide(escena.plano["piso"]["y"]-ojo[1], rayos[..., 1], where=rayos[..., 1]<-1e-6, out=piso)
    es_piso = piso < pared
    d = np.minimum(pared, piso)
    if not np.isfinite(d).all():
        raise ValueError("Un rayo de la cámara sale del fondo construido.")
    x, y, z = (ojo + d[..., None] * rayos).transpose(2, 0, 1)
    rgb = np.where(es_piso[..., None], [204, 170, 138], [239, 230, 207]).astype(np.float32)
    rgb += (8*np.tanh(-(x+400)/1500)+4*np.tanh((y-700)/650))[..., None]

    fila = np.floor(z/186)
    duela = np.minimum(abs((z+93)%186-93), abs((x+(fila%3)*457+685.5)%1371-685.5))
    rgb -= (es_piso*(15*np.clip((3.8-duela)/3., 0, 1) + 3*(fila%3)))[..., None]
    pared_a_la_vista = ~es_piso
    rgb[pared_a_la_vista & (y < 96)] = (169, 149, 122)
    rgb[pared_a_la_vista & (abs(y-96) < 2.8)] = (142, 128, 108)

    azulejo = pared_a_la_vista & (y >= 850) & (y <= 1325) & (x >= -1570) & (x <= 733)
    ladrillo = np.floor((y-850)/115)
    junta = np.minimum(abs((y-850+57.5)%115-57.5), abs((x+(ladrillo%2)*117+117)%234-117))
    matiz = 4*(ladrillo%2) - 15*np.clip((3-junta)/2.1, 0, 1)
    rgb[azulejo] = np.array([213, 220, 201]) + matiz[azulejo, None]

    centro = [-862, 1794]
    marco = pared_a_la_vista & caja_mascara(x, y, centro, [1240, 862])
    cristal = marco & caja_mascara(x, y, centro, [1166, 786])
    montante = cristal & ((abs(x-centro[0]) < 12) | (abs(y-1750) < 10))
    rgb[marco] = (155, 160, 131)
    tono = np.clip((y[cristal]-1390)/790, 0, 1)
    rgb[cristal] = np.array([185, 208, 197]) + tono[:, None] * [27, 17, 21]
    colina = 1520 + 38*np.sin(x/185) + 14*np.sin(x/73)
    rgb[cristal & (y < colina)] = (164, 191, 170)
    rgb[montante] = (174, 175, 144)
    repisa = pared_a_la_vista & caja_mascara(x, y, [centro[0], 1347], [1290, 40])
    rgb[repisa] = (174, 149, 110)

    sombra, grupos = sombras(x, z, escena.sombras["piso"], "piso")
    rgb -= (es_piso*sombra)[..., None]
    alcance = np.s_[(lado - lado*9//16)//2 : (lado + lado*9//16)//2, :]
    visible = es_piso & (inv == 0)
    medidas = {nombre: float(np.max(s[alcance][visible[alcance]], initial=0)) for nombre, s in grupos.items()}
    return rgb, medidas


class Dibujante:
    def __init__(self, plano):
        self.plano, self.escena = plano, Cocina(plano, CATALOGO)
        self.taller, self.pincel = director.Taller(), director.Pincel()
        self.ancho, alto = plano["cuadro"]
        self.recorte = (0, (self.ancho-alto)//2, self.ancho, (self.ancho+alto)//2)
        tr = [triangulos(p) for p in self.escena.piezas]
        self.vertices = np.vstack([p.vertices for p in self.escena.piezas])
        # Los ensamblajes vienen de varios constructores. Se pinta la cara con la orientación hacia la cámara.
        self.triangulos = np.concatenate([t for grupo in tr for t in (grupo, grupo[:, ::-1])])
        self.regiones = np.repeat(np.arange(len(tr)), [len(t)*2 for t in tr])
        self.paleta = np.asarray(self.escena.paleta, dtype=float)
        self.normales = color.unitarios(np.cross(self.triangulos[:, 1]-self.triangulos[:, 0],
                                                self.triangulos[:, 2]-self.triangulos[:, 0]))
        self.cajas = np.array([isinstance(p, Caja) for p in self.escena.piezas])
        self.ids = {p.pieza.nombre: i for i, p in enumerate(self.escena.piezas)}

    def colorear(self, vista):
        inv, triangulo, region = color.rasterizar(vista, self.triangulos, self.regiones, v.LADO)
        rgb, medidas = fondo(vista, self.escena, inv)
        y, x = np.nonzero(region >= 0)
        piezas = region[y, x]
        mm = color.posiciones(vista, (x+.5)/color.MUESTRAS, (y+.5)/color.MUESTRAS,
                             1/inv[y, x], v.LADO) * self.escena.escala
        normal = self.normales[triangulo[y, x]]
        luz = np.clip(normal @ [-.48, .79, -.38], -1, 1)
        tono = (self.cajas[piezas] * (15*luz-5) + 6*np.tanh(-(mm[:, 0]+500)/850))
        interiores = piezas == self.ids["fregadero_tarja"]
        tono -= interiores * np.clip((self.plano["cubierta_y"]-mm[:, 1])/5, 0, 30)
        for i, servicio in enumerate(self.plano["servicios"], 1):
            taza = piezas == self.ids[f"taza_{i}_cuerpo"]
            borde = mm[taza][:, [0, 2]] - servicio["taza"]
            normal_taza = normal[taza]
            radial = np.einsum("ij,ij->i", normal_taza[:, [0, 2]], borde)
            cazo = (radial < -1) | ((normal_taza[:, 1] > .8) & (np.linalg.norm(borde, axis=1) < 28))
            tono[taza] -= cazo * 29
        rango = (inv.shape[0]-inv.shape[0]*9//16)//2
        en_foto = (y >= rango) & (y < inv.shape[0]-rango)
        for receptor, claves in (("mesa", ["mesa_tablero"]),
                                 ("encimera", [k for k in self.ids if k.startswith("encimera_")])):
            m = np.isin(piezas, [self.ids[k] for k in claves]) & (normal[:, 1]>.8)
            sombra, detalle = sombras(mm[m, 0], mm[m, 2], self.escena.sombras[receptor], receptor)
            tono[m] -= sombra
            medidas.update({k: float(s[en_foto[m]].max(initial=0)) for k, s in detalle.items()})
        rgb[y, x] = self.paleta[piezas] + tono[:, None]
        imagen = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize(
            (self.ancho, self.ancho), Image.Resampling.BICUBIC)
        a_vista = set(np.unique(piezas[en_foto]))
        return imagen, medidas, a_vista

    def cuadro(self, avance):
        e = self.escena
        vista = Vista(self.plano, avance, e.escala)
        solidos = {p.pieza.nombre: p.solido(vista) for p in e.piezas}
        auditoria = Auditoria(vista, solidos)
        grupos, omisiones = [], {}
        for p in e.piezas:
            nombre = p.pieza.nombre
            propias = (nombre,) if isinstance(p, Caja) else ()
            if nombre.startswith("encimera_"):
                propias = tuple(k for k in solidos if k.startswith("encimera_"))
            lineas, _ = auditoria.recortar(p.pieza, p.guias(vista), propias)
            if nombre.startswith("encimera_"):
                # Los cuatro bloques son una única cubierta con un hueco. Sólo se entinta su borde exterior.
                linea_exterior = []
                for linea in lineas:
                    xyz = linea.P3 * e.escala
                    x0, z0 = self.plano["mueble_xz"]
                    juntas_x = np.isclose(abs(xyz[:, 0]-e.centro_hueco[0]), e.tam_hueco[0]/2)
                    juntas_z = np.isclose(abs(xyz[:, 2]-e.centro_hueco[1]), e.tam_hueco[1]/2)
                    if not ((juntas_x.all() or juntas_z.all()) and
                            not (np.isclose(abs(xyz[:, 0]-x0), 700).all()
                                 or np.isclose(abs(xyz[:, 2]-z0), 325).all())):
                        linea_exterior.append(linea)
                lineas = linea_exterior
            grupos.append((p.pieza, lineas))
            omisiones[nombre] = propias or (nombre,)

        semilla = self.plano["semilla"]
        plan, lado = self.pincel.planear_escena(self.taller, grupos, semilla)
        dibujo, _ = self.taller.dibujar(plan, lado, semilla+5000)
        self.pincel.ajustar_dibujo(dibujo, plan, lado)
        tinta, trazos = pintar_tinta(grupos, plan, dibujo, auditoria, omisiones, estilo, v.LADO,
                                     self.ancho, profundidad_de_guia)
        base, contacto, visibles = self.colorear(vista)
        formulas = {nombre: any(self.ids[p.pieza.nombre] in visibles for p in piezas)
                    for nombre, (piezas, _) in e.grupos.items()}
        y0, y1 = np.array(self.recorte)[[1, 3]] * (v.LADO/self.ancho)
        xy = vista.proyectar(self.vertices)
        margen = min(xy[:, 0].min(), v.LADO-xy[:, 0].max(), xy[:, 1].min()-y0, y1-xy[:, 1].max())
        entintados = {nombre for nombre, _, xy, _, _ in trazos
                      if np.any((xy[:, 0] >= 0) & (xy[:, 0] < v.LADO) & (xy[:, 1] >= y0) & (xy[:, 1] < y1))}
        cantidad = {nombre: sum(p.pieza.nombre in entintados for p in piezas)
                    for nombre, (piezas, _) in e.grupos.items()}
        imagen = color.componer(base.crop(self.recorte), tinta.crop(self.recorte), tinta=(38, 48, 43))
        datos = dict(comparaciones=auditoria.muestras, desacuerdos=auditoria.desacuerdos,
                     color_visible=formulas, piezas_entintadas=cantidad,
                     sombras_niveles_rgb={k: round(val, 3) for k, val in contacto.items()},
                     margen_encuadre_px=round(float(margen*self.ancho/v.LADO), 3))
        return imagen, datos


def tira(salida, muestras):
    hoja = Image.new("RGB", (1280, 410), (246, 242, 230))
    rotulo = ImageDraw.Draw(hoja)
    for i, (n, imagen) in enumerate(muestras):
        x, y = i % 4 * 320, i // 4 * 205
        hoja.paste(imagen, (x, y))
        rotulo.text((x+8, y+184), f"Dibujo {n+1}", font=v.td._fuente(15), fill=(49, 58, 50))
    hoja.save(salida)


def generar(plano, salida, solo_foto):
    artista = Dibujante(plano)
    cuadros, muestras = [], []
    n, fps = plano["dibujos"], plano["dibujos_por_segundo"]
    if solo_foto:
        imagen, datos = artista.cuadro(.5)
        imagen.save(salida / "cocina.png")
        cuadros.append(datos)
        metadatos = {}
    else:
        ruta = salida / "cocina.mp4"
        ancho, alto = plano["cuadro"]
        seleccion = set(np.linspace(0, n-1, 8).round().astype(int))
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{ancho}x{alto}", "-r", str(fps), "-i", "pipe:0", "-an", "-vf", f"fps={2*fps}",
               "-c:v", "libx264", "-threads", "3", "-pix_fmt", "yuv420p", "-crf", "17", "-movflags", "+faststart", str(ruta)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as video:
            for i in range(n):
                imagen, datos = artista.cuadro(i/(n-1))
                cuadros.append(datos)
                if i in seleccion:
                    muestras.append((i, imagen.resize((320, 180), Image.Resampling.LANCZOS)))
                if i == n//2:
                    imagen.save(salida / "cocina.png")
                video.stdin.write(imagen.tobytes())
                if i % 4 == 0:
                    print(f"Cocina: dibujo {i+1} de {n}", flush=True)
            video.stdin.close()
            if video.wait() != 0:
                raise RuntimeError("FFmpeg no terminó la codificación.")
        metadatos = json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
             "stream=nb_read_frames,width,height,r_frame_rate", "-of", "json", str(ruta)]))["streams"][0]
        if (metadatos["width"], metadatos["height"], metadatos["r_frame_rate"], int(metadatos["nb_read_frames"])) != (
                ancho, alto, f"{2*fps}/1", 2*n):
            raise ValueError(metadatos)
        tira(salida / "tira.png", muestras)

    nombres = artista.escena.grupos
    sombras_min = {k: min(c["sombras_niveles_rgb"][k] for c in cuadros) for k in nombres}
    errores = artista.escena.contactos
    resumen = dict(modo="línea limpia a color", dibujos=len(cuadros), video=metadatos,
                   comparaciones=sum(sum(c["comparaciones"].values()) for c in cuadros),
                   desacuerdos=sum(sum(c["desacuerdos"].values()) for c in cuadros),
                   mayor_error_apoyo_mm=round(max(c["error_mm"] for c in errores["contactos"].values()), 7),
                   menor_holgura_mm=round(min(errores["holguras_mm"].values()), 5),
                   menor_margen_encuadre_px=min(c["margen_encuadre_px"] for c in cuadros),
                   sombras_min_rgb=sombras_min,
                   dibujos_con_todos=sum(all(c["color_visible"].values()) and all(c["piezas_entintadas"].values())
                                         for c in cuadros))
    v.guardar(salida / "medidas.json", dict(plano=plano, resumen=resumen, contactos=errores, cuadros=cuadros))
    print(json.dumps(resumen, ensure_ascii=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solo-foto", action="store_true")
    parser.add_argument("--salida", type=Path)
    args = parser.parse_args()
    salida = args.salida or (AQUI / "previa" if args.solo_foto else AQUI)
    salida.mkdir(parents=True, exist_ok=True)
    plano = json.loads((AQUI / "plano.json").read_text(encoding="utf-8"))
    color.MUESTRAS = 3
    torch.set_num_threads(3)
    with TemporaryDirectory(dir=salida, prefix=".cocina_") as tmp:
        generar(plano, Path(tmp), args.solo_foto)
        for archivo in Path(tmp).iterdir():
            shutil.move(archivo, salida / archivo.name)


if __name__ == "__main__":
    main()
