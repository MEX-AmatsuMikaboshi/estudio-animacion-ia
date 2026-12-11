"""Compara la línea v2 con una pasada de indicación de sombra en gris."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageChops, ImageDraw
from scipy.spatial import ConvexHull

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parents[1]
CATALOGO = BASE / "catalogo_objetos"
sys.path.insert(0, str(BASE / "nivel_9_fondos"))

from linea_v2 import Entintador, cocina, guardar, leer, plano_fijo
from construir_cocina import Cocina
from cubiertos import cadenas
from geometria_volumen import TazaRedonda, caja_redonda, taza_redonda
from profundidad import Auditoria, Guia, profundidad_de_guia
from trazo_tinta_digital import Peso, pintar

spec = spec_from_file_location("sala_t61", BASE / "nivel_9_fondos/sala/escena.py")
sala_t61 = module_from_spec(spec)
spec.loader.exec_module(sala_t61)

ESCALA = 350
LUZ = np.array([-.75, .98, .44])
LUZ /= np.linalg.norm(LUZ)
CUADRO = (1280, 720)


def exterior_taza(guion):
    taza = TazaRedonda.desde_guion(guion)
    curvas, _ = taza.perfil_curvo()
    extremos = np.array([curvas[0][-1], curvas[1][0]])
    pendiente = float(np.diff(extremos[:, 0])[0] / np.diff(extremos[:, 1])[0])
    lateral = LUZ[[0, 2]]
    eje = np.arctan2(lateral[1], lateral[0])
    angulo = np.arccos(pendiente * LUZ[1] / np.linalg.norm(lateral))
    r, y = extremos.T
    guias, errores = [], []
    for signo in (-1, 1):
        t = eje + signo * angulo
        radial = np.array([np.cos(t), np.sin(t)])
        x, z = (r[:, None] * radial).T
        guias.append(np.column_stack((x, y, z)) / ESCALA)
        normal = np.array([radial[0], -pendiente, radial[1]])
        errores.append(abs(normal @ LUZ) / np.linalg.norm(normal))
    if max(errores) > 1e-12:
        raise ValueError("El límite de la taza debe quedar entre luz y sombra.")
    return guias, dict(error_producto_normal_luz=max(errores))


def intervalo(a, b, ecuaciones):
    """Tramo de a→b dentro de un polígono convexo del plano receptor."""
    normal = ecuaciones[:, :2]
    inicio = normal @ a + ecuaciones[:, 2]
    avance = normal @ (b-a)
    directo, inverso = avance > 1e-12, avance < -1e-12
    if np.any((~directo & ~inverso) & (inicio > 0)):
        return None
    bajo = max(0., float(np.max(-inicio[inverso] / avance[inverso], initial=0.)))
    alto = min(1., float(np.min(-inicio[directo] / avance[directo], initial=1.)))
    return (bajo, alto) if alto > bajo else None


def resto(tramo, recortes):
    inicio, fin = tramo
    for a, b in sorted(recortes):
        if b <= inicio or a >= fin:
            continue
        if inicio < a:
            yield inicio, a
        inicio = max(inicio, b)
        if inicio >= fin:
            return
    if inicio < fin:
        yield inicio, fin


def proyectar_sombra(piezas, nivel, limite=None):
    """Proyecta las piezas y deja únicamente el borde exterior de su unión."""
    hulls = []
    error_plano = 0.
    for pieza in piezas:
        vertices = pieza.vertices
        # El canto de la alfombra mide pocos mm. Se omite la parte bajo su cara.
        vertices = vertices[vertices[:, 1] >= nivel - 1e-10]
        if len(vertices) < 3:
            continue
        sombra = vertices - ((vertices[:, 1]-nivel) / LUZ[1])[:, None] * LUZ
        error_plano = max(error_plano, float(abs(sombra[:, 1]-nivel).max()) * ESCALA)
        xz = sombra[:, [0, 2]]
        casco = ConvexHull(xz)
        hulls.append((xz[casco.vertices], casco.equations))
    aristas = set()
    for i, (poligono, _) in enumerate(hulls):
        for a, b in zip(poligono, np.roll(poligono, -1, axis=0), strict=True):
            d = b-a
            # Una arista compartida solo se oculta si también hay sombra hacia afuera.
            fuera = np.array([d[1], -d[0]]) / np.linalg.norm(d) * 1e-7
            cubiertos = [intervalo(a+fuera, b+fuera, ecuaciones)
                         for j, (_, ecuaciones) in enumerate(hulls) if j != i]
            dentro = intervalo(a, b, limite) if limite is not None else (0., 1.)
            if dentro is None:
                continue
            for u, v in resto(dentro, [t for t in cubiertos if t is not None]):
                extremos = np.round(a+np.array([[u], [v]])*d, 6)
                if np.linalg.norm(extremos[1]-extremos[0]) > .0004:
                    aristas.add(tuple(sorted(map(tuple, extremos))))
    lineas = []
    for cadena in cadenas(sorted(aristas)):
        x, z = np.asarray(cadena).T
        lineas.append(np.column_stack((x, np.full(len(x), nivel), z)))
    if error_plano > 1e-8:
        raise ValueError("Un punto de sombra quedó fuera de su plano receptor.")
    return lineas, dict(piezas_proyectadas=len(hulls), error_plano_mm=error_plano)


def dashes(linea, escala):
    """Divide la curva en marcas legibles, siguiendo el largo sobre el papel."""
    xy, xyz = linea.P, linea.P3
    arco = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))] * escala
    n = max(1, round(arco[-1] / 20))
    paso = arco[-1] / n
    for i in range(n):
        a, b = (i+.13)*paso, (i+.82)*paso
        s = np.r_[a, arco[(arco > a) & (arco < b)], b]
        yield np.column_stack([np.interp(s, arco, eje) for eje in xyz.T])


def comparar(mano, piezas, plano, guias, extras=(), pesos=None):
    opts = {} if pesos is None else dict(pesos=pesos)
    base, _ = mano.dibujar(piezas, plano, True, extras, **opts)
    ancho, alto = plano["cuadro"]
    lado = cocina.v.LADO
    banda = (ancho-alto)//2
    vista = cocina.Vista(plano, 0, ESCALA)
    auditoria = Auditoria(vista, {p.pieza.nombre: p.solido(vista) for p in piezas
                                  if (vista.a_camara(p.vertices)[:, 2] > 0).all()})
    pieza = cocina.director.td.Pieza("indicacion_sombra", "cilindro", 1, 1, 1)
    trazos, visibles = [], 0
    for i, puntos in enumerate(guias):
        linea = Guia(puntos, "sombra", f"limite_{i}")
        fragmentos, _ = auditoria.recortar(pieza, [linea])
        for tramo in fragmentos:
            largo = np.linalg.norm(np.diff(tramo.P, axis=0), axis=1).sum() * ancho/lado
            if largo < 17:
                continue
            visibles += 1
            for marca in dashes(tramo, ancho/lado):
                guia = Guia(marca, "sombra", f"marca_{len(trazos)}")
                trazos.extend(auditoria.recortar(pieza, [guia])[0])
    if not trazos:
        raise ValueError("La indicación de sombra debe quedar visible en cámara.")
    grupos = [(pieza, trazos)]
    semilla = plano["semilla"]+67
    plan, lado_mano = mano.pincel.planear_escena(mano.taller, grupos, semilla)
    boceto, _ = mano.taller.dibujar(plan, lado_mano, semilla+5000)
    mano.pincel.ajustar_dibujo(boceto, plan, lado_mano)
    tinta, registro = pintar(grupos, plan, boceto, auditoria, {}, lambda *_: Peso(1.85, True, 0),
                             {pieza.nombre: (np.zeros(3), np.ones(3))}, LUZ, lado, ancho,
                             profundidad_de_guia, (banda, banda+alto))
    tinta = tinta.crop((0, banda, ancho, banda+alto)).point(lambda valor: 105 + 150*valor//255)
    con_guias = ImageChops.darker(base, tinta)
    arr_base, arr_con = np.asarray(base), np.asarray(con_guias)
    if np.any(np.ptp(arr_con, axis=2)) or np.any(arr_con[arr_base == 0]):
        raise ValueError("La pasada debe conservar la línea negra y ser gris neutro.")
    return base, con_guias, dict(limites_visibles=visibles, marcas_entintadas=len(registro),
                                 pixeles_modificados=int(np.count_nonzero(arr_base[:, :, 0] != arr_con[:, :, 0])),
                                 comparaciones=sum(auditoria.muestras.values()),
                                 desacuerdos=sum(auditoria.desacuerdos.values()))


def lamina(filas):
    hoja = Image.new("RGB", (1740, 1600), "white")
    tinta = ImageDraw.Draw(hoja)
    fuente = cocina.v.td._fuente
    tinta.text((48, 31), "Dónde empieza la sombra", fill="#151515", font=fuente(43))
    tinta.text((48, 91), "Una luz fija · Sin relleno", fill="#4b4b4b", font=fuente(22))
    tinta.text((48, 145), "Línea limpia", fill="#222", font=fuente(24))
    tinta.text((884, 145), "Línea limpia + guía de sombra", fill="#222", font=fuente(24))
    for i, (titulo, base, indicada) in enumerate(filas):
        y = 184 + 457*i
        tinta.line((48, y, 1692, y), fill="#b7b7b7", width=1)
        tinta.text((48, y+12), titulo, fill="#222", font=fuente(22))
        for x, panel in ((48, base), (884, indicada)):
            panel = panel.resize((720, 405), Image.Resampling.LANCZOS)
            hoja.paste(panel, (x+44, y+48))
    tinta.text((48, 1572), "La línea gris discontinua marca el límite. La luz llega en diagonal desde arriba.",
               fill="#4b4b4b", font=fuente(17))
    hoja.save(AQUI / "antes_y_despues.png")


def main():
    cocina.torch.set_num_threads(2)
    mano = Entintador()
    filas, medidas = [], dict(luz_hacia_la_fuente=LUZ.tolist(), casos={})
    cargar = lambda nombre: leer(CATALOGO / nombre / "guion.json")

    guion = cargar("taza_te")
    taza, _ = taza_redonda(guion, "taza_te", (0, 0), 0, 22, ESCALA)
    guias, control = exterior_taza(guion)
    plano = plano_fijo([-115, 115, -250], [13, 36, -2], 36, CUADRO)
    a, b, datos = comparar(mano, taza, plano, guias)
    filas.append(("Taza · Límite sobre la cerámica", a, b))
    medidas["casos"]["taza"] = dict(**control, **datos)

    contexto = SimpleNamespace(cargar=cargar, escala=ESCALA)
    partes = Cocina.cajas_del_catalogo(contexto, "silla_barrotes", "silla", (-180, 120), -12)
    silla = [caja_redonda(p, 3., ESCALA) for p in partes]
    guias, control = proyectar_sombra(silla, 0.)
    plano = plano_fijo([1080, 1250, -1700], [105, 405, -45], 62, CUADRO)
    a, b, datos = comparar(mano, silla, plano, guias, pesos=sala_t61.pesos)
    filas.append(("Silla · Sombra proyectada al piso", a, b))
    medidas["casos"]["silla"] = dict(**control, **datos)

    sala = sala_t61.Sala()
    mobiliario = sala.geometria(mostrar_libro=False)
    sofa = [p for p in mobiliario if p.pieza.nombre.startswith("sofa_")]
    mesa = [p for p in mobiliario if p.pieza.nombre.startswith("mesa_")]
    alfombra, = [p for p in mobiliario if p.pieza.nombre.startswith("alfombra_")]
    y_alfombra = alfombra.vertices[:, 1].max()
    cubierta = alfombra.vertices[np.isclose(alfombra.vertices[:, 1], y_alfombra)][:, [0, 2]]
    suelo, control_suelo = proyectar_sombra(sofa+mesa, 0.)
    tapete, control_tapete = proyectar_sombra(sofa+mesa, y_alfombra, ConvexHull(cubierta).equations)
    a, b, datos = comparar(mano, mobiliario, sala_t61.camara("sala", CUADRO), suelo+tapete,
                           sala.extras, sala_t61.pesos)
    filas.append(("Sala · Límites del sofá y de la mesa sobre piso y alfombra", a, b))
    medidas["casos"]["sala"] = dict(suelo=control_suelo, alfombra=control_tapete, **datos)

    lamina(filas)
    guardar(AQUI / "medidas.json", medidas)
    print(medidas, flush=True)


if __name__ == "__main__":
    main()
