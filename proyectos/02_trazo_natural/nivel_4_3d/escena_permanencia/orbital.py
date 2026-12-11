"""Termina T24 en CPU. python -B -I .../orbital.py [orbital|mesa]."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fija import AQUI, CUADROS, ContornoLimpio, a_escena, cambios, libre_en_esfera, marca_esfera, np, td, torch, v
from profundidad import Auditoria, CajaVisible, EsferaVisible, Guia, MallaVisible, dibujar, guias_solido, vertices_caja
from scipy.interpolate import PchipInterpolator
from PIL import ImageChops

OBJETOS = AQUI.parent / "objetos_reales"
sys.path.insert(0, str(OBJETOS / "taza"))
from dibujar import guias as guias_taza
import geometria as taza


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def informe(carpeta, imagenes, filas, seleccion, resumen):
    carpeta.mkdir(exist_ok=True)
    v.hoja(carpeta / "tira.png", [imagenes[i] for i in seleccion],
           [f"Cuadro {i}   Giro {filas[i]['giro'] % 360:.0f}°" for i in seleccion], 4, 245)
    for dominio in ("guias", "tinta"):
        for clave in ("muestras", "desacuerdos"):
            resumen.setdefault(clave, {})[dominio] = sum(f[clave][dominio] for f in filas)
    resumen.update(cuadros=len(filas), trazos=sum(f["trazos"] for f in filas),
                   de_la_mano=sum(f["por_la_mano"] for f in filas), repasos=sum(f["repasos"] for f in filas),
                   max_repasos_pct=max(100 * f["repasos"] / (f["trazos"] - f["repasos"]) for f in filas),
                   peor_forma_media_pct=max(f["forma_media_pct"] for f in filas))
    resumen["formatos"] = v.exportar(carpeta, imagenes)
    v.guardar(carpeta / "mediciones.json", dict(resumen=resumen, cuadros=filas))
    print(json.dumps(resumen, ensure_ascii=False), flush=True)


class PelotaYCaja:
    def __init__(self):
        limpio, (self.caja, self.pelota), _ = td.leer_guion(leer(AQUI / "caja_y_pelota.json"))
        self.semilla = limpio["semilla"]
        self.radio = self.pelota.ancho / 2
        self.inicio = float(self.pelota.base[0])
        self.ruta = np.linspace(self.inicio, -self.inicio, CUADROS)
        c = self.pelota.centro
        extremo = c + [-2 * self.inicio, 0, 0]
        self.encuadre = np.vstack((vertices_caja(self.caja), c - self.radio, c + self.radio,
                                   extremo - self.radio, extremo + self.radio))
        # El primer tramo deja ver el ocultamiento. El resto rodea la caja y muestra el orden inverso.
        u = np.linspace(0, 1, CUADROS)
        self.giros = limpio["camara"]["vuelta"] + PchipInterpolator([0, .42, .66, 1], [0, 15, 155, 360])(u)
        self.alturas = limpio["camara"]["altura"] + 7 * np.sin(np.pi * u) ** 2

    def preparar(self, i):
        x = self.ruta[i]
        self.pelota.base[0] = x
        c = self.pelota.centro
        vista = v.Vista(self.encuadre, self.giros[i] % 360, self.alturas[i])
        aud = Auditoria(vista, dict(caja=CajaVisible(self.caja, vista), pelota=EsferaVisible(self.pelota, vista)))
        lc, visibles_caja = aud.recortar(self.caja, guias_solido(self.caja, vista), ("caja",))
        lp, visibles_pelota = aud.recortar(self.pelota, guias_solido(self.pelota, vista), ("pelota",))
        angulo = float(np.rad2deg(-(x - self.inicio) / self.radio))
        marca = marca_esfera(c, self.radio, angulo)
        frente = np.einsum("ij,ij->i", marca - c, vista.ojo - marca) >= 0
        assert np.array_equal(frente, libre_en_esfera(marca, c, self.radio, vista.ojo))
        libre = aud.libres(marca, "marca", "guias", ("pelota",)) & frente
        lp.extend(v.fragmentos(marca, libre, vista, "silueta", nombre="marca"))
        visibles_pelota["marca"] = dict(muestras=len(marca), visibles=int(libre.sum()))
        centro_px, caja_px = vista.proyectar(np.vstack((c, self.caja.centro)))
        datos = dict(cuadro=i, giro=float(self.giros[i]), altura=float(self.alturas[i]), x=float(x),
                     centro=c.tolist(), centro_px=centro_px.tolist(), giro_pelota=angulo,
                     centro_relativo_x_px=float(centro_px[0] - caja_px[0]),
                     caja=visibles_caja, pelota=visibles_pelota)
        return [(self.caja, lc), (self.pelota, lp)], aud, datos

    def comprobar(self, filas):
        geo = cambios([not any(l["visibles"] for l in f["pelota"].values()) for f in filas])
        tinta = cambios([not f["pixeles"].get("pelota", 0) for f in filas])
        assert len(geo) == len(tinta) > 0, (geo, tinta)
        for (a, b), (c, d) in zip(geo, tinta, strict=True):
            assert 0 < a <= b and b < CUADROS - 1
            assert max(abs(a - c), abs(b - d)) <= 1, (geo, tinta)
            assert filas[a - 1]["centro_relativo_x_px"] < 0 < filas[b + 1]["centro_relativo_x_px"]
        assert max(b - a + 1 for a, b in geo) >= 3
        centros = np.array([f["centro"] for f in filas])
        avances = np.diff(centros[:, 0])
        giros_rueda = np.deg2rad([f["giro_pelota"] for f in filas])
        assert np.allclose(centros[:, 1], self.radio) and np.allclose(centros[:, 2], centros[0, 2])
        assert np.all(avances > 0) and np.allclose(avances, avances[0])
        assert np.allclose(np.diff(giros_rueda) * self.radio, -avances)
        assert np.isclose(filas[-1]["giro"] - filas[0]["giro"], 360)
        detras = [f["cuadro"] for f in filas if "caja>pelota" in f["tapados"]["guias"]]
        delante = [f["cuadro"] for f in filas if "pelota>caja" in f["tapados"]["guias"]]
        assert delante and detras
        px = np.linalg.norm(np.diff([f["centro_px"] for f in filas], axis=0), axis=1)
        return dict(ocultos_geometria=geo, ocultos_tinta=tinta, reaparece=[b + 1 for _, b in geo],
                    paso_escena=float(np.max(avances)), salto_max_px=float(px.max()),
                    cuadros_caja_tapa_pelota=detras, cuadros_pelota_tapa_caja=delante)


def orbital(taller, perfil):
    escena = PelotaYCaja()
    imagenes, filas = [], []
    for i in range(CUADROS):
        grupos, aud, fila = escena.preparar(i)
        im, datos = dibujar(taller, perfil, grupos, aud, escena.semilla, {"caja": ("caja",), "pelota": ("pelota",)})
        filas.append(dict(**fila, **datos))
        imagenes.append(im)
        if i % 24 == 0:
            print(f"Orbital {i}/{CUADROS - 1}", flush=True)
    resumen = escena.comprobar(filas)
    delante = resumen["cuadros_pelota_tapa_caja"]
    indices = {0, 12, delante[len(delante) // 2], CUADROS - 1}
    for a, b in resumen["ocultos_geometria"]:
        indices.update((max(0, a - 2), (a + b) // 2, b + 1, min(b + 2, CUADROS - 1)))
    informe(AQUI / "orbital", imagenes, filas, sorted(indices), resumen)


def top(p):
    return float(p.base[1] + p.alto)


def caja_apoya(sujeta, soporte):
    return (np.isclose(sujeta.base[1], top(soporte))
            and abs(sujeta.base[0] - soporte.base[0]) + sujeta.ancho / 2 <= soporte.ancho / 2
            and abs(sujeta.base[2] - soporte.base[2]) + sujeta.fondo / 2 <= soporte.fondo / 2)


class Mesa:
    def __init__(self):
        guion = leer(AQUI / "mesa.json")
        _, mesa, _ = td.leer_guion(guion)
        tablero, *patas = mesa
        # Se conserva la forma del libro de T22 y se coloca sobre el tablero.
        libro = leer(OBJETOS / "libro" / "guion.json")
        dx, dz = guion["libro_x_z"]
        for p in libro["piezas"]:
            x, y, z = p["en"]
            p["en"] = [x + dx, y + top(tablero), z + dz]
        limpio_libro, piezas_libro, _ = td.leer_guion(libro)
        tapa_inferior, _, tapa_superior, lomo = piezas_libro
        corrimiento = guion["taza_corrimiento_z"]
        self.base_taza = tapa_superior.base + [0, tapa_superior.alto, corrimiento]
        self.taza = [td.Pieza("taza_cuerpo", "cilindro", 1, 1, 1), td.Pieza("taza_asa", "cilindro", 1, 1, 1)]
        self.mallas_taza = [m.triangulos + self.base_taza for m in taza.geometria()]
        self.cajas = mesa + piezas_libro
        self.vertices = [vertices_caja(p) for p in self.cajas]
        self.encuadre = np.vstack([*self.vertices, *(m.reshape(-1, 3) for m in self.mallas_taza)])
        self.marcas_libro = limpio_libro["calcomanias"]
        self.semilla = guion["semilla"]
        self.giros = guion["camara"]["vuelta"] + np.linspace(0, 360, CUADROS)
        self.alturas = guion["camara"]["altura"] + 16 * np.sin(np.linspace(0, np.pi, CUADROS)) ** 2
        assert all(p.base[1] == 0 and np.isclose(top(p), tablero.base[1]) for p in patas)
        for p in patas:
            assert abs(p.base[0]) + p.ancho / 2 < tablero.ancho / 2
            assert abs(p.base[2]) + p.fondo / 2 < tablero.fondo / 2
        assert all(caja_apoya(p, tablero) for p in (tapa_inferior, lomo))
        assert taza.RADIO_EXTERIOR <= tapa_superior.ancho / 2
        assert abs(corrimiento) + taza.RADIO_EXTERIOR <= tapa_superior.fondo / 2
        assert np.isclose(min(m[:, :, 1].min() for m in self.mallas_taza), top(tapa_superior))
        self.apoyos = dict(patas_piso=0, patas_tablero=float(tablero.base[1]),
                           tablero_libro=top(tablero), libro_taza=top(tapa_superior))

    def preparar(self, i):
        vista = v.Vista(self.encuadre, self.giros[i] % 360, self.alturas[i])
        solidos = {p.nombre: CajaVisible(p, vista) for p in self.cajas}
        solidos.update((p.nombre, MallaVisible(m, vista)) for p, m in zip(self.taza, self.mallas_taza, strict=True))
        aud = Auditoria(vista, solidos)
        grupos, detalle, colores = [], {}, {}
        for pieza in self.cajas:
            guias = list(guias_solido(pieza, vista))
            for marca in self.marcas_libro:
                if marca["pieza"] != pieza.nombre:
                    continue
                cara = td.cara_caja(solidos[pieza.nombre].fig, marca["cara"])
                if np.dot(cara.normal, vista.cam.posicion - cara.origen) <= 0:
                    continue
                for j, trazo in enumerate(marca["trazos"]):
                    uv = marca["centro"] + np.asarray(trazo) * marca["tam"]
                    nombre = f"{pieza.nombre}/{marca['cara']}/{j}"
                    guias.append(Guia(a_escena(cara.puntos(uv), vista), "arista", nombre))
                    colores[nombre] = (1.5, (112, 100, 84))
            lineas, detalle[pieza.nombre] = aud.recortar(pieza, guias, (pieza.nombre,))
            grupos.append((pieza, lineas))
        for pieza, curvas in zip(self.taza, guias_taza(vista.ojo - self.base_taza), strict=True):
            guias = [Guia(p + self.base_taza, sub, f"{pieza.nombre}/{j}", cerrada)
                     for j, (p, sub, cerrada) in enumerate(curvas)]
            lineas, detalle[pieza.nombre] = aud.recortar(pieza, guias)
            grupos.append((pieza, lineas))
        fila = dict(cuadro=i, giro=float(self.giros[i]), altura=float(self.alturas[i]), detalle=detalle)
        return grupos, aud, fila, colores


def mesa(taller, perfil):
    escena = Mesa()
    imagenes, filas, extremos = [], [], []
    omisiones = {p.nombre: (p.nombre,) for p in escena.cajas + escena.taza}
    for i in range(CUADROS):
        grupos, aud, fila, colores = escena.preparar(i)
        im, datos = dibujar(taller, perfil, grupos, aud, escena.semilla, omisiones, colores)
        filas.append(dict(**fila, **datos))
        imagenes.append(im)
        if i in (0, CUADROS - 1):
            extremos.append(aud.vista.proyectar(escena.encuadre))
        if i % 24 == 0:
            print(f"Mesa {i}/{CUADROS - 1}", flush=True)
    assert np.isclose(filas[-1]["giro"] - filas[0]["giro"], 360)
    regreso = float(np.linalg.norm(extremos[-1] - extremos[0], axis=1).max())
    assert regreso < 1e-9 and ImageChops.difference(imagenes[0], imagenes[-1]).getbbox() is None
    interacciones = {}
    objetos = {p.nombre: "mesa" for p in escena.cajas[:5]}
    objetos.update((p.nombre, "libro") for p in escena.cajas[5:])
    objetos.update((p.nombre, "taza") for p in escena.taza)
    for fila in filas:
        visibles = {objetos[p] for p, n in fila["pixeles"].items() if n}
        assert visibles == {"mesa", "libro", "taza"}, (fila["cuadro"], visibles)
        pares = {tuple(objetos[n] for n in par.split(">")) for par in fila["tapados"]["guias"]}
        for delante, detras in pares:
            if delante != detras:
                clave = f"{delante}>{detras}"
                interacciones[clave] = interacciones.get(clave, 0) + 1
    assert {frozenset(p.split(">")) for p in interacciones} == {
        frozenset(("mesa", "libro")), frozenset(("mesa", "taza")), frozenset(("libro", "taza"))
    }, interacciones
    informe(AQUI / "mesa", imagenes, filas, list(range(0, CUADROS, 9)) + [CUADROS - 1],
            dict(apoyos=escena.apoyos, retorno_px=regreso, cuadros_con_tapado=interacciones))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("escena", nargs="?", choices=("orbital", "mesa"))
    args = ap.parse_args()
    torch.set_num_threads(5)
    taller, perfil = td.Taller("3d"), ContornoLimpio()
    if args.escena != "mesa":
        orbital(taller, perfil)
    if args.escena != "orbital":
        mesa(taller, perfil)


if __name__ == "__main__":
    main()
