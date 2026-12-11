# Tareas del bucle: escuela de trazo natural

Marcas: `[ ]` pendiente · `[~]` a medias · `[x]` hecha · `[!]` no se pudo (ver bitácora).
Las carpetas son relativas a `proyectos/02_trazo_natural/`. Lo que más importa: **que el trazo se vea natural**.

- [x] T01 · Investigación: cómo aprende a dibujar una persona y qué hace natural un trazo (hecha: Claude, 2026-11-28 02:06; faltan páginas exactas y algunas reglas [SIN VERIFICAR], ver bitácora)
  - Carpeta: `investigacion/14_trazo_natural/`. Necesita: nada. (Buena para Codex: es búsqueda larga.)
  - Qué:
    - **Cómo se enseña a dibujar desde cero**: los ejercicios de principiante y de niño, en orden (líneas, curvas, óvalos, figuras, sombreado), en libros con ISBN (por ejemplo *Drawing on the Right Side of the Brain* de Betty Edwards, *Keys to Drawing* de Bert Dodson, *Drawing on the Artist Within*, cuadernos de ejercicios de 運筆 / 線の練習 japoneses) y profesionales reconocidos.
    - **Cómo se mueve la mano**: el modelo sigma-lognormal de Réjean Plamondon, el *minimum jerk* de Flash y Hogan (1985), la ley de potencia de 2/3 de Lacquaniti, Terzuolo y Viviani (1983), la ley de Fitts, y la investigación sobre temblor fisiológico (frecuencia). Con DOI o URL.
    - **Qué delata un trazo de máquina**: estudios de detección de escritura o firmas sintéticas, y modelos de trazo como *sketch-rnn* (Ha y Eck, 2017, arXiv:1704.03477) y otros posteriores que generan trazos punto por punto.
  - Hecho cuando: hay `fuentes.md` (cada fuente con su enlace o ISBN y qué dice, con página o minuto si aplica), `curriculo_propuesto.md` (los niveles con sus ejercicios y de dónde sale cada uno) y `que_hace_natural_un_trazo.md` (una lista de rasgos medibles: perfil de velocidad en campana, frenado en curvas, temblor, afinado de inicio y final, pasarse del punto, corregir, cierres imperfectos, variación entre repeticiones), cada rasgo con su fuente o [SIN VERIFICAR].

- [x] T02 · Datos: leer los trazos humanos, medirlos y el vigilante de la gráfica (hecha: Claude, 02:25; ver `nivel_0_datos/NOTAS.md`; falta probar un entrenamiento largo con el vigilante)
  - Carpeta: `datos/` y `nivel_0_datos/`. Herramientas nuevas: `herramientas/trazo_datos.py`, `herramientas/trazo_vigilante.py`. Necesita: nada.
  - Qué:
    - Un lector de `datos/quickdraw_raw/*.ndjson`: solo `recognized: true`; separa cada dibujo en trazos con (x, y, t); normaliza el tamaño; quita trazos de menos de 3 puntos. Guarda un `.npz` por categoría en `datos/procesado/` para entrenar rápido.
    - Mide en los trazos humanos los rasgos de T01 que se puedan medir sin T01 (velocidad a lo largo del trazo, relación curvatura-velocidad, duración, número de trazos por dibujo, cuánto se pasa o no llega al cerrar un círculo, orden y dirección de los trazos). Guarda las tablas en `nivel_0_datos/medidas_humanas.json`.
    - Una hoja PNG con 40 trazos humanos de varias categorías y una tira que muestre uno dibujándose en el tiempo.
    - `trazo_vigilante.py`: corre otro comando (el entrenamiento), anota cada 30 s `nvidia-smi` (temperatura, consumo, memoria, uso) en un CSV y lo detiene si pasa de 84 °C o si `nvidia-smi` falla. Pruébalo con un entrenamiento de juguete de 1 minuto que use la GPU, y comprueba que PyTorch ve la Quadro GP100 (`torch.cuda.get_device_name(0)`, y que una multiplicación de matrices corre en la GPU sin error).
  - Hecho cuando: existen los `.npz`, `medidas_humanas.json`, la hoja, el vigilante probado con su CSV, y `nivel_0_datos/NOTAS.md` con los comandos.

- [x] T03 · El punto de partida: ¿qué tan "de computadora" se ven nuestros trazos de antes? (hecha: Claude, 02:50; marca a superar ~35/100, humanos 93–98; ver `nivel_0_datos/linea_base.md`)
  - Carpeta: `nivel_0_datos/`. Herramienta nueva: `herramientas/trazo_naturalidad.py`. Necesita: T02.
  - Qué: un programa que compare un conjunto de trazos contra los humanos con las medidas de T02 (por ejemplo, una distancia entre distribuciones por rasgo y una calificación total de 0 a 100). Mide con él los trazos de `motor_trazos.py`, los del calco U01 v4.1 (como formas; si no tienen tiempo, dales velocidad pareja, que es lo que hace hoy el SVG animado) y trazos de juguete (Bézier perfectas). Esa es la marca a superar.
  - Hecho cuando: hay `linea_base.md` con la tabla de calificaciones y una hoja que pone lado a lado lo humano y lo nuestro.

- [x] T04 · El juez v1: un modelo que distingue trazo humano de trazo de máquina (hecha: Claude, 02:52; 99.2 % en dibujos nuevos y 99.3 % en categorías nunca vistas; ver `juez/NOTAS.md`)
  - Carpeta: `juez/`. Herramienta nueva: `herramientas/trazo_juez.py`. Necesita: T02.
  - Qué: un clasificador chico (por ejemplo, una red 1D o un GRU con x, y, t y sus diferencias). Positivos: trazos humanos. Negativos: trazos humanos "arreglados" (suavizados, remuestreados con velocidad pareja, con temblor artificial de seno, vueltos Bézier) y los trazos de T03. Separa los datos en entrenamiento y prueba, con categorías y personas distintas si se puede. Entrena en GPU con el vigilante.
  - Hecho cuando: el juez saca ≥ 90 % en la prueba, hay `juez/NOTAS.md` con la exactitud por tipo de negativo, la gráfica de entrenamiento y el CSV de temperatura, y un comando para calificar cualquier `.npz` de trazos.

- [x] T05 · Nivel 1, la mano v1: humanizar líneas y curvas (aprendida de los humanos) (hecha: Codex, 03:13; 50 guías nuevas y cinco repeticiones por forma en `nivel_1_mano/`; examen pendiente)
  - Carpeta: `nivel_1_mano/`. Herramienta nueva: `herramientas/trazo_mano.py`. Necesita: T02 y T04.
  - Qué: el modelo "mano": recibe una guía (polilínea perfecta, sin tiempo) y entrega el trazo humano (x, y, t). Pares de entrenamiento: guía = el trazo humano simplificado (por ejemplo, Ramer-Douglas-Peucker y suavizado) y remuestreado a velocidad pareja; meta = el trazo humano crudo. Sugerencias: un modelo secuencial con salida probabilística (mezcla de gaussianas como sketch-rnn) para que **cada repetición salga distinta**; un ruido o "estilo" latente para variar. Empieza con trazos de una sola pieza (line, squiggle, zigzag y los trazos sueltos de circle). Compáralo contra una mano por reglas (sigma-lognormal o minimum jerk con temblor, de T01) como referencia.
  - Hecho cuando: la mano dibuja 50 guías nuevas (líneas, curvas en C y en S, zigzag, espiral) y hay una hoja con la guía en gris y el trazo encima, más 5 repeticiones de la misma guía para ver que varían.

- [!] T06 · Examen del nivel 1 (4 intentos FALLIDOS en el juez; el mejor es el 4 con la mano v4: juez 74,7 % (meta ≤ 60 %), naturalidad 94,0 y forma 0,75 % APROBADAS, Claude 12/24 a ciegas = azar. Falta: que la mano se quede quieta al final como la persona y que gire menos entre pasos; ver `nivel_1_mano/examen_intento4/RESULTADO.md`. El usuario decide. Se sigue con T07 usando la mano v4)
  - [x] Intento 2: ritmo de entrada y salida de plantillas humanas de entrenamiento (`herramientas/trazo_mano_v2.py`). FALLIDO en el juez (87,5 %); ver `nivel_1_mano/examen_intento2/RESULTADO.md`.
  - [x] Intento 3: mano reentrenada sin el ruido de ±0,5 píxel (`herramientas/trazo_mano_v3.py`). FALLIDO en validación (menos giro, pero pasos demasiado parejos, naturalidad 87,5); examen NO EJECUTADO. Ver `nivel_1_mano/examen_intento3/RESULTADO.md`.
  - [x] Intento 4: la mano decide el tiempo de cada punto (primero el intervalo, luego el paso), con los datos de la v1; `herramientas/trazo_mano_v4.py`; comparar en validación y, si mejora, examen en `nivel_1_mano/examen_intento4/` excluyendo los dibujos de los intentos 1–3. Mejoró en validación; examen FALLIDO en el juez (74,7 %). (Claude, 04:06–04:40)
  - Carpeta: `nivel_1_mano/examen/`. Necesita: T05.
  - Qué: reentrena el juez **contra la mano nueva** (sus trazos como negativos) y mide. Aprueba si: el juez reentrenado acierta ≤ 60 %, `trazo_naturalidad.py` da al menos 80/100 y la mano sigue la guía (error medio ≤ 5 % del tamaño). Haz la **hoja a ciegas**: 24 trazos mezclados, humanos y de la mano, sin rótulo (clave en `clave.json`). Si pasa lo automático, pide la revisión externa (ver PROMPT, sección 4). Si no, intento N con lo que cambias.
  - Hecho cuando: los tres números pasan, la revisión externa llegó y se aplicaron sus arreglos, y `RESULTADO.md` dice todo con números.

- [!] T07 · Nivel 2: figuras de varios trazos (círculo, cuadrado, triángulo, estrella, hexágono) (4 intentos FALLIDOS en el juez; el mejor es el 4 con la mano v7: juez 69,0 % (meta ≤ 60 %; círculo 57,9 %), naturalidad 91,5 y forma 0,76 % APROBADAS; Claude 6/24 a ciegas (su pista estaba al revés: la persona tiembla más en los tramos rectos). Falta: temblor en tramos largos y esquinas de estrella y triángulo; ver `nivel_2_figuras/examen_intento4/RESULTADO.md`. El usuario decide. Se sigue con T08 usando la mano v7)
  - [x] Intento 1 (`nivel_2_figuras/examen/`): planeador + mano v5, lambda 1. FALLIDO en el juez (69,6 %; meta ≤ 60 %); naturalidad 90,8 y forma 0,98 % APROBADAS; Claude 12/24 a ciegas (azar). Ver `examen/RESULTADO.md`. (Claude, 11:38–11:55)
  - [x] Intento 2 (`nivel_2_figuras/examen_intento2/`): mano v5 con temperatura 0,7 y personas nuevas. FALLIDO: juez 72,2 % (peor), naturalidad 91,0, forma 0,72 %, Claude 16/24. Bajar la temperatura la vuelve más limpia y más fácil de reconocer: camino descartado. Diagnóstico: el juez se apoya sobre todo en los últimos 3 puntos del trazo (`examen/donde_mira.json`). (Claude, 11:48–11:53)
  - [x] Intento 3 (`nivel_2_figuras/examen_intento3/`): mano v6 (`herramientas/trazo_mano_v6.py`) = la v5 con los últimos 6 pasos de cada trazo pesando 4 veces más (5 min). FALLIDO en validación (quieta al final 14 % contra 17 % de la v5 y 31 % de la persona; naturalidad 85,1 contra 88,2); examen NO EJECUTADO. Ver `examen_intento3/RESULTADO.md`. (Claude, 11:53–12:02)
  - [x] Intento 4 (`nivel_2_figuras/examen_intento4/`): hipótesis del ruido CONFIRMADA (persona quieta al final 37,9 %; con ruido la meta solo permite 18 %). Mano v7 (`herramientas/trazo_mano_v7.py`) = v5 con metas quietas en 0 exacto, 5 min. Validación APROBADA (quieta al final 36 % contra 31 % de la persona). Examen FALLIDO en el juez: 69,0 %. (Claude, 12:02–12:14)
  - Carpeta: `nivel_2_figuras/`. Necesita: T06 (o T06 en `[!]`).
  - Qué: un "planeador" que decida, como una persona, **en cuántos trazos, en qué orden, en qué dirección y dónde empieza** cada figura (aprendido o medido de Quick, Draw!: por ejemplo, ¿la gente cierra el círculo en sentido antihorario y empezando arriba?), y la mano de T05 para cada trazo. Cierres imperfectos y esquinas humanas (frenar, a veces levantar el lápiz). Si hace falta, entrena la mano con trazos de estas categorías.
  - Hecho cuando: hay una hoja con 10 de cada figura y su examen, como en T06 (juez reentrenado ≤ 60 %, naturalidad ≥ 80, hoja a ciegas, revisión externa), con `RESULTADO.md`.

- [!] T08 · Nivel 3: rasgos sueltos (ojo, nariz, oreja, boca, cara sencilla, hoja, taza, luna) (4 intentos FALLIDOS en el juez; el mejor es el 4: mano v8 c3 "grabada" con piso de 5 px como Quick, Draw!: juez 68,1 % (meta ≤ 60 %), naturalidad 94,5 y forma 1,53 % APROBADAS, Claude 14/24 a ciegas. Descubrimiento: Quick, Draw! no guarda pasos de menos de ~5 px y la mano sí; eso delataba a la mano en todos los niveles. Falta: temblor fino (88 contra 97). Ver `nivel_3_rasgos/examen_intento4/RESULTADO.md`. El usuario decide. El ojo de los nuestros pasa a T09)
  - [x] Intento 1 (`nivel_3_rasgos/`): guías = dibujos humanos de la mitad A vueltos perfectos + mano v7. FALLIDO en el juez (74,5 %); naturalidad 91,8 y forma 1,52 % APROBADAS; Claude 14/24 a ciegas. La mano va demasiado rápido en los rasgos (ver `nivel_3_rasgos/RESULTADO.md`). (Claude, 12:20–12:50)
  - [x] Intento 2 (`nivel_3_rasgos/examen_intento2/`): mano v8 (`herramientas/trazo_mano_v8.py`) = v7 + 42 419 trazos de rasgos (sin personas del examen), 3 corridas, se usa la c3. FALLIDO en el juez (74,2 %; intento 1: 74,5 %); naturalidad 94,2 (antes 91,8), temblor 87,6 (antes 79,8) y forma 1,57 % APROBADAS; velocidad ya casi humana; Claude 14/24. La velocidad no era la pista; sospechoso: giro entre pasos (0,17 contra 0,115). Ver `examen_intento2/RESULTADO.md`. (Claude, 12:28–13:05)
  - [x] Intento 3 (`nivel_3_rasgos/examen_intento3/`): mano v8 c3 con el trazo suavizado (filtro [1,2,1]/4 dos veces). El juez viejo bajaba a 60,7 %, pero el juez reentrenado sube a **94,2 %**: FALLIDO, camino descartado. En el diagnóstico salió la pista del piso de 5 px (`distancia_minima.json`). (Claude, 13:03–13:15)
  - [x] Intento 4 (`nivel_3_rasgos/examen_intento4/`): mano v8 c3 sin suavizar, grabada con piso de 5 px. FALLIDO en el juez (**68,1 %**, el mejor del nivel); naturalidad 94,5 y forma 1,53 % APROBADAS; Claude 14/24. (Claude, 13:17–13:27)
  - [ ] Pasó a T09: la mano dibujando un ojo de los nuestros (`pruebas/frente_U01/cambio_rasgos/`).
  - Carpeta: `nivel_3_rasgos/`. Necesita: T07 (o T07 en `[!]`).
  - Qué: lo mismo con las categorías de rasgos. Aquí la guía puede salir del propio Quick, Draw! (un dibujo humano simplificado) o de una forma que hagas tú. Muestra también la mano **dibujando un ojo de los nuestros** (piezas de `pruebas/frente_U01/cambio_rasgos/`) como avance del puente.
  - Hecho cuando: hoja, examen (revisor `"auto"`) y `RESULTADO.md`.

- [!] T09 · El puente: humanizar nuestros trazos de anime sin cambiarles la forma (PAUSADA POR CAMBIO DE RUMBO, Claude 14:05: la revisión 2 llegó y dice CORREGIR (Opus y Astra); veredicto y pendientes en `puente_anime/RESULTADO.md`, "Revisión 2") (antes: esperando revisión 2: `puente_anime/v2/examen/pedir_revision.json`. Corrección 1 hecha por Claude 13:52–14:00 con la revisión 1 (CORREGIR): orden por partes, rayado rápido, limpieza, mismo pintor, rival justo; mano 73,4 / 82,2 contra rival justo 40,6 / 43,1; ver `puente_anime/RESULTADO.md`, "Corrección 1") (Claude, 13:29–13:58; revisión 1 en `puente_anime/examen/REVISION_borrador_*.md`. Hechos: ojo, temblor de U01, rearmar pedazos, la cara entera con orden y pausas medidos, `antes_y_despues.png`, tira, GIF y examen: naturalidad 73,6–82,5 contra 35–39 de antes; ver `puente_anime/RESULTADO.md`. Falta: aplicar la revisión, la línea más gruesa en la hoja, la cabeza de `motor_trazos.py`)
  - Carpeta: `puente_anime/`. Necesita: T06 (o T06 en `[!]`). Mejor después de T08.
  - Usar la mano v8 c3 (`nivel_3_rasgos/mano_v8_c3.pt`). Ojo: la "grabación" con piso de 5 px de T08 intento 4 es solo para compararse con Quick, Draw!; para dibujar y animar no hace falta (no cambia cómo se ve). Empezar por la mano dibujando un ojo de los nuestros (`pruebas/frente_U01/cambio_rasgos/`), que venía de T08.
  - Qué: toma los trazos del calco U01 v4.1 (`pruebas/calco_trazos/U01_v4_1/trazos_v4.json`) y una cabeza de `motor_trazos.py` como guías y pásalos por la mano. Ajusta **cuánto** se humaniza (de 0 a 1) para que el trazo gane vida sin perder la forma (en anime limpio el temblor es menor que en un garabato: mídelo contra el line art de U01). Dibuja con grosor variable (entra y sale fino) y haz un video o tira de la cara dibujándose trazo por trazo, con tiempos humanos (pausas entre trazos, orden de dibujo humano: primero el contorno, luego los ojos, etc., según T01). Compara antes y después.
  - Hecho cuando: hay `antes_y_despues.png` (mismo dibujo: velocidad pareja contra mano humana), la tira o el video, el examen a ciegas con revisión externa (`"auto"`) y `RESULTADO.md`.
  - **Cambio de rumbo (el usuario, 2026-11-28 14:05): no hagas más correcciones de T09.** Si la revisión 2 ya llegó, anota su veredicto en `puente_anime/RESULTADO.md` y marca T09 `[x]` si pasa o `[!]` si pide corregir ("pausada por cambio de rumbo"). Si no ha llegado, márcala `[!]` de todos modos y sigue con T12. El usuario explicó que humanizar un calco no sirve para girar la cara (ver `PROMPT.md`, "Cambio de rumbo"). Lo aprendido aquí (escala 0,46 × lado, curva suave, revisión de 4 px, orden por partes) se reusa en las tareas nuevas.

## Cambio de rumbo (el usuario, 2026-11-28 14:05): seguir con los básicos y pasar a dibujar en 3D sobre el papel

- [!] T12 · Ronda contra los descarrilados (los básicos que vio el usuario) (4 intentos FALLIDOS por poco; Claude 15:58. El mejor es el 4 con la mano v12 (`herramientas/trazo_mano_v12.py`): 0/500 figuras y 1–2/500 rasgos descarrilados en el examen (v8: 33–45 y 113–127), rasgos 94,20 contra 94,07 APROBADA, figuras 91,17 contra 91,50 FALLIDA (media de 3 semillas; la v8 sola varía 1 punto entre semillas). En lo que sigue: v12 con el parche de 4 px de red de seguridad. El usuario decide. Ver `nivel_2_figuras/descarrilados/RESULTADO.md`, «Intento 4»)
  - [x] Intento 1 ejecutado, FALLIDO. Mano v9 con los pesos v8 c3: 45 → 0 de 500 figuras y 123 → 0 de 500 rasgos descarrilados. Naturalidad 92,0 → 91,7 en figuras y 94,2 → 94,3 en rasgos. Ver `nivel_2_figuras/descarrilados/RESULTADO.md`.
  - [x] Intento 2 ejecutado, FALLIDO en naturalidad de figuras. Mano v10: 0/500 descarrilados en cada grupo, figuras 91,7 (v8: 92,0), rasgos 94,5 (v8: 94,2). Solo se alargaron 22 pasos en todas las figuras del examen. Ver `nivel_2_figuras/descarrilados/RESULTADO.md`.
  - [x] Intento 3 ejecutado, FALLIDO en desarrollo. Tres mezclas de ritmo humano dieron 0/500 descarrilados en ambos grupos, pero las figuras bajaron de 92,3 con la v8 a 88,1, 85,1 y 85,9. Examen NO EJECUTADO. Ver `nivel_2_figuras/descarrilados/desarrollo_intento3.json`.
  - [x] Intento 4 ejecutado, FALLIDO por 0,33 puntos en figuras. Mano v12 = v8 tal cual + correcciones solo cuando hace falta (recortó 0,6 % de los pasos). Con 3 semillas pareadas, el examen dio descarrilados 0 y 1–2 de 500 (APROBADA), rasgos 94,20 contra 94,07 (APROBADA) y figuras 91,17 contra 91,50 (FALLIDA). Diagnóstico: negar el levantar NO es la causa de la caída en `cv_vel` (v12b). Claude 16/24 a ciegas. (Claude, 15:44–15:58)
  - Carpeta: `nivel_2_figuras/descarrilados/`. Necesita: nada.
  - Por qué: el usuario marcó en `nivel_2_figuras/hoja_mano.png` (mano v4) tres triángulos, un hexágono que no cierra y una estrella que "se fue para todos lados". Con la v5 bajó, pero en el examen 1 de T07 aún se descarrilaron 30 de 500 dibujos (15 estrellas), y en el nivel 3 una luna y dos hojas. En el puente se tapó repitiendo el trazo si se sale más de 4 px: eso es un parche, la mano misma no debe descarrilarse.
  - Qué: mide la tasa con la mano vigente (v8 c3) en 500 figuras del nivel 2 y 500 rasgos del nivel 3, sin el parche (descarrilado = la misma medida de `nivel_2_figuras/comparar_v5.py`, o se queda corto de la guía). Busca la causa (¿esquinas agudas?, ¿figuras chicas?, ¿trazos largos?, ¿la temperatura de muestreo?) y corrígela **en la mano** (más datos de esas formas, más peso a seguir la guía, un freno a la deriva acumulada…). Compara antes y después con los mismos planes y semilla; la naturalidad no debe bajar.
  - Hecho cuando: descarrilados ≤ 1 % en figuras y en rasgos sin el parche [DECISIÓN DE DISEÑO; las personas: 0 de 500], naturalidad igual o mejor, una hoja de 50 figuras como la que vio el usuario (`hoja_sin_descarrilar.png`) y `RESULTADO.md`. Tras 4 intentos fallidos, `[!]`, y en lo que sigue se usa el parche de 4 px.

- [x] T13 · Investigación: cómo aprende una persona a dibujar en 3D sobre el papel (hecha: Claude, 16:00–16:27. Medido en 214 bocetos y 44 145 trazos de OpenSketch: la construcción va primero (mediana del momento 0,23), es 2,8× más rápida y tiene ~35 % menos presión que el contorno; se pasa de la esquina en el 67 % de los cruces (+5,5 % del largo); las elipses se dan en 1,5 vueltas. Fuentes verificadas: Drawabox lección 1, Robertson y Bertling ISBN 978-1-933492-73-5, Loomis ISBN 978-0-85768-097-6. Faltan las páginas exactas y el autor de Drawabox [SIN VERIFICAR])
  - Carpeta: `investigacion/14_trazo_natural/perspectiva/` (subcarpeta nueva). Necesita: nada.
  - Qué: (1) Lee lo que ya tiene la biblioteca (solo leer): `conocimiento/02_storyboard/primitivas.md` y `perspectiva_basica.md`; `conocimiento/04_cabeza_expresion/atari_cabeza.md`, `loomis_anime_frente.md` y `giro_con_maniqui_3d.md`. (2) Busca cómo se enseña el dibujo de construcción, con fuentes verificables: el orden de los ejercicios (por ejemplo, el curso gratuito Drawabox: líneas, elipses, cajas, formas), Scott Robertson y Thomas Bertling, *How to Draw*, y Andrew Loomis. Verifica cada ISBN y URL; lo que no se pueda verificar va [SIN VERIFICAR]. (3) **Mide en OpenSketch** (ver `PROMPT.md`, "Datos") cómo dibujan los diseñadores en perspectiva: qué trazan primero (ejes, construcción, elipses, contorno), cuánto se pasan de las esquinas, cuántas vueltas le dan a una elipse, si repasan, y velocidad y presión de la construcción contra el contorno final.
  - Hecho cuando: existen `perspectiva/curriculo_3d.md` (los ejercicios en orden, cada uno con fuente o [DECISIÓN DE DISEÑO]) y `perspectiva/habitos_opensketch.md` (las medidas, [MEDIDO]).

- [x] T14 · El "cerebro de la forma": figuras en 3D, cámara y plan de trazos (hecha: Claude, 16:05–16:15. `herramientas/trazo_espacio3d.py` (figuras, cámara, contorno/ocultas/construcción como CÁLCULO, planeador con hábitos de OpenSketch, mano v12 en CPU). Prueba de puntos de fuga APROBADA: 436 casos, peor error 5,6 × 10⁻¹² px. Hoja de 5 figuras × 3 ángulos con desvío medio de la mano de 0,3 px. Flojo: pausas largas (44 s una caja), "serrucho" de 1 px en la construcción, siluetas muy redondas. Ver `nivel_4_3d/NOTAS.md`)
  - Carpeta: `nivel_4_3d/`. Necesita: T13.
  - Qué: `herramientas/trazo_espacio3d.py` describe figuras simples en 3D (caja, pelota, cilindro, cono, pirámide) con posición, tamaño y giro (yaw, pitch, roll), y una cámara con perspectiva (distancia y altura del horizonte). Calcula dónde cae cada línea en el papel: contorno (silueta y aristas visibles), líneas ocultas y líneas de construcción (ejes; ecuador y meridiano de la pelota; elipses de las tapas; centros de las caras de la caja). Todo eso es **cálculo**, no fuente: márcalo así. Encima va un **planeador** que lo vuelve trazos con el orden y las mañas de una persona (de T13: primero construcción suave y luego contorno firme, líneas que se pasan un poco de la esquina, elipses de más de una vuelta) y se los da a la mano. Prueba: una caja girando de 0 a 360° y a distintos tamaños; las paralelas deben ir al punto de fuga correcto.
  - Hecho cuando: el script existe, `nivel_4_3d/hoja_figuras_3d.png` muestra las 5 figuras en 3 ángulos (guía en gris y la mano encima) y `nivel_4_3d/NOTAS.md` explica cómo se usa.

- [!] T15 · Nivel 4a: la elipse (un círculo visto de lado) y la caja (4 intentos FALLIDOS en el juez y en la hoja a ciegas; Claude 18:55. En los 4, forma, perspectiva y naturalidad (86–87, igual que un diseñador) APROBADAS. El juez: 81,4 / 85,3 / 85,6 / 87,0 %; hoja a ciegas ganada por el contenido. Intento 4: mano v15 desde cero solo con diseñadores. Sigue con 16–18 puntos por trazo (diseñador 42): NO venía de Quick, Draw!. Ver `nivel_4_3d/elipse_caja/examen_intento4/RESULTADO.md`. El usuario decide; en lo que sigue se usa la mano v15 c3 o la v14 c3) (antes: en curso: Claude, 16:14. Hecho: `criterio.md` y el desarrollo con la mano v13 de diseñador (`herramientas/trazo_mano_v13.py`, `mano_v13_c2.pt`): naturalidad contra diseñadores 87,1 (humano del control 85,9; v12 65,2), forma ≤ 0,49 %. Examen intento 1 FALLIDO (juez en CPU 81,4 % y hoja a ciegas 24/24; lo demás APROBADO). Ver `nivel_4_3d/elipse_caja/RESULTADO.md` y `NOTAS.md`. Intento 2 FALLIDO: juez 85,3 % y hoja a ciegas 23/23; lo demás APROBADO; ver `examen_intento2/RESULTADO.md`) (intento 3 FALLIDO: juez 85,6 %, hoja a ciegas 24/24, lo demás APROBADO; ver `examen_intento3/RESULTADO.md`. Sigue el intento 4)
  - [x] Intento 1 (`nivel_4_3d/elipse_caja/examen.py`, semilla 1515, mano v13 c2): forma 0,31 % (peor 0,49 %), aristas 0,32°, fugas 100 % ≤ 5°, elipses 100 % ± 5° y naturalidad 87,5 (persona 85,9) APROBADAS; juez en CPU (`juez_cpu.py`, 5 min) FALLIDO: 81,4 % (meta ≤ 60 %); hoja a ciegas FALLIDA (Claude 24/24: la construcción va demasiado ordenada; las vueltas de la elipse 5–8 veces más apretadas que las de un diseñador, `elipses_sueltas.json`). FALLIDO. (Claude, 16:45–17:10)
  - [x] Intento 2 (`nivel_4_3d/elipse_caja/examen_intento2/`): planeador v2 (vueltas sueltas 9,5 % / 5,0 %, como los diseñadores; cruces "a ojo"; 15 % de repasos) y hoja a ciegas con el mismo recorte. Forma 0,83 % (peor 2,55 %), aristas 0,29°, fugas 100 %, elipses 100 % y naturalidad 86,8 APROBADAS. Juez en CPU a 4 épocas: 85,3 % y, con la mano "grabada como tableta", 90,6 % (FALLIDA; el 55 % de una prueba anterior era un juez a medio entrenar). Hoja a ciegas: Claude 23/23 (FALLIDA). Grabar rellena en línea recta (69 % de pasos sin giro contra 25 % del diseñador): el temblor fino lo tiene que dar la mano. FALLIDO. Ver `examen_intento2/RESULTADO.md`. (Claude, 16:58–18:20)
  - [x] Intento 3 (`nivel_4_3d/elipse_caja/examen_intento3/`): mano v14 c3 (`herramientas/trazo_mano_v14.py`: v13 c2 + trazos de diseñador SIN borrar los puntos de hora repetida, 4 corridas de 5 min) y repasos MEDIDOS (45,8 % de contornos repasan → `prob_repaso` 0,85; `medir_repasos.py`). Forma 0,70 %, aristas 0,64°, fugas 100 %, elipses 100 % y naturalidad 86,0 APROBADAS. Juez **85,6 %** (intento 2: 85,3 %) y hoja a ciegas 24/24: FALLIDO. La mano sigue con ~19 puntos por trazo contra 42 del diseñador (heredado de Quick, Draw!). (Claude, 17:36–18:20)
  - [x] Intento 4 (último), FALLIDO: juez 87,0 %, hoja a ciegas 24/24; forma 0,58 %, aristas 0,80°, fugas y elipses 100 %, naturalidad 86,4 APROBADAS. Meta de desarrollo (≥ 30 puntos) FALLIDA en las 4 corridas (16–18); el examen se corrió igual por ser el último intento. Ver `examen_intento4/RESULTADO.md`. Lo que se planeó: mano v15 DESDE CERO (misma red) solo con trazos de diseñador al ritmo de tableta (`datos_mano_v14.npz`), GPU por el vigilante (tope de 120 W puesto), varias corridas de 5 min; en desarrollo (`diagnostico_v14.py`) debe dar ≥ 30 puntos por trazo y naturalidad ≥ 80; repasos largos (≥ 60 % del trazo); examen en `examen_intento4/` (semilla 1515), juez `--epocas 4`. Si falla: T15 `[!]`. (en curso: Claude, 18:19; `herramientas/trazo_mano_v15.py`, corridas c1–c3)
  - Carpeta: `nivel_4_3d/elipse_caja/`. Necesita: T14.
  - Qué: elipses de distintas aberturas y tamaños, y cajas en perspectiva de 1 y 2 puntos, giradas y de distintos tamaños, dibujadas por la mano. Si los trazos de la mano de Quick, Draw! no se parecen a los de los diseñadores (T13), entrena una **mano de diseñador** continuando la v8 con trazos de OpenSketch (GPU, con el vigilante y en modo suave).
  - Examen (fíjalo ANTES de ver resultados y no lo bajes después): (1) forma: distancia media a la proyección exacta ≤ 2 % del tamaño; (2) perspectiva: los puntos de fuga sacados de las aristas dibujadas caen cerca de los de la cámara, y la abertura de cada elipse da su ángulo ± 5°; (3) naturalidad ≥ 80 contra trazos de diseñadores de OpenSketch (las 12 medidas de `trazo_naturalidad.py`); (4) juez reentrenado (mano contra diseñadores) ≤ 60 %; (5) hoja a ciegas y revisión externa (`"astra"`). Las cifras de (1) y (2) son [DECISIÓN DE DISEÑO].
  - Hecho cuando: examen y `RESULTADO.md` (hasta 4 intentos, como en los otros niveles).

- [!] T16 · Nivel 4b: la pelota que voltea (esfera con ecuador y meridiano). Cerrada tras el intento 3 por indicación del director. Último examen completo FALLIDO (intento 2), juez 84,5 % y lectura a ciegas 20/24. Intento 3 no reunió una muestra humana suficiente para cambiar la silueta. Sigue T17. (Codex, 2026-12-01)
  - [x] Intento 1 (Claude). Meridiano 26/30, juez 84,1 %, hoja a ciegas 24/24. Ver `nivel_4_3d/pelota/RESULTADO.md`.
  - [x] Intento 2 (Codex, 19:17–19:41), FALLIDO. La medición en OpenSketch no justificó ligar más los ejes. La mano v15 c3 dibujó la cruz por arcos. Ecuador y meridiano 29/30, eje 30/30, forma 1,11 % y naturalidad 84,9. Juez 84,5 %, lectura a ciegas 20/24. GIF nuevo y comparación adicional. Ver `nivel_4_3d/pelota/examen_intento2/RESULTADO.md`.
  - [x] Intento 3 (Codex, 2026-12-01): diagnóstico en CPU completado. Referencia principal 0,193 diámetros por trazo frente a 0,132 de la mano. Cuatro bocetos con la tolerancia estricta y uno con bordes más circulares, frente al mínimo de ocho. Desarrollo y examen NO EJECUTADOS. Ver `nivel_4_3d/pelota/examen_intento3/RESULTADO.md`.
  - Carpeta: `nivel_4_3d/pelota/`. Necesita: T15 (o T15 en `[!]`).
  - Qué: la pelota con su cruz (ecuador y meridiano, como la cruz del atari) mirando a la izquierda, a la derecha, arriba, abajo y en diagonal, a distintos tamaños. Es la base de la cabeza de Loomis: si la cruz gira bien, después los ojos y la boca giran con ella. El mismo examen que T15; en la forma, la elipse del ecuador debe dar el pitch y la del meridiano el yaw.
  - Hecho cuando: examen, `RESULTADO.md` y un GIF de la pelota volteando, dibujada por la mano en cada cuadro.

- [!] T17 · Nivel 4c: cilindro, cono y pirámide (el círculo, el triángulo y el cuadrado en 3D). Examen FALLIDO en el juez (84,2 % frente a ≤ 60 %), con forma 0,39 %, perspectiva 60/60 fugas y 36/36 elipses dentro de 5° y naturalidad 86,2 APROBADAS. Hoja y tres GIF en `nivel_4_3d/solidos/RESULTADO.md`. Cerrada tras la ronda indicada por el director. Sigue T18. (Codex, 2026-12-01)
  - Carpeta: `nivel_4_3d/solidos/`. Necesita: T15 (o T15 en `[!]`).
  - Qué y examen: lo mismo que T15 con cilindro, cono y pirámide.
  - Hecho cuando: examen y `RESULTADO.md`.

- [x] T18 · Vistas inventadas: el mismo objeto en ángulos que nunca practicó (hecha: Codex, 2026-12-01 02:01; 48 vistas, error medio máximo por vista 0,70 % casita y 0,49 % torre, sin puntos firmes tapados en la comprobación por rayos. Dos GIF y dos MP4. Taza con asa pasa a T22. Ver `nivel_4_3d/vistas_nuevas/RESULTADO.md`)
  - NUEVO (Claude, 2026-11-28 21:15): ya existe el DIRECTOR (`herramientas/trazo_director.py`, instructivo `director/GUION.md`): junta varias piezas con un guion JSON, calcula qué tapa a qué y no repite líneas compartidas, y hace vueltas cuadro por cuadro (`director/prueba2/`). Para T18, ÚSALO en vez de armar las piezas a mano.
  - Carpeta: `nivel_4_3d/vistas_nuevas/`. Necesita: T16 y T17 (o en `[!]`).
  - Qué: esto es lo que pidió el usuario: que la vista nueva salga de la construcción y no de un dibujo que ya se tenía. Elige al azar ángulos y tamaños que **no** se usaron en ningún ejemplo ni examen (anota la semilla). Arma objetos de 2 o 3 figuras (una taza = cilindro + asa; una casita = caja + pirámide) y dibújalos en 8 vistas alrededor y 3 alturas (desde arriba, a la altura de los ojos y desde abajo). Comprueba la forma de cada vista contra el cálculo.
  - Hecho cuando: `hoja_vistas.png`, un GIF girando y `RESULTADO.md` con la forma medida en cada vista.

- [x] T20 · Investigación: lo que no se ve pero sigue ahí (permanencia del objeto y memoria espacial) (hecha: Codex, 2026-12-01 02:06; 12 fuentes, explicación y propuesta en `investigacion/14_trazo_natural/permanencia/`. Sigue T21)
  - Pedido del usuario (2026-12-01): "si un cuadrado tiene una carita feliz en una cara y giramos, ya no se ve, pero al volver a girar se supone que se va a ver"; y una cara volteada "a fuerzas tiene dos ojos, una nariz y una boca" aunque no se vean todos. Quiere saber cómo se llama esto y cómo se maneja.
  - Carpeta: `investigacion/14_trazo_natural/permanencia/`. Necesita: nada (es búsqueda larga; se puede hacer en cualquier vuelta).
  - Qué:
    1. **En las personas:** permanencia del objeto (Piaget; Baillargeon, Spelke y Wasserman, 1985, *Cognition*), rotación mental (Shepard y Metzler, 1971, *Science*) y memoria de trabajo visoespacial (Baddeley). Con DOI.
    2. **En dibujantes y animadores:** "dibujar a través" de la forma (las líneas ocultas de construcción: Drawabox, Robertson y Bertling, Loomis), las hojas de giro (*turnaround* / *model sheet*) que fijan qué hay en cada lado, y cómo se dibuja lo que se esconde a medias (por ejemplo, el ojo lejano de una cara girada y cuándo desaparece). Solo como investigación: **no se dibujan caras**. Con ISBN, URL o video con marca de tiempo.
    3. **En computación gráfica** (es CÁLCULO, no fuente): la escena 3D guarda todo aunque no se vea; la visibilidad se decide en cada cuadro (las caras de espaldas y quién tapa a quién: los rayos que ya usa `trazo_director.py`); las "calcomanías" (*decals*) pegadas a una cara. Y 2–4 artículos (arXiv) sobre modelos de IA de video que fallan en esto (cosas que desaparecen o cambian al girar) frente a los que guardan un modelo 3D.
    4. **Propuesta para nuestro director:** cómo guardar lo que hay en cada cara y cómo decidir en cada cuadro si se dibuja firme, tenue (construcción) o no se dibuja.
  - Hecho cuando: hay `fuentes.md` (cada fuente con su enlace, ISBN o DOI y qué dice), `como_lo_hacen.md` (personas, dibujantes y computadoras, en español sencillo) y `propuesta_director.md`. Lo que no esté verificado va [SIN VERIFICAR].

- [x] T21 · Prueba de lo que no se ve: el cubo con la carita feliz (hecha: Codex, 2026-12-01 02:23; 199 cuadros, 72 765 muestras sin desacuerdos, 5 cortes interiores y retorno máximo 2,4 × 10⁻¹⁴ %. Ver `nivel_4_3d/lo_que_no_se_ve/RESULTADO.md`)
  - Carpeta: `nivel_4_3d/lo_que_no_se_ve/`. Necesita: T20 (o T20 en `[!]`).
  - Qué: agregar al director **calcomanías** en una copia (`herramientas/trazo_director_v2.py`; no pises la original). Una calcomanía es un dibujo 2D (la carita: dos ojos y una boca, trazados por la mano) pegado a una cara de una figura. Se mueve con la cara, se deforma con la perspectiva, desaparece cuando la cara queda de espaldas o tapada y reaparece en el mismo lugar al seguir girando. Hacer una vuelta de 360° del cubo y otra subiendo la cámara, cuadro por cuadro, como `director/prueba2/`. Segunda prueba: dos cubos, y a medio giro uno tapa la carita del otro.
  - Examen (fíjalo en `criterio.md` antes de ver resultados):
    - En cada cuadro, la carita se ve si y solo si su cara mira a la cámara y no está tapada (con una comprobación independiente, como `director/revisar_tapado.py`).
    - Al volver al mismo ángulo, cae en el mismo lugar (error ≤ 1 % del tamaño del cubo).
    - Nunca se dibuja a través del cubo, salvo en el modo de construcción, donde va tenue.
  - Hecho cuando: hay video (mp4) y GIF de la vuelta, una tira de cuadros, `criterio.md` y `RESULTADO.md` con el examen.

- [x] T22 · Objetos de la vida real desde todos los ángulos (hecha: Codex, 2026-12-01 02:46; taza, balón y libro, 24 vistas y MP4/GIF de cada uno. Peor error medio de forma 0,4965 % y 4 908 487 muestras de visibilidad sin desacuerdos. Ver `nivel_4_3d/objetos_reales/RESULTADO.md`)
  - Pedido del usuario (2026-12-01), para el final de estas pruebas: objetos de verdad armados con el director y dibujados por la mano desde todos los ángulos, como la vuelta de `director/prueba2/` (vuelta entera, cámara subiendo y vuelta desde arriba, cuadro por cuadro).
  - Carpeta: `nivel_4_3d/objetos_reales/`. Necesita: T18 y T21 (o en `[!]`).
  - Qué, en este orden:
    1. **Taza de café:** cilindro con grosor (el borde son dos elipses), asa (un tubo curvo) y el interior, que solo se ve desde arriba.
    2. **Balón de fútbol:** esfera con 12 pentágonos y 20 hexágonos (icosaedro truncado, CÁLCULO) como calcomanías. Solo se ven los de la mitad que mira a la cámara, y al girar cada uno vuelve a su lugar.
    3. Uno más que escoja el bucle (por ejemplo, una lata, un libro o una silla), sin caras ni cosas humanas.
  - En cada cuadro, comprueba la forma contra el cálculo, qué tapa a qué y que lo escondido vuelve a su lugar (como en T21).
  - Hecho cuando: hay video y GIF de cada objeto, `hoja_vistas.png` (8 vistas × 3 alturas) y `RESULTADO.md`.

- [x] T23 · Contorno limpio: menos repasos y sin bordes dobles (hecha: Codex, 2026-12-01 03:12; 72 vistas: 312 → 208 repasos, 34 771 → 23 696 píxeles oscuros alejados de la guía, naturalidad 81,1 → 83,5. Tres vueltas en `nivel_4_3d/contorno_limpio/RESULTADO.md`)
  - Carpeta: `nivel_4_3d/contorno_limpio/`. Necesita: T22.
  - Por qué: en T17, T18, T21 y T22 se repite lo mismo: los repasos engrosan el contorno y en el libro quedan bordes dobles. Lo que más le importa al usuario es que el trazo se vea natural y no sucio.
  - Qué: medir cuántos repasos ponen los diseñadores de OpenSketch en el contorno y qué tan separados quedan (CPU) y ajustar el planeador del director a eso, en una copia o con una opción nueva, sin pisar lo que existe. Medir antes y después en la taza, el balón y el libro con la misma semilla: píxeles oscuros alejados de la guía, bordes dobles y naturalidad.
  - Hecho cuando: `RESULTADO.md` con antes y después medidos, una hoja lado a lado y los tres videos regenerados si mejoran.

- [x] T24 · Lo que no se ve en movimiento: la pelota que pasa detrás de la caja (hecha: Codex, 2026-12-01 03:31. Tres videos de 97 cuadros y 7 115 334 comparaciones sin desacuerdos. La pelota vuelve en el 54 con cámara fija y en el 43 y el 90 con cámara orbital. La vuelta de la mesa cierra con 0 px de error. Ver `nivel_4_3d/escena_permanencia/RESULTADO.md`)
  - Carpeta: `nivel_4_3d/escena_permanencia/`. Necesita: T21 y T22.
  - Por qué: es la prueba clásica de la permanencia del objeto (Baillargeon, 1985, en `investigacion/14_trazo_natural/permanencia/`): un objeto que se esconde detrás de otro sigue existiendo y sale por el otro lado.
  - Qué:
    1. Una escena con el director: una pelota rueda por el piso, pasa detrás de una caja y sale por el otro lado. Cámara fija primero y después girando alrededor de la escena. Cuadro por cuadro y dibujada por la mano.
    2. Una mesa sencilla (tabla y 4 patas) con el libro encima y la taza sobre el libro, en una vuelta completa: cada objeto tapa a los otros según el ángulo.
  - Examen (fíjalo en `criterio.md` antes): en cada cuadro, lo que se ve coincide con la comprobación independiente; la pelota sale por donde debe, en el cuadro que toca y sin saltos; nada se dibuja a través de otro objeto.
  - Hecho cuando: los videos, una tira por escena y `RESULTADO.md`.

- [x] T25 · Más objetos reales desde todos los ángulos (hecha: Codex, 2026-12-01 03:49. Silla, botella y carrito con 24 vistas y MP4/GIF por objeto. Peor error medio 0,308 %, 8 192 886 comparaciones de visibilidad sin desacuerdos, y cuatro patas y cuatro ruedas se ocultan y reaparecen. Ver `nivel_4_3d/objetos_reales/t25/RESULTADO.md`)
  - Carpeta: `nivel_4_3d/objetos_reales/` (una subcarpeta por objeto). Necesita: T23.
  - Qué: lo mismo que T22, con objetos de varias piezas: una **silla** (cajas delgadas: asiento, respaldo y 4 patas), una **botella** (cilindros y un cono para el cuello, con tapa) y un **carrito de juguete** (caja + 4 ruedas cilíndricas). Cada uno con 24 vistas (8 × 3 alturas) y su video, con el planeador de T23. Las patas de la silla y las ruedas del carrito deben esconderse y volver en su lugar.
  - Hecho cuando: video y GIF de cada objeto, `hoja_vistas.png` y `RESULTADO.md` con la forma y la visibilidad medidas.

- [x] T26 · Objetos de revolución: un perfil que gira (hecha: Codex, 2026-12-01 04:43. Florero, vaso y foco con 24 vistas y MP4/GIF cada uno. Error medio máximo 0,259 %, 2 449 561 comparaciones de visibilidad sin desacuerdos y perímetro a ≤ 4 px de tinta firme. Ver `nivel_4_3d/revolucion/RESULTADO.md`)
  - Carpeta: `nivel_4_3d/revolucion/`. Necesita: T25.
  - Por qué: muchos objetos reales no son cajas ni cilindros rectos (vasos, floreros, focos, tazones). Todos salen de girar un perfil alrededor de un eje, como en un torno. Con eso el director puede hacer muchos más objetos reales.
  - Qué: agregar al director (en `trazo_director_v2.py` o una copia nueva) una pieza "revolución" con el perfil como lista de puntos (radio, altura). El contorno se calcula por CÁLCULO: la silueta donde la superficie queda de canto a la cámara, más las elipses de la boca y la base. Probarla con un **florero**, un **vaso** (con su grosor y el interior, que se ve desde arriba) y un **foco**. 24 vistas y una vuelta en video de cada uno, con lo oculto tenue y el planeador de T23 y T11.
  - Examen (fíjalo en `criterio.md` antes): forma contra el cálculo (≤ 2 %), visibilidad sin desacuerdos con una comprobación independiente y la silueta continua (sin picos ni cortes) en todos los cuadros.
  - Hecho cuando: los videos, `hoja_vistas.png` y `RESULTADO.md`.

- [x] T27 · Animación: la pelota que rebota (hecha: Codex, 2026-12-01 09:52; cuatro MP4, hoja de espaciado y examen de movimiento. Cambio máximo de área 3,70 %, 295 200 muestras de visibilidad sin desacuerdos. Juez 81,8–83,3 % como diagnóstico. Ver `nivel_5_movimiento/pelota_rebota/RESULTADO.md`.)
  - Carpeta: `nivel_5_movimiento/pelota_rebota/` (nueva). La investigación va en `investigacion/14_trazo_natural/movimiento/`. Necesita: T24.
  - Por qué: hasta ahora los objetos solo giran porque se mueve la cámara. En un estudio de animación, el paso siguiente es que el objeto se mueva solo. La pelota que rebota es el primer ejercicio de los libros de animación.
  - Qué:
    1. **Investigación con fuentes**:
       - Tiempo y espaciado (*timing* y *spacing*), aplastar y estirar (*squash and stretch*), arcos, y entrada y salida lentas.
       - Fuentes: Williams, *The Animator's Survival Kit*, y Thomas y Johnston, *The Illusion of Life*. Comprueba el ISBN de cada uno y cita la página o el capítulo.
       - Cómo cuenta los cuadros el anime (24 por segundo, "en dos" y "en tres"), con una fuente verificable.
       - La física (la parábola y la altura que se pierde en cada rebote) se marca como CÁLCULO. Lo que no se pueda verificar va [SIN VERIFICAR].
       - Entrega `fuentes.md` y `como_se_anima.md`, en español sencillo.
    2. **Con el director v4**:
       - Una pelota con una marca, para que se vea que gira, cruza el piso con 3 rebotes cada vez más bajos, a 24 cuadros por segundo y dibujada en dos.
       - Versión A: sin aplastar. Versión B: aplastando y estirando sin cambiar el volumen.
       - Primero con la cámara fija y después con la cámara girando alrededor.
    3. **Hoja de espaciado**: las posiciones de la pelota encimadas cuadro por cuadro, como en los libros.
  - Examen (fíjalo en `criterio.md` antes de ver resultados):
    - La trayectoria coincide con el cálculo, con un error de 2 % del tamaño de la pelota o menos.
    - El volumen se conserva al aplastar: el área cambia 5 % o menos.
    - Toca el piso en el cuadro que le corresponde, sin atravesarlo.
    - La visibilidad no tiene desacuerdos.
    - El juez se mide y se reporta, pero no decide si pasa o no hasta que el usuario diga cuánto pesa.
  - Hecho cuando: videos A y B, la hoja de espaciado, `criterio.md`, `RESULTADO.md` y la investigación.

- [x] T28 · Animación con lo que no se ve: el cubo con la carita que rueda (hecha: Codex, 2026-12-01 10:08; dos MP4 y tiras, 23 497 muestras de visibilidad sin desacuerdos, apoyo dentro de la tolerancia y regreso con 0 px de error. Juez 88,9–89,0 % como diagnóstico. Ver `nivel_5_movimiento/cubo_rueda/RESULTADO.md`.)
  - Carpeta: `nivel_5_movimiento/cubo_rueda/`. Necesita: T27 y T21.
  - Por qué: en T21 la carita se escondía porque giraba la cámara. Ahora se esconde porque el cubo mismo se mueve: rueda volteándose sobre una arista, con tiempo y espaciado de T27. Al voltearse, la carita pasa abajo, queda escondida y vuelve a salir.
  - Qué:
    - El cubo da 4 vueltas sobre el piso. En cada vuelta, el giro sobre la arista arranca lento, acelera y asienta.
    - Primero con la cámara fija y después con la cámara girando.
    - Una tira de cuadros que marque en cuáles se ve la carita.
  - Examen (en `criterio.md`):
    - La carita se ve solo cuando su cara mira a la cámara y no está tapada, según una comprobación independiente.
    - La arista de apoyo no se despega del piso ni lo atraviesa.
    - Después de 4 vueltas, la carita vuelve exactamente a su lugar.
  - Hecho cuando: los videos, la tira y `RESULTADO.md`.

- [x] T29 · Animación: el peso se nota en el tiempo (tres pelotas distintas) (hecha: Codex, 2026-12-01 10:41. MP4 en dos, hoja de espaciado y 418 140 muestras de visibilidad sin desacuerdos. Gemma 4 acertó 1 de 5 órdenes a ciegas. Ver `nivel_5_movimiento/pesos/RESULTADO.md`.)
  - Carpeta: `nivel_5_movimiento/pesos/`. Necesita: T27.
  - Por qué: en los libros de animación, el ejercicio que sigue a la pelota que rebota es hacer pelotas de distinto peso. Con el mismo dibujo, solo el tiempo y el espaciado dicen si es pesada o ligera.
  - Qué:
    - Tres pelotas del mismo tamaño en el mismo piso: una pesada (bola de boliche: casi no rebota ni se aplasta), una media (la de T27) y una ligera (pelota de playa: rebota alto, cae lento y flota un poco arriba).
    - Busca en las fuentes de T27 (Williams y Thomas y Johnston) qué dicen del peso y cítalo con página. La física (rebote, frenado por el aire) es CÁLCULO.
    - Un video de las tres lado a lado con la cámara fija, dibujado en dos, más su hoja de espaciado.
  - Examen (en `criterio.md` antes): cada trayectoria coincide con su cálculo, el volumen se conserva, nada atraviesa el piso y la visibilidad no tiene desacuerdos. Prueba a ciegas: con solo las hojas de espaciado y sin etiquetas, ¿se puede ordenar de pesada a ligera? Que lo haga gemma4 en la visión local, y anota cuántas veces acierta en 5 intentos.
  - Hecho cuando: video, hoja, `criterio.md` y `RESULTADO.md`.

- [x] T30 · Animación con escena: la taza que se cae de la mesa (hecha: Codex, 2026-12-01. Dos MP4 en dos y dos tiras. Primer golpe a 1,823 s, cero cruces en 4 018 instantes y cero desacuerdos en 6 345 898 comparaciones de visibilidad. Ver `nivel_5_movimiento/taza_cae/RESULTADO.md`.)
  - Carpeta: `nivel_5_movimiento/taza_cae/`. Necesita: T29 y T24 (la mesa con el libro y la taza).
  - Por qué: junta todo lo anterior. Un objeto real (la taza) se mueve solo, cae con gravedad, rebota y rueda, mientras la mesa y el libro lo tapan y lo destapan según el ángulo.
  - Qué:
    - La taza se resbala del borde de la mesa, gira en el aire, rebota una vez en el piso y rueda hasta quedarse de lado.
    - Con la cámara fija, en dos, y luego con la cámara girando.
    - Que el asa se esconda y aparezca bien mientras la taza gira.
  - Examen (en `criterio.md` antes): forma contra el cálculo, la taza no atraviesa la mesa ni el piso, visibilidad sin desacuerdos (sobre todo el asa y el interior) y tiempo de caída según la gravedad (CÁLCULO).
  - Hecho cuando: los videos, una tira y `RESULTADO.md`.

- [ ] T31 · Catálogo de objetos cotidianos (se puede repetir, por tandas) (pedido del usuario, 2026-12-01, ver `VISION_DEL_ESTUDIO.md`) (primera tanda terminada por Codex el 2026-12-01 a las 14:54, con 14 entradas y el cepillo añadido durante T32) (segunda tanda terminada por Codex el 2026-12-01 a las 20:02, con tres sillas y tres tazas nuevas. 21 entradas verificadas en `catalogo_objetos/INDICE.md`.) (tercera tanda terminada por Codex el 2026-12-01 20:36, con puerta abatible, rueda, tapa de alcantarilla y celular. 25 entradas verificadas. Siguiente tanda: tubo de pasta y lavabo; el cepillo ya está catalogado.) (cuarta tanda: pasta y lavabo hechos por Codex el 2026-12-01 20:47; verificador completo: 27 entradas y sus variantes, Codex 2026-12-02 01:02. **Desde el 2026-12-02 el catálogo crece por lugares** (baño, cocina, recámara, calle, parque): cada tanda deja objetos nuevos y su fondo en T37.) (quinta tanda hecha: Codex, 2026-12-02 15:47. Fregadero y estufa, 29 entradas acumuladas y escena de cocina en T37. Refrigerador añadido por Codex el 2026-12-02 15:58. Hoja, giro, examen y puertas verificadas. 30 entradas acumuladas. Siguiente lugar propuesto: recámara.) (sexta tanda hecha: Codex, 2026-12-02 21:18. Cama, buró, lámpara y ropero con variantes verificadas. 34 entradas acumuladas. Siguiente lugar propuesto: calle.) (séptima tanda hecha: Codex, 2026-12-03 01:38. Bote con 24 vistas, giro y variante verificada. Catálogo con 35 entradas. Siguiente lugar propuesto: parque.) (Octava tanda, parque: Codex 2026-12-03 07:13. Banca de 24 vistas y variante comprobada. 36 entradas. Ver T51.) (Tanda de lavandería terminada por Codex el 2026-12-04 07:54. Cesta, lavadora y fondo en línea v2. Dos variantes y 64 entradas en el índice. Siguiente lugar propuesto: entrada de casa, con zapatero y paragüero.)
  - Carpeta: `catalogo_objetos/` (nueva), con un `INDICE.md`. Necesita: director v5 o v6.
  - Por qué: el usuario quiere un repertorio de objetos cotidianos dibujados desde todos los ángulos, listos para usarse en una serie o como punto de partida.
  - **Primera tanda:**
    - Fija el formato y fíjalo en `catalogo_objetos/FORMATO.md`. Cada objeto lleva:
      - `guion.json` para el director, con **parámetros** (alto, radio, forma del asa…) para sacar variantes;
      - `ficha.md`, con sus partes, sus medidas típicas con fuente (catálogo de fabricante, norma o medición; si no, [SIN VERIFICAR]) y el orden de construcción;
      - `hoja_vistas.png` (8 vistas × 3 alturas);
      - `vuelta.mp4`.
    - Pasa al catálogo los que ya existen: taza, balón, libro, silla, botella, carrito, florero, vaso y foco.
    - Agrega 5 nuevos: plato, cuchara, tenedor, tarro y mesa.
  - **Tandas siguientes, en este orden:**
    1. Variantes: 3 sillas y 3 tazas de distinta forma.
    2. Puerta, rueda de carro con neumático, tapa de alcantarilla y celular.
    3. Cepillo de dientes, tubo de pasta y lavabo.
    - Los árboles y las plantas, después (T35).
  - Examen por objeto: forma contra el cálculo, visibilidad sin desacuerdos y naturalidad medida. El juez, como diagnóstico.
  - Hecho cuando (cada tanda): sus objetos completos en el catálogo y una línea en `INDICE.md` por objeto. Después de cada tanda, la tarea vuelve a `[ ]` con la tanda siguiente anotada.

- [x] T32 · Interacciones entre objetos: el cepillo cuyas cerdas se doblan (pedido del usuario, 2026-12-01) (hecha: Codex, 2026-12-01 15:52. 12 cerdas, 607 104 comprobaciones de segmentos sin penetración, 102 cuadros en dos y cepillo en el catálogo. Ver nivel_5_movimiento/interacciones/RESULTADO.md.)
  - Carpeta: `nivel_5_movimiento/interacciones/`. La investigación va en `investigacion/14_trazo_natural/interacciones/`. Necesita: T29 y el cepillo del catálogo (T31), o uno sencillo hecho aquí.
  - Qué:
    1. **Investigación:**
       - Cómo animan los libros el contacto y la deformación: acción secundaria, seguimiento y acción superpuesta (*follow-through* y *overlapping action*), y aplastar y estirar en objetos que se tocan. Fuentes con página: Williams, Thomas y Johnston y otras que encuentres.
       - Cómo se dobla una cerda (una varita flexible empotrada en un extremo). Esto es CÁLCULO.
    2. **Prueba:** un cepillo (mango y cerdas, cada cerda como un trazo corto) talla una superficie de ida y vuelta. Las cerdas se doblan al tocar y al arrastrar, se enderezan al soltar y nunca atraviesan la superficie. Cámara fija y en dos.
    - Anota, solo como investigación, qué haría falta para la pasta que se aplasta sobre el cepillo (el usuario dice que es para después).
  - Examen (en `criterio.md` antes): ninguna cerda atraviesa la superficie, la curvatura sigue al cálculo, las cerdas se enderezan al soltar y la naturalidad se mide.
  - Hecho cuando: `fuentes.md`, el video, una tira y `RESULTADO.md`.

- [x] T33 · Investigación: cómo se colorea en el anime, y primera prueba de color (pedido del usuario, 2026-12-01) (hecha: Codex, 2026-12-01 15:08; investigación, taza y cubo con luz fija, ver nivel_6_color/RESULTADO.md)
  - Carpeta: `investigacion/14_trazo_natural/color/` y, para la prueba, `nivel_6_color/`. Necesita: nada (la investigación se puede hacer en cualquier vuelta).
  - Qué:
    1. **Cómo lo hace la industria:**
       - El proceso del anime: diseño de color (色彩設計), indicación de color (色指定), pintura (仕上げ) y composición (撮影).
       - La sombra de anime de 1 o 2 tonos y el brillo; las líneas de color (色トレス).
       - Paletas según la hora del día y el ambiente; el guion de color (*color script*).
       - Fuentes verificables: libros con ISBN, entrevistas, materiales de estudios. Lo que no se verifique va [SIN VERIFICAR].
    2. **Teoría del color** que sirva para decidir: armonía, contraste, temperatura y luz y sombra. Por ejemplo, Albers (*Interaction of Color*) y Gurney (*Color and Light*); comprueba el ISBN de cada uno.
    3. **Propuesta para nosotros** (`propuesta_color.md`):
       - Cómo rellenar las regiones de nuestros dibujos. Ojo: la mano no siempre cierra el contorno, así que hay que ver cómo se tapan esos huecos. El director sabe qué pieza 3D es cada región.
       - Cómo sacar la forma de la sombra con la dirección de la luz (CÁLCULO).
       - Cómo mantener el mismo color en todos los cuadros de un giro.
    4. **Prueba**, si alcanza: colorear la taza y el cubo con carita en una vuelta, con color base, una sombra y un brillo, y la luz fija mientras gira la cámara.
  - Hecho cuando: `fuentes.md`, `como_se_colorea.md` (en español sencillo), `propuesta_color.md` y, si se hizo, el video de prueba con su `RESULTADO.md`.

- [x] T34 · Investigación: cine y producción para animación (pedido del usuario, 2026-12-01) (hecha: Codex, 2026-12-01 15:32. Investigación, propuesta de cámara y caída en tres planos. 82 cuadros, 41 pares y cero desacuerdos en 2 959 066 comparaciones de visibilidad. Ver nivel_7_cine/taza_tres_planos/RESULTADO.md.)
  - Carpeta: `investigacion/14_trazo_natural/cine/`. Necesita: nada (es búsqueda; se puede hacer en cualquier vuelta).
  - Qué:
    1. **Cómo se arma una escena en el anime:**
       - El guion gráfico (絵コンテ) y el *layout* (レイアウト).
       - Los planos: general, medio, primer plano y detalle.
       - Los ángulos: picado, contrapicado, cenital y holandés.
       - La regla de los 180°, la composición, el ritmo de los cortes y los movimientos de cámara típicos del anime (paneo sobre un fondo largo, cámara multiplano).
    2. **Cómo se le da importancia a algo:** puesta en escena (*staging*), tamaño en el cuadro, contraste, dirección de la mirada y tiempo en pantalla.
    - Fuentes verificables, por ejemplo: Katz (*Film Directing Shot by Shot*), Mascelli (*The Five C's of Cinematography*), Block (*The Visual Story*) y materiales de estudios japoneses (por ejemplo, el catálogo de *layouts* de Ghibli). Comprueba ISBN y páginas.
    3. **Propuesta para nuestro director** (`propuesta_camara.md`): cómo pasar de un guion de escena a una lista de planos, con cámara, lente, duración y qué es lo importante en cada uno.
    4. **Prueba**, si alcanza: la taza que se cae de la mesa (T30) contada en 3 planos (general, medio y detalle) con un mini guion gráfico.
  - Hecho cuando: `fuentes.md`, `como_se_arma_una_escena.md` (en español sencillo), `propuesta_camara.md` y, si se hizo, la prueba con su `RESULTADO.md`.

- [x] T35 · Plan de la escalera hasta los personajes (solo investigación y propuesta) (pedido del usuario, 2026-12-01) (hecha: Codex, 2026-12-01 19:21–19:31. Cuatro escalones y propuesta para aprobación en `investigacion/14_trazo_natural/escalera/`. Árbol piloto de 73 cuadros en `escalon_3_organico/arbol_piloto/RESULTADO.md`.)
  - Carpeta: `investigacion/14_trazo_natural/escalera/`. Necesita: nada.
  - Qué: para cada escalón de `VISION_DEL_ESTUDIO.md`, del 3 al 6 (objetos complejos como árboles y flores; animales que parezcan el animal; personas anime; anime más realista), investiga:
    - cómo lo enseñan los libros y los profesionales: construcción con formas básicas, por ejemplo libros de dibujo de animales para animación como Hultgren o Blair, y cómo se dibujan árboles y plantas;
    - qué herramientas nuestras sirven tal cual;
    - qué hace falta nuevo (formas orgánicas, cuerpos blandos, pelo o follaje como textura de trazos);
    - cómo se examinaría cada escalón.
    - Fuentes verificables, con ISBN o URL. **No se dibujan caras**: es solo investigación.
  - Hecho cuando: `escalera.md`, con una tabla por escalón y fuentes, y una propuesta para actualizar `curriculo_propuesto.md`, marcada como "para aprobar por el usuario".

- [x] T36 · Del boceto a la línea limpia, con detalle: el lavabo (pedido del usuario, 2026-12-02, ver `VISION_DEL_ESTUDIO.md`) (hecha: Codex, 2026-12-02 01:11. Seis parejas, dos giros a 1080p, 417 → 6 cortes en las parejas, barra de 2,4 mm legible en 51/110 cuadros y cero desacuerdos de visibilidad. Ver nivel_8_linea_limpia/lavabo/RESULTADO.md.) (pulido: Codex, 2026-12-02 01:38. De 6 a 0 cortes en seis vistas y de 77 a 0 en el giro. Juez diagnóstico en nivel_8_linea_limpia/lavabo/pulido/RESULTADO.md.)
  - Carpetas: investigación en `investigacion/14_trazo_natural/linea_limpia/`; prueba en `nivel_8_linea_limpia/lavabo/`. Necesita: el lavabo del catálogo.
  - Qué: el usuario ve nuestros dibujos al nivel de un storyboard y quiere el siguiente paso: líneas y contornos bien hechos, bordes definidos, curvas limpias y **detalle en lo pequeño**, como los dibujantes que trabajan en programas de computadora, sin ser realista.
    1. **Investigación corta**, con fuentes verificables y páginas: cómo se pasa en limpio en el anime (genga → douga, *clean-up*), el grosor de línea (contorno exterior más grueso y detalles interiores más finos, puntas afinadas), cómo se decide cuánto detalle lleva algo y cuánto aguanta la animación.
    2. **Un segundo modo de la mano, "línea limpia"**, que conviva con el modo boceto actual: contornos cerrados sin cortes de tinta, curvas suaves, jerarquía de grosores y puntas afinadas. Debe salir del mismo modelo 3D, y el modo boceto no se toca.
    3. **Niveles de detalle en el lavabo:** el canto del borde, la boquita del grifo, la rejilla o los orificios del desagüe y las uniones. Mide cuál es el detalle más pequeño que sigue viéndose limpio a 1080p y en el giro.
  - Hecho cuando: hay una hoja con el lavabo **en boceto y en línea limpia, lado a lado**, en varias vistas; un video del giro en línea limpia; las medidas (cortes de tinta, suavidad de curva, el detalle más pequeño legible y la visibilidad sin desacuerdos), y `RESULTADO.md` con lo que funcionó y lo que no.

- [x] T37 · Fondos: que los objetos dejen de flotar (pedido del usuario, 2026-12-02) (baño hecho: Codex, 2026-12-02 01:13. 32 dibujos, 64 cuadros, 0 mm de error de apoyo y cero desacuerdos en 3 873 524 comprobaciones. Ver nivel_9_fondos/bano/RESULTADO.md. La cocina continúa con la siguiente tanda por lugares de T31 después de T38.) (versión 16:9: Codex, 2026-12-02 01:38. Línea limpia a color con sombras de contacto de los tres objetos. Ver nivel_9_fondos/bano/panoramico/RESULTADO.md.) (cocina: Codex, 2026-12-02 15:37. Línea limpia a 1920 × 1080 y 64 cuadros. Cero desacuerdos en 17 594 623 comparaciones y 0 mm de error de apoyo. Ver nivel_9_fondos/cocina/RESULTADO.md.) (T43, Codex 2026-12-02 21:18. Cocina y baño en línea v2 y recámara en 1080p, todos con video. Ver nivel_9_fondos/recamara/RESULTADO.md.)
  - Carpetas: investigación en `investigacion/14_trazo_natural/fondos/`; prueba en `nivel_9_fondos/bano/`. Necesita: T36, aunque sea a medias, y el catálogo.
  - Qué: el usuario quiere los objetos puestos, como mínimo, en un cuarto o sobre una mesa: algo al lado para compararlos, aunque el fondo lleve poco detalle.
    1. **Investigación corta**, con fuentes: cómo se hacen los fondos en el anime (*layout*, departamento de arte o fondos, perspectiva, horizonte), y qué hace que un objeto "se apoye" (sombra de contacto, plano del piso, escala).
    2. **Primera escena, el baño:** el lavabo sobre su mueble o pedestal, con pared y azulejos, piso y quizá un espejo, y encima el cepillo, la pasta y el vaso del catálogo. Usa la propuesta de cámara de T34 y, si alcanza, el color de T33. Prueba ahí la línea limpia de T36.
    3. **Después, la cocina:** mesa, sillas, tazas, platos y cucharas del catálogo.
  - Hecho cuando: hay una imagen y un video corto (la cámara gira o se mueve un poco) del baño con los objetos apoyados y a escala, con medidas de visibilidad y contacto (nada atraviesa nada y nada flota) y `RESULTADO.md`.

- [x] T38 · Una planta o un árbol con detalle (pedido del usuario, 2026-12-02; escalón 3) (hecha: Codex, 2026-12-02 01:32. Ficus en línea limpia con 10 hojas, 120 laterales ancladas, 0 cortes mayores de 2 px y nervaduras de 0,45 px legibles en 60 y 94 de 146 cuadros. Ver escalon_3_organico/planta_linea_limpia/RESULTADO.md.) (continuación hecha: Codex, 2026-12-02 16:16. Árbol con siete masas superpuestas y nueve uniones sin huecos, flor con las dos caras de los 14 pétalos y retorno de 0 px en ambos. Hojas, giros a 1080p y medidas en escalon_3_organico/arbol_linea_limpia/RESULTADO.md y escalon_3_organico/flor_radial/RESULTADO.md. Naturalidad de nivel pendiente.) (vuelta 37: diagnóstico espacial del borde del ficus contra hojas humanas. Examen de movimiento y comparación de árbol y flor bloqueados por falta de referencias equivalentes.)
  - Carpeta: `escalon_3_organico/`. Necesita: T36 y la investigación de T35 (`investigacion/14_trazo_natural/escalera/`).
  - Qué: llevar el árbol piloto o una planta a línea limpia con detalle: hojas con su nervadura central y sus nervaduras laterales, bordes de hoja, ramas que se unen bien y una copa que no sea una bola. Nada realista, pero con detalle.
  - Hecho cuando: hay hoja de vistas, giro en video, medidas (uniones sin cortes, hojas ancladas y detalle legible) y `RESULTADO.md`.

- [x] T39 · Primera escena animada con objetos del catálogo en la cocina (hecha: Codex, 2026-12-02 16:37. Apertura en tres planos, 84 cuadros a 1080p, taza apoyada con 0 mm de error y 1,35 mm de holgura mínima continua de la puerta. Ver nivel_10_escenas/cocina_refri/RESULTADO.md.)

- [x] T40 · Escena animada: la taza se desliza hasta el plato (hecha: Codex, 2026-12-02 16:51. 70 cuadros a 1080p, recorrido de 480,28 mm, apoyo continuo y 0 desacuerdos de visibilidad. Ver nivel_10_escenas/taza_plato/RESULTADO.md.)
  - Necesita: T30, T36, T37 y T39.
  - Hecho cuando: hay una escena de cocina en línea limpia y color a 1920 × 1080, con empuje, frenado y reposo sobre el plato. Se guarda el video verificado y las mediciones de contacto y apoyo durante todo el recorrido en `nivel_10_escenas/taza_plato/`.
  - Carpeta: `nivel_10_escenas/cocina_refri/`. Necesita: T31 (refrigerador y taza), T34 y T37.
  - Hecho cuando: guion gráfico, acción corta en dos o tres planos, MP4 1920 × 1080 en línea limpia a color, apoyos y holguras medidos y RESULTADO.md.

- [x] T41 · Bordes redondeados y volumen: que se vea dibujado por una persona en computadora (pedido del usuario, 2026-12-02 ~17:00, ver `VISION_DEL_ESTUDIO.md`) (hecha: Codex, 2026-12-02 20:40. Hoja de taza, grifo e interior, y escena en línea a 1080p. 84 cuadros, cero desacuerdos en 28 606 778 comparaciones. Ver nivel_8_linea_limpia/volumen/RESULTADO.md.)
  - Carpetas: investigación en `investigacion/14_trazo_natural/volumen_y_bordes/`; prueba en `nivel_8_linea_limpia/volumen/`. Necesita: T36, T39 y el catálogo.
  - Qué: al usuario le gusta la línea limpia, pero ahora la ve **demasiado perfecta, como de computadora** (la boca de la taza parece filosa). Quiere que parezca **dibujo hecho por una persona en computadora**, no trazo de libreta.
    1. **Investigación corta, con fuentes verificables y páginas:** cómo un dibujante digital de anime da volumen con la línea. Por ejemplo: el grosor que cambia según el lado de la luz o el peso, las puntas afinadas, la línea que se adelgaza o se abre donde hay brillo, los solapes y los cantos redondeados. También, por qué una línea perfectamente pareja y un canto de navaja se ven "de computadora".
    2. **Redondeos en la geometría:** ningún objeto real tiene canto de navaja. Pon un radio en cada pieza que lo requiera (la boca de la taza como un labio redondeado de algunos milímetros, los cantos de la mesa, las puertas, el refrigerador…), con la medida y su fuente, o [SIN VERIFICAR].
    3. **Línea limpia v2, "dibujante digital":** grosor que siga el volumen, puntas afinadas y cantos que se lean redondos. Sin temblor de libreta. El modo boceto y la línea limpia v1 no se tocan.
    4. **El grifo de la cocina se ve estirado** en todos los dibujos de la cocina. Compáralo con el plano de Delta y revisa la cámara: un gran angular estira lo que queda cerca de los bordes del cuadro. Corrige lo que resulte.
    5. **El interior del refrigerador** parece gaveta o almacén. Que se lea como refrigerador: repisas de vidrio con su canto, cajones de verduras abajo, anaqueles en la puerta con botellas o cartones sencillos y la luz. Comida detallada no: esa es una meta para más adelante.
    6. **Sin color por ahora:** el usuario todavía no quiere meterse a los colores. Las pruebas y escenas van **solo en línea**.
  - Hecho cuando: hay una hoja de **antes y después** (taza, grifo e interior del refrigerador), la escena del refrigerador vuelta a sacar en línea v2 sin color, las medidas (radios, grosores y visibilidad sin desacuerdos) y `RESULTADO.md`.

- [x] T43 · Fondos en línea v2 y tanda de recámara (T31 + T37, indicación del director de la vuelta 40) (hecha: Codex, 2026-12-02 21:18. Tres planos a 1080p, cuatro objetos y sus variantes verificadas, proporción del grifo medida en las 32 vistas. Ver nivel_9_fondos/recamara/RESULTADO.md.)
  - Primero, cocina y baño en sus carpetas `linea_v2/`, con comparaciones antes y después y la proporción proyectada del grifo de cocina en cada vista.
  - Después, recámara a 1920 × 1080, solo línea. Cama, buró con cajón y lámpara en el catálogo, con ropero si alcanza. Plano con ventana, apoyos medidos, video y `RESULTADO.md`.

- [x] T44 · La calle y el balón que baja la guarnición (T31 + T37, indicación del director de la vuelta 41) (hecha: Codex, 2026-12-03 01:38. Imagen y MP4 en línea v2 a 1080p, 104 cuadros, 2 049 instantes de contacto comprobados, cero desacuerdos de visibilidad y un bote nuevo verificado. Ver nivel_10_escenas/calle_balon/RESULTADO.md.)
  - Carpeta: 
ivel_10_escenas/calle_balon/. Necesita: T27, T37, T41 y las entradas puerta, alcantarilla y balón de T31.
  - Hecho cuando: la banqueta con canto redondeado, el arroyo con la tapa del catálogo y la fachada con la puerta del catálogo se ven en una imagen y un MP4 de 1920 × 1080 en línea v2. El balón rueda, baja, rebota y se detiene con apoyos, holguras y giro medidos en RESULTADO.md. Si alcanza, añadir un objeto completo al catálogo.

- [x] T45 · Materiales y peso: que cada cosa se vea de lo que está hecha (pedido del usuario, 2026-12-03 ~01:20, ver `VISION_DEL_ESTUDIO.md`, sección "Materiales y peso") (hecha: Codex, 2026-12-03 02:06. Cama comparada, cuatro materiales, dos telas, cojín y recámara 1080p. Cero cruces en las telas asentadas. Ver nivel_11_materiales/RESULTADO.md.)
  - Carpetas: investigación en `investigacion/14_trazo_natural/materiales_y_peso/`; pruebas en `nivel_11_materiales/`. Necesita: T41 (línea v2) y la recámara de T43.
  - Qué: hasta ahora todo se dibuja como sólido rígido. En la recámara, la cobija parece "un colchón chiquito" (bloque sobre bloque), las almohadas parecen bloques duros y el colchón no se siente suave. El usuario quiere aprender a dibujar **materiales** (madera, metal, tela y distintos tipos de tela) y **peso** (cómo cae, se escurre, se apachurra o se pega una cosa a otra).
    1. **Investigación con fuentes verificables y páginas:**
       - pliegues de tela: por ejemplo, los tipos de pliegue de Burne Hogarth en *Dynamic Wrinkles and Drapery* (Watson-Guptill), si se pueden verificar la edición y el ISBN;
       - peso y cuerpos blandos: aplastar y estirar, en Thomas y Johnston, *The Illusion of Life*;
       - cómo un dibujante de anime sugiere cada material con pocas líneas; busca también en japonés: 質感の描き分け, 布のしわ, 線画;
       - nada pirata.
    2. **Peso en el esqueleto 3D:**
       - la cobija como tela simulada sencilla en CPU (por ejemplo, masa-resorte con choque contra el colchón y las almohadas) que cae sobre el colchón y se escurre por los bordes;
       - almohadas blandas, apachurradas por su peso y contra la cabecera;
       - colchón con los costados un poco abombados;
       - lo que sea decisión de diseño o de ritmo, marcado como tal.
    3. **Cómo se dibuja:** la mano no dibuja toda la malla. Dibuja la silueta y **pocos pliegues importantes** (donde la tela cuelga, se jala o se apoya), como lo simplifica un dibujante. Línea v2, sin color.
    4. **Muestrario de materiales, solo en línea:**
       - un mismo objeto sencillo (una caja o un banco) en madera, metal, vidrio y tapizado de tela;
       - dos telas distintas (una gruesa y una delgada) cayendo sobre la misma mesa;
       - un objeto pesado que hunde un cojín.
    5. **Correcciones de la recámara que pidió el usuario:**
       - el buró: el cajón entreabierto se leyó como error. Ciérralo en el plano general y revisa que la cubierta y los costados cuadren;
       - la base de la cama, más ancha que el colchón: en la MALM real el colchón va metido entre los costados. Que se lea así, o igualar los anchos;
       - los detallitos de la silla.
  - Hecho cuando: hay una cama de **antes y después** (cobija, almohadas y colchón), el muestrario, la recámara vuelta a sacar sin color, las medidas (la tela no atraviesa nada; holgura mínima) y `RESULTADO.md`.

- [x] T46 · Materiales en los lugares: llevar lo de T45 a los objetos y escenas que ya existen (indicación del director, 2026-12-03 02:10; sigue el pedido del usuario de materiales y peso) (hecha: Codex, 2026-12-03 02:32; tres lugares comprobados y lectura a ciegas completa. El metal sigue ambiguo.)
  - Carpeta: `nivel_11_materiales/lugares/`. Necesita: T45.
  - Qué:
    1. **Prueba a ciegas del muestrario.** Que la visión local (gemma4) diga de qué material es cada caja **sin rótulos**, 3 intentos por caja (gemma4 varía). Anota los aciertos. Si el metal no se reconoce, mejóralo (reflejos, cantos más firmes) y repite. Si no se logra, dilo.
    2. **Telas en los lugares, con la tela simulada de T45:** una **toalla colgada** en el baño, un **mantel** sobre la mesa de la cocina que cae por las orillas (con la taza encima) y una **cortina** sencilla en la ventana de la recámara.
    3. **El material en los objetos del catálogo**, con mesura, sin llenar de textura: madera en el buró, el ropero y la mesa; metal en el grifo y la jaladera del refrigerador; vidrio en el vaso y la ventana. El usuario ya aprobó el grifo: que no pierda la forma.
    4. Todo **sin color**, en línea v2, con hoja de **antes y después** de cada lugar.
  - Hecho cuando: hay resultado de la prueba a ciegas, los tres lugares de nuevo con telas y materiales, medidas (la tela no atraviesa nada) y `RESULTADO.md`.

- [x] T47 · Peso en movimiento: que se sienta cuánto pesa cada cosa al moverse (indicación del director, 2026-12-03 02:35; sigue el pedido del usuario de materiales, peso y cómo interactúan las cosas) (hecha: Codex, 2026-12-03 02:52; tres MP4 y tiras, 2 314 instantes sin cruces y una lectura del metal como vidrio. Ver nivel_12_peso_en_movimiento/RESULTADO.md.)
  - Carpeta: `nivel_12_peso_en_movimiento/`. Necesita: T45 y T46.
  - Qué: hasta ahora la tela y el cojín se ven en su pose final. Ahora, **animado**, solo en línea v2 y sin color:
    1. **Una almohada cae sobre la cama:** se aplasta al tocar el colchón, el colchón cede un poco, rebota apenas y se asienta (aplastar y estirar sin cambiar de volumen a la vista, Thomas y Johnston).
    2. **Algo pesado contra algo ligero:** por ejemplo, un libro que cae sobre el cojín (se hunde y se queda) y una hoja de papel o una servilleta que cae despacio y planea. Que se note la diferencia de peso por el tiempo de caída, el hundimiento y el rebote.
    3. **La tela en movimiento:** la cobija que alguien jala un poco desde el pie de la cama (sin mostrar a la persona), o la cortina que se mueve con el aire, con pliegues que se forman y se deshacen.
    4. **El metal, un intento más** (lo que propuso Codex): una pestaña doblada y tornillos en la caja de metal, misma cámara, y repetir la lectura a ciegas. Si no mejora, se deja para que lo juzgue el usuario. No gastes más de eso en gemma4.
    - Lo que sea decisión de ritmo, marcado como tal. Mide que nada atraviese nada durante todo el movimiento.
  - Hecho cuando: hay tres videos cortos con su tira, las medidas y `RESULTADO.md`.

- [x] T48 · Más materiales del mundo (indicación del director, 2026-12-03 02:35) (hecha: Codex, 2026-12-03 02:57; seis comparaciones en gris neutro, cero desacuerdos en 244 363 muestras. Ver nivel_11_materiales/muestrario_2/RESULTADO.md.) (fuentes añadidas: Codex, 2026-12-03 03:10.)
  - Carpeta: `nivel_11_materiales/muestrario_2/`. Necesita: T45.
  - Qué: la misma idea del muestrario con materiales que ya aparecen en los lugares: **piedra o concreto** (banqueta), **plástico** (bote de basura, cepillo), **cerámica** (taza, lavabo), **papel** (hojas del libro), **hule** (balón, rueda) y **corteza** (árbol). Para cada uno, la convención de línea con su fuente verificable o como decisión de diseño, y aplicarla con mesura a su objeto del catálogo. Sin color.
  - Hecho cuando: muestrario 2 con antes y después de cada objeto y `RESULTADO.md`.

- [x] T49 · Distintos tipos de tela (pedido del usuario: "distintos tipos de tela"; indicación del director, 2026-12-03 02:35) (hecha: Codex, 2026-12-03 03:07. Cinco paños y felpa en el baño, cero cruces y 294 628 muestras de visibilidad sin desacuerdos. Ver nivel_11_materiales/telas_2/RESULTADO.md.)
  - Carpeta: `nivel_11_materiales/telas_2/`. Necesita: T45.
  - Qué: la misma tela simulada con parámetros distintos y con fuente (o [SIN VERIFICAR]): **mezclilla** (gruesa y tiesa), **algodón de sábana**, **seda o satén** (delgada, pliegues largos y brillos), **felpa de toalla** (gruesa y blanda) y **tejido de punto** (suéter que se estira). Las cinco caen sobre el respaldo de la misma silla; después, una de ellas en un lugar. Que la línea diga el grosor: orilla con doble línea en la gruesa y una sola en la delgada; pliegues anchos o finos. Sin color.
  - Hecho cuando: hoja con las cinco telas, medidas y `RESULTADO.md`.

- [x] T50 · Hoja de resumen de la noche para el usuario (indicación del director, 2026-12-03 03:15; el usuario revisa entre las 8 y las 9) (hecha: Codex, 2026-12-03 06:44. Cinco láminas en gris, 35 enlaces comprobados y originales reunidos en revision_2026-12-03/LEEME.md.)
  - Carpeta: `revision_2026-12-03/`.
  - Qué: una sola lámina (PNG grande, o varias numeradas si no cabe) con los **antes y después** de lo hecho desde T41: la taza, el grifo, el refrigerador, la cocina y el baño en línea v2, la recámara, la calle, la cama con materiales y peso, los dos muestrarios, las telas en los lugares, las cinco telas y una tira de cada video de T47. Cada cuadro con un rótulo corto en español sencillo. Sin color nuevo: solo junta lo que ya existe.
  - Hecho cuando: la lámina existe y `LEEME.md` dice qué es cada cuadro y dónde está el original.

- [x] T51 · El parque, con materiales y peso (T31 + T37; propuesta de Codex en la vuelta 41; indicación del director, 2026-12-03 03:15) (hecha: Codex, 2026-12-03 07:13. Banca verificada, parque a 1080p, 884 instantes sin cruces y lámina de algodón y satén. Ver nivel_10_escenas/parque_viento/RESULTADO.md.)
  - Carpetas: catálogo en `catalogo_objetos/`; escena en `nivel_10_escenas/parque_viento/`. Necesita: T45–T49.
  - Qué:
    1. **Objetos nuevos para el catálogo**, con medidas y su fuente o [SIN VERIFICAR]: **banca de parque** (tablas de madera y patas de metal) y, si alcanza, un **poste de luz**. El **camino** de concreto o adoquín y el **pasto** sencillo (pocos manojos, no hoja por hoja).
    2. **La escena:** el árbol del escalón 3, la banca, el camino y el bote de basura, en línea v2 y sin color.
    3. **Una acción corta con viento que combine objetos y pesos distintos:** unas hojas se desprenden del árbol y planean como la hoja de papel de T47, y el balón rueda por el camino y se detiene contra la banca. Que se note qué es ligero y qué es pesado. Lo que sea ritmo, marcado como tal; nada atraviesa nada.
    4. **Algodón contra satén:** que se distingan. El satén lleva pliegues largos y lisos con cortes de brillo, y el algodón, arrugas más cortas y suaves. Sácalo en la misma lámina de T49, con antes y después.
  - Hecho cuando: los objetos en el catálogo, la imagen y el video del parque con tira, la lámina de telas corregida, las medidas y `RESULTADO.md`.

- [x] T52 · Interacciones: cosas que se apoyan en la tela y la hunden (pedido del usuario, 2026-12-03 ~01:20: "cómo es que interactúan entre sí"; indicación del director, 2026-12-03 07:20) (hecha: Codex, 2026-12-03 07:37. Tres videos y tiras, 2 262 instantes sin cruces. Ver nivel_13_interacciones/RESULTADO.md.)
  - Carpeta: `nivel_13_interacciones/`. Necesita: T45–T49 y el catálogo.
  - Qué, solo en línea v2 y sin color:
    1. **Sobre la cama:** un libro o una caja cae sobre la cobija; el colchón cede, la cobija se hunde y le salen pliegues alrededor del objeto, que se quedan cuando se asienta. Después, el celular se apoya en la orilla del colchón y la hunde poquito. Que se note la diferencia de peso.
    2. **El cajón del buró con cosas adentro:** al abrirlo, lo que trae (un libro, una pluma, el celular) se recorre por la inercia y se detiene con fricción. Nada atraviesa nada.
    3. **El mantel de la cocina:** una silla se arrima a la mesa y empuja la orilla del mantel que cuelga; la tela se dobla contra el respaldo y regresa cuando la silla se aparta.
    4. **Investigación corta, con fuentes verificables** (de preferencia libros o profesionales reconocidos, con página o minuto): cómo dibuja un animador el contacto entre un objeto y una tela o un cojín (dónde nacen los pliegues de presión y de tensión) y cómo se lee el peso en ese contacto.
  - Hecho cuando: tres tiras con su video, las medidas de contacto (cero cruces, cuánto se hunde cada cosa), las fuentes y `RESULTADO.md`.

- [x] T53 · Agua y vapor, los primeros efectos (el agua y el humo también son materiales; indicación del director, 2026-12-03 07:20) (hecha: Codex, 2026-12-03 07:47. Dos videos y tiras de agua y vapor a 1080p, con fuentes y medidas. Ver nivel_14_efectos/RESULTADO.md.)
  - Carpeta: `nivel_14_efectos/`. Necesita: el grifo de T41 y la cocina en línea v2.
  - Qué, solo en línea v2 y sin color:
    1. **Investigación corta, con fuentes verificables:** cómo se dibujan el agua y el vapor en animación tradicional y en anime (el chorro, la salpicadura, la superficie que sube, las volutas de vapor). Por ejemplo, el libro *Elemental Magic* de Joseph Gilland, animador de efectos de Disney (comprueba el ISBN, no lo inventes), y lo que haya de animadores de efectos de anime con fuente verificable. Nada pirata.
    2. **El grifo llena un vaso:** sale el chorro, salpica un poco al tocar el fondo, el nivel sube y se cierra el grifo. El agua va dibujada como en anime (formas claras y pocas líneas), no simulada gota por gota.
    3. **Vapor de una taza caliente** sobre la mesa de la cocina: unas volutas que suben, se tuercen y se deshacen.
  - Hecho cuando: las dos tiras con su video, las fuentes y `RESULTADO.md`. Lo que sea estilo va marcado como [DECISIÓN DE DISEÑO].

- [x] T54 · El parque, segunda tanda: el columpio (T31 + T37; indicación del director, 2026-12-03 07:20) (hecha: Codex, 2026-12-03 08:14. Catálogo y video a 1080p; ver nivel_10_escenas/parque_columpio/RESULTADO.md.)
  - Carpetas: catálogo en `catalogo_objetos/`; escena en `nivel_10_escenas/parque_columpio/`. Necesita: T51.
  - Qué:
    1. **Al catálogo**, con medidas y su fuente o [SIN VERIFICAR]: un **columpio** (marco de tubo, cadenas y asiento) y el **poste de luz** que quedó pendiente en T51.
    2. **Acción con peso:** el viento mece el asiento vacío; las cadenas van tensas mientras se balancea y el vaivén se apaga poco a poco (un péndulo con frenado), con las hojas de T51 como contraste de peso.
  - Hecho cuando: los objetos en el catálogo, la imagen y el video con su tira, las medidas y `RESULTADO.md`.

- [x] T55 · Lluvia en la calle (efectos + materiales; indicación del director, 2026-12-03 07:55) (hecha: Codex, 2026-12-03 08:17. Video y tira a 1080p, fuentes y 193 instantes medidos. Ver nivel_14_efectos/lluvia_calle/RESULTADO.md.)
  - Carpeta: `nivel_14_efectos/lluvia_calle/`. Necesita: T53 y la calle de T44.
  - Qué, solo en línea v2 y sin color:
    1. **Fuentes cortas y verificables** (las mismas de T53 si sirven, con su página): cómo se dibuja la lluvia en anime (rayas en capas según la distancia, salpicaduras en el piso, anillos en los charcos, el agua que escurre de un borde).
    2. **La calle con lluvia:** empieza a llover; aparecen anillos en un charco sobre la banqueta, salpican las gotas en la tapa del bote y escurre agua por la orilla del techo o del toldo de la fachada. El balón de T44 se queda quieto, mojado (si se puede leer en línea, con un brillo cortado).
    3. Que se note qué material moja distinto: el concreto, el metal del bote y el agua del charco.
  - Hecho cuando: el video con su tira, las fuentes, las medidas y `RESULTADO.md`. Lo que sea estilo va marcado como [DECISIÓN DE DISEÑO].

- [x] T56 · Una vela: fuego y humo (efectos; indicación del director, 2026-12-03 07:55) (hecha: Codex, 2026-12-03 11:58. Vela catalogada, MP4 de 6,50 s y auditoría de 23 poses sin cruces. Ver nivel_14_efectos/vela/RESULTADO.md.)
  - Carpeta: `nivel_14_efectos/vela/`. Necesita: T53 y la recámara.
  - Qué, solo en línea v2 y sin color:
    1. **Al catálogo:** una **vela** en su platito, con medidas y su fuente o [SIN VERIFICAR].
    2. **Sobre el buró de la recámara:** la llama parpadea quieta; entra aire por la ventana (la cortina de T46 se mueve), la llama se inclina, se apaga y sube un hilo de humo que se tuerce y se deshace. La cera no cambia.
    3. Fuentes: el capítulo de fuego y humo de Gilland (vol. I, p. 161) y lo de Yoshida o Inoue que aplique, con página.
  - Hecho cuando: el objeto en el catálogo, el video con su tira, las fuentes y `RESULTADO.md`.

- [x] T57 · Primer corto sin personajes: "Tarde de lluvia" (un paso hacia las series; indicación del director, 2026-12-03 08:25) (hecha: Codex, 2026-12-03 12:10. Corto de 22,75 s con seis planos y tiras. Ver nivel_15_corto/tarde_de_lluvia/RESULTADO.md.)
  - Carpeta: `nivel_15_corto/tarde_de_lluvia/`. Necesita: T52–T56, la propuesta de cámara de T34 y los lugares en línea v2.
  - Qué, solo en línea v2 y sin color, de 20 a 30 s y en 1920 × 1080:
    1. **Guion gráfico de 5 o 6 planos** que cuenten una sola historia pequeña con lo que ya existe. Por ejemplo: empieza a llover en la calle y el agua escurre del alero → en la recámara el viento entra por la ventana, mueve la cortina y apaga la vela → en la cocina el grifo llena un vaso junto a una taza que humea. Cada plano dice qué cuenta y por qué va ahí.
    2. **Continuidad entre planos:** la misma lluvia y la misma luz de tarde, la dirección del viento coherente de un plano a otro y cortes en movimiento cuando convenga.
    3. **Investigación corta, con fuentes verificables:** cómo se arma y se corta una secuencia. Por ejemplo, *In the Blink of an Eye* de Walter Murch, o *映像の原則* de Yoshiyuki Tomino. Comprueba los ISBN; no los inventes. Lo que sea ritmo o estilo va como [DECISIÓN DE DISEÑO].
  - Hecho cuando: el guion gráfico en imagen, el video completo, una tira por plano, las fuentes y `RESULTADO.md`.

- [x] T58 · Pulir "Tarde de lluvia" (propuesta de Codex en la vuelta 49; indicación del director, 2026-12-03 12:15) (hecha: Codex, 2026-12-03 12:16)
  - Carpeta: `nivel_15_corto/tarde_de_lluvia/`. Necesita: T57.
  - Qué: los hilos de agua del alero se leen más gruesos o con una gota que se suelta; prueba un corte más breve en ese tramo y compara el ritmo al entrar a la recámara. Que la versión anterior quede guardada para comparar.
  - Fuentes: cambia el enlace del extracto de Murch (un PDF de un curso universitario) por la vista previa de la editorial o por la cita sola, con su página. **Solo vistas previas de la editorial o fuentes legales.**
  - Hecho cuando: el corto nuevo, la comparación de ritmo y `RESULTADO.md` actualizado.

- [x] T59 · Plantas con peso: el viento y la lluvia en lo orgánico (escalón 3; indicación del director, 2026-12-03 12:15) (hecha: Codex, 2026-12-03 12:33)
  - Carpeta: `escalon_3_organico/peso/`. Necesita: el árbol, la margarita y el ficus del escalón 3, y T55.
  - Qué, solo en línea v2 y sin color:
    1. **El árbol con viento:** el tronco casi no se mueve, las ramas gruesas poco y las finas mucho; el follaje se mece por masas, no hoja por hoja, con un retraso de las puntas (acción superpuesta).
    2. **La margarita con lluvia:** una gota le pega a un pétalo o a la flor, se dobla por el peso y regresa con un pequeño rebote; el tallo se arquea un poco.
    3. **Fuentes cortas y verificables, con página o minuto:** cómo se animan los árboles y las plantas con viento (por ejemplo, *Timing for Animation*, Gilland o Williams, si lo tratan).
  - Hecho cuando: los dos videos con su tira, las medidas (nada atraviesa nada, cuánto se dobla cada parte), las fuentes y `RESULTADO.md`.

- [x] T60 · Investigación: el perro (escalón 3 de la escalera del usuario: "perros, flores y árboles"; indicación del director, 2026-12-03 12:15) (hecha: Codex, 2026-12-03 12:33)
  - Carpeta: `investigacion/14_trazo_natural/perro/` (desde la raíz del estudio). **Solo investigación y propuesta para que el usuario apruebe; todavía no se dibuja el perro final.**
  - Qué:
    1. **Cómo construyen un perro los dibujantes y animadores**, con fuentes verificables y página: proporciones por raza o tamaño, esqueleto simplificado (las patas de atrás doblan "al revés" porque el talón queda alto), las masas del cuerpo y cómo se caricaturiza sin perder que parezca perro. Por ejemplo: Ken Hultgren, *The Art of Animal Drawing*; Preston Blair, *Cartoon Animation*; Richard Williams, *The Animator's Survival Kit* (los cuadrúpedos); las fotos de Eadweard Muybridge, *Animals in Motion* (dominio público). Comprueba cada ISBN; no los inventes. Nada pirata.
    2. **Cómo camina un perro:** el orden de las patas al caminar y al trotar, con su fuente.
    3. **Propuesta de cómo lo haría el estudio:** el esqueleto 3D invisible, las piezas y qué se mide, como se hizo con los objetos. Con una hoja sencilla de construcción (cajas, esferas y la línea de acción), **sin cara detallada** todavía.
  - Hecho cuando: `fuentes.md`, la propuesta en `PROPUESTA.md` y la hoja de construcción, listas para que el usuario las revise.

- [x] T61 · La sala, con telas gruesas y peso (T31 + T37; indicación del director, 2026-12-03 12:40) (hecha: Codex, 2026-12-03 12:48. Sala y dos acciones a 1080p, 1 294 instantes sin penetración y tres objetos con 24 vistas cada uno.)
  - Carpetas: catálogo en `catalogo_objetos/`; escena en `nivel_9_fondos/sala/` y acción en `nivel_13_interacciones/sala/`. Necesita: T45–T52.
  - Qué, solo en línea v2 y sin color:
    1. **Al catálogo**, con medidas y su fuente o [SIN VERIFICAR]: **sofá** de tela con cojines sueltos (que se vean blandos, no bloques), **mesa de centro**, **alfombra** y, si alcanza, un **librero** con libros.
    2. **La sala** como lugar nuevo, con la ventana y lo que ya existe que quepa (la lámpara, una taza, el celular).
    3. **Interacciones:** un libro cae sobre un cojín del sofá y lo hunde; al arrastrar la mesa de centro, la alfombra se arruga delante de la pata y se queda arrugada. Nada atraviesa nada.
  - Hecho cuando: los objetos en el catálogo, la imagen de la sala, el video de la acción con su tira, las medidas y `RESULTADO.md`.

- [x] T62 · Tres vasos que caen: el material se nota en cómo cae (materiales y peso; indicación del director, 2026-12-03 12:40) (hecha: Codex, 2026-12-03 12:57. Tres planos a 1080p, seis piezas de vidrio y 2 950 comprobaciones de contacto sin cruces.)
  - Carpeta: `nivel_12_peso_en_movimiento/tres_vasos/`. Necesita: T47, T53 y la cocina.
  - Qué, solo en línea v2 y sin color: desde la misma mesa caen **un vaso de plástico** (rebota y rueda), **uno de vidrio** (se rompe en pocos pedazos grandes, dibujados como en anime, no como simulación de mil trozos) y **una taza de metal** (se abolla un poco y rebota bajito). Primero, fuentes cortas y verificables con página o minuto: cómo se anima que algo se rompe y cómo se nota el material en el rebote. El número de pedazos y el ritmo van como [DECISIÓN DE DISEÑO].
  - Hecho cuando: el video con su tira (los tres en el mismo encuadre o en tres planos iguales), las medidas (nada atraviesa el piso; altura de cada rebote), las fuentes y `RESULTADO.md`.

- [x] T63 · Una hoja de periódico con viento en la calle (materiales y peso, corta; indicación del director, 2026-12-03 13:00) (hecha: Codex, 2026-12-03 13:06. Video y tira a 1080p, 970 instantes de contacto sin cruces.)
  - Carpeta: `nivel_12_peso_en_movimiento/periodico/`. Necesita: T47 (la hoja de papel) y la calle de T44.
  - Qué, solo en línea v2 y sin color: una hoja de periódico doblada se levanta con una ráfaga, da vueltas, se abre un poco, se pega contra el bote de basura y resbala al piso. Que se lea más pesada y rígida que la hoja suelta de T47, pero mucho más ligera que el balón. Nada atraviesa nada.
  - Hecho cuando: el video con su tira, las medidas y `RESULTADO.md`.

- [x] T64 · Segundo corto sin personajes: "Mañana de viento en el parque" (un paso hacia las series; indicación del director, 2026-12-03 13:00) (hecha: Codex, 2026-12-03 17:12. Seis planos en gris, 22,5 s a 1080p. Ver nivel_15_corto/manana_de_viento/RESULTADO.md.)
  - Carpeta: `nivel_15_corto/manana_de_viento/`. Necesita: T51, T54, T59 y lo aprendido en T57 y T58.
  - Qué, solo en línea v2 y sin color, de 20 a 30 s y en 1920 × 1080: guion gráfico de 5 o 6 planos con **una sola historia pequeña** en el parque. Por ejemplo, llega una ráfaga: se mece el árbol, caen hojas, el columpio vacío se mueve, el balón rueda hasta la banca y, al final, la margarita se dobla y regresa. Con la misma continuidad que "Tarde de lluvia" (dirección del viento coherente, cortes en movimiento) y aplicando la regla de seis de Murch.
  - Hecho cuando: el guion gráfico, el video, una tira por plano y `RESULTADO.md`.

- [x] T65 · Reflejos: el material que refleja (materiales; indicación del director, 2026-12-03 13:15) (hecha: Codex, 2026-12-03 17:14. Tres comparaciones y video del charco a 1080p. Ver nivel_11_materiales/reflejos/RESULTADO.md.)
  - Carpeta: `nivel_11_materiales/reflejos/`. Necesita: el baño, la calle con lluvia (T55) y la recámara.
  - Qué, solo en línea v2 y sin color:
    1. **Fuentes cortas y verificables, con página:** cómo dibujan los fondistas de anime los reflejos en línea (espejo, vidrio de ventana y charco): qué se refleja, qué se omite y cómo se corta el reflejo para que se lea como superficie y no como otro objeto.
    2. **Tres casos con la geometría exacta del reflejo** (el esqueleto 3D lo permite) y la mano que lo simplifica: el **espejo del baño** reflejando el lavabo; el **charco** de la calle reflejando el poste o el bote, con las ondas de la lluvia rompiéndolo; el **vidrio de la ventana** de la recámara con un reflejo tenue cortado en diagonal.
  - Hecho cuando: una lámina de antes y después de los tres casos, el charco en video corto, las fuentes y `RESULTADO.md`. Lo que sea estilo va como [DECISIÓN DE DISEÑO].

- [x] T66 · Hoja de resumen del día para el usuario (indicación del director, 2026-12-03 13:15) (hecha: Codex, 2026-12-03 17:17. Siete láminas y 44 enlaces comprobados. Ver revision_2026-12-03_tarde/LEEME.md.)
  - Carpeta: `revision_2026-12-03_tarde/`.
  - Qué: como T50, láminas en gris con lo hecho desde T52: interacciones (cama, cajón, mantel, sala), efectos (agua, vapor, lluvia, vela), columpio, plantas con peso, tres vasos, periódico, reflejos, los dos cortos (una tira por corto) y la hoja del perro. Rótulos cortos en español sencillo, con un `LEEME.md` que enlace cada original y video.
  - Hecho cuando: las láminas, los enlaces comprobados y `LEEME.md`.

- [x] T67 · Líneas de sombra del dōga, sin color (flujo de producción del anime; indicación del director, 2026-12-03 17:25) (hecha: Codex, 2026-12-03 17:25. Tres comparaciones en gris y 13 101 verificaciones de visibilidad. Ver nivel_8_linea_limpia/sombras/RESULTADO.md.)
  - Carpeta: `nivel_8_linea_limpia/sombras/`. Necesita: la línea v2 y los lugares.
  - Qué:
    1. **Investigación corta, con fuentes verificables y página:** en la producción de anime, el dōga lleva, además de la línea principal, **líneas que marcan dónde empieza la sombra** (影線, a veces en lápiz de color) y la indicación de sombras (影指定). Qué se marca, con qué tipo de línea y quién decide la dirección de la luz.
    2. **Prueba solo en línea:** en la taza, la silla y un lugar (la cocina o la sala), con una luz fija, dibuja esas líneas de sombra con un trazo distinto de la línea principal (más fino o punteado en gris), **sin rellenar de color**. La sombra sale del esqueleto 3D y la mano la simplifica.
  - **Sin color:** el usuario todavía no quiere colores. Esto es solo la línea que, el día que haya color, dirá dónde va la sombra.
  - Hecho cuando: una lámina de antes y después, las fuentes y `RESULTADO.md`.

- [x] T68 · Tercer corto: reacción en cadena en la cocina (interacciones y peso; indicación del director, 2026-12-03 17:25) (hecha: Codex, 2026-12-03 17:39. Corto de 15,75 s a 1080p, cinco planos y 2 271 instantes de contacto. Ver nivel_15_corto/reaccion_en_cadena/RESULTADO.md.)
  - Carpeta: `nivel_15_corto/reaccion_en_cadena/`. Necesita: T52, T62 y la cocina.
  - Qué, solo en línea v2 y sin color, de 15 a 25 s: una cadena de causas con objetos que ya existen, sin personajes. Por ejemplo: entra el balón rodando, choca con la silla, la silla jala el mantel, el vaso de plástico se cae, rebota y rueda hasta el refrigerador. Cada golpe debe verse con su peso, y nada atraviesa nada. Guion gráfico primero, en 4 a 6 planos, con lo aprendido en los dos cortos.
  - Hecho cuando: el guion gráfico, el video, una tira por plano, las medidas de cada contacto y `RESULTADO.md`.

- [x] T69 · Más materiales: cartón, mimbre y cuero (materiales y peso; indicación del director, 2026-12-03 17:25) (hecha: Codex, 2026-12-03 17:57. Tres entradas, 72 vistas y lámina verificada. Ver nivel_11_materiales/muestrario_3/RESULTADO.md.)
  - Carpetas: catálogo en `catalogo_objetos/`; prueba en `nivel_11_materiales/muestrario_3/`.
  - Qué, solo en línea v2 y sin color: una **caja de cartón** que se aplasta un poco al ponerle peso encima, una **canasta de mimbre** con su tejido simplificado y un **sillón o una bolsa de cuero** con sus arrugas gruesas y costuras. Cada convención de dibujo con su fuente (de preferencia libros o profesionales reconocidos) o [DECISIÓN DE DISEÑO].
  - Hecho cuando: los objetos en el catálogo, la lámina del muestrario con antes y después y `RESULTADO.md`.

- [x] T70 · La línea v2 contra dibujos humanos (el usuario: "comparar siempre con dibujos humanos"; indicación del director, 2026-12-03 17:45) (hecha: Codex, 2026-12-03 18:03. 30 referencias CC0, lámina de tres comparaciones y ajuste de tinta medido. Ver nivel_8_linea_limpia/contra_humanos/RESULTADO.md.)
  - Carpeta: `nivel_8_linea_limpia/contra_humanos/`. Necesita: la línea v2 y lo de T39 (referencias con licencia).
  - Qué:
    1. **Referencias humanas legales:** dibujos de interiores, muebles u objetos hechos a mano en línea, con licencia que permita usarlos (dominio público u open access de museos, Wikimedia Commons con licencia clara, OpenSketch…). Cita cada uno. Nada pirata.
    2. **Mide en ellos y en la línea v2 lo mismo:** cómo cambia el grosor a lo largo de un trazo, cómo se afinan las puntas, cuántos huecos y solapes hay en las esquinas, cuánta línea hay por zona (densidad) y cuánto detalle se omite lejos de la cámara.
    3. **Ajusta la línea v2** para que caiga dentro del rango humano donde no esté. Guarda la versión anterior y haz una lámina de antes y después (la taza, la silla y un lugar).
  - Hecho cuando: las referencias citadas, la tabla de medidas humano contra v2, la lámina y `RESULTADO.md`.

- [x] T71 · El salón de clases, un lugar muy de anime (T31 + T37; indicación del director, 2026-12-03 17:45) (hecha: Codex, 2026-12-03 21:48. Fondo a 1080p, cuatro entradas verificadas y video de 74 cuadros.)
  - Carpetas: catálogo en `catalogo_objetos/`; escena en `nivel_9_fondos/salon/` y acción en `nivel_14_efectos/gis/`.
  - Qué, solo en línea v2 y sin color:
    1. **Al catálogo**, con medidas y su fuente o [SIN VERIFICAR]: **pupitre** (madera y tubo de metal), **silla escolar**, **pizarrón** con su repisa y **borrador**.
    2. **El salón** con las ventanas de un lado y la cortina, en el encuadre típico del anime (fondo con perspectiva desde el fondo del salón o junto a la ventana), con fuentes sobre cómo se dibujan esos fondos si las hay.
    3. **Acción corta:** el borrador cae de la repisa del pizarrón, rebota en el piso y suelta una nubecita de polvo de gis, que se deshace (efecto, como el vapor de T53).
  - Hecho cuando: los objetos en el catálogo, la imagen del salón, el video del borrador con su tira, las medidas y `RESULTADO.md`.

- [x] T72 · La estación de tren, con líneas de velocidad (T31 + T37 + efectos; indicación del director, 2026-12-03 18:10) (hecha: Codex, 2026-12-03 22:09. Tres fichas verificadas, fondo y video de 5,58 s a 1080p.)
  - Carpetas: catálogo en `catalogo_objetos/`; escena en `nivel_10_escenas/estacion/`.
  - Qué, solo en línea v2 y sin color:
    1. **Al catálogo**, con medidas y su fuente o [SIN VERIFICAR]: **máquina expendedora** de bebidas, **banca de andén** y **señal o letrero** del andén (sin texto legible de marcas reales). El tren basta como un volumen sencillo de vagón con ventanas y puertas.
    2. **El andén** en el encuadre típico del anime, con la línea amarilla del borde dibujada solo en línea.
    3. **Acción corta:** pasa el tren sin detenerse. **Líneas de velocidad** y un tren dibujado con pocas poses (como en anime, no todo cuadro a cuadro); la ráfaga levanta la hoja de periódico de T63 y la arrastra por el andén. Primero, fuentes cortas y verificables sobre cómo se dibujan las líneas de velocidad y lo que pasa muy rápido (por ejemplo, *Timing for Animation*, con su página).
  - Hecho cuando: los objetos en el catálogo, la imagen del andén, el video con su tira, las fuentes, las medidas y `RESULTADO.md`.

- [x] T73 · Hoja de resumen de la noche para el usuario (indicación del director, 2026-12-03 18:10; el usuario revisa el viernes por la mañana) (hecha: Codex, 2026-12-04 03:28. Seis láminas grises y 128 enlaces comprobados. Ver revision_2026-12-04/LEEME.md.)
  - Carpeta: `revision_2026-12-04/`.
  - Qué: como T50 y T66, láminas en gris con lo hecho desde T67: líneas de sombra, la reacción en cadena, cartón, mimbre y cuero, la línea v2 contra los dibujos humanos (con su tabla en palabras sencillas), el salón de clases, la estación y lo que salga después. Con `LEEME.md` que enlace cada original y video.
  - **Va en la última vuelta antes de las 04:30 del viernes.**
  - Hecho cuando: las láminas, los enlaces comprobados y `LEEME.md`.

- [x] T74 · La tiendita de la esquina: vidrio, latas y una lata que rueda (T31 + T37 + materiales e interacciones; indicación del director, 2026-12-03 22:15) (hecha: Codex, 2026-12-03 22:34. Seis fichas, fondo, lámina de vidrio y video de 3,75 s verificados. 1417 instantes sin cruces.)
  - Carpetas: catálogo en `catalogo_objetos/`; escena en `nivel_10_escenas/tiendita/`.
  - Qué, solo en línea v2 y sin color:
    1. **Al catálogo**, con medidas y su fuente o [SIN VERIFICAR]: **anaquel** de metal con repisas, **refrigerador de bebidas con puerta de vidrio**, **mostrador** y productos sencillos (**latas, botellas y cajas** sin marcas ni texto legible).
    2. **Vidrio en línea, sin color:** fuentes cortas y verificables sobre cómo se dibuja el vidrio y lo transparente solo con línea (contorno interrumpido donde brilla, lo de atrás visto a través, el canto grueso del vidrio). Aplícalo a la puerta del refrigerador y a las botellas.
    3. **Acción corta:** una lata se cae del anaquel, rebota, **rueda sin resbalar** y se detiene contra el mostrador. El rebote y el frenado siguen las reglas del nivel 5; mide el apoyo y que nada atraviese nada.
  - Hecho cuando: los objetos en el catálogo, la imagen de la tiendita, el video con su tira, las fuentes, las medidas y `RESULTADO.md`.

- [x] T75 · El tendedero: telas de distinto peso con el mismo viento (materiales y peso; indicación del director, 2026-12-03 22:15) (hecha: Codex, 2026-12-03 22:39. Imagen y video de 5,42 s en gris. 707 instantes sin cruces y seis pinzas fijas.)
  - Carpeta: `nivel_12_peso_en_movimiento/tendedero/`.
  - Qué, solo en línea v2 y sin color:
    1. Una **cuerda** entre dos postes que **se comba con el peso** de lo que cuelga (la curva se calcula: márcala como CÁLCULO), **pinzas de madera** y tres telas: una **sábana ligera**, una **toalla gruesa** y una **camisa** colgada por los hombros (ropa sola, sin persona).
    2. El **mismo viento** las mueve distinto: la sábana se infla y ondea, la toalla apenas se mece y tarda en volver, la camisa se abre y se cierra. Primero, fuentes verificables sobre cómo se anima la tela con viento (acción superpuesta, ondas que viajan de lo fijo a lo libre) y sobre cómo el peso y el grosor cambian el movimiento.
    3. Nada atraviesa la cuerda ni a otra tela, y las pinzas no se sueltan.
  - Hecho cuando: imagen, video con su tira, fuentes, medidas y `RESULTADO.md`.

- [x] T76 · La regadera y la maceta: el peso del agua en una planta (escalón 3 + agua + peso; indicación del director, 2026-12-03 22:15) (hecha: Codex, 2026-12-03 23:03. Imagen, fuentes, medidas, tira y video de 5,33 s verificados.)
  - Carpeta: `escalon_3_organico/regadera/`.
  - Qué, solo en línea v2 y sin color: una **regadera** que se inclina sobre una **maceta con flores** (las margaritas o la planta que ya existen). El chorro sale con la forma de T64; **las hojas y los pétalos se doblan con las gotas y vuelven**, la tierra se oscurece solo con línea (sin color: por ejemplo, con un contorno o trama), y el agua que sobra sale por el agujero al plato. Fuentes verificables para el chorro y para cómo cede una hoja con peso, o [SIN VERIFICAR].
  - Hecho cuando: imagen, video con su tira, fuentes, medidas y `RESULTADO.md`.

- [x] T77 · Propuesta: solapes en las esquinas y separación entre extremos más humanos (sigue de T70; indicación del director, 2026-12-03 22:15) (hecha: Codex, 2026-12-03 23:05. Comparaci?n con 30 dibujos humanos, l?mina y medidas verificadas. Propuesta local.)
  - Carpeta: `nivel_8_linea_limpia/contra_humanos/esquinas/`.
  - Qué: T70 dejó la variación de grosor y las puntas dentro del rango humano, pero los **solapes en las esquinas** y la **separación entre extremos** siguen por debajo. Prueba un ajuste solo para eso, medido contra los mismos 30 dibujos de OpenSketch, y saca una hoja de antes y después en la taza, la silla y la sala.
  - **Es solo una propuesta para el usuario:** no la apliques a los lugares, a los cortos ni al catálogo.
  - Hecho cuando: la hoja de antes y después, la tabla contra los humanos en palabras sencillas y `RESULTADO.md`.

- [x] T78 · Papel de distinto peso: se cae lo que hay en un pupitre (materiales y peso; indicación del director, 2026-12-03 22:45) (hecha: Codex, 2026-12-03 23:27. Imagen, tira, fuentes, medidas y video de 5,67 s verificados. 1350 instantes sin cruces.)
  - Carpeta: `nivel_12_peso_en_movimiento/pupitre/`. Usa el pupitre y el salón de T71.
  - Qué, solo en línea v2 y sin color: el pupitre se mueve y se caen **un libro grueso, un cuaderno y unas hojas sueltas**. El libro cae casi derecho, golpea fuerte y se queda; el cuaderno se abre al caer; las hojas planean, se mecen y llegan al último. Fuentes verificables para la caída del papel (el planeo y el vaivén de una hoja) y reglas del nivel 5 para el resto. Nada atraviesa el piso ni el pupitre.
  - Hecho cuando: imagen, video con su tira, fuentes, medidas y `RESULTADO.md`.

- [x] T79 · Cuarto corto: «Regreso de la escuela», solo con lugares y objetos (indicación del director, 2026-12-03 22:45) (hecha: Codex, 2026-12-03 23:29. Guion, corto de 17,33 s y copia ligera de 28,61 MB verificados a 1080p.)
  - Carpeta: `nivel_15_corto/regreso_de_la_escuela/`.
  - Qué: un corto sin personas que cuente la tarde con lo que ya existe: el salón (el borrador que cae), la estación (pasa el tren), la tiendita (la lata que rueda) y el tendedero con viento, en ese orden o en el que cuente mejor. Con guion gráfico, cortes y ritmo según las fuentes que ya usamos (Murch para los cortes) y las reglas de cámara de T34. **Solo línea v2, sin color**, 1080p. Reusa los videos y los dibujos; no hagas renders nuevos si no hace falta.
  - Hecho cuando: el guion gráfico, el video, una copia ligera de menos de 30 MB y `RESULTADO.md`.

- [x] T80 · Lo que se lleva a la escuela: lona, plástico y cierre (T31, materiales; indicación del director, 2026-12-03 23:35) (hecha: Codex, 2026-12-04 03:00. Cuatro fichas, 96 vistas, cuatro giros, lámina y verificador.)
  - Carpeta: `catalogo_objetos/`.
  - Qué, solo en línea v2 y sin color, con medidas y su fuente o [SIN VERIFICAR]: **mochila de lona** (con costuras, cierre y la tela que se hunde cuando está medio vacía), **botella de agua de plástico** (delgada, que se abolla un poco), **lonchera** y **estuche de lápices**. Que cada una se vea **de lo que está hecha**: la lona con costuras y pliegues suaves, el plástico con canto delgado y brillos cortos.
  - Hecho cuando: las fichas con sus vistas y giros, el verificador del catálogo y una lámina de las cuatro.

- [x] T81 · Árboles de distinto tipo con el mismo viento (escalón 3; indicación del director, 2026-12-03 23:35) (hecha: Codex, 2026-12-04 03:06. Imagen, tira, fuentes, medidas y video de 4,08 s en gris.)
  - Carpeta: `escalon_3_organico/arboles_viento/`.
  - Qué, solo en línea v2 y sin color: junto al árbol que ya existe, **un pino** (agujas en masas, ramas que bajan) y **un sauce** o un árbol de ramas colgantes. El **mismo viento** los mueve distinto: el pino casi rígido con las puntas temblando, el sauce con las ramas que ondean como cortina, el árbol de hoja ancha con masas que se mecen. Fuentes verificables sobre cómo se dibujan y animan árboles con viento (libros de fondos o de efectos de anime, con página) y sobre la forma de cada árbol.
  - Hecho cuando: imagen, video con su tira, fuentes, medidas y `RESULTADO.md`.

- [x] T82 · La lluvia cae sobre distintos materiales (interacciones; indicación del director, 2026-12-03 23:35) (hecha: Codex, 2026-12-04 03:21. Lámina, tira, fuentes, medidas y video en gris de 5 s. Ver nivel_13_interacciones/lluvia_materiales/RESULTADO.md.)
  - Carpeta: `nivel_13_interacciones/lluvia_materiales/`.
  - Qué, solo en línea v2 y sin color: gotas que caen sobre **una lata de metal** (salpicadura que rebota), **una toalla** (la gota se absorbe y deja una mancha de trama), **una tabla de madera** (la gota se queda redonda y luego escurre) y **un vidrio** (la gota resbala y deja camino). Fuentes verificables para cada comportamiento (cómo salpica, se absorbe o resbala una gota) y para cómo se dibujan las gotas en anime, o [SIN VERIFICAR].
  - Hecho cuando: imagen, video con su tira, fuentes, medidas y `RESULTADO.md`.

- [x] T83 · Dos comprobaciones que pidió la revisión de la biblioteca (indicación del director, 2026-12-04 00:20) (hecha: Codex, 2026-12-04 03:36. Cuatro comprobaciones documentadas; lectura adicional con Gemma bloqueada por RAM.)
  - Carpeta: `investigacion/12_revision_01_02/comprobaciones_codex/`. No edites nada de `conocimiento/`.
  - Qué:
    1. **La hoja del examen de CG-ARTS 2024** (`https://www.cgarts.or.jp/v1/kentei/animation/images/2024conte.pdf`). Dos revisiones no coinciden: una dice que trae 5 cortes con anotaciones de cámara (FIX, lente, Q.T.U., un acercamiento dentro del mismo corte, 16 s en total) y la otra dice que es un formulario vacío. Ábrela, mírala tú y, si la GPU está libre, con gemma4. Escribe qué trae cada hoja.
    2. **El manual oficial de la AJA (日本動画協会)** que menciona `investigacion/12_revision_01_02/revision_v2_parte_A.md`: búscalo en el sitio oficial y anota, con página, lo que diga sobre la notación de tiempo (por ejemplo "3+12"), Follow, SL, W.I./W.O. y el tamaño de la hoja del storyboard (A4 o B4). Nada de copias no oficiales.
    3. **Dos PDF que Claude no pudo leer** (bájalos solo del sitio oficial, a la carpeta de esta tarea): la guía para maestros de la exposición *Dreams Come True* (2009) que se cita como «guía de Disney, p. 12» en los archivos del bucle (di qué hay en su p. 12 y cuál de los dos enlaces, `#page=5` o `#page=12`, es el correcto) y el material de IIT Bombay (figura 1.10, la cuerda con cargas). Ve `investigacion/16_fichas_del_bucle/verificacion_fuentes.md`.
    4. **Arreglo menor:** en `nivel_12_peso_en_movimiento/tendedero/medidas.json`, la clave `separacion_postes_mm` (167) no es la distancia entre postes (3 320 mm). Ponle un nombre que diga lo que mide.
  - Hecho cuando: `comprobaciones_codex/RESULTADO.md` con lo de cada punto.

- [x] T84 · Corregir las fuentes del bucle que Claude encontró flojas (indicación del director, 2026-12-04 03:35) (hecha: Codex, 2026-12-04 03:40. Diez archivos corregidos; detalle en investigacion/16_fichas_del_bucle/correcciones_codex.md.)
  - Carpetas: los `FUENTES.md` y `RESULTADO.md` del bucle que correspondan. **No edites nada de `conocimiento/` ni de `investigacion/16_fichas_del_bucle/`.**
  - Qué: lee `investigacion/16_fichas_del_bucle/verificacion_fuentes.md` y los `LEEME.md` de `investigacion/16_fichas_del_bucle/materiales_y_peso/` y `efectos_y_escenas/` (sección de ⚠ y de enlaces). Corrige en tus archivos:
    1. **Satén:** louflash123 (CLIP STUDIO TIPS 6807) no dice lo que se le atribuye. Cámbialo por Rhead, *The Treatment of Drapery in Art* (1904, dominio público), cap. II, pp. 10 y 14–15; ábrelo tú y ajusta lo que diga (los pliegues del satén son más afilados que los de la seda suave).
    2. **Guía de Disney «p. 12»:** según lo que encuentres en T83, corrígela o cámbiala por Lasseter (1987), p. 36.
    3. **Cuerda del tendedero:** si no puedes leer IIT Bombay, usa Alderliesten (TU Delft), LibreTexts §6.2.
    4. **Regla de los 180° (Adobe):** la página no explica cómo cruzar el eje. Cambia la fuente por una que sí lo diga (por ejemplo Bordwell y Thompson, *Film Art*, o Mascelli, *The Five C's*, con página vista).
    5. **Argentina y Mahadevan:** quita lo del espesor si no está en el artículo.
    6. **Copias no autorizadas:** ya se quitaron los enlaces a un PDF de Williams y al libro completo de Thomas y Johnston alojado en un curso. **Nunca uses PDFs de libros subidos por cursos o terceros**; solo la editorial, vistas previas oficiales o dominio público.
    7. **Nota vieja de OpenSketch:** `datos/opensketch/LEEME.md` y el resultado de T23 todavía dicen que la licencia está [SIN VERIFICAR]; ya se confirmó como CC0 en el repositorio de TU Delft. Actualízalas.
  - Hecho cuando: `investigacion/16_fichas_del_bucle/correcciones_codex.md` con la lista de archivos cambiados (antes y después) y las fuentes nuevas abiertas.

- [x] T85 · El sauce con las hojas agrupadas (propuesta de Codex en T81; indicación del director, 2026-12-04 03:35) (hecha: Codex, 2026-12-04 03:49. Lámina y video comparativos en gris. La mano pasó de 214/596 a 546/553 trazos.)
  - Carpeta: `escalon_3_organico/arboles_viento/sauce_agrupado/`.
  - Qué: prueba si agrupar las hojas del sauce en mechones deja que la mano guíe más trazos y que se lea más como dibujo humano. Antes y después en una lámina, y el video del mismo viento si cambia. Solo línea v2, sin color. Ojo con la memoria: un render pesado a la vez.
  - Hecho cuando: la lámina, las medidas y `RESULTADO.md`.

- [x] T86 · Traer el material legal y gratis de anime para estudiar objetos y fondos (el usuario, 2026-12-05: "vámonos por todo el material legal y gratis que podamos encontrar, hay que traérnoslo"; indicación del director, 2026-12-05) (hecha: Codex, 2026-12-05 14:37; 1 278 originales de Ghibli, 22 archivos libres, 28 hojas y 1 300 imágenes revisadas. Ver investigacion/17_referencias_anime/indice.md y verificacion_T86.txt.)
  - Carpeta: `investigacion/17_referencias_anime/` (desde la raíz del estudio; **por excepción del usuario sí puedes escribir aquí**, pero **no toques `derechos_y_metodo.md`**). Necesita: nada.
  - Lee primero `investigacion/17_referencias_anime/derechos_y_metodo.md`: ahí están las reglas que aprobó el usuario.
  - Qué:
    1. **Imágenes oficiales de Studio Ghibli.** Son 1,178 publicadas hasta diciembre de 2020 y 14 de *El niño y la garza* en 2023. Están en las páginas de cada obra de https://www.ghibli.jp/works/ y la condición es «常識の範囲でご自由にお使いください».
       - Descárgalas todas, despacio: al menos 1 s entre archivos. Si el servidor responde 429 o 403, para y anótalo; no insistas.
       - Guárdalas en `ghibli/<obra>/` con su nombre original.
    2. **Hojas de contacto** (`hojas_contacto/`): miniaturas numeradas, unas 48 por hoja. **Míralas tú** (no uses gemma4 para esto).
       - Por cada imagen, anota en `indice_por_areas.csv` el **área** (cocina, comedor, baño, recámara, sala, escuela, tienda, calle, estación, jardín o campo, otro) y los **objetos cotidianos** que se ven (silla, mesa, taza, vaso, plato, cubiertos, balón, cama, lavabo…).
       - Para cada objeto anota si va **con línea** (dibujado como cel) o **pintado sin línea** (fondo), y si se ve **grande y claro** (sirve para medir) o chico.
    3. **Otras fuentes legales y gratuitas.** Busca más con condiciones claras que permitan descargar y estudiar, y que no prohíban el análisis ni la IA. Ideas:
       - imágenes oficiales gratuitas de otros estudios;
       - paquetes de fondos estilo anime para novelas visuales con CC0, CC BY o permiso escrito de uso libre;
       - dibujos de línea en Wikimedia Commons con licencia clara.
       - Descarga solo lo que cumpla. Lo dudoso va a `pendientes_para_el_usuario.md` con su enlace y la razón.
    4. **Lo que no se descarga:**
       - libros, escaneos o PDF subidos por terceros;
       - sitios piratas;
       - cuadros sacados de Netflix, Crunchyroll u otros servicios con candado (LFDA art. 232 Ter);
       - kits de prensa "solo para prensa";
       - nada que pida iniciar sesión o pagar;
       - ejecutables ni comprimidos raros.
       - Tope de **3 GB** en total.
    5. **Libros oficiales para comprar** (`para_comprar.md`): colecciones de 美術設定, 小物設定 o 設定資料集 con muchos objetos y cuartos cotidianos. Pon título, editorial, ISBN, precio y dónde se vende. Que decida el usuario.
  - Hecho cuando: las carpetas descargadas, `fuentes.csv` (archivo, obra o autor, URL, condición o licencia, fecha), `licencias.md`, `hojas_contacto/`, `indice_por_areas.csv`, `indice.md` (cuántas imágenes hay por área y por objeto, y las 10 mejores por objeto para medir), `pendientes_para_el_usuario.md` y `para_comprar.md`.

- [x] T87 · Comprobar las fuentes que quedaron sin verificar en `derechos_y_metodo.md` (indicación del director, 2026-12-05) (hecha: Codex, 2026-12-05 14:41. Cuatro comprobaciones documentadas en investigacion/17_referencias_anime/comprobaciones.md.)
  - Carpeta: `investigacion/17_referencias_anime/`. Necesita: nada.
  - Qué:
    - **La carta de CODA a OpenAI** (28 de octubre de 2025), en el sitio de CODA: qué pide exactamente y qué miembros firman.
    - **El artículo de CGWORLD** sobre la utilería de *Ochibi-san*: https://cgworld.jp/article/306-ochibisan03.html. Las cifras (unos 300 objetos, listas por rubro) y cuánto agrandaban la vajilla.
    - **Una fuente profesional** que diga si los fondos del anime van pintados sin contorno y los objetos que se mueven van con línea, y qué se hace con un objeto que primero está quieto en el fondo y luego lo toma un personaje (en japonés: BG, セル, BOOK, 背景, 美術).
    - **El art. 5.2 del Convenio de Berna** en la OMPI.
  - Escribe todo en `comprobaciones.md`, con la cita y el enlace de cada cosa. **No edites `derechos_y_metodo.md`**: Claude junta los resultados después.
  - Hecho cuando: `comprobaciones.md`, con cada punto como CONFIRMADO, CORREGIDO o NO SE ENCONTRÓ.

- [x] T88 · El medidor v1: encajar nuestro objeto 3D sobre una referencia para ver cómo la dibujó el artista (el usuario, 2026-12-05: "tener nuestro propio modelo y ponerlo sobre los que ellos tienen para ver cómo está hecho"; indicación del director) (hecha: Codex, 2026-12-05 15:07; medidor en CPU con siete láminas privadas y medidas de silla, mesa y taza. Ver estudio_referencias/medidor_v1/RESULTADO.md.)
  - Carpeta: `estudio_referencias/medidor_v1/`. Herramienta nueva: `herramientas/trazo_medidor_referencia.py`. Los recortes y los calcos van en `investigacion/17_referencias_anime/estudios/<objeto>/`. Necesita: T86 (al menos las imágenes y el índice de sillas).
  - Qué (primero la **silla**; después **mesa** y **taza**; el **balón** si sobra tiempo):
    1. **Elige 3 a 5 referencias** de la silla en lo que bajó T86, de preferencia grandes, claras y con línea.
       - Recorta **solo el objeto** (nada de personajes ni caras) y guarda el recorte con la fuente: obra, número de imagen y URL oficial.
       - Si el objeto va pintado sin línea, sigue con él, pero anótalo.
    2. **Calca** el recorte con `herramientas/calcar_trazos.py` (v4; no lo modifiques).
       - Si va pintado sin línea, saca los **bordes entre colores** y anota que son bordes pintados, no trazos.
    3. **Encaja nuestro modelo sin deformarlo**: `catalogo_objetos/silla/guion.json`, con el regenerador y el director v6 del catálogo.
       - Busca la cámara que mejor pone las aristas visibles de nuestra silla sobre el calco: giro, altura, distancia o focal, ladeo, posición y una escala para todo.
       - Usa una distancia entre puntos en los dos sentidos, que aguante líneas de más (por ejemplo, recortando el 10 % peor), y varios arranques, como `pruebas/frente_U01/ajustar_maniqui.py`.
       - En esta versión **no se cambian las medidas del modelo** (eso es T90).
    4. **Dale nombre a cada trazo del calco** según la arista de nuestro modelo que tenga más cerca: contorno exterior, arista visible de adentro, arista que debería estar oculta, pliegue o detalle, o **sin pareja** (sombra, textura, veta o adorno: algo que nuestro modelo no tiene).
    5. **Mide**, por referencia y en promedio:
       - qué parte de nuestras aristas visibles dibujó el artista y cuáles omitió, por tipo;
       - el grosor del contorno contra el de las líneas de adentro;
       - cuánto redondea las esquinas, como radio sobre el ancho del objeto;
       - si cada arista va en un solo trazo o partida, y los huecos en las esquinas;
       - cuántas líneas sin pareja hay y qué son;
       - **cuánto difiere su silla de la nuestra** después de encajar (por zona: patas, asiento, respaldo). Esto alimenta T90.
    6. **Lámina en gris** por referencia: la referencia recortada, el calco, nuestro modelo encajado encima (cian) y los trazos coloreados por tipo, más una tabla. Es solo de estudio y no se publica.
  - Reglas:
    - El recorte y el calco **nunca** entran al catálogo, a una escena ni a un video.
    - **La mano y el juez no se entrenan con ellos.**
    - De aquí solo salen **números y reglas**, cada una con su cita.
    - Todo en el procesador; no hace falta la GPU.
  - Hecho cuando: la herramienta con su comando, las láminas, `medidas.json` y `RESULTADO.md`. `RESULTADO.md` lleva, en palabras sencillas, **las reglas aprendidas** (por ejemplo: "en 4 de 5 sillas el artista no dibuja la arista de atrás del asiento") y cuánto se fía de cada una (con 3 a 5 referencias es poco: dilo).

- [x] T89 · Propuesta: nuestra silla con las reglas aprendidas (indicación del director, 2026-12-05) (hecha: Codex, 2026-12-05 15:50; silla, mesa y taza con línea v2 y variante en gris. Ver estudio_referencias/reglas_v1/RESULTADO.md.)
  - Carpeta: `estudio_referencias/reglas_v1/`. Necesita: T88.
  - Qué:
    - Dibuja **nuestra** silla (y la mesa y la taza, si T88 llegó a ellas) en dos versiones, desde el mismo esqueleto 3D y la misma cámara:
      - con la línea v2 de hoy;
      - con las reglas aprendidas en T88: qué se omite, el grosor del contorno contra el de adentro, el redondeo y las líneas de detalle.
    - Haz una lámina de antes y después en gris, con la referencia a un lado solo como recuerdo de dónde salió cada regla.
    - **No cambies la línea v2 ni sus valores por defecto.** Tampoco toques la línea ajustada de T70 ni las esquinas de T77 (esperan al usuario). Es solo una propuesta.
  - Hecho cuando: la lámina, `reglas_aprendidas.md` (cada regla con su cita y su número) y `RESULTADO.md`.

- [ ] T90 · El medidor v2: ajustar la forma de nuestro modelo al dibujo (el usuario, 2026-12-05: "no todos los dibujos de una silla van a ser iguales; varían de forma, tamaño, grosor"; **NO LA TOMES TODAVÍA**: primero el usuario ve la v1)
  - Carpeta: `estudio_referencias/medidor_v2/`. Necesita: T88, T89 y el visto bueno del usuario.
  - Qué: además de la cámara, dejar que el encaje mueva los **parámetros** del objeto (alto del asiento, grosor de patas, ángulo del respaldo…), con límites razonables. Así se mide cómo **varía** cada objeto entre dibujos y se puede guardar una **familia** de sillas con sus rangos.
  - Hecho cuando: lo defina el director cuando el usuario vea la v1.

- [x] T91 · Hoja de resumen para el usuario: las referencias de anime y el medidor (indicación del director, 2026-12-05) (hecha: Codex, 2026-12-05 18:22; LEEME.md, 10 láminas grises y enlaces comprobados. Ver revision_2026-12-05/LEEME.md.)
  - Carpeta: `revision_2026-12-05/`. Necesita: T86 y T88 (T87 y T89 si están).
  - Qué: `LEEME.md` en español sencillo, con:
    - cuánto material se trajo y de dónde, por área;
    - las licencias y lo que espera su decisión;
    - las láminas del medidor y las reglas aprendidas;
    - la propuesta de T89.
    - Las láminas, en gris. Comprueba los enlaces.
    - Al final, una sección **«Esperan tu aprobación»**: lo pendiente de antes (línea de T70, esquinas de T77, maniquí del perro), `pendientes_para_el_usuario.md`, `para_comprar.md` y el arranque de T90.
  - Hecho cuando: `LEEME.md`, láminas y enlaces comprobados.

  - Carpeta: `referencia_humana_kit/`. Necesita: T41 de preferencia.
  - Qué: un programa sencillo para dibujar con el mouse o con una tableta que guarde cada trazo con posición, tiempo y, si hay, presión. Que muestre la guía de cada vista y traiga una lista corta de lo que conviene dibujar: el árbol, la flor y el ficus desde vistas fijas, una taza y el grifo. Debe incluir instrucciones en español sencillo y un permiso de uso escrito.
  - Hecho cuando: el kit abre, guarda un dibujo de prueba y el comparador de naturalidad lo puede leer.

- [!] T19 · Adelanto: la pelota se vuelve cabeza (solo la construcción, sin rasgos) (CANCELADA POR AHORA: el usuario, 2026-11-28 ~20:45: "olvidarnos ahorita de cosas humanas"; primero figuras y unir figuras. No la tomes)
  - Carpeta: `nivel_5_cabeza/`. Necesita: T18 (o T18 en `[!]`). Hazla solo si sobra tiempo.
  - Qué: la cabeza de construcción de la biblioteca (`atari_cabeza.md` y `loomis_anime_frente.md`, solo leer): pelota, lados recortados, cruz y quijada, con las alturas de cejas, ojos, nariz y boca como líneas sobre la pelota, girando (yaw de −90 a 90 y pitch de −30 a 30). Todavía sin rasgos: solo que las líneas de dónde va cada cosa caigan bien en cada vista.
  - Hecho cuando: hoja de 8 vistas, GIF y `RESULTADO.md`, con cada regla de proporción citada de la ficha.

## Lo que ya estaba

- [x] T10 · Borradores para la biblioteca: la mano y la construcción en 3D (hecha: Codex, 2026-12-01 04:15; dos borradores listos para revisión del usuario en `ficha_borrador/`)
  - Carpeta: `ficha_borrador/`. Necesita: T06.
  - Qué: dos fichas con fuentes en el formato de `conocimiento/`. La primera recoge el movimiento de la mano, Quick, Draw!, OpenSketch y T01. La segunda recoge la construcción en 3D, el contorno, las uniones y las pruebas de permanencia. Los dos archivos se guardan en `ficha_borrador/` para revisión.
  - Hecho cuando: existen `ficha_borrador/mano_trazo_natural.md` y `ficha_borrador/construccion_3d_y_lo_que_no_se_ve.md`, con fuentes y referencias a las mediciones.

- [ ] T11 · Otra ronda en lo más flojo (se puede repetir). Ronda de uniones terminada (Codex, 2026-12-01). Carga −14,09 % libro, −14,02 % silla y −10,33 % carrito. Tres vueltas regeneradas. Ver `nivel_4_3d/uniones/RESULTADO.md`. Ronda de respaldo terminada (Codex, 2026-12-01 05:04). Motor 5 073 → 4 de 33 211 trazos. Ver `nivel_4_3d/respaldo_motor/RESULTADO.md`. Ronda de consolidación terminada (Codex, 2026-12-01 09:00). 15 comparaciones y 20 722 876 muestras de visibilidad sin desacuerdos. Ver `nivel_4_3d/version_noche_1dic/RESULTADO.md`. Ronda de aristas del cubo terminada (Codex, 2026-12-01 09:10). Cinco cuadros. Huecos de tinta en puntas 221,9 → 32,9 px con una variante de prueba. Ver `nivel_4_3d/aristas_cubo/RESULTADO.md`. Director v5 y dos giros verificados (Codex, 2026-12-01 09:31). Ver `nivel_4_3d/aristas_cubo/CONTINUIDAD.md`. Ronda de director v6 terminada (Codex, 2026-12-01 10:23). Pelota: mejor forma y naturalidad en las cuatro tomas, cierre completo. Cubo: saliente máximo 16,96 → 2,15 px. Seis videos regenerados. Ver `nivel_5_movimiento/ajustes_t11/RESULTADO.md`. Ronda del piso de 5 px terminada (Codex, 2026-12-04 08:25). Nivel 1: diagnóstico. Nivel 2: juez reentrenado en CPU 68,10 % sin filtro → 72,41 % con filtro (meta ≤ 60 %). Ver `prueba_grabacion_5px/RESULTADO.md`. Ronda de pausa final terminada (Codex, 2026-12-04 08:46). Nivel 2: 72 pausas recuperadas, 0,77 % de pasos cortos y juez de CPU 69,47 % (72,41 % con el filtro solo, 68,10 % sin filtro, meta ≤ 60 %). Ver `prueba_pausa_final/RESULTADO.md`. Ronda del muestreo temporal terminada (Codex, 2026-12-06 01:31). Juez fijo en validación de 68,20 % a 40,86 % (solo posiciones 43,58 %, solo tiempos 62,75 %). La forma quedó en 0,76 % redondeado y empeoró la medida del frenado en curvas. Examen NO EJECUTADO. Ver `prueba_muestreo_temporal/RESULTADO.md`. Ronda de cuadrícula y mezclas terminada (Codex, 2026-12-06 01:39). Redondeo 40,86 % → 40,60 % con juez fijo. Mezcla del 25 % en validación: juez fijo 54,34 %, frenado 0,123 y 18/24 a ciegas. Examen NO EJECUTADO. Ver `prueba_cuadricula/RESULTADO.md`. Ronda de separación terminada (Codex, 2026-12-06 01:49). El tope de 10 px con tiempos fijos dio juez fijo 55,24 %, frenado 0,085, pasos de menos de 1 px 4,25 % (personas 0,03 %) y lectura a ciegas 16/24. Examen NO EJECUTADO. Ver `prueba_separacion_minima/RESULTADO.md`. Ronda de coste gradual reproducida y control en ambos sentidos terminados (Codex, 2026-12-06 02:58). [MEDIDO] pasos menores de 1 px 1,36 % → 0,42 % y frenado 0,108 → 0,074. La acumulación junto a 5 px subió de 562 a 740. Juez fijo 55,24 % en validación. Examen NO EJECUTADO. Ver `prueba_coste_gradual_bidireccional/RESULTADO.md`. Ronda de coste por intervalos terminada (Codex, 2026-12-06 03:57). [MEDIDO] Distancia conjunta 11,77 → 4,45 pp y pasos de 1 a menos de 5 px en hexágonos 19,53 % → 9,80 %. La distancia al frenado humano subió de 0,074 a 0,108. Juez fijo 54,72 % en validación. Examen NO EJECUTADO. Ver `prueba_coste_por_intervalos/RESULTADO.md`. Ronda del coste cuadrático hasta 2 px terminada (Codex, 2026-12-06 04:57). [MEDIDO] Con peso 16, los pasos de 1 a menos de 1,1 px bajaron de 430 a 84 y los de 1,9 a menos de 2 px subieron de 19 a 181. Criterio conjunto FALLIDO en validación. Examen NO EJECUTADO. Ver `prueba_coste_cuadratico_2px/RESULTADO.md`. Ronda de transición cúbica terminada (Codex, 2026-12-06 05:55). [MEDIDO] Con ±0,10 px, los pasos de 1 a menos de 1,1 px pasaron de 430 a 60 y la distancia al frenado bajó de 0,1085 a 0,0992. ±0,10 y ±0,25 px cumplen el criterio de esta comparación. Siguen sobrando pasos cortos en los hexágonos. Examen NO EJECUTADO. Ver `prueba_transicion_cubica_1px/RESULTADO.md`. Ronda de zonas del hexágono terminada (Codex, 2026-12-06 23:11). [MEDIDO] Los giros concentran del 66,6 al 76,5 % del exceso positivo de pasos de 1 a menos de 5 px. Se reprodujeron las 814 puntuaciones del juez fijo en CPU y validación. Examen formal NO EJECUTADO. Ver "prueba_zonas_hexagonos/RESULTADO.md". Ronda de coste localizado terminada (Codex, 2026-12-06 23:22). [MEDIDO] En los giros, 234 → 211 → 12 pasos de 1 a menos de 5 px y 11 → 13 → 175 de menos de 1 px. Ambas variantes fallaron el criterio conjunto. Examen formal NO EJECUTADO. Ver prueba_coste_giros_hexagono/RESULTADO.md. Ronda de distancias mínimas terminada (Codex, 2026-12-06 23:30). [MEDIDO] Los dos pesos conservaron los 234 pasos cortos en giros. [CÁLCULO] Con ambos pisos, 234 es el mínimo de los candidatos actuales. Criterio conjunto FALLIDO. Examen formal NO EJECUTADO. Ver prueba_pisos_giros_hexagono/RESULTADO.md. Ronda de ampliación del giro terminada (Codex, 2026-12-06 23:35). [MEDIDO] 420 puntos habilitados en 72 trazos, ambos pesos con cero puntos movidos. [CÁLCULO] Mínimo con ambos pisos 234 → 234. Reducción FALLIDA. Examen formal NO EJECUTADO. Ver prueba_ampliacion_giros_hexagono/RESULTADO.md. Ronda de alcance por paso terminada (Codex, 2026-12-06 23:43). [CÁLCULO] De 234 pasos cortos en los giros, 167 no alcanzan 5 px y 67 pueden alargarse por separado. El mínimo conjunto sigue en 234. Examen formal NO EJECUTADO. Ver prueba_alcance_giros_hexagono/RESULTADO.md. Ronda de malla de 16 divisiones terminada (Codex, 2026-12-06 23:52). [CÁLCULO] Mínimo 234 → 227; pasos limitados 167 → 140. [MEDIDO] Ocho criterios de validación cumplidos y juez fijo en 54,72 %. Examen formal propuesto, NO EJECUTADO. Ver prueba_malla_giros_hexagono/RESULTADO.md. Ronda de 32 divisiones terminada (Codex, 2026-12-07 00:00). [CÁLCULO] Mínimo 227 → 223 y pasos limitados 140 → 133. [MEDIDO] Ocho criterios frente a 16 y al control, juez fijo 54,72 % y lectura a ciegas 20 de 24. Variante propuesta para examen formal, NO EJECUTADO. Ver prueba_malla_giros_hexagono_32/RESULTADO.md. Ronda de dos vecinos por lado terminada (Codex, 2026-12-07 00:07). [CÁLCULO] Mínimo 223 → 219 y pasos limitados 133 → 129. [MEDIDO] Ocho condiciones de validación, juez fijo 54,72 % y lectura a ciegas 10 de 24. Variante propuesta para examen formal, NO EJECUTADO. Ver prueba_malla_giros_hexagono_dos_vecinos/RESULTADO.md. Ronda de puntos originales terminada (Codex, 2026-12-07 00:16). [CÁLCULO] Mínimo 219 → 218 y pasos limitados 129 → 123. [MEDIDO] Uno de 95 trazos mejoró y el juez fijo quedó en 54,72 %. La reducción frente a dos vecinos quedó FALLIDA con el intervalo del 95 %. Dos vecinos sigue como propuesta para el examen formal, NO EJECUTADO. Ver prueba_vertices_originales_hexagono/RESULTADO.md. Ronda de retirada de un punto terminada (Codex, 2026-12-07 00:25). [MEDIDO] 219 de 563 → 186 de 530 pasos cortos en giros (38,90 % → 35,09 %). Cumplió las ocho condiciones de validación, con juez fijo en 54,72 % y lectura a ciegas 20 de 24. Propuesta actual para examen formal, NO EJECUTADO. Ver prueba_retirar_punto_hexagono/RESULTADO.md. Ronda del límite de 0,5 px terminada (Codex, 2026-12-07 00:33). [MEDIDO] 192 de 536 pasos cortos en giros (35,82 %), frente a 186 de 530 (35,09 %) sin límite. Recorte máximo 1,45 → 0,41 px y juez fijo 54,72 %. La retirada sin límite sigue siendo la propuesta para el examen formal, NO EJECUTADO. Ver prueba_limite_retiro_hexagono/RESULTADO.md. Ronda de los seis giros terminada (Codex, 2026-12-07 00:39). [MEDIDO] Giro neto 0° de cambio en los seis pares. El mayor doblez local bajó en cuatro y subió en dos. Juez fijo 54,72 %. Se mantiene la propuesta sin límite para el examen formal, NO EJECUTADO. Ver prueba_angulos_retiro_hexagono/RESULTADO.md. Ronda del doblez de 10 px terminada (Codex, 2026-12-07 00:47). [MEDIDO] 4 de 32 giros bajo el percentil 10 humano antes y después. Cambio pareado mediano +0,50°. Juez fijo 54,72 %. Se mantiene la retirada sin límite como propuesta para el examen formal, NO EJECUTADO. Ver prueba_doblez_hexagono_10px/RESULTADO.md. Ronda del frenado terminada (Codex, 2026-12-07 00:52). [MEDIDO] En 27 de 32 giros subió la velocidad relativa del centro. Cambio mediano +17,86 % y juez fijo 54,72 %. Examen formal NO EJECUTADO. Ver prueba_frenado_hexagono_10px/RESULTADO.md. Ronda de la marca de tiempo terminada (Codex, 2026-12-07 14:35). [MEDIDO] En 32 pares, el centro pasó de 85,62 % a 69,74 % de la velocidad de los lados, frente a 69,75 % antes de retirar el punto y 32,73 % en personas. Se mantuvo la reducción de pasos cortos de 38,90 % a 35,09 %. Cero proyecciones en extremos y juez fijo 54,72 %. Examen formal propuesto con la marca, NO EJECUTADO. Ver prueba_tiempo_virtual_hexagono/RESULTADO.md. Ronda de dibujo con marca terminada (Codex, 2026-12-07 14:41). [MEDIDO] En validación y CPU, 32 giros, 96 duraciones reproducidas y 2 193 puntos guardados intactos. Velocidad mediana del centro 85,62 % → 69,74 % con la marca virtual y pasos cortos 38,90 % → 35,09 %. Juez fijo 54,72 %. Examen formal propuesto, NO EJECUTADO. Ver prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md.
  - Necesita: T06.
  - Qué: lee los `RESULTADO.md` y las revisiones, escoge el nivel con peor naturalidad o la peor crítica y mejóralo (más datos, más entrenamiento, otra arquitectura, mejores negativos para el juez). Anota antes y después con números. Al terminar una ronda, deja esta tarea en `[ ]` otra vez para que se pueda repetir.
  - Primera idea (de T08 intento 4): repetir los exámenes de los niveles 1 (T06) y 2 (T07) grabando la mano con el piso de 5 px (`nivel_3_rasgos/examen_intento4/preparar.py`, función `grabar`), con la misma mano y personas de su mejor intento y juez reentrenado. En el nivel 3 eso bajó el juez de 74,2 % a 68,1 %.

- [x] T99 · Resumen para el usuario (hecha: Codex, 2026-12-01 04:49; resumen de la madrugada del 1 de diciembre en `bucle/RESUMEN.md`, con el resumen del 28 de noviembre como historial. Decisiones de la mañana ordenadas en `bucle/REVISAR_EN_LA_MANANA.md`.) (hazla cuando falten menos de 60 min para la hora tope o cuando no quede otra tarea) (cierre del 4 de diciembre: Codex, 2026-12-04 08:30. Actualizados RESUMEN.md y REVISAR_EN_LA_MANANA.md con T83–T85, lavandería T31 y el examen T11.) (actualización del cierre: Codex, 2026-12-04 08:49; incluye la ronda de la pausa final y la comprobación de enlaces.) (cierre del 6 de diciembre: Codex, 2026-12-06 06:54. Resumen de T11 en validación, tres láminas revisadas y enlaces comprobados.) (cierre del 7 de diciembre: Codex, 2026-12-07 04:26. Resumen de los giros del hexágono, tres láminas revisadas y 18 enlaces comprobados.) (cierre de la tarde del 7 de diciembre: Codex, 2026-12-07 15:08. RESUMEN.md y REVISAR_EN_LA_MANANA.md actualizados con la recuperación del frenado y la decisión sobre el examen.)
  - Carpeta: `bucle/`. Necesita: nada.
  - Qué: en `RESUMEN.md`, en español sencillo, lo que se logró por nivel, con números y las imágenes que hay que abrir (las mejores primero), lo que no salió y lo que propones después. Ordena `REVISAR_EN_LA_MANANA.md` (lo más importante arriba).
  - Hecho cuando: existe `RESUMEN.md`.
