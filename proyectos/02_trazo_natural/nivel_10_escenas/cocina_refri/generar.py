"""Genera en CPU la apertura del refrigerador, entintada con la mano del estudio."""
import argparse
from collections import deque
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parents[1]
FONDO = PROYECTO / "nivel_9_fondos/cocina"
sys.path.insert(0, str(FONDO))
import generar as cocina
from construir_cocina import Malla, desplazar, limites, triangulos
from ensambles import giro_y
from ensambles_cocina import refrigerador


PREFIJO = "refrigerador_"
MOVILES = tuple(PREFIJO + k for k in ("enfriador_asa", "enfriador_asa_alta",
                                      "enfriador_asa_baja", "puerta_enfriador"))
TAZA = "taza_interior"
FRAMES_CLAVE = (0, 12, 20, 26, 27, 33)
COLOR_TAZA = np.array([78, 164, 160])
SOMBRA_TAZA = np.array([26, 41, 39])


def discos_sombra(figura, base, escala):
    centro = (figura[:, [0, 2]].min(0) + figura[:, [0, 2]].max(0))/2 + [5, 5]
    anchos = np.linspace(7, 48, 9)
    circulo = np.linspace(0, 2*np.pi, 49)
    for i, (r0, r1) in enumerate(zip(np.r_[0., anchos[:-1]], anchos)):
        x0, z0 = centro[:, None] + [r0*np.cos(circulo), .78*r0*np.sin(circulo)]
        x1, z1 = centro[:, None] + [r1*np.cos(circulo), .78*r1*np.sin(circulo)]
        a = np.column_stack([x0, np.full_like(x0, base+.025), z0]) / escala
        b = np.column_stack([x1, np.full_like(x1, base+.025), z1]) / escala
        tri = np.stack((a[:-1], a[1:], b[1:]), axis=1)
        otras = np.stack((a[:-1], b[1:], b[:-1]), axis=1)
        malla = otras if not r0 else np.concatenate((tri, otras))
        yield Malla(f"sombra_interior_{i}", np.vstack((a, b)), malla, lambda vista: [])


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def guardar(ruta, datos):
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def suave(t):
    u = np.clip(t, 0, 1)
    return float(u**3 * (10 + u * (-15 + 6*u)))


def apertura(n, tope):
    # Antesala breve: la junta cede y se asienta un poco antes de tirar de la puerta.
    if n < 12:
        return 1.6*suave((n-4)/5) - .7*suave((n-9)/3)
    retorno = 1.8*suave((n-26)/5) - 1.8*suave((n-31)/5)
    return .9 + (tope-.9)*suave((n-12)/14) - retorno


def luz(grados):
    return suave((grados - 4) / 17)


def planta(caja):
    return giro_y(caja.pieza.giro)[np.ix_([0, 2], [0, 2])].T


def holgura(a, b, ejes):
    """Mayor hueco firmado en los ejes separadores, en mm."""
    p, q = a[:, [0, 2]] @ ejes.T, b[:, [0, 2]] @ ejes.T
    horiz = np.maximum(p.min(0) - q.max(0), q.min(0) - p.max(0))
    vertical = max(a[:, 1].min() - b[:, 1].max(), b[:, 1].min() - a[:, 1].max())
    return float(max(vertical, horiz.max()))


def esquinas(limite):
    minimo, maximo = limite
    return np.array([[x, y, z] for x in (minimo[0], maximo[0])
                     for y in (minimo[1], maximo[1]) for z in (minimo[2], maximo[2])])


class Escena(cocina.Dibujante):
    def __init__(self, fondo):
        super().__init__(fondo)
        e = self.escena
        self.base = e.cargar("refrigerador")["parametros"]
        frigo, _ = e.grupos["refrigerador"]
        self.armario = [p for p in frigo if p.pieza.nombre not in MOVILES]
        self.entrepaño = next(p for p in self.armario if p.pieza.nombre.endswith("entrepaño_2"))
        self.receptor = limites([self.entrepaño], e.escala)
        techo = next(p for p in self.armario if p.pieza.nombre.endswith("división"))
        rx, rz = fondo["refrigerador_xz"]
        self.xz_taza = np.array([rx + 35, rz - 165.])
        taza = e.taza("taza_te", TAZA, self.xz_taza, self.receptor[1, 1], 30)
        e.agregar(TAZA, taza, [COLOR_TAZA]*len(taza), "entrepaño")
        self.caja_taza = limites(taza, e.escala)
        figura = np.vstack([p.vertices for p in taza]) * e.escala
        base_taza = figura[abs(figura[:, 1]-figura[:, 1].min()) < .01]
        self.sombra = list(discos_sombra(base_taza, self.receptor[1, 1], e.escala))
        e.piezas.extend(self.sombra)
        e.paleta.extend([(0, 0, 0)]*len(self.sombra))
        self.contacto = dict(
            error_mm=float(abs(figura[:, 1].min() - self.receptor[1, 1])),
            borde_mm=float(np.minimum((self.caja_taza[0]-self.receptor[0])[[0, 2]],
                                      (self.receptor[1]-self.caja_taza[1])[[0, 2]]).min()),
            techo_mm=float(limites([techo], e.escala)[0, 1]-self.caja_taza[1, 1]),
        )
        if self.contacto["error_mm"] > .01 or min(self.contacto["borde_mm"], self.contacto["techo_mm"]) <= 0:
            raise ValueError(self.contacto)
        self.indices = {p.pieza.nombre: i for i, p in enumerate(e.piezas)}
        self.estaticos = {p.pieza.nombre: (p.vertices * e.escala, planta(p)) for p in self.armario}
        for k, (piezas, _) in e.grupos.items():
            if k != "refrigerador":
                self.estaticos[k] = esquinas(limites(piezas, e.escala)), np.eye(2)
        self.desplazamiento = np.array([rx, 0, rz]) / e.escala
        self.colores_base = np.array(e.paleta)
        moviles, datos = self.puerta(0.)
        eje = self.desplazamiento * e.escala + datos["eje_mm"]
        vertices = np.vstack([p.vertices for p in moviles]) * e.escala
        self.radio = float(np.linalg.norm((vertices-eje)[:, [0, 2]], axis=1).max())

    def puerta(self, grados):
        e = self.escena
        piezas, datos = refrigerador(dict(self.base, apertura_enfriador_grados=grados), e.escala)
        moviles = [desplazar(p, self.desplazamiento, PREFIJO) for p in piezas
                   if PREFIJO + p.pieza.nombre in MOVILES]
        return moviles, datos["enfriador"]

    def revisar_pose(self, grados):
        moviles, datos = self.puerta(grados)
        e = self.escena
        distancia = {}
        for m in moviles:
            xyz, ejes = m.vertices * e.escala, planta(m)
            for grupo, (fijo, otros_ejes) in self.estaticos.items():
                distancia[f"{m.pieza.nombre}/{grupo}"] = holgura(xyz, fijo, np.vstack((ejes, otros_ejes)))
            distancia[f"{m.pieza.nombre}/piso"] = float(xyz[:, 1].min() - self.plano["piso"]["y"])
            distancia[f"{m.pieza.nombre}/pared"] = float(self.plano["pared_z"] - xyz[:, 2].max())
        clave = min(distancia, key=distancia.get)
        if distancia[clave] <= .01:
            raise ValueError(f"A {grados:.3f}°, contacto indebido: {clave} ({distancia[clave]:.4f} mm)")
        return dict(pose=grados, par_minimo=clave, holgura_mm=distancia[clave],
                    eje_mm=datos["eje_mm"], canto_mm=datos["canto_mm"])

    def actualizar(self, grados):
        e = self.escena
        moviles, _ = self.puerta(grados)
        for pieza in moviles:
            e.piezas[self.indices[pieza.pieza.nombre]] = pieza
        e.grupos["refrigerador"] = self.armario + moviles, "piso"
        vista = cocina.Vista(self.plano, 0., e.escala)
        piezas = [p for p in e.piezas if self.en_campo(p, vista)]
        self.vertices = np.vstack([p.vertices for p in piezas])
        grupos = [triangulos(p) for p in piezas]
        self.triangulos = np.concatenate([t for g in grupos for t in (g, g[:, ::-1])])
        self.regiones = np.repeat([self.indices[p.pieza.nombre] for p in piezas], [len(g)*2 for g in grupos])
        self.normales = cocina.color.unitarios(np.cross(self.triangulos[:, 1]-self.triangulos[:, 0],
                                                       self.triangulos[:, 2]-self.triangulos[:, 0]))
        self.cajas = np.array([isinstance(p, cocina.Caja) or p.pieza.nombre.startswith((TAZA, "sombra_interior_"))
                               for p in e.piezas])
        self.ids = self.indices
        # La luz fija del interior se enciende al soltar el interruptor de la puerta.
        self.paleta = self.colores_base.astype(float)
        f = luz(grados)
        for nombre, i in self.ids.items():
            if nombre.startswith(TAZA):
                self.paleta[i] = COLOR_TAZA + (f-1)*SOMBRA_TAZA
            if nombre.startswith(PREFIJO + "frigo_entrepaño"):
                self.paleta[i] = [152 + 67*f, 143 + 62*f, 120 + 63*f]
            if nombre in (PREFIJO+"frigo_trasera", PREFIJO+"frigo_división"):
                self.paleta[i] = [174 + 49*f, 160 + 56*f, 141 + 66*f]
        receptor = self.paleta[self.indices[self.entrepaño.pieza.nombre]]
        for pieza, tono in zip(self.sombra, (46, 40, 33, 25, 17, 11, 6, 3, 1), strict=True):
            self.paleta[self.indices[pieza.pieza.nombre]] = receptor - tono
        return piezas

    def en_campo(self, pieza, vista):
        x, y, z = vista.a_camara(pieza.vertices).T
        if (z <= 0).all():
            return False
        mitad_x = (cocina.v.LADO/2 + 12) / vista.escala
        mitad_y = (cocina.v.LADO*self.plano["cuadro"][1]/(2*self.ancho) + 12) / vista.escala
        fuera = any((d > 0).all() for d in (x-z*mitad_x, -x-z*mitad_x, y-z*mitad_y, -y-z*mitad_y))
        if not fuera and (z <= 0).any():
            raise ValueError(f"La pieza {pieza.pieza.nombre} cruza el plano de cámara.")
        return not fuera

    def cuadro_plano(self, plano, grados):
        self.plano.update(ojo_inicio=plano["ojo"], ojo_fin=plano["ojo"], mira=plano["mira"],
                          campo_horizontal_grados=plano["campo"])
        todas = self.escena.piezas
        self.escena.piezas = self.actualizar(grados)
        try:
            imagen, datos = super().cuadro(0.)
        finally:
            self.escena.piezas = todas
        datos.update(apertura_grados=grados, luz=luz(grados))
        return imagen, datos


def graficar(ruta, muestras, planos, fps):
    hoja = Image.new("RGB", (1440, 680), (246, 242, 230))
    rotulo = ImageDraw.Draw(hoja)
    fuente, detalle = cocina.v.td._fuente(19), cocina.v.td._fuente(16)
    for i, (n, imagen) in enumerate(sorted(muestras.items())):
        x, y = (i % 3)*480, (i // 3)*340
        hoja.paste(imagen, (x, y))
        p = next(p for p in planos if p["inicio"] <= n < p["fin"])
        rotulo.text((x+12, y+279), f"{p['nombre']} · {n/fps:.2f} s", fill=(39, 51, 46), font=fuente)
        texto = p["accion"]
        if rotulo.textlength(texto, font=detalle) <= 450:
            lineas = [texto]
        else:
            palabras, corte = texto.split(), 1
            while rotulo.textlength(" ".join(palabras[:corte+1]), font=detalle) < 450:
                corte += 1
            lineas = (" ".join(palabras[:corte]), " ".join(palabras[corte:]))
        for j, linea in enumerate(lineas):
            rotulo.text((x+12, y+302+18*j), linea, fill=(39, 51, 46), font=detalle)
    hoja.save(ruta)


def graficar_video(ruta, guion):
    indices = sorted(guion["muestras_guion_grafico"])
    seleccionar = "+".join(f"eq(n,{2*n})" for n in indices)
    datos = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(ruta), "-vf", f"select='{seleccionar}',scale=480:270:flags=lanczos",
         "-threads", "1", "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    cantidad = 480*270*3
    if len(datos) != len(indices)*cantidad:
        raise ValueError("No se decodificaron todas las viñetas.")
    muestras = {n: Image.frombytes("RGB", (480, 270), datos[i*cantidad:(i+1)*cantidad])
                for i, n in enumerate(indices)}
    graficar(AQUI / "guion_grafico.png", muestras, guion["planos"], guion["dibujos_por_segundo"])


def generar(escena, guion, previa, temporal):
    fps, planos = guion["dibujos_por_segundo"], guion["planos"]
    tope, n_dibujos = guion["apertura_grados"], planos[-1]["fin"]
    if planos[0]["inicio"] != 0 or any(a["fin"] != b["inicio"] for a, b in zip(planos, planos[1:])):
        raise ValueError("Los cortes deben cubrir el reloj de escena sin huecos.")
    # Incluye el barrido de la puerta entre exposiciones, incluso durante la anticipación.
    angulos = np.linspace(0, tope, int(np.ceil(tope*4)) + 1)
    verificacion = [escena.revisar_pose(i) for i in angulos]
    minimo = min(verificacion, key=lambda f: f["holgura_mm"])
    # Desde la muestra más cercana, ningún punto puede moverse más que radio por medio paso.
    cota_continua = minimo["holgura_mm"] - escena.radio * np.radians((angulos[1] - angulos[0])/2)
    if cota_continua <= 0:
        raise ValueError(f"El barrido no demuestra separación continua: {cota_continua:.3f} mm")
    fisica = [escena.revisar_pose(apertura(i, tope)) for i in range(n_dibujos)]
    ruta = temporal / "cocina_refri.mp4"
    ancho, alto = escena.plano["cuadro"]
    dibujos, ultimos = [], deque(maxlen=1)
    video = None
    if previa is None:
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{ancho}x{alto}", "-r", str(fps), "-i", "pipe:0", "-an",
               "-vf", f"fps={2*fps}", "-c:v", "libx264", "-threads", "2", "-pix_fmt", "yuv420p",
               "-qp", "17", "-g", "1", "-movflags", "+faststart", str(ruta)]
        video = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for n in previa if previa is not None else range(n_dibujos):
            plano = next(p for p in planos if p["inicio"] <= n < p["fin"])
            grados = fisica[n]["pose"]
            clave = plano["inicio"], grados
            if not ultimos or ultimos[0][0] != clave:
                imagen, datos = escena.cuadro_plano(plano, grados)
                ultimos.append((clave, imagen, datos))
            _, imagen, datos = ultimos[0]
            if previa is not None:
                imagen.save(AQUI / f"previa_{n:02}.png")
            else:
                video.stdin.write(imagen.tobytes())
            if n == 33:
                imagen.save(AQUI / "detalle.png")
            print(f"{plano['nombre']} {n+1}/{n_dibujos} · {grados:.2f}° · taza visible: "
                  f"{datos['color_visible'][TAZA]}", flush=True)
            dibujos.append(dict(dibujo=n, plano=plano["nombre"], **datos))
    finally:
        if video:
            video.stdin.close()
            if video.wait() != 0:
                raise RuntimeError("FFmpeg no terminó la codificación.")

    if previa is not None:
        return
    media = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                     "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames",
                                     "-of", "json", str(ruta)])
    formato = json.loads(media)["streams"][0]
    if (formato["width"], formato["height"], formato["r_frame_rate"], int(formato["nb_read_frames"])) != (
            ancho, alto, f"{2*fps}/1", 2*n_dibujos):
        raise ValueError(formato)
    decodificado = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(ruta), "-f", "framemd5", "-"], text=True)
    hashes = [fila.rsplit(",", 1)[-1].strip() for fila in decodificado.splitlines() if not fila.startswith("#")]
    pares = sum(a == b for a, b in zip(hashes[::2], hashes[1::2], strict=True))
    if pares != n_dibujos:
        raise ValueError(f"Solo se conservaron {pares} pares de {n_dibujos}.")
    cambios = [p["inicio"] for p in planos[1:]]
    saltos = [float(np.linalg.norm(np.subtract(fisica[i]["canto_mm"], fisica[i-1]["canto_mm"]))) for i in cambios]
    poses = np.array([f["pose"] for f in fisica])
    deltas = np.diff(poses[12:27])
    visible = [d["color_visible"][TAZA] for d in dibujos]
    if any(visible[:12]) or not all(visible[27:]) or not any(visible[12:27]):
        raise ValueError("La taza debe permanecer oculta al inicio y leerse al abrir la puerta.")
    eje_z = escena.desplazamiento[2]*escena.escena.escala + fisica[0]["eje_mm"][2]
    distancias = [float(eje_z-p["ojo"][2]) for p in planos]
    if min(distancias) <= 0:
        raise ValueError("Las cámaras deben permanecer delante de la bisagra.")
    resumen = dict(formato=formato, dibujos=n_dibujos, pares_decodificados_identicos=pares, planos=len(planos),
                   muestras_barrido=len(verificacion), minimo_barrido=minimo, cota_continua_mm=cota_continua,
                   contacto_taza=escena.contacto, movimientos_en_cortes_mm=saltos,
                   distancia_camaras_a_eje_mm=distancias,
                   velocidad_apertura_grados_por_dibujo=[float(deltas[0]), float(deltas.max()), float(deltas[-1])],
                   taza_visible_por_plano={p["nombre"]: sum(d["color_visible"][TAZA] for d in dibujos
                                          if d["plano"] == p["nombre"]) for p in planos},
                   comparaciones=sum(sum(d["comparaciones"].values()) for d in dibujos),
                   desacuerdos=sum(sum(d["desacuerdos"].values()) for d in dibujos))
    graficar_video(ruta, guion)
    guardar(AQUI / "medidas.json", dict(resumen=resumen, poses=fisica, dibujos=dibujos))
    ruta.replace(AQUI / ruta.name)
    print(json.dumps(resumen, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previa", type=int, nargs="*",
                        help="Generar solo los dibujos indicados, o los cuadros clave si se omiten.")
    args = parser.parse_args()
    cocina.torch.set_num_threads(2)
    previa = FRAMES_CLAVE if args.previa == [] else args.previa
    with TemporaryDirectory(prefix="rodaje_", dir=AQUI) as temporal:
        generar(Escena(leer(FONDO / "plano.json")), leer(AQUI / "planos.json"), previa, Path(temporal))


if __name__ == "__main__":
    main()
