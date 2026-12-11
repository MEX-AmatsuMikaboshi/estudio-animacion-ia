"""Piezas de cocina en milímetros, con las guías ancladas a su geometría."""
import numpy as np

from ensambles import Caja, Superficie, anillo, curva, giro_y, medidas_mm
from profundidad import Guia
from trazo_linea_limpia import Estilo

def perfil_redondo(nombre, perfil, centro, escala, eje="y", marcas=()):
    anillos = [anillo(r, h, 24) for r, h in perfil]
    if eje == "z":
        anillos = [a[:, [0, 2, 1]] * [1, 1, -1] for a in anillos]
    anillos = [(a + centro) / escala for a in anillos]
    return Superficie(nombre, anillos, [curva(anillos[i], etiqueta) for i, etiqueta in marcas])


def cuello_de_llave(altura, alcance, z, base, escala):
    radio = alcance / 2
    theta = np.linspace(0, np.pi, 21)
    h_arco = altura - 14 - radio
    centros = np.vstack(([0, base + 31, z], [0, base + h_arco - 28, z],
                        np.column_stack((np.zeros_like(theta), base + h_arco + radio * np.sin(theta),
                                         z - radio + radio * np.cos(theta))),
                        [0, base + h_arco - 25, z-alcance], [0, base + h_arco - 63, z-alcance]))
    direcciones = np.gradient(centros, axis=0)
    direcciones /= np.linalg.norm(direcciones, axis=1)[:, None]
    aros = []
    for i, (centro, eje) in enumerate(zip(centros, direcciones, strict=True)):
        r = 0 if i in (0, len(centros)-1) else 14
        a = anillo(r, 0., 16)
        aros.append((centro + a[:, :1] * [1, 0, 0] + a[:, 2:] * np.cross([1, 0, 0], eje)) / escala)
    return Superficie("llave_cuello", aros)


def fregadero(p, escala):
    ancho, fondo, boca, largo, h, diam, altura, alcance = medidas_mm(
        p, "ancho fondo ancho_tarja fondo_tarja profundidad diametro_desague altura_llave alcance_llave", escala) * escala
    if not (boca + 42 < ancho and largo + 100 < fondo and h > 30
            and diam < min(boca, largo) * .45 and altura > alcance / 2 + 100 and 75 < alcance < fondo):
        raise ValueError("Revisa las dimensiones de la tarja, el desagüe y la llave.")
    z_tarja, z_llave, borde = -40, fondo / 2 - 38, 5
    t = np.arange(48) * (2 * np.pi / 48)

    def rectangular(w, d, y, z, exponente=.34):
        c, s = np.cos(t), np.sin(t)
        return np.column_stack((w/2 * np.sign(c) * abs(c)**exponente, np.full(len(t), y),
                                z + d/2 * np.sign(s) * abs(s)**exponente)) / escala

    def desague(r, y):
        return (anillo(r, y) + [0, 0, z_tarja]) / escala

    aros = [rectangular(ancho, fondo, 0, 0), rectangular(ancho, fondo, borde, 0),
            rectangular(boca, largo, borde, z_tarja),
            rectangular(boca * .94, largo * .92, -24, z_tarja, .45),
            rectangular(boca * .78, largo * .72, -h + 8, z_tarja, .58),
            rectangular(boca * .73, largo * .66, -h, z_tarja, .60),
            desague(diam/2 + 7, -h), desague(diam/2, -h - 2),
            desague(diam/2, -h - 6),
            rectangular(boca * .76, largo * .70, -h - 6, z_tarja, .58),
            rectangular(boca + 4, largo + 4, 0, z_tarja)]
    detalles = [curva(aros[i], etiqueta) for i, etiqueta in
                ((1, "canto"), (2, "boca"), (5, "unión_fondo"), (6, "aro_desague"), (7, "boca_desague"))]
    tarja = Superficie("tarja", aros, detalles, ciclo=True)
    base = perfil_redondo("llave_base", [(0, 0), (30, 0), (30, 10), (20, 17), (20, 39), (0, 39)],
                          [0, borde, z_llave], escala, marcas=((2, "unión_base"),))
    cuello = cuello_de_llave(altura, alcance, z_llave, borde, escala)
    mando = Caja("llave_mando", np.array([33, borde + 27, z_llave + 2]) / escala,
                 np.array([35, 11, 19]) / escala)
    return [tarja, base, cuello, mando], dict(
        boca_mm=[boca, largo], desague_mm=diam, boca_z_mm=z_tarja,
        caja_empotrada_mm=[boca + 8, largo + 8], borde_apoyo_mm=0,
        punta_z_mm=z_llave-alcance, punta_encima_de_tarja=bool(abs(z_llave-alcance-z_tarja)<largo/2))


def estufa(p, escala):
    w, h, d, mesa = medidas_mm(p, "ancho alto fondo altura_parrilla", escala) * escala
    if not (mesa > 420 and h > mesa + 80 and w > 510 and d > 470):
        raise ValueError("La cubierta de la estufa debe quedar por debajo del respaldo y dar espacio a las parrillas.")

    def caja(nombre, pos, tam):
        return Caja(nombre, np.asarray(pos) / escala, np.asarray(tam) / escala)

    piezas = [
        caja("carcasa", [0, mesa/2, 10], [w, mesa, d-20]),
        caja("panel_mandos", [0, mesa*.868, -d/2+10], [w-36, mesa*.158, 20]),
        caja("cubierta_estufa", [0, mesa+4, 4], [w, 8, d-8]),
        caja("respaldo_estufa", [0, (h+mesa)/2, d/2-22], [w, h-mesa, 44]),
        caja("horno_puerta", [0, mesa*.45, -d/2+6], [w-36, mesa*.53, 12]),
        caja("horno_vidrio", [0, mesa*.45, -d/2-1.5], [w*.69, mesa*.35, 3]),
        caja("horno_tirador", [0, mesa*.677, -d/2-9], [w*.76, 24, 29]),
        caja("cajon_estufa", [0, mesa*.106, -d/2+6], [w-32, mesa*.16, 12]),
        caja("reloj_estufa", [0, mesa + (h-mesa)*.58, d/2-46], [116, 36, 4]),
    ]
    for i, (fx, fz, r) in enumerate(((-.27, -.25, 51), (.27, -.25, 47), (-.27, .23, 39), (.27, .23, 49))):
        x, z = w*fx, d*fz
        piezas.append(perfil_redondo(f"quemador_{i}", [(0, 0), (r+6, 0), (r+6, 7), (r, 10), (0, 10)],
                                     [x, mesa+8, z], escala, marcas=((3, f"aro_{i}"),)))
        largo = min(w*.38, d*.36)
        for j, signo in enumerate((-1, 1)):
            piezas.append(caja(f"parrilla_{i}_larguero_{j}", [x+signo*largo*.44, mesa+14, z], [12, 12, largo]))
            piezas.append(caja(f"parrilla_{i}_travesano_{j}", [x, mesa+14, z+signo*largo*.44], [largo*.88-12, 12, 12]))
        for j, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            interior = r * .77
            exterior = largo * .44 - 6
            longitud = exterior - interior
            medio = (exterior + interior) / 2
            piezas.append(caja(f"parrilla_{i}_punta_{j}", [x+dx*medio, mesa+14, z+dz*medio],
                               [longitud if dx else 9, 12, longitud if dz else 9]))
    for i in range(4):
        x, y = (i-1.5)*w*.19, mesa*.868
        perilla = perfil_redondo(f"perilla_{i}", [(0, 0), (26, 0), (26, 21), (21, 24), (0, 24)],
                                 [x, y, -d/2+20], escala, eje="z")
        perilla.detalles = [Guia(np.array([[x, y+6, -d/2-4.4], [x, y+19, -d/2-4.4]]) / escala,
                                 "elipse", f"marca_{i}")]
        piezas.append(perilla)
    return piezas, dict(quemadores=4, parrillas=4, perillas=4, cubierta_y_mm=mesa+8)


def refrigerador(p, escala):
    w, h, d, grosor = medidas_mm(p, "ancho alto fondo_caja grosor_puerta", escala) * escala
    aperturas = [float(p[k]) for k in ("apertura_enfriador_grados", "apertura_congelador_grados")]
    if not (w > 350 and h > 650 and d > 350 and 30 <= grosor < d*.25
            and all(0 <= angulo <= 90 for angulo in aperturas)):
        raise ValueError("Revisa las dimensiones del gabinete y las aperturas entre 0 y 90 grados.")

    def caja(nombre, centro, tam, giro=0):
        return Caja(nombre, np.asarray(centro)/escala, np.asarray(tam)/escala, giro)

    pared, z, division = 29, -d/2, h*.698
    piezas = [caja("frigo_lado_"+lado, [signo*(w-pared)/2, h/2, 0], [pared, h, d])
              for signo, lado in ((-1, "izq"), (1, "der"))]
    piezas += [caja("frigo_trasera", [0, h/2, (d-pared)/2], [w-2*pared, h, pared])]
    for nombre, y, espesor in (("base", 0, 42), ("división", division-15, 30), ("techo", h-29, 29)):
        piezas.append(caja(f"frigo_{nombre}", [0, y+espesor/2, -pared/2], [w-2*pared, espesor, d-pared]))
    for i, fraccion in enumerate((.19, .33, .49, .83)):
        piezas.append(caja(f"frigo_entrepaño_{i}", [0, h*fraccion, 13], [w-2*pared, 11, d-126]))

    # Ambas bisagras quedan delante del gabinete y permanecen fijas al abrir.
    x_eje, z_eje = -w/2 + 2, z - 3
    medidas = {}
    for nombre, y0, y1, angulo in zip(("enfriador", "congelador"), (18, division+4),
                                     (division-4, h-3), aperturas, strict=True):
        rot = giro_y(angulo)
        eje = np.array([x_eje, y0, z_eje])

        def montado(local):
            return np.asarray(local) @ rot.T + eje

        ancho = w - 4
        altura = y1-y0
        puerta = caja(f"puerta_{nombre}", montado([ancho/2, altura/2, -grosor/2]),
                      [ancho, altura, grosor], angulo)
        y_asa = altura * (.79 if nombre == "enfriador" else .30)
        for sufijo, local, tam in (
            ("asa", [ancho-70, y_asa, -grosor-30], [26, min(235, altura*.48), 20]),
            ("asa_alta", [ancho-70, y_asa+min(95, altura*.20), -grosor-11], [25, 18, 22]),
            ("asa_baja", [ancho-70, y_asa-min(95, altura*.20), -grosor-11], [25, 18, 22]),
        ):
            piezas.append(caja(f"{nombre}_{sufijo}", montado(local), tam, angulo))
        piezas.append(puerta)
        medidas[nombre] = dict(angulo_grados=angulo, eje_mm=eje.tolist(),
                               canto_mm=montado([ancho, 0, 0]).tolist(),
                               holgura_gabinete_mm=float(z-np.max(puerta.vertices[:, 2])*escala))
    return piezas, medidas


def estilo(nombre, linea):
    detalle = linea.extra["nombre"]
    fino = detalle.startswith(("marca_", "unión", "aro_", "boca_desague"))
    return Estilo(.78 if fino else 1.32, (58, 67, 65) if fino else (36, 45, 43),
                  curva=linea.sub != "arista", afinar=fino)


def construir(nombre, parametros, escala):
    return {"fregadero": fregadero, "estufa": estufa, "refrigerador": refrigerador}[nombre](parametros, escala)


def medir_apertura(p, escala):
    barrido = [refrigerador(dict(p, apertura_enfriador_grados=i, apertura_congelador_grados=i), escala)[1]
               for i in range(91)]
    error, deriva, holgura = [], [], []
    for nombre in barrido[0]:
        eje = np.asarray([m[nombre]["eje_mm"] for m in barrido])
        vector = np.asarray([m[nombre]["canto_mm"] for m in barrido]) - eje
        estimada = np.degrees(np.arctan2(-vector[:, 2], vector[:, 0]))
        error.append(float(np.max(abs(estimada - np.arange(91)))))
        deriva.append(float(np.max(np.linalg.norm(eje - eje[0], axis=1))))
        holgura.extend(m[nombre]["holgura_gabinete_mm"] for m in barrido)
    pasa = max(error + deriva) < 1e-7 and min(holgura) > 0
    return dict(estado="APROBADA" if pasa else "FALLIDA", posiciones_por_puerta=len(barrido),
                error_angulo_grados=max(error), deriva_eje_mm=max(deriva), menor_holgura_mm=min(holgura))
