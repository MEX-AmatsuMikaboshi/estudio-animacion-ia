"""Director con piezas de revolución. Uso: dibujar guion.json --salida dibujo.png."""
import argparse
import json
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trazo_director_v2 as td
from trazo_director_contorno import _arco, _vecino_en_trazo
from trazo_revolucion import Solido, validar_perfil
from trazo_uniones import ContornoConUniones, pintar as pintar_uniones


def anillos_del_perfil(perfil):
    """Reconoce la base y, si el perfil regresa por dentro, el labio y el fondo."""
    r, h = perfil.T
    anillos = {}
    base = np.flatnonzero((h == 0) & (r > 0))
    if len(base):
        anillos["base"] = int(base[np.argmax(r[base])])
    if h[-1] < h.max():
        boca = np.flatnonzero((h == h.max()) & (r > 0))
        anillos["boca_exterior"] = int(boca[0])
        if boca[-1] != boca[0]:
            anillos["boca_interior"] = int(boca[-1])
        if h[-2] == h[-1]:
            anillos["fondo_interior"] = len(perfil) - 2
    return anillos


def leer_guion(guion):
    """Reutiliza validación y colocación de v2 con las medidas derivadas del perfil."""
    if isinstance(guion, str):
        try:
            guion = json.loads(guion)
        except json.JSONDecodeError:
            return (*td.leer_guion(guion), {})
    if not isinstance(guion, dict) or not isinstance(guion.get("piezas"), list):
        return (*td.leer_guion(guion), {})
    piezas = list(guion["piezas"])
    if len(piezas) > 12:
        raise td.ErrorGuion("Máximo 12 piezas por dibujo.")
    perfiles = {}
    for i, p in enumerate(piezas):
        if not isinstance(p, dict) or td._llano(p.get("figura", "")) != "revolucion":
            continue
        try:
            if td._llano(guion.get("modo", "")) == "2d":
                raise ValueError("una pieza de revolución solo se usa en modo 3D.")
            if {"tam", "ancho", "alto", "fondo", "diametro", "diámetro", "lado"} & p.keys():
                raise ValueError("el perfil ya fija el alto y el diámetro.")
            perfil = validar_perfil(p.get("perfil"))
            marcas = p["anillos"] if "anillos" in p else anillos_del_perfil(perfil)
            if not isinstance(marcas, dict) or len(marcas) > 12:
                raise ValueError("'anillos' admite hasta 12 nombres con su índice en el perfil.")
            anillos = {}
            for nombre, j in marcas.items():
                if type(j) is not int or not 0 < j < len(perfil) - 1 or j in anillos:
                    raise ValueError("cada anillo necesita un índice radial distinto del perfil, empezando en 0.")
                anillos[j] = nombre
        except ValueError as e:
            raise td.ErrorGuion(f"Pieza {p.get('nombre', i + 1)}: {e}") from None
        perfiles[i] = (perfil, anillos)
        diametro = 2 * float(perfil[:, 0].max())
        piezas[i] = dict(p, figura="cilindro", tam=[diametro, float(perfil[:, 1].max()), diametro])
    limpio, piezas, avisos = td.leer_guion(dict(guion, piezas=piezas))
    for i, (p, anillos) in perfiles.items():
        limpio["piezas"][i].update(figura="revolucion", perfil=p.tolist(), anillos={n: j for j, n in anillos.items()})
    return limpio, piezas, avisos, perfiles


def proyectar(puntos, vista):
    return vista.cam.proyectar(puntos) * vista.esc + vista.desp


def muestrear(puntos, vista, solido=None):
    xy = proyectar(puntos, vista)
    pasos = np.maximum(1, np.ceil(np.linalg.norm(np.diff(xy, axis=0), axis=1) / .65)).astype(int)
    if pasos.sum() > 32 * vista.lado_px:
        raise ValueError("La línea proyectada supera el límite de muestras del lienzo.")
    j = np.repeat(np.arange(len(pasos)), pasos)
    u = (np.arange(len(j)) - np.repeat(np.cumsum(pasos) - pasos, pasos)) / pasos[j]
    muestras = puntos[j] + u[:, None] * (puntos[j + 1] - puntos[j])
    if solido is not None:
        # Los tramos de los anillos se muestrean sobre el círculo, no por dentro de la pared.
        local = solido.local(puntos)
        r = np.hypot(local[:, 0], local[:, 2])
        mismo_anillo = (abs(np.diff(local[:, 1])) < 1e-10) & (abs(np.diff(r)) < 1e-10) & (r[:-1] > 1e-10)
        i = np.flatnonzero(mismo_anillo[j])
        q = solido.local(muestras[i])
        q[:, [0, 2]] *= (r[j[i]] / np.hypot(q[:, 0], q[:, 2]))[:, None]
        muestras[i] = solido.mundo(q)
    return np.vstack((muestras, puntos[-1]))


def fragmentos(puntos, libres, vista, nombre, sub):
    cerrada = np.linalg.norm(puntos[0] - puntos[-1]) < 1e-8
    if cerrada and libres.any() and not libres.all():
        inicio = np.flatnonzero(libres[:-1] != np.roll(libres[:-1], 1))[0]
        puntos = np.roll(puntos[:-1], -inicio, axis=0)
        libres = np.roll(libres[:-1], -inicio)
        corte = (puntos[-1] + puntos[0]) / 2
        puntos = np.vstack((corte, puntos, corte))
        libres = np.r_[libres[0], libres, libres[-1]]
        cerrada = False
    cortes = np.flatnonzero(libres[1:] != libres[:-1]) + 1
    for a, b in zip(np.r_[0, cortes], np.r_[cortes, len(puntos)]):
        p = puntos[a:b]
        if a:
            p = np.vstack(((puntos[a - 1] + puntos[a]) / 2, p))
        if b < len(puntos):
            p = np.vstack((p, (puntos[b - 1] + puntos[b]) / 2))
        if len(p) < 2:
            continue
        xy = proyectar(p, vista)
        if _arco(xy)[-1] < .6:
            continue
        tipo = "contorno" if libres[a] else "construccion"
        yield td.e3.Linea(tipo, sub if libres[a] else "elipse", xy, p, cerrada=cerrada,
                          extra={"nombre": nombre})


def vista_de_escena(piezas, perfiles, camara, lado):
    camara = dict(camara, vuelta=camara["vuelta"] % 360)
    if len(piezas) == 1 and perfiles:
        # Para un único sólido axial, girar 360° o cambiar el azimut no altera la proyección.
        camara["vuelta"] = 0.
    vista = td.mirar(piezas, camara, lado)
    solidos = {i: Solido(p, anillos, vista.figs[i]) for i, (p, anillos) in perfiles.items()}
    return vista, solidos


def lineas_escena(piezas, vista, solidos):
    """Devuelve las guías y las muestras anteriores al recorte para poder auditarlas."""
    if not solidos:
        return td.lineas_escena(piezas, vista), []
    cam = vista.cam
    ordinarias = [f for j, f in enumerate(vista.figs) if j not in solidos]
    grupos, muestras = [], []
    for i, (p, f) in enumerate(zip(piezas, vista.figs)):
        lineas = []
        if i in solidos:
            solido = solidos[i]
            curvas = solido.curvas(cam.posicion)
            tramos = [muestrear(c.puntos, vista, solido) for c in curvas]
            juntas = np.concatenate(tramos)
            indices = np.cumsum([len(t) for t in tramos[:-1]])
            propias = solido.libres(juntas, cam.posicion)
            libres = propias & ~td.tapados(juntas, cam, ordinarias)
            for j, otra in solidos.items():
                if j != i:
                    libres &= otra.libres(juntas, cam.posicion)
            for curva, puntos, propia, libre in zip(curvas, tramos, np.split(propias, indices),
                                                    np.split(libres, indices), strict=True):
                muestras.append((i, curva, puntos, propia))
                sub = "silueta" if curva.silueta else "elipse"
                lineas.extend(fragmentos(puntos, libre, vista, curva.nombre, sub))
        else:
            otras = [q for q in ordinarias if q is not f]
            for l in td.e3.lineas_de(f, cam):
                if l.tipo != "contorno":
                    lineas.append(replace(l, P=l.P * vista.esc + vista.desp))
                    continue
                puntos = muestrear(l.P3, vista)
                libre = ~td.tapados(puntos, cam, otras)
                for solido in solidos.values():
                    libre &= solido.libres(puntos, cam.posicion)
                lineas.extend(fragmentos(puntos, libre, vista, l.sub, l.sub))
        grupos.append((p, lineas))
    return grupos, muestras


@dataclass
class MarcaEnVista(td.MarcaEnVista):
    solidos: list

    def clasificar(self, xy):
        dentro, visibles = super().clasificar(xy)
        i = np.flatnonzero(visibles)
        if len(i):
            cam = self.vista.cam
            uv = (xy[i] - self.vista.desp) / (self.vista.esc * cam.focal)
            rayos = np.column_stack((uv[:, 0], -uv[:, 1], np.ones(len(i)))) @ cam.R
            t = -self.distancia_al_plano / (rayos @ self.cara.normal)
            puntos = cam.posicion + t[:, None] * rayos
            for s in self.solidos:
                visibles[i] &= s.libres(puntos, cam.posicion)
        return dentro, visibles


def situar_marcas(preparadas, piezas, vista, solidos):
    marcas = td.situar_calcomanias(preparadas, piezas, vista)
    if not solidos:
        return marcas
    return [MarcaEnVista(vista, marca.cara, [f for f in marca.otras if all(f is not s.figura for s in solidos.values())],
                        marca.trazos, list(solidos.values())) for marca in marcas]


def dibujar_vista(piezas, perfiles, camara, lado, taller, pincel, semilla):
    vista, solidos = vista_de_escena(piezas, perfiles, camara, lado)
    grupos, muestras = lineas_escena(piezas, vista, solidos)
    plan, ancho = pincel.planear_escena(taller, grupos, semilla)
    dibujo, info = taller.dibujar(plan, ancho, semilla + 5000)
    pincel.ajustar_dibujo(dibujo, plan, ancho)
    # El contorno de una pieza axial debe conservar las uniones de sus guías.
    # Se acota solo el desvío de las puntas, donde es más fácil que quede un corte.
    nombres = {piezas[i].nombre for i in solidos}
    for d, t in zip(dibujo, plan, strict=True):
        if t.tipo != "contorno" or t.pieza not in nombres or d["repaso"]:
            continue
        p = d["xy_t"][:, :2]
        vecinos, _ = _vecino_en_trazo(p, t.guia)
        s = _arco(p)
        peso = np.maximum(0., 1 - np.minimum(s, s[-1] - s) / 5.)
        p += .7 * peso[:, None] * (vecinos - p)
    return dict(vista=vista, solidos=solidos, grupos=grupos, muestras=muestras, plan=plan,
                dibujo=dibujo, ancho=ancho, info=info, marcas=[])


def pintar(r, hasta_ms=None, solo_firme=False):
    lado = r["vista"].lado_px
    ss = 3
    im = Image.new("RGB", (lado * ss, lado * ss), "white")
    dibujo = [d for d in r["dibujo"] if d["tipo"] == "contorno"] if solo_firme else r["dibujo"]
    colores = {"contorno": (29, 30, 35), "construccion": (204, 211, 222)}
    pintar_uniones(ImageDraw.Draw(im), dibujo, zoom=ss, grosor=2.4, hasta_ms=hasta_ms, colores=colores)
    im = im.resize((lado, lado), Image.Resampling.LANCZOS)
    if r["marcas"]:
        inicio = None if hasta_ms is None else hasta_ms - td._tiempo_total(r["dibujo"])
        firme, tenue = td.pintar_calcomanias(r["marcas"], lado, ss, 2.4, inicio, not solo_firme)
        im.paste(colores["construccion"], mask=tenue)
        im.paste(colores["contorno"], mask=firme)
    return im


def dibujar_guion(guion, lado_px=480, camara=None, taller=None, pincel=None):
    limpio, piezas, avisos, perfiles = leer_guion(guion)
    if limpio["modo"] == "2d" or not perfiles:
        return td.dibujar_guion(guion, lado_px, camara, taller)
    taller = taller or td.Taller("3d")
    pincel = pincel or ContornoConUniones(.52)
    r = dibujar_vista(piezas, perfiles, dict(limpio["camara"], **(camara or {})), lado_px,
                     taller, pincel, limpio["semilla"])
    if limpio.get("calcomanias"):
        marcas = td.preparar_calcomanias(limpio["calcomanias"], taller, limpio["semilla"])
        r["marcas"] = situar_marcas(marcas, piezas, r["vista"], r["solidos"])
    return dict(r, guion=limpio, avisos=avisos)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("accion", choices=["dibujar"])
    ap.add_argument("entrada", type=Path)
    ap.add_argument("--salida", type=Path, required=True)
    ap.add_argument("--lado", type=int, default=480)
    args = ap.parse_args()
    if not 128 <= args.lado <= 2048:
        ap.error("--lado debe ser de 128 a 2048 píxeles")
    import torch
    torch.set_num_threads(4)
    guion = args.entrada.read_text(encoding="utf-8")
    r = dibujar_guion(guion, args.lado)
    imagen = pintar(r) if "vista" in r else td.pintar_cuadro(r, args.lado)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    imagen.save(args.salida)


if __name__ == "__main__":
    main()
