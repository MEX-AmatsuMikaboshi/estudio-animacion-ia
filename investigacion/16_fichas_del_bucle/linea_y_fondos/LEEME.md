# Fichas propuestas: línea y fondos (sacadas del bucle nocturno)

**Qué es esto.** Ocho fichas **propuestas** con el formato de la biblioteca (`conocimiento/00_esquema/formato_de_ficha.md`). Juntan lo que el bucle nocturno de Codex aprendió sobre la **línea limpia** (que no se vea "de computadora", grosor, cantos, sombras, esquinas, comparación con dibujos humanos), los **fondos por lugares** y el **catálogo de objetos**. Antes estaba repartido en muchos `RESULTADO.md`, `FUENTES.md` y `medidas.json`. Todas están en `estado: borrador`. **No se tocó nada de `conocimiento/` ni de `proyectos/`**, no se corrió ningún render y no se usó la GPU. Si el usuario las aprueba, se copian a módulos nuevos de `conocimiento/` y se corre `python -I herramientas/construir_grafo.py`.

Escrito el 2026-12-04.

> **Ojo:** la **línea ajustada de T70** y las **esquinas de T77** son **propuestas que el usuario todavía no aprueba**. En las fichas aparecen así, con aviso, nunca como regla.

## Qué ficha sale de qué carpetas

| Ficha | id | Etapa | Sale de |
|---|---|---|---|
| [01_linea_de_computadora.md](01_linea_de_computadora.md) | `linea.de_computadora` | douga | `VISION_DEL_ESTUDIO.md` (2026-12-02), `nivel_4_3d/NOTAS.md` (T14), `nivel_4_3d/contorno_limpio/` (T23), `nivel_8_linea_limpia/lavabo/` y `lavabo/pulido/` (T36), `volumen/` (T41), `contra_humanos/` (T70), `investigacion/14_trazo_natural/linea_limpia/fuentes.md` |
| [02_grosor_y_puntas.md](02_grosor_y_puntas.md) | `linea.grosor_y_puntas` | douga | `nivel_8_linea_limpia/volumen/` (T41, con `demostracion.py` y `herramientas/trazo_tinta_digital.py`), `contra_humanos/` (T70, con `herramientas/trazo_tinta_digital_v2.py`), `nivel_9_fondos/recamara/` (T43), `investigacion/14_trazo_natural/volumen_y_bordes/fuentes.md` y `linea_limpia/fuentes.md` |
| [03_cantos_redondeados.md](03_cantos_redondeados.md) | `linea.cantos_redondeados` | diseno | `nivel_8_linea_limpia/volumen/` (T41), `nivel_9_fondos/bano/linea_v2/` (T43), `lavabo/criterio.md` y `lavabo/RESULTADO.md` (T36), `investigacion/14_trazo_natural/volumen_y_bordes/fuentes.md` |
| [04_lineas_de_sombra_douga.md](04_lineas_de_sombra_douga.md) | `linea.sombra_douga` | douga | `nivel_8_linea_limpia/sombras/` (T67: `RESULTADO.md` y `FUENTES.md`) |
| [05_remates_de_esquina.md](05_remates_de_esquina.md) | `linea.esquinas` | douga | `nivel_4_3d/uniones/` (T11), `contra_humanos/` (T70), `contra_humanos/esquinas/` (T77, `RESULTADO.md` y `medidas.json`) |
| [06_medir_contra_humanos.md](06_medir_contra_humanos.md) | `linea.contra_humanos` | transversal | `contra_humanos/` (T70: `RESULTADO.md`, `medidas.json`, `referencias.json`), `esquinas/medidas.json` (T77), `nivel_4_3d/uniones/` (T11), `contorno_limpio/` (T23), `volumen/` (T41), `lavabo/pulido/` (juez), `datos/opensketch/LEEME.md`, `catalogo_objetos/INDICE.md` y `taza/RESULTADO.md` |
| [07_fondos_por_lugares.md](07_fondos_por_lugares.md) | `fondos.lugares` | fondos | `nivel_9_fondos/` (baño T37 y `linea_v2`, cocina T31/T37 y `linea_v2`, recámara T43, sala T61, salón T71), `volumen/` (grifo, T41), `investigacion/14_trazo_natural/fondos/fuentes.md` y `cine/propuesta_camara.md` |
| [08_catalogo_de_objetos.md](08_catalogo_de_objetos.md) | `catalogo.objetos` | diseno | `catalogo_objetos/FORMATO.md`, `INDICE.md`, `taza/` (ficha y resultado), `lavabo/ficha.md`, `investigacion/14_trazo_natural/linea_limpia/fuentes.md` |

Notas:
- Todas las rutas de arriba están dentro de `proyectos/02_trazo_natural/`, salvo las de `investigacion/` y `herramientas/`.
- Las relaciones usan solo la lista cerrada de `conocimiento/00_esquema/relaciones.md`.
- No miré ninguna imagen. Trabajé con los textos, los JSON y el código (para sacar los pesos de línea de la línea v2 y de la propuesta T70).

## Fuentes que confirmé yo (2026-12-04)

Intenté abrir 27 fuentes. **17 dicen lo que el bucle les atribuye**, 3 se confirmaron solo en parte, 7 no se pudieron abrir y **ninguna** contradice al bucle (no hay ⚠). Para los PDF guardados (NAFCA, Kanazawa, Delta, Kohler) extraje el texto con PyMuPDF en mi carpeta temporal; no miré las imágenes.

| Fuente | Lo que comprobé | Fichas |
|---|---|---|
| Stan Prokopenko, *How to Draw with Line Weight* (Proko) | Secciones «Emphasize Shape» (contorno grueso, detalle fino), «Depth and Form» (lo cercano más grueso), «Light and Shadow» (más grueso del lado de la sombra, muy fino o nada del lado de la luz, más grueso donde las cosas se tocan) y «Unite or Separate Elements» | 01, 02, 03, 07 |
| Jose Fernandez, Art Rocket 163108, paso 7 | Engrosa las líneas del personaje principal para separarlo; el autor ha hecho storyboard para animación | 02 |
| 黃碇鈞, CLIP STUDIO TIPS 5179, «Adjusting the Line Art» | Puntas afinadas y más grosor en los cruces para que se lea qué va delante | 02 |
| CELSYS, «7. In-betweening Process», TIPS 1420, §5 y §7 | Basado en el método de Nippon Animation; capas Red/Blue para líneas de color; capa «Shadow» de borrador para el pintado por detrás, que pasa a Paintman sin poder editarse | 04 |
| NAFCA, *5・6級動画注意事項*, pp. 1–3 | Línea negra B/2B; sombra en azul y brillo en rojo; la indicación de sombra va por detrás para no escanearla; ejemplos de frente y reverso; no dejar líneas abiertas; textura solo con línea; no intercalar de forma mecánica | 01, 04, 05 |
| Suzuki, Ishizaki y Suzuki, boletín de Kanazawa College of Art n.º 66 (2022), p. 60 | Yonebayashi: el layout es el plano de obra; sin color; la dirección de la luz con una flecha. Además: series de TV a 1920 × 1080 y paneos más largos | 04, 07 |
| Production I.G, entrevista de *S.A.C. Solid State Society* | Takeda Yūsuke hizo láminas de iluminación que aclaraban la posición de la luz | 04 |
| Toei Animation, reclutamiento, «Animation Production» | 色彩設計 (colores base y de escena), 色指定 (por corte), 仕上 (aplica los colores) | 04 |
| Toei Animation, entrevista a D.C. | Láminas de lugares, estaciones y horas del día; revisa la unidad de color por episodio | 07 |
| Yoyogi Animation Academy, evento de fondos | 美術設定 como plano para storyboard y layout | 07 |
| Maxon, entrevista a J.C.STAFF (Kuroda Tomonori) | Modelo 3D en bruto, igualar el layout, detalle al final | 07 |
| DeCarlo et al., *ACM TOG* 22(3), 2003 (Crossref y página del proyecto en Princeton) | Título, autores, pp. 848–855; líneas sobre partes visibles que aclaran la forma | 02, 03 |
| Kersten, Mamassian y Knill, *Perception* 26(2), 1997 (Crossref) | El movimiento de la sombra decide la trayectoria 3D percibida; se supone luz quieta | 07 |
| OpenSketch: registro de TU Delft y Crossref | Licencia **CC0** en el resumen; *ACM TOG* 38(6), 2019, seis autores | 05, 06, 08 |
| Delta, plano 9178TLV-DST, p. 1 | 378, 234 y 184 mm en el texto | 03, 07 |
| IKEA México, PIGGÅL 505.618.28 | 7 cm de alto, 9 cm de diámetro, 30 cl | 08 |
| Kohler, Caxton K-2210-G, p. 2 | Taza de 432 × 356 mm, 112 mm de profundidad, desagüe de 44 mm | 08 |

**Confirmadas solo en parte:**
- Banks, Cooper y Piazza, *Ecological Psychology* 26(1–2), 2014, pp. 30–46: confirmé título, autores, revista y páginas (Europe PMC). El texto no lo pude leer: PMC pidió una verificación del navegador y no la salté. Queda sin confirmar lo que el bucle les atribuye (pp. 30–34, figs. 1–2).
- Van Gogh Museum, *Sketch of The Bedroom*: confirmé el título del registro; no miré la imagen ni el material.
- Artículo de OpenSketch (PDF de autores): pasa de 10 MB y no lo pude leer; no confirmé la sección 5 que cita T70. La página del proyecto no dice la licencia; el resumen de TU Delft sí.

**No las pude abrir (quedan como "solo del bucle"):** Toei *PERO'S REPORT* 2023 y 2024 (los dos PDF pasan de 10 MB; no los descargué por otra vía), escuela de Kyoto Animation (la dirección da 404), Toon Boom *Cleaning Animation*, *What is Layout Posing?* y *Job Descriptions* (403), academia de Toei (403), ACM y Sage (403; usé Crossref en su lugar). **No intenté:** manual de CELSYS p. 10, Whirlpool, Kohler K-13474, Quick, Draw!, la demostración en video de Proko (22:27) y la copia de Wikimedia del boceto de Van Gogh.

## Cosas raras que encontré en los archivos del bucle

- **Licencia de OpenSketch desactualizada en dos notas.** `datos/opensketch/LEEME.md` y `nivel_4_3d/contorno_limpio/RESULTADO.md` (T23) dicen que la licencia está [SIN VERIFICAR]; T70 la verificó y yo también: es **CC0** (resumen en TU Delft). Convendría actualizar esas dos notas (no las toqué).
- **Tres cifras distintas para "la punta" de un trazo humano:** 10–14 % (presión en puntas de trazos abiertos, T41), 52–59 % (presión en puntas que llegan a una esquina, T11) y 0,89 (grosor en el PNG, T70). No se contradicen: miden cosas distintas. La ficha 06 lo explica.
- **La "mediana humana" mezcla estilos muy distintos.** Profesionales 1–3 contra 4–6: largo de línea 10,2 contra 20,5; punta de salida 0,71 contra 0,93 (`contra_humanos/esquinas/medidas.json`).
- **Nombres de NAFCA.** El bucle dice 影線 y 影指定; el documento usa 色トレス para las líneas de color y 影塗り o ウラヌリ para la indicación por detrás. El contenido coincide.
- **Proko, sección equivocada.** El bucle atribuye lo del solape a «Depth and Form»; en la lección está en «Unite or Separate Elements» y «Light and Shadow». «Depth and Form» dice que lo cercano va más grueso.
- **Production I.G.** El entrevistado es 西村知恭 (Nishimura Tomohisa, como dice el bucle). El texto dice que las láminas fueron "útiles" a dirección y supervisión; el bucle dice "orientaron", un poco más fuerte.
- **Las esquinas T77 chocan con el color futuro.** NAFCA pide no dejar líneas abiertas para que acabado pueda pintar; las esquinas con las dos puntas cortas dejarían escapar el relleno. T77 no aumentó ese caso (3 de 18), pero hay que revisarlo cuando llegue el color.
- **Los primeros baño y cocina eran "a color"** (T37), antes de que el usuario pidiera "sin color" (2026-12-02 ~17:00). Las versiones vigentes son las de `linea_v2/`.
- **DeCarlo et al.:** el bucle cita pp. 848–850; el artículo ocupa pp. 848–855. No es error, es la parte que usa.

## Lo más importante que queda [SIN VERIFICAR]

1. **Ninguna fuente de anime** dice cuánto varía el grosor, cuánto se afinan las puntas ni cómo rematan las esquinas en un dōga real. Toda la comparación humana es con **diseñadores industriales** (OpenSketch, bocetos de presentación).
2. **Nadie (ninguna persona) ha leído** la línea v2, las sombras ni los fondos en una prueba a ciegas. La naturalidad del movimiento de las escenas está NO EJECUTADA. La única lectura humana es la del usuario.
3. **Todos los radios y pesos de línea son decisiones de diseño.** Los radios de piezas comerciales no están publicados.
4. Cómo marca el anime las **sombras proyectadas de muebles en el piso** (¿dōga o fondo pintado?).
5. Los textos de Toei (*PERO'S REPORT*), Toon Boom, Kyoto Animation y Banks et al.

## Para aprobar

- Revisar el corte (8 fichas) y los `id` propuestos (`linea.*`, `fondos.lugares`, `catalogo.objetos`).
- Decidir las etapas: cantos y catálogo en `diseno`; medir contra humanos en `transversal`.
- **Aprobar o rechazar** la línea ajustada de T70 y las esquinas de T77 (las fichas 02, 05 y 06 cambian según eso).
- Decidir si las líneas de sombra siguen en gris discontinuo o pasan a azul cuando llegue el color.
- Pedir que se actualicen las dos notas con la licencia de OpenSketch desactualizada.
