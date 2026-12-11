"""Genera la escena de la taza y el plato en CPU, con la mano de línea limpia."""
import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["OMP_NUM_THREADS"] = "2"

import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
FONDO = PROYECTO / "nivel_9_fondos/cocina"
sys.path.insert(0, str(FONDO))
import generar as cocina
from construir_cocina import Malla, distancia_cajas, limites, triangulos
from ensambles import Superficie, anillo, curva
from profundidad import Guia
from taza.generar import Taza
sys.path.insert(0, str(AQUI))
from movimiento import LADOS_PLATO, Recorrido


TAZA = ("taza_accion_cuerpo", "taza_accion_asa")
PLATO = "plato_accion"
TAMANIO_VINETA = (480, 270)


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def guardar(ruta, contenido):
    ruta.write_text(json.dumps(contenido, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class Escena(cocina.Dibujante):
    def __init__(self, plano):
        fondo = leer(FONDO / "plano.json")
        fondo.update(servicios=[], ojo_inicio=plano["ojo"], ojo_fin=plano["ojo"], mira=plano["mira"],
                     semilla=plano["semilla"], campo_horizontal_grados=plano["campo_horizontal_grados"])
        super().__init__(fondo)
        e = self.escena
        self.tablero = limites(e.grupos["mesa"][0][:1], e.escala)
        x, z = plano["plato_xz_mm"]
        self.centro = np.array([x, self.tablero[1, 1], z])
        self.taza = Taza.desde_guion(e.cargar("taza"))
        self.mallas = self.taza.mallas()
        self.recorrido = Recorrido(plano, self.taza.base_exterior)
        perfil = [(0, 0), *reversed(plano["plato_perfil_radio_y_mm"])]
        aros = [(anillo(r, h, LADOS_PLATO)+self.centro) / e.escala for r, h in perfil]
        detalles = [curva(aros[3], "aro_filete_exterior"), curva(aros[-2], "aro_fondo_plato")]
        self.plato = Superficie(PLATO, aros, detalles)
        self.otros = dict(e.grupos)
        e.agregar(PLATO, [self.plato], [(242, 231, 203)], "mesa")
        fijas = list(e.piezas)
        self.colores = np.array([*e.paleta, (79, 154, 152), (79, 154, 152)], dtype=float)
        self.ids = {nombre: i for i, nombre in enumerate([p.pieza.nombre for p in fijas] + list(TAZA))}
        self.vista = cocina.Vista(self.plano, 0., e.escala)
        self.fijas_dibujo = [p for p in fijas if self.en_campo(p)]
        self.tr_fijas, self.reg_fijas = self.triangulacion(self.fijas_dibujo)
        self.p = None

    def en_campo(self, pieza):
        ancho, alto = self.plano["cuadro"]
        x, y, z = self.vista.a_camara(pieza.vertices).T
        dx = (cocina.v.LADO/2 + 12) / self.vista.escala
        dy = (cocina.v.LADO*alto/(2*ancho) + 12) / self.vista.escala
        fuera = (z <= 0).all() or any((d > 0).all() for d in (x-z*dx, -x-z*dx, y-z*dy, -y-z*dy))
        if not fuera and np.any(z <= 0):
            raise ValueError(f"{pieza.pieza.nombre} cruza el plano de cámara.")
        return not fuera

    def triangulacion(self, piezas):
        tr = [triangulos(p) for p in piezas]
        mallas = np.concatenate([t for grupo in tr for t in (grupo, grupo[:, ::-1])])
        regiones = np.repeat([self.ids[p.pieza.nombre] for p in piezas], [len(g)*2 for g in tr])
        return mallas, regiones

    def pose_taza(self, pose):
        escala = self.escena.escala

        def mundo(xyz):
            return (pose.transformar(xyz) + self.centro)/escala

        guias = self.taza.guias((self.vista.ojo*escala - self.centro
                                - [pose.x, pose.y, 0.]) @ pose.rotacion())
        return [Malla(nombre, mundo(m.vertices), mundo(m.triangulos),
                      lambda vista, g=g: [Guia(mundo(p), tipo, n, cerrada) for n, p, tipo, cerrada in g])
                for nombre, m, g in zip(TAZA, self.mallas, guias, strict=True)]

    def medir(self, tiempos):
        e, r = self.escena, self.recorrido
        datos = r.medir(self.mallas, self.tablero, self.centro, tiempos)
        datos["cota_apoyo_independiente_plato_mm"] = float(abs(limites([self.plato], e.escala)[0, 1]
                                                              - self.tablero[1, 1]))
        malla = np.vstack([m.vertices for m in self.mallas])
        # Volumen conservador que incluye todo lo que barre la taza y el plato.
        alto = malla[:, 1].max()
        radio = np.hypot(malla[:, 0], malla[:, 1]).max()
        radio_plato = r.radios[-1]
        barrido = np.array([[min(r.x_inicio-radio, -radio_plato), 0, -radio_plato],
                            [max(radio, radio_plato), alto+2*r.alturas[0], radio_plato]]) + self.centro
        holguras = {k: distancia_cajas(barrido, limites(pp, e.escala))
                    for k, (pp, _) in self.otros.items() if k != "mesa"}
        datos["holgura_otros_objetos_mm"] = min(holguras.values())
        if datos["holgura_otros_objetos_mm"] <= .01 or datos["cota_apoyo_independiente_plato_mm"] > .01:
            raise ValueError(datos)
        return datos

    def cuadro(self, pose):
        self.p = pose
        piezas = self.pose_taza(pose)
        self.escena.piezas = self.fijas_dibujo + piezas
        self.escena.grupos["taza_accion"] = piezas, pose.apoyo
        self.vertices = np.vstack([p.vertices for p in self.escena.piezas])
        tr, reg = self.triangulacion(piezas)
        self.triangulos = np.concatenate((self.tr_fijas, tr))
        self.regiones = np.r_[self.reg_fijas, reg]
        self.normales = cocina.color.unitarios(np.cross(self.triangulos[:, 1]-self.triangulos[:, 0],
                                                       self.triangulos[:, 2]-self.triangulos[:, 0]))
        imagen, datos = super().cuadro(0.)
        return imagen, datos

    def colorear(self, vista):
        e, p, col = self.escena, self.p, cocina.color
        inv, tr, grupos = col.rasterizar(vista, self.triangulos, self.regiones, cocina.v.LADO)
        rgb, sombras = cocina.fondo(vista, e, inv)
        y, x = np.nonzero(grupos >= 0)
        ids = grupos[y, x]
        px, py = (x+.5)/col.MUESTRAS, (y+.5)/col.MUESTRAS
        mm = col.posiciones(vista, px, py, 1/inv[y, x], cocina.v.LADO) * e.escala
        normal = self.normales[tr[y, x]]
        luz = normal @ [-.45, .78, -.43]
        tono = 15*luz-5 + 6*np.tanh(-(mm[:, 0]+500)/850)
        tarja = ids == self.ids["fregadero_tarja"]
        tono[tarja] -= np.clip((self.plano["cubierta_y"]-mm[tarja, 1])/5, 0, 30)
        cuerpo, asa = (ids == self.ids[n] for n in TAZA)
        local = mm[cuerpo]-self.centro-[p.x, p.y, 0.]
        radial = np.einsum("ij,ij->i", normal[cuerpo][:, [0, 2]], local[:, [0, 2]])
        hueco = (radial < -1) | ((normal[cuerpo, 1] > .74) & (np.linalg.norm(local[:, [0, 2]], axis=1) < 33))
        tono[cuerpo] -= hueco * 35
        ceramica = cuerpo | asa
        tono[ceramica] += np.select((luz[ceramica] > .83, luz[ceramica] < -.10), (18., -11.))

        plato = ids == self.ids[PLATO]
        mesa = (ids == self.ids["mesa_tablero"]) & (normal[:, 1] > .8)
        xz = mm[:, [0, 2]] - self.centro[[0, 2]]
        r = np.linalg.norm(xz, axis=1)
        # Dos filetes esmaltados, más una sombra de oclusión suave en el borde exterior.
        tono[plato] -= 27*np.exp(-((r[plato]-115.5)/1.6)**2) + 11*np.exp(-((r[plato]-68)/1.8)**2)
        tono[mesa] -= 23*np.exp(-(np.maximum(r[mesa]-125, 0)/8)**2)
        z = mm[mesa, 2]
        tono[mesa] -= 4*(.5+.5*np.sin(.19*z+.40*np.sin(mm[mesa, 0]*.04)))**5
        dentro = (py >= cocina.v.LADO*7/32) & (py < cocina.v.LADO*25/32)
        for nombre, m in (("taza_sobre_mesa", mesa), ("taza_sobre_plato", plato)):
            xc, zc = xz[m].T
            r_sombra = np.hypot((xc-p.x-2)/np.cos(p.angulo), zc+2)
            receptor = mm[m, 1]-self.centro[1]
            altura_base = p.y + np.tan(p.angulo)*(xc-p.x)
            aire = (altura_base-receptor).clip(0)
            huella = np.maximum(r_sombra-self.taza.base_exterior, 0)
            sombra = 43*np.exp(-(huella/(6.7+aire*.5))**2-aire/9.)
            tono[m] -= sombra
            sombras[nombre] = float(sombra[dentro[m]].max(initial=0))
        rgb[y, x] = self.colores[ids] + tono[:, None]
        imagen = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize(
            (self.ancho, self.ancho), Image.Resampling.BICUBIC)
        return imagen, sombras, set(np.unique(ids[dentro]))


def tira_del_video(video, poses, fps, seleccion, destino):
    elegir = "+".join(f"eq(n,{2*n})" for n in seleccion)
    ancho, alto = TAMANIO_VINETA
    datos = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-threads", "2", "-i", str(video), "-vf",
         f"select='{elegir}',scale={ancho}:{alto}:flags=lanczos", "-threads", "1",
         "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    tam = ancho*alto*3
    if len(datos) != tam*len(seleccion):
        raise ValueError("Faltaron cuadros en la tira decodificada.")
    hoja = Image.new("RGB", (3*ancho, 2*(alto+53)), "#f6f0e5")
    pincel = ImageDraw.Draw(hoja)
    letra = cocina.v.td._fuente(17)
    for i, n in enumerate(seleccion):
        x, y = i%3*ancho, i//3*(alto+53)
        imagen = Image.frombytes("RGB", TAMANIO_VINETA, datos[i*tam:(i+1)*tam])
        hoja.paste(imagen, (x, y))
        etiqueta = f"{n/fps:.2f} s  ·  Apoyo: {poses[n].apoyo}  ·  {poses[n].v/1000:.2f} m/s"
        pincel.text((x+12, y+alto+15), etiqueta, font=letra, fill="#34453e")
    hoja.save(destino)


def verificar_video(ruta, ancho, alto, dibujos, fps):
    salida = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                      "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames",
                                      "-of", "json", str(ruta)])
    f, = json.loads(salida)["streams"]
    if (f["width"], f["height"], f["r_frame_rate"], int(f["nb_read_frames"])) != (
            ancho, alto, f"{2*fps}/1", 2*dibujos):
        raise ValueError(f)
    salida = subprocess.check_output(["ffmpeg", "-v", "error", "-threads", "2", "-i", str(ruta),
                                      "-f", "framemd5", "-"], text=True)
    filas = [x.split(",") for x in salida.splitlines() if not x.startswith("#")]
    pares = sum(a[-1] == b[-1] for a, b in zip(filas[::2], filas[1::2], strict=True))
    if ([int(f[2]) for f in filas] != list(range(2*dibujos)) or pares != dibujos
            or len({f[-1] for f in filas}) <= 1):
        raise ValueError("Exposiciones incompletas o fuera de orden.")
    return dict(formato=f, pares_identicos=pares, cuadros_distintos=len({f[-1] for f in filas}))


def rodar(escena, poses, previa, fps, temporal):
    ancho, alto = escena.plano["cuadro"]
    ruta = temporal / "taza_plato.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
           "-video_size", f"{ancho}x{alto}", "-framerate", str(fps), "-i", "pipe:0", "-an",
           "-vf", f"fps={fps*2}", "-c:v", "libx264", "-threads", "2", "-pix_fmt", "yuv420p",
           "-qp", "17", "-g", "1", "-movflags", "+faststart", str(ruta)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE) if previa is None else None
    anterior, imagen, datos, dibujos = None, None, None, []
    try:
        for i in range(len(poses)) if previa is None else previa:
            p = poses[i]
            clave = p.x, p.y, p.angulo
            if clave != anterior:
                imagen, datos = escena.cuadro(p)
                anterior = clave
            if ff:
                ff.stdin.write(imagen.tobytes())
            else:
                imagen.save(AQUI / f"previa_{i:02}.png")
            if i == len(poses)-1:
                imagen.save(temporal / "detalle.png")
            dibujos.append(dict(dibujo=i, t_s=i/fps, **asdict(p), **datos))
            print(f"{i+1}/{len(poses)} · {p.fase} · {p.apoyo} · {p.v:.1f} mm/s", flush=True)
    finally:
        if ff:
            ff.stdin.close()
            if ff.wait():
                raise RuntimeError("FFmpeg no terminó la codificación.")
    return ruta, dibujos


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modos = parser.add_mutually_exclusive_group()
    modos.add_argument("--fisica", action="store_true", help="Medir los apoyos sin dibujar.")
    modos.add_argument("--previa", type=int, nargs="+", help="Dibujar sólo los cuadros indicados, desde cero.")
    modos.add_argument("--comparar", action="store_true", help="Comparar la línea con trazos humanos locales.")
    args = parser.parse_args()
    cocina.torch.set_num_threads(2)
    plano = leer(AQUI / "plano.json")
    escena = Escena(plano)
    fps, n = plano["dibujos_por_segundo"], plano["dibujos"]
    if args.comparar:
        from comparar import comparar

        datos = comparar(escena, cocina, PROYECTO, fps)
        guardar(AQUI / "comparacion.json", datos)
        print(json.dumps(datos, ensure_ascii=False), flush=True)
        return
    tiempos = np.arange(n)/fps
    r = escena.recorrido
    instantes = np.unique(np.r_[np.linspace(0, tiempos[-1], 1201), tiempos, r.inicio, r.salida, r.cambio, r.fin])
    fisica = escena.medir(instantes)
    print(json.dumps(fisica, ensure_ascii=False), flush=True)
    if args.fisica:
        guardar(AQUI / "apoyos.json", fisica)
        return
    poses = [r.pose(t) for t in tiempos]
    with TemporaryDirectory(prefix="rodaje_", dir=AQUI) as carpeta:
        temporal = Path(carpeta)
        ruta, dibujos = rodar(escena, poses, args.previa, fps, temporal)
        if args.previa is not None:
            return
        entrega = verificar_video(ruta, *escena.plano["cuadro"], n, fps)
        for d in dibujos:
            if (d["piezas_entintadas"]["taza_accion"] != 2 or not all(d["color_visible"][k]
                for k in ("taza_accion", PLATO)) or sum(d["desacuerdos"].values())):
                raise ValueError(f"Problema de visibilidad en el dibujo {d['dibujo']}.")
        luz = {}
        for apoyo, nombre in (("mesa", "taza_sobre_mesa"), ("plato", "taza_sobre_plato")):
            luz[apoyo] = min(d["sombras_niveles_rgb"][nombre] for d in dibujos if apoyo in d["apoyo"])
        if min(luz.values()) < 7:
            raise ValueError(f"Sombra de contacto insuficiente: {luz}.")
        seleccion = [0, int(r.salida*fps), int(np.ceil(r.cambio*fps)), int((r.cambio+r.fin)*fps/2),
                     int(np.ceil(r.fin*fps))-2, n-1]
        tira_del_video(ruta, poses, fps, seleccion, temporal / "tira.png")
        resumen = dict(entrega, seleccion_tira=seleccion, sombras_apoyo_min_rgb=luz,
                       comparaciones=sum(sum(d["comparaciones"].values()) for d in dibujos),
                       desacuerdos=sum(sum(d["desacuerdos"].values()) for d in dibujos))
        guardar(temporal / "medidas.json", dict(fisica=fisica, resumen=resumen, dibujos=dibujos))
        for nombre in (ruta.name, "detalle.png", "tira.png", "medidas.json"):
            (temporal / nombre).replace(AQUI / nombre)
        print(json.dumps(resumen, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
