"""Comprueba los archivos del índice y prueba una variante de cada guion en CPU."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
import sys
from unittest.mock import patch

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from generar import Vistas, director, np, pintar_trazos, td, torch, v
from PIL import Image, ImageChops
from taza.generar import Taza, dibujar, preparar


def archivos(id, guion, examen):
    carpeta = AQUI / id
    if guion != examen["guion"]:
        raise ValueError(f"{id}: el examen corresponde a otro guion.")
    camara = guion["camara"]
    alturas = camara["alturas_hoja"]
    esperadas = [((camara["giro_inicial"] + 45 * paso) % 360, altura)
                 for altura in alturas for paso in range(8)]
    registradas = [(f["giro"] % 360, f["altura"]) for f in examen["hoja"]]
    if (len(alturas) != 3 or len(set(alturas)) != 3 or len(registradas) != 24
            or not np.allclose(registradas, esperadas, rtol=0, atol=1e-6)):
        raise ValueError(f"{id}: se requieren tres filas de altura, con ocho giros a 45 grados por fila.")
    if any(e not in ("APROBADA", "NO EJECUTADA") for e in examen["pruebas"].values()):
        raise ValueError(f"{id}: hay una prueba técnica pendiente o fallida.")
    for nombre, tam in (("hoja_vistas.png", (8 * 236, 3 * 260)), ("tira.png", (4 * 245, 3 * 269))):
        with Image.open(carpeta / nombre) as imagen:
            if imagen.size != tam:
                raise ValueError(f"{id}: tamaño de {nombre} incorrecto.")
            imagen.verify()
    video = carpeta / "vuelta.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-xerror", "-threads", "2", "-i", str(video),
                    "-map", "0:v:0", "-f", "null", "-"], check=True)


def cambiar(guion):
    variante = deepcopy(guion)
    p = variante["parametros"]
    constructor = variante["constructor"]
    if constructor == "balon_paneles":
        p["radio"] *= 1.1
    elif constructor == "perfil_revolucion":
        for punto in p["piezas"][0]["perfil"]:
            punto[0] *= 1.1
    elif constructor == "cubierto":
        for punto in p["perfil_longitudinal"]:
            punto[1] *= 1.1
    elif constructor == "cepillo_flexible":
        p["largos"] = [largo * 1.1 for largo in p["largos"]]
    elif constructor == "muebles_recamara":
        id = guion["id"]
        if id == "cama":
            p["grosor_colchon"] += 22
        elif id == "buro":
            p["apertura_cajon_mm"] = 0 if p["apertura_cajon_mm"] else 140
        elif id == "ropero":
            p["aperturas_grados"] = [0, 0] if any(p["aperturas_grados"]) else [28, 57]
        elif id == "vela":
            p["alto_cera"] += 15
        else:
            p["diametro_pantalla"] *= 1.08
    elif constructor == "mobiliario_calle":
        if variante["id"] == "banca_parque":
            p["alto_asiento"] += 40
        elif variante["id"] == "columpio":
            p["altura_union_asiento"] += 55
        elif variante["id"] == "poste_luz":
            p["diametro_luminaria"] *= 1.1
        else:
            p["diametro_base"] *= .92
    elif constructor in ("muebles_sala", "materiales", "utiles_escolares"):
        p["fondo"] *= 1.12
    elif constructor == "muebles_salon":
        dimension = "ancho_asiento" if variante["id"] == "silla_escolar" else "ancho"
        p[dimension] *= 1.12
    elif constructor in ("muebles_estacion", "muebles_tiendita"):
        p["ancho"] *= 1.12
    elif constructor == "lavanderia":
        p["fondo"] *= 1.08
    elif constructor == "referencias_estudiadas":
        from referencias_estudiadas import VARIANTE
        p[VARIANTE[variante["id"]]] *= 1.1
    elif constructor == "ensamble_catalogo":
        if variante["id"] == "puerta":
            p["apertura_grados"] = 0 if p["apertura_grados"] else 60
        elif variante["id"] == "pasta_dientes":
            p["ancho_sello"] *= 1.05
        elif variante["id"] == "refrigerador":
            p["apertura_enfriador_grados"] = 60
            p["apertura_congelador_grados"] = 40
        else:
            parametro = {"rueda": "ancho_neumatico", "alcantarilla": "alto_relieve", "celular": "ancho",
                         "lavabo": "ancho_taza", "fregadero": "ancho_tarja", "estufa": "ancho"}
            p[parametro[variante["id"]]] *= 1.1
    elif variante["id"] == "taza_termica":
        p["piezas"][0]["tam"][0] *= 1.1
        p["piezas"][0]["tam"][2] *= 1.1
    elif variante["id"] == "botella":
        for pieza in p["piezas"]:
            pieza["tam"][0] *= 1.1
        p["diametro_superior"]["hombros"] *= 1.1
    else:
        eje = 2 if variante["id"] == "carrito" else 0
        for pieza in p["piezas"]:
            if pieza["figura"] == "caja":
                pieza["tam"][eje] *= 1.1
            pieza["en"][eje] *= 1.1
    return variante


def medir_variante(guion):
    vistas = Vistas(guion)
    altura = vistas.alturas[-1]
    a, _, _, (p, lado, visibles), _ = vistas.tomar(vistas.giro, altura)
    c, _, _, (q, _, visibles_vuelta), _ = vistas.tomar(vistas.giro + 360, altura)
    error = float(100 * np.linalg.norm(p - q, axis=1).max() / lado)
    igual = ImageChops.difference(a, c).getbbox() is None and np.array_equal(visibles, visibles_vuelta)

    variante = Vistas(cambiar(guion))
    b, datos, _, _, _ = variante.tomar(variante.giro, altura)
    cambiados = int(np.count_nonzero(np.any(np.asarray(a) != np.asarray(b), axis=2)))
    salida = dict(pixeles_distintos=cambiados, forma_pct=datos["forma_media_pct"],
                  desacuerdos=datos["desacuerdos"], cierre_regenerado_pct=error,
                  cierre_dibujo_identico=bool(igual))
    if guion["id"] == "balon":
        # El encuadre se adapta al diámetro. Una escala uniforme se comprueba en la construcción 3D.
        medir = lambda v: float(np.ptp(v.objeto.encuadre[:, 0]) * v.escala)
        salida["diametros_mm"] = [medir(vistas), medir(variante)]
        cambia = np.isclose(salida["diametros_mm"][1], 1.1 * salida["diametros_mm"][0])
    else:
        cambia = cambiados > 0
    salida["estado"] = ("APROBADA" if cambia and error <= 1 and igual and not datos["desacuerdos"]
                        and datos["forma_media_pct"] <= 2 else "FALLIDA")
    if guion["id"] == "refrigerador" and salida["estado"] == "APROBADA":
        b.save(AQUI / "refrigerador" / "apertura.png")
    return salida


def medir_variante_taza(guion):
    variante = deepcopy(guion)
    variante["parametros"]["asa"]["radio_horizontal"] += 3
    taller, pincel = director.Taller(), director.Pincel()
    giro = guion["camara"]["giro_inicial"]
    altura = guion["camara"]["alturas_hoja"][-1]

    def muestra(datos):
        taza = Taza.desde_guion(datos)
        mallas = taza.mallas()
        vertices = np.vstack([m.vertices for m in mallas])
        triangulos = np.concatenate([m.triangulos for m in mallas])
        grupos, tapado = preparar(taza, vertices, triangulos, giro, altura)
        imagen, forma, _, _ = dibujar(taller, pincel, grupos, guion["semilla"])
        return imagen, forma["forma_media_pct"], tapado["desacuerdos"], float(np.ptp(vertices[:, 0]))

    with patch.object(td.e3, "pintar", pintar_trazos):
        a, forma_a, tapado_a, ancho_a = muestra(guion)
        b, forma_b, tapado_b, ancho_b = muestra(variante)
    cambiados = int(np.count_nonzero(np.any(np.asarray(a) != np.asarray(b), axis=2)))
    pasa = cambiados > 0 and ancho_b > ancho_a and max(forma_a, forma_b) <= 2 and tapado_a == tapado_b == 0
    return dict(estado="APROBADA" if pasa else "FALLIDA", pixeles_distintos=cambiados,
                ancho_incluido_asa_mm=[ancho_a, ancho_b], forma_pct=[forma_a, forma_b],
                desacuerdos=[tapado_a, tapado_b])


def comprobar_ensamble(guion, examen):
    """Comprueba la articulación o la aparición de detalles en el giro registrado."""
    nombre = guion["id"]
    escala = guion["mm_por_unidad"]
    if nombre == "puerta":
        from ensambles import construir_puerta
        holguras, angulos, ejes, radios = [], [], [], []
        parametros = guion["parametros"]
        for apertura in range(91):
            piezas, medidas = construir_puerta(dict(parametros, apertura_grados=apertura), escala)
            hoja = piezas[3].vertices
            eje = hoja[4]
            hacia_canto = hoja[5] - eje
            ejes.append(eje)
            radios.append(np.linalg.norm(piezas[4].vertices - eje, axis=1))
            angulos.append(np.degrees(np.arctan2(hacia_canto[2], hacia_canto[0])))
            holguras.append(medidas["holgura_minima_lados_mm"])
        error = float(np.max(np.abs(np.asarray(angulos) - np.arange(91))))
        deriva = float(np.max(np.linalg.norm(np.asarray(ejes) - ejes[0], axis=1)) * escala)
        desvio_pomo = float(np.max(np.abs(np.asarray(radios) - radios[0])) * escala)
        datos = dict(posiciones=len(angulos), holgura_minima_mm=min(holguras), error_angulo_grados=error,
                     deriva_eje_mm=deriva, desvio_radio_pomo_mm=desvio_pomo)
        pasa = min(holguras) > 0 and max(error, deriva, desvio_pomo) < 1e-7
    elif nombre == "alcantarilla":
        def barras(fila):
            return sum(fila["tinta"].get(f"relieve_{i}", 0) > 0 for i in range(8))
        baja, alta = examen["hoja"][:8], examen["hoja"][-8:]
        datos = dict(maximo_barras_en_vista_baja=max(map(barras, baja)),
                     minimo_barras_en_vista_alta=min(map(barras, alta)))
        pasa = datos["maximo_barras_en_vista_baja"] == 0 and datos["minimo_barras_en_vista_alta"] == 8
    elif nombre in ("pasta_dientes", "lavabo"):
        from ensambles_bano import comprobar
        return comprobar(nombre, guion["parametros"], escala, examen)
    elif nombre == "fregadero":
        datos = dict(punta_encima_de_tarja=examen["geometria"]["punta_encima_de_tarja"],
                     vistas_con_desague=sum(f["visibles"].get("tarja", {}).get("boca_desague", 0) > 0
                                            for f in examen["hoja"]))
        pasa = datos["punta_encima_de_tarja"] and 0 < datos["vistas_con_desague"] < len(examen["hoja"])
    elif nombre == "estufa":
        alta = examen["hoja"][-8:]
        datos = dict(quemadores=examen["geometria"]["quemadores"], perillas=examen["geometria"]["perillas"],
                     mayor_numero_de_aros_visibles=max(sum(f["visibles"].get(f"quemador_{i}", {}).get(f"aro_{i}", 0)
                                                         > 0 for i in range(4)) for f in alta))
        pasa = datos["mayor_numero_de_aros_visibles"] == datos["quemadores"] == datos["perillas"] == 4
    elif nombre == "refrigerador":
        from ensambles_cocina import medir_apertura
        return medir_apertura(guion["parametros"], escala)
    else:
        primera, segunda = (("rin", "rin_izq_cubo"), ("rin", "rin_der_cubo")) if nombre == "rueda" else (
            ("cuerpo", "pantalla"), ("modulo", "lente_0_borde"))
        estados = []
        for f in examen["vuelta"]:
            a, b = (f["visibles"].get(pieza, {}).get(marca, 0) > 0 for pieza, marca in (primera, segunda))
            estados.append((a, b))
        datos = dict(marcas=[primera[1], segunda[1]], vistas_solo_primera=estados.count((True, False)),
                     vistas_solo_segunda=estados.count((False, True)))
        pasa = datos["vistas_solo_primera"] > 0 and datos["vistas_solo_segunda"] > 0
    return dict(estado="APROBADA" if pasa else "FALLIDA", **datos)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solo", nargs="+", metavar="ID",
                        help="Comprueba estas entradas y conserva los resultados previos de las demás.")
    seleccion = parser.parse_args().solo
    torch.set_num_threads(3)
    indice = (AQUI / "INDICE.md").read_text(encoding="utf-8")
    ids = re.findall(r"\[Ficha\]\(([\w-]+)/ficha\.md\)", indice)
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("El índice debe contener entradas sin nombres repetidos.")
    for enlace in re.findall(r"\]\(([^)]+)\)", indice):
        if not (AQUI / enlace).is_file():
            raise ValueError(f"Enlace local inválido: {enlace}")

    if seleccion:
        desconocidos = set(seleccion) - set(ids)
        if desconocidos:
            raise ValueError(f"Entradas fuera del índice: {', '.join(sorted(desconocidos))}.")
        anteriores = json.loads((AQUI / "verificacion.json").read_text(encoding="utf-8"))
        faltan = set(ids) - set(seleccion) - anteriores.keys()
        if faltan:
            raise ValueError(f"Falta verificar: {', '.join(sorted(faltan))}.")
    else:
        anteriores = {}
    resultados = {}
    for id in ids:
        if seleccion and id not in seleccion:
            resultados[id] = anteriores[id]
            continue
        carpeta = AQUI / id
        guion = json.loads((carpeta / "guion.json").read_text(encoding="utf-8"))
        examen = json.loads((carpeta / "examen.json").read_text(encoding="utf-8"))
        archivos(id, guion, examen)
        if id == "taza":
            variante = json.loads((carpeta / "verificacion_variante.json").read_text(encoding="utf-8"))
            resultado = {k: variante[k] for k in ("estado", "alto_mm", "ancho_incluido_asa_mm", "pixeles_distintos")}
        elif guion["constructor"] in ("taza_cilindrica_asa_eliptica", "taza_perfil_asa_eliptica"):
            resultado = medir_variante_taza(guion)
        else:
            resultado = medir_variante(guion)
        resultados[id] = dict(archivos="APROBADA", variante=resultado)
        if guion["constructor"] == "ensamble_catalogo":
            resultados[id]["ensamble"] = comprobar_ensamble(guion, examen)
        print(id, resultado["estado"], flush=True)
    v.guardar(AQUI / "verificacion.json", resultados)
    if not all(r["variante"]["estado"] == "APROBADA" and
               r.get("ensamble", {}).get("estado", "APROBADA") == "APROBADA" for r in resultados.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
