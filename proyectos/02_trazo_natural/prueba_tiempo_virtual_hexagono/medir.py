"""Mide el efecto de una marca de tiempo en un recorrido fijo, en CPU."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
ANTERIOR = CARPETA.parent / "prueba_frenado_hexagono_10px"
spec = spec_from_file_location("frenado", ANTERIOR / "medir.py")
frenado = module_from_spec(spec)
spec.loader.exec_module(frenado)
doblez, np, CAMPO = frenado.doblez, frenado.np, frenado.CAMPO
retirada = doblez.retirada
MAXIMO_RECUPERADO = 0.72


def insertar_marca(geometria, despues, punto, xy_original, tiempo, escala):
    xy, distancia = geometria
    inicio = xy[punto - 1]
    vector = xy[punto] - inicio
    norma_cuadrada = float(vector @ vector)
    assert norma_cuadrada > 0
    cruda = float(((xy_original * escala - inicio) @ vector) / norma_cuadrada)
    fraccion = float(np.clip(cruda, 0., 1.))
    centro = float(distancia[punto - 1] + fraccion * (distancia[punto] - distancia[punto - 1]))
    llegada, partida = map(float, despues[punto - 1:punto + 1, 2])
    assert llegada <= tiempo <= partida
    extremo, pausa = "interior", 0.
    if fraccion == 0:
        extremo, pausa = "inicio", tiempo - llegada
    elif fraccion == 1:
        extremo, pausa = "final", partida - tiempo
    xy_virtual = np.insert(xy, punto, inicio + fraccion * vector, axis=0)
    distancia_virtual = np.insert(distancia, punto, centro)
    trazo_virtual = np.insert(despues.astype(float), punto, [*(xy_virtual[punto] / escala), tiempo], axis=0)
    np.testing.assert_array_equal(np.delete(trazo_virtual, punto, axis=0), despues)
    np.testing.assert_allclose(np.diff(distancia_virtual), np.linalg.norm(np.diff(xy_virtual, axis=0), axis=1),
                               rtol=0, atol=doblez.TOLERANCIA)
    datos = {"fraccion_sin_recortar": cruda, "fraccion_proyectada": fraccion,
             "posicion_virtual_px": centro, "proyeccion": extremo, "pausa_virtual_ms": pausa,
             "tiempo_vecino_entrada_ms": llegada, "tiempo_virtual_ms": tiempo, "tiempo_vecino_salida_ms": partida}
    return (xy_virtual, distancia_virtual), trazo_virtual, datos


def comprobar_marca():
    trazo = np.array([[0, 0, 0], [6, 0, 6], [14, 0, 14], [20, 0, 20]], dtype=float)
    geo = doblez.recorrido(trazo, 1)
    for x, y, fraccion, extremo, pausa in ((10, 7, .5, "interior", 0), (5, 1, 0, "inicio", 5),
                                          (14, 2, 1, "final", 3)):
        virtual, tiempos, datos = insertar_marca(geo, trazo, 2, np.array([x, y]), 11., 1)
        assert (datos["fraccion_proyectada"], datos["proyeccion"], datos["pausa_virtual_ms"]) == (
            fraccion, extremo, pausa)
        total = frenado.tiempo_en_franja(virtual[1], tiempos[:, 2], 0, 20)
        np.testing.assert_allclose(total, (20, pausa), atol=1e-12)
    geo_pausa, tiempos, _ = insertar_marca(geo, trazo, 2, np.array([5, 1]), 11., 1)
    np.testing.assert_allclose(frenado.tiempo_en_franja(geo_pausa[1], tiempos[:, 2], 6, 8), (5.75, 5))
    np.testing.assert_allclose(frenado.tiempo_en_franja(geo_pausa[1], tiempos[:, 2], 4, 6), (2, 0))


def graficar(pares, medianas):
    imagen = doblez.Image.new("L", (1080, 750), 255)
    tinta = doblez.ImageDraw.Draw(imagen)
    grande, medio, chico = map(doblez.tipografia, (35, 22, 18))
    tinta.text((47, 22), "Con el instante original de la esquina", font=grande, fill=25)
    tinta.text((47, 73), "Velocidad del centro respecto a la de los lados · 32 giros emparejados", font=medio, fill=59)
    izq, der, arriba, abajo = 118, 1022, 133, 612
    orden = sorted(pares, key=lambda f: f[f"{CAMPO}_despues"])
    valores = [f[f"{CAMPO}_{n}"] for f in orden for n in ("despues", "virtual")]
    inferior = int(np.floor(np.log2(min(min(valores), medianas["personas"]))))
    superior = max(1, int(np.ceil(np.log2(max(valores)))))

    def x(v):
        return izq + (der - izq) * (np.log2(v) - inferior) / (superior - inferior)

    for potencia in range(inferior, superior + 1):
        valor = 2. ** potencia
        tinta.line((x(valor), arriba, x(valor), abajo), fill=165 if valor == 1 else 226)
        tinta.text((x(valor), abajo + 12), doblez.decimal(valor, 2) + "×", font=chico, fill=56, anchor="mt")
    for n, tono in (("personas", 120), ("antes", 72)):
        pos = x(medianas[n])
        for y in range(arriba, abajo, 10):
            tinta.line((pos, y, pos, min(y + 6, abajo)), fill=tono, width=2)
    for i, f in enumerate(orden):
        y = arriba + (i + .5) * (abajo - arriba) / len(orden)
        a, b = (x(f[f"{CAMPO}_{n}"]) for n in ("despues", "virtual"))
        tinta.line((a, y, b, y), fill=148, width=2)
        tinta.ellipse((a - 4, y - 4, a + 4, y + 4), fill=255, outline=50, width=1)
        tinta.rectangle((b - 3, y - 3, b + 3, y + 3), fill=18)
    texto = (f"○ Sin marca {doblez.decimal(medianas['despues'], 2)}×     "
             f"■ Con marca {doblez.decimal(medianas['virtual'], 2)}×")
    tinta.text((izq, 663), texto, font=medio, fill=32)
    texto = (f"Líneas punteadas · Personas {doblez.decimal(medianas['personas'], 2)}× · "
             f"Antes de retirar el punto {doblez.decimal(medianas['antes'], 2)}×")
    tinta.text((izq, 700), texto, font=chico, fill=53)
    imagen.save(CARPETA / "frenado_virtual.png")


def main():
    frenado.comprobar_medida()
    comprobar_marca()
    registros, escalas, detalles, evaluacion = doblez.reconstruir()
    humanos, pares = frenado.reunir_medidas(registros, escalas, detalles)
    assert (len(pares), len(humanos)) == (32, 205)
    previos, nuevos = [{r[:2]: r[2] for r in registros[n]} for n in (retirada.PREVIA, retirada.NUEVA)]
    for f in pares:
        clave = f["dibujo"], f["trazo"]
        i = f["punto_retirado"]
        anterior, posterior = previos[clave], nuevos[clave]
        escala = escalas[clave[0]]
        geo = doblez.recorrido(posterior, escala)
        virtual, trazo_virtual, datos = insertar_marca(geo, posterior, i, anterior[i, :2], float(anterior[i, 2]), escala)
        centro = f["centro_despues_px"]
        assert abs(datos["posicion_virtual_px"] - centro) <= doblez.TOLERANCIA
        medida = frenado.medir_frenado(virtual, trazo_virtual, centro)
        f.update(datos | {f"{k}_virtual": v for k, v in medida.items()})
        f["factor_virtual_sobre_despues"] = f[f"{CAMPO}_virtual"] / f[f"{CAMPO}_despues"]

    valores = {n: np.sort([f[f"{CAMPO}_{n}"] for f in pares]) for n in ("antes", "despues", "virtual")}
    valores["personas"] = np.sort([f[CAMPO] for f in humanos])
    medianas = {n: float(np.median(v)) for n, v in valores.items()}
    distancias = {n: doblez.distancia_cdf(v, valores["personas"]) for n, v in valores.items() if n != "personas"}
    factores = np.array([f["factor_virtual_sobre_despues"] for f in pares])
    intervalo = doblez.intervalo_por_dibujo(pares, factores)
    bajan = int(np.count_nonzero(factores < 1 - doblez.TOLERANCIA))
    suben = int(np.count_nonzero(factores > 1 + doblez.TOLERANCIA))
    zonas = {n: evaluacion["por_zona"][v]["zonas"]["giros"]
             for n, v in (("antes", retirada.PREVIA), ("despues", retirada.NUEVA))}
    extremos = [{k: f[k] for k in ("dibujo", "trazo", "proyeccion", "fraccion_sin_recortar", "pausa_virtual_ms")}
                for f in pares if f["proyeccion"] != "interior"]
    juez = {"total_pct": evaluacion["juez_total"][retirada.NUEVA]["exactitud_balanceada_pct"],
            "hexagonos_pct": evaluacion["juez_hexagonos"][retirada.NUEVA]["exactitud_balanceada_pct"],
            "puntuaciones_reproducidas": evaluacion["puntuaciones_reproducidas"]}
    recuperado = (medianas["virtual"] <= MAXIMO_RECUPERADO and medianas["virtual"] < medianas["despues"]
                  and zonas["despues"]["cortos_pct"] < zonas["antes"]["cortos_pct"])
    estado = "APROBADA" if recuperado else "FALLIDA"
    salida = {"particion": retirada.temporal.GRUPO, "dispositivo": "cpu", "pares": len(pares),
              "giros_humanos": len(humanos), "medianas": medianas, "distancias_cdf_a_personas": distancias,
              "factor_mediano_pareado": float(np.median(factores)), "intervalo_95_factor_pareado_por_dibujo": intervalo,
              "bajan": bajan, "suben": suben, "sin_cambio": len(pares) - bajan - suben, "extremos": extremos,
              "zonas_giro": zonas, "juez_del_recorrido": juez, "prueba_de_la_medida": "APROBADA",
              "recuperacion_del_frenado": estado, "examen_formal": "NO EJECUTADO", "revision_externa": "NO EJECUTADA"}
    retirada.giros.guardar_json(CARPETA / "medicion.json", salida)
    doblez.guardar_csv(CARPETA / "pares.csv", pares)
    graficar(pares, medianas)
    linea_medianas = ", ".join(f"{n} {v:.4f}×" for n, v in medianas.items())
    texto = (f"CPU y validación. {len(pares)} giros emparejados y {len(humanos)} referencias humanas.\n"
             f"Medianas: {linea_medianas}.\n"
             f"Factor mediano con marca/sin marca {np.median(factores):.4f} [{intervalo[0]:.4f}, {intervalo[1]:.4f}]. "
             f"Bajan {bajan}, suben {suben}, sin cambio {len(pares) - bajan - suben}.\n"
             f"Proyecciones en extremos: {len(extremos)}.\n"
             f"Pasos de 1 a menos de 5 px: {zonas['antes']['cortos_pct']:.2f} % → "
             f"{zonas['despues']['cortos_pct']:.2f} % con y sin marca virtual.\n"
             f"Juez del recorrido {juez['total_pct']:.2f} % total y {juez['hexagonos_pct']:.2f} % en hexágonos. "
             f"{juez['puntuaciones_reproducidas']} puntuaciones reproducidas.\n"
             f"Recuperación del frenado {estado}. Examen formal NO EJECUTADO. Revisión externa NO EJECUTADA.\n")
    (CARPETA / "salida.txt").write_text(texto, encoding="utf8")
    print(texto, end="")


if __name__ == "__main__":
    main()
