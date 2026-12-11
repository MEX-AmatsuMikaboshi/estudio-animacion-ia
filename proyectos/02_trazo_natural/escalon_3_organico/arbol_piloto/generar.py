"""Dibuja y comprueba el giro del árbol de prueba con el director v6 en CPU."""
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch
from PIL import ImageChops

AQUI = Path(__file__).resolve().parent
N4 = AQUI.parents[1] / "nivel_4_3d"
sys.path[:0] = [str(AQUI.parents[3] / "herramientas"), str(N4 / "revolucion")]
import trazo_director_v3 as perfiles_3d
import trazo_director_v6 as director
from examen import oclusion_independiente
from trazo_revolucion import Solido, validar_perfil
import vuelta as video

td = director.td
SEMILLA = 3501
ALTURA = 10
PASO = 5


@dataclass
class Pieza:
    figura = "cilindro"  # El planeador agrupa los perfiles radiales con el cilindro.
    nombre: str
    inicio: tuple
    fin: tuple
    radios_alturas: tuple

    @property
    def eje(self):
        vector = np.subtract(self.fin, self.inicio)
        return vector / np.linalg.norm(vector)

    def solido(self, vista):
        alto = float(np.linalg.norm(np.subtract(self.fin, self.inicio)))
        perfil = validar_perfil([[radio, fraccion * alto] for radio, fraccion in self.radios_alturas])
        centro = (np.asarray(self.inicio) + self.fin) / 2
        eje = self.eje
        lateral = np.cross(eje, [0., 0., 1.])
        lateral /= np.linalg.norm(lateral)
        diametro = 2 * perfil[:, 0].max()
        figura = td.e3.Figura("cilindro", tam=(diametro, alto, diametro))
        figura.R = vista.giro @ np.column_stack((lateral, eje, np.cross(lateral, eje)))
        figura.c = vista.giro @ (centro - vista.pivote)
        return Solido(perfil, {}, figura)


def madera(nombre, inicio, fin, radios):
    r0, r1, r2 = radios
    return Pieza(nombre, inicio, fin, ((0., 0.), (r0, 0.), (r1, .34), (r2, 1.), (0., 1.)))


def follaje(nombre, centro, radio, alto, inclinacion):
    x, y, z = centro
    dx, dz = inclinacion
    perfil = ((0., 0.), (.37, .035), (.67, .108), (.87, .215), (.97, .34), (1., .47),
              (.98, .60), (.89, .73), (.73, .85), (.50, .94), (.24, .985), (0., 1.))
    return Pieza(nombre, (x - dx, y - alto / 2, z - dz), (x + dx, y + alto / 2, z + dz),
                 tuple((radio * r, h) for r, h in perfil))


def construir():
    tronco = madera("tronco", (0., 0., 0.), (.075, 2.24, .04), (.235, .150, .064))
    centrales = [follaje("copa_alta", (.02, 2.47, .05), .74, 1.17, (-.125, .04))]
    ramas = [
        madera("rama_izquierda", (.015, 1.11, .015), (-.79, 2.02, -.12), (.116, .090, .038)),
        madera("rama_derecha", (.05, 1.34, .02), (.70, 2.00, .16), (.107, .087, .040)),
        madera("rama_frontal", (.03, 1.60, .007), (.20, 2.02, -.66), (.092, .066, .026)),
        madera("rama_trasera", (.035, 1.47, .03), (-.26, 2.10, .67), (.097, .071, .032)),
    ]
    copas = [
        follaje("copa_izquierda", (-.78, 2.16, -.09), .60, .82, (-.03, -.085)),
        follaje("copa_derecha", (.68, 2.14, .22), .58, 1.03, (.075, .03)),
        follaje("copa_frontal", (.22, 2.16, -.65), .56, .76, (.09, -.02)),
        follaje("copa_trasera", (-.29, 2.22, .68), .51, .85, (-.04, .09)),
    ]
    piezas = [tronco, *ramas, *centrales, *copas]
    uniones = [(tronco, rama, rama.inicio) for rama in ramas]
    uniones += [(copa, rama, rama.fin) for copa, rama in zip(copas, ramas, strict=True)]
    uniones.append((centrales[0], tronco, tronco.fin))
    return piezas, uniones


def vista_de(piezas, giro):
    # Una misma caja conservadora permite conservar el encuadre durante toda la vuelta.
    esquinas = []
    for pieza in piezas:
        radio = max(r for r, _ in pieza.radios_alturas)
        esquinas.extend(np.asarray(punto) + radio * np.array([x, y, z])
                        for punto in (pieza.inicio, pieza.fin)
                        for x in (-1, 1) for y in (-1, 1) for z in (-1, 1))
    orbital = video.Vista(np.asarray(esquinas), giro % 360, ALTURA)
    solidos = {i: pieza.solido(orbital) for i, pieza in enumerate(piezas)}
    vista = td.Vista([s.figura for s in solidos.values()], orbital.cam, orbital.escala,
                     np.full(2, video.LADO / 2), video.LADO, 0.)
    return orbital, vista, solidos


def comprobar_uniones(piezas, uniones):
    orbital, _, solidos = vista_de(piezas, 0)
    por_nombre = {pieza.nombre: solidos[i] for i, pieza in enumerate(piezas)}
    informe = []
    for soporte, pieza, punto in uniones:
        solido = por_nombre[soporte.nombre]
        local = solido.local(orbital.giro @ (punto - orbital.pivote))
        radial = float(np.hypot(local[0], local[2]))
        radio = float(np.interp(local[1], solido.perfil[:, 1], solido.perfil[:, 0]))
        correcto = 0 < local[1] < solido.perfil[-1, 1] and radial < radio
        informe.append(dict(soporte=soporte.nombre, pieza=pieza.nombre, correcto=bool(correcto),
                            distancia_al_borde=radio - radial))
    assert all(u["correcto"] for u in informe), informe
    tronco = piezas[0]
    assert tronco.inicio[1] == 0 and np.all(np.diff(np.array(tronco.radios_alturas)[1:-1, 0]) < 0)
    return informe


def dibujar(piezas, giro, taller, pincel):
    orbital, vista, solidos = vista_de(piezas, giro)
    grupos, muestras = perfiles_3d.lineas_escena(piezas, vista, solidos)
    for i, (pieza, lineas) in enumerate(grupos):
        solido = solidos[i]
        if pieza.nombre.startswith("copa_"):
            j = int(solido.perfil[:, 0].argmax())
            r, h = solido.perfil[j]
            ang = np.linspace(0, 2 * np.pi, 97)
            p = solido.mundo(np.column_stack((r * np.cos(ang), np.full(len(ang), h), r * np.sin(ang))))
            sub, cerrada = "elipse", True
        else:
            p = solido.mundo(np.array([[0, 0, 0], [0, solido.perfil[-1, 1], 0]]))
            sub, cerrada = "eje", False
        lineas.append(td.e3.Linea("construccion", sub, perfiles_3d.proyectar(p, vista), p, cerrada=cerrada))

    comparaciones, desacuerdos = 0, 0
    visibles = dict.fromkeys((p.nombre for p in piezas), 0)
    ojo = vista.cam.posicion
    for i, _, puntos, propia in muestras:
        sombra = np.zeros(len(puntos), dtype=bool)
        for j, otro in solidos.items():
            previsto = propia if i == j else otro.libres(puntos, ojo)
            independiente = oclusion_independiente(otro, puntos, ojo)
            comparaciones += len(puntos)
            desacuerdos += int(np.count_nonzero(previsto == independiente))
            sombra |= independiente
        visibles[piezas[i].nombre] += int(np.count_nonzero(~sombra))

    plan, ancho = pincel.planear_escena(taller, grupos, SEMILLA)
    dibujo, cuenta = taller.dibujar(plan, ancho, SEMILLA + 5000)
    pincel.ajustar_dibujo(dibujo, plan, ancho)
    errores = []
    for trazo, datos in zip(plan, dibujo, strict=True):
        if trazo.tipo == "contorno":
            guia = trazo.linea.P
            errores.append(td._dist2d(datos["xy_t"][:, :2], guia[:-1], guia[1:]))
    errores = 100 * np.concatenate(errores) / ancho
    resultado = dict(vista=vista, solidos=solidos, dibujo=dibujo, marcas=[])
    datos = dict(giro=giro, muestras=comparaciones, desacuerdos=desacuerdos, visibles=visibles,
                 forma_media_pct=float(errores.mean()), forma_p95_pct=float(np.percentile(errores, 95)),
                 **cuenta)
    anclajes = orbital.proyectar(np.array([extremo for p in piezas for extremo in (p.inicio, p.fin)]))
    return director.pintar(resultado, solo_firme=True), resultado, datos, anclajes


def main():
    torch.set_num_threads(4)
    piezas, uniones = construir()
    fijas = comprobar_uniones(piezas, uniones)
    taller, pincel = director.Taller(), director.Pincel()
    imagenes, filas, anclajes = [], [], []
    for giro in range(0, 361, PASO):
        imagen, resultado, datos, puntos = dibujar(piezas, giro, taller, pincel)
        imagenes.append(imagen)
        filas.append(datos)
        anclajes.append(puntos)
        if giro == 45:
            video.hoja(AQUI / "construccion.png", [director.pintar(resultado), imagen],
                       ["Construcción y solapes", "Contornos visibles"], 2, 420)
        if giro % 90 == 0:
            print(f"Giro {giro}°", flush=True)

    seleccion = list(range(0, 360, 45))
    video.hoja(AQUI / "tira.png", [imagenes[g // PASO] for g in seleccion],
               [f"{g}° · cámara a {ALTURA}°" for g in seleccion], 4, 290)
    retorno = float(np.linalg.norm(anclajes[-1] - anclajes[0], axis=1).max())
    tinta_distinta = bool(ImageChops.difference(imagenes[-1], imagenes[0]).getbbox())
    ramas = {}
    for nombre in (p.nombre for p in piezas if p.nombre.startswith("rama_")):
        estado = [f["visibles"][nombre] > 0 for f in filas[:-1]]
        ramas[nombre] = dict(oculta_en=[i * PASO for i, visible in enumerate(estado) if not visible],
                             regresa_en=[i * PASO for i, visible in enumerate(estado)
                                         if visible and not estado[i - 1]])
    resumen = {k: sum(f[k] for f in filas) for k in ("muestras", "desacuerdos", "trazos",
                                                     "por_la_mano", "de_un_toque")}
    resumen.update(retorno_px=retorno, retorno_tinta_distinta=tinta_distinta,
                   peor_forma_media_pct=max(f["forma_media_pct"] for f in filas),
                   peor_p95_pct=max(f["forma_p95_pct"] for f in filas))
    formatos = video.exportar(AQUI, imagenes)
    video.guardar(AQUI / "mediciones.json", dict(semilla=SEMILLA, altura=ALTURA, uniones=fijas, ramas=ramas,
                                                resumen=resumen, formatos=formatos, vistas=filas))
    video.guardar(AQUI / "modelo.json", [vars(p) for p in piezas])
    print(resumen, flush=True)


if __name__ == "__main__":
    main()
