"""Silla, botella y carrito con el director, la mano y el control de profundidad de T24."""
import argparse
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "escena_permanencia"))
from fija import ContornoLimpio, np, td, torch, v
from profundidad import Auditoria, CajaVisible, Guia, MallaVisible, guias_solido, pintar, vertices_caja
from PIL import ImageChops

NOMBRES = ("silla", "botella", "carrito")
LADOS = 128
ANGULOS = np.linspace(0, 2 * np.pi, LADOS + 1)


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


class PiezaRedonda:
    """Cilindro o cono truncado. Conserva el eje, los aros y la silueta en el espacio."""

    def __init__(self, pieza, diametro_arriba, rueda, omitir_aros, etiqueta):
        self.pieza = pieza
        self.r0, self.r1 = pieza.ancho / 2, diametro_arriba / 2
        self.h = pieza.alto
        self.eje = np.array([1., 0., 0.]) if rueda else np.array([0., 1., 0.])
        self.u = np.array([0., 1., 0.]) if rueda else np.array([1., 0., 0.])
        self.w = np.array([0., 0., 1.])
        self.base = pieza.centro - self.eje * (self.h / 2)
        self.techo = self.base + self.h * self.eje
        self.rueda = rueda
        self.omitir_aros = omitir_aros
        self.etiqueta = etiqueta

        a = self.aro(ANGULOS[:-1], 0)
        b = self.aro(ANGULOS[:-1], self.h)
        aa, bb = np.roll(a, -1, axis=0), np.roll(b, -1, axis=0)
        self.triangulos = np.concatenate((
            np.stack((a, aa, bb), axis=1), np.stack((a, bb, b), axis=1),
            np.stack((np.broadcast_to(self.base, a.shape), a, aa), axis=1),
            np.stack((np.broadcast_to(self.techo, b.shape), bb, b), axis=1),
        ))
        self.vertices = np.vstack((a, b))

    def aro(self, angulos, altura, radio=None):
        if radio is None:
            radio = self.r0 + (self.r1 - self.r0) * altura / self.h
        radial = np.cos(angulos)[:, None] * self.u + np.sin(angulos)[:, None] * self.w
        return self.base + altura * self.eje + radio * radial

    def guias(self, vista):
        ojo = vista.ojo - self.base
        eu, ew, eh = ojo @ self.u, ojo @ self.w, ojo @ self.eje
        distancia = np.hypot(eu, ew)
        # [CÁLCULO] En el generador de tangencia, la normal lateral es perpendicular a la visual.
        lado = self.r0 + (self.r1 - self.r0) / self.h * eh
        if distancia > abs(lado):
            azimut = np.arctan2(ew, eu)
            separacion = np.arccos(lado / distancia)
            angulos = azimut + np.array([-separacion, separacion])
            for i, extremos in enumerate(zip(self.aro(angulos, 0), self.aro(angulos, self.h), strict=True)):
                yield Guia(np.stack(extremos), "silueta", f"tangente_{i}")

        for nombre, altura in (("inferior", 0), ("superior", self.h)):
            if nombre not in self.omitir_aros:
                yield Guia(self.aro(ANGULOS, altura), "elipse", nombre, cerrada=True)

        if self.rueda:
            signo = np.sign(self.pieza.centro[0])
            if signo * (vista.ojo[0] - self.pieza.centro[0]) > self.h / 2:
                altura = self.h if signo > 0 else 0
                yield Guia(self.aro(ANGULOS, altura, self.r0 * .49), "elipse", "cubo_rueda", cerrada=True)

        if self.etiqueta:
            izquierda, derecha = np.radians(self.etiqueta["giros"])
            abajo, arriba = self.etiqueta["alturas"]
            angulos = np.linspace(izquierda, derecha, 64)
            yield Guia(self.aro(angulos, abajo), "elipse", "etiqueta_abajo")
            yield Guia(self.aro(angulos, arriba), "elipse", "etiqueta_arriba")
            for a, nombre in ((izquierda, "etiqueta_i"), (derecha, "etiqueta_d")):
                p = np.vstack((self.aro([a], abajo), self.aro([a], arriba)))
                yield Guia(p, "silueta", nombre)


class Objeto:
    def __init__(self, nombre):
        self.carpeta = AQUI / nombre
        guion = leer(self.carpeta / "guion.json")
        limpio, self.piezas, _ = td.leer_guion(guion)
        self.semilla = limpio["semilla"]
        self.giro = limpio["camara"]["vuelta"]
        self.bajo = limpio["camara"]["altura"]
        self.seguir = [p.nombre for p in self.piezas if p.nombre.startswith(("pata_", "rueda_"))]
        self.redondas = {}
        etiqueta = guion.get("etiqueta", {})
        vertices = []
        for p in self.piezas:
            if p.figura == "caja":
                vertices.append(vertices_caja(p))
            else:
                redonda = PiezaRedonda(p, guion.get("diametro_superior", {}).get(p.nombre, p.ancho),
                                       p.nombre in guion.get("ruedas", ()),
                                       guion.get("aros_omitidos", {}).get(p.nombre, ()),
                                       etiqueta if p.nombre == etiqueta.get("pieza") else None)
                self.redondas[p.nombre] = redonda
                vertices.append(redonda.vertices)
        self.vertices = np.vstack(vertices)
        self.omisiones = {p.nombre: (p.nombre,) for p in self.piezas}

    def preparar(self, giro, altura):
        vista = v.Vista(self.vertices, giro % 360, altura)
        solidos = {}
        for p in self.piezas:
            redonda = self.redondas.get(p.nombre)
            solidos[p.nombre] = MallaVisible(redonda.triangulos, vista) if redonda else CajaVisible(p, vista)
        auditoria = Auditoria(vista, solidos)
        grupos, detalle, colores = [], {}, {}
        for p in self.piezas:
            redonda = self.redondas.get(p.nombre)
            if redonda:
                guias = list(redonda.guias(vista))
                lineas, detalle[p.nombre] = auditoria.recortar(p, guias)
                for guia in guias:
                    if guia.nombre.startswith("etiqueta"):
                        colores[guia.nombre] = (1.5, (107, 106, 101))
                    if guia.nombre == "cubo_rueda":
                        colores[guia.nombre] = (1.6, (64, 64, 68))
            else:
                lineas, detalle[p.nombre] = auditoria.recortar(p, guias_solido(p, vista), (p.nombre,))
            grupos.append((p, lineas))
        return grupos, detalle, colores, auditoria

    def dibujar(self, giro, altura, taller, perfil, prefacio=False):
        grupos, detalle, colores, aud = self.preparar(giro, altura)
        plan, lado = perfil.planear_escena(taller, grupos, self.semilla)
        dibujo, cuenta = taller.dibujar(plan, lado, self.semilla + 5000)
        perfil.ajustar_dibujo(dibujo, plan, lado)
        imagen, tinta = pintar(dibujo, plan, aud, self.omisiones, colores)
        errores = []
        for t, d in zip(plan, dibujo, strict=True):
            guia = t.linea.P
            errores.append(td._dist2d(d["xy_t"][:, :2], guia[:-1], guia[1:]))
        errores = 100 * np.concatenate(errores) / lado
        repasos = sum(d["repaso"] for d in dibujo)
        assert repasos <= int(perfil.limite * (len(dibujo) - repasos))
        visibles = {p: sum(l["visibles"] for l in ls.values()) for p, ls in detalle.items()}
        datos = dict(giro=giro, altura=altura, **cuenta, repasos=repasos, lado_px=lado,
                     forma_media_pct=float(errores.mean()), forma_p95_pct=float(np.percentile(errores, 95)),
                     visibles=visibles, tinta=tinta, muestras=aud.muestras, desacuerdos=aud.desacuerdos,
                     tapados=aud.tapados)
        assert datos["forma_media_pct"] <= 2, datos
        intro = []
        if prefacio:
            # La entrada usa los mismos trazos, tiempos y comprobación de profundidad de la primera vista.
            total = td._tiempo_total(dibujo)
            aud_intro = Auditoria(aud.vista, aud.solidos)
            for j in range(1, 31):
                im, _ = pintar(dibujo, plan, aud_intro, self.omisiones, colores, hasta_ms=total * (j / 30))
                intro.append(im)
            assert ImageChops.difference(intro[-1], imagen).getbbox() is None
            datos["prefacio"] = dict(muestras=aud_intro.muestras, desacuerdos=aud_intro.desacuerdos)
        return imagen, datos, intro, aud.vista.proyectar(self.vertices)

    def camino(self):
        for fase, giro, altura in v.camino():
            yield fase, giro - v.GIRO_INICIAL + self.giro, altura + self.bajo * max(0, 1 - altura / 55)


def resumir(filas):
    datos = dict(vistas=len(filas), peor_forma_media_pct=max(f["forma_media_pct"] for f in filas))
    for clave in ("trazos", "por_la_mano", "repasos"):
        datos[clave] = sum(f[clave] for f in filas)
    for clave in ("muestras", "desacuerdos"):
        datos[clave] = {dominio: sum(f[clave][dominio] for f in filas) for dominio in ("guias", "tinta")}
    return datos


def comprobar_piezas(objeto, filas):
    """Encuentra la desaparición y la reaparición de cada pieza en la primera órbita."""
    primera_vuelta = [f for f in filas if f["fase"] == "vuelta a la altura"]
    total = len(primera_vuelta)
    cambios = {}
    for nombre in objeto.seguir:
        ocultas = [i for i, f in enumerate(primera_vuelta) if f["visibles"][nombre] == 0]
        assert ocultas and len(ocultas) < total, (nombre, "falta ocultación completa", ocultas)
        regresos = [(i + 1) % total for i in ocultas if (i + 1) % total not in ocultas]
        assert all(primera_vuelta[i]["tinta"].get(nombre, 0) == 0 for i in ocultas)
        assert all(primera_vuelta[i]["tinta"].get(nombre, 0) > 0 for i in regresos)
        cambios[nombre] = dict(oculta=ocultas, reaparece=regresos,
                               giros_oculta=[primera_vuelta[i]["giro"] % 360 for i in ocultas])
    if objeto.carpeta.name == "carrito":
        assert all(any(f"carroceria>{p}" in f["tapados"]["guias"] for f in filas) for p in objeto.seguir)
    return cambios


def exportar(objeto, taller, perfil, solo_hoja):
    carpeta = objeto.carpeta
    imagenes, filas, nombres = [], [], []
    for altura in v.ALTURAS:
        for paso in range(0, 360, 45):
            giro = (paso + objeto.giro) % 360
            im, datos, _, _ = objeto.dibujar(giro, altura, taller, perfil)
            imagenes.append(im)
            filas.append(datos)
            nombres.append(f"Giro {giro:.0f}° · Altura {altura:.0f}°")
    hoja = resumir(filas)
    v.hoja(carpeta / "hoja_vistas.png", imagenes, nombres, 8, 236)
    v.guardar(carpeta / "vistas.json", dict(resumen=hoja, vistas=filas))
    print(carpeta.name, "hoja", json.dumps(hoja, ensure_ascii=False), flush=True)
    if solo_hoja:
        return

    imagenes, filas, inicio, retornos = [], [], {}, {}
    for i, (fase, giro, altura) in enumerate(objeto.camino()):
        im, datos, intro, proyeccion = objeto.dibujar(giro, altura, taller, perfil, prefacio=i == 0)
        if intro:
            entrada = intro
        if fase in ("vuelta a la altura", "vuelta desde arriba") and fase not in inicio:
            inicio[fase] = (im, proyeccion, datos)
        if fase.startswith("regreso"):
            anterior = "vuelta a la altura" if fase == "regreso a la altura" else "vuelta desde arriba"
            im0, xy0, datos0 = inicio[anterior]
            error = 100 * float(np.linalg.norm(xy0 - proyeccion, axis=1).max()) / datos0["lado_px"]
            assert error <= 1 and datos["visibles"] == datos0["visibles"]
            assert ImageChops.difference(im0, im).getbbox() is None
            retornos[fase] = error
        imagenes.append(im)
        filas.append(dict(cuadro=i, fase=fase, **datos))
        if i % 24 == 0:
            print(carpeta.name, "cuadro", i, flush=True)

    ocultamientos = comprobar_piezas(objeto, filas)
    indices = [0, 17, 35, 54, 72, 84, 97, 114, 133, 151, 169, 189]
    if ocultamientos:
        caso = next(iter(ocultamientos.values()))
        i = caso["oculta"][0]
        indices = sorted({0, (i - 1) % 72, i, caso["reaparece"][0], 17, 35, 54, 84, 97, 133, 169, 189})
    titulos = [f"{i} · Giro {filas[i]['giro'] % 360:.0f}° · Altura {filas[i]['altura']:.0f}°" for i in indices]
    v.hoja(carpeta / "tira.png", [imagenes[i] for i in indices], titulos, 4, 245)
    formatos = v.exportar(carpeta, entrada + imagenes + [imagenes[-1]] * 12)
    resumen = dict(hoja=hoja, giro=resumir(filas), formatos=formatos, retornos_pct=retornos,
                   ocultamientos=ocultamientos, mano=taller.mano, prefacio=filas[0]["prefacio"])
    v.guardar(carpeta / "vuelta.json", dict(resumen=resumen, cuadros=filas))
    print(carpeta.name, json.dumps(resumen, ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("objeto", nargs="?", choices=NOMBRES)
    parser.add_argument("--solo-hoja", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    taller, perfil = td.Taller("3d"), ContornoLimpio()
    nombres = (args.objeto,) if args.objeto else NOMBRES
    for nombre in nombres:
        exportar(Objeto(nombre), taller, perfil, args.solo_hoja)


if __name__ == "__main__":
    main()
