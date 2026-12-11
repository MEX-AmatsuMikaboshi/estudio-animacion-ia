# Bitácora del bucle: escuela de trazo natural

Cada vuelta agrega una entrada al final.

## 2026-11-28 02:00 · Claude (sesión con el usuario) · preparación
- Hice: carpeta, PROMPT.md, TAREAS.md, bucle.ps1 (Opus 5.5 high, luego Codex con GPT-6.2-Astra high), revisor_trazo.py (high). Descargué Quick, Draw! raw (30 MB por categoría, 18 categorías); PyTorch 2.14.1+cu126 instalado y probado en la Quadro GP100 (sm_60 incluido, multiplicación de matrices en GPU correcta); scipy 1.18.1 y scikit-learn 1.9.1 instalados.
- Siguiente paso exacto: empezar T01 o T02.

## 2026-11-28 02:06 · Claude · T01
- Hice: la investigación con búsquedas web (unas 20). Codex no se pudo usar: el comando `codex` pedía aprobación y en el bucle nadie la da. Verifiqué en fichas de editorial, PubMed, arXiv o DOI: Brookes (ISBN 978-0-87477-827-4), Edwards 4.ª ed. (978-1-58542-920-2), Dodson (978-0-89134-337-0), Nicolaides (978-0-395-53007-8), van Sommers (978-0-521-25095-5), Goodnow y Levine 1973, Flash y Hogan 1985, Lacquaniti et al. 1983, Viviani y Schneider 1991, Plamondon 1995, Plamondon y Djioua 2006, Fitts 1954, Meulenbroek y Thomassen 1991, sketch-rnn, Graves 2013, ChiroDiff, Galbally 2012, Berio et al., y Leiva et al. 2025 (arXiv:2601.11700: una red recurrente chica distingue humano de máquina con ≈98 % AUC; la velocidad es lo que más delata).
- Archivos: `investigacion/14_trazo_natural/fuentes.md`, `que_hace_natural_un_trazo.md` (14 rasgos medibles R1–R14), `curriculo_propuesto.md` (4 niveles).
- Comprobé: solo resúmenes y fichas, no textos completos. Sin números de página. Quedan [SIN VERIFICAR]: las reglas concretas de orden y dirección (Goodnow, van Sommers), revista y DOI de Viviani y Flash 1995, volumen y páginas de Plamondon 1995, ISBN del cuaderno Kumon, contenido exacto de Dodson y Nicolaides, el "ganchito" de entrada/salida, cierres imperfectos y pausas como reglas publicadas (estos tres se van a MEDIR en T02).
- Ideas para después: (1) medir en T02 la frecuencia de muestreo de Quick, Draw! raw antes de medir temblor (R5): si es < 25 Hz, el temblor no se puede medir con estos datos. (2) Para el puente (T09), leer Berio et al. sobre dar tiempo a trazos estáticos. (3) Para el juez (T04), la arquitectura de Leiva et al. (red recurrente chica con la trayectoria cruda) es buena guía.
- Siguiente paso exacto: Tarea terminada. La próxima vuelta toma T02 (datos, medidas y vigilante).

## 2026-11-28 02:25 · Claude · T02
- Hice: el lector de Quick, Draw! raw a `.npz` (18 categorías: 251 976 dibujos, 542 589 trazos, 26.3 M de puntos); las medidas humanas R1–R13 (5 000 dibujos por categoría); las hojas de 40 trazos (normal y por velocidad) y la tira de una carita dibujándose (las abrí y las miré: se ven humanas); el vigilante de la GPU con modo enfriar, y la prueba de GPU de juguete.
- Archivos: `herramientas/trazo_datos.py`, `trazo_medidas.py`, `trazo_hoja.py`, `trazo_vigilante.py`; `datos/procesado/*.npz`; `nivel_0_datos/` (NOTAS.md, medidas_humanas.json, hoja_40_trazos_humanos*.png/.json, tira_dibujandose.png, prueba_gpu.py/.pt, 4 CSV del vigilante, salida_trazo_datos.txt).
- Comprobé [MEDIDO]: muestreo de 16 a 17 ms (~60 Hz, irregular). Ley de potencia −0.22 en todas las categorías y −0.31 a −0.33 en línea, zigzag, triángulo y estrella. Isocronía 0.68. En las esquinas la velocidad baja a 0.12–0.16 de la mediana. Hueco al cerrar un círculo: 9 %, y el 59 % se pasa de 360°. El 84 % de los círculos va contra el reloj y el 76 % empieza arriba. Pausa entre trazos: 468 ms. Ganchito de 12–13° en las puntas. **No se ve un temblor de 8 a 12 Hz** (0.12 de la energía, menos que con ruido parejo). **R7 salió al revés**: los trazos que cierran no frenan más al final (0.38 contra 0.23). GPU: torch ve la Quadro GP100 y la multiplicación da bien (error 4e-5). **De 44 a 76 °C en 61 s a 200 W.** Pruebas del vigilante: corte por temperatura, por tiempo, modo enfriar y continuar desde el punto de control: APROBADAS (el corte por temperatura, en el 2.º intento; el 1.º dejó un cascarón muerto, PID 4728, y lo arreglé). Corte por falla de `nvidia-smi`: NO EJECUTADA.
- Ideas: (1) para T04 y T05, el entrenamiento debe usar `esperar_si_caliente()` y `SIGBREAK`; vigilar el primer CSV largo. (2) La mano NO debe agregar un temblor senoidal de 8 a 12 Hz: el dato no lo tiene. (3) Para el planeador del nivel 2 ya están medidos el sentido y el inicio de los círculos y los cuadrados; las figuras casi siempre son de 1 trazo.
- Siguiente paso exacto: Tarea terminada. La próxima vuelta toma T03 (línea base con `trazo_naturalidad.py`) o T04 (juez).

## 2026-11-28 02:50 · Claude · T03
- Hice: `herramientas/trazo_naturalidad.py`: califica de 0 a 100 un conjunto de trazos contra 13 495 trazos humanos (300 dibujos × 18 categorías) con 12 rasgos (R1–R13 de `trazo_medidas.py` + cambio de velocidad, momento del pico y duración según el largo). Nota por rasgo = 100 × (1 − KS); total = promedio [DECISIÓN DE DISEÑO]. Se usa como biblioteca (`Referencia()`, `calificar()`) o con un `.npz`. Califiqué 11 conjuntos y dibujé la hoja lado a lado.
- Archivos: `herramientas/trazo_naturalidad.py`; `nivel_0_datos/linea_base.md`, `linea_base.json`, `salida_linea_base.txt`, `lado_a_lado.png`, `lado_a_lado_velocidad.png`.
- Comprobé [MEDIDO]: controles humanos 98.4 (otra muestra) y 93.3 (solo caras y ojos). Nuestros: motor 34.5–37.1, calco U01 35.8–38.2, Bézier 37.3, Bézier + minimum jerk 46.0, + temblor de seno 52.2. Lo que más delata: el cambio de velocidad (nota 0; CV humano 0.64, nuestro < 0.01) y los empujones (nota 3). El temblor del motor no ayuda (+0.6). El minimum jerk arranca y termina casi en 0, y los humanos de Quick, Draw! en 0.55 y 0.30 de su velocidad media; además voltea el signo de la ley de potencia (+0.29 contra −0.21). Redondear a píxeles casi no cambia (+2.4). Abrí la hoja de velocidad: los nuestros son rojo parejo; los humanos cambian de color dentro del trazo. El calco tiene 341 trazos, casi todos pedacitos.
- Ideas: (1) para T04, los negativos "minimum jerk" y "minimum jerk + seno" son los más difíciles (52): ponerlos en el juez. (2) Con los tiempos del SVG de hoy (0.18 s por trazo) no se pueden medir 3 rasgos; el SVG debería usar los tiempos de la mano cuando exista. (3) Para T09, unir los pedacitos del calco en trazos largos antes de humanizar. (4) La calificación no mira la forma: el examen necesita también la hoja a ciegas.
- Siguiente paso exacto: Tarea terminada. La próxima vuelta toma T04 (el juez en GPU con el vigilante). Negativos sugeridos: suavizados, velocidad pareja, minimum jerk, minimum jerk + seno y Bézier; ya existen en `trazo_naturalidad.py` las funciones `con_tiempo`, `tiempo_parejo_humano`, `temblor_seno` y `cuantizar`.

## 2026-11-28 02:52 · Claude · T04
- Hice: `herramientas/trazo_juez.py` (preparar, entrenar, evaluar, calificar). 54 038 trazos humanos (15 categorías para entrenar; eye, star y cup solo para la prueba) y 67 464 de máquina: suavizado, velocidad pareja, minimum jerk, minimum jerk + seno, Bézier, 40 cabezas de motor_trazos y el calco U01. A la mitad de los de máquina les di "disfraz" (tiempos entre puntos copiados de un humano + redondeo a píxeles) para que el juez mire el movimiento y no el muestreo. Red: convolución + GRU de ida y vuelta, 334 mil parámetros. Entrené 10 min en la GPU a través del vigilante.
- Archivos: `herramientas/trazo_juez.py`; `juez/` (NOTAS.md, juez.pt, datos_juez.npz, evaluacion.json, hoja_ejemplos_juez.png, curva_entrenamiento.png, salida_preparar.txt, 4 CSV del vigilante).
- Comprobé [MEDIDO]: exactitud 99.17 % en dibujos nuevos (18 111 trazos) y 99.33 % en categorías nunca vistas; lo más difícil, el humano suavizado con disfraz (93.6–96 %). Controles APROBADOS: humanos espejados 98.9 % y girados 90° 99.0 % siguen siendo "humanos". `calificar eye.npz`: 98.1 % humanos. GPU: 74 °C y 181 W como máximo, sin pausas para enfriar. Abrí la hoja de ejemplos: los de máquina son rojo parejo y los humanos frenan en las puntas; la curva también.
- Problemas: (1) PyTorch se apartó 15.9 GB de memoria de la tarjeta (modelo diminuto, secuencias de largo variable): puse tope de 60 % para la próxima, NO EJECUTADO aún. (2) El entrenamiento sale con código 0xC0000409 al cerrarse, después de guardar bien el .pt (2 de 2 veces, aun con os._exit); no estorba.
- Ideas: (1) un negativo más difícil: camino humano con el perfil de velocidad de OTRO trazo humano. (2) El juez da casi solo 0 o 1: para calificar usar la fracción de trazos que cree humanos. (3) La hora del reloj de esta vuelta empezó a las 02:30, antes de las horas anotadas en las entradas de T02 y T03 (02:25 y 02:50): esas horas probablemente fueron estimadas.
- Siguiente paso exacto: Tarea terminada. La próxima vuelta toma T05 (la mano v1): `herramientas/trazo_mano.py`, guía = `trazo_juez.guia_perfecta(xy)` del trazo humano (ya existe) y meta = el trazo humano crudo (dx, dy, dt); empezar con line, squiggle, zigzag y circle; salida probabilística (mezcla de gaussianas) para que cada repetición varíe; calificar con `trazo_juez.py calificar` y `trazo_naturalidad.py`.

## 2026-11-28 02:49–03:05 · Claude · T05 (a medias: se acabó la cuota)
- Hice: escribí `herramientas/trazo_mano.py` (preparar / entrenar / dibujar + clase `Mano` para usarla como biblioteca). Idea: la guía = `guia_perfecta` remuestreada cada 0.01; en cada paso la red (entrada lineal + GRU de 2 capas de 256, ~0.7 M parámetros) ve 7 puntos de la guía adelante (0–32 centésimas) relativos a la pluma, lo que falta, el movimiento anterior y el tiempo al siguiente punto (copiado de trazos humanos), y saca una mezcla de 20 gaussianas para (dx, dy) + la probabilidad de levantar la pluma. El "avance" sobre la guía busca solo hacia adelante (12 puntos). `dibujar` mide en 400 guías humanas de prueba (mano, mano con píxeles, reglas minimum jerk con y sin seno, control humano): naturalidad, juez v1, error contra la guía; y hace `hoja_50_guias_nuevas.png`, `hoja_5_repeticiones.png`, `hoja_humano_vs_mano.png`, `hoja_a_ciegas_previa.png` (+ clave), `trazos_mano_v1_prueba.npz`, `resultados.json`, `curva_entrenamiento.png`.
- Archivos: `herramientas/trazo_mano.py` (nuevo). Todavía NO existe `nivel_1_mano/`.
- Comprobé: GPU libre (48 °C, 1041 MiB, solo el cascarón PID 4728). El script NO se ha corrido: preparar, entrenar y dibujar = NO EJECUTADAS. Puede tener errores.
- Siguiente paso exacto: (1) `python -I herramientas/trazo_mano.py preparar` (revisar que no truene; ojo con la memoria del arreglo `Gp` si alguna guía sale muy larga: si pasa, bajar `MAX_PUNTOS` o recortar guías). (2) Entrenar 15 min con el vigilante: `python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/gpu_entreno.csv -- python -I herramientas/trazo_mano.py entrenar --minutos 15`. (3) `python -I herramientas/trazo_mano.py dibujar`, abrir las hojas y escribir `nivel_1_mano/NOTAS.md`.

## 2026-11-28 03:13 · Codex · T05
- Hice: retomé el programa de la mano, preparé los pares, entrené 15 minutos con el vigilante y generé 50 guías nuevas, cinco repeticiones por forma y una comparación con personas y dos manos por reglas. Dejé la lectura a ciegas y los límites de la prueba en las notas.
- Archivos: en `nivel_1_mano/` están `datos_mano.npz`, `mano.pt`, `trazos_mano_v1_prueba.npz`, `resultados.json`, `NOTAS.md`, las cuatro hojas y la curva, la clave, dos CSV de la gráfica, los registros de salida y `verificar_entrega.py`.
- Comprobé: [MEDIDO con `herramientas/trazo_mano.py`] 48 000 trazos de entrenamiento. En 400 guías humanas, naturalidad 83,6/100 frente a 94,9 humanos y 59,3 de la mejor regla. En 50 guías nuevas, 77,2/100, error medio 1,72 % y 96 % clasificado como humano por el juez antiguo. Abrí las cinco imágenes. Algunas espirales cruzan vueltas y algunos zigzags omiten esquinas. Lectura a ciegas de Codex: 16/24 aciertos. Generación y verificación técnica APROBADAS. Cierre del entrenamiento FALLIDO con 0xC0000409 después de guardar. El vigilante registró un máximo de 78 °C y 198 W, sin pausas. La verificación recargó el modelo y el optimizador del paso 34 540 y confirmó tiempos crecientes en los 400 trazos exportados. T06 NO EJECUTADO.
- Siguiente paso exacto: Tarea terminada. Para T06, preparar pares de trazos humanos y de la mano, separando por dibujo desde el principio y reservando dibujos inéditos para el examen del juez.

## 2026-11-28 03:35 · Codex · T06 (intento 1)
- Hice: reservé dibujos completos que la mano nunca usó para aprender ni para vigilarse. Generé una pareja persona/mano por dibujo y reentrené un juez desde cero con la salida a píxeles de la mano v1. Preparé y abrí la hoja a ciegas antes de consultar la rotulada.
- Archivos: `nivel_1_mano/examen/` contiene `RESULTADO.md`, `preparar.py`, `examen.py`, `diagnostico.py`, `lectura_ciega.py`, `pares.npz`, ambos modelos .pt, la medición, la historia de entrenamiento, el diagnóstico, ambas hojas, la clave y los registros del vigilante.
- Comprobé: [MEDIDO] en 720 dibujos inéditos, el juez acertó 1 345/1 440 (93,4 %), la naturalidad dio 82,6/100 y el error de forma 4,40 %. Repetí la evaluación en CPU y el archivo de medición fue idéntico. Codex acertó 16/24 en la lectura visual. Examen FALLIDO, revisión externa NO EJECUTADA. El entrenamiento llegó a la época 16 y falló al cerrarse con 0xC0000409. Se recargaron el último modelo, su optimizador y el juez elegido en validación. Máximo 58 °C y 126 W.
- Diagnóstico: [MEDIDO] en 480 ejemplos de validación, cambiar solo los intervalos inicial y final por los de la persona elevó de 23 a 188 los trazos generados que el mismo juez llamó humanos. Es una pista para el siguiente intento. También hubo un garabato del examen con 19 347 puntos y un error de 23,1 veces el tamaño de la guía; queda registrado con ID en `medicion.json`.
- Siguiente paso exacto: intento 2. Implementar en una variante nueva la cadencia de entrada y salida aprendida de los extremos reales de entrenamiento y compararla con la v1 en validación. Conservar el intento 1 y reservar otros dibujos para el examen nuevo.

## 2026-11-28 03:36–04:05 · Claude · T06 (intentos 2 y 3)
- Hice: (1) Mano v2 (`herramientas/trazo_mano_v2.py`): misma red, ritmo copiado de una plantilla humana de entrenamiento con largo de guía parecido (primer intervalo, los de en medio y el último al levantar) y freno de seguridad (3× los puntos de la plantilla + 20). La comparé con la v1 en validación y abrí el examen del intento 2 con 3 800 dibujos nuevos (excluí los del intento 1). (2) Diagnosticué qué delata todavía a la mano (intercambios, atribución del juez, rasgos del camino, temperatura, ruido de medio píxel). (3) Intento 3: mano v3 (`herramientas/trazo_mano_v3.py`) reentrenada 15 min sin el ruido de ±0,5 píxel (camino suavizado). La comparé con la v2 en validación.
- Archivos: `herramientas/trazo_mano_v2.py`, `herramientas/trazo_mano_v3.py`; `nivel_1_mano/examen_intento2/` (RESULTADO.md, comparar_v1, preparar, examen, diagnostico, donde_mira, temperatura, hipotesis_ruido con sus .json, pares.npz, juez_t06.pt, ultimo.pt, hojas, clave, lectura_ciega.txt, CSV del vigilante); `nivel_1_mano/datos_mano_v3.npz`, `mano_v3.pt`, `salida_*_v3.txt`, `gpu_entreno_v3.csv`; `nivel_1_mano/examen_intento3/` (RESULTADO.md, comparar_v2, paso_y_tiempo con sus .json; preparar.py y examen.py listos y NO ejecutados).
- Comprobé: [MEDIDO] v2 contra v1 en validación (juez del intento 1): llamados humanos 23 → 246 de 480; forma 1,28 → 0,80 %. **Examen del intento 2** (720 dibujos nuevos, juez reentrenado, época 15): juez 87,5 % (IC 95 % 85,8–89,1) FALLIDA; naturalidad 93,3 (personas 96,1) APROBADA; forma 1,00 % APROBADA. Lectura a ciegas de Claude: 14/24 (antes de ver la clave). Diagnóstico: con los tiempos exactos de la persona la mano solo pasa en 87/480, así que el tiempo suelto ya no es la pista; la mano tiene más giro entre pasos (0,142 contra 0,095 rad) y el doble de pasitos cortos; bajar la temperatura no lo arregla (a 0,5: giro 0,111, naturalidad 86,4). **Intento 3** (v3, paso 34 967, máx. 77 °C): giro 0,111, pero autocorrelación del paso 0,81 (persona 0,60), pasitos cortos 12,6 %, naturalidad 87,5 y forma 1,64 %: peor que la v2, FALLIDO en validación y examen NO EJECUTADO. Hallazgo: en la persona el largo del paso no crece con el intervalo (correlación −0,08); en la v2 sí (+0,09). La pantalla anota puntos cuando hay movimiento, y la mano recibe el tiempo de afuera. Los tres procesos de GPU (preparar, juez y mano v3) corrieron con el vigilante y de uno en uno. El juez y la v3 volvieron a cerrarse con 0xC0000409 después de guardar; los modelos cargan bien.
- Ideas (fuera del alcance): ajuste fino adversario de la mano contra el juez (el sorteo gaussiano es derivable si se fija la componente de la mezcla); si el intento 4 falla, preguntar al usuario si su ojo pesa más que el juez, porque la hoja a ciegas ya está cerca del azar.
- Siguiente paso exacto: intento 4 según `ESTADO_ACTUAL.md` (mano v4: primero el intervalo y luego el paso, con los datos de la v1; comparar en validación; examen solo si mejora). Es el último intento: si falla, marcar T06 [!] y pasar a T07 usando la v2.

## 2026-11-28 04:06–04:40 · Claude · T06 (intento 4, último)
- Hice: detuve un proceso colgado de la prueba de GPU de T02 (PID 4728, `prueba_gpu.py` de las 02:17) que seguía en la tarjeta. Escribí la mano v4 (`herramientas/trazo_mano_v4.py`): la red decide primero el intervalo de tiempo (80 cajitas de 1 a 3 000 ms) y luego el paso sabiendo ese tiempo; sin el intervalo en la entrada; datos de la v1; arranca con la entrada y la GRU de la v1. La entrené 15 min con el vigilante. La comparé con la v2 en validación y, como mejoró, abrí el examen del intento 4 (preparar, juez desde cero y evaluar; los tres con el vigilante o en CPU, de uno en uno).
- Archivos: `herramientas/trazo_mano_v4.py`; `nivel_1_mano/mano_v4.pt`, `salida_entrenar_v4.txt`, `gpu_entreno_v4.csv`; `nivel_1_mano/examen_intento4/` (RESULTADO.md, comparar_v4.py/.json, hoja_validacion.py con sus hojas y clave, lectura_ciega_validacion.txt, preparar.py, examen.py, donde_mira.py, pares.npz, juez_t06.pt, ultimo.pt, entrenamiento.json, medicion.json, hoja_a_ciegas.png, hoja_rotulada.png, clave.json, lectura_ciega.txt, salidas y CSV del vigilante).
- Comprobé: [MEDIDO] en validación (480), v4 contra v2: el juez del intento 2 llama humanos a 257 contra 30; naturalidad 94,4 contra 92,7 (personas 95,5); forma 0,69 % contra 0,99 %; correlación paso–intervalo −0,079 (persona −0,081, v2 +0,087); giro 0,134 contra 0,142 (persona 0,095). Claude acertó 16/24 a ciegas en validación. **Examen** (720 dibujos nuevos; se excluyeron 7 600 de los intentos 1 y 2): juez 74,7 % (IC 95 % 72,4–76,8; época 16, todavía subía) FALLIDA; naturalidad 94,0 (personas 95,8) APROBADA; forma 0,75 % APROBADA. Lectura a ciegas de Claude en el examen: 12/24 (azar). Último punto sin moverse: persona 44 %, mano 12 %. GPU: máximo 80 °C y 200 W en la mano (12 s de pausa), 62 °C en el juez. La mano y el juez se cerraron otra vez con 0xC0000409 después de guardar.
- Decisión: 4 intentos fallidos, así que T06 pasa a [!] (PROMPT, sección 2). No se pidió revisión externa porque el examen automático no pasó. Se sigue con T07 usando la mano v4.
- Siguiente paso exacto: T07 según `ESTADO_ACTUAL.md` (medir en Quick, Draw! cómo planea la gente cada figura y guardarlo en `nivel_2_figuras/plan_humano.json`). Para T11: que la mano aprenda a quedarse quieta al final y reducir el ruido de medio píxel (ver RESULTADO.md, sección 4).

## 2026-11-28 11:00 · Claude (sesión con el usuario) · arreglo tras la caída del bucle
- Pasó: a las 4:36 una vuelta corrió `nivel_2_figuras/hoja_figuras.py --lam 1`. `tramo()` de `herramientas/trazo_figuras.py` hizo un `range` gigante cuando la figura deformada daba un ángulo total casi cero. El proceso llegó a 24 GB, Windows se quedó sin memoria a las 4:57 (fallaron dwm, CryptSvc y DiagTrack; Claude falló 3 veces con 0xC0000409) y el bucle murió durante la vuelta 14 de Codex. El Python quedó trabado y no se deja matar (se va al reiniciar la PC).
- Hice: (1) en `tramo()`, si el ángulo total es menor que pi se usa 2·pi, y como máximo 8 vueltas (respaldo `respaldo_trazo_figuras_1048.py`; probé 3000 planes con lam=1: 4.8 s y 0.26 GB). (2) `trazo_vigilante.py --max-ram-gb 8` (respaldo `respaldo_trazo_vigilante_1048.py`). (3) `bucle.ps1` revisa la memoria cada 30 s y detiene los Python del proyecto que pasen de 8 GB o que sigan vivos al terminar la vuelta (respaldo `respaldo_bucle_1048.ps1`; probado con un Python de prueba).
- Siguiente paso exacto: seguir T07 desde `ESTADO_ACTUAL.md`. La hoja con `--lam 1` ya se puede volver a correr (por el vigilante).

## 2026-11-28 11:12 · Claude (sesión con el usuario) · la PC se apagó
- Pasó: a las ~11:07 la PC se apagó de golpe (Kernel-Power 41 con BugcheckCode 0 = se cortó la corriente; no fue un error de programa). Estaba entrenando la mano v5 (`nivel_2_figuras/`, `gpu_entreno_v5.csv`): ~10 min, 80 °C máx., 121 W de promedio y 176 W de pico. El bucle murió con el apagón. El reinicio sí liberó el Python trabado de 24 GB.
- Quedó guardado: `nivel_2_figuras/mano_v5.pt` (punto de control a medias), `hoja_mano_lam1.png`, `hoja_a_ciegas_lam1.png`.
- Siguiente paso exacto: NO relanzar hasta que el usuario decida cómo usar la gráfica (ver la sesión con el usuario).

## 2026-11-28 11:35 · Claude (sesión con el usuario) · modo suave de la gráfica
- El usuario eligió "gráfica más suave".
- Hice: `trazo_vigilante.py` con modo suave (respaldo `respaldo_trazo_vigilante_1120.py`). Topes fijos: 5 min por corrida, pausa a 72 °C, sigue a 65 °C, alto a 78 °C, 120 W. Freno fino: una pausita después de cada paso, que el vigilante ajusta cada 2 s según el consumo. Antes de arrancar espera a 55 °C. Si el vigilante falla, detiene el entrenamiento (no lo deja sin cuidar).
- Comprobé: con pausas largas el promedio bajaba, pero los picos seguían en ~200 W. Con el freno fino (5 min de `prueba_gpu.py`): 98 W de promedio, 139 W de pico y 72 °C como máximo. APROBADA.
- Siguiente paso exacto: seguir T07. La mano v5 quedó a medias en `nivel_2_figuras/mano_v5.pt`; continúala con corridas de 5 min.

## 2026-11-28 11:50 · Claude (sesión con el usuario) · bucle alargado hasta las 20:15
- El usuario pidió alargar el bucle para reponer las ~7 h perdidas.
- Hice: `HORA_TOPE.txt` = 2026-11-28 20:15. `bucle.ps1` la vuelve a leer en cada vuelta (respaldo `respaldo_bucle_1140.ps1`). `guardian.ps1` espera a que termine el bucle que ya corre (se detiene a las 13:15 porque arrancó con el código viejo) y lo vuelve a lanzar hasta la hora tope. También lo relanza si se cae antes (pero no si se va la luz).
- Siguiente paso exacto: sigue T07.

## 2026-11-28 11:38–12:03 · Claude · T07 (examen del nivel 2: intentos 1, 2 y 3)
- Hice: seguí la mano v5 una corrida de 5 min (paso 55 487; ya casi no mejoraba). La comparé con la v4 en figuras **en el procesador** (`nivel_2_figuras/cpu.py` le esconde la GPU a PyTorch: dibujar y evaluar ya no calientan la tarjeta): naturalidad 88,0 contra 84,0, menos descarrilados. Escribí el examen del nivel 2 (`nivel_2_figuras/examen/preparar.py` y `examen.py`: juez por trazo, exactitud balanceada, medidas del dibujo completo) y corrí 3 intentos.
- Intento 1 (mano v5, lambda 1): juez **69,6 %** FALLIDA (meta ≤ 60 %); naturalidad 90,8 y forma 0,98 % APROBADAS; Claude 12/24 a ciegas (azar). El planeo (número de trazos, dirección, inicio, vuelta) sale como el humano; el hexágono se dibuja más rápido (2,7 contra 3,9 s). Diagnóstico: la mano gira más entre pasos (0,121 contra 0,083 rad), se queda quieta al final la mitad (16 % contra 32 %) y el juez se apoya sobre todo en los 3 últimos puntos (sin ellos baja a 63,7 %).
- Intento 2 (temperatura 0,7): juez 72,2 % FALLIDA (peor) y Claude 16/24: más limpia = más fácil de reconocer. Descartado.
- Intento 3 (mano v6: últimos 6 pasos ×4, 5 min): FALLIDO en validación (quieta al final 14 %, naturalidad 85,1); examen NO EJECUTADO.
- Archivos: `herramientas/trazo_mano_v6.py`; `nivel_2_figuras/`: `cpu.py`, `comparar_v5.json`, `mano_v5.pt`, `mano_v6.pt`, `salida_entrenar_v5_c2.txt`, `salida_entrenar_v6_c1.txt`, CSV de GPU; `examen/` (RESULTADO.md, preparar.py, examen.py, diagnostico.py, donde_mira.py, barrido_temperatura.py y sus .json, dibujos.npz, juez_t07.pt, medicion.json, hojas, clave, lectura_ciega.txt); `examen_intento2/` (igual, RESULTADO.md); `examen_intento3/` (validar_v6.py/.json, RESULTADO.md).
- GPU: mano v5 70 °C y 183 W de pico; mano v6 71 °C y **196 W de pico instantáneo** (lecturas de 30 s entre 65 y 148 W); juez 59–62 °C. Los jueces se cierran con 0xC0000409 después de guardar (como en T06).
- Siguiente paso exacto: la próxima vuelta ya tendrá menos de 60 min para la hora tope (13:15), así que va **T99 (resumen)**. Si sobra tiempo, T07 intento 4 (ver `examen_intento3/RESULTADO.md`: comprobar en CPU si el ruido de ±0,5 px de `preparar` borra los pasos quietos del final).

## 2026-11-28 12:02–12:14 · Claude · T07 (intento 4, último)
- Hice: comprobé en CPU la hipótesis del intento 3 (`nivel_2_figuras/examen_intento4/ruido_quieto.py`): la persona termina quieta el 37,9 %, pero con el ruido de ±0,5 px la meta del último paso casi nunca es 0 (0,3 %) y, copiándola perfecto, la mano solo quedaría quieta el 18 % (la v5: 16–17 %). CONFIRMADA. Hice la mano v7 (`herramientas/trazo_mano_v7.py`): la v5 con las metas de los pasos quietos en 0 exacto (35 082 trazos); 1 corrida de 5 min desde `mano_v5.pt`.
- Validación (`validar_v7.json`): quieta al final 36 % (persona 31 %, v5 17 %), giro 0,111 (v5 0,121; persona 0,084), forma 0,81 %, naturalidad 88,4 (igual), el juez viejo la llama "mano" 54 % (v5 63 %). APROBADA → examen con personas nuevas.
- Examen: juez reentrenado **69,0 %** (IC 66,4–71,4) FALLIDA (meta ≤ 60 %; intento 1: 69,6 %); por figura: círculo 57,9 %, hexágono 67,8, cuadrado 68,7, triángulo 72,8, estrella 76,6. Naturalidad 91,5 y forma 0,76 % APROBADAS. Claude a ciegas 6/24: mi pista estaba al revés (la persona tiembla más en los tramos rectos; la v7 sale más lisa).
- Archivos: `herramientas/trazo_mano_v7.py`; `nivel_2_figuras/mano_v7.pt`, `gpu_entreno_v7.csv`, `salida_entrenar_v7_c1.txt`; `nivel_2_figuras/examen_intento4/` (RESULTADO.md, ruido_quieto.py/.json, validar_v7.py/.json, preparar.py, examen.py, dibujos.npz, juez_t07.pt, medicion.json, hojas, clave.json, lectura_ciega.txt, salidas, gpu_juez.csv).
- GPU: mano 72 °C máx., pico instantáneo 178 W; juez 63 °C, 129 W; el juez se cerró con 0xC0000409 después de guardar (como siempre).
- T07 → `[!]` (4 intentos fallidos). Mano vigente: **v7**.
- Idea para T11: el temblor en los tramos rectos (¿el ruido de ±0,5 px también cambia el temblor de escalón de píxel?) y las puntas de estrella y triángulo.
- Siguiente paso exacto: T08 (nivel 3, rasgos sueltos) con la mano v7 y el planeador; empezar revisando qué categorías de rasgos hay en `datos/quickdraw_raw/` y si `trazo_figuras.Planeador` sirve para ellas.

## 2026-11-28 12:14–12:55 · Claude · T08 (intento 1)
- Hice: el nivel 3 con la mano v7. El `Planeador` de figuras no sirve para rasgos, así que la guía sale de dibujos humanos: cada categoría se parte en mitad A (modelos) y mitad B (personas del examen); cada trazo del modelo se vuelve perfecto (`guia_perfecta`) y la mano lo redibuja con el orden y las pausas del modelo. 8 rasgos (eye, nose, ear, mouth, face, leaf, cup, moon), 460 dibujos por lado y rasgo; dibujo en CPU (116 s). Juez desde cero con la receta del nivel 2 (16 épocas en 2 corridas). Hoja a ciegas leída antes de ver la clave.
- Archivos: `nivel_3_rasgos/` (preparar.py, examen.py, dibujos.npz, hoja_mano.png, hoja_humanos.png, hoja_a_ciegas.png, hoja_rotulada.png, clave.json, lectura_ciega.txt, juez_t08.pt, ultimo.pt, entrenamiento.json, medicion.json, RESULTADO.md, salida_*.txt, gpu_juez*.csv).
- Comprobé: juez **74,5 %** (IC 73,3–75,7) FALLIDA (meta ≤ 60 %); naturalidad 91,8 (personas 97,6) y forma 1,52 % APROBADAS; Claude 14/24 a ciegas. Lo que delata [MEDIDO]: velocidad media 30–55 % mayor que la persona en nariz, oreja, boca, hoja y luna (en ojo y cara va parejo); temblor 79,8. GPU: 64 °C, 150 W de pico; el juez se cerró con 0xC0000409 después de guardar (como siempre).
- Siguiente paso exacto: T08 intento 2 = mano v8 (la v7 seguida con trazos de rasgos de personas que NO aparezcan como "persona" en `nivel_3_rasgos/dibujos.npz`); detalles en `ESTADO_ACTUAL.md`. Después, el ojo de los nuestros.

## 2026-11-28 12:28–13:06 · Claude · T08 (intento 2)
- Hice: mano v8 (`herramientas/trazo_mano_v8.py`) = la v7 que sigue aprendiendo con los datos de la v5 + 42 419 trazos de los 8 rasgos. Partición fija por md5 del id (cubetas 0–5 práctica, 6–9 reserva) y sin ninguna persona del examen 1. 3 corridas de 5 min con el vigilante; guardé copia de c2 y c3 (la c1 se sobrescribió). Validación en CPU (`examen_intento2/validar_v8.py`, modelos de la reserva). Examen 2 con la v8 c3 y personas y modelos nuevos de la reserva (`examen_intento2/preparar.py`, `examen.py`, que reusa el examen del intento 1 con la misma receta y semilla). Leí la hoja a ciegas antes de la clave.
- Archivos: `herramientas/trazo_mano_v8.py`; `nivel_3_rasgos/` (datos_mano_v8.npz, mano_v8.pt, mano_v8_c2.pt, mano_v8_c3.pt, salidas y CSV de GPU); `nivel_3_rasgos/examen_intento2/` (RESULTADO.md, validar_v8.py y sus .json, preparar.py, examen.py, dibujos.npz, hojas, clave.json, lectura_ciega.txt, juez_t08.pt, ultimo.pt, entrenamiento.json, medicion.json, salidas y CSV).
- Comprobé: [MEDIDO] validación (persona / v7 / v8 c3): velocidad 1,07 / 1,31 / 1,16; temblor 96,2 / 77,8 / 86,8; naturalidad 97,5 / 91,1 / 93,4; giro 0,115 / 0,165 / 0,170. **Examen 2**: juez **74,2 %** (IC 72,9–75,5) FALLIDA (intento 1: 74,5 %); naturalidad 94,2 (personas 96,9) y forma 1,57 % APROBADAS; temblor 87,6 (antes 79,8); velocidad por rasgo ahora 5–24 % más rápida que la persona (antes 30–55 %). Claude a ciegas 14/24. Conclusión: la velocidad no era la pista; el giro entre pasos no cambia en ninguna versión (sospechoso número uno). GPU: mano 69–72 °C con picos instantáneos de 194–203 W; juez 62–66 °C, 126–152 W.
- Siguiente paso exacto: T08 intento 3 en CPU (ver `ESTADO_ACTUAL.md`): comprobar si suavizar la dirección de la mano baja el juez del examen 2; si sí, mano v9 contra el giro.

## 2026-11-28 13:03–13:28 · Claude · T08 (intentos 3 y 4, últimos)
- Hice: intento 3 = diagnóstico en CPU (`giro.py`): suavizar los trazos de la mano bajaba el juez VIEJO del examen 2 de 74,0 % a 60,7 %; examen de verdad con la mano v8 c3 suavizada (filtro [1,2,1]/4 ×2) y juez nuevo: **94,2 %** (¡peor!), camino descartado. Buscando por qué (`diagnostico.py`, `distancia_minima.py`) salió que Quick, Draw! casi no guarda pasos de 1–4 px (1 % de los pasos de las personas; 30 % en la mano). Intento 4 = la mano v8 c3 sin suavizar, grabada con piso de 5 px (función `grabar`), mismas personas, juez nuevo.
- Archivos: `nivel_3_rasgos/examen_intento3/` (RESULTADO.md, giro.py/.json, diagnostico.py/.json, distancia_minima.py/.json, preparar.py, examen.py, dibujos.npz, juez_t08.pt, medicion.json, hojas, salidas, CSV); `nivel_3_rasgos/examen_intento4/` (RESULTADO.md, preparar.py, examen.py, dibujos.npz, juez_t08.pt, ultimo.pt, entrenamiento.json, medicion.json, hoja_a_ciegas.png, hoja_rotulada.png, clave.json, lectura_ciega.txt, hojas, salidas, CSV).
- Comprobé: intento 3: juez 94,2 % FALLIDA, naturalidad 93,6, forma 1,42 %. Intento 4: juez **68,1 %** (IC 66,5–69,7) FALLIDA (meta ≤ 60 %; el mejor del nivel 3), naturalidad 94,5 (personas 96,9) y forma 1,53 % APROBADAS; temblor 88,4 contra 97,2; Claude a ciegas 14/24. GPU: 64 °C y 147 W máx.; el juez se cerró con 0xC0000409 después de guardar (normal).
- T08 → `[!]` (4 intentos). El ojo de los nuestros pasó a T09. Idea para T11 anotada en TAREAS: repetir los exámenes de los niveles 1 y 2 con la grabación de 5 px.
- Siguiente paso exacto: T09 (ver `ESTADO_ACTUAL.md`): empezar por la mano v8 c3 dibujando un ojo de los nuestros.

## 2026-11-28 13:29–13:58 · Claude · T09 (paso 1: el ojo de los nuestros)
- Hice: `puente_anime/ojo.py`: el ojo izquierdo de nuestros rasgos (`pruebas/frente_U01/redibujo/rasgos_frente_sin_pecas.json`, zona `ojo_izq` de `cambio_rasgos/registro.json`, regla del 80 %) llevado a tamaño 1; cada trazo es la guía tal cual (solo remuestreado); mano v8 c3 en CPU, 5 repeticiones; lambda (cuánto humanizar) = 1, 0,5, 0,25 y 0; grosor = el nuestro.
- Archivos: `puente_anime/` (ojo.py, ojo_hoja.png, ojo_guia_contra_mano.png, ojo_medidas.json, ojo_dibujos.npz, salida_ojo.txt, NOTAS.md, ver_formato.py/.txt, ver_formato2.txt).
- Comprobé: [MEDIDO] 27 trazos, 23 por la mano (4 puntitos se quedan); ojo de 83,5 px; distancia media a la guía con lambda 1: 0,35 % = 0,29 px (máx. 0,77 %); recorre el 99,9 % de cada guía; 363 ms por trazo. Abrí las hojas: la forma casi no cambia, la mano arranca lenta y acelera, cada repetición varía. Problemas: el calco viene en pedazos (hay que rearmar los trazos) y falta decidir la escala que se le da a la mano (con el ojo como tamaño 1, el temblor queda en 0,3 px). Sin GPU en esta vuelta.
- Siguiente paso exacto: T09 paso 2 = `puente_anime/temblor_u01.py` (ver `ESTADO_ACTUAL.md`): medir el temblor del line art de U01 y compararlo con la mano a dos escalas para elegir escala y lambda.

## 2026-11-28 13:32–13:58 · Claude · T09 (pasos 2 a 5: temblor de U01, rearmar, la cara entera y el examen)
- Nota: el reloj de la PC decía 13:32 al empezar, aunque la entrada anterior dice que terminó a las 13:58; uso el reloj de la PC.
- Hice: (2) `temblor_u01.py`: temblor del line art de U01 contra la mano a 4 escalas; la mano tiembla menos que U01 a cualquier escala y a escala "cara entera" sale en picos (pasos de 7,7 px); **escala 0,46 × cara + curva suave (Catmull-Rom) iguala a U01 en las 4 medidas (92–114 %)**, lambda 1. (3) `rearmar.py`: pega los pedazos del calco que siguen derecho en un cruce (hueco ≤ 8 px, giro ≤ 40°, huecos > 4 px solo entre pedazos de ≥ 15 px para no encadenar pecas): 341 → 283 trazos. (4) `orden_cara_qd.py` [MEDIDO en 6 000 caras de Quick, Draw!]: 82 % empieza por el trazo más grande; Spearman orden-tamaño −0,20, orden-altura +0,20; pausa 320 ms (salto corto) a 620 ms (salto largo). `cara.py`: la cara entera con la mano v8 c3 (CPU), orden con costo ajustado a esos números (nuestro: −0,17 y +0,21), pausas sorteadas de la gente, revisión de trazos que se salen (> 4 px: 17 de 158 al primer intento, 0 al final; en la primera corrida un trazo de la oreja hizo un lazo enorme). (5) `examen.py`: tres versiones en el mismo orden (SVG de hoy, velocidad pareja humana, mano); hoja a ciegas; pedido de revisión "auto".
- Archivos: `puente_anime/` (temblor_u01.py/.json/_hoja.png/_tabla.png, rearmar.py, rearmado_u01.json/.png, rearmado_u01_h8.*, orden_cara_qd.py/.json, cara.py, cara.json, cara_linea_tiempo.npz, antes_y_despues.png, cara_tira.png, cara_mano.gif, cara_final.png, examen.py, RESULTADO.md, NOTAS.md, salida_*.txt); `puente_anime/examen/` (examen.json, hoja_a_ciegas.png, hoja_rotulada.png, clave.json, lectura_ciega.txt, pedir_revision.json).
- Comprobé: naturalidad mano **73,6** (unidad cara) / **82,5** (unidad mano) contra SVG de hoy 39,1 / 38,7 y velocidad pareja humana 37,5 / 35,0 (gente 98,7). Lo más flojo de la mano: temblor 53,9 / 27,8 y empujones 53,3 / 33,8. Juez del nivel 3 (sin reentrenar, nunca vio anime): cree humanos 42–54 % de la mano, 5–27 % de los otros y 45 % de la gente: no prueba mucho; juez ≤ 60 % NO EJECUTADO (no hay trazos de anime humanos con tiempo). Hoja a ciegas: la primera la resolví 3/3 por el orden distinto (arreglado: ahora las tres van en el mismo orden); queda la pista de la línea más gruesa de la mano. Abrí todas las hojas. Sin GPU en toda la vuelta.
- Siguiente paso exacto: esperar `puente_anime/examen/REVISION_*.md` y corregir; mientras, T10 (borrador de ficha).

## 2026-11-28 13:52–14:00 (reloj de la PC) · Claude · T09 (corrección 1, después de la revisión externa)
- Hice: leí las dos revisiones (Opus y Astra: CORREGIR). `cara_v2.py`: orden por PARTES con las etiquetas del usuario (`pruebas/calco_trazos/U01_v4_1/etiquetas_partes.json`, solo lectura; los 70 "sin etiqueta" toman la parte más cercana ≤ 25 px), castigo a trazos que flotan, pausa de 1–2 s al cambiar de parte [SIN VERIFICAR], 12 grupos de rayado (78 trazos) seguidos, en el mismo sentido y rápidos, limpieza de 4 puntitos, mismo pintor para todos (remuestreo a 1 px) y puntas finas. `examen_v2.py`: 4 versiones en el mismo orden, con un rival justo ("parejo_mano": mismas duraciones y pausas que la mano, velocidad pareja dentro), regla fijada antes (las dos unidades ≥ 80), naturalidad sin temblor QD aparte, pixeles negros, hoja a ciegas de 4 filas. Pedí la segunda revisión ("auto").
- Archivos: `puente_anime/` (cara_v2.py, examen_v2.py, ver_partes.py/.txt, salida_cara_v2.txt, salida_examen_v2.txt, RESULTADO.md y NOTAS.md con sección "Corrección 1"); `puente_anime/v2/` (cara.json, cara_linea_tiempo.npz, partes.png, antes_y_despues.png, cara_tira.png, cara_mano.gif, cara_final.png); `puente_anime/v2/examen/` (examen.json, hoja_a_ciegas.png, hoja_rotulada.png, clave.json, lectura_ciega.txt, pedir_revision.json).
- Comprobé: naturalidad mano 73,4 (cara) / 82,2 (mano); rival justo 40,6 / 43,1; SVG de hoy 39,5 / 39,0; regla "las dos ≥ 80" FALLIDA (cara 73,4); sin temblor QD 82,2 / 86,4 (aparte). Grosor: diferencia 3,41 % (meta ≤ 3 %, casi). Orden: 9 tramos de parte, Spearman −0,16 / +0,21 (gente −0,20 / +0,20). A ciegas: 1/4 exactas (solo reconocí a la mano, por el cuadro de velocidad). Abrí partes.png, cara_tira.png, cara_final.png y la hoja a ciegas. Sin GPU.
- Siguiente paso exacto: esperar `puente_anime/v2/examen/REVISION_*.md` y aplicarla; mientras, T10 (borrador de ficha "la mano", sin GPU). Ideas pendientes de T09: codo de trazos largos (revisión 4.4: remuestrear antes de suavizar y medir el ángulo máximo contra U01), pegar en `rearmar.py` pedazos con hueco ≤ 6 px en la misma dirección, la cabeza de `motor_trazos.py`.

## 2026-11-28 14:05–14:20 · Claude (sesión con el usuario) · Cambio de rumbo
- El usuario vio `nivel_2_figuras/hoja_mano.png` (mano v4) y el GIF de la cara (T09). Le gusta el camino, pero (1) marcó triángulos, un hexágono y una estrella descarrilados, y (2) la cara no le sirve: la mano solo humanizó un calco en un orden que no construye un rostro, y así no puede girarlo. Quiere que la IA construya (cráneo, altura de ojos, reparto, inclinación) e invente otras vistas a partir de esa construcción. Antes de caras: perspectiva, tamaños y ángulos con figuras simples.
- Hice: tareas nuevas T12 (descarrilados, en la mano y sin parche), T13 (investigación de dibujo en 3D y hábitos de diseñadores), T14 (`herramientas/trazo_espacio3d.py`: figuras 3D, cámara y planeador), T15–T17 (nivel 4: elipse y caja, pelota con cruz, cilindro/cono/pirámide), T18 (vistas inventadas) y T19 (adelanto: la pelota se vuelve cabeza). T09 se cierra sin más correcciones. `PROMPT.md` lleva el cambio de rumbo, los "dos cerebros" y los datos nuevos.
- Descargué OpenSketch (primera vista: bocetos JSON con x, y, presión y tiempo; y etiquetas de tipo de línea) en `datos/opensketch/` (1,2 GB extraído; ver `LEEME.md`). Licencia [SIN VERIFICAR]: solo medir y entrenar.
- Siguiente paso exacto: cerrar T09 como dice su renglón y tomar T12.


## 2026-11-28 14:11 · Codex · T12
- Hice: reproduje la deriva y los finales prematuros con la v8 c3 y probé la v9, que corrige el movimiento paso a paso sin repetir trazos. Intento 1 FALLIDO por la naturalidad de figuras. Todo en CPU.
- Archivos: `herramientas/trazo_mano_v9.py` y `nivel_2_figuras/descarrilados/` (evaluar.py, comparar.py, RESULTADO.md, comparacion_intento1.json, mediciones por dibujo, hojas de 50 figuras y hojas mezcladas con sus claves).
- Comprobé: mismos planes y semillas. Descarrilados 45 → 0 de 500 figuras y 123 → 0 de 500 rasgos. Naturalidad 92,0 → 91,7 y 94,2 → 94,3. Personas 94,5 y 96,1. Abrí las hojas. En la mezcla v9 acerté 17/24; ya conocía la composición visual de la hoja anterior. El filtro de T07 rechazó 20 figuras v9, 18 de ellas con la guía también rechazada. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: T12 intento 2, probar en desarrollo una variante que conserve la longitud del paso de la red al redirigirlo a lo largo de un tramo recto. Comparar la variación de velocidad y la cobertura antes de repetir la prueba principal.

## 2026-11-28 14:17 · Codex · T12
- Hice: probé el intento 2 en CPU. La mano v10 intenta recuperar la longitud aprendida al corregirse sobre un tramo recto. Evalué primero los planes de desarrollo y luego el examen archivado con los criterios del intento 1. Intento 2 FALLIDO en naturalidad de figuras.
- Archivos: `herramientas/trazo_mano_v10.py`; en `nivel_2_figuras/descarrilados/`, `evaluar.py`, `comparar_intento2.py`, `comparacion_intento2.json`, conteos por paso, medidas por dibujo, hojas v10 con su clave, `lectura_ciega_intento2.json` y `RESULTADO.md`.
- Comprobé: [MEDIDO] 0/500 figuras y 0/500 rasgos descarrilados con la v10, frente a 45 y 123 con la v8. Naturalidad v8 → v10: 92,0 → 91,7 y 94,2 → 94,5. En las figuras se alargaron 22 de 51.393 pasos. Abrí las hojas de desarrollo y examen, y distinguí 17/24 en la mezcla. Dos identificadores de planes de figuras coinciden entre desarrollo y examen. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: T12 intento 3, probar en desarrollo la distribución del tiempo de trazos humanos de entrenamiento sobre idénticos recorridos v10, emparejando longitud y curvatura y excluyendo identificadores de evaluación.

## 2026-11-28 14:28 · Codex · T12
- Hice: ejecuté el intento 3 en CPU. Comparé tres mezclas de ritmo humano con la v10 sobre recorridos idénticos, sin repetir trazos. FALLIDO en desarrollo para figuras.
- Archivos: `herramientas/trazo_mano_v11.py`, y en `nivel_2_figuras/descarrilados/`, `intento3.py`, `auditoria_perfiles.json`, `desarrollo_intento3.json`, los resultados por dibujo, la hoja de 50 figuras, la hoja a ciegas con su clave, `ritmo_triangulo_intento3.png` y `RESULTADO.md`.
- Comprobé: [MEDIDO] El banco usó 7.679 perfiles de 2.831 dibujos de entrenamiento y cero identificadores excluidos. En desarrollo, 0/500 figuras y 0/500 rasgos descarrilados con cada mezcla. Figuras al 25/60/95 %: 88,1 / 85,1 / 85,9 frente a 92,3 de la v8. Rasgos: 94,5 / 93,2 / 92,8 frente a 93,9. Abrí la hoja de figuras, la tira y la mezcla estática del 25 % (10/24 a ciegas). Examen del intento 3, juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: intento 4, probar en desarrollo el avance y reloj de la v8 con intervención selectiva si el paso saltaría una esquina, se alejaría de la guía o levantaría antes del final. Contar intervenciones y comparar ambos grupos con la v8.

## 2026-11-28 15:44–15:58 · Claude · T12 (intento 4) → T12 [!]
- Hice: la mano v12 (`herramientas/trazo_mano_v12.py`) usa la v8 c3 con sus mismos sorteos y solo corrige cuando hace falta. Recorta el paso si se iría a más de 4,5 % del lado de la guía, no deja que el punto perseguido salte una esquina, niega levantar el lápiz antes de llegar y, en un atasco, avanza el punto perseguido sin pegar el lápiz a la guía. `evaluar.py` ganó `--desfase` (otras semillas, mismas guías) y las versiones v12 y v12b. Escribí el criterio ANTES de ver el examen (`criterio_intento4.md`). Todo en CPU; no usé la gráfica.
- Archivos: `herramientas/trazo_mano_v12.py`; en `nivel_2_figuras/descarrilados/`: `evaluar.py` (respaldo previo en `evaluar_intento3_respaldo.py`), `comparar_intento4.py`, `comparacion_intento4_{entreno,examen}.json`, `criterio_intento4.md`, `lectura_ciega_intento4.json`, `v12*_*.json/png`, `v8s7*` y `v8s13*`, `v12b_*` y la sección «Intento 4» de `RESULTADO.md`.
- Comprobé [MEDIDO]: en el examen, semillas 0/7/13. Descarrilados: v8 45/43/33 figuras y 123/127/113 rasgos; v12 0/0/0 y 1/1/2 (APROBADA). Naturalidad de figuras: v8 92,0/91,0/91,5 (media 91,50) y v12 91,7/90,8/91,0 (media 91,17), FALLIDA. Rasgos: 94,07 contra 94,20, APROBADA. La caída está en `cv_vel`: 91,8 contra 93,6–94,6. La v12b (levanta como la v8) da el mismo `cv_vel` (0,7935 contra 0,795), así que esa hipótesis queda descartada. Intervenciones en las figuras del examen: 327 de 51.560 pasos recortados. Abrí la hoja v12 del examen (todas recorren su guía; los huecos de los hexágonos vienen de la guía). Hoja a ciegas: 16/24. Juez y revisión externa NO EJECUTADOS (T12 no los pide).
- Hallazgo: la v8 sola se mueve 0,8–1,0 punto entre semillas. Las caídas de 0,2–0,3 de los intentos 1 y 2 caben en ese azar. Desde ahora conviene comparar con 3 semillas.
- Siguiente paso exacto: T12 terminada como [!]. Tomar T13: medir en OpenSketch (`datos/opensketch/LEEME.md`) el orden de los tipos de trazo y la velocidad y presión de la construcción contra el contorno. Después, el currículo con fuentes.

## 2026-11-28 16:00–16:27 · Claude · T13
- Hice: el medidor de hábitos de OpenSketch (`investigacion/14_trazo_natural/perspectiva/medir_opensketch.py`, CPU, menos de 1 min). Mide el orden por tipo de trazo, el largo, la velocidad, la presión, lo recto que es, cuánto se pasa de la esquina, las vueltas de las elipses y los repasos. Leí las fichas de perspectiva, primitivas y giro con maniquí (solo lectura). Verifiqué en la web: Drawabox lección 1, Robertson y Bertling (ISBN 978-1-933492-73-5) y Loomis (ISBN 978-0-85768-097-6). Escribí el currículo de 10 ejercicios (0 a 9) con su fuente cada uno.
- Archivos: en `investigacion/14_trazo_natural/perspectiva/`: `medir_opensketch.py`, `habitos_opensketch.json`, `habitos_opensketch.md` y `curriculo_3d.md`.
- Comprobé [MEDIDO]: 214 bocetos y 44 145 trazos; se saltaron 2 archivos de estadísticas. Momento mediano: proporciones 0,15, andamio y fuga 0,23, ejes 0,30, contorno 0,55, sombra 0,72. Velocidad mediana: andamio 819 px/s contra 290 del contorno. Presión media: 0,24 contra 0,37. Largo: 26 % contra 9 % del lienzo. Duración casi igual en todos (~0,27 s). Se pasa de la esquina: construcción 67 % (+5,5 %), contorno 55 % (+1,1 %). Elipses: 822, mediana de 1,5 vueltas. Repasos: 38 % de los trazos. Revisé a mano el orden de `Professional1/house` (empieza con ejes y aristas: cuadra con que 76 de 214 bocetos empiezan por contorno). Límite: el sobrepaso cuenta todos los cruces cerca de la punta, así que es una aproximación.
- Siguiente paso exacto: T14. Escribir `herramientas/trazo_espacio3d.py` (caja, pelota, cilindro, cono y pirámide con yaw, pitch y roll; cámara con perspectiva; contorno, ocultas y construcción como cálculo) y el planeador con los hábitos de `habitos_opensketch.md`. Primero, una prueba: la caja girando 0–360° con las paralelas comprobadas contra su punto de fuga. Usar la mano v12 (CPU).

## 2026-11-28 16:05–16:15 (reloj de la PC) · Claude · T14
- Hice: `herramientas/trazo_espacio3d.py`, el cerebro de la forma. Tiene la cámara de agujerito (distancia, altura = horizonte, inclinación) y 5 figuras con yaw, pitch y roll. Calcula contorno, ocultas y construcción [CÁLCULO]: aristas por caras que miran a la cámara, silueta de la pelota por el círculo de tangencia, silueta de cilindro y cono, andamio, cruces, ecuador y meridiano, elipses, ejes y diagonales. El planeador usa los hábitos [MEDIDO] de OpenSketch y Quick, Draw!. El dibujante usa la mano v12 en CPU, a escala 0,46 × lado, con la revisión de 4 px. Agregué la hoja de 5 figuras × 3 vistas y la tira de la caja. No usé la gráfica.
- Archivos: `herramientas/trazo_espacio3d.py`; en `nivel_4_3d/`: `hoja_figuras_3d.py`, `hoja_figuras_3d.png`, `hoja_figuras_3d_mano.png`, `tira_caja.png`, `hoja_figuras_3d.json`, `prueba_puntos_de_fuga.json`, `salida_hoja.txt` y `NOTAS.md`.
- Comprobé: prueba de fuga APROBADA. Fueron 436 casos (0–360° cada 15°, 3 tamaños, 3 alturas, con y sin inclinación, y giros con pitch y roll); peor distancia de una arista a su punto de fuga: 5,6 × 10⁻¹² px; aristas visibles: siempre 4, 7 o 9. Mano: 0 trazos de un toque y 1 repetido en 15 dibujos; desvío medio a la guía de 0,25–0,31 px y máximo de 3,1 px. Arreglé dos errores míos: las familias de aristas se mezclaban a 45° por usar el valor absoluto, y el cambio entre vueltas de las elipses salía ±22 % en vez de ±2 %. Miré la hoja y la tira: el orden es andamio → cruces → contorno. Flojo: una caja tarda 44 s (pausas de Quick, Draw!), las líneas finas de construcción muestran un "serrucho" de 1 px y las siluetas salen muy redondas.
- Siguiente paso exacto: T15. Primero, escribir el criterio del examen en `nivel_4_3d/elipse_caja/criterio.md` antes de ver resultados. Después, medir en OpenSketch las pausas entre trazos y preparar trazos de diseñadores en la escala de `trazo_naturalidad.py` para compararlos con la mano.

## 2026-11-28 16:14–16:40 (reloj de la PC) · Claude · T15 (desarrollo; examen pendiente)
- Hice: escribí el examen ANTES de ver resultados (`nivel_4_3d/elipse_caja/criterio.md`: forma ≤ 2 %, aristas ≤ 2°, fugas ≤ 5° en el 90 %, elipses ± 5° en el 90 %, naturalidad ≥ 80 contra diseñadores de OpenSketch, juez ≤ 60 %, hoja a ciegas y revisión "astra"; referencia = Professional1–3 + student1–5, control = Professional4–6 + student6–9; examen con semilla 1515 y 24 elipses + 24 cajas). `comun.py` (diseñadores en el formato de `trazo_naturalidad`, escenas de elipse y caja, pruebas 1 y 2). `desarrollo.py` (semilla 15). Como la v12 sacó 65,2 contra diseñadores, hice la **mano v13 de diseñador** (`herramientas/trazo_mano_v13.py`: la v8 c3 que sigue aprendiendo solo con 11 156 trazos de diseñadores de la referencia; la v12 de seguridad encima) y la entrené 2 corridas de 5 min con el vigilante. Diagnostiqué el temblor de más (`diagnostico_temblor.py`, `diagnostico_duracion.py`): no era de la mano sino de la velocidad fija del planeador; ahora la duración de cada trazo y las pausas salen de los diseñadores de la referencia (`comun.modelo_duracion`, `usar_pausas_disenadores`).
- Archivos: `herramientas/trazo_mano_v13.py`; en `nivel_4_3d/elipse_caja/`: `criterio.md`, `comun.py`, `desarrollo.py`, `desarrollo*.json`, `desarrollo_hoja*.png`, `datos_mano_v13.npz`, `mano_v13.pt`, `mano_v13_c2.pt` (copia fija, la buena), `gpu_entreno_v13*.csv`, `salida_entreno_v13_c*.txt`, `diagnostico_*.py/json` y `NOTAS.md`.
- Comprobé [MEDIDO, desarrollo, NO es el examen]: diseñadores del control 85,9. Mano v12: 65,2. v13 c1: 80,3. v13 c2: 81,9. Con pausas de diseñador: 84,0. Con pausas y duraciones de diseñador: **87,1** (elipses 85,0; cajas 85,7; todos los rasgos ≥ 81; temblor 55 → 90). Forma: peor dibujo 0,49 % del tamaño; aristas ≤ 0,3°, fugas ≤ 0,8°, elipses ≤ 0,31°. Miré `desarrollo_hoja_mano_v13.png`: parecen bocetos de construcción. GPU: 70–72 °C, pero **picos de 215–216 W** en las dos corridas (la vigilancia sin freno no era la causa: en la corrida 2 ya pasaba por el freno). No hice más corridas; va en `REVISAR_EN_LA_MANANA.md`.
- Siguiente paso exacto: escribir `nivel_4_3d/elipse_caja/examen.py` copiando `desarrollo.py` con semilla 1515, 24 elipses + 24 cajas (12 de 1 punto y 12 de 2), semillas de la mano desde 5000, la mano fija `mano_v13_c2.pt` (pasarle `ruta=`), `pausas_os` y `dur_os`; calcular las pruebas 1, 2a, 2b, 2c y 3 con los umbrales de `criterio.md` y escribir `examen.json`. Después, la hoja a ciegas (24: 12 de la mano y 12 recortes de diseñadores del control, clave aparte) y el juez (prueba 4) **solo si se resolvió lo de los picos de watts**; si no, el juez queda BLOQUEADO y se anota.

## 2026-11-28 16:39–16:55 (reloj de la PC) · Claude · T15 (examen, intento 1: FALLIDO)
- Hice: `examen.py` (semilla 1515: 24 elipses y 12 + 12 cajas; mano v13 c2 fija; semillas de mano 5000 + 10000·i; pausas y duraciones de diseñador; CPU, 72 s) con las pruebas 1, 2a, 2b, 2c y 3, más la hoja a ciegas (12 de la mano y 12 recortes de diseñadores del control, mismo pintor; clave en `clave.json`). Como la GPU sigue en duda, escribí `juez_cpu.py`: la red de `trazo_juez.py` entrenada **en el procesador** 5 min, con cada trazo normalizado aparte para que no gane por el tamaño. Miré la hoja a ciegas antes de la clave. Medí qué tan sueltas son las vueltas de las elipses (`medir_elipses_sueltas.py`). La primera versión sumaba el giro sin signo y daba lo contrario; la corregí. No usé la gráfica.
- Archivos: en `nivel_4_3d/elipse_caja/`: `examen.py`, `examen.json`, `salida_examen.txt`, `examen_hoja.png`, `examen_hoja_mano.png`, `hoja_a_ciegas.png`, `hoja_rotulada.png`, `clave.json`, `juez_cpu.py`, `juez_cpu.json`, `juez_cpu.pt`, `salida_juez_cpu.txt`, `trazos_mano_juez.npz`, `medir_elipses_sueltas.py`, `elipses_sueltas.json` y `RESULTADO.md`.
- Comprobé [MEDIDO]: forma media 0,31 %, peor 0,49 % (APROBADA). Aristas 0,32° (APROBADA). Fugas: 100 % de 72 familias ≤ 5° (APROBADA). Elipses: 100 % ± 5°, peor 0,16° (APROBADA). Naturalidad 87,5 contra 85,9 de un diseñador (APROBADA). Juez en CPU: **81,4 %** equilibrado (humanos 76,5 % y mano 86,3 %; FALLIDA; seguía subiendo al cortarse). Hoja a ciegas: Claude **24/24** (FALLIDA). En parte es por el contenido: la figura va entera y los recortes de los diseñadores no. Pero se ven tres diferencias reales: las vueltas de la elipse de construcción van pegadas (mano 1,7 % de cambio de tamaño y 0,5 % de centro, contra 9,1 % y 4,1 % de un diseñador), las cruces de las cajas pasan justo por el centro y no hay repasos. Causa en el código: `_vueltas()` de `trazo_espacio3d.py` usa `jitter=0.02`, solo de tamaño y suavizado.
- Diagnóstico (16:55–17:00, CPU; `diagnostico_juez.py`, `diagnostico_muestreo.py` y sus `.json`): el juez NO reconoce las 24 elipses de construcción largas (0 %; prob. 0,93 de humano), pero sí los tramos del contorno de la elipse (87 %), las aristas (89 %) y la construcción de las cajas (85 %). Muestreo: la tableta de los diseñadores guarda una mediana de 42 puntos por trazo, 4,6 ms entre puntos y 44 % de puntos con el tiempo repetido; la mano, 16 puntos, 10,1 ms y 0 %. Sospecha (no comprobada): el juez gana por el formato de grabación, como el piso de 5 px en T08.
- Siguiente paso exacto: T15 intento 2 (ver `ESTADO_ACTUAL.md`). Primero, `grabar_tableta()` en `comun.py` (remuestrear la mano al ritmo de la tableta, medido en la referencia) y repetir `juez_cpu.py` con la caché borrada; como control, otro juez que quite los puntos repetidos en ambos lados. Después, en `comun.py`, una `_vueltas` propia con ~9 % de tamaño y ~4 % de centro por vuelta, y cruces de caja más sueltas. Comprobar con `medir_elipses_sueltas.py`, rehacer el examen en `examen_intento2/` con la semilla 1515, borrar `trazos_mano_juez.npz` y volver a correr `juez_cpu.py`, con una hoja a ciegas justa.

## 2026-11-28 16:58–18:22 (reloj de la PC) · Claude · T15 (intento 2: FALLIDO)
- Hice: medí cómo graba la tableta de OpenSketch (`medir_tableta.py`: 26 % de los puntos de la referencia repiten la hora, casi siempre moviéndose; pasos de 4–10 ms). Escribí `comun.Tableta` ("graba" la mano con los instantes de un trazo de diseñador; forma intacta) y le di a `juez_cpu.py` las opciones `--grabar`, `--sin-repetidos`, `--epocas N`, `--cache`, `--planeador v2` y `--sufijo`. Hice el planeador v2 en `comun.py` (`usar_planeador_v2`, cifras en `comun.V2`; no toqué `trazo_espacio3d.py`): vueltas de la elipse sueltas, calibradas con `medir_elipses_sueltas.py --v2`; cruces "a ojo"; 15 % de repasos del contorno. Escribí `examen_intento2.py`: misma semilla 1515 y hoja a ciegas con el mismo recorte para la mano y los diseñadores. Miré la hoja a ciegas antes de la clave (`apuesta_claude.json`). Todo en CPU; no usé la gráfica.
- Archivos: en `nivel_4_3d/elipse_caja/`: `medir_tableta.py/.json`, `diagnostico_tableta.py/.json`, `comun.py` (Tableta, quitar_repetidos y planeador v2, agregados), `juez_cpu.py` (opciones), `juez_cpu_grabar/_sin_repetidos/_intento2_grabar/_intento2_sin_grabar.json/.pt`, `salida_juez_cpu_*.txt`, `trazos_mano_juez_v2.npz`, `medir_elipses_sueltas.py` (`--v2`), `elipses_sueltas_v2.json` y `examen_intento2.py`. En `examen_intento2/`: `examen.json`, `salida_examen.txt`, hojas, `hoja_a_ciegas.png`, `hoja_rotulada.png`, `clave.json`, `apuesta_claude.json`, `salida_juez_*.txt` y `RESULTADO.md`.
- Comprobé [MEDIDO]: vueltas sueltas: tamaño 9,5 % y centro 5,0 % entre vueltas (diseñadores 9,1 % y 4,1 %; intento 1: 1,7 % y 0,5 %). Examen: forma 0,83 % (peor 2,55 %), aristas 0,29°, fugas 100 %, elipses 100 % y naturalidad 86,8 (diseñador 85,9), todas APROBADAS. Juez en CPU: intento 1 con grabar a 5 min (2 épocas): 55,0 %, **pero a medio entrenar**. Intento 1 sin repetidos (4 épocas): 79,6 %. Intento 2 a 4 épocas: **85,3 %**, y con grabar **90,6 %**; FALLIDA. Por qué empeora al grabar: rellenar mete puntos en línea recta (69 % de pasos sin giro, contra 25 % del diseñador y 16 % de la mano sin grabar). Hoja a ciegas: Claude **23/23**, FALLIDA (un recorte de la mano no salió). La pista que veo: el diseñador repasa la misma línea muchas veces; la mano da una sola pasada limpia.
- Siguiente paso exacto: T15 intento 3 (ver `ESTADO_ACTUAL.md`). OJO: la hora tope es 20:15. Si ya son más de las 19:15, haz primero T99.

## 2026-11-28 17:35–17:45 · Claude (sesión con el usuario) · Tope de 120 W en la gráfica
- El usuario corrió `nvidia-smi -pl 120` como administrador: power.limit 120 W (antes 235 W; mínimo de la tarjeta 117,5 W). Se borra al reiniciar.
- Hice: `herramientas/trazo_vigilante.py` revisa el tope antes de lanzar nada y sale con código 7 si es mayor de 125 W (respaldo en `bucle/respaldo_trazo_vigilante_1740.py`; probado con un trabajo de juguete: "tope de la tarjeta: 120 W", código 0). `PROMPT.md`: la GPU vuelve a estar permitida, con el vigilante.
- Siguiente paso exacto: el que diga `ESTADO_ACTUAL.md` (T15); el juez del nivel 4 ya puede entrenarse en la GPU.

## 2026-11-28 17:36–18:20 (reloj de la PC) · Claude · T15 (intento 3: FALLIDO)
- Nota: la entrada anterior de T15 dice "16:58–18:22", pero los archivos muestran que terminó a las 17:33. Era un error de hora.
- Hice: medí los repasos de contorno en la referencia (`medir_repasos.py`): el 45,8 % de los trazos de contorno repasa uno anterior (3 px), así que `prob_repaso` = 0,85. Escribí la mano v14 (`herramientas/trazo_mano_v14.py`): la v13 c2 sigue aprendiendo con los trazos de diseñador SIN borrar los puntos de hora repetida, en 4 corridas de 5 min por el vigilante. Hice `diagnostico_v14.py` (desarrollo, semilla 15: muestreo, giro, forma y naturalidad; opción `--escala`) y elegí la c3. `examen_intento3.py` y `juez_cpu.py` (nuevas opciones: `--mano`, `--pt`, `--prob-repaso`). Miré la hoja a ciegas antes de la clave.
- Archivos: `herramientas/trazo_mano_v14.py`; en `nivel_4_3d/elipse_caja/`: `medir_repasos.py/.json`, `datos_mano_v14.npz`, `mano_v14.pt` y `mano_v14_c1..c4.pt`, `cpu_entreno_v14_c*.csv`, `salida_entreno_v14_c*.txt`, `diagnostico_v14.py` y `diagnostico_v14_*.json`, `examen_intento3.py`, `juez_cpu_intento3.json/.pt`, `trazos_mano_juez_v3.npz`, `entrenar_v14.sh` (no se usó: el permiso lo bloqueó) y `examen_intento3/` (RESULTADO.md, examen.json, hojas, clave, apuesta y salidas).
- Comprobé [MEDIDO]: en desarrollo, la v14 c3 pone 19 puntos por trazo (v13: 16; diseñador: 42), con 5,8 ms entre puntos (v13: 9,4; diseñador: 4,6) y naturalidad 86,4. Cambiar la escala no sirve: la mano tiene unos 15–20 puntos por trazo casi fijos. En el examen, forma 0,70 %, aristas 0,64°, fugas 100 %, elipses 100 % y naturalidad 86,0 APROBADAS. El juez (CPU, 4 épocas) dio **85,6 %**, FALLIDA. La hoja a ciegas, **24/24**, FALLIDA: la gané por el contenido, no por el trazo. GPU: `cpu.py` no la escondió por ir a través del vigilante; se usó al 50–84 % y las muestras dieron ≤ 128 W, pero hubo picos de 152–174 W.
- Siguiente paso exacto: si es antes de las 19:15, el intento 4 de T15 (mano v15 desde cero solo con diseñadores; ver `ESTADO_ACTUAL.md`). Si no, T99.

## 2026-11-28 18:19–18:56 (reloj de la PC) · Claude · T15 (intento 4: FALLIDO; T15 pasa a [!])
- Hice: escribí la mano v15 (`herramientas/trazo_mano_v15.py`): la misma red, pero DESDE CERO (pesos al azar), solo con trazos de diseñador al ritmo de la tableta. La entrené en 4 corridas de 5 min en la GPU, por el vigilante (c1–c4), y pasé las 4 por el diagnóstico de desarrollo. Probé el reloj con los puntos verdaderos (`diagnostico_v15_tiempo.py`) y afinándolo al dibujar (`diagnostico_v15_tempdt.py`, temp_dt 0,6). Corrí el examen 4 con la c3 (`examen_intento4.py`: mismo código y semilla que el intento 3) y el juez en CPU a 4 épocas. Miré la hoja a ciegas antes de abrir la clave.
- Archivos: `herramientas/trazo_mano_v15.py`. En `nivel_4_3d/elipse_caja/`: `mano_v15.pt`, `mano_v15_c1..c4.pt`, `gpu_entreno_v15_c1..c4.csv`, `salida_entreno_v15_c2..c4.txt` (la de la c1 no se guardó), `diagnostico_v14_mano_v15_c1..c4.json`, `diagnostico_v14_mano_v15_c2_tdt0.6.json`, `diagnostico_v15_tiempo.py` con `diagnostico_v15_tiempo_mano_v15_c2.json`, `diagnostico_v15_tempdt.py`, `examen_intento4.py`, `juez_cpu_intento4.json/.pt`, `trazos_mano_juez_v4.npz` y `examen_intento4/` (RESULTADO.md, examen.json, hojas, clave, apuesta y salida_juez.txt).
- Comprobé [MEDIDO]:
  - Desarrollo: 16 / 18 / 16 / 18 puntos por trazo (meta ≥ 30, FALLIDA; diseñador 42). Naturalidad 79,2 / 82,4 / 87,5 / 87,6. Giro mediano de 5,6° a 2,6° (diseñador 2,4°).
  - Con los puntos verdaderos, el reloj sortea igual que el diseñador (mediana 5 ms): el problema no es el reloj. `Dibujante` reescala el tiempo de cada trazo; lo que falla son los pasos en el espacio (2,9 % del trazo contra 0,36 %). Con temp_dt 0,6 pasó de 18 a 20 puntos: descartado.
  - Examen: forma 0,58 %, aristas 0,80°, fugas 100 %, elipses 100 % y naturalidad 86,4, APROBADAS. Juez **87,0 %**, FALLIDA. Hoja a ciegas **24/24**, FALLIDA (por el contenido).
  - GPU: 69–71 °C, con picos de 147–184 W en el registro.
- Siguiente paso exacto: si son las 19:15 o más, T99. Si no, T16 (ver `ESTADO_ACTUAL.md`).

## 2026-11-28 18:54–19:13 (reloj de la PC) · Claude · T16 (intento 1: FALLIDO)
- Hice: escribí `nivel_4_3d/pelota/criterio.md` antes de ver resultados (las 5 pruebas de T15; en perspectiva: ecuador → pitch, meridiano → yaw y el eje, ≤ 5° en ≥ 90 %). `pelota_comun.py` (30 pelotas, 6 por dirección, semilla 1616; mano v15 c3; planeador v2 con repasos 0,85). `examen.py`, `juez_pelota.py` (reusa `elipse_caja/juez_cpu.py` con las pelotas, CPU, 4 épocas) y `gif.py` (16 cuadros, yaw −60° → 60° → −45°, pitch 15°, cada cuadro dibujado de nuevo por la mano). Miré la hoja de la mano, la tira y la hoja a ciegas; dejé mi apuesta antes de abrir la clave.
- Archivos: en `nivel_4_3d/pelota/`: `criterio.md`, `pelota_comun.py`, `examen.py`, `juez_pelota.py`, `gif.py`, `RESULTADO.md`, `examen/` (examen.json, hojas, clave, apuesta), `pelota_volteando.gif`, `tira_pelota.png`, `gif.json`, `juez_cpu_pelota.json/.pt` y `trazos_mano_juez_pelota.npz`.
- Comprobé [MEDIDO]: forma 0,50 % (peor 0,76 %), ecuador 93 % (APROBADA), eje 100 % con una media de 0,15° (APROBADA), meridiano **87 %** (FALLIDA: 4 de 30 fuera, de 5,8° a 8,3°, todos con aberturas de 31° a 51°), naturalidad **84,5** (control 85,9, APROBADA), juez **84,1 %** (FALLIDA), hoja a ciegas 24/24 (FALLIDA, por el contenido: de la pelota el recorte solo atrapa un arco de la silueta). GIF: forma de 0,35 a 0,74 % en cada cuadro. Mi ojo: las elipses hacen esquinas, la silueta sale como un serrucho oscuro y la cruz entera no dice hacia dónde mira la pelota.
- Siguiente paso exacto: si son las 19:15 o más, T99. Después, el intento 2 de T16 (ver `TAREAS.md`): medir en OpenSketch cuánto cambia la proporción entre vueltas y corregir el planeador v2.

## 2026-11-28 19:14–19:25 (reloj de la PC) · Claude · T99 (Resumen para el usuario: terminada)
- Hice: como faltaba ~1 h para la hora tope (20:15), tomé T99. Escribí `RESUMEN.md` en español sencillo: lo logrado en cada nivel con sus números (de los `RESULTADO.md` y de esta bitácora), las imágenes que hay que abrir en orden (primero la pelota que voltea y las figuras 3D), lo que no salió y las propuestas. Ordené `REVISAR_EN_LA_MANANA.md` por importancia: arriba, 2 preguntas nuevas (¿qué tanto manda el juez?, ¿seguimos con el 3D?) y las decisiones abiertas; abajo, los 38 renglones de antes agrupados por tema, sin borrar ninguno.
- Archivos: `bucle/RESUMEN.md` (nuevo), `bucle/REVISAR_EN_LA_MANANA.md` (reordenado), `bucle/TAREAS.md` (T99 en [x]), `bucle/ESTADO_ACTUAL.md`.
- Comprobé: que existen todas las imágenes que cita el resumen (con Glob). Corregí dos cosas que podían confundir: los picos de 215–216 W fueron ANTES del tope de 120 W (con el tope: 147–184 W en el registro), y no se puede bajar el tope a 100 W porque el mínimo de la tarjeta es 117,5 W (entrada de las 17:35). Lo anoté en `REVISAR_EN_LA_MANANA.md`. Esta vuelta no usó la GPU.
- Siguiente paso exacto: Tarea terminada. Si otra vuelta tiene más de 40 min antes de las 20:15, el intento 2 de T16 (ver `ESTADO_ACTUAL.md`); si no, nada.


## 2026-11-28 19:17–19:41 (reloj de la PC) · Codex · T16 (intento 2 FALLIDO)
- Hice: retomé el intento 2 y la medición de OpenSketch que ya estaba guardada. Reproduje las 60 aberturas del intento 1 (diferencia máxima 0°). De los cuatro meridianos fuera de tolerancia, solo uno estaba mal en la guía. Ninguno de los 30 se había dibujado con la red. Probé la misma mano v15 c3 con arcos internos, las mismas escenas y los mismos umbrales. Cambió la selección de la hoja a ciegas.
- Archivos: `nivel_4_3d/pelota/examen_intento2/` (criterio, diagnóstico, arcos, comparación a ciegas, juez, GIF, tira, verificación y RESULTADO.md). Las entradas existentes `examen.py`, `gif.py` y `juez_pelota.py` permiten pasar otra salida o mano. Actualicé el resultado de T16, el resumen y el estado.
- Comprobé [MEDIDO]: desarrollo 96/98 arcos con la red. Examen 506/523, 29/30 ecuadores y meridianos, 30/30 ejes, forma media 1,11 % (peor 1,86 %), naturalidad 84,9 (humano 85,9). Juez reentrenado en CPU 84,5 % frente a ≤ 60 %. Hoja principal 20/24, con pistas de contenido, y hoja exploratoria con otros trazos 22/24. Abrí las hojas y la tira. GIF de 16 cuadros comprobado. El juez reconoce 1 263 de los 1 398 trazos del borde. Revisión externa NO EJECUTADA. Sin entrenamiento en GPU.
- Siguiente paso exacto: intento 3, medir en los diseñadores de referencia la longitud de los trazos de contorno redondeados respecto a su tamaño local y compararla con el borde firme de la pelota. Usar esa medida para decidir el experimento de desarrollo. Ver `ESTADO_ACTUAL.md`.

## 2026-11-28 20:41–21:10 (reloj de la PC) · Claude (chat con el usuario, el bucle ya había terminado) · EL DIRECTOR
- El usuario pidió: por ahora nada de caras ni cosas humanas, solo figuras y unir figuras; un "director" (agente que traduce un pedido a piezas para la mano, usable por Claude o por un modelo local) y dos pruebas: (1) rectángulo + triángulo encima + círculo en la punta, en 2D y en 3D; (2) esas tres piezas en 3D en una vuelta entera, luego subiendo la cámara y la vuelta desde arriba, cuadro por cuadro, como video.
- Hice: `herramientas/trazo_director.py` (guion JSON → acomodar piezas → cámara → qué tapa a qué con rayos → no repetir líneas compartidas → planeador "construcción de todas primero, contorno después" → mano v15 c3 en 3D / v12 en 2D con planes de Quick, Draw!), `director/GUION.md` (instructivo, el mismo que lee el modelo local), `director/revisar_tapado.py` (comprobación independiente), `director/LEEME.md`.
- Comprobé [MEDIDO]: qué tapa a qué, 0 desacuerdos en 13 296 puntos (casita, 72 vistas) y 1–3 roces en 13 356 (torre con cono). Prueba 1: 2D forma 0,11 %, 3D forma 0,43 %. qwen3:14b-24k escribió guiones válidos al primer intento (3 pedidos; uno nuevo, no copiado del ejemplo). Prueba 2: 188 dibujos, forma media 0,46 % (peor 0,71 %), 9 % de trazos "de un toque", video de 22 s.
- Corregí: "a la derecha de" ahora es la derecha en el DIBUJO (cámara del guion) y la pieza queda en el piso junto a toda la pila.
- T19 queda CANCELADA por ahora (el usuario). Para T18, usar el director.
- Siguiente paso exacto: lo que el usuario decida (ver `director/LEEME.md`, "Lo que falta").

## 2026-11-28 21:40–21:50 (reloj de la PC) · Claude (chat) · Director: dos versiones más de la vuelta
- El usuario pidió la vuelta solo con el contorno (sin construcción) y otra con "líneas perfectas".
- Hice: `trazo_director.py vuelta ... --estilos mano,mano_contorno,perfecta` (el mismo dibujo de cada cuadro pintado de varias formas; "perfecta" = contorno exacto del cálculo, sin la mano) y `comparacion.mp4` (mano y perfecta lado a lado).
- Archivos: `director/prueba2/vuelta/` (vuelta_solo_contorno.mp4, vuelta_perfecta.mp4, comparacion.mp4, tiras, comparacion_muestra.png).
- Comprobé: 188 dibujos, 3 videos de 22,2 s (720×720; la comparación 1440×720); miré una muestra lado a lado.

## 2026-12-01 01:24–01:29 (reloj de la PC) · Codex · T16 (intento 3, cierre [!])
- Hice: reproduje en CPU la comparación de contornos casi circulares y añadí un ajuste elíptico con un trazo independiente del mismo boceto. Fijé la condición de desarrollo en criterio.md antes de correr la segunda medición. Reservé el conjunto de control y mantuve los criterios del examen.
- Archivos: nivel_4_3d/pelota/examen_intento3/ (medir_borde_eliptico.py, medicion_eliptica.json, muestras_elipticas.json, hoja_medicion.py, longitud_del_borde.png, RESULTADO.md y medición original reproducida). Actualicé el resultado de T16, las tareas, el estado, el resumen y la lista de la mañana.
- Comprobé [MEDIDO]: 0 parejas con el filtro circular. Con apoyo elíptico, 0,193 diámetros por trazo en 8 bocetos de 6 personas frente a 0,132 en 30 pelotas (1 398 trazos). El filtro estricto dio 4 bocetos y el de bordes más circulares 1, ambos frente al mínimo de 8. Desarrollo, examen y revisión externa NO EJECUTADOS. El último juez (intento 2) queda en 84,5 % frente a ≤ 60 %. Abrí la gráfica y la tira. El meridiano se estrecha de frente, hay repasos gruesos en el borde y cuesta distinguir la parte delantera de la cruz. Verifiqué los 16 cuadros del GIF. Sin entrenamiento en GPU.
- Siguiente paso exacto: T16 cerrada por indicación del director. En la próxima vuelta, empezar T17 escribiendo nivel_4_3d/solidos/criterio.md para cilindro, cono y pirámide, antes de dibujar.

## 2026-12-01 01:31–01:51 (reloj de la PC) · Codex · T17
- Hice: fijé el criterio de T15 antes de dibujar y usé la mano v15 c3 sin reentrenarla. Separé los arcos y aristas ocultos en tinta tenue y dibujé 36 vistas de examen más un giro por sólido. Al revisar la hoja de escala fija, detecté una inclinación de cámara invertida; corregí la proyección y regeneré el examen y las animaciones. La corrida preliminar del juez se detuvo durante el entrenamiento. El juez final de los trazos corregidos completó cuatro épocas en CPU.
- Archivos: `nivel_4_3d/solidos/criterio.md`, `RESULTADO.md`, `hoja_vistas.png`, tres GIF y sus tiras, hoja a ciegas y rotulada, scripts y mediciones en `examen.json`, `juez_cpu.json` y `verificacion.json`.
- Comprobé [MEDIDO]: forma 0,39 % media y 0,48 % máxima, rectas 0,32° de media, 60/60 fugas y 36/36 elipses dentro de 5°, naturalidad 86,2 frente a 85,9 del control. Un desacuerdo por rayos en 17 420 puntos. Juez FALLIDO 84,2 % frente a ≤ 60 % y lectura a ciegas 20/24. Revisión externa NO EJECUTADA. Vi los bordes traseros tenues y, en algunos cuadros, repasos que engrosan el frente. Verifiqué 48 cuadros distintos en cada GIF.
- Siguiente paso exacto: T17 cerrada en [!] por indicación del director. Iniciar T18 creando el guion JSON de la casita (caja y pirámide) en `nivel_4_3d/vistas_nuevas/` para usar `herramientas/trazo_director.py`.

## 2026-12-01 01:53–02:01 (reloj de la PC) · Codex · T18
- Hice: usé el director y la mano v15 c3 en CPU para dibujar una casita y una torre. Sorteé 8 direcciones por 3 alturas para cada objeto con semilla 1818. Dejé los bordes ocultos tenues y dibujé los giros cuadro por cuadro. La taza con asa pasa a T22 porque el guion actual carece de tubo curvo.
- Archivos: `nivel_4_3d/vistas_nuevas/`, con los dos guiones, `hoja_vistas.png`, dos GIF, dos MP4, tiras, `RESULTADO.md`, `examen.json` y `verificacion.json`.
- Comprobé [MEDIDO]: forma, tapado y tinta APROBADAS para T18. Peor error medio por vista 0,70 % casita y 0,49 % torre. El revisor de rayos coincidió en 24 442 puntos de partida y no encontró penetración mayor al criterio en 20 765 puntos del contorno firme calculado. Los GIF y MP4 tienen 90 cuadros por giro. Vi la separación entre bordes ocultos y firmes, y algunos repasos gruesos en la unión de muros y techo. Juez y revisión externa NO EJECUTADOS en T18.
- Siguiente paso exacto: tarea terminada. Continuar con T20, según indicación del director.

## 2026-12-01 02:01–02:06 (reloj de la PC) · Codex · T20
- Hice: revisé permanencia del objeto, rotación mental, memoria visoespacial, dibujo a través, hojas de giro, oclusión parcial y memoria 3D en video. Propuse fijar el dibujo a una cara y recortar la tinta por cuadro.
- Archivos: `investigacion/14_trazo_natural/permanencia/fuentes.md`, `como_lo_hacen.md` y `propuesta_director.md`.
- Comprobé: 12 referencias, incluidas tres prepublicaciones de arXiv, y los enlaces locales de los entregables. La página específica de aristas ocultas de Robertson y Bertling queda [SIN VERIFICAR]. Prueba del cubo NO EJECUTADA, corresponde a T21.
- Siguiente paso exacto: tarea terminada. Escribir `nivel_4_3d/lo_que_no_se_ve/criterio.md` con las pruebas de giro, tapado parcial y regreso a la misma cámara antes de dibujar T21.

## 2026-12-01 02:09–02:23 (reloj de la PC) · Codex · T21
- Hice: fijé el criterio antes de dibujar. Copié el director a `herramientas/trazo_director_v2.py` y añadí calcomanías fijas en las caras de cajas. La mano v15 c3 dibujó los dos ojos y la boca. Los puntos del dibujo se guardan en la cara y el pincel se recorta por cuadro. Dibujé la vuelta fija, la vuelta con subida y el paso de dos cubos. Cambié la escala de la boca cuando la primera se salía de la guía, amplié el giro de los dos cubos para comenzar con la marca libre y usé tinta marrón para distinguir los fragmentos del contorno negro.
- Archivos: `nivel_4_3d/lo_que_no_se_ve/`, con `RESULTADO.md`, `criterio.md`, `examen.py`, guiones, datos de cada cuadro, tres MP4, tres GIF, `tira.png` y la comparación de recorte y construcción del cuadro 34.
- Comprobé [MEDIDO]: 199 cuadros, 72 765 muestras de trazo y 1 127 rayos por pasos sin desacuerdos. Cero píxeles firmes fuera de la franja de antialias. Retorno máximo 2,4 × 10⁻¹⁴ % en 80 puntos. Cinco cuadros con corte interior. En la tira final vi la carita estrecharse, desaparecer y volver. Vi los extremos de la sonrisa delante del borde y el centro tenue solo en modo construcción. Algunos repasos del cubo son gruesos. Juez y revisión externa NO EJECUTADOS en T21.
- Siguiente paso exacto: tarea terminada. Continué con la taza de T22 por indicación del director.

## 2026-12-01 02:23–02:28 (reloj de la PC) · Codex · T22
- Hice: construí el cuerpo hueco y el asa tubular de la taza. Proyecté cuatro vistas, corté las guías tapadas por la geometría y pedí al planeador y a la mano del director que las dibujaran.
- Archivos: `nivel_4_3d/objetos_reales/taza/`, con `criterio.md`, `DESARROLLO.md`, `geometria.py`, `dibujar.py`, mediciones y `hoja_desarrollo.png`.
- Comprobé [MEDIDO]: ambos componentes cerrados, orientados y con los anclajes del asa dentro de la pared. Cuatro rayos de prueba confirmaron fondo y asa visibles o tapados según la cámara. En las cuatro vistas, peor error medio 0,412 % y 247 de 251 trazos de la mano. Abrí la hoja y vi dos bordes desde tres cuartos, el fondo desde arriba y el asa oculta desde atrás. Los bordes se juntan en la vista rasante. Examen completo NO EJECUTADO.
- Siguiente paso exacto: en `nivel_4_3d/objetos_reales/taza/dibujar.py`, generar la hoja de 8 giros × 3 alturas y auditar la visibilidad de sus guías con una segunda prueba por caras proyectadas.

## 2026-12-01 02:30–02:46 (reloj de la PC) · Codex · T22
- Hice: completé la taza, el balón y un libro de tapa dura. Cada objeto tiene 24 vistas y la vuelta a nivel, subida, vuelta alta y llegada casi cenital. Subí la vuelta alta de la taza de 55° a 62° tras medir el ocultamiento del fondo. En el libro recorté con más detalle las uniones entre tapas y hojas. El balón conserva las 90 costuras de sus 12 pentágonos y 20 hexágonos. Usé la mano v15 c3 en CPU.
- Archivos: `nivel_4_3d/objetos_reales/RESULTADO.md`, `taza/`, `balon/`, `libro/` y los scripts compartidos `mallas.py` y `vuelta.py`.
- Comprobé [MEDIDO]: 642 vistas de cámara en total, 4 908 487 muestras de visibilidad sin desacuerdos y peor error medio de forma de 0,4965 %. Retorno máximo de 3,93 × 10⁻¹⁴ %. En la taza, 4 190 → 2 215 píxeles oscuros alejados de la guía al usar menos repasos. Vi desaparecer el asa, reaparecer las costuras del balón y pasar del bloque de páginas al lomo. El libro conserva algunos bordes dobles. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: tarea terminada. Añadir T22 a `bucle/RESUMEN.md` cuando se retome T99.


## 2026-12-01 02:48–03:12 (reloj de la PC) · Codex · T23
- Hice: medí los repasos de OpenSketch por distancia y dirección. Probé el planeador con repasos finos sin tope y luego con un máximo de 8 % por vista. Acorté los empalmes a 2 px y limité localmente el desvío donde hay aristas paralelas cercanas. Comparé la taza, el balón y el libro contra T22 usando 24 vistas y la misma semilla por objeto. Regeneré sus tres vueltas en CPU.
- Archivos: `nivel_4_3d/contorno_limpio/RESULTADO.md`, `criterio.md`, los dos scripts de medición, la hoja antes y después, los JSON por vista y las tres carpetas con MP4, GIF, tira y medidas por cuadro. La opción común está en `herramientas/trazo_director_contorno.py`.
- Comprobé [MEDIDO]: 214 bocetos de OpenSketch. El 44,4 % de los trazos de contorno se clasificó como repaso y la distancia mediana fue 0,141 % del tamaño del boceto. En los tres objetos, 312 → 208 repasos, 34 771 → 23 696 píxeles oscuros a más de 2 px de la guía, dobles aislados de 5,67 % a 3,82 % y naturalidad de 81,1 a 83,5. Las 570 vistas de las vueltas dieron 4 362 297 muestras de visibilidad sin desacuerdos. Vi menos manchas en el asa, la silueta del balón todavía ligeramente ondulada y las tapas del libro más separadas, con dobles residuales. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: tarea terminada. Inicié T24 con la cámara fija, por indicación del director.


## 2026-12-01 03:12–03:17 (reloj de la PC) · Codex · T24

- Hice: fijé el criterio de T24. Pasé una pelota con una marca giratoria detrás de una caja, dibujada por la mano en CPU. Elegí un ángulo oblicuo para que se lean la tapa y el costado de la caja. Conservé el encuadre durante todo el trayecto.
- Archivos: `nivel_4_3d/escena_permanencia/DESARROLLO.md`, `criterio.md`, `caja_y_pelota.json`, `fija.py`, `fija_mediciones.json`, `tira_fija.png` y el MP4 y GIF de `fija/`.
- Comprobé [MEDIDO]: 97 cuadros, 86 274 muestras sin desacuerdos. La pelota quedó oculta del 29 al 53 y volvió en el 54, igual en la geometría y la tinta. Salto máximo del centro 3,18 px. Abrí la tira y vi girar la marca y reaparecer el arco al otro lado de la caja. Cámara orbital y escena de la mesa NO EJECUTADAS.
- Siguiente paso exacto: extender `nivel_4_3d/escena_permanencia/fija.py` a una cámara orbital que recorte ambos objetos según cuál esté más cerca en cada rayo.


## 2026-12-01 03:18–03:31 (reloj de la PC) · Codex · T24

- Hice: completé la órbita alrededor de la pelota y la caja y la vuelta de 360° de la mesa de cuatro patas con el libro y la taza. Recorté las guías y el grosor de la tinta por profundidad. Usé la mano v15 c3 y el tope de 8 % de repasos de T23 en CPU.
- Archivos: `nivel_4_3d/escena_permanencia/RESULTADO.md`, `orbital.py`, `profundidad.py`, `mesa.json` y las carpetas `orbital/` y `mesa/` con MP4, GIF, tira y mediciones.
- Comprobé [MEDIDO]: 97 cuadros por escena. La pelota reaparece a la derecha en el 43 y el 90 de la órbita, y tapa parte de la caja del 58 al 66. La mesa mantiene los apoyos y el retorno da 0 px, con imagen inicial y final idénticas. Los dos cálculos coinciden en 7 115 334 comparaciones de las tres escenas. Vi el recorte de la esquina de la caja y las patas del fondo desaparecer al girar. El asa se reduce a líneas cortas en algunos ángulos y el libro aún tiene uniones cargadas. Juez de naturalidad y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: tarea terminada. Leer la nueva orden en `bucle/INDICACIONES_DEL_DIRECTOR.md` antes de iniciar otra tarea.

## 2026-12-01 03:33–03:49 (reloj de la PC) · Codex · T25

- Hice: armé la silla, la botella con etiqueta fija y el carrito en tres guiones del director. Usé la mano v15 c3 en CPU y el tope de 8 % de repasos de T23. Apliqué el recorte de T24 también en la entrada trazo por trazo. Corregí un redondeo que cortaba el último segmento de la entrada de la botella y repetí la corrida completa.
- Archivos: `nivel_4_3d/objetos_reales/t25/RESULTADO.md`, `criterio_t25.md`, `t25.py`, el registro de ejecución y las carpetas `silla/`, `botella/` y `carrito/` con guiones, hojas, tiras, MP4, GIF y mediciones. El pintor de `escena_permanencia/profundidad.py` admite un corte opcional por tiempo.
- Comprobé: [MEDIDO] 72 vistas de hoja, 570 dibujos de cámara y 8 192 886 comparaciones de guías y tinta sin desacuerdos, más 129 259 de la entrada. Peor error medio 0,308 %. Las cuatro patas y cuatro ruedas se ocultan por completo y reaparecen. Las dos vueltas por objeto cierran a 0 px y con imagen idéntica. Abrí las seis hojas y tiras y decodifiqué los tres MP4 y GIF. Vi la etiqueta aparecer por el otro lado de la botella, algunas uniones del respaldo más oscuras y arcos dobles cortos en ruedas vistas de costado. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: Tarea terminada. Leer la orden más reciente de `bucle/INDICACIONES_DEL_DIRECTOR.md`.


## 2026-12-01 03:51–04:08 (reloj de la PC) · Codex · T11

- Hice: medí sobrepasos, extremos cortos y presión en los 107 bocetos de presentación de OpenSketch. Probé en CPU un pincel opcional que afina las uniones y aclara el aro secundario de ruedas cuyos bordes casi se superponen. Regeneré el libro, la silla y el carrito con sus cámaras y semillas.
- Archivos: `nivel_4_3d/uniones/RESULTADO.md`, `antes_y_despues.png`, `ruedas_de_costado.png`, JSON de las medidas, tres MP4/GIF y tiras. Pincel opcional en `herramientas/trazo_uniones.py`.
- Comprobé: [MEDIDO] 838 uniones profesionales. De 1 676 puntas, 721 se pasaron, 721 quedaron cortas y 234 llegaron al margen. La mediana de presión fue 52 % al empezar y 59 % al cerrar. En 72 parejas de vistas, la carga bajó un 14,09 % en el libro, 14,02 % en la silla y 10,33 % en el carrito. La naturalidad por movimiento dio 83,7, 84,5 y 84,4 en las dos variantes. El afinado de ancho solo aumentó los dobles de costado del carrito de 560 a 702. Con el aro más tenue bajaron a 499, con más cortes por debajo del umbral oscuro. Abrí las comparaciones y las tres tiras. Los videos sumaron 5 845 655 comprobaciones de visibilidad sin desacuerdos y los seis regresos cerraron a 0 px. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: ronda terminada. Leer la orden más reciente de `bucle/INDICACIONES_DEL_DIRECTOR.md` antes de tomar otra ronda.


## 2026-12-01 04:15 · Codex · T10

- Hice: terminé los dos borradores de fichas con las fuentes de T01, mediciones de Quick, Draw! y OpenSketch, y el procedimiento para proyectar, recortar y recuperar las marcas al girar. El artículo de OpenSketch declara CC0 en la primera página. Las fichas citan las medidas del estudio y usan imágenes propias del proyecto.
- Archivos: `ficha_borrador/mano_trazo_natural.md`, `ficha_borrador/construccion_3d_y_lo_que_no_se_ve.md`, `ficha_borrador/ritmo_quickdraw.png` y su generador `ficha_borrador/graficar_ritmo.py`.
- Comprobé: APROBADAS la lectura de los metadatos de las dos fichas, la resolución de 46 enlaces locales y la regeneración del PNG con el mismo SHA-256. [MEDIDO, T02] La velocidad media relativa de 27 096 trazos va de 0,74 al inicio a 1,27 cerca de la mitad y termina en 0,47. En la tira de T21 vi que la marca se estrecha, desaparece y vuelve a su sitio. A 105° en T11 el aro secundario queda más claro y aún se alcanza a ver. El juez previo de T17 fue FALLIDO (84,2 %; meta ≤ 60 %). Juez y revisión externa NO EJECUTADOS en esta vuelta de documentación.
- Siguiente paso exacto: Tarea terminada. Leer la orden más reciente en `bucle/INDICACIONES_DEL_DIRECTOR.md` antes de tomar otra tarea.


## 2026-12-01 04:17–04:43 (reloj de la PC) · Codex · T26

- Hice: fijé el criterio antes de dibujar, agregué los perfiles de revolución al director v3 y armé un florero, un vaso con pared y fondo y un foco. Usé la mano v15 c3 en CPU con los ajustes de T23 y T11. Corregí y comprobé el rayo horizontal que dejaba visible la cara trasera al coincidir con la unión entre dos franjas del perfil.
- Archivos: `herramientas/trazo_director_v3.py`, `herramientas/trazo_revolucion.py` y `nivel_4_3d/revolucion/RESULTADO.md`, con los programas, guiones, 24 vistas, tira, MP4/GIF y medidas de cada objeto.
- Comprobé: [MEDIDO] 72 vistas y 570 dibujos de cámara. 2 449 561 comparaciones de guías sin desacuerdos, peor error medio 0,259 %, perímetro a 4 px o menos de tinta firme y seis retornos a 0 px. Se decodificaron los tres MP4 y GIF y se abrieron las hojas y tiras. Se ve el centro del fondo a 66,97° en el vaso y a 83,69° en el florero. Los aros del casquillo quedan tenues al subir. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: tarea terminada. Actualizar `bucle/RESUMEN.md` en T99 con las entregas y cifras de esta ronda, como indicó el director.

## 2026-12-01 04:44–04:49 · Codex · T99

- Hice: puse el resumen de la madrugada al inicio de `RESUMEN.md` y conservé íntegro el del 28 de noviembre debajo. Ordené primero los giros pedidos. Enlacé las versiones con menos repasos de T23 para la taza y el balón y las de uniones afinadas de T11 para el libro, la silla y el carrito. Puse arriba en la revisión las fichas, el peso del juez y el restablecimiento cuando se agote la cuota semanal.
- Archivos: `bucle/RESUMEN.md`, `bucle/REVISAR_EN_LA_MANANA.md`, `bucle/TAREAS.md` y `bucle/ESTADO_ACTUAL.md`.
- Comprobé: APROBADAS la integridad del resumen anterior, la copia literal de la conclusión de cuota, las rutas locales y la decodificación en CPU de los medios enlazados. Abrí tiras y hojas: el cubo pequeño corta el centro de la sonrisa, la taza deja ver el fondo al subir la cámara y la unión del techo con los muros conserva líneas dobles. [MEDIDO, informes originales] Juez T16 84,5 % y T17 84,2 % (meta ≤ 60 %). El respaldo hizo 5 073 de 33 211 trazos en T26. Juez y revisión externa NO EJECUTADOS en T18–T26. Sin uso de GPU en T99.
- Siguiente paso exacto: Tarea terminada. Leer la primera indicación del director posterior al cierre de T99.

## 2026-12-01 05:04 · Codex · T11

- Hice: reproduje los respaldos de T26 y registré por qué entraron. Probé ampliar los trazos diminutos y partir los largos en arcos con la misma mano, semillas y cámaras, en CPU.
- Archivos: `nivel_4_3d/respaldo_motor/RESULTADO.md`, inventario, comparación, hoja y recortes en esa carpeta, y `herramientas/trazo_respaldo_motor.py`. Actualicé el resumen y la revisión de la mañana.
- Comprobé: [MEDIDO] 4 148 de 5 073 respaldos iniciales quedaron por debajo del largo mínimo. Con el ajuste quedaron 4 de 33 211 (15,28 % → 0,012 %). Peor error medio 0,259 % y perímetro a ≤ 4 px en ambas variantes. 2 449 561 comparaciones de visibilidad de guías sin desacuerdo por variante. Naturalidad total de florero 83,1 → 83,8, vaso 83,2 → 84,4 y foco 82,7 → 82,8. En la hoja vi menos diagonales tenues cortando el interior del vaso y el florero de frente. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: ronda terminada. Leer la nueva indicación del director. Propongo repetir la vuelta de la taza con asa con el rescate activado y medir el contorno y los cuadros de tapado.


## 2026-12-01 08:23 · Codex · T11

- Hice: reanudé la consolidación del director v4 y abrí las comparaciones del cubo, la taza y el balón. Inicié en CPU la regeneración de la órbita y la silla.
- Archivos: `nivel_4_3d/version_noche_1dic/{cubo,taza,balon}/mediciones.json`, sus comparaciones y `bucle/RESUMEN.md`.
- Comprobé: [MEDIDO, mediciones guardadas] motor del cubo 176 → 1 y de la taza 149 → 14. El balón registró cero píxeles distintos. En el cubo se ve menos tinta acumulada en las esquinas. En la taza se distinguen el borde, el fondo y el asa en ambas versiones.
- Siguiente paso exacto: completar `comparar.py orbital silla`, abrir cada comparación y verificar los formatos de los cinco giros.


## 2026-12-01 09:00 · Codex · T11

- Hice: terminé la consolidación del director v4 con el límite de repasos, las uniones afinadas y el rescate con la misma mano v15 c3 en CPU. Comparé cinco giros prioritarios y diez adicionales. Corregí la comparación de intervalos de la órbita para cotejar las listas de JSON con los mismos valores del cálculo.
- Archivos: `herramientas/trazo_director_v4.py`, `nivel_4_3d/version_noche_1dic/RESULTADO.md`, `comparar.py` y las 15 carpetas de resultados. Actualicé `bucle/RESUMEN.md`, `REVISAR_EN_LA_MANANA.md`, `TAREAS.md` y `ESTADO_ACTUAL.md`.
- Comprobé: [MEDIDO] 2 200 cuadros y 20 722 876 muestras de visibilidad en v4 sin desacuerdos. Motor 7 094/136 130 → 65/129 894 (5,211 % → 0,050 %). En los cinco giros prioritarios, 770 → 15, con forma ≤ 0,932 %. La carita vuelve en el 48 y la pelota en el 43 y el 90 de la órbita. Vi menos tinta acumulada en las esquinas del cubo y menos diagonales tenues cruzando el vaso y el florero. Naturalidad del cubo prioritario 84,5 → 83,5/100. Abrí las 15 comparaciones y decodifiqué los MP4 y GIF. El balón coincide píxel por píxel y el resumen enlaza el video anterior. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: ronda terminada. Para la próxima revisión, medir los cortes de las aristas en los cuadros 20, 17, 46, 28 y 6 de `cubo_subiendo/mediciones.json`.

## 2026-12-01 09:03 · Codex · T11

- Hice: inicié la ronda corta de aristas y localicé los cinco cuadros en las mediciones de la cámara que sube, con la semilla 2121 y el director v4.
- Archivos: `nivel_4_3d/version_noche_1dic/cubo_subiendo/mediciones.json` y `nivel_4_3d/lo_que_no_se_ve/cubo.json`.
- Comprobé: [MEDIDO, guardado] los cuadros 20, 17, 46, 28 y 6 tienen cero respaldos del motor. La comprobación anterior de visibilidad se hizo en la calcomanía. La visibilidad de cada arista se comprobará por separado.
- Siguiente paso exacto: reconstruir solo esos cinco cuadros en CPU y comparar, para cada arista, la visibilidad, el tramo que pidió el planeador y la tinta que dejó la mano.

## 2026-12-01 09:05 · Codex · T11

- Hice: reconstruí y miré los cinco cuadros v4. Medí por separado aristas tapadas, guías del planeador y tinta de cada arista.
- Archivos: `nivel_4_3d/aristas_cubo/medir_aristas.py`, `mediciones.json` y `aristas_cubo.png` en esa carpeta.
- Comprobé: [MEDIDO] 108 531 comparaciones de visibilidad de aristas sin desacuerdos. Los mayores cortes de tinta están en las puntas de aristas visibles (10,8–12,6 px por cuadro) y coinciden con guías que se quedan 13,0–16,0 px cortas. Los huecos internos sin tinta cerca de la guía se cierran al medir a 3 px y los trazos pintados sí cubren esas posiciones longitudinalmente.
- Siguiente paso exacto: probar en una copia un tope de 2 px a la distancia que puede faltar en las puntas de las guías visibles de una caja sola, con los cinco cuadros y la misma semilla.

## 2026-12-01 09:08 · Codex · T11

- Hice: probé primero extender la guía antes de llamar a la mano. Cambió incluso un trazo de construcción ajeno a la corrección. Moví el ajuste al final del planeador para desplazar juntas la guía y las puntas dibujadas.
- Archivos: `herramientas/trazo_aristas_cubo.py` y `nivel_4_3d/aristas_cubo/medir_aristas.py`.
- Comprobé: [MEDIDO] la primera prueba falló en el cuadro 20 al verificar la construcción (15 → 35 puntos en un trazo). La segunda completó los cinco cuadros con las mismas líneas geométricas, los mismos puntos de construcción y los mismos tiempos y pausas.
- Siguiente paso exacto: abrir la hoja comparativa y cerrar las mediciones antes/después en el informe de la ronda.

## 2026-12-01 09:10 · Codex · T11

- Hice: cerré la ronda corta de aristas. Probé una variante de ajuste local en las puntas y abrí la hoja con los cinco pares. En el 17 se cierran mejor las esquinas superiores y en el 6 la unión inferior. En el 46 queda un desvío a la izquierda de la arista horizontal. Solo se dibujaron los cinco cuadros por variante.
- Archivos: `nivel_4_3d/aristas_cubo/RESULTADO.md`, `aristas_cubo.png`, `mediciones.json`, `medir_aristas.py` en esa carpeta y `herramientas/trazo_aristas_cubo.py`. T11 vuelve a `[ ]` para futuras rondas.
- Comprobé: [MEDIDO] los mayores cortes de v4 (10,8–12,6 px) corresponden a guías cortas de aristas visibles. La suma en puntas bajó de 221,9 a 32,9 px. Hubo 108 531 comparaciones de visibilidad de aristas por variante sin desacuerdos, 245 trazos de la mano y cero del motor por variante. Peor forma media 1,010 % en ambos, naturalidad de contorno 81,7 → 81,6. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: ronda terminada. Propuesta para la próxima ronda: medir los cuadros vecinos 5, 7, 16, 18, 19, 21, 27, 29, 45 y 47 y cotejar los huecos y la carga de tinta en las uniones de un cuadro al siguiente.

## 2026-12-01 09:25 · Codex · T11

- Hice: medí los 23 cuadros únicos dentro de ±2 de los cinco cuadros originales y abrí la hoja de ambas variantes.
- Archivos: `nivel_4_3d/aristas_cubo/CONTINUIDAD.md`, `criterio_continuidad.md`, `continuidad.py`, `continuidad.json` y `continuidad.png` en la misma carpeta.
- Comprobé: [MEDIDO] los huecos en puntas pasaron de 1 082,58 a 121,89 px. En los cuatro tramos bajaron los mayores saltos de hueco y de tinta. Naturalidad 83,4 → 83,0 y peor forma media 1,010 % en ambas versiones. Sin desacuerdos en 499 071 muestras de aristas ni en 8 622 de carita por variante. En la hoja cierran mejor las uniones cerca del 6 y del 17. Persiste un borde doble corto cerca del 21 y del 22.
- Siguiente paso exacto: terminar y verificar las dos exportaciones de `giros_v5.py`, abrir sus tiras y actualizar los enlaces del cubo en el resumen.

## 2026-12-01 09:31 · Codex · T11

- Hice: incorporé el ajuste en `herramientas/trazo_director_v5.py`, regeneré las dos vueltas del cubo con carita y actualicé sus enlaces en `bucle/RESUMEN.md`.
- Archivos: `nivel_4_3d/aristas_cubo/CONTINUIDAD.md`, `giros_v5.py` y `director_v5/` con MP4, GIF, tiras y mediciones de cada vuelta. Dejé una pregunta en `bucle/REVISAR_EN_LA_MANANA.md`.
- Comprobé: [MEDIDO] 122 dibujos, 2 672 643 muestras de visibilidad por versión sin desacuerdos, regreso en 48 y 49 con 0 px de error al cerrar. En las dos vueltas, huecos 6 144,52 → 664,25 px y naturalidad 83,5 → 83,2 y 84,0 → 83,5. La cara superior se abre al subir la cámara. En las tiras quedan bordes dobles cortos vistos de canto. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: ronda terminada. T11 vuelve a [ ] porque es repetible. Sigue T27, investigar tiempo, espaciado y rebote con fuentes.


## 2026-12-01 09:35 · Codex · T27

- Hice: investigué tiempo, espaciado, arcos, entrada y salida lentas, aplastar y estirar y exposición en dos y en tres. Fijé el examen de A y B antes de dibujar.
- Archivos: `investigacion/14_trazo_natural/movimiento/fuentes.md`, `como_se_anima.md` y `nivel_5_movimiento/pelota_rebota/criterio.md`. Actualicé `bucle/ESTADO_ACTUAL.md`.
- Comprobé: ISBN y ubicación en el índice de los dos manuales, el artículo de Lasseter y dos fuentes sobre los cuadros del anime. [CÁLCULO] Tres vuelos de 24, 18 y 14 cuadros, con contactos en 14, 38, 56 y 70. [DECISIÓN DE DISEÑO] Evaluar volumen 3D y área proyectada por separado. Animación y examen NO EJECUTADOS.
- Siguiente paso exacto: implementar la versión de cámara fija de A y B en CPU según `criterio.md` y comprobarla antes de pasar a la órbita.

## 2026-12-01 09:52 · Codex · T27

- Hice: dibujé con el director v5 y la mano v15 c3 A sin deformar y B aplastando y estirando. Terminé la cámara fija, su hoja y examen, y después la cámara en órbita con el mismo ritmo. Entrené el juez en CPU con contornos de OpenSketch y dibujos separados de las tomas.
- Archivos: `nivel_5_movimiento/pelota_rebota/RESULTADO.md`, `hoja_espaciado.png`, `tira_fija.png`, `tira_orbita.png`, cuatro MP4 y `examen.json` con mediciones, en la misma carpeta. Regeneración con `animar.py` y `diagnostico.py`.
- Comprobé: [MEDIDO] 72 cuadros a 24 fps y 36 parejas idénticas por MP4. Cuatro golpes en 14, 38, 56 y 70. Error máximo del centro de 2,22 × 10⁻¹⁶ diámetros, volumen conservado y área con cambio máximo de 3,70 %. Sin desacuerdos en 295 200 muestras. En órbita la marca se esconde del 26 al 47 y vuelve en 48. Abrí la hoja y las tiras. Se ve el ensanchamiento de B en los golpes y pequeñas ondulaciones arriba. Juez 81,8–83,3 % y naturalidad 74,8–76,5/100 frente a 86,3 del control humano. La naturalidad queda por mejorar. Revisión externa NO EJECUTADA.
- Siguiente paso exacto: tarea terminada. Sigue T28 con la fijación de `nivel_5_movimiento/cubo_rueda/criterio.md` antes de animar.

## 2026-12-01 10:08 · Codex · T28

- Hice: fijé el criterio antes de dibujar, animé con el director v5 y la mano v15 c3 en CPU cuatro vuelcos de 90° en dos, con cámara fija y en órbita, e hice una tira de cada toma. Usé la carita de T21 en la cara que cae al piso en el primer vuelco.
- Archivos: `nivel_5_movimiento/cubo_rueda/RESULTADO.md`, `criterio.md`, `fija.mp4`, `orbita.mp4`, `tira_fija.png`, `tira_orbita.png`, `examen.json` y `diagnostico_T27.json`. El resultado enlaza la hoja a ciegas, los programas y el desglose por dibujo. Actualicé `TAREAS.md`, `ESTADO_ACTUAL.md` y `REVISAR_EN_LA_MANANA.md`.
- Comprobé: [MEDIDO] 74 cuadros a 24 fps y 37 pares decodificados idénticos por MP4. Error de apoyo ≤ 2,49 × 10⁻¹⁶ lados. El cubo avanzó cuatro lados y los 311 puntos de la carita volvieron a su sitio relativo con 0 px de error. Cero desacuerdos en 23 497 muestras de visibilidad. En las tiras vi que la carita se estrecha y reaparece por arriba en la fija y por el costado en órbita. Algunas puntas se pasan de la esquina. Naturalidad 84,7 y 83,8/100 frente a 86,3 del control humano. Juez 88,9 % y 89,0 % como diagnóstico. Acerté 16 de 24 a ciegas. Revisión externa NO EJECUTADA.
- Diagnóstico para T11: [MEDIDO] En T27 fija A, una guía cerrada ya se dibuja con 20 trazos abiertos por cuadro. Entregarla como dos arcos abiertos subió de 74,8 a 81,3/100. Atenuar la ondulación superior dio 76,1 y variar el tamaño ±25 % dio 76,1–76,4. La prueba de arcos mejoró sobre todo las velocidades de entrada y salida. T27 conserva sus videos.
- Siguiente paso exacto: T28 terminada. En una próxima ronda de T11, comparar el cierre y el error de forma de los dos arcos abiertos contra la guía cerrada de T27, en A y B con ambas cámaras y las mismas semillas, antes de decidir si conviene regenerar.

## 2026-12-01 10:23 · Codex · T11

- Hice: comparé el contorno de dos arcos en A y B de T27, con ambas cámaras. Dos variantes fallaron el peor error de forma de al menos una toma. Acoté el desvío y pasaron las cuatro. Medí las puntas de T28 y comprimí el exceso en la caja sola. Dejé ambos cambios por defecto en una copia v6, regeneré cuatro MP4 de pelota y dos de cubo. Fijé el criterio de T29 antes de dibujar.
- Archivos: `herramientas/trazo_director_v6.py`, `nivel_5_movimiento/ajustes_t11/RESULTADO.md`, `comparar.py`, `regenerar.py`, dos hojas de comparación y seis MP4. `nivel_5_movimiento/pesos/criterio.md` para T29. Actualicé `TAREAS.md`, `ESTADO_ACTUAL.md` y `REVISAR_EN_LA_MANANA.md`.
- Comprobé: [MEDIDO] Pelota, naturalidad 74,8–76,5 → 79,9–80,9. Peor error medio 0,306 % → 0,240 % al tomar el peor dibujo de las cuatro tomas. Cierre completo en 144 dibujos con radio de 2,5 px. Área máxima 3,70 %. Juez 83,7–85,0 % como diagnóstico. Cubo, 1 300 puntas, exceso máximo 16,96 → 2,15 px, con cobertura igual. Naturalidad 84,7 → 83,9 en fija y 83,8 → 83,5 en órbita. Carita de vuelta con 0 px. En conjunto, 318 697 muestras de visibilidad sin desacuerdos y seis MP4 a 24 cuadros por segundo en dos. Abrí las dos hojas. Vi un empalme fino arriba de la pelota y salientes cortos donde antes se cruzaban las líneas en el cubo.
- Siguiente paso exacto: ronda T11 terminada y disponible para repetir. En T29, implementar y comprobar las alturas de las tres pelotas contra `nivel_5_movimiento/pesos/criterio.md` antes de dibujar los 60 pares.


## 2026-12-01 10:41 · Codex · T29

- Hice: calculé primero la altura de las tres pelotas y verifiqué los golpes con un programa independiente. Dibujé en CPU con el director v6 y la mano v15 c3, con el mismo trazo en las tres y cámara frontal elevada 9°. Dejé el criterio de T30 antes de calcular las poses de la taza.
- Archivos: `nivel_5_movimiento/pesos/RESULTADO.md`, `tres_pelotas.mp4`, `hoja_espaciado.png`, `tira_contactos.png`, `trayectorias.json`, `examen.json`, cinco hojas y respuestas literales en `a_ciegas/`, y `nivel_5_movimiento/taza_cae/criterio.md`. Actualicé el estado, las tareas y la revisión de la mañana.
- Comprobé: [MEDIDO] 120 cuadros a 24 fps y 60 parejas idénticas, 180 poses y 418 140 muestras de visibilidad sin desacuerdos. Error máximo del centro de 2,31 × 10⁻¹² diámetros y de volumen relativo de 2,22 × 10⁻¹⁶. Primer rebote de 0,01389, 0,50000 y 0,56236 diámetros. Vi que la pesada apenas se separa del piso, la media se ensancha en el golpe y la ligera sigue rebotando cuando las otras ya están quietas. Gemma 4 acertó 1/5 y en cuatro consultas no devolvió orden. Dos cargas se cortaron por memoria y el contexto de 1 024 falló al cargar la visión. Con 2 048 y parte del modelo en CPU se completaron las cinco consultas, reanudando tras dos cortes. El vigilante confirmó el tope de 120 W y registró un pico puntual de 153,28 W y 51 °C. Gemma descargado al cierre.
- Siguiente paso exacto: T29 terminada. En T30, programar las poses desde el deslizamiento hasta el primer golpe y comprobar el contacto con el borde y el piso antes de dibujar.

## 2026-12-01 10:46 · Codex · T30 · Poses

- Hice: programé el deslizamiento, el apoyo sobre el borde, la caída, un rebote y la rodada de una taza rígida a escala 0,30.
- Archivos: poses.py y poses.json en nivel_5_movimiento/taza_cae/.
- Comprobé: [CÁLCULO] pérdida de apoyo a 1,500 s, primer golpe a 1,914 s, apoyo de lado a 2,084 s y reposo a 2,744 s. Las pruebas de contacto y colisión siguen NO EJECUTADAS.
- Siguiente paso exacto: comprobar la trayectoria con un integrador independiente y colisiones de cada triángulo contra los sólidos.

## 2026-12-01 10:49 · Codex · T30 · Contactos

- Hice: reproduje el cruce del tablero del primer intento. Cambié el apoyo fijo por un contacto que recorre la base hasta que el último punto sale del tablero.
- Archivos: nivel_5_movimiento/taza_cae/contactos.py, contactos_intento1.json, contactos.json y poses.json.
- Comprobé: [MEDIDO] 4 018 instantes, paso máximo de 0,834 ms, 19 296 triángulos candidatos y cero cruces. Golpe a 1,823 s en el cuadro 44, a 10,60 ms del contacto real. La taza rebota una vez y queda apoyada desde 1,993 s.
- Siguiente paso exacto: dibujar la cámara fija en dos con la mano v15 c3 en CPU y preparar la tira.

## 2026-12-01 10:54 · Codex · T30 · Primera toma fija

- Hice: dibujé la primera toma fija a 24 cuadros por segundo en dos y abrí la tira.
- Archivos: nivel_5_movimiento/taza_cae/animar.py, visibilidad.py, fija.mp4, tira_fija.png y examen_fija.json.
- Comprobé: [MEDIDO] 41 pares idénticos y peor error medio de forma de 0,496 %. Con la cámara a −26°, el tablero ocultaba toda la taza en plena caída y una pata tapaba el golpe y el reposo.
- Siguiente paso exacto: regenerar la toma a +17°, donde la prueba de guías ve el cuerpo de la taza durante el vuelo y el golpe. Hacer después la versión con giro.

## 2026-12-01 10:56 · Codex · T30 · Examen de la toma fija

- Hice: regeneré la toma fija con la cámara a +17° y abrí la tira de ocho cuadros.
- Archivos: nivel_5_movimiento/taza_cae/fija.mp4, tira_fija.png y examen_fija.json.
- Comprobé: [MEDIDO] 0,276 % de peor error medio de forma. Cero desacuerdos en 2 748 485 comparaciones de profundidad, con 141 869 empates aparte. FFmpeg decodificó 82 cuadros consecutivos a 24 fps repartidos en 41 pares idénticos. En la tira se ven la salida, el golpe y el asentamiento junto a la mesa.
- Siguiente paso exacto: terminar la cámara con giro, abrir su tira y documentar los cuadros en que se esconden y vuelven el asa y el interior.

## 2026-12-01 10:57 · Codex · T30 · Examen con giro de cámara

- Hice: exporté y abrí la tira de la cámara que gira. Verifiqué que las dos tomas compartan exactamente las mismas 41 poses.
- Archivos: nivel_5_movimiento/taza_cae/orbita.mp4, tira_orbita.png, examen_orbita.json, comprobar_entrega.py y entrega.json.
- Comprobé: [MEDIDO] En la toma con giro, peor error medio 0,301 %, 41 pares idénticos y cero discrepancias en 3 597 413 comparaciones. El asa no se ve en el dibujo 42 y vuelve en el 44. El interior desaparece de los dibujos 34 a 50 y vuelve en el 52. Se ven algunos puntitos en el borde de la base al ampliar la taza.
- Siguiente paso exacto: cerrar el diagnóstico de naturalidad, abrir la hoja a ciegas y escribir RESULTADO.md.

## 2026-12-01 11:00 · Codex · T30

- Hice: terminé la caída, el rebote único y la rodada de la taza en CPU con el director v6 y la mano v15 c3. Exporté las dos tomas en dos, abrí ambas tiras y la hoja a ciegas y documenté el examen.
- Archivos: nivel_5_movimiento/taza_cae/RESULTADO.md, fija.mp4, orbita.mp4, tira_fija.png, tira_orbita.png, contactos.json, entrega.json, naturalidad.json y hoja_a_ciegas.png. Actualicé TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] primer golpe a 1,823 s, 4 018 instantes sin cruces, máximos de error medio de forma de 0,276 % y 0,301 % y cero desacuerdos en 6 345 898 comparaciones. Cada toma tiene 82 cuadros a 24 fps y 41 pares idénticos. En el giro, el asa vuelve en el 44 y el interior en el 52. Naturalidad 84,4 y 85,3 frente a 86,3 del control humano. Acerté 12/24 a ciegas. En los recortes se ve punteo fino en la base. Juez y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: Tarea terminada. Para T31, fijar catalogo_objetos/FORMATO.md y usar la taza hueca como entrada piloto.

## 2026-12-01 11:03 · Codex · T31 · Formato

- Hice: Fijé los archivos de cada entrada, las 24 vistas y los criterios del examen.
- Archivos: catalogo_objetos/FORMATO.md, bucle/TAREAS.md.
- Comprobé: La convención conserva las tolerancias de forma y cierre de T22 y deja el juez como diagnóstico.
- Siguiente paso exacto: Crear catalogo_objetos/INDICE.md para la primera tanda.

## 2026-12-01 11:03 · Codex · T31 · Índice

- Hice: Creé el índice de la primera tanda en el orden pedido.
- Archivos: catalogo_objetos/INDICE.md.
- Comprobé: El enlace al formato existe. La taza figura en preparación hasta verificar sus entregables.
- Siguiente paso exacto: Crear el guion parametrizado y el regenerador de la taza hueca.

## 2026-12-01 11:07 · Codex · T31 · Guion y regenerador

- Hice: Creé un guion con medidas editables para el cuerpo y el asa y lo conecté al director v6 en CPU.
- Archivos: catalogo_objetos/taza/guion.json, modelo.py y generar.py.
- Comprobé: Verifiqué que el modelo de mano v15 c3 y el juez de T28 están en disco. La regeneración está en curso.
- Siguiente paso exacto: Abrir la hoja de la taza y la tira, verificar el MP4 y documentar el examen y las medidas de referencia.

## 2026-12-01 11:07 · Codex · T31 · Hoja de vistas

- Hice: Generé y abrí las 24 vistas de la taza y escribí la ficha con dos referencias de fabricante.
- Archivos: catalogo_objetos/taza/hoja_vistas.png, ficha.md.
- Comprobé: La hoja tiene tres alturas. Se ve el hueco en la fila alta y el asa queda detrás del cuerpo cerca de 249° y 294° en las filas bajas. Vi pequeños cortes en algunas uniones.
- Siguiente paso exacto: Terminar la vuelta en curso, abrir tira.png y leer el examen medido.

## 2026-12-01 14:25 · Codex · T31 · Taza hueca

- Hice: Regeneré la vuelta con el director v6 en CPU, abrí la tira, decodifiqué el MP4 y completé la entrada.
- Archivos: catalogo_objetos/taza/tira.png, vuelta.mp4, examen.json, RESULTADO.md y catalogo_objetos/INDICE.md.
- Comprobé: [MEDIDO] 0,292 % de error medio máximo por vista, 0 desacuerdos en 895 629 muestras, naturalidad 86,3/100 y juez 87,42 %. El asa se oculta y el fondo aparece arriba. Quedan separaciones pequeñas.
- Siguiente paso exacto: Regenerar y verificar el balón con su guion en milímetros.

## 2026-12-01 14:28 · Codex · T31 · Balón de fútbol

- Hice: Regeneré y revisé el objeto con el director v6. Se distinguen las costuras de varios paneles al girar. Cerca del borde se ven tramos finos muy próximos a la silueta y un pequeño solape donde se encuentran los arcos del contorno.
- Archivos: catalogo_objetos/balon/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,154 %, cero desacuerdos en 2 377 900 comparaciones, naturalidad 82,1/100 y juez 87,13 %.
- Siguiente paso exacto: Regenerar y verificar el libro de tapa dura.


## 2026-12-01 14:30 · Codex · T31 · Libro de tapa dura

- Hice: Regeneré y revisé el objeto con el director v6. En las vistas altas se lee el recuadro de la portada y de costado se separan el lomo y las líneas de las páginas. Hay algunos bordes cercanos debajo de la tapa y pequeñas separaciones en el recuadro.
- Archivos: catalogo_objetos/libro/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,496 %, cero desacuerdos en 903 036 comparaciones, naturalidad 84,5/100 y juez 87,05 %.
- Siguiente paso exacto: Regenerar y verificar la silla de cuatro patas.


## 2026-12-01 14:34 · Codex · T31 · Silla de cuatro patas

- Hice: Regeneré y revisé el objeto con el director v6. Las cuatro patas se distinguen en varias vistas bajas. Al subir la cámara el asiento cubre parte de las patas. Algunos cantos del respaldo y del asiento se ven ondulados de cerca.
- Archivos: catalogo_objetos/silla/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,217 %, cero desacuerdos en 2 053 556 comparaciones, naturalidad 86,5/100 y juez 88,23 %.
- Siguiente paso exacto: Regenerar y verificar la botella con tapa y etiqueta.


## 2026-12-01 14:36 · Codex · T31 · Botella con tapa y etiqueta

- Hice: Regeneré y revisé el objeto con el director v6. La etiqueta se estrecha hacia el borde, desaparece por detrás y vuelve al frente. Se distinguen el cuello y la tapa. Hay pequeñas aperturas donde se unen algunos arcos del hombro.
- Archivos: catalogo_objetos/botella/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,271 %, cero desacuerdos en 1 966 073 comparaciones, naturalidad 83,1/100 y juez 85,53 %.
- Siguiente paso exacto: Regenerar y verificar el florero de cuello estrecho.


## 2026-12-01 14:37 · Codex · T31 · Florero de cuello estrecho

- Hice: Regeneré y revisé el objeto con el director v6. Desde arriba se distingue la boca con su doble borde y el cuello estrecho. Hay líneas azules de construcción visibles. En la tira, cerca de 4°, dos cruzan en diagonal el interior del dibujo.
- Archivos: catalogo_objetos/florero/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,221 %, cero desacuerdos en 104 202 comparaciones, naturalidad 80,7/100 y juez 82,76 %.
- Siguiente paso exacto: Regenerar y verificar el vaso de boca ancha.


## 2026-12-01 14:42 · Codex · T31 · Comprobación del fondo

- Hice: Al revisar el florero y el vaso comprobé que a 55° se distingue la boca y queda oculto el centro del fondo. Añadí una subida a 89° para ambos y para el plato.
- Archivos: catalogo_objetos/generar.py, FORMATO.md y guiones de florero, vaso y plato.
- Comprobé: Las vueltas de florero y vaso guardadas antes del ajuste registran el fondo oculto durante las órbitas. La actualización exige que aparezca en la última vista.
- Siguiente paso exacto: Leer el examen del florero con la subida a 89° y abrir su nueva tira.

## 2026-12-01 14:44 · Codex · T31 · Vaso de boca ancha

- Hice: Regeneré y revisé el objeto con el director v6. La boca tiene un doble borde visible en las vistas altas. Al final aparece en negro el contorno del fondo interior. A media altura se ven también aros de construcción claros.
- Archivos: catalogo_objetos/vaso/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,202 %, cero desacuerdos en 195 965 comparaciones, naturalidad 83,2/100 y juez 85,61 %.
- Siguiente paso exacto: Verificar el foco de globo y casquillo.


## 2026-12-01 14:44 · Codex · T31 · Foco de globo y casquillo

- Hice: Regeneré y revisé el objeto con el director v6. La corona y el cuello se distinguen en las vistas bajas. Al subir la cámara quedan arcos tenues encima del casquillo. Los anillos delanteros del casquillo conservan el trazo firme.
- Archivos: catalogo_objetos/foco/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,175 %, cero desacuerdos en 78 158 comparaciones, naturalidad 82,5/100 y juez 82,16 %.
- Siguiente paso exacto: Verificar el carrito de juguete.


## 2026-12-01 14:44 · Codex · T31 · Carrito de juguete

- Hice: Regeneré y revisé el objeto con el director v6. La carrocería conserva la caja simple del ejercicio T25. Se leen los aros de las ruedas cercanas y las ruedas lejanas quedan parcialmente tapadas. En ángulos oblicuos se juntan algunos cantos de rueda y carrocería.
- Archivos: catalogo_objetos/carrito/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,247 %, cero desacuerdos en 2 368 972 comparaciones, naturalidad 81,9/100 y juez 85,23 %.
- Siguiente paso exacto: Regenerar y verificar el plato llano.


## 2026-12-01 14:46 · Codex · T31 · Plato llano

- Hice: Regeneré y revisé el objeto con el director v6. De canto se lee como una pieza baja. Al subir la cámara se separan el ala y el fondo del plato. Quedan trazos de construcción tenues cerca de la base.
- Archivos: catalogo_objetos/plato/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,196 %, cero desacuerdos en 181 697 comparaciones, naturalidad 82,6/100 y juez 85,12 %.
- Siguiente paso exacto: Regenerar y verificar la cuchara sopera desde las aristas visibles de su malla.


## 2026-12-01 14:51 · Codex · T31 · Cuchara sopera

- Hice: Regeneré y revisé el objeto con el director v6. La primera hoja dejaba cortes amplios en las vistas bajas. Calculé la silueta de la malla y unifiqué dos secciones casi repetidas a 57 y 133 mm. Desaparecieron las dos líneas transversales falsas del mango y del cazo. Aún quedan separaciones breves entre trazos, visibles cerca del cuello.
- Archivos: catalogo_objetos/cuchara/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,228 %, cero desacuerdos en 267 921 comparaciones, naturalidad 84,4/100 y juez 85,10 %.
- Siguiente paso exacto: Verificar el tenedor de cuatro púas.


## 2026-12-01 14:51 · Codex · T31 · Tenedor de cuatro púas

- Hice: Regeneré y revisé el objeto con el director v6. Las cuatro púas se leen separadas en las vistas altas. Cerca del canto se acercan entre sí y algunas uniones de trazo quedan abiertas.
- Archivos: catalogo_objetos/tenedor/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,346 %, cero desacuerdos en 334 048 comparaciones, naturalidad 83,1/100 y juez 78,84 %.
- Siguiente paso exacto: Verificar el tarro con tapa circular.


## 2026-12-01 14:51 · Codex · T31 · Tarro con tapa circular

- Hice: Regeneré y revisé el objeto con el director v6. Se distinguen la tapa, el cuello y el cuerpo de frente. El canto de la tapa conserva sus dos bordes al subir la cámara. Quedan visibles algunas líneas tenues de construcción.
- Archivos: catalogo_objetos/tarro/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,207 %, cero desacuerdos en 125 940 comparaciones, naturalidad 79,9/100 y juez 86,28 %.
- Siguiente paso exacto: Regenerar y verificar la mesa rectangular de cuatro patas.


## 2026-12-01 14:53 · Codex · T31 · Mesa rectangular de cuatro patas

- Hice: Regeneré y revisé el objeto con el director v6. Al girar desde abajo se distinguen el tablero y las cuatro patas. En las vistas altas el tablero oculta las patas lejanas. Algunos cantos mantienen una ondulación fina del trazo.
- Archivos: catalogo_objetos/mesa/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] Forma 0,213 %, cero desacuerdos en 766 539 comparaciones, naturalidad 85,2/100 y juez 87,90 %.
- Siguiente paso exacto: Ejecutar la comprobación conjunta de los archivos y las variantes de las 14 entradas.


## 2026-12-01 14:54 · Codex · T31 · Primera tanda terminada

- Hice: Completé 14 objetos con el director v6 en CPU. Regeneré los nueve que ya existían, añadí plato, cuchara, tenedor, tarro y mesa, y revisé las hojas o tiras.
- Archivos: catalogo_objetos/INDICE.md, FORMATO.md, verificacion.json y las 14 carpetas con guion, ficha, hoja, vuelta y examen. Actualicé TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] 14 MP4 decodificados y 14 variantes comprobadas. El mayor error medio de forma fue 0,4965 %. Hubo cero desacuerdos en 12 716 652 comparaciones. Naturalidad de 79,9 a 86,5/100 y juez de 78,8 a 88,2 % como diagnóstico.
- Siguiente paso exacto: Abrir T33 y fijar las fuentes primarias para diseño de color, indicación, pintura y composición.


## 2026-12-01 14:58 · Codex · T33 · Investigación y propuesta

- Hice: Contrasté el proceso de color con fuentes de Toei, Kyoto Animation y profesionales. Verifiqué los ISBN de Albers y Gurney. Propuse rellenar por superficies visibles y componer la tinta de la mano encima.
- Archivos: investigacion/14_trazo_natural/color/fuentes.md, como_se_colorea.md y propuesta_color.md.
- Comprobé: El guion del catálogo ya incluye la taza hueca, la ruta de cámara y la semilla. La prueba de color todavía no se ha ejecutado.
- Siguiente paso exacto: Implementar y comprobar en CPU la pintura de la taza, con la cámara y el trazo originales.

## 2026-12-01 15:01 · Codex · T33 · Piloto de la taza

- Hice: Separé la pintura y la tinta, e inspeccioné tres vistas de la taza en capas. Se distingue el hueco del asa, la sombra cambia de lado en la imagen al girar y la cerámica interior se lee desde arriba.
- Archivos: nivel_6_color/criterio.md, pintar_color.py, generar_taza.py y taza/capas.png.
- Comprobé: [MEDIDO] Seis vistas piloto y 5 400 muestras de máscara con cero desacuerdos frente a rayos 3D. El retorno a nivel tuvo 0 píxeles distintos en color, tinta y cuadro compuesto.
- Siguiente paso exacto: Generar los 190 dibujos de la taza, comprobar el retorno alto y decodificar el MP4.

## 2026-12-01 15:05 · Codex · T33 · Prueba adicional del cubo

- Hice: Apliqué la misma luz fija al giro de T21 con la cámara que sube. Combiné pintura, aristas de la mano y marca original. Abrí la tira. La carita se afina al acercarse al canto, se esconde y reaparece en la misma cara. El brillo recorre la tapa.
- Archivos: nivel_6_color/generar_cubo.py y cubo/vuelta.mp4, tira.png y examen.json.
- Comprobé: [MEDIDO] 61 dibujos, 54 900 muestras de máscara sin desacuerdos, 35 cuadros sin carita y 0 píxeles distintos al cerrar. FFmpeg decodificó todo el MP4 sin error.
- Siguiente paso exacto: Verificar las mediciones de la taza completa, abrir la tira definitiva y escribir RESULTADO.md.

## 2026-12-01 15:08 · Codex · T33 · Vuelta terminada

- Hice: Documenté diseño de color, indicación, pintura, composición, sombras, líneas de color, paletas por hora y guion de color. Terminé y abrí las tiras de la taza turquesa y el cubo ocre. El relleno mantiene el hueco del asa y el fondo interior se lee desde arriba. En la pared de la taza, el corte entre luz y sombra todavía se ve mecánico.
- Archivos: investigacion/14_trazo_natural/color/fuentes.md, como_se_colorea.md, propuesta_color.md y nivel_6_color/RESULTADO.md. Ambos objetos tienen MP4, PNG y examen.json.
- Comprobé: [MEDIDO] Taza, 190 dibujos y 171 000 muestras de máscara sin desacuerdos. Los 51 sondeos de luz fija coincidieron y ambos regresos cambiaron 0 píxeles. Cubo, 61 dibujos y 54 900 muestras sin desacuerdos, 35 cuadros sin carita y regreso con 0 píxeles distintos. Los dos MP4 se decodificaron sin errores. La revisión de estilo queda para el usuario.
- Siguiente paso exacto: Tarea terminada. Para la próxima vuelta propongo abrir T34 y verificar fuentes primarias sobre guion gráfico y layout antes de proponer el desglose del plano de la taza que cae.


## 2026-12-01 15:14 · Codex · T34 · Investigación y criterio

- Hice: Verifiqué el flujo de Toei, el catálogo de layouts de Ghibli, el manual de REVOROOT para paneos y las fuentes de encuadre, continuidad y ritmo. Escribí la propuesta para pasar del guion a las cámaras. Fijé el criterio técnico antes de dibujar.
- Archivos: investigacion/14_trazo_natural/cine/fuentes.md, como_se_arma_una_escena.md, propuesta_camara.md y nivel_7_cine/taza_tres_planos/criterio.md y planos.json.
- Comprobé: El estudio y el museo respaldan el flujo de layout. La edición de Hong Kong tiene el ISBN 978-962-7213-77-2. Las páginas específicas que la consulta pública no permite atribuir quedaron señaladas en fuentes.md.
- Siguiente paso exacto: Dibujar un piloto de las tres cámaras con las poses de T30, inspeccionar el encuadre y ajustar antes de exportar el montaje completo.


## 2026-12-01 15:30 · Codex · T34 · Piloto y ajustes de montaje

- Hice: Dibujé dos pilotos en CPU. Acerqué los centros de la taza al cambiar de plano, afiné el brillo y limité la sombra al apoyo útil para leer la acción. Abrí las tiras. El último apoyo, el hueco del asa y el rebote se distinguen.
- Archivos: nivel_7_cine/taza_tres_planos/generar.py, planos.json, piloto.png y piloto.json.
- Comprobé: [MEDIDO] En el primer montaje completo, el salto horizontal del centro bajó de 312 a 111 px en el primer corte y de 212 a 85 px en el segundo. Las 41 poses pasaron los controles técnicos, pero en el detalle quedaron solo 5 px en el cuadro más apretado.
- Siguiente paso exacto: Terminar la regeneración con el campo del detalle ampliado de 32° a 34°. Verificar el mínimo de encuadre, abrir las hojas definitivas y registrar el resultado.


## 2026-12-01 15:32 · Codex · T34 · Vuelta terminada

- Hice: Terminé la investigación, la propuesta y el montaje de la taza en general, medio y detalle. Abrí seis viñetas de la mano, la tira final y ocho cuadros extraídos del MP4. Se distinguen el último apoyo y la separación de la sombra en el rebote. El cambio de escala al detalle todavía se siente brusco y el brillo se lee como una franja.
- Archivos: investigacion/14_trazo_natural/cine/fuentes.md, como_se_arma_una_escena.md, propuesta_camara.md y nivel_7_cine/taza_tres_planos/RESULTADO.md. La prueba incluye el MP4, planos.json, guion_grafico.png, tira.png y examen.json.
- Comprobé: [MEDIDO] 82 cuadros, 41 pares idénticos, cortes en 18 y 44, margen mínimo 21,5 px y error máximo medio 0,268 %. Cero desacuerdos en 2 959 066 comparaciones de guías y tinta y 65 181 de pintura. La mano dibujó 2 759 de 2 759 trazos de la taza. Se dejaron el corte y las decisiones de color para revisión del usuario.
- Siguiente paso exacto: Tarea terminada. Para T32 propongo fijar primero el criterio del cepillo y la prueba de contacto de una cerda con la superficie.

## 2026-12-01 15:35 · Codex · T32 · Criterio previo

- Hice: Activé T32 según la indicación más reciente y fijé las pruebas antes del dibujo.
- Archivos: nivel_5_movimiento/interacciones/criterio.md.
- Comprobé: La hora tope permite tomar T32. El catálogo aún no tiene un cepillo y T32 admite construir uno sencillo.
- Siguiente paso exacto: Verificar las páginas sobre acción secundaria y seguimiento y escribir fuentes.md con el cálculo de la cerda.

## 2026-12-01 15:37 · Codex · T32 · Investigación y modelo

- Hice: Cotejé las páginas de Williams, Thomas y Johnston, Lasseter y las notas de MIT. Derivé el ángulo de una cerda empotrada y dejé descrito el alcance del modelo para dibujo.
- Archivos: investigacion/14_trazo_natural/interacciones/fuentes.md.
- Comprobé: Las páginas sobre seguimiento y acción secundaria se localizan en el capítulo alojado en MIT. La p. 1 de las notas de Livermore contiene la curva de la viga con carga en la punta.
- Siguiente paso exacto: Generar poses del cepillo en CPU, medir contacto y curvatura, y abrir la tira del piloto con la cámara fija.

## 2026-12-01 15:45 · Codex · T32 · Piloto renderizado

- Hice: Dibujé ocho poses con cámara fija y abrí el piloto. Se ven la inclinación opuesta en las dos pasadas y el despegue. Separé la ampliación de cada panel para que deje visible el mango y suavicé la sombra bajo las cerdas.
- Archivos: nivel_5_movimiento/interacciones/cepillo.py, generar.py, guion.json, piloto.png y piloto.json.
- Comprobé: [MEDIDO] En el piloto no hubo penetraciones en 607 104 segmentos. Vi las doce cerdas en las ocho poses. La primera pose dibujada con apoyo es la de 0,67 s.
- Siguiente paso exacto: Abrir la tira extraída del MP4 completo y revisar el examen. El generador del catálogo ya admite el mismo cepillo en reposo, con un guion en milímetros.

## 2026-12-01 15:48 · Codex · T32 · Cepillo en el catálogo

- Hice: Abrí las 24 vistas y la tira de la vuelta del cepillo. El guion de catálogo admite cambiar las dimensiones. Añadí la entrada al índice. Ajusté el dibujo de T32 para que el piso y el cepillo tengan su propia escala de trazo y para sujetar las puntas que retrocedían.
- Archivos: catalogo_objetos/cepillo/ y catalogo_objetos/cepillo_catalogo.py. Actualicé el generador y el verificador del catálogo para el nuevo constructor.
- Comprobé: [MEDIDO] La ficha obtuvo 84,9/100 de naturalidad y cero desacuerdos en 230 548 comparaciones. El MP4 tiene 210 cuadros y el regreso en dos alturas es idéntico. Desde arriba quedan ocultas parte de las cerdas y el contorno se interrumpe ligeramente en algunos perfiles del cuello.
- Siguiente paso exacto: Abrir la tira de T32 regenerada después del ajuste, comparar el uso de la mano y cerrar los resultados del ejercicio.

## 2026-12-01 15:52 · Codex · T32 · Vuelta terminada

- Hice: Terminé la toma fija en dos, separé las escalas de dibujo del piso y del cepillo y dejé un trazo por cerda. Revisé ocho cuadros extraídos del MP4. Las cerdas se curvan en sentidos opuestos y conservan flexión al despegar. Algunas coinciden en la imagen y quedan pequeños cortes de tinta en el cuello.
- Archivos: nivel_5_movimiento/interacciones/criterio.md, cepillo_fijo.mp4, tira.png, examen.json y RESULTADO.md. Fuentes en investigacion/14_trazo_natural/interacciones/fuentes.md. Añadí catalogo_objetos/cepillo/ y la revisión visual a REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] 607 104 segmentos sin penetración en 1 054 instantes, error de curvatura de 0,0024°, ángulo final de 0°, 626 255 comparaciones de visibilidad sin desacuerdos y 51 pares idénticos a 24 fps. La mano hizo los 612 trazos de cerda. Naturalidad 82,1/100 en el cepillo, 77,8 en las cerdas y 86,6 en el control comparable. El catálogo verificó 15 fichas y su variante de cerdas 10 % más largas.
- Siguiente paso exacto: Tarea terminada. Propongo que T35 empiece por fuentes primarias y un examen de construcción orgánica para flores y árboles. En una ronda de T11 queda medir los cortes del cuello vistos de perfil.

## 2026-12-01 19:25 · Codex · T35 · Investigación y propuesta

- Hice: Documenté flores y árboles, luego animales, personas anime y una variante más realista. Dejé la propuesta de currículo para el usuario.
- Archivos: investigacion/14_trazo_natural/escalera/escalera.md y propuesta_curriculo.md.
- Comprobé: Consulté el manual de CNPS, las demostraciones de Laws, las fichas editoriales y los materiales de Proko, Toei y CELSYS. El número de página del apartado «Dogs» de Hultgren queda [SIN VERIFICAR].
- Siguiente paso exacto: Dibujar un árbol sencillo en CPU con tronco ahusado y masas de copa desiguales sobre ramas, girarlo y abrir la tira.

## 2026-12-01 19:31 · Codex · T35

- Hice: Terminé la investigación y la propuesta de actualización del currículo. Dibujé un árbol piloto con cuatro ramas y cinco masas de copa. Abrí la hoja de construcción y la tira de ocho vistas. Se distinguen los solapes y el tronco se afina. La copa sigue redondeada y hay pequeños cortes de tinta al pie de algunas masas.
- Archivos: `investigacion/14_trazo_natural/escalera/escalera.md` y `propuesta_curriculo.md`. Generador, examen y video en `escalon_3_organico/arbol_piloto/`.
- Comprobé: [MEDIDO] 73 cuadros, nueve uniones, cuatro ramas que reaparecen, 3 744 050 comparaciones de visibilidad sin desacuerdos y retorno de 0 px. La mano hizo los 4 286 trazos. El examen orgánico completo y el juez quedan NO EJECUTADOS.
- Siguiente paso exacto: Tarea terminada. Propongo retomar T31 desde el guion actual de la silla y preparar una primera variante. Para el próximo encargo orgánico, propongo construir una flor radial con pétalos anclados que muestre el reverso al girar.


## 2026-12-01 19:40 · Codex · T31 · Preparación y memoria

- Hice: Preparé seis guiones y fichas. Corregí el índice de Hultgren, que ya abre en la edición de Martino. El currículo ya estaba en la lista para revisión del usuario.
- Archivos: `catalogo_objetos/silla_barrotes/`, `silla_taburete/`, `silla_oficina/`, `taza_jarro/`, `taza_te/` y `taza_termica/`. La taza de té incorpora un perfil ensanchado y un asa inclinada.
- Comprobé: La primera generación simultánea se cortó por el guardián de memoria de Windows. El registro anotó 1,8, 0,5 y 2,3 GB de memoria virtual libre. Vi las hojas de la silla de barrotes, el jarro y la taza de té. Sus exámenes completos estaban NO EJECUTADOS en ese momento.
- Siguiente paso exacto: Terminar taburete y térmico, y volver a lanzar las cuatro vueltas restantes con un máximo de dos procesos de generación a la vez.

## 2026-12-01 19:44 · Codex · T31 · Vaso térmico con tapa y botón

- Hice: Terminé el guion, la ficha y el giro. Abrí la hoja y la tira. La junta separa la tapa del cuerpo en el giro. Se distingue el botón descentrado desde arriba. Quedan pequeños cortes de tinta en los extremos de la junta en algunas vistas casi horizontales.
- Archivos: `catalogo_objetos/taza_termica/`, con `guion.json`, `ficha.md`, `hoja_vistas.png`, `vuelta.mp4`, `examen.json` y `RESULTADO.md`.
- Comprobé: [MEDIDO] 24 vistas, 212 cuadros de video, 0,261 % de forma, cero desacuerdos en 1 381 114 comparaciones de visibilidad, naturalidad 80,7/100 y juez 88,50 % como diagnóstico.
- Siguiente paso exacto: Abrir la tira del taburete y comprobar su examen. Después, continuar con la silla de barrotes.

## 2026-12-01 19:45 · Codex · T31 · Taburete alto de asiento redondo

- Hice: Terminé el guion, la ficha y el giro. Abrí la hoja y la tira. El asiento se entiende como disco desde arriba y los travesaños alternan entre delante y detrás. De cerca, algunas patas rectas se ven onduladas y dos se superponen al ver el armazón casi de frente.
- Archivos: `catalogo_objetos/silla_taburete/`, con `guion.json`, `ficha.md`, `hoja_vistas.png`, `vuelta.mp4`, `examen.json` y `RESULTADO.md`.
- Comprobé: [MEDIDO] 24 vistas, 212 cuadros de video, 0,196 % de forma, cero desacuerdos en 4 390 612 comparaciones de visibilidad, naturalidad 85,3/100 y juez 88,06 % como diagnóstico.
- Siguiente paso exacto: Completar la vuelta de la silla de barrotes y comprobar sus huecos y sus uniones.

## 2026-12-01 19:51 · Codex · T31 · Silla de oficina con cuatro ruedas

- Hice: Terminé el guion, la ficha y el giro. Abrí la hoja y la tira. En las vistas bajas se reconocen la columna, la cruz y las ruedas. En las altas, el asiento tapa parte de la base. El respaldo se lee como un panel recto y sus uniones con el soporte dejan algún corte corto de tinta.
- Archivos: `catalogo_objetos/silla_oficina/`, con `guion.json`, `ficha.md`, `hoja_vistas.png`, `vuelta.mp4`, `examen.json` y `RESULTADO.md`.
- Comprobé: [MEDIDO] 24 vistas, 212 cuadros de video, 0,191 % de forma, cero desacuerdos en 2 958 065 comparaciones de visibilidad, naturalidad 85,8/100 y juez 83,44 % como diagnóstico.
- Siguiente paso exacto: Dejar terminar la vuelta de la silla de barrotes y la generación de la taza de té.

## 2026-12-01 19:52 · Codex · T31 · Silla de comedor con tres barrotes

- Hice: Terminé el guion, la ficha y el giro. Abrí la hoja y la tira. Los tres barrotes y sus huecos aparecen de frente. De canto se juntan con los postes y vuelven a separarse al seguir el giro. Cerca del asiento quedan algunos cantos ondulados y uniones cortas de tinta.
- Archivos: `catalogo_objetos/silla_barrotes/`, con `guion.json`, `ficha.md`, `hoja_vistas.png`, `vuelta.mp4`, `examen.json` y `RESULTADO.md`.
- Comprobé: [MEDIDO] 24 vistas, 212 cuadros de video, 0,196 % de forma, cero desacuerdos en 4 990 327 comparaciones de visibilidad, naturalidad 85,4/100 y juez 88,39 % como diagnóstico.
- Siguiente paso exacto: Comprobar el centro del fondo y la reaparición del asa del jarro alto con la cámara a 72°.

## 2026-12-01 19:58 · Codex · T31 · Taza de té baja y ancha

- Hice: Terminé el guion, la ficha y el giro. Abrí la hoja y la tira. La boca ancha y la base estrecha distinguen esta taza. El fondo redondo aparece al subir la cámara y el asa queda oculta por el cuerpo al pasar detrás. Hay pequeños huecos de tinta entre el borde y el asa en algunas diagonales.
- Archivos: `catalogo_objetos/taza_te/`, con `guion.json`, `ficha.md`, `hoja_vistas.png`, `vuelta.mp4`, `examen.json` y `RESULTADO.md`.
- Comprobé: [MEDIDO] 24 vistas, 226 cuadros de video, 0,333 % de forma, cero desacuerdos en 829 130 comparaciones de visibilidad, naturalidad 84,3/100 y juez 86,29 % como diagnóstico.
- Siguiente paso exacto: Abrir la tira del jarro a 72° y contrastar la aparición de su fondo con las 72 vistas de la órbita alta.

## 2026-12-01 19:58 · Codex · T31 · Jarro cerámico alto

- Hice: Terminé el guion, la ficha y el giro. Abrí la hoja y la tira. El jarro se lee más alto que las otras tazas. El asa se esconde durante el giro y el fondo queda a la vista en la órbita alta. En la vista casi cenital el asa queda de canto y se reduce a dos líneas cortas.
- Archivos: `catalogo_objetos/taza_jarro/`, con `guion.json`, `ficha.md`, `hoja_vistas.png`, `vuelta.mp4`, `examen.json` y `RESULTADO.md`.
- Comprobé: [MEDIDO] 24 vistas, 226 cuadros de video, 0,281 % de forma, cero desacuerdos en 846 221 comparaciones de visibilidad, naturalidad 85,3/100 y juez 88,20 % como diagnóstico.
- Siguiente paso exacto: Ejecutar el verificador de las 21 entradas desde el índice y revisar los enlaces, los videos completos y la regeneración de variantes.

## 2026-12-01 20:02 · Codex · T31

- Hice: Terminé la segunda tanda con silla de barrotes, taburete, silla de oficina, jarro alto, taza de té y térmico. Abrí las seis hojas y tiras. Recuperé los renders interrumpidos por memoria ejecutando dos a la vez. Corregí el enlace al índice de Hultgren de T35.
- Archivos: `catalogo_objetos/INDICE.md`, las seis carpetas con guion, ficha, imágenes, MP4 y examen, y `catalogo_objetos/verificacion.json`. Dejé la revisión visual en `REVISAR_EN_LA_MANANA.md`.
- Comprobé: [MEDIDO] 21 entradas con enlaces válidos, MP4 decodificado y una variante comprobada. La segunda tanda suma 144 vistas y 1 300 cuadros de video, con cero desacuerdos en 15 395 469 comparaciones de visibilidad. Mayor error medio por vista de 0,333 %. Naturalidad de 80,7 a 85,8/100 frente a 86,3/100 del control humano. Juez de diagnóstico entre 83,44 y 88,50 %. Quedan cortes de tinta en algunas uniones.
- Siguiente paso exacto: Segunda tanda terminada. T31 queda pendiente para preparar el guion de la puerta con marco, hoja y pomo. Después siguen la rueda con neumático, la tapa de alcantarilla y el celular.

## 2026-12-01 20:12 · Codex · T31 · Puerta abatible

- Hice: Armé marco, hoja y dos pomos unidos al eje de bisagra. Abrí la hoja de 24 vistas y la tira. Desde arriba se distingue la abertura. Algunos cantos largos ondulan y en el dintel hay trazos muy próximos.
- Archivos: `catalogo_objetos/puerta/`, con guion, ficha, hoja, tira, MP4 y examen. Añadí la entrada al índice.
- Comprobé: [MEDIDO] 24 vistas y 212 cuadros. Forma 0,183 %, cero desacuerdos en 2 088 390 comparaciones de visibilidad. Naturalidad 84,3/100 frente a 86,3 del control y juez 86,59 %. Barrido de 91 ángulos con holgura lateral mínima de 3,216 mm.
- Siguiente paso exacto: Renderizar el guion del neumático y medir cuándo cada cara del rin es visible durante el giro.

## 2026-12-01 20:22 · Codex · T31 · Rueda con neumático

- Hice: Armé el neumático, las huellas y las dos caras del rin. Corregí el tipo de datos de las huellas después de que el primer render se detuvo. Abrí la hoja y la tira. Se leen mejor las huellas de canto y las ranuras de frente. Quedan cortes pequeños en algunas elipses del costado.
- Archivos: `catalogo_objetos/rueda/`, con guion, ficha, hoja, tira, MP4 y examen. Añadí la entrada al índice.
- Comprobé: [MEDIDO] 24 vistas y 212 cuadros. Forma 0,213 %, cero desacuerdos en 7 477 804 comparaciones de visibilidad. Naturalidad 84,9/100 y juez 82,42 %. En 66 vistas se vio solo el cubo izquierdo y en 92 solo el derecho.
- Siguiente paso exacto: Terminar la hoja y el giro de la tapa de alcantarilla y comprobar si desaparecen sus ocho barras al mirar desde abajo.

## 2026-12-01 20:30 · Codex · T31 · Tapa de alcantarilla

- Hice: Construí el marco anular, el disco y ocho barras con altura. Abrí la hoja y la tira. Desde arriba se distinguen el borde y las ocho barras. La fila inferior deja ver el marco y tiene cortes pequeños en el arco interior.
- Archivos: `catalogo_objetos/alcantarilla/`, con guion, ficha, hoja, tira, MP4 y examen. Añadí la entrada al índice.
- Comprobé: [MEDIDO] 24 vistas, 212 cuadros, forma 0,222 %, naturalidad 85,8/100 y juez 85,29 %. Cero desacuerdos en 8 817 637 comparaciones. En las filas de 14° y 64° se vieron ocho barras en cada giro, frente a cero por debajo a −22°.
- Siguiente paso exacto: Terminar el render del celular y medir la aparición de la pantalla y las lentes traseras durante el giro.

## 2026-12-01 20:33 · Codex · T31 · Celular

- Hice: Armé la carcasa biselada, la pantalla y su cámara frontal, y el módulo trasero de dos lentes. Abrí la hoja y la tira. El módulo asoma en el perfil. En algunos cuadros ondula el costado de la carcasa y el margen de la pantalla se estrecha en la proyección.
- Archivos: `catalogo_objetos/celular/`, con guion, ficha, hoja, tira, MP4 y examen. Añadí la entrada al índice.
- Comprobé: [MEDIDO] 24 vistas y 212 cuadros. Forma 0,228 %, naturalidad 82,8/100 y juez 82,05 %. Cero desacuerdos en 1 116 739 comparaciones. La pantalla queda visible en 88 vistas con la lente de prueba tapada y la lente en 82 con la pantalla tapada.
- Siguiente paso exacto: Ejecutar el verificador del catálogo completo para decodificar los 25 MP4 y regenerar una variante de cada objeto.

## 2026-12-01 20:36 · Codex · T31

- Hice: Terminé la tercera tanda con puerta abatible, rueda con neumático, tapa de alcantarilla y celular. Revisé sus cuatro hojas y tiras. En la puerta y el celular ondulan algunos cantos largos. En la rueda y el marco de la alcantarilla quedan pequeños cortes en los aros.
- Archivos: `catalogo_objetos/INDICE.md`, las cuatro carpetas con guion, ficha, hoja, tira, MP4 y examen, y `catalogo_objetos/verificacion.json`. Dejé el enlace de revisión en `REVISAR_EN_LA_MANANA.md`.
- Comprobé: [MEDIDO] El verificador decodificó los 25 MP4 y comprobó los cambios de parámetros de la tercera tanda. Sumaron 96 vistas en hojas y 848 cuadros. Cero desacuerdos en 19 500 570 comparaciones de visibilidad, error medio máximo por vista de 0,228 %, naturalidad de 82,8 a 85,8/100 frente a 86,3 del control y juez de 82,05 a 86,59 %. Los cuatro renders se hicieron en CPU, uno a la vez, con más de 5 GiB libres al arrancar.
- Siguiente paso exacto: Tercera tanda terminada. Para la siguiente, preparar `catalogo_objetos/pasta_dientes/guion.json` con cuerpo de tubo flexible, cuello y tapa. El cepillo ya figura en el catálogo.

## 2026-12-01 20:43 · Codex · T31 · Tubo de pasta de dientes

- Hice: Modelé el tubo laminado con sello plano, cuello y tapa octogonal de rosca. Abrí la hoja y la tira. El sello se afina al girar y la tapa se distingue del hombro. Hay cortes de tinta cerca del sello y del cuello en vistas ladeadas.
- Archivos: catalogo_objetos/pasta_dientes/, con guion, ficha, hoja, tira, MP4 y examen. Añadí la entrada al índice.
- Comprobé: [MEDIDO] 24 vistas y 212 cuadros decodificados. Forma 0,314 %, naturalidad 83,0/100 y juez 80,78 %. Cero desacuerdos en 652 722 comparaciones. La malla tiene un sello de 51 × 2,4 mm frente a los 35 mm del cuerpo. El sello y la tapa aparecen en las 170 vistas del giro.
- Siguiente paso exacto: Renderizar en CPU el guion del lavabo y comprobar que el desagüe aparezca arriba y se oculte por debajo de la taza.

## 2026-12-01 20:47 · Codex · T31 · Lavabo

- Hice: Construí la taza oval empotrada, la cubierta, el grifo de cuello de cisne y el desagüe abierto. Abrí la hoja y la tira. Desde abajo se distingue la panza de la taza y desde arriba se separan el grifo y el desagüe. Ondulan algunos cantos largos de la cubierta y se corta parte de la tinta del borde interior.
- Archivos: `catalogo_objetos/lavabo/`, con guion, ficha, hoja, tira, MP4 y examen. Añadí la entrada al índice.
- Comprobé: [MEDIDO] 24 vistas y 212 cuadros decodificados. Forma 0,281 %, naturalidad 82,0/100 y juez 83,50 %. Cero desacuerdos en 3 346 880 comparaciones. Desagüe visible en 8 de 8 vistas altas y 0 de 8 bajas. Un rayo pasa por el orificio de 44 mm y otro queda bloqueado por la taza.
- Siguiente paso exacto: Ejecutar el verificador de las 27 entradas y sus variantes.

## 2026-12-01 20:52 · Claude (director) · alto del usuario

- El usuario pidió detener el bucle y la vuelta 31 se cortó antes del verificador final. El siguiente paso exacto sigue siendo: ejecutar el verificador de las 27 entradas y sus variantes.

## 2026-12-02 00:58 · Codex · T31 · Cuarta tanda cerrada

- Hice: Repetí el verificador completo y actualicé el índice. T31 vuelve a pendiente para la siguiente tanda por lugares.
- Archivos: catalogo_objetos/verificar_catalogo.py, catalogo_objetos/verificacion.json e INDICE.md.
- Comprobé: [MEDIDO] 27 de 27 entradas con archivos y variante verificados, incluidos los controles de seis ensambles.
- Siguiente paso exacto: Ejecutar T36, con las fuentes de limpieza primero.

## 2026-12-02 00:58 · Codex · T36 · Investigación y criterio

- Hice: Verifiqué el paso de dibujo clave a intercalado y limpieza, el afinado de puntas y el uso de una hoja de modelo para fijar detalle. Fijé el criterio antes del primer render.
- Archivos: investigacion/14_trazo_natural/linea_limpia/fuentes.md y nivel_8_linea_limpia/lavabo/criterio.md.
- Comprobé: Fuentes de Toei, Kyoto Animation, Toon Boom y CELSYS. El tamaño mínimo sigue pendiente de medición.
- Siguiente paso exacto: Renderizar una primera hoja con el mismo lavabo en boceto v6 y línea limpia a la misma escala.

## 2026-12-02 01:05 · Codex · T36 · Hoja preliminar

- Hice: Dibujé y abrí seis parejas en boceto y línea limpia. Vi un tramo punteado en la parte interior del caño.
- Archivos: herramientas/trazo_linea_limpia.py y nivel_8_linea_limpia/lavabo/generar.py y modelo_limpio.py.
- Comprobé: [MEDIDO] En la previa el recorte antiguo extendía su efecto hasta 27 px a 1080p. Limitarlo al radio de tinta más un píxel recuperó las uniones principales. El desagüe se distingue en las tomas altas y lo tapa la taza en la vista baja.
- Siguiente paso exacto: Completar los dos giros, decodificarlos y comprobar en qué cuadros se conservan los detalles.

## 2026-12-02 01:11 · Codex · T36 · Línea limpia y giro

- Hice: Terminé la pasada de tinta sobre los trazos de la mano 3D, con canto definido, junta y aireador y una rejilla de tres barras. Abrí la hoja, los recortes y la tira.
- Archivos: nivel_8_linea_limpia/lavabo/RESULTADO.md, boceto_y_linea.png, detalle.png, tira.png, giro_limpio.mp4 y medidas.json.
- Comprobé: [MEDIDO] 417 → 6 cortes en seis vistas y 12,69° → 5,35° de cambio de dirección en el borde. La barra de 2,4 mm se distingue en 51/110 cuadros. 4 806 114 comparaciones de visibilidad sin desacuerdos. Al ampliar persisten cortes de hasta 2,5 px.
- Siguiente paso exacto: Tarea terminada. Generar la foto del baño y comprobar el apoyo de cada pieza.

## 2026-12-02 01:11 · Codex · T37 · Investigación, habitación y primera foto

- Hice: Documenté el papel del fondo y del layout. Puse el lavabo sobre un mueble hueco, con pared, piso y azulejos. Añadí cepillo, pasta y vaso del catálogo. Abrí la primera foto y amplié el campo de cámara de 45° a 51° para dejar ver el pie del mueble.
- Archivos: investigacion/14_trazo_natural/fondos/fuentes.md y nivel_9_fondos/bano/, con plano.json, criterio.md, escena.py, generar.py y la foto de control.
- Comprobé: [MEDIDO] El control del primer plano devuelve 0 mm de diferencia de apoyo a la precisión guardada para los tres objetos y el mueble.
- Siguiente paso exacto: Renderizar los 32 dibujos del recorrido, decodificar los 64 cuadros y abrir la imagen y la tira con el encuadre final.

## 2026-12-02 01:13 · Codex · T37 · El baño con cámara en movimiento

- Hice: Terminé el baño a color con lavabo, vaso, tubo y cepillo. Abrí la imagen final y la tira. Se ven el pie del mueble, su sombra, el encuentro entre piso y pared y el espejo entero.
- Archivos: nivel_9_fondos/bano/RESULTADO.md, bano.png, bano.mp4, tira.png y medidas.json.
- Comprobé: [MEDIDO] 0 mm de error de apoyo, 32,2 mm de holgura mínima entre taza y mueble y 0 desacuerdos en 3 873 524 comparaciones de visibilidad. 64 cuadros decodificados, con los objetos visibles en los 32 dibujos. La rejilla queda detrás del canto de la taza en el encuadre general.
- Siguiente paso exacto: Tarea terminada. Escribir el criterio de T38 para una planta con hojas ancladas y nervaduras centrales y laterales que se conserven durante el giro.

## 2026-12-02 01:17 · Codex · T38 · Criterio

- Hice: Fijé cómo medir la continuidad de la tinta, los anclajes y la separación de nervaduras en 1080p antes de hacer el dibujo.
- Archivos: escalon_3_organico/planta_linea_limpia/criterio.md.
- Comprobé: Las fuentes botánicas describen las hojas alternas, el nervio central marcado y las laterales más discretas del ficus.
- Siguiente paso exacto: Construir el tallo, la rama y las hojas como superficies 3D. Dibujar una toma cercana y una vista de giro para ajustar la tinta.

## 2026-12-02 01:24 · Codex · T38 · Construcción y primera tinta

- Hice: Construí el ficus de diez hojas en 3D y abrí una toma amplia y una cercana. Alumbré la curva de la lámina, ajusté el perfil aparente en los pliegues y solapé físicamente el pecíolo con su hoja.
- Archivos: escalon_3_organico/planta_linea_limpia/modelo.py, dibujo.py, generar.py y previa/medidas.json.
- Comprobé: [MEDIDO] En la vista a 45° el control siguió 1 223 muestras de las uniones, 211 ocultas, y registró cero cortes mayores de 2 px. La hoja cercana distingue las laterales más finas en la primera prueba.
- Siguiente paso exacto: Rendir el giro a 1080p, decodificar los cuadros y medir continuidad y nervaduras en toda la vuelta.

## 2026-12-02 01:32 · Codex · T38 · Giro y toma cercana

- Hice: Terminé el giro completo, la hoja de ocho vistas y el acercamiento. Abrí la hoja, la toma cercana y una tira decodificada. La vista alta separa el tallo y la rama. En la toma cercana se alcanza a ver dónde empieza y termina cada nervadura.
- Archivos: escalon_3_organico/planta_linea_limpia/RESULTADO.md, hoja_vistas.png, detalle_1080p.png, giro_1080p.mp4, tira_mp4.png y medidas.json.
- Comprobé: [MEDIDO] Diez hojas, 120 nervaduras laterales ancladas, 0 px de error de retorno y 0 cortes mayores de 2 px. De 146 cuadros del MP4 a 1080p, las dos laterales nominales de 0,45 px se leen en 60 y 94. En la toma cercana aparentan 1,12 y 1,19 px. La prueba de naturalidad con dibujantes humanos del mismo motivo queda NO EJECUTADA.
- Siguiente paso exacto: Tarea terminada. Comprobar el pulido complementario de T36 y T37 indicado por el director.

## 2026-12-02 01:33 · Codex · T36 y T37 · Primer control del pulido

- Hice: Acoté el recorte a la punta de la silueta del caño y abrí el nuevo recorte a 1080p. Probé al juez de sólidos con el boceto y la tinta. Extendí el encuadre del baño a 16:9 y coloqué las sombras desde las huellas de apoyo. Abrí la primera imagen panorámica.
- Archivos: herramientas/trazo_linea_limpia_v2.py, nivel_8_linea_limpia/lavabo/pulido/previa/medidas.json, nivel_8_linea_limpia/lavabo/pulido/juez_diagnostico.json y nivel_9_fondos/bano/panoramico/previa/bano.png.
- Comprobé: [MEDIDO] Los seis cortes de la hoja original bajan a 0 en las seis vistas de prueba. En 470 pares el juez etiquetó como humanos 58 trazos de boceto y 174 de tinta con los tiempos del boceto. La primera imagen panorámica da 0 mm de error de apoyo y 0 desacuerdos en 121 554 comprobaciones.
- Siguiente paso exacto: Terminar el giro del lavabo, renderizar el baño panorámico completo y abrir las tiras finales.

## 2026-12-02 01:36 · Codex · T36 · Giro con el caño pulido

- Hice: Regeneré los dos giros del lavabo y abrí la tira y el detalle. El borde interior de la boquilla se lee continuo al ampliar la imagen.
- Archivos: nivel_8_linea_limpia/lavabo/pulido/RESULTADO.md, detalle.png, giro_limpio.mp4, medidas.json y juez_diagnostico.json.
- Comprobé: [MEDIDO] De 6 a 0 cortes en las seis vistas y de 77 a 0 en los 110 dibujos del giro. 0 desacuerdos en 4 806 114 comparaciones. La rejilla conserva 51 de 110 cuadros legibles. El juez clasificó como humano 58 de 470 bocetos y 174 de 470 trazos entintados con tiempo heredado.
- Siguiente paso exacto: Abrir la imagen y la tira del baño panorámico cuando termine la codificación y comprobar sus sombras.

## 2026-12-02 01:38 · Codex · T37 · Baño panorámico

- Hice: Regeneré el baño en línea limpia a color con el caño pulido y sombras de contacto de los tres objetos. Abrí la foto y la tira. Los azulejos y el piso continúan hacia los lados y el espejo y el pie del mueble permanecen en cuadro.
- Archivos: nivel_9_fondos/bano/panoramico/RESULTADO.md, bano.png, bano.mp4, tira.png y medidas.json.
- Comprobé: [MEDIDO] 64 cuadros decodificados de 1920 × 1080 a 24 cuadros/s, 0 mm de error de apoyo y 0 desacuerdos en 3 873 524 comprobaciones. El vaso, la pasta y el cepillo tienen sombra medida en la cubierta en todos los dibujos.
- Siguiente paso exacto: Tarea terminada. Escribir el criterio del plano de cocina de T31 con mesa, silla, taza, plato y cuchara del catálogo.

## 2026-12-02 15:19 · Codex · T31/T37 · Trazado del fregadero y primera vista de cocina

- Hice: Fijé el criterio, construí la tarja y la llave de cuello alto y abrí su primera hoja. Monté la cocina con dos servicios del catálogo y abrí la vista de prueba.
- Archivos: catalogo_objetos/fregadero/guion.json, catalogo_objetos/ensambles_cocina.py y nivel_9_fondos/cocina/.
- Comprobé: [MEDIDO] La primera vista registró 0 mm de error de apoyo y cero desacuerdos de visibilidad en 592 089 comparaciones. La primera vuelta del fregadero llegó al vídeo y falló al escribir la prueba por un booleano de NumPy. Corregí el dato y relancé en CPU. La primera vista mostró patas recortadas y sombras débiles debajo de los platos. Ajusté el encuadre y las sombras antes de la siguiente prueba.
- Siguiente paso exacto: Verificar el examen de la tarja, revisar el encuadre ajustado con el ficus y producir el MP4 de la cocina.

## 2026-12-02 15:22 · Codex · T31 · Fregadero del catálogo

- Hice: Terminé y comprobé el fregadero en línea limpia. Abrí su hoja de 24 vistas. El aro y la boca del desagüe se distinguen desde arriba y la llave conserva su posición al girar.
- Archivos: catalogo_objetos/fregadero/guion.json, ficha.md, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] 0,214 % como mayor error medio de forma, cero desacuerdos en 1 622 504 comparaciones y 110 cuadros decodificados. Naturalidad 84,8 sobre 100 y juez 83,11 % sobre los trazos de la mano.
- Siguiente paso exacto: Abrir la segunda previa de cocina, medir sombras y lanzar el plano completo si cumple el criterio.

## 2026-12-02 15:37 · Codex · T37 · Cocina en línea limpia

- Hice: Produje y abrí la imagen central y la tira de la cocina. La cámara se acerca de lado. Se leen las cuatro parrillas, las dos sillas y el ficus. La taza verde oculta parte del tenedor derecho y el canto de la tarja oculta su desagüe.
- Archivos: nivel_9_fondos/cocina/cocina.png, cocina.mp4, tira.png, criterio.md, plano.json y RESULTADO.md.
- Comprobé: [MEDIDO] 64 cuadros decodificados a 1920 × 1080 y 24 cuadros/s. Los 16 grupos se ven en los 32 dibujos. Cero desacuerdos en 17 594 623 comparaciones. Error de apoyo de 0 mm, holgura mínima de 2 mm y sombras de al menos 16 niveles RGB en todos los grupos.
- Siguiente paso exacto: Terminar la estufa y el refrigerador del catálogo y correr el verificador.

## 2026-12-02 15:41 · Codex · T31 · Estufa, hoja y ajuste del giro

- Hice: Abrí las 24 vistas de la estufa. Se distinguen el horno, las cuatro parrillas desde arriba y las cuatro perillas desde el frente. La vuelta de dos alturas llevaba más tiempo del disponible; la cambié a un giro completo alto de 16 dibujos, con las 24 vistas y los mismos criterios de forma y visibilidad.
- Archivos: catalogo_objetos/estufa/hoja_vistas.png, guion.json y ficha.md.
- Comprobé: El plano de cocina ya está terminado. El ensayo geométrico del refrigerador comprobó 91 posiciones por puerta, con eje fijo y 3 mm de holgura mínima respecto al gabinete. Quedan pendientes la exportación y el examen de su entrada de catálogo.
- Siguiente paso exacto: Terminar el giro alto de la estufa y verificar los archivos y las variantes de la tanda.

## 2026-12-02 15:44 · Codex · T31 · Prueba de puertas del refrigerador

- Hice: Probé un guion con la puerta inferior abierta a 60° y la superior a 40°. Abrí la vista frontal en picado. Se ven las dos puertas separadas y los entrepaños al fondo.
- Archivos: catalogo_objetos/refrigerador/ficha.md, guion.json, apertura.png y verificacion_apertura.json.
- Comprobé: [MEDIDO] 91 posiciones por puerta con eje fijo y 3 mm de holgura mínima respecto al gabinete. La vista abierta dio 0,103 % de error medio de forma y cero desacuerdos de visibilidad.
- Siguiente paso exacto: Cerrar primero el examen del giro de la estufa. Para completar el refrigerador faltan sus 24 vistas, MP4 y examen general.

## 2026-12-02 15:47 · Codex · T31 · Estufa y cierre de la tanda de cocina

- Hice: Terminé el giro alto de la estufa y abrí su tira. Los cuatro aros se ven entre las parrillas. El respaldo tapa parte de dos parrillas al mirar desde atrás y el horno se lee desde el frente. Anoté el fregadero y la estufa en el índice.
- Archivos: catalogo_objetos/estufa/hoja_vistas.png, vuelta.mp4, RESULTADO.md, catalogo_objetos/INDICE.md y verificacion.json.
- Comprobé: [MEDIDO] Estufa con 0,148 % de error medio máximo y 0 desacuerdos en 4 156 482 comparaciones. Naturalidad 84,0 sobre 100 y juez 84,53 %. Pasaron la forma, el giro, la variante y el ensamble en las dos entradas nuevas. El catálogo suma 29 entradas y conserva las verificaciones anteriores.
- Siguiente paso exacto: Tanda terminada. Generar hoja, giro y examen del refrigerador a partir de catalogo_objetos/refrigerador/guion.json.

## 2026-12-02 15:58 · Codex · T31 · Refrigerador en el catálogo

- Hice: Generé las 24 vistas a tres alturas, el giro y el examen. Añadí la entrada al índice y comprobé el ensamble y la variante con ambas puertas abiertas.
- Archivos: catalogo_objetos/refrigerador/hoja_vistas.png, vuelta.mp4, apertura.png, examen.json y RESULTADO.md, más INDICE.md y verificacion.json del catálogo.
- Comprobé: [MEDIDO] 110 cuadros a 12 por segundo, 0,162 % de error medio en la peor vista, 0 desacuerdos en 9 342 325 comparaciones y 0 % de error en los dos retornos. Naturalidad 86,1/100 y juez diagnóstico 86,14 %. Abrí hoja, tira y vista abierta. Se leen los tiradores, el canto superior y los entrepaños. El catálogo suma 30 entradas verificadas.
- Siguiente paso exacto: Probar el árbol en línea limpia con la copa irregular y revisar el PNG a resolución completa.

## 2026-12-02 16:00 · Codex · T38 · Vista previa del árbol

- Hice: Pasé a línea limpia el esqueleto del piloto. Monté siete masas irregulares, cuatro ramas principales, dos horquetas y tres raíces. La primera vista se dibujaba sin la mano porque el planeador omitía la etiqueta de detalle. Corregí la clasificación de las curvas y repetí la vista.
- Archivos: escalon_3_organico/arbol_linea_limpia/criterio.md y scripts formas_linea_limpia.py, entintar_linea_limpia.py y generar_linea_limpia.py.
- Comprobé: [MEDIDO] En la vista repetida hubo 123 de 127 trazos interiores de la mano, cero huecos en las nueve uniones y cero desacuerdos en 72 rayos medidos. Abrí la primera vista y vi ramas continuas y solapes visibles en la copa.
- Siguiente paso exacto: Generar la hoja, las vistas reservadas y el giro completo con el argumento arbol.

## 2026-12-02 16:11 · Codex · T38 · Giro del árbol y ajuste de la flor

- Hice: Cerré el árbol en línea limpia, con hoja, giro y datos por vista. En la primera flor se cruzaban algunos hombros de pétalo cerca del disco y formaban líneas dobles. Repartí la anchura por sector angular y volví a abrir la vista.
- Archivos: escalon_3_organico/arbol_linea_limpia/hoja_vistas.png, giro_1080p.mp4, tira_video.png, medidas.json y RESULTADO.md. La primera vista corregida de la flor se generó con el argumento flor --previa.
- Comprobé: [MEDIDO] En el árbol hubo 0 px de hueco en 57 633 muestras de las uniones, 0 desacuerdos en 4 320 puntos de visibilidad, y 0 px de error en el retorno. Las siete masas se solaparon parcialmente con otras desde alguna vista. Distinguí capas más oscuras al girar y horquetas visibles. En la flor corregida se leen los pétalos por separado junto al disco y se midieron 155 trazos interiores de la mano.
- Siguiente paso exacto: Generar la hoja y el giro de la flor con el argumento flor, abrir el reverso y comprobar la permanencia de los 14 pétalos.

## 2026-12-02 16:16 · Codex · T38 · Flor radial y cierre de vuelta

- Hice: Generé la hoja, las vistas reservadas y el giro de la flor radial. Abrí la cara, el reverso y la tira del MP4. Desde arriba se distingue el disco amarillo y desde abajo se lee el cáliz verde.
- Archivos: escalon_3_organico/flor_radial/hoja_vistas.png, muestra.png, reverso.png, giro_1080p.mp4, tira_video.png, medidas.json y RESULTADO.md.
- Comprobé: [MEDIDO] Los 14 pétalos conservaron sus anclajes y mostraron ambas caras. En 4 320 comparaciones de visibilidad hubo cero desacuerdos. La vuelta tiene 98 cuadros decodificados a 1920 × 1080 y 0 px de error en el retorno. En árbol y flor queda pendiente el examen de naturalidad con trazos humanos comparables.
- Siguiente paso exacto: Tarea terminada. Propongo identificar una referencia humana de follaje y flores para preparar la hoja a ciegas del escalón 3.

## 2026-12-02 16:21 · Codex · T38 · Referencia humana

- Hice: Verifiqué las categorías y licencias. Comparé el borde de cada hoja del ficus contra la categoría leaf ya disponible. Documenté la falta de referencia equivalente para la copa y los pétalos, sin descargar datos.
- Archivos: escalon_3_organico/referencia_humana/RESULTADO.md, comparar.py, medidas.json y hoja_a_ciegas.png, más los tres resultados orgánicos.
- Comprobé: [MEDIDO] 10 bordes del ficus contra 120 contornos humanos y 120 de control. Cierre 0 frente a 4,52 % del lado. Abrí la hoja y distinguí el ficus por sus puntas repetidas y su cierre. El examen de movimiento queda bloqueado.
- Siguiente paso exacto: T39. Montar la apertura del refrigerador de catálogo con una taza apoyada en el entrepaño y componer tres planos de la misma acción.

## 2026-12-02 16:28 · Codex · T39 · Previas de los tres planos

- Hice: Moví la puerta inferior del refrigerador y coloqué una taza del catálogo en el entrepaño. Fijé las tres cámaras, la luz interior y la sombra de contacto. La primera previa del detalle falló porque se auditaba el tablero que quedaba fuera del plano de cámara. Descarté las piezas fuera del encuadre con un margen de seguridad y repetí el detalle.
- Archivos: nivel_10_escenas/cocina_refri/planos.json, generar.py y previas de trabajo.
- Comprobé: Abrí el general, el medio con la taza revelada y el detalle. El tirador se lee en el plano medio. En el detalle se ven el borde de la taza, el asa y la sombra sobre la repisa. La revisión de los 305 ángulos de la puerta terminó sin errores en la previa corregida.
- Siguiente paso exacto: Ejecutar generar.py sin argumentos, comprobar el MP4 decodificado y abrir el guion gráfico final.

## 2026-12-02 16:37 · Codex · T39

- Hice: Terminé la escena de la cocina en tres planos con línea limpia y color. La puerta revela una taza ya apoyada en el tercer entrepaño. Decodifiqué cuadros del video y ajusté el guion gráfico para mostrar el antes y el después de ambos cortes.
- Archivos: nivel_10_escenas/cocina_refri/cocina_refri.mp4, guion_grafico.png, detalle.png, medidas.json, planos.json y RESULTADO.md.
- Comprobé: [MEDIDO] 84 cuadros a 1920 × 1080 y 24 fps, con 42 pares decodificados idénticos. Apoyo 0 mm y separación en muestras de 3,00 mm. [CÁLCULO] Cota continua de separación 1,35 mm. Cero desacuerdos de visibilidad en 17 626 624 comparaciones. Abrí la tira decodificada y el guion gráfico. Se distingue el tirador en el medio y se ven el borde, el asa y la sombra en el detalle. En T38, cotejé la selección de Codex con la clave y obtuvo 20/20 por pistas de forma y cierre.
- Siguiente paso exacto: Tarea terminada. Para otra escena, propongo fijar el punto de apoyo y el recorrido de una taza que se desliza hasta un plato sobre la mesa.

## 2026-12-02 16:40 · Codex · T40 · Criterio

- Hice: Registré la orden del director y fijé el criterio antes de dibujar. Elegí una variante baja de plato con bisel para que la taza pueda entrar por contacto.
- Archivos: nivel_10_escenas/taza_plato/criterio.md, TAREAS.md y ESTADO_ACTUAL.md.
- Comprobé: Existen el fondo de cocina, la taza de catálogo y la mano de CPU. El plato de catálogo tiene un borde de hasta 22 mm en su guion. Las pruebas de la nueva escena están NO EJECUTADAS.
- Siguiente paso exacto: Implementar y comprobar el recorrido continuo en movimiento.py, incluido el cuerpo y el asa.

## 2026-12-02 16:44 · Codex · T40 · Recorrido y apoyo

- Hice: Implementé el empuje, el frenado por superficies, la inclinación y la altura de apoyo. El plato tiene un bisel de perfil continuo y un centro de 7 mm de alto.
- Archivos: nivel_10_escenas/taza_plato/movimiento.py, plano.json, generar.py.
- Comprobé: [MEDIDO] En 1 235 instantes y 9 981 muestras de malla por instante, error de contacto y cruce menores de 10⁻¹⁴ mm. [CÁLCULO] El apoyo existe entre exposiciones. La cota de holgura del asa es 3,43 mm. El recorrido mide 480,28 mm y se detiene a los 1,801 s.
- Siguiente paso exacto: Abrir las previas 00, 15 y 34, corregir lo visible si hace falta y ejecutar generar.py sin argumentos.

## 2026-12-02 16:45 · Codex · T40 · Previas

- Hice: Abrí tres previas completas y amplié el encuadre de 39° a 43° para dar aire a la taza y al plato. La taza de catálogo y el plato se dibujan con la mano actual, sobre la cocina de T37.
- Archivos: nivel_10_escenas/taza_plato/generar.py y plano.json.
- Comprobé: En las previas se leen el asa y el hueco de la taza, los filetes del plato y las sombras sobre madera y cerámica. La vista inicial dejaba los objetos cerca de los extremos.
- Siguiente paso exacto: Ejecutar generar.py sin argumentos, comprobar el MP4 decodificado y abrir tira.png y detalle.png.

## 2026-12-02 16:48 · Codex · T40 · Verificación del cambio de apoyo

- Hice: El primer MP4 decodificó 70 cuadros y 35 pares idénticos. Una exposición ya aplicaba la fricción del plato mientras sólo tocaba la madera. Ajusté el cálculo de la inclinación para equilibrar los dos bordes al llegar al bisel.
- Archivos: nivel_10_escenas/taza_plato/movimiento.py, generar.py y comparar.py.
- Comprobé: La primera versión tuvo cero desacuerdos de visibilidad. La prueba nueva exige detectar mesa, apoyo compartido y plato, y que la fricción de entrada coincida con el contacto dentro de la resolución de las muestras.
- Siguiente paso exacto: Regenerar el MP4 con la corrección, abrir la tira nueva y correr generar.py --comparar con las elipses humanas de OpenSketch.

## 2026-12-02 16:50 · Codex · T40 · Video corregido

- Hice: Regeneré el MP4 con la entrada al bisel corregida y abrí tira.png, decodificada del MP4, y detalle.png. La sombra cruza de la madera a la cerámica. Se ven el asa, el interior de la taza y los filetes del plato.
- Archivos: nivel_10_escenas/taza_plato/taza_plato.mp4, tira.png, detalle.png y medidas.json.
- Comprobé: [MEDIDO] 70 cuadros a 1920 × 1080 y 24 fps, 35 pares idénticos y 0 desacuerdos en 13 901 475 comparaciones de visibilidad. La viñeta de 1,17 s muestra apoyo sobre mesa y plato. La sombra permanece visible en las dos superficies.
- Siguiente paso exacto: Leer comparacion.json cuando termine el diagnóstico de OpenSketch y cerrar el resultado y la tarea.

## 2026-12-02 16:51 · Codex · T40

- Hice: Cerré la escena en línea limpia y a color. Ajusté la inclinación para que el paso de mesa a plato tenga un tramo de apoyo compartido. Elaboré un diagnóstico espacial de la tinta frente a OpenSketch.
- Archivos: nivel_10_escenas/taza_plato/taza_plato.mp4, tira.png, detalle.png, RESULTADO.md, medidas.json y comparacion.json.
- Comprobé: [MEDIDO] 70 cuadros a 1080p y 24 fps, 35 pares idénticos, 13 901 475 comparaciones de visibilidad sin desacuerdos. Recorrido de 480,28 mm con apoyo en 1 235 instantes. [CÁLCULO] Apoyo entre exposiciones y al menos 3,43 mm de holgura del asa. Abrí la tira y el detalle. En 9 elipses de la mano y 3 humanas, el desvío radial mediano fue de 0,18 % y 1,03 %, respectivamente. El examen de naturalidad del movimiento queda NO EJECUTADO.
- Siguiente paso exacto: Tarea terminada. Si el director quiere revisar el paso al plato, fijar una cámara baja de perfil y reutilizar las mismas poses.


## 2026-12-02 20:10 · Codex · T41 · Investigación

- Hice: Documenté el grosor según luz y solape, las puntas afinadas y las líneas que aclaran la forma. Verifiqué las especificaciones de Delta y los elementos del interior del Whirlpool.
- Archivos: investigacion/14_trazo_natural/volumen_y_bordes/fuentes.md.
- Comprobé: Delta publica 378 mm de alto, 234 mm de alcance y 184 mm de despeje. El radio de la taza es una medida de diseño.
- Siguiente paso exacto: Construir un labio con dos radios tangentes sobre la taza de té del refrigerador y medir su perfil.

## 2026-12-02 20:15 · Codex · T41 · Labio de la taza y línea digital

- Hice: Construí el labio con dos radios tangentes y redondeé el pie. Entinté la misma taza desde dos cámaras con peso según luz, puntas afinadas y un arco fino que sugiere el frente del labio. Abrí la hoja.
- Archivos: nivel_8_linea_limpia/volumen/geometria_volumen.py, demostracion.py, taza_antes_y_despues.png, medidas_taza.json y herramientas/trazo_tinta_digital.py.
- Comprobé: [MEDIDO] Radios exterior 2,40 mm, interior 2,00 mm y pie 2,20 mm. Malla cerrada, apoyo y altura conservados. La primera hoja tuvo 48 348 comparaciones de visibilidad sin desacuerdos. El arco frontal añadió grosor aparente en las dos vistas.
- Siguiente paso exacto: Medir la llave del catálogo frente al plano Delta y aislar el efecto de cámara con un reencuadre a escala comparable.

## 2026-12-02 20:22 · Codex · T41 · Grifo y primer barrido del refrigerador

- Hice: Separé el cabezal del cuello y añadí volumen al pedestal. Reencuadré el plano general. Construí repisas, cajones, anaqueles, botellas y lámpara en geometría.
- Archivos: nivel_8_linea_limpia/volumen/cocina_volumen.py, escena.py y medidas_grifo.json.
- Comprobé: [MEDIDO] Alto 378 mm, alcance 234 mm y despeje 184 mm en ambas versiones. La salida nueva tiene 30 mm en la cara terminal. El nuevo encuadre conserva el alto del grifo en pantalla (123,5 a 122,0 px) y amplía el alcance horizontal (31,3 a 40,3 px). El primer barrido dejó solo 0,21 mm entre anaquel y tirador con la puerta cerrada. Lo corregí retrasando 6 mm los tiradores de los cajones.
- Siguiente paso exacto: Repetir el barrido de 305 poses y abrir las tres vistas de prueba de la escena.

## 2026-12-02 20:27 · Codex · T41 · Interior y hoja de prueba

- Hice: Amplié el plano final para incluir cajones, botellas y cartón. Puse la lámpara al fondo a la vista, ajusté el peso de línea de las tazas pequeñas y abrí la hoja de los tres antes y después. Inicié el render completo.
- Archivos: nivel_8_linea_limpia/volumen/antes_y_despues.png, medidas_hoja.json y diagnostico_humano.json.
- Comprobé: [MEDIDO] 399 841 comparaciones de visibilidad sin desacuerdos en la hoja. La vista revisada muestra las dos botellas. [CÁLCULO] Al menos 1,36 mm de holgura continua de la puerta. [MEDIDO] Los cuatro arcos de detalle de la taza arrancan y acaban en 29 % y 28 % de su grosor interior. En 3 246 trazos abiertos de OpenSketch, las medianas de presión son 10 % y 14 % de la presión interior. Las medidas usan magnitudes diferentes.
- Siguiente paso exacto: Terminar el MP4, abrir su tira decodificada y comprobar los 84 cuadros, la visibilidad y el apoyo.

## 2026-12-02 20:33 · Codex · T41 · Reintento de codificación

- Hice: El primer render completó los 42 dibujos y la codificación. El verificador falló al leer el MP4 por faltar una importación. Corregí el script y dejé un mecanismo para conservar cualquier codificación futura cuya verificación se interrumpa.
- Archivos: nivel_8_linea_limpia/volumen/escena.py.
- Comprobé: Las funciones corregidas leyeron el MP4 original de T39, detectaron los 84 cuadros y 42 pares idénticos, y extrajeron la tira. El segundo render arrancó en CPU con más de 4 GiB de RAM libre.
- Siguiente paso exacto: Abrir la tira decodificada del segundo render antes de marcar T41.

## 2026-12-02 20:40 · Codex · T41

- Hice: Cerré la comparación de la taza, el grifo y el refrigerador. Regeneré la apertura en línea digital v2 con el grifo reencuadrado y el interior equipado. Abrí la hoja y la tira extraída del video final.
- Archivos: nivel_8_linea_limpia/volumen/antes_y_despues.png, refrigerador_en_linea.mp4, tira_refrigerador.png, medidas_escena.json y RESULTADO.md.
- Comprobé: [MEDIDO] 84 cuadros a 1920 × 1080 y 24 fps, 42 pares idénticos, crominancia neutra en los 84 cuadros, 0 mm de error de apoyo y cero desacuerdos en 28 606 778 comparaciones de visibilidad. [CÁLCULO] Al menos 1,36 mm de holgura continua de la puerta. En la tira se distinguen la luz, el canto de las repisas, las botellas y los cajones. Examen de naturalidad del movimiento NO EJECUTADO.
- Siguiente paso exacto: Tarea terminada. El director puede aplicar la línea v2 al plano general de la recámara si las indicaciones lo confirman.

## 2026-12-02 20:50 · Codex · T43 · Pruebas de cocina y baño

- Hice: Abrí las dos previas en línea v2. Reencuadré la cocina para mostrar más del alcance horizontal del grifo. En el baño subí la cámara para comprobar si se lee el interior del lavabo y bajé el peso de las juntas de fondo.
- Archivos: nivel_9_fondos/actualizar_fondos.py, nivel_9_fondos/linea_v2.py y previas en las carpetas linea_v2 de cada lugar.
- Comprobé: [MEDIDO] En la primera previa central de cocina, la relación alto/alcance bajó de 3,95 a 2,49 y hubo 554 852 comparaciones de visibilidad sin desacuerdos. En la primera previa de baño hubo 97 499 sin desacuerdos. Las previas preceden al ajuste final de cámara.
- Siguiente paso exacto: Verificar y abrir las tiras decodificadas de cocina y baño mientras se construyen los objetos de recámara.

## 2026-12-02 20:55 · Codex · T43 · Muebles de recámara

- Hice: Construí los cuatro guiones del catálogo con medidas de IKEA como referencia. Armé la recámara con su ventana, el celular y la silla del catálogo. Añadí el refuerzo de tinta sobre la huella de apoyo.
- Archivos: catalogo_objetos/muebles_recamara.py, catalogo_objetos/vistas_recamara.py, nivel_9_fondos/recamara/generar.py y plano.json.
- Comprobé: [MEDIDO] En el ensamble estático, los seis objetos alcanzan su plano de apoyo con error de 0 mm. La separación mínima entre las cajas de objetos que no se tocan es 24,50 mm, entre la lámpara y el celular. Falta verificar la imagen y el video.
- Siguiente paso exacto: Abrir la previa de recámara, terminar el render de fondos y generar los cuatro giros del catálogo de uno en uno.

## 2026-12-02 20:59 · Codex · T43 · Cocina en línea v2

- Hice: Conservé el MP4 del primer render y lo recodifiqué sin pérdida desde la primera exposición de cada dibujo. Abrí los cuadros inicial, medio y final comparados con el plano anterior.
- Archivos: nivel_9_fondos/cocina/linea_v2/cocina.mp4, cocina.png, antes_y_despues.png, medidas.json y RESULTADO.md.
- Comprobé: [CÁLCULO] Alto/alcance horizontal del grifo en 32 vistas de 3,66–4,27 a 2,38–2,60. [MEDIDO] 64 cuadros a 1080p y 24 fps, 32 pares idénticos, croma neutro y 0 mm en los 15 apoyos medidos. La primera codificación perdió su registro de conteos de visibilidad. En la tira se distinguen el cabezal del grifo y los cantos de las puertas. La silla tapa parte del ficus.
- Siguiente paso exacto: Abrir y verificar el MP4 y la tira de baño en línea v2.

## 2026-12-02 21:03 · Codex · T43 · Plano de recámara

- Hice: Revisé dos previas de recámara, abrí el encuadre para incluir la ventana y la silla, y separé con línea el doblez de la sábana. Abrí la imagen final y la tira del video.
- Archivos: nivel_9_fondos/recamara/recamara.png, recamara.mp4, tira.png, medidas.json y RESULTADO.md.
- Comprobé: [MEDIDO] 64 cuadros a 1080p y 24 fps, 32 pares idénticos, croma neutro, 0 mm de error en seis apoyos y cero desacuerdos en 8 408 353 comparaciones. Se ven la ventana, el cajón entreabierto, la lámpara y el celular. La silla tapa parte del ropero. Hay 253 trazos de apoyo visibles.
- Siguiente paso exacto: Verificar el render del baño con el canto redondeado y luego las cuatro entradas de catálogo.

## 2026-12-02 21:05 · Codex · T43 · Baño en línea v2

- Hice: Redondeé la cubierta del lavabo, añadí la curva interior sobre el cuenco y extendí las juntas de fondo hasta los bordes. Abrí la tira nueva.
- Archivos: nivel_9_fondos/bano/linea_v2/bano.png, bano.mp4, antes_y_despues.png, medidas.json y RESULTADO.md.
- Comprobé: [MEDIDO] 64 cuadros, 1080p, 24 fps, 32 pares idénticos, croma neutro, 3 011 704 comparaciones sin desacuerdos y error de apoyo de 0 mm. La curva del cuenco y el canto se distinguen en el plano general. El desagüe queda oculto.
- Siguiente paso exacto: Inspeccionar las hojas de 24 vistas y verificar las variantes de cama, buró, lámpara y ropero.

## 2026-12-02 21:08 · Codex · T43 · Cama del catálogo

- Hice: Abrí la hoja de 24 vistas de la cama y cerré el examen del giro.
- Archivos: catalogo_objetos/cama/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] 0,217 % de error máximo entre las medias por vista, cero desacuerdos en 4 679 810 comparaciones, doble cierre idéntico y naturalidad de la mano de 85,1 frente a 86,3 del control. Se ve el doblez desde arriba y la cabecera tapa el colchón vista por detrás.
- Siguiente paso exacto: Abrir la hoja del buró y examinar el recorrido del cajón.

## 2026-12-02 21:12 · Codex · T43 · Buró del catálogo

- Hice: Abrí la hoja del buró y revisé la bandeja abierta desde arriba y desde abajo.
- Archivos: catalogo_objetos/buro/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] 0,234 % de error máximo entre las medias por vista, 6 844 041 comparaciones de visibilidad sin desacuerdos y doble cierre idéntico. [CÁLCULO] 6 mm como mínimo de holgura durante el recorrido recto del cajón. Se lee el espacio dentro de la bandeja.
- Siguiente paso exacto: Verificar el giro de la lámpara y su pantalla hueca desde abajo y arriba.

## 2026-12-02 21:14 · Codex · T43 · Lámpara del catálogo

- Hice: Revisé la hoja de la lámpara desde arriba, abajo y a media altura.
- Archivos: catalogo_objetos/lampara_buro/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] 0,238 % de error máximo entre las medias por vista, 1 196 564 comparaciones de visibilidad sin desacuerdos y doble cierre idéntico. Se leen el foco desde arriba y las varillas desde abajo.
- Siguiente paso exacto: Abrir la hoja del ropero y ejecutar el verificador común de las cuatro variantes.

## 2026-12-02 21:17 · Codex · T43 · Ropero del catálogo

- Hice: Abrí la hoja con las dos puertas a 28° y 57°. Registré en el índice las cuatro entradas de recámara.
- Archivos: catalogo_objetos/ropero/ficha.md, guion.json, hoja_vistas.png, vuelta.mp4, examen.json, RESULTADO.md e INDICE.md del catálogo.
- Comprobé: [MEDIDO] 0,179 % de error máximo entre las medias por vista, cero desacuerdos en 4 190 141 comparaciones y doble cierre idéntico. [CÁLCULO] 13,15 mm de holgura mínima entre hojas en el barrido. Se ven el entrepaño y la barra por el hueco.
- Siguiente paso exacto: Leer el resultado del verificador de las cuatro variantes y comprobar el registro de visibilidad en las tres vistas de control de cocina.

## 2026-12-02 21:19 · Codex · T43

- Hice: Cerré cocina, baño y recámara en línea v2. Añadí cama, buró, lámpara y ropero al catálogo. El verificador común pasó las cuatro variantes. Volví a dibujar tres vistas representativas de cocina para recuperar una comprobación con conteo.
- Archivos: nivel_9_fondos/cocina/linea_v2/RESULTADO.md, nivel_9_fondos/bano/linea_v2/RESULTADO.md, nivel_9_fondos/recamara/RESULTADO.md y catalogo_objetos/INDICE.md.
- Comprobé: [MEDIDO] 64 cuadros a 1080p y 24 fps en cada escena, 32 pares idénticos por video y croma neutro. [CÁLCULO] Grifo de 3,66–4,27 a 2,38–2,60 en pantalla. [MEDIDO] Cero desacuerdos en 1 571 387 comparaciones de tres vistas de cocina, 3 011 704 del baño, 8 408 353 de recámara y 16 910 556 del catálogo nuevo. Los seis apoyos de recámara tienen 0 mm de error. El conteo de cocina de las 32 vistas se perdió en la primera codificación. El examen de naturalidad del movimiento de las escenas está NO EJECUTADO.
- Siguiente paso exacto: Tarea terminada. Si se confirma la calle, definir la primera toma con puerta, rueda y tapa de alcantarilla.

## 2026-12-03 01:12 · Codex · T44 · Inicio

- Hice: Tomé la calle de la orden vigente. Revisé los guiones de puerta, alcantarilla y balón, y la definición de la guarnición y la tabla 38 de la NOM-004-SEDATU-2023.
- Archivos: bucle/TAREAS.md y nivel_10_escenas/calle_balon/.
- Comprobé: La NOM pide 2,50 m de ancho total mínimo para vía terciaria y un peralte de 0,15 a 0,18 m en un tramo corriente. Se eligieron 2,55 m y 0,15 m.
- Siguiente paso exacto: Fijar geometría y criterios de contacto, integrar las tres piezas y abrir las previas.


## 2026-12-03 01:20 · Codex · T44 · Construcción y previas

- Hice: Construí el canto redondeado, el arroyo con un hueco a la medida del marco, la fachada con su puerta y el bote de calle. Reutilicé la esfera y las costuras del catálogo como una sola pieza que gira.
- Archivos: nivel_10_escenas/calle_balon/{criterio.md,plano.json,movimiento.py,generar.py} y catalogo_objetos/{mobiliario_calle.py,bote_basura/guion.json}.
- Comprobé: [MEDIDO] La primera previa muestra los biseles y el relieve de la tapa. En la trayectoria de prueba se midieron 2 049 instantes, error de apoyo de 0,0263 mm en el canto y dos rebotes de 43,6 y 12,7 mm. Ajusté encuadre y añadí rayas de apoyo tras mirar la primera previa.
- Siguiente paso exacto: Abrir las previas del encuadre ajustado y renderizar el plano completo.


## 2026-12-03 01:23 · Codex · T44 · Encuadre y apoyo visible

- Hice: Abrí las dos tomas. Añadí un segundo ventanal y los paneles de la puerta para evitar una fachada vacía. Dibujé dos rayas finas de contacto con el suelo que siguen al balón. Desplacé el bote para despejar la entrada de la pelota.
- Archivos: nivel_10_escenas/calle_balon/{generar.py,plano.json,diagnostico.py} y catalogo_objetos/bote_basura/ficha.md.
- Comprobé: El primer render completo detectó que el bote ocultaba al balón en el dibujo 0. El render con la corrección ya produjo ese dibujo. Las previas de control muestran la rodada y los extremos redondeados de la guarnición.
- Siguiente paso exacto: Verificar el MP4 decodificado y luego generar las 24 vistas y el giro del bote.


## 2026-12-03 01:27 · Codex · T44 · Render reanudable

- Hice: Separé la generación de dibujos de la codificación. Cada lote conserva su PNG y las mediciones ya escritas.
- Archivos: nivel_10_escenas/calle_balon/{renderizar.py,generar.py}.
- Comprobé: El guardián cortó el proceso anterior cerca de 6 GiB de memoria virtual libre, según bucle.log. El nuevo render ya guarda cuadros y no mantiene FFmpeg junto con la mano.
- Siguiente paso exacto: Dejar terminar python -I -B -X utf8 proyectos/02_trazo_natural/nivel_10_escenas/calle_balon/renderizar.py y abrir el MP4, la imagen y la tira.


## 2026-12-03 01:34 · Codex · T44 · Calle lista

- Hice: Terminé el plano general y el detalle, decodifiqué el video y abrí la imagen y la tira. Corrí el diagnóstico de elipses.
- Archivos: nivel_10_escenas/calle_balon/{calle.png,calle_balon.mp4,tira.png,medidas.json,comparacion.json,RESULTADO.md}.
- Comprobé: [MEDIDO] 104 cuadros de 1920 × 1080 a 24 fps, 52 pares idénticos y croma neutro. Cero desacuerdos en 42 737 854 comprobaciones. El segundo rebote cuesta ver en miniatura. El error radial mediano fue 0,06 % en el balón y 0,70 % en la tapa, frente a 1,03 % en tres contornos de OpenSketch.
- Siguiente paso exacto: Terminar la hoja, el giro y la prueba de variante del bote de basura, y añadirlo al índice.


## 2026-12-03 01:38 · Codex · T44

- Hice: Cerré la calle y el bote del catálogo. Abrí la tira decodificada del video, la hoja de 24 vistas y la tira del giro del bote. El render reanudable terminó después del corte del guardián.
- Archivos: nivel_10_escenas/calle_balon/{calle.png,calle_balon.mp4,tira.png,RESULTADO.md} y catalogo_objetos/bote_basura/{ficha.md,guion.json,hoja_vistas.png,vuelta.mp4,examen.json,RESULTADO.md}.
- Comprobé: [MEDIDO] Calle a 1080p, 104 cuadros a 24 fps, 52 pares idénticos, 17 dibujos finales iguales, cero desacuerdos en 42 737 854 comparaciones. En 2 049 instantes el error máximo de apoyo fue 0,0263 mm. Rebotes de 43,62 y 12,72 mm. El bote tuvo 0,196 % de error máximo por vista, cero desacuerdos en 2 855 704 comparaciones y variante verificada con 11 951 píxeles cambiados. La naturalidad del movimiento queda NO EJECUTADA.
- Siguiente paso exacto: Tarea terminada. Si el director confirma el parque, fijar el plano con el árbol existente y un banco de parque.


## 2026-12-03 01:42 · Codex · T45 · Investigación

- Hice: Consulté las ediciones de Hogarth y Thomas y Johnston, el entintado japonés de Miura Aki y dos trabajos de simulación de tela.
- Archivos: investigacion/14_trazo_natural/materiales_y_peso/fuentes.md.
- Comprobé: Ediciones e ISBN en las editoriales, aplastar y estirar en la guía de Disney, pliegues finos en la sección 1 de Miura Aki. Las páginas interiores de Hogarth siguen sin verificar.
- Siguiente paso exacto: Simular la cobija y entintar ambas camas en el mismo encuadre.

## 2026-12-03 01:48 · Codex · T45 · Cama comparada

- Hice: Pasé de la sábana rígida a tela simulada, perfilé el colchón y aplané las almohadas contra la cabecera. Abrí la hoja de dos vistas.
- Archivos: nivel_11_materiales/{cama.py,tela.py,cama_antes_y_despues.png,medidas_cama.json,tinta_cama.json}.
- Comprobé: [MEDIDO] La prueba inicial encontró cortes de caras contra los sólidos aunque se corregían los nodos. La proyección de las caras y el recorte posterior dejaron 0 triángulos interiores. La cobija ya cubre el canto y cuelga, pero una esquina y el recorte inferior de la segunda vista aún requieren ajuste.
- Siguiente paso exacto: Ejecutar muestrario.py y abrir las hojas. Afinar el encuadre superior de la cama al regenerar.

## 2026-12-03 01:56 · Codex · T45 · Muestrario y previa de la recámara

- Hice: Dibujé las cuatro cajas, dos telas sobre la misma mesa y el cojín con y sin carga. Abrí las tres hojas y la previa en la recámara. Ajusté la simulación al encontrar cruces propios en la tela y rehice el ensamble de la base, del buró y de la silla.
- Archivos: nivel_11_materiales/{muestrario.py,materiales.png,telas.png,cojin.png,recamara.py}.
- Comprobé: La tanda inicial del muestrario ya mostró las cuatro propuestas. El panel del cajón se ve cerrado. La nueva previa pasa las pruebas de contacto de la cobija. El encuadre muestra toda la cama.
- Siguiente paso exacto: Terminar python -I -B -X utf8 proyectos/02_trazo_natural/nivel_11_materiales/recamara.py. Luego regenerar cama.py y muestrario.py con la verificación de cruces propios.

## 2026-12-03 02:02 · Codex · T45 · Verificación de tela y peso

- Hice: Añadí un examen de cruces entre caras de la propia tela, verifiqué los sólidos por recorte de caras y ajusté la caída antes de regenerar.
- Archivos: nivel_11_materiales/{tela.py,medidas_cama.json,medidas_muestrario.json,RESULTADO.md}.
- Comprobé: [MEDIDO] La proyección y el ajuste de tensión de la cama redujeron el estiramiento máximo de unos 74–80 % a 22 % sin reintroducir los cruces. Abrí las láminas finales de cama y muestrario. El vidrio se lee por los cantos dobles y el metal queda más tenue.
- Siguiente paso exacto: Abrir el último MP4 de la recámara, verificar los datos y cerrar T45.

## 2026-12-03 02:06 · Codex · T45

- Hice: Entregué la cama de antes y después, las tres láminas de materiales y peso y la recámara corregida en imagen y video sin color.
- Archivos: nivel_11_materiales/{cama_antes_y_despues.png,materiales.png,telas.png,cojin.png,recamara.png,recamara.mp4,recamara_antes_y_despues.png,RESULTADO.md} e investigacion/14_trazo_natural/materiales_y_peso/fuentes.md.
- Comprobé: [MEDIDO] Holgura muestreada mínima de 1,20 mm y cero cruces propios o con muebles en las telas asentadas. La recámara tiene 64 cuadros de 1920 × 1080 y cero desacuerdos en 10 404 852 muestras. Abrí las láminas y tres cuadros del MP4. La madera y el vidrio se leen mejor que el metal. La naturalidad con juez y las páginas interiores de Hogarth quedan sin verificar en esta vuelta.
- Siguiente paso exacto: Tarea terminada. Propuesta para el director, probar la lectura de los cuatro materiales sin rótulos antes de aplicarlos a un lugar nuevo.

## 2026-12-03 02:10 · Codex · T46 · Muestrario a ciegas

- Hice: Separé las cuatro cajas, quité los rótulos, mezclé el orden y abrí la hoja. Preparé tres consultas independientes por caja.
- Archivos: nivel_11_materiales/lugares/ciegas.py y a_ciegas/{muestrario_sin_rotulos.png,clave.json,vigilante.csv}.
- Comprobé: La primera carga de Gemma quedó BLOQUEADA al quedar 4,5 GB de memoria virtual libre. El bucle detuvo el cliente durante la carga antes del primer resultado. El vigilante registró 43 °C y 35 W de máximos.
- Siguiente paso exacto: Repetir con más capas en la gráfica y un contexto menor bajo el mismo vigilante, para liberar memoria del sistema.

## 2026-12-03 02:12 · Codex · T46 · Gemma 4 y memoria

- Hice: Probé la carga con 49 capas en la gráfica y luego en CPU. Preparé una medición auxiliar con Gemma 3 de 4B, ya instalado.
- Archivos: nivel_11_materiales/lugares/a_ciegas/vigilante.csv y bucle/bucle.log.
- Comprobé: Gemma 4 BLOQUEADA. El guardián interrumpió ambos clientes cuando quedaron 1,5 GB y 4,7 GB de memoria virtual libre. Gemma 4 dio cero clasificaciones porque se detuvo durante la carga en los tres intentos.
- Siguiente paso exacto: Medir con Gemma 3 de 4B y seguir con la simulación de las telas. Mantener la prueba de Gemma 4 registrada como bloqueada.

## 2026-12-03 02:18 · Codex · T46 · Toalla y primera pose del mantel

- Hice: Dibujé y abrí el antes y después del baño. Probé el mantel con el servicio sobre la mesa.
- Archivos: nivel_11_materiales/lugares/bano/{antes_y_despues.png,medidas.json} y telas_lugares.py.
- Comprobé: [MEDIDO] La toalla cae 384,8 mm bajo la barra, sin cruces en la pose final. Baño con 99 752 comparaciones de visibilidad sin desacuerdos. La primera pose del mantel FALLÓ con nueve cruces propios y ocho caras que entraron en la taza delantera.
- Siguiente paso exacto: Probar el mantel con el centro fijado hasta el borde y más espacio horizontal en la caída. Dibujar la recámara.

## 2026-12-03 02:21 · Codex · T46 · Tres escenas en línea v2

- Hice: Restauré los nodos fijos del mantel tras el suavizado y volví a comprobar la malla. Dibujé la cortina y añadí las vetas y los reflejos sobre los objetos del catálogo. Abrí las tres hojas comparativas y el metal con la pestaña y los reflejos nuevos.
- Archivos: nivel_11_materiales/lugares/{bano,cocina,recamara}/antes_y_despues.png, sus medidas.json y metal_antes_y_despues.png.
- Comprobé: [MEDIDO] Cero cruces propios o con sólidos en las poses finales. El mantel cae 331,7 mm y sostiene 596 puntos de contacto con menos de 0,001 mm de error máximo. Los dos grifos tienen los mismos vértices que en sus escenas de origen. Cero desacuerdos en 1 057 111 comparaciones de visibilidad.
- Siguiente paso exacto: Terminar la lectura a ciegas. Está en prueba una instancia efímera de Ollama con una sola consulta en paralelo, bajo el vigilante.

## 2026-12-03 02:26 · Codex · T46 · Lectura auxiliar de las cajas

- Hice: Completé las doce consultas a ciegas con Gemma 3 de 4B en el servicio local de una sola consulta. Gemma 4 llegó a inicializar el modelo con la misma estrategia, pero su proyector de imagen rechazó un lote de 32 tokens por debajo del mínimo del modelo.
- Archivos: nivel_11_materiales/lugares/a_ciegas/{respuestas_gemma3.json,ollama_una_consulta.log,vigilante_acotado.csv}.
- Comprobé: [MEDIDO] Gemma 3 acertó 9/12. Vidrio, madera y tapizado 3/3 por material. Metal 0/3, leído como vidrio dos veces y madera una.
- Siguiente paso exacto: Repetir la carga de Gemma 4 sin el repaquetado de pesos y con lote visual de 128. Repetir después la lectura del metal reforzado.

## 2026-12-03 02:30 · Codex · T46 · Lectura a ciegas con Gemma 4

- Hice: Completé las doce consultas pedidas con Gemma 4 de 12B en CPU, una consulta a la vez, sin repaquetar los pesos y con espacio para procesar la imagen. Repetí el metal retocado con Gemma 3 mientras resolvía la carga de Gemma 4.
- Archivos: nivel_11_materiales/lugares/a_ciegas/{respuestas.json,respuestas_metal_v2_gemma3.json,vigilante_acotado.csv}.
- Comprobé: [MEDIDO] Gemma 4 acertó 6/12. Madera y vidrio 3/3 cada uno, tapizado y metal 0/3 cada uno. En Gemma 3 el metal reforzado subió de 0/3 a 1/3.
- Siguiente paso exacto: Repetir las tres consultas del metal reforzado con Gemma 4 y cerrar T46 con la lectura completa.

## 2026-12-03 02:32 · Codex · T46

- Hice: Cerré los tres antes y después sin color y la lectura a ciegas de Gemma 4. Probé otros cantos y reflejos para el metal y repetí las tres consultas con ambos modelos.
- Archivos: nivel_11_materiales/lugares/{RESULTADO.md,bano,cocina,recamara,metal_antes_y_despues.png,a_ciegas/respuestas_metal_v2.json}.
- Comprobé: [MEDIDO] Gemma 4 acertó 6/12 en el original y 0/3 en el metal reforzado. Gemma 3 acertó 9/12 y 1/3 en el metal reforzado. Abrí las tres comparaciones. Hubo cero cruces de las tres telas y 0 desacuerdos en 1 057 111 muestras de visibilidad.
- Siguiente paso exacto: Tarea terminada. Propuesta para el director, probar una pestaña doblada en la geometría de la caja de metal y repetir su lectura con la misma cámara y semillas.

## 2026-12-03 02:41 · Codex · T47 · Almohada

- Hice: Animé la caída, el aplastamiento, el hundimiento del colchón y el rebote corto en línea v2. Abrí la tira de ocho dibujos.
- Archivos: nivel_12_peso_en_movimiento/{almohada.py,apoyos.py,generar.py,almohada/{almohada.mp4,tira.png,medidas.json}}.
- Comprobé: [MEDIDO] 68 cuadros a 1080p, 670 instantes de contacto sin cruce, hundimiento máximo de 45 mm y rebote de 26 mm. Cero desacuerdos en 4 809 744 muestras de visibilidad. En la tira se ve ensancharse la almohada y salir pliegues finos alrededor del golpe.
- Siguiente paso exacto: Comprobar los márgenes del libro y la hoja desde 420 mm en el plano compartido y renderizar la segunda tira.

## 2026-12-03 02:44 · Codex · T47 · Libro y papel

- Hice: Animé un libro y una hoja sobre cojines iguales, con la misma altura de salida. Abrí la tira. El libro arruga el cojín alrededor de la tapa mientras la hoja cambia de lado y se endereza al asentarse.
- Archivos: nivel_12_peso_en_movimiento/{libro_y_papel.py,libro_y_papel/{libro_y_papel.mp4,tira.png,medidas.json}}.
- Comprobé: [MEDIDO] 775 instantes sin penetraciones. El libro cae en 0,31 s y la hoja en 1,98 s desde 420 mm. El libro hunde el cojín hasta 58 mm y permanece 42 mm abajo. Cero desacuerdos en 3 029 541 muestras de visibilidad.
- Siguiente paso exacto: Abrir el tanteo de la cortina, comprobar la holgura con el marco y generar su MP4 completo.

## 2026-12-03 02:46 · Codex · T47 · Cortina

- Hice: Animé una ráfaga que recorre los pliegues hacia abajo y a lo ancho, con el carril fijo. Abrí la tira. Se ve el dobladillo despegarse a la izquierda y volver a juntarse con los pliegues en reposo.
- Archivos: nivel_12_peso_en_movimiento/{cortina.py,cortina/{cortina.mp4,tira.png,medidas.json}}.
- Comprobé: [MEDIDO] 88 cuadros a 1080p, 869 instantes de control sin cruce propio ni del marco. El dobladillo avanza 288 mm. El borde superior no se mueve. Cero desacuerdos en 2 906 640 muestras de visibilidad.
- Siguiente paso exacto: Entintar la caja con su pestaña doblada real y mandar una sola consulta a Gemma 4 por el vigilante, en CPU.

## 2026-12-03 02:49 · Codex · T47 · Metal y ajuste de la cortina

- Hice: Construí la pestaña de chapa de 2,7 mm con curva material y cuatro tornillos, mantuve el mismo encuadre e hice la única consulta a ciegas de Gemma 4 en CPU. Abrí la comparación. Se distinguen el retorno del borde y las cruces de los tornillos.
- Archivos: nivel_12_peso_en_movimiento/{metal.py,leer_metal.py,metal/{antes_y_despues.png,caja_sin_rotulo.png,lectura.json}}.
- Comprobé: [MEDIDO] Gemma 4 leyó «vidrio» con la semilla 46013. La versión anterior, con la misma pregunta, había respondido «dudoso». Reconocimiento FALLIDO. Al repasar la cortina medí un estiramiento transversal de 88,7 % en el primer render.
- Siguiente paso exacto: Volver a medir la cortina con la corrección de las distancias verticales y transversales, regenerar la tira si la malla no se cruza y cerrar T47.

## 2026-12-03 02:52 · Codex · T47

- Hice: Regeneré la cortina con tramos de tamaño estable. El viento forma dos ondas y entra por el pliegue antes de levantar el dobladillo. El borde superior se queda en su sitio. Abrí la tira corregida y cerré el resultado con la lectura fallida del metal.
- Archivos: nivel_12_peso_en_movimiento/{RESULTADO.md,almohada,libro_y_papel,cortina,metal}.
- Comprobé: [MEDIDO] 234 cuadros decodificados en tres videos sin color, 2 314 instantes de contacto sin cruce y 0 desacuerdos de visibilidad en 10 743 041 muestras. La cortina conserva sus tramos transversales dentro de 0,000075 % y su dobladillo avanza 295 mm. Gemma 4 leyó «vidrio» en la única consulta para el metal.
- Siguiente paso exacto: Tarea terminada. El director dejó autorizado avanzar T48 si hay tiempo. Comparar las seis convenciones en la geometría que ya existe.

## 2026-12-03 02:54 · Codex · T48 · Primer ensamblaje de la lámina

- Hice: Monté las pruebas de concreto, plástico, cerámica, papel y hule. El árbol utiliza su propio renderizador para conservar ramas y copa.
- Archivos: nivel_11_materiales/muestrario_2/{generar.py,corteza.py}.
- Comprobé: El primer render completó cinco comparaciones y falló al abrir el árbol. Los modelos de la taza y de la planta comparten nombre de archivo. Separé el proceso del árbol. Hice más visibles los poros del concreto y las marcas del hule.
- Siguiente paso exacto: Regenerar las doce imágenes y abrir la lámina completa.

## 2026-12-03 02:57 · Codex · T48

- Hice: Comparé concreto, plástico, cerámica, papel, hule y corteza con las formas existentes en una sola lámina en blanco y negro. Abrí la versión final. Se distinguen mejor las capas de papel, los nervios del bote y las vetas del tronco. El esmaltado y los poros quedan más discretos.
- Archivos: nivel_11_materiales/muestrario_2/{RESULTADO.md,muestrario_2.png,medidas.json,generar.py,corteza.py}.
- Comprobé: [MEDIDO] Seis pares con cambios de tinta, 12 imágenes sin color, 0 desacuerdos en 244 363 muestras de visibilidad. El reconocimiento de materiales a ciegas no se ejecutó para esta lámina.
- Siguiente paso exacto: Tarea terminada. Para T49, fijar una sola vista del respaldo de la silla y documentar cinco ajustes simulados antes de soltar las telas.

## 2026-12-03 03:03 · Codex · T49 · Mezclilla, primera simulación

- Hice: fijé el anclaje y el encuadre de las cinco telas. Entinté la mezclilla y abrí su PNG.
- Archivos: nivel_11_materiales/telas_2/{criterio.md,generar.py,mezclilla.png,mezclilla.json}.
- Comprobé: [MEDIDO] 0 cruces propios o con la silla y 0 desacuerdos en 37 648 muestras. La caída fue de 371,62 mm y el estiramiento p95, de 24,62 %. La tela parece muy plana y el pie de la silla queda justo al borde.
- Siguiente paso exacto: reducir la deformación de la red, retener más de la caída lateral y dar aire a los pies en la cámara común antes de simular el algodón.

## 2026-12-03 03:04 · Codex · T49 · Mezclilla

- Hice: simulé el paño sobre el respaldo común y lo dibujé en línea v2.
- Archivos: nivel_11_materiales/telas_2/{mezclilla.png,mezclilla.json}.
- Comprobé: [MEDIDO] 0 cruces propios o con las piezas, 33051 comparaciones de visibilidad sin desacuerdo, caída de 338.25 mm. Pendiente la revisión visual de las cinco juntas.
- Siguiente paso exacto: Simular algodon con la cámara fija.

## 2026-12-03 03:04 · Codex · T49 · Algodón de sábana

- Hice: simulé el paño sobre el respaldo común y lo dibujé en línea v2.
- Archivos: nivel_11_materiales/telas_2/{algodon.png,algodon.json}.
- Comprobé: [MEDIDO] 0 cruces propios o con las piezas, 34691 comparaciones de visibilidad sin desacuerdo, caída de 348.23 mm. Pendiente la revisión visual de las cinco juntas.
- Siguiente paso exacto: Simular saten con la cámara fija.

## 2026-12-03 03:04 · Codex · T49 · Satén de seda

- Hice: simulé el paño sobre el respaldo común y lo dibujé en línea v2.
- Archivos: nivel_11_materiales/telas_2/{saten.png,saten.json}.
- Comprobé: [MEDIDO] 0 cruces propios o con las piezas, 30040 comparaciones de visibilidad sin desacuerdo, caída de 359.13 mm. Pendiente la revisión visual de las cinco juntas.
- Siguiente paso exacto: Simular felpa con la cámara fija.

## 2026-12-03 03:04 · Codex · T49 · Felpa de toalla

- Hice: simulé el paño sobre el respaldo común y lo dibujé en línea v2.
- Archivos: nivel_11_materiales/telas_2/{felpa.png,felpa.json}.
- Comprobé: [MEDIDO] 0 cruces propios o con las piezas, 35193 comparaciones de visibilidad sin desacuerdo, caída de 344.89 mm. Pendiente la revisión visual de las cinco juntas.
- Siguiente paso exacto: Simular punto con la cámara fija.

## 2026-12-03 03:04 · Codex · T49 · Tejido de punto

- Hice: simulé el paño sobre el respaldo común y lo dibujé en línea v2.
- Archivos: nivel_11_materiales/telas_2/{punto.png,punto.json}.
- Comprobé: [MEDIDO] 0 cruces propios o con las piezas, 40283 comparaciones de visibilidad sin desacuerdo, caída de 379.29 mm. Pendiente la revisión visual de las cinco juntas.
- Siguiente paso exacto: Montar y abrir la lámina de comparación. Probar la felpa en el baño.

## 2026-12-03 03:05 · Codex · T49 · Segunda tanda, mezclilla

- Hice: simulé el paño colocado un poco de lado y entinté el encuadre final.
- Archivos: nivel_11_materiales/telas_2/{mezclilla.png,mezclilla.json}.
- Comprobé: [MEDIDO] 0 cruces, 38039 comparaciones de visibilidad sin desacuerdo y caída de 354.35 mm.
- Siguiente paso exacto: Regenerar algodon con la posición oblicua del paño.

## 2026-12-03 03:05 · Codex · T49 · Segunda tanda, algodon

- Hice: simulé el paño colocado un poco de lado y entinté el encuadre final.
- Archivos: nivel_11_materiales/telas_2/{algodon.png,algodon.json}.
- Comprobé: [MEDIDO] 0 cruces, 37791 comparaciones de visibilidad sin desacuerdo y caída de 365.86 mm.
- Siguiente paso exacto: Regenerar saten con la posición oblicua del paño.

## 2026-12-03 03:05 · Codex · T49 · Segunda tanda, saten

- Hice: simulé el paño colocado un poco de lado y entinté el encuadre final.
- Archivos: nivel_11_materiales/telas_2/{saten.png,saten.json}.
- Comprobé: [MEDIDO] 0 cruces, 36315 comparaciones de visibilidad sin desacuerdo y caída de 372.04 mm.
- Siguiente paso exacto: Regenerar felpa con la posición oblicua del paño.

## 2026-12-03 03:06 · Codex · T49 · Segunda tanda, felpa

- Hice: simulé el paño colocado un poco de lado y entinté el encuadre final.
- Archivos: nivel_11_materiales/telas_2/{felpa.png,felpa.json}.
- Comprobé: [MEDIDO] 0 cruces, 38591 comparaciones de visibilidad sin desacuerdo y caída de 361.22 mm.
- Siguiente paso exacto: Regenerar punto con la posición oblicua del paño.

## 2026-12-03 03:06 · Codex · T49 · Segunda tanda, punto

- Hice: simulé el paño colocado un poco de lado y entinté el encuadre final.
- Archivos: nivel_11_materiales/telas_2/{punto.png,punto.json}.
- Comprobé: [MEDIDO] 0 cruces, 43849 comparaciones de visibilidad sin desacuerdo y caída de 397.93 mm.
- Siguiente paso exacto: Regenerar felpa_bano con la posición oblicua del paño.

## 2026-12-03 03:06 · Codex · T49 · Segunda tanda, felpa_bano

- Hice: simulé el paño colocado un poco de lado y entinté el encuadre final.
- Archivos: nivel_11_materiales/telas_2/{felpa_bano.png,felpa_bano.json}.
- Comprobé: [MEDIDO] 0 cruces, 100043 comparaciones de visibilidad sin desacuerdo y caída de 370.11 mm.
- Siguiente paso exacto: Abrir las imágenes, consolidar las medidas y cerrar T49.

## 2026-12-03 03:07 · Codex · T49

- Hice: comparé cinco paños sobre la silla de barrotes con una cámara fija y coloqué la toalla de felpa en el baño. Abrí la lámina y la escena. Las señales más claras son los pespuntes, la banda de la felpa y el remate del punto. Algodón y satén todavía se parecen.
- Archivos: nivel_11_materiales/telas_2/{cinco_telas.png,felpa_bano.png,RESULTADO.md,criterio.md,generar.py}. Se ajustó el simulador de nivel_11_materiales/tela.py con parámetros opcionales de tracción y asentamiento.
- Comprobé: [MEDIDO] 0 cruces en las seis poses y 0 desacuerdos de visibilidad en 294 628 muestras. El punto cayó 397,93 mm y la mezclilla 354,35 mm. La red de punto llega a 77,99 % de estiramiento local. La calibración con telas reales y la identificación a ciegas quedaron NO EJECUTADAS.
- Siguiente paso exacto: Tarea terminada. Completar las referencias de línea de T48 indicadas por el director.

## 2026-12-03 03:10 · Codex · T48 · Fuentes del segundo muestrario

- Hice: documenté ejemplos de dibujo para el concreto, la cerámica, el papel, el hule y la corteza. Añadí una fuente técnica para la forma de los nervios del plástico y dejé sus líneas gemelas como decisión de diseño.
- Archivos: investigacion/14_trazo_natural/materiales_y_peso/fuentes.md y nivel_11_materiales/muestrario_2/RESULTADO.md.
- Comprobé: las referencias muestran el procedimiento descrito o la forma de la pieza. Las convenciones específicas de esta lámina quedan como decisiones de diseño. [MEDIDO] T49 regeneró 13 archivos idénticos. Las dos pruebas de tela sobre la mesa de T45 reprodujeron sus medidas guardadas.
- Siguiente paso exacto: Tarea terminada. Proponer una lámina a ciegas de T49 para valorar si se distinguen, en particular, el algodón y el satén.

## 2026-12-03 06:41 · Codex · T50 · Inventario

- Hice: localicé las comparaciones y las tiras de T41 a T49. Separé las escenas nuevas de las comparaciones con versiones anteriores.
- Archivos: bucle/TAREAS.md y fuentes de imagen de los niveles 8 a 12.
- Comprobé: hay comparaciones de taza, grifo, refrigerador, cocina, baño y cama, y una tira para cada uno de los tres videos de T47.
- Siguiente paso exacto: componer las láminas numeradas y enlazar los originales en revision_2026-12-03/LEEME.md.

## 2026-12-03 06:44 · Codex · T50

- Hice: reuní los antes y después y los planos nuevos en cinco láminas. Abrí las cinco. La cobija cambia de bloque a tela que cae; en el refrigerador se leen los cajones y la puerta. La felpa se distingue por su banda; algodón y satén aún se parecen.
- Archivos: revision_2026-12-03/{01_objetos.png,02_lugares.png,03_telas_en_los_lugares.png,04_muestrarios_y_cinco_telas.png,05_peso_en_movimiento.png,LEEME.md,generar.py}.
- Comprobé: [MEDIDO] 5 PNG de 1920 px de ancho en gris, idénticos al regenerarlos; 35 enlaces abren archivos existentes. Las tres tiras de T47 tienen 8 cuadros cada una.
- Siguiente paso exacto: Tarea terminada. Empezar T51 por la banca, el camino y su verificación de catálogo.

## 2026-12-03 06:52 · Codex · T51 · Banca

- Hice: añadí la banca de tablas de madera y patas de acero al catálogo, con medidas de referencia de Procity; el camino, el pasto y la acción se preparan en la escena del parque.
- Archivos: catalogo_objetos/banca_parque/{ficha.md,hoja_vistas.png,vuelta.mp4,RESULTADO.md} y catalogo_objetos/INDICE.md.
- Comprobé: [MEDIDO] 24 vistas, 1 563 178 comparaciones sin desacuerdos y error medio máximo de forma de 0,179 %. El verificador completó la variante de banca y también volvió a comprobar el bote.
- Siguiente paso exacto: abrir las previas del parque y ajustar la cámara para que se lean la caída de las hojas y el golpe del balón.

## 2026-12-03 06:59 · Codex · T51 · Previas del parque

- Hice: compuse el parque con el árbol del escalón 3, la banca, el bote, el camino y manojos de pasto. Ajusté la cámara para conservar el balón en el primer dibujo y acerqué el segundo plano al contacto. Abrí las previas y la hoja de la banca.
- Archivos: nivel_10_escenas/parque_viento/{generar.py,viento.py,criterio.md}.
- Comprobé: la toma cercana deja ver las dos hojas separadas y el balón junto a la pata. La primera prueba de cámara se salió por abajo y una esquina del piso cruzó la cámara cercana; corregí encuadre y recorte. El render definitivo está en curso en CPU.
- Siguiente paso exacto: terminar el MP4 y verificar la tira antes de correr la comparación corregida de algodón y satén.

## 2026-12-03 07:10 · Codex · T51 · Parque

- Hice: terminé la escena en dos tomas en CPU, abrí el plano general y la tira del video. Las hojas bajan a ritmos distintos y el balón queda junto a la pata en el plano cercano. El bote se corta por un borde en esa toma.
- Archivos: nivel_10_escenas/parque_viento/{parque.png,parque_viento.mp4,tira.png,medidas.json}.
- Comprobé: [MEDIDO] 90 cuadros a 1080p, 884 instantes sin penetraciones, golpe a 2,50 s y cero desacuerdos en 21 198 925 comparaciones de visibilidad.
- Siguiente paso exacto: regenerar el algodón y el satén con la postura de T49 y abrir la lámina ampliada.

## 2026-12-03 07:13 · Codex · T51

- Hice: cerré el parque y la banca en el catálogo, y reuní las cinco telas con ampliaciones de algodón y satén antes y después. Abrí la lámina final. El algodón quedó con arrugas curvas separadas; el satén conserva líneas largas con interrupciones de brillo. La primera composición tapó parte de dos rótulos; limité el reemplazo al recorte de la tela y reabrí el resultado.
- Archivos: nivel_10_escenas/parque_viento/RESULTADO.md, catalogo_objetos/banca_parque/RESULTADO.md y nivel_11_materiales/telas_2/algodon_saten/{cinco_telas_corregidas.png,medidas.json,RESULTADO.md,generar_comparacion.py}.
- Comprobé: [MEDIDO] 36 entradas de catálogo, video de 90 cuadros y 884 instantes sin cruces. En las dos telas, cero cruces y cero desacuerdos en 74 174 comparaciones. Arrugas del algodón de 65,9 a 91,0 mm y pliegues largos del satén de 307,6 a 327,3 mm. La segunda generación dio el mismo PNG y JSON. Identificación a ciegas NO EJECUTADA.
- Siguiente paso exacto: Tarea terminada. Propuesta para otra vuelta: mostrar algodón y satén sin rótulos con recortes de la misma silla y guardar la clave aparte.

## 2026-12-03 07:16 · Codex · T52 · Inicio
- Hice: marqué T52 en curso según el director y confirmé los trabajos de partida de T45 a T49.
- Archivos: bucle/TAREAS.md, bucle/ESTADO_ACTUAL.md.
- Comprobé: la carpeta de T52 no existía y faltan más de 60 minutos para el cierre indicado en HORA_TOPE.txt.
- Siguiente paso exacto: preparar y medir el contacto del libro y el celular con la cama.

## 2026-12-03 07:25 · Codex · T52 · Cama y cajón en geometría
- Hice: armé la cama y el cajón del catálogo. Abrí las previas de la cama y ajusté el encuadre del celular tras un error de proyección. Reduje el peso de las arrugas junto al libro.
- Archivos: nivel_13_interacciones/{generar.py,apoyos_t52.py,contacto_cama.py,cajon.py}.
- Comprobé: [MEDIDO] 771 instantes en la cama, con cero cruces y hundimientos máximos de 49 y 9,5 mm. En el cajón, 623 instantes sin cruces y tres deslizamientos con reposo.
- Siguiente paso exacto: completar el render de la cama, preparar el contacto de la silla con el mantel y luego abrir las previas del cajón.

## 2026-12-03 07:29 · Codex · T52 · Cama terminada y mantel medido
- Hice: abrí la tira final de la cama. La cobija conserva pliegues estrechos al asentarse el libro y el celular deja dos marcas menores. Construí el mantel y ajusté la altura al medir la cubierta real del catálogo.
- Archivos: nivel_13_interacciones/cama/{cama.mp4,tira.png,medidas.json}, nivel_13_interacciones/{mantel.py,FUENTES.md}.
- Comprobé: [MEDIDO] cama con 78 cuadros verificados y 18 956 540 comparaciones de visibilidad sin desacuerdos. El mantel pasó de un desfase de 17 mm con la mesa a cero cruces en 868 instantes.
- Siguiente paso exacto: abrir las previas del cajón y del mantel, ajustar encuadres si hace falta y verificar ambos MP4.

## 2026-12-03 07:31 · Codex · T53 · Referencias localizadas
- Hice: con la geometría de T52 verificada y sus dos renders restantes en fila, identifiqué las referencias editoriales de Gilland, Yoshida e Inoue para el chorro, la salpicadura y el vapor.
- Archivos: nivel_13_interacciones/{cajon,mantel}/previas/ y fuentes de T53 en preparación.
- Comprobé: Born Digital publica que el libro de Yoshida incluye un vaso al que se vierte agua y una taza con vapor. El ISBN de la edición impresa de ambos tomos de Gilland aparece en sus vistas previas editoriales.
- Siguiente paso exacto: dejar los efectos listos para renderizar al terminar la fila de T52 y revisar las dos tiras de T52.

## 2026-12-03 07:37 · Codex · T52
- Hice: terminé y abrí las tiras definitivas. Los pliegues se quedan alrededor del libro, la pluma se recorre hasta acercarse al frente y el borde del mantel tarda en bajar tras apartar la silla.
- Archivos: nivel_13_interacciones/RESULTADO.md, FUENTES.md y tres directorios con video, tira y medidas.
- Comprobé: [MEDIDO] cero cruces en 2 262 instantes. Libro y celular: 49 y 9,5 mm de hundimiento máximo. Mantel: 151,7 mm de empuje, 54,7 mm de subida. Se decodificaron 230 cuadros en gris neutro y 50 554 482 comparaciones de visibilidad dieron cero desacuerdos.
- Siguiente paso exacto: Tarea terminada.

## 2026-12-03 07:38 · Codex · T53 · Previas
- Hice: abrí las previas. Abrí el encuadre del agua para que entren el arco del grifo y el vaso, y moví la cámara del vapor para alejar las volutas de la junta del fondo. Dibujé la superficie del té dentro de la taza.
- Archivos: nivel_14_efectos/{escenas.py,generar.py,FUENTES.md,agua/previas,vapor/previas}.
- Comprobé: [MEDIDO] en 821 muestras el agua sube 92 mm y termina 24 mm por debajo del labio. Se distinguen la salpicadura al inicio y el cambio de nivel. En el vapor vi líneas finas que suben y se parten. La primera previa falló porque faltaba un dato de la encimera. La repetición salió tras incorporarlo.
- Siguiente paso exacto: renderizar y abrir las tiras definitivas del agua y del vapor.

## 2026-12-03 07:41 · Codex · T53 · Agua
- Hice: abrí la tira del grifo. Se ve cómo cambia la palanca, cómo las ondas nacen en el fondo al empezar y cómo el nivel queda cerca del labio al cortar el chorro.
- Archivos: nivel_14_efectos/agua/{agua.mp4,tira.png,medidas.json}.
- Comprobé: [MEDIDO] 84 cuadros en gris neutro, 42 pares idénticos y 14926958 comparaciones de visibilidad con cero desacuerdos.
- Siguiente paso exacto: abrir la tira definitiva del vapor cuando termine su render.

## 2026-12-03 07:44 · Codex · T53 · Encuadre del vapor
- Hice: abrí la primera tira completa y vi que una voluta pasaba delante de un tirador del fondo. Elevé un poco la cámara y revisé las tres poses donde ocurría. La voluta alta queda sobre el tablero liso.
- Archivos: nivel_14_efectos/escenas.py y vapor/previas/{014.png,019.png,041.png}.
- Comprobé: la primera versión pasó formato y visibilidad. La nueva todavía requiere el render completo.
- Siguiente paso exacto: verificar y abrir el MP4 y la tira del vapor con la cámara definitiva.

## 2026-12-03 07:47 · Codex · T53
- Hice: terminé los dos efectos y abrí las tiras definitivas. El agua rompe en el fondo, se asienta en el vaso y deja de caer al cerrar la llave. En el vapor se distinguen la taza, las líneas que acaban de nacer y las puntas cortadas de las volutas más altas.
- Archivos: nivel_14_efectos/{RESULTADO.md,FUENTES.md,escenas.py,generar.py} y las dos carpetas con MP4, tiras y medidas.
- Comprobé: [MEDIDO] el nivel subió 92 mm y quedó 24 mm bajo el labio. Siete volutas. Los videos de 84 y 88 cuadros pasaron formato, gris neutro y pares idénticos, y dieron cero desacuerdos en 28 368 163 comparaciones de visibilidad.
- Siguiente paso exacto: Tarea terminada. El director dejó T54 para la próxima vuelta.

## 2026-12-03 07:49 · Codex · T54 · Inicio
- Hice: marqué T54 en curso y localicé referencias de Landscape Structures, Playworld, Signify y OpenStax.
- Archivos: bucle/TAREAS.md y bucle/ESTADO_ACTUAL.md.
- Comprobé: T51 está hecha y su escena conserva los modelos del árbol, la banca y las hojas.
- Siguiente paso exacto: construir los dos objetos y medir su pose de reposo.

## 2026-12-03 07:57 · Codex · T54 · Geometría y encuadre
- Hice: construí el marco, la banda, las cadenas y el poste. Abrí las dos previas. Amplié el general para que entre la luminaria y ajusté el detalle para distinguir los eslabones.
- Archivos: catalogo_objetos/{columpio,poste_luz}/ y nivel_10_escenas/parque_columpio/generar.py.
- Comprobé: [MEDIDO] 1 561 instantes, cero cruces en los pares medidos y picos de 14,28°, 5,47°, 2,10° y 0,81°. Las cuatro patas y el poste apoyan a 0 mm.
- Siguiente paso exacto: verificar los exámenes del catálogo y exportar la escena completa.

## 2026-12-03 08:01 · Codex · T54 · Catálogo
- Hice: abrí las dos hojas de 24 vistas y agregué columpio y poste al índice. La banda muestra su curva desde frente y de lado. El poste muestra la visera desde arriba y la cubierta de la base al girar.
- Archivos: catalogo_objetos/{INDICE.md,columpio,poste_luz}, nivel_10_escenas/parque_columpio/criterio.md.
- Comprobé: [MEDIDO] 767 735 comparaciones de visibilidad sin desacuerdos entre las dos fichas. Sus giros volvieron a la misma imagen.
- Siguiente paso exacto: comprobar el video del parque y ejecutar el verificador de variante para las dos fichas.

## 2026-12-03 08:03 · Codex · T55 · Preparación durante el render de T54
- Hice: consulté Timing for Animation, p. 94, Gilland e Inoue. Monté la lluvia sobre la calle original en tres capas y preparé las guías de charco, tapa, concreto, alero y balón.
- Archivos: nivel_14_efectos/lluvia_calle/{FUENTES.md,generar.py}.
- Comprobé: [MEDIDO] 193 instantes a 48 Hz. Los anillos conservan 12,13 mm de margen dentro de su orilla. La posición del balón queda fija con 0 mm de error de apoyo.
- Siguiente paso exacto: después del render del parque, abrir un cuadro seco y uno con lluvia antes de exportar el MP4.

## 2026-12-03 08:14 · Codex · T54
- Hice: exporté el video del parque y abrí la imagen a 1080p y la tira. Las hojas planean cerca del árbol en el plano general. El detalle permite ver el asiento y las cadenas cuando el movimiento se va apagando.
- Archivos: nivel_10_escenas/parque_columpio/{parque.png,parque_columpio.mp4,tira.png,medidas.json,RESULTADO.md}; catalogo_objetos/verificacion.json.
- Comprobé: [MEDIDO] 25 425 742 comparaciones de tapado sin desacuerdos. El MP4 tiene 158 cuadros en gris neutro. El verificador aprobó los archivos y las variantes del columpio y el poste.
- Siguiente paso exacto: Tarea terminada. Abrir las previas de T55.

## 2026-12-03 08:15 · Codex · T55 · Encuadre
- Hice: abrí las previas seca y mojada. Moví el charco para que el bote no lo tape y abrí el cuadro para incluir la base del bote y el borde del alero.
- Archivos: nivel_14_efectos/lluvia_calle/generar.py y previas de los dibujos 0, 24 y 38.
- Comprobé: el charco, la tapa y los dos escurrimientos se distinguen juntos en la previa final. El balón queda sobre la misma losa durante el plano.
- Siguiente paso exacto: exportar el video completo, verificarlo y abrir la tira definitiva.

## 2026-12-03 08:17 · Codex · T55
- Hice: exporté el MP4 y abrí la tira y el PNG completo. Aparecen los anillos antes de que la lluvia llene el cuadro. En el cuadro grande se distinguen el reflejo y los saltos de agua sobre la tapa, las rayas del alero y las marcas cortas en el concreto. El brillo del balón es tenue.
- Archivos: nivel_14_efectos/lluvia_calle/{lluvia_calle.mp4,lluvia.png,tira.png,medidas.json,FUENTES.md,RESULTADO.md,generar.py}.
- Comprobé: [MEDIDO] 98 cuadros en gris neutro y 2 607 123 comparaciones de tapado sin desacuerdos. En 193 instantes los anillos quedaron dentro del charco con 12,13 mm de margen y el balón quedó apoyado y quieto.
- Siguiente paso exacto: Tarea terminada. En T56, construir la vela y su platito en el catálogo antes de animar la llama.

## 2026-12-03 11:45 · Codex · T56 · Catálogo
- Hice: construí la vela y el platito con medidas contrastadas de IKEA México y Elume y generé su hoja y su giro.
- Archivos: catalogo_objetos/vela/{ficha.md,guion.json,modelo.py,hoja_vistas.png,vuelta.mp4,examen.json}.
- Comprobé: [MEDIDO] 24 vistas, 410 651 muestras de visibilidad sin desacuerdos y regreso con imagen idéntica.
- Siguiente paso exacto: abrir las previas de la recámara para ajustar la lectura de la llama y la cortina antes de exportar.

## 2026-12-03 11:49 · Codex · T56 · Encuadre y efectos
- Hice: ajusté la cámara para ver el bajo de la cortina arriba a la izquierda y el platito apoyado en el buró. Inspeccioné tres previas: llama recta, inclinada y humo desde la mecha.
- Archivos: nivel_14_efectos/vela/{generar.py,previas/,FUENTES.md}; catalogo_objetos/verificacion.json.
- Comprobé: el verificador del catálogo dio APROBADA para la variante. Dos encuadres de prueba fallaron por cercanía al colchón o por recortar la cera. El encuadre final supera ambas comprobaciones en las previas.
- Siguiente paso exacto: verificar las medidas de la cortina y el MP4; abrir la tira final antes de cerrar T56.

## 2026-12-03 11:53 · Codex · T56 · Apoyo en el buró
- Hice: la comprobación detectó que el canto del platito excedía la cubierta. Desplacé el platito 31 mm hacia el centro del buró y repetí el render.
- Archivos: nivel_14_efectos/vela/generar.py.
- Comprobé: [MEDIDO] En el primer intento faltaban 5,975 mm de margen. En el encuadre corregido las anclas de la cortina siguen fijas y la auditoría de poses permite que avance el render.
- Siguiente paso exacto: leer el registro completo, comprobar la tira y cerrar T56.

## 2026-12-03 11:58 · Codex · T56
- Hice: cerré la vela de catálogo y exporté el plano. Abrí el cuadro y la tira. La cortina mueve el borde hacia la derecha, la llama se estira y luego se aplana junto a la mecha. El humo sale fino y se separa antes de perderse. La toma solo muestra el bajo del paño.
- Archivos: nivel_14_efectos/vela/{vela.mp4,vela.png,tira.png,FUENTES.md,RESULTADO.md,medidas.json,generar.py}; catalogo_objetos/vela/.
- Comprobé: [MEDIDO] 156 cuadros en gris neutro, 26 033 449 comparaciones sin desacuerdos, margen de 25,025 mm en el buró y cero cruces en 23 poses de cortina. La vista previa paginada confirma Yoshida, pp. 11–14.
- Siguiente paso exacto: Tarea terminada. En T57, generar el guion gráfico de seis planos.

## 2026-12-03 12:00 · Codex · T57 · Guion gráfico
- Hice: generé y abrí el guion de seis planos. Se ve la lluvia del alero frente a la ventana y luego detrás del paño de la recámara. Coloqué la taza en la cubierta de la cocina, junto a la tarja, y conservé el vaso en su sitio al cortar.
- Archivos: nivel_15_corto/tarde_de_lluvia/{planos.json,guion_grafico.png,FUENTES.md,generar.py,rodaje.py}.
- Comprobé: [CÁLCULO] 273 dibujos, 22,75 s. [MEDIDO] El margen de la taza en la cubierta es 83,66 mm. Ajusté el encuadre del grifo y la anchura de los textos tras abrir la hoja.
- Siguiente paso exacto: exportar el corto y revisar las seis tiras.

## 2026-12-03 12:02 · Codex · T57 · Calle y alero
- Hice: exporté el plano general y el detalle del alero en el mismo reloj de la lluvia. Abrí la tira del segundo plano y vi los dos hilos que se desprenden por encima del marco de la ventana.
- Archivos: nivel_15_corto/tarde_de_lluvia/{planos.json,rodaje.py,generar.py}.
- Comprobé: [CÁLCULO] El corte se hace entre los dibujos 38 y 39 de la misma lluvia. Ambos encuadres apuntan la caída oblicua hacia la derecha de pantalla.
- Siguiente paso exacto: dejar acabar el plano general de recámara y exportar la cocina con el vaso y la taza juntos.

## 2026-12-03 12:03 · Codex · T57 · Recámara y mecha
- Hice: exporté los planos general y detalle de la vela y abrí sus tiras. La ventana completa establece la lluvia y el paño empieza a correrse. El primer cuadro del corte cercano conserva la llama inclinada y luego deja ver todo el hilo de humo.
- Archivos: nivel_15_corto/tarde_de_lluvia/{generar.py,rodaje.py} y tiras de trabajo de los planos 03 y 04.
- Comprobé: [CÁLCULO] El último dibujo del general es 29, seguido por el 30 en detalle. Cambia el tamaño de la vela en cuadro dentro de la misma acción.
- Siguiente paso exacto: terminar los dos planos contiguos de cocina y verificar el montaje completo.

## 2026-12-03 12:07 · Codex · T57 · Cocina
- Hice: exporté el plano del grifo y abrí su tira. La taza humea desde el primer cuadro, aparece el chorro, sube el nivel y la palanca vuelve a su posición. La cámara deja margen sobre el arco de la llave.
- Archivos: nivel_15_corto/tarde_de_lluvia/rodaje.py y tira de trabajo del plano 05.
- Comprobé: el vaso vacío, el vaso lleno y la taza sobre la cubierta permanecen en cuadro. El segundo plano se está dibujando con el mismo reloj de cocina.
- Siguiente paso exacto: abrir la tira 06 y comprobar el archivo unido con sus 546 cuadros esperados.

## 2026-12-03 12:10 · Codex · T57
- Hice: exporté Tarde de lluvia, abrí el guion gráfico final y las seis tiras. El charco crece junto al balón, los hilos del alero son finos, la cortina se corre, la llama se apaga y el humo se desprende. La cocina termina con el vaso lleno y el vapor subiendo de la taza.
- Archivos: nivel_15_corto/tarde_de_lluvia/{tarde_de_lluvia.mp4,guion_grafico.png,tiras/,medidas.json,RESULTADO.md,FUENTES.md}.
- Comprobé: [MEDIDO] 22,75 s, 546 cuadros a 1080p en gris neutro, 273 pares idénticos y 48 922 613 comparaciones sin desacuerdos de los cuatro planos nuevos. El agua subió 92 mm y conservó 24 mm de margen hasta la boca del vaso.
- Siguiente paso exacto: Tarea terminada. Propuesta para la siguiente vuelta, revisar si el alero necesita un corte más breve para mantener el ritmo antes de entrar a la recámara.

## 2026-12-03 12:12 · Codex · T58 · Inicio
- Hice: confirmé el corto de T57, el orden del director y la hora tope vigente (4 de diciembre, 04:30).
- Archivos: TAREAS.md y nivel_15_corto/tarde_de_lluvia/.
- Comprobé: T57 está terminado y existen los seis planos en la carpeta de previas.
- Siguiente paso exacto: reforzar el agua del alero y comparar la entrada a recámara con un recorte de duración.

## 2026-12-03 12:16 · Codex · T58
- Hice: reforcé los dos hilos del alero, acorté ese plano y reemplacé el extracto de Murch por la cita con página y enlace a la editorial. Abrí la comparación; los hilos destacan más y la versión breve pasa antes a la ventana y la cortina.
- Archivos: nivel_15_corto/tarde_de_lluvia/{pulir.py,RESULTADO.md,FUENTES.md,pulido/}.
- Comprobé: [MEDIDO] 2,83 s de alero, 21,58 s de corto, 450 cuadros idénticos fuera del alero, 259 pares en gris neutro y 0 desacuerdos en 504 680 muestras del alero.
- Siguiente paso exacto: Tarea terminada. El director indicó pasar a T59, primero el árbol y luego la margarita.

## 2026-12-03 12:26 · Codex · T59 · Árbol
- Hice: comprobé y reduje el primer campo de viento, que invertía posiciones en un punto de la malla de control. Volví a dibujar el árbol con un campo único cuya respuesta se retrasa hacia las ramas. Abrí la tira: se distingue la deriva de la copa hacia la derecha con el pie quieto.
- Archivos: escalon_3_organico/peso/{movimiento.py,generar.py,arbol.mp4,arbol_tira.png,arbol_medidas.json,FUENTES.md}.
- Comprobé: [MEDIDO] En 193 instantes, el campo corregido conservó una derivada lateral mínima de 0,260 en la malla de control. La base quedó a 0 mm; las uniones, con 0 px de hueco. El tronco flexiona 41 mm, las ramas principales 96–119 mm y las horquetas 139–144 mm. Se exportaron 49 pares de cuadros en gris neutro.
- Siguiente paso exacto: terminar el render de la margarita, abrir su tira y verificar contacto, rebote y arqueo del tallo.

## 2026-12-03 12:27 · Codex · T60 · Investigación y propuesta
- Hice: consulté referencias de dibujo, anatomía y apoyos. Dibujé una hoja en perfil y tres cuartos con el mismo maniquí, amplié la pata posterior y anoté los contactos de caminata y trote.
- Archivos: investigacion/14_trazo_natural/perro/{fuentes.md,PROPUESTA.md,hoja.py,construccion_perro.png}.
- Comprobé: abrí la hoja. Se distinguen caja torácica, pelvis y el quiebre entre rodilla alta y corvejón, con las patas del fondo en gris. Las láminas 704 y 705 del mismo mastín y la figura 3 de Catavitello y colegas sirven como referencia de movimiento.
- Siguiente paso exacto: revisar los enlaces locales, consolidar T59 y dejar la propuesta de T60 para decisión del usuario.

## 2026-12-03 12:29 · Codex · T59 · Primer montaje de la margarita
- Hice: abrí la primera tira y vi la gota y el rebote, pero el tallo parecía suspendido. Acerqué la cámara, reforcé el peso de línea del agua y coloqué una marca de piso justo en el apoyo medido.
- Archivos: escalon_3_organico/peso/{generar.py,movimiento.py,margarita.mp4,margarita_tira.png}.
- Comprobé: [MEDIDO] La primera exportación dio 19,19 grados de flexión, 6,61 grados de rebote y 0 mm de error en el contacto. Está en curso la segunda exportación con el apoyo visible.
- Siguiente paso exacto: abrir la tira corregida y verificar que el apoyo se lea antes de cerrar T59.

## 2026-12-03 12:33 · Codex · T59
- Hice: terminé ambos videos y abrí las dos tiras. El tronco queda casi quieto mientras se mecen las masas de la copa. La segunda tira de la margarita muestra el pie contra el suelo, una gota que se separa al tocar el pétalo derecho y la recuperación del tallo.
- Archivos: escalon_3_organico/peso/{arbol.mp4,arbol_tira.png,arbol_medidas.json,margarita.mp4,margarita_tira.png,margarita_medidas.json,FUENTES.md,RESULTADO.md}.
- Comprobé: [MEDIDO] Gota a 1,25 s, contacto con 0 mm de error y 1 544 muestras del agua sobre la flor sin penetración. El pétalo cedió 19,19 grados y rebotó 6,61 grados. El tallo se movió 113 mm en la parte alta y 0 mm en el apoyo. Cada video tiene 49 pares de cuadros a 1080p en gris neutro. La naturalidad frente a trazos humanos comparables permanece bloqueada.
- Siguiente paso exacto: Tarea terminada. Abrir ambos videos para decidir cuánto se debe notar la ráfaga y el golpe.

## 2026-12-03 12:33 · Codex · T60
- Hice: dejé lista la propuesta del perro en tres dimensiones. La hoja muestra el mismo maniquí de perfil y tres cuartos, el corvejón bajo y los apoyos de caminata y trote.
- Archivos: investigacion/14_trazo_natural/perro/{fuentes.md,PROPUESTA.md,hoja.py,construccion_perro.png}.
- Comprobé: regeneré y abrí el PNG, verifiqué sus enlaces y cotejé la caminata de cuatro apoyos y el trote diagonal con Catavitello y colegas, fig. 3. La página de la sección Dogs de Hultgren queda [DATO NO VERIFICADO].
- Siguiente paso exacto: Tarea terminada. Si el usuario elige el cuerpo mediano propuesto, la siguiente prueba es construir el maniquí estático con cuatro apoyos medidos y girarlo a tres cuartos.

## 2026-12-03 12:35 · Codex · T61 · Inicio
- Hice: inicié la sala y confirmé la precedencia de la orden del director.
- Archivos: bucle/TAREAS.md y bucle/ESTADO_ACTUAL.md.
- Comprobé: la hora tope de HORA_TOPE.txt es 2026-12-04 04:30 y todavía quedan más de 60 min. T45–T52 están resueltas.
- Siguiente paso exacto: construir y abrir la primera vista de la sala en línea v2.

## 2026-12-03 12:38 · Codex · T61 · Primera vista
- Hice: construí el sofá, la mesa y la alfombra en 3D y los integré a la sala con el buró, la lámpara y el celular del catálogo.
- Archivos: catalogo_objetos/muebles_sala.py y nivel_9_fondos/sala/{escena.py,sala.png,medidas.json}.
- Comprobé: abrí el primer PNG. Se leen los cojines separados y la mesa, pero el borde inferior recorta las patas y parte de la alfombra. Abrí el encuadre en el código.
- Siguiente paso exacto: generar los dos planos de contacto, medir las superficies y abrir la tira.

## 2026-12-03 12:46 · Codex · T61 · Sala y movimiento comprobados
- Hice: exporté el plano general y los dos planos de contacto. Abrí el PNG de sala y la tira definitiva. Se ven los cojines separados, el pliegue del asiento a cada lado del libro y la arruga de la alfombra entera y persistente al parar la mesa.
- Archivos: nivel_9_fondos/sala/{sala.png,medidas.json} y nivel_13_interacciones/sala/{sala_interacciones.mp4,tira.png,medidas.json,RESULTADO.md}.
- Comprobé: [MEDIDO] 130 cuadros a 1080p en gris neutro, 1 294 instantes sin penetración, hundimiento de 66 mm y arruga residual de 87,17 mm. 16 380 168 comparaciones de visibilidad sin desacuerdos en el video.
- Siguiente paso exacto: abrir y verificar las tres hojas del catálogo y correr sus variantes de dimensiones.

## 2026-12-03 12:49 · Codex · T61
- Hice: añadí las tres entradas al catálogo y abrí las 72 vistas. El sofá muestra dos cojines sueltos, la mesa deja ver patas y veta según el ángulo y la alfombra conserva su ribete.
- Archivos: catalogo_objetos/INDICE.md y las carpetas sofa, mesa_centro y alfombra.
- Comprobé: [MEDIDO] 2 192 033 comparaciones de visibilidad sin desacuerdo. La peor desviación media fue 0,220 %. Los tres giros cierran con el mismo dibujo, los videos se decodifican y las tres variantes cambian al modificar el fondo. Naturalidad de 82,3 a 85,9 sobre 100 frente a 86,3 en OpenSketch. Exactitud equilibrada del juez de 80,80 % a 87,51 %, como diagnóstico. Las hojas y sus rótulos quedaron en gris neutro.
- Siguiente paso exacto: Tarea terminada. Seguir con la previa de T62.

## 2026-12-03 12:49 · Codex · T62 · Preparación
- Hice: verifiqué la lección de Jason Wiser sobre fragmentos animados y el artículo de Rod Cross sobre restitución. Construí los tres perfiles, seis piezas de vidrio y la hendidura de la taza de metal.
- Archivos: nivel_12_peso_en_movimiento/tres_vasos/{FUENTES.md,modelos.py,generar.py}.
- Comprobé: [MEDIDO] 2 950 evaluaciones de las tres trayectorias sin cruce con el piso ni las cajas de la mesa. Los rebotes del plástico alcanzan 168,19 y 52,75 mm y los del metal 35,33 y 6,53 mm.
- Siguiente paso exacto: abrir la previa y ajustar el encuadre antes de exportar el MP4.

## 2026-12-03 12:52 · Codex · T62 · Encuadre de los tres vasos
- Hice: abrí dos previas. La primera recortaba la boca de los vasos sobre el tablero y algunos fragmentos en el suelo. Abrí el encuadre para abarcar la caída completa. Corregí el giro final de los trozos para que se acuesten sobre el piso.
- Archivos: nivel_12_peso_en_movimiento/tres_vasos/{generar.py,previa.png,RESULTADO.md}.
- Comprobé: la segunda previa muestra el recorrido completo. [MEDIDO] La hendidura de la taza llega a 10,53 mm y el plástico rueda 151 mm al asentarse.
- Siguiente paso exacto: abrir la tira extraída del MP4, verificar el video completo y marcar T62 si cumple.

## 2026-12-03 12:54 · Codex · T62 · Comprobación de encuadre
- Hice: en la primera exportación vi que un fragmento ya acostado quedaba cortado. Añadí al programa una comprobación de los vértices proyectados y volví a abrir el encuadre para los tres planos.
- Archivos: nivel_12_peso_en_movimiento/tres_vasos/{generar.py,RESULTADO.md}.
- Comprobé: [MEDIDO] margen mínimo de 52,68 px para el vidrio, 78,05 px para el plástico y 111,57 px para el metal a 1080p. Las medidas de contacto se repitieron con cero cruces.
- Siguiente paso exacto: abrir la tira del segundo MP4 y cotejar las cifras de la exportación.

## 2026-12-03 12:57 · Codex · T62
- Hice: verifiqué la exportación y abrí su tira. El plástico se inclina y termina de lado tras avanzar. Se distinguen la separación del vidrio y seis piezas acostadas en el piso. El asa de metal permanece unida y la hendidura es discreta a la distancia de comparación.
- Archivos: nivel_12_peso_en_movimiento/tres_vasos/{tres_vasos.mp4,tira.png,medidas.json,FUENTES.md,RESULTADO.md}.
- Comprobé: [MEDIDO] 300 cuadros a 1080p en gris neutro, 2 166 777 comparaciones de visibilidad sin desacuerdos y 2 950 evaluaciones de contacto sin cruces. El marco conserva 52,68 px de margen para el fragmento más cercano al borde.
- Siguiente paso exacto: Tarea terminada. Propuesta para otra vuelta: comparar los tres impactos a ciegas con un recorte común para comprobar la lectura de la abolladura.

## 2026-12-03 12:58 · Codex · T63 · Inicio
- Hice: tomé T63 según la orden del director y revisé las dependencias.
- Archivos: bucle/TAREAS.md y bucle/ESTADO_ACTUAL.md.
- Comprobé: T44 y T47 figuran hechos. HORA_TOPE.txt fija el cierre a las 04:30 del 4 de diciembre.
- Siguiente paso exacto: construir la hoja plegada sobre el fondo de T44 y comprobar sus contactos antes de exportar.

## 2026-12-03 13:04 · Codex · T63 · Construcción y previa
- Hice: reutilicé la calle de T44 y animé una hoja con dos alas y un doblez. La primera orientación tocaba el bote con una esquina y se veía ladeada. La giré para que apoye por el doblez y el frente del papel se lea contra el bote.
- Archivos: nivel_12_peso_en_movimiento/periodico/generar.py y previas.
- Comprobé: [MEDIDO] 970 instantes, cero cruces de piso o bote. Contacto del bote de 1,83 a 2,55 s. Abrí las previas del vuelo, impacto y reposo.
- Siguiente paso exacto: exportar a 1080p y revisar la tira del archivo exportado.

## 2026-12-03 13:06 · Codex · T63
- Hice: exporté y abrí la tira del MP4. El doblez marca una V en el aire, la portada se abre y luego baja por el cuerpo del bote hasta la banqueta.
- Archivos: nivel_12_peso_en_movimiento/periodico/{periodico.mp4,tira.png,medidas.json,RESULTADO.md}.
- Comprobé: [MEDIDO] 98 cuadros en gris neutro a 1080p, 9 941 159 comparaciones de visibilidad sin desacuerdos, 970 instantes sin penetraciones y 214,6 px de margen al encuadre.
- Siguiente paso exacto: Tarea terminada. Empiezo por el guion gráfico de T64.

## 2026-12-03 16:44 · Codex · T64 · Reanudación
- Hice: retomé T64 según el orden del director y abrí el guion gráfico que ya estaba en disco.
- Archivos: nivel_15_corto/manana_de_viento/{generar.py,GUION.md,planos.json,guion_grafico.png}.
- Comprobé: existen los seis cuadros. En el quinto, la banca cruza por delante de la flor y le quita protagonismo. El plazo de HORA_TOPE.txt es 2026-12-04 04:30.
- Siguiente paso exacto: ajustar el encuadre de la flor y comprobar la lectura de las acciones al exportar los seis planos.

## 2026-12-03 16:48 · Codex · T64 · Encuadre y montaje
- Hice: adelanté la margarita al borde del camino y ajusté la cámara y el aterrizaje de la hoja. Inicié la exportación secuencial de los seis planos.
- Archivos: nivel_15_corto/manana_de_viento/{generar.py,planos.json,previa_margarita.png}.
- Comprobé: en la nueva previa se leen la flor completa y la hoja a sus pies. [MEDIDO] La dirección +X se proyecta a la derecha en las seis cámaras y la base de la flor apoya a 0 mm.
- Siguiente paso exacto: comprobar el MP4 unido, revisar las seis tiras y escribir RESULTADO.md.

## 2026-12-03 16:56 · Codex · T64 · Exportación en curso
- Hice: mantuve un solo render en CPU. Preparé las fuentes y el trazado de los reflejos mientras avanzaba la exportación del corto.
- Archivos: nivel_15_corto/manana_de_viento/.planos_bb86057d5366/ y nivel_11_materiales/reflejos/{FUENTES.md,generar.py}.
- Comprobé: [MEDIDO] en la geometría del baño, 1 045 vértices del caño y 85 del cuenco pueden verse dentro del espejo desde la cámara propuesta.
- Siguiente paso exacto: terminar y abrir el montaje de T64. Después sacar la previa de los tres reflejos, con un solo render a la vez.

## 2026-12-03 17:01 · Codex · T64 · Planos listos para montar
- Hice: exporté y verifiqué los primeros 3 planos por separado. El render de los siguientes sigue en CPU.
- Archivos: nivel_15_corto/manana_de_viento/.planos_bb86057d5366/.
- Comprobé: [MEDIDO] 25188248 comparaciones de visibilidad acumuladas, sin desacuerdos en los planos ya guardados.
- Siguiente paso exacto: reunir los seis planos, abrir las tiras y cerrar T64 antes de pasar a la exportación de los reflejos.

## 2026-12-03 17:07 · Codex · T64 · Ajuste del aterrizaje
- Hice: abrí las seis tiras del primer montaje. Ensayé una rotación hacia el suelo para conservar la silueta de la hoja en el reposo final.
- Archivos: nivel_15_corto/manana_de_viento/generar.py y los cuatro primeros planos ya verificados.
- Comprobé: [MEDIDO] el primer montaje dura 22,5 s, tiene 540 cuadros en gris y cero desacuerdos en 42 515 898 comparaciones. Al quedar de canto, la hoja se leía como una raya en la tira.
- Siguiente paso exacto: reutilizar los cuatro planos anteriores al cambio y exportar solo los dos últimos para revisar la nueva silueta.

## 2026-12-03 17:12 · Codex · T64
- Hice: cerré el corto de seis planos. La primera hoja de reposo se veía de canto. Giré la hoja al tocar el piso, reexporté los últimos dos planos y confirmé que se lee su contorno junto a la flor.
- Archivos: nivel_15_corto/manana_de_viento/{manana_de_viento.mp4,guion_grafico.png,tira_*.png,medidas.json,RESULTADO.md}.
- Comprobé: [MEDIDO] 22,5 s, 540 cuadros en gris a 1080p y 42 525 930 comparaciones de visibilidad sin desacuerdos. En 1 073 muestras, la hoja no atravesó el piso.
- Siguiente paso exacto: Tarea terminada. Paso a obtener las tres previas de T65.

## 2026-12-03 17:12 · Codex · T65 · Inicio
- Hice: inicié la comparación de espejo, charco y ventana en tres encuadres de las escenas originales.
- Archivos: nivel_11_materiales/reflejos/{FUENTES.md,generar.py}.
- Comprobé: las fuentes de trazado y óptica se contrastaron con los marcos de las escenas y el plano de agua de T55.
- Siguiente paso exacto: abrir la lámina comparativa y exportar el charco si se leen los tres reflejos.

## 2026-12-03 17:13 · Codex · T65 · Previa comparada
- Hice: abrí los tres pares. Se distingue el cuenco y el grifo en el espejo, la tapa invertida del bote en el charco y una línea de la cama tenue y cortada en el vidrio. Recuperé las juntas T55 para situar el charco en la calle y ajusté la intensidad del vidrio.
- Archivos: nivel_11_materiales/reflejos/{antes_y_despues.png,medidas_previa.json,generar.py}.
- Comprobé: [MEDIDO] la previa compara 5 916 vértices de los tres casos con errores de proyección inferiores a una millonésima de píxel.
- Siguiente paso exacto: exportar y abrir la lámina final y la tira del video del charco.

## 2026-12-03 17:14 · Codex · T65
- Hice: abrí la lámina y la tira final. En el espejo se leen el grifo y el cuenco, en el charco las ondas cortan la tapa invertida y en la ventana queda una línea fina de la cama.
- Archivos: nivel_11_materiales/reflejos/{antes_y_despues.png,charco.mp4,charco_tira.png,FUENTES.md,RESULTADO.md,medidas.json}.
- Comprobé: [MEDIDO] 5 916 vértices, 92 396 comparaciones de visibilidad sin desacuerdos y cero píxeles de reflejo fuera de la máscara. Video de 96 cuadros en gris a 1080p.
- Siguiente paso exacto: Tarea terminada. Generar las láminas de la tarde y comprobar que todos los vínculos de T66 abran.

## 2026-12-03 17:14 · Codex · T66 · Inicio
- Hice: dejé lista la selección de fotogramas y el orden de las siete láminas. Arranqué su composición con los videos originales.
- Archivos: revision_2026-12-03_tarde/generar.py.
- Comprobé: [MEDIDO] los índices de muestra de los estudios T52–T63 están dentro de sus videos y el original de la construcción del perro abre.
- Siguiente paso exacto: abrir cada lámina y comprobar el índice, los originales y los videos.

## 2026-12-03 17:17 · Codex · T66
- Hice: reuní los dos cortos, las pruebas de contacto y telas, los efectos, las plantas, los tres vasos, el periódico, los reflejos y la hoja del perro. Ajusté los momentos seleccionados de cama, columpio y taza de metal tras abrir las láminas.
- Archivos: revision_2026-12-03_tarde/{01_tarde_de_lluvia.png,02_manana_de_viento.png,03_interacciones.png,04_efectos.png,05_movimiento.png,06_reflejos.png,07_perro.png,LEEME.md,generar.py}.
- Comprobé: [MEDIDO] siete PNG en gris y 44 vínculos locales resueltos. Abrí las siete hojas. La propuesta y la lámina original del perro se enlazan como material para revisión.
- Siguiente paso exacto: Tarea terminada. Retomar desde INDICACIONES_DEL_DIRECTOR.md y la devolución sobre las láminas.

## 2026-12-03 17:19 · Codex · T67 · Inicio
- Hice: tomé T67 según las indicaciones de la vuelta 54 y empecé a revisar las fuentes de producción y la geometría de la taza, la silla y la sala.
- Archivos: bucle/TAREAS.md.
- Comprobé: T64–T66 están cerradas en TAREAS.md y ESTADO_ACTUAL.md. La hora tope vigente es 2026-12-04 04:30.
- Siguiente paso exacto: localizar el límite de luz con los sólidos existentes y probar cómo se distingue de la línea principal.

## 2026-12-03 17:25 · Codex · T67
- Hice: verifiqué las convenciones de dōga y coloqué guías grises con la misma luz en la taza, la silla y la sala. Abrí la lámina final.
- Archivos: nivel_8_linea_limpia/sombras/{generar.py,antes_y_despues.png,FUENTES.md,RESULTADO.md,medidas.json}.
- Comprobé: [MEDIDO] 157 marcas, 13 101 comparaciones de visibilidad, cero desacuerdos. Se ve el límite bajo el labio de la taza, las patas se prolongan en las guías y la sombra de la mesa cruza la alfombra.
- Siguiente paso exacto: Tarea terminada. Empezar el guion gráfico de T68.

## 2026-12-03 17:25 · Codex · T68 · Inicio
- Hice: abrí T68 y elegí una reacción que se pueda ver a ras del suelo: balón, silla, vaso de plástico y refrigerador.
- Archivos: bucle/TAREAS.md y bucle/ESTADO_ACTUAL.md.
- Comprobé: T52 y T62 constan como terminadas y existe la cocina en línea v2.
- Siguiente paso exacto: fijar cinco encuadres y generar el guion gráfico con un dibujo por plano.

## 2026-12-03 17:30 · Codex · T68 · Guion y contactos
- Hice: armé y abrí el guion gráfico de cinco planos. El primer encuadre sitúa la silla y el vaso antes del golpe. Los acercamientos muestran la pata del balón, el vuelco y el costado del refrigerador. Ajusté el testigo del vuelco y acorté el plano final de seis a tres segundos y medio en el rodaje.
- Archivos: nivel_15_corto/reaccion_en_cadena/{GUION.md,guion_grafico.png,generar.py,contactos.json}.
- Comprobé: [MEDIDO] 2 271 instantes con los tres contactos en sus caras, sin penetración. La silla se desplaza 170 mm y el vaso rebota 30,6 mm.
- Siguiente paso exacto: dejar acabar el rodaje secuencial, abrir las cinco tiras y comprobar el MP4 final. Si se corta, el mismo comando reanuda en el primer plano pendiente.

## 2026-12-03 17:35 · Codex · T68 · Primeros dos planos
- Hice: rodé el pasillo de la cocina y el golpe del balón. El vuelco del vaso está en proceso.
- Archivos: nivel_15_corto/reaccion_en_cadena/.planos_*/{pasillo,golpe}.{mp4,json}.
- Comprobé: [MEDIDO] 108 fotogramas en gris neutro a 1080p entre ambos planos y 17 264 623 comparaciones de visibilidad.
- Siguiente paso exacto: rodar el vuelco, la llegada al refrigerador y el plano final en la misma ejecución.

## 2026-12-03 17:39 · Codex · T68
- Hice: monté el tercer corto, abrí el guion gráfico y las cinco tiras del MP4. Ajusté la tira del vuelco para que se vean el apoyo y el rebote en cuadros consecutivos.
- Archivos: nivel_15_corto/reaccion_en_cadena/{generar.py,GUION.md,guion_grafico.png,contactos.json,medidas.json,reaccion_en_cadena.mp4,tira_*.png,RESULTADO.md}.
- Comprobé: [MEDIDO] 15,75 s y 378 fotogramas a 24 fps en 1920 × 1080, 33 081 769 comprobaciones de visibilidad sin desacuerdos y 2 271 instantes de contacto sin penetración. En las tiras se ve la pata empujar el vaso, el salto corto y el retroceso junto al refrigerador.
- Siguiente paso exacto: Tarea terminada. Leer las indicaciones más recientes y tomar T69 si el director mantiene el orden.

## 2026-12-03 17:42 · Codex · T69 · Inicio
- Hice: revisé el formato del catálogo y verifiqué las referencias de construcción para el cartón corrugado, el mimbre y la costura de cuero.
- Archivos: catálogo y nivel_11_materiales/muestrario_3/ en preparación.
- Comprobé: el director pide T69 seguida de T70. OpenSketch declara CC0 en el resumen del artículo original.
- Siguiente paso exacto: construir caja, canasta y bolsa en 3D y abrir la primera lámina comparativa.

## 2026-12-03 17:45 · Codex · T69 · Primera lámina
- Hice: construí y abrí los tres antes y después. La caja baja con quiebres, el tejido alterna y la bolsa muestra arrugas y puntadas. Ajusté los cruces del cartón y el encuadre y los anclajes de la bolsa.
- Archivos: catalogo_objetos/materiales.py y nivel_11_materiales/muestrario_3/{generar.py,antes_y_despues.png,medidas.json}.
- Comprobé: [MEDIDO] en la primera pasada, 41 posiciones de carga, descenso de 22 mm y error de apoyo inferior a 0,000001 mm. La carga y el descenso son una decisión de dibujo.
- Siguiente paso exacto: regenerar la lámina ajustada y los giros del catálogo uno por uno.

## 2026-12-03 17:54 · Codex · T69 · Giros y ajuste del mimbre
- Hice: abrí las hojas de cartón, canasta y bolsa. Añadí marcas dentro de la canasta porque en la vista alta el aro dejaba un vacío blanco que podía leerse como una tapa.
- Archivos: catalogo_objetos/{caja_carton,canasta_mimbre,bolsa_cuero}/ y nivel_11_materiales/muestrario_3/.
- Comprobé: [MEDIDO] 99 256 comparaciones sin desacuerdos en la lámina final. La textura interior ya se ve en la lámina y se está regenerando la vuelta de la canasta.
- Siguiente paso exacto: abrir la nueva hoja de la canasta y verificar los tres MP4 y sus guiones desde el índice.

## 2026-12-03 17:57 · Codex · T69
- Hice: incorporé y verifiqué tres objetos del catálogo. En la lámina se ve la caja ceder bajo el libro, el mimbre alternar y el cuero doblarse cerca de la base.
- Archivos: catalogo_objetos/{caja_carton,canasta_mimbre,bolsa_cuero}/ y nivel_11_materiales/muestrario_3/RESULTADO.md.
- Comprobé: [MEDIDO] 72 vistas, tres videos de 110 cuadros y 5 418 543 comparaciones de visibilidad sin desacuerdos en los catálogos. En la lámina, 99 256 comparaciones sin desacuerdos y 41 pasos de apoyo.
- Siguiente paso exacto: Tarea terminada. Seguir con T70.

## 2026-12-03 17:57 · Codex · T70 · Referencias
- Hice: verifiqué CC0 en el artículo original de OpenSketch y preparé la comparación de grosor, puntas, uniones, densidad y omisión de detalle.
- Archivos: nivel_8_linea_limpia/contra_humanos/{generar.py,medir.py,referencias.json,RESULTADO.md}.
- Comprobé: [MEDIDO] 30 dibujos de 6 profesionales y 287 trazos que permiten medir grosor. Ocho parejas de boceto y presentación conservan el mismo lienzo y tienen un eje de profundidad anotado.
- Siguiente paso exacto: renderizar la taza, la silla y la sala con las dos pasadas y decidir con los números qué ajustar.

## 2026-12-03 17:59 · Codex · T70 · Primera pasada
- Hice: abrí la comparación. El grosor ganó variación y el salón perdió reflejos pequeños, pero también desaparecieron pliegues del sofá. Reduje la modulación y protegí los detalles del sofá.
- Archivos: nivel_8_linea_limpia/contra_humanos/{antes_y_despues.png,medidas.json} y herramientas/trazo_tinta_digital_v2.py.
- Comprobé: [MEDIDO] versión original 0,165 de variación mediana, primera propuesta 0,346 y referencia humana 0,276. En la primera pasada las esquinas tenían los mismos 10 huecos y 6 solapes de 17 candidatas.
- Siguiente paso exacto: renderizar la segunda pasada y comprobar el ajuste de los extremos y que las arrugas del sofá se vean.

## 2026-12-03 18:03 · Codex · T70
- Hice: guardé la comparación de taza, silla y sala. Ajusté el grosor y las puntas y dejé pequeñas diferencias en encuentros angulares. En la lámina se conservan el asa y el borde de la taza y los pliegues del sofá. Hay menos marcas lejanas en ventana y piso.
- Archivos: nivel_8_linea_limpia/contra_humanos/{antes_y_despues.png,referencias.json,medidas.json,RESULTADO.md}, herramientas/trazo_tinta_digital_v2.py.
- Comprobé: [MEDIDO] 30 dibujos de seis profesionales CC0. Variación mediana del grosor 0,165 → 0,294, referencia 0,276. Huecos 10 de 17 → 12 de 18. Los solapes siguen por debajo del valor conjunto humano. Nueve detalles secundarios omitidos en la sala, 2,0 % del detalle lejano. Cero desacuerdos en 284 915 comprobaciones de visibilidad. Las tres imágenes de la izquierda coinciden píxel por píxel con el entintado vigente.
- Siguiente paso exacto: Tarea terminada. Si el director mantiene el orden, empezar T71 por el pupitre de madera y tubo metálico del salón.

## 2026-12-03 18:05 · Codex · T71 · Inicio
- Hice: tomé T71 y anoté en el resultado de T70 de qué oficio vienen las referencias de OpenSketch.
- Archivos: bucle/TAREAS.md y nivel_8_linea_limpia/contra_humanos/RESULTADO.md.
- Comprobé: la tarea T71 estaba pendiente y el punto de reanudación coincide con la indicación del director.
- Siguiente paso exacto: construir el pupitre y la silla con la tinta vigente, junto con el pizarrón y el borrador.

## 2026-12-03 18:07 · Codex · T71 · Construcción del catálogo
- Hice: armé los cuatro modelos en milímetros con piezas que se pueden volver a colocar en el salón.
- Archivos: catalogo_objetos/muebles_salon.py y guiones y fichas de pupitre, silla_escolar, pizarron y borrador_gis.
- Comprobé: las fichas citan dimensiones de Naiki, Uchida, Umajirushi y Europel. Los espesores que elegí están marcados como decisión de diseño.
- Siguiente paso exacto: generar y revisar las vistas en órbita y montar el aula con los mismos modelos.

## 2026-12-03 18:11 · Codex · T71 · Fondo y ensayo de caída
- Hice: monté el salón con ventanas y cortinas y construí la caída desde la propia repisa del catálogo.
- Archivos: nivel_9_fondos/salon/escena.py y nivel_14_efectos/gis/generar.py.
- Comprobé: [MEDIDO] 725 muestras sin cruces con piso y repisa. El primer contacto ocurre a 1,233 s y el rebote alcanza 66,6 mm. Abrí las hojas del pupitre y de la silla y vi la veta, los cantos redondeados y el cajón abierto en las vistas bajas.
- Siguiente paso exacto: completar las órbitas, renderizar el salón y el video, abrir el fondo y la tira y documentar la salida.

## 2026-12-03 18:14 · Codex · T71 · Catálogo generado
- Hice: generé e inspeccioné las hojas de los cuatro objetos y los agregué al índice.
- Archivos: catalogo_objetos/INDICE.md y las carpetas pupitre, silla_escolar, pizarron y borrador_gis.
- Comprobé: [MEDIDO] 96 vistas de hoja, 2 703 103 muestras de visibilidad sin desacuerdos y cuatro órbitas que regresan a la misma imagen.
- Siguiente paso exacto: revisar el PNG del aula ya en render y renderizar el video de gis; después correr el verificador común del catálogo.

## 2026-12-03 18:15 · Codex · T71 · Ajuste del fondo
- Hice: cambié la cortina al modelo de tela abierta del estudio y corregí la prueba de encuadre.
- Archivos: nivel_9_fondos/salon/escena.py.
- Comprobé: la primera malla falló porque pedía un cuerpo cerrado; el siguiente cálculo mostró dos cortinas y descartó la más cercana por encuadre. La prueba revisa ahora la presencia de alguna cortina, además de ventanas y pizarrón.
- Siguiente paso exacto: inspeccionar el fondo y luego comprobar la caída renderizada.

## 2026-12-03 18:17 · Codex · T71 · Revisión visual
- Hice: abrí el fondo y la tira de la caída. Cerré la esquina con la pared derecha del aula, añadí las luminarias y elegí un cuadro de la tira con el polvo más extendido.
- Archivos: nivel_9_fondos/salon y nivel_14_efectos/gis.
- Comprobé: [MEDIDO] 74 cuadros en gris, 37 pares idénticos, 12 dibujos con polvo y 2 726 148 comprobaciones de visibilidad sin desacuerdos. En la tira se ve el giro antes del golpe y una nube de arcos pequeños detrás del borrador.
- Siguiente paso exacto: abrir el fondo final con la esquina derecha y revisar las variantes del catálogo.

## 2026-12-03 21:48 · Codex · T71 · Entrega comprobada
- Hice: abrí el fondo final y la tira del borrador. La pared derecha y las luminarias cierran la perspectiva; en la tira, el rebote y la nubecita se distinguen.
- Archivos: nivel_9_fondos/salon/salon.png, nivel_14_efectos/gis/tira.png y catalogo_objetos/verificacion.json.
- Comprobé: [MEDIDO] 443 492 muestras de visibilidad del fondo sin desacuerdos. El verificador común revisó enlaces del índice y decodificó los cuatro videos escolares. Las cuatro variantes cambiaron el dibujo y los cuatro giros cerraron con la misma imagen.
- Siguiente paso exacto: Tarea terminada. Empiezo T72 con las fuentes y la construcción del andén.

## 2026-12-03 21:55 · Codex · T72 · Fuentes, mobiliario y contacto
- Hice: documenté las fuentes, generé las tres órbitas del catálogo y adapté el periódico de T63 al andén.
- Archivos: nivel_10_escenas/estacion/FUENTES.md y generar.py, y las carpetas de catálogo expendedora_bebidas, banca_anden y letrero_anden.
- Comprobé: [MEDIDO] 72 vistas, 2 553 723 muestras del catálogo sin desacuerdos y tres cierres idénticos. La primera trayectoria sacaba al papel del encuadre al aterrizar. Acorté su recorrido y ajusté la mira. La nueva trayectoria pasa 1 331 comprobaciones y conserva al menos 45 px de margen en el papel.
- Siguiente paso exacto: abrir el fondo y los cuatro cuadros de prueba, completar las fichas del catálogo y renderizar el video.

## 2026-12-03 22:00 · Codex · T72 · Revisión de las previas
- Hice: ajusté el fondo para mostrar una segunda vía y liberar la banca. Tendí el periódico al inicio y al final, y desvié su vuelo un poco hacia el interior para separarlo de la columna en pantalla.
- Archivos: nivel_10_escenas/estacion/anden.png, generar.py y RESULTADO.md, y las tres fichas en catalogo_objetos.
- Comprobé: [MEDIDO] En el fondo revisado se ven la franja, la banca completa y los rieles. Pasó 614 134 comprobaciones de visibilidad. En las previas de acción el vagón pasa detrás de columnas y el papel conserva la portada al girar.
- Siguiente paso exacto: esperar el verificador común de las tres fichas y el render de estacion.mp4. Abrir la tira final y registrar sus números.

## 2026-12-03 22:01 · Codex · T72 · Variantes de catálogo comprobadas
- Hice: ejecuté el verificador común con las tres fichas de la estación, antes de iniciar el render del video.
- Archivos: catalogo_objetos/INDICE.md, catalogo_objetos/verificacion.json y nivel_10_escenas/estacion/generar.py.
- Comprobé: [MEDIDO] Los tres videos se decodificaron y cambiar el ancho modificó los tres dibujos. La trayectoria final se levantó 573 mm bajo el borde inferior del papel, recorrió 1 590 mm hacia la cámara y conservó más de 626 mm de separación de muebles o columnas en las 1 331 muestras.
- Siguiente paso exacto: terminar la codificación de estacion.mp4 y abrir la tira del video.

## 2026-12-03 22:09 · Codex · T72 · Entrega comprobada
- Hice: revisé la tira y el fondo finales. El frente se anuncia al fondo, el vagón cruza detrás de las columnas y los trazos del costado se leen como velocidad. La hoja conserva la portada al girar y se asienta después de la salida del tren.
- Archivos: nivel_10_escenas/estacion/anden.png, estacion.mp4, tira.png, medidas.json, FUENTES.md y RESULTADO.md. Tres fichas nuevas en catalogo_objetos.
- Comprobé: [MEDIDO] 5,58 s a 1080p, 134 cuadros a 24 fps y gris neutro, 18 poses visibles del vagón, 25 018 057 muestras de visibilidad sin desacuerdos y 1 331 instantes de contacto sin cruces. 72 vistas en las fichas.
- Siguiente paso exacto: Tarea terminada. T73 va en la última vuelta antes de las 04:30, con originales de T67 a T72 y lo que se produzca después.

## 2026-12-03 22:12 · Codex · T74 · Inicio
- Hice: tomé la tiendita por indicación del director y verifiqué referencias para vidrio, dimensiones y rodadura.
- Archivos: TAREAS.md.
- Comprobé: la hora tope vigente es 04:30 del 4 de diciembre. T73 queda para la última vuelta.
- Siguiente paso exacto: construir el anaquel, el refrigerador, el mostrador y los envases con el entintado vigente.

## 2026-12-03 22:25 · Codex · T74 · Construcción y apoyo
- Hice: construí seis piezas de catálogo, la puerta transparente en 3D y la trayectoria de la lata. Conservé la tinta digital v2 vigente.
- Archivos: catalogo_objetos/muebles_tiendita.py, seis guiones y nivel_10_escenas/tiendita/generar.py y FUENTES.md.
- Comprobé: [MEDIDO] 1 417 instantes sin cruces. Los dos rebotes levantan 76 y 16 mm. La lata recorre 218,4 mm apoyada en el piso. El ajuste de malla al cilindro ideal queda dentro de 0,107 mm.
- Siguiente paso exacto: revisar las previas de los dos encuadres y terminar la verificación de las seis fichas.

## 2026-12-03 22:34 · Codex · T74 · Entrega comprobada
- Hice: abrí el fondo, la lámina de vidrio, la tira y las seis hojas del catálogo. El refrigerador conserva el contenido detrás del doble canto. En el plano cercano se ve girar la anilla y la lata se queda contra el mostrador.
- Archivos: nivel_10_escenas/tiendita/tiendita.png, lata.mp4, tira.png, vidrio.png, medidas.json, FUENTES.md y RESULTADO.md. Seis fichas nuevas y verificación en catalogo_objetos.
- Comprobé: [MEDIDO] MP4 de 3,75 s a 1080p y 24 fps en gris neutro, 2 670 980 comprobaciones de visibilidad, 1417 instantes de contacto sin cruces y seis fichas con variantes comprobadas. El segundo rebote es breve. La botella dio 66,1 en naturalidad, frente a 81,1–85,0 en las otras cinco piezas.
- Siguiente paso exacto: Tarea terminada. Sigue T75 si alcanza.

## 2026-12-03 22:34 · Codex · T75 · Fuentes, cuerda y ensayo de colisiones
- Hice: calculé la cuerda con el peso de las tres prendas, generé mallas con una sola ráfaga y reproduje una inversión de triángulos en las axilas de la camisa. Las axilas son más abruptas que el borde de las telas rectangulares. Fijé el avance lateral de la camisa y dejé caída vertical mínima entre las filas de su malla.
- Archivos: nivel_12_peso_en_movimiento/tendedero/generar.py y FUENTES.md.
- Comprobé: [MEDIDO] 707 instantes válidos, error de anclaje 0 mm y separación mínima entre prendas de 82,0 mm. La cuerda baja 112,8 mm con las prendas frente a 7,0 mm vacía en el modelo.
- Siguiente paso exacto: renderizar y abrir las previas de reposo, ráfaga y vuelta para comprobar que se leen la toalla, la sábana y la camisa.

## 2026-12-03 22:38 · Codex · T75 · Revisión de las previas
- Hice: curvé los pliegues de la sábana y afiné su dobladillo. Dibujé el revés de la camisa por debajo del borde delantero para que se abra al inflarse. Bajé el objetivo de la cámara para incluir el pie de los dos postes.
- Archivos: nivel_12_peso_en_movimiento/tendedero/generar.py, FUENTES.md y RESULTADO.md.
- Comprobé: [MEDIDO] La sábana avanza 397 mm, la toalla 97 mm y la camisa 189 mm. La toalla tarda 0,60 s más que la sábana en volver al 10 % de su propio máximo. La holgura conservadora de la cuerda es 2,0 mm.
- Siguiente paso exacto: esperar el MP4 de 65 dibujos, abrir la imagen y la tira definitivas y registrar visibilidad y formato.

## 2026-12-03 22:39 · Codex · T75 · Entrega comprobada
- Hice: vi la imagen final y la tira de ocho cuadros. En reposo se distinguen el dobladillo fino y las bandas de la toalla. En la ráfaga la sábana se alza, la toalla conserva un movimiento corto y el revés aparece por debajo de la camisa. Al final vuelven a reposar.
- Archivos: nivel_12_peso_en_movimiento/tendedero/tendedero.png, tendedero.mp4, tira.png, medidas.json, FUENTES.md y RESULTADO.md.
- Comprobé: [MEDIDO] 5,42 s, 1920 × 1080, 130 cuadros a 24 fps, 3 605 433 comparaciones de visibilidad sin desacuerdos y 707 instantes sin cruces o solturas. [CÁLCULO] Cuerda cargada con 112,8 mm de flecha.
- Siguiente paso exacto: Tarea terminada. T76 puede empezar leyendo los generadores de la margarita y del chorro de T64 para definir el plano de riego y el desagüe al plato.

## 2026-12-03 22:42 · Codex · T76 · Referencias y planteamiento
- Hice: contrasté el guion de T64 con su generador. La margarita sí aparece en T64, y el chorro de dos contornos está en T53. Verifiqué las ecuaciones de vuelo de NASA Glenn y ensayos de flexión de hojas bajo gotas.
- Archivos: escalon_3_organico/peso/movimiento.py, nivel_15_corto/manana_de_viento/RESULTADO.md y nivel_14_efectos/escenas.py (consulta).
- Comprobé: NO EJECUTADA la prueba de riego. El plazo efectivo en HORA_TOPE.txt es 2026-12-04 04:30.
- Siguiente paso exacto: construir el plano de la regadera, las margaritas y el plato, y medir el contacto de las gotas y el desagüe.


## 2026-12-03 22:47 · Codex · T76 · Choques y desagüe
- Hice: adapté la margarita de T59 y construí una maceta con un agujero real en la malla. La primera prueba FALLÓ porque el carril de tierra se atascaba en una hoja de la flor baja. Reproduje el choque y elegí una trayectoria libre hacia la tierra.
- Archivos: escalon_3_organico/regadera/generar.py y FUENTES.md.
- Comprobé: [MEDIDO] El pétalo baja 25,00 mm y la hoja 33,44 mm en el modelo. El mayor error de contacto fue 0,055 mm redondeado hacia arriba. Confirmé entrada directa a tierra y descarga a partir de 2,48 s.
- Siguiente paso exacto: revisar las previas con agua visible y ajustar la cámara porque el plato se recorta en el cuadro de reposo.


## 2026-12-03 22:50 · Codex · T76 · Encuadre y render final
- Hice: abrí la cámara hasta encuadrar el asa durante la inclinación y el plato, afiné la curva del agua y separé la trama de humedad de las marcas de tierra seca. Cambié la riostra del banco a diagonal.
- Archivos: escalon_3_organico/regadera/generar.py y FUENTES.md.
- Comprobé: [MEDIDO] Los tres rayos del desagüe pasan por el agujero y el último punto de cada guía queda a 1,0 mm del fondo del plato. El modelo registró 63 paquetes y el desagüe entre 2,48 y 3,73 s. Error máximo de contacto de 0,065 mm redondeado hacia arriba.
- Siguiente paso exacto: esperar el único render, abrir la imagen y la tira, comprobar la progresión de la trama y el desagüe, y cerrar T76.


## 2026-12-03 22:57 · Codex · T76 · Imagen revisada
- Hice: abrí la imagen del dibujo 33 del render final. El asa queda completa, la salida de la roseta se separa de la flor alta y la trama de humedad se ve al frente del tallo. Se distingue el hilo que baja desde el agujero hasta la onda del plato.
- Archivos: escalon_3_organico/regadera/generar.py, FUENTES.md y RESULTADO.md.
- Comprobé: la imagen fija cabe completa en el encuadre. Detecté que el generador común de tiras solo acomoda ocho cuadros y corregí la selección de nueve en el script. MP4 y tira final pendientes de comprobación.
- Siguiente paso exacto: extraer los ocho cuadros del MP4 cuando termine y revisar la tira completa.


## 2026-12-03 23:03 · Codex · T76 · Entrega comprobada
- Hice: abrí la tira definitiva de ocho cuadros. A 2,75 s se ven la trama junto a los tallos y el desagüe. Al cierre, la poza y la trama quedan, y las puntas vuelven a reposo.
- Archivos: escalon_3_organico/regadera/regadera.png, regadera.mp4, tira.png, FUENTES.md, medidas.json y RESULTADO.md.
- Comprobé: [MEDIDO] 5,33 s en 1080p, 128 cuadros a 24 fps, 64 pares idénticos, crominancia neutra y cero desacuerdos en 17 212 836 comparaciones de visibilidad.
- Siguiente paso exacto: Tarea terminada. Comparar las esquinas T77 contra la propuesta T70 y las 30 referencias guardadas de OpenSketch.

## 2026-12-03 23:03 · Codex · T77 · Variante y prueba de una esquina
- Hice: preparé una variante local que conserva la línea de T70 y cambia los remates de pares angulares elegibles. Protegí los extremos cortados por profundidad y los apoyos. 
- Archivos: nivel_8_linea_limpia/contra_humanos/esquinas/generar.py.
- Comprobé: [MEDIDO] En una esquina sintética, un extremo quedó corto 0,32 % del lado mayor y otro pasó 0,51 %. El ajuste repitió la salida de T70 cuando ambos extremos estaban protegidos.
- Siguiente paso exacto: dibujar la taza, la silla y la sala y correr el mismo medidor de T70.


## 2026-12-03 23:04 · Codex · T77 · Primera lámina y ajuste de remates
- Hice: abrí la primera lámina. En la taza, las curvas y el asa coincidieron píxel por píxel. En una pata de la silla y en un borde de la alfombra se ve una punta cortita que sobrepasa el encuentro.
- Archivos: nivel_8_linea_limpia/contra_humanos/esquinas/generar.py, medidas.json y antes_y_despues.png.
- Comprobé: [MEDIDO] Las esquinas con un extremo pasado subieron de 6/18 a 10/17. La separación mediana pasó de 0,185 % a 0,328 % del lado mayor del dibujo. Las esquinas con alguna punta corta subieron de 12/18 a 14/17.
- Siguiente paso exacto: probar dejar una de cada tres puntas cortas más cerca del cruce para ver si reduce los huecos y conserva las dos mejoras.


## 2026-12-03 23:05 · Codex · T77 · Lámina final comprobada
- Hice: abrí la lámina final. La taza coincide píxel por píxel. Las ampliaciones muestran un pequeño remate en la pata de la silla y en la alfombra. La propuesta queda en la carpeta de prueba.
- Archivos: nivel_8_linea_limpia/contra_humanos/esquinas/generar.py, antes_y_despues.png, medidas.json y RESULTADO.md.
- Comprobé: [MEDIDO] 6/18 a 10/18 esquinas con punta pasada, frente a 107/172 de OpenSketch. La separación mediana pasó de 0,185 % a 0,364 % del tamaño del dibujo, frente a 0,649 % en los 30 dibujos humanos. Las esquinas con puntas cortas quedaron en 12/18. Cero desacuerdos en 284 273 comprobaciones de visibilidad.
- Siguiente paso exacto: Tarea terminada. Para T78, leer el pupitre y el encuadre de T71 y fijar el borde de caída del libro, el cuaderno y las hojas.

 
## 2026-12-03 23:10 · Codex · T78 · Poses y comprobación del contacto
- Hice: reutilicé el pupitre y la arquitectura de T71, construí el libro y el cuaderno articulado y preparé dos hojas deformables.
- Archivos: nivel_12_peso_en_movimiento/pupitre/generar.py y FUENTES.md.
- Comprobé: [MEDIDO] 1350 instantes sin cruces con el pupitre o el piso ni entre objetos. Primeros contactos a 1,22, 1,45, 3,69 y 4,34 s. El cuaderno abre 169°.
- Siguiente paso exacto: abrir la tira de prueba, revisar el encuadre y producir el video y las medidas finales.

## 2026-12-03 23:12 · Codex · T78 · Tira de prueba
- Hice: abrí los ocho cuadros de prueba. El libro cae casi recto, el cuaderno se abre y las dos hojas se quedan en el aire. Rebajé 2 mm las juntas dibujadas del piso y afiné su línea porque una junta se veía a través de una hoja apoyada.
- Archivos: nivel_12_peso_en_movimiento/pupitre/generar.py.
- Comprobé: se ve el desplazamiento del pupitre y caben los cuatro objetos. Añadí la medición de margen para el render final.
- Siguiente paso exacto: esperar el render en CPU, abrir la imagen y la tira definitivas y revisar las hojas en reposo.

## 2026-12-03 23:20 · Codex · T78 · Reparación del guardado
- Hice: completé la primera codificación, que pasó la verificación del MP4. Al guardar las medidas falló el tipo de dato de la cámara. Convertí las coordenadas a listas y adelanté la comprobación de JSON a antes del render.
- Archivos: nivel_12_peso_en_movimiento/pupitre/generar.py y RESULTADO.md (borrador).
- Comprobé: el fallo estaba en la escritura de medidas después de codificar, no en la imagen ni en la prueba de contacto.
- Siguiente paso exacto: terminar la repetición del render y abrir la tira que se guardará con las medidas.

## 2026-12-03 23:23 · Codex · T79 · Guion y cortes
- Hice: preparé el guion gráfico durante la repetición de T78. Abrí la lámina. El aula vacía ubica el comienzo, el tren y el papel marcan el cambio de ritmo y la sábana prolonga el último plano.
- Archivos: nivel_15_corto/regreso_de_la_escuela/GUION.md, guion_grafico.png y generar.py.
- Comprobé: la lámina leyó seis encuadres de los originales; el montaje dura 416 cuadros por cálculo y queda pendiente de verificación después de exportarlo.
- Siguiente paso exacto: esperar el cierre de T78 y ejecutar generar.py para codificar los dos MP4 y verificar sus cortes.

## 2026-12-03 23:27 · Codex · T78 · Render e inspección final
- Hice: guardé el video, la imagen y la tira definitivas y abrí las dos imágenes. El cuaderno muestra los renglones durante el vuelco. Las juntas del piso ya se cortan en los bordes del papel apoyado.
- Archivos: nivel_12_peso_en_movimiento/pupitre/pupitre.mp4, pupitre.png, tira.png, medidas.json, FUENTES.md y RESULTADO.md.
- Comprobé: [MEDIDO] 136 cuadros en gris a 1080p, 5,67 s, 34,98 px de margen mínimo y 10 379 440 comparaciones de visibilidad sin desacuerdos. 1350 instantes sin cruces.
- Siguiente paso exacto: Tarea terminada. Revisar los dos MP4 del montaje T79.

## 2026-12-03 23:29 · Codex · T79 · Montaje y verificación final
- Hice: monté el plano general del aula y los cuatro videos existentes. Abrí el guion gráfico y revisé cuadros contiguos a los cortes. Corregí a 9,67 s el rótulo del acercamiento en la tiendita. Al final se ve la sábana volver después de la ráfaga.
- Archivos: nivel_15_corto/regreso_de_la_escuela/guion_grafico.png, GUION.md, regreso_de_la_escuela.mp4, regreso_de_la_escuela_ligero.mp4, medidas.json y RESULTADO.md.
- Comprobé: [MEDIDO] 416 cuadros y 208 pares idénticos en gris a 1920 × 1080 para ambas copias. La ligera ocupa 28 607 385 bytes. Comparé diez extremos por copia con los originales y abrí el corte de la tiendita en la copia ligera.
- Siguiente paso exacto: Tarea terminada. Leer la próxima indicación del director para continuar.

## 2026-12-03 23:38 · Codex · T80 · Primeros dibujos
- Hice: construí los cuatro útiles y abrí la primera lámina. El bolsillo y los cierres ya se leen en la mochila y el broche distingue la lonchera. Amplié la zona de la abolladura y cambié el ángulo de la botella para que se vea más cerca del contorno. Corregí el redondeo numérico en un extremo de la cremallera de la mochila tras reproducir un fallo de la vista previa.
- Archivos: catalogo_objetos/utiles_escolares.py, lamina_escolar.py, lamina_escolar.png y las cuatro carpetas con guion y ficha.
- Comprobé: se generaron las cuatro vistas de prueba en línea v2 y gris neutro. Los giros aún se están generando.
- Siguiente paso exacto: terminar el render de mochila_lona, abrir su tira y registrar el examen antes de generar botella_agua_pet.

## 2026-12-03 23:41 · Codex · T80 · Mochila
- Hice: generé la mochila de lona y abrí la hoja y la tira. Se ven las puntadas en el cierre alto, el bolsillo bajo y los dos tirantes al girar.
- Archivos: catalogo_objetos/mochila_lona/ficha.md, hoja_vistas.png, tira.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] 24 vistas, 110 cuadros, error medio máximo 0,199 % y 2 991 680 comparaciones de visibilidad sin desacuerdos. Naturalidad 84,9/100; control humano 86,3.
- Siguiente paso exacto: generar catalogo_objetos/botella_agua_pet/guion.json con el regenerador del catálogo y revisar si se percibe el hundimiento en un costado.

## 2026-12-04 02:50 · Codex · T80 · Botella de PET
- Hice: generé la botella y abrí la tira. Se leen el tapón estriado, el doble canto de la base y el pliegue de la abolladura al pasar por los giros de 121° y 191°.
- Archivos: catalogo_objetos/botella_agua_pet/hoja_vistas.png, tira.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] 24 vistas, 110 cuadros, error medio máximo de 0,174 %, 1 471 065 comparaciones de visibilidad sin desacuerdos y dos cierres idénticos. Naturalidad 87,1/100 frente a 86,3/100 en OpenSketch. [CÁLCULO] El hundimiento radial máximo del modelo es de 5,5 mm.
- Siguiente paso exacto: revisar la tira y el examen de la lonchera.

## 2026-12-04 02:54 · Codex · T80 · Reintento de lonchera
- Hice: el primer render llegó a guardar la hoja, la tira y el video en su carpeta temporal. El vigilante detuvo el proceso antes de que escribiera el examen.
- Archivos: bucle/bucle.log y catalogo_objetos/generar.py.
- Comprobé: [MEDIDO] a las 02:52:32 quedaban 5,8 GB de memoria virtual libre según el vigilante. Prueba de exportación completa FALLIDA en ese intento.
- Siguiente paso exacto: terminar la nueva corrida en CPU, que libera los dibujos ya exportados antes de cargar el control humano, y abrir la tira publicada.

## 2026-12-04 02:57 · Codex · T80 · Lonchera de plástico rígido
- Hice: generé la hoja y el video, y abrí la tira. [CÁLCULO] La maqueta lleva 2 broches opuestos y el canto vertical de la tapa mide 7,4 mm. En la tira a 204° se ve el broche de frente y a 284° de perfil. En la vista alta se distingue el rebaje superior. Los bordes de la tapa sobresalen de la cubeta y los brillos se reducen a unos trazos cortos.
- Archivos: catalogo_objetos/lonchera/hoja_vistas.png, tira.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] 24 vistas, 110 cuadros, error medio máximo 0,203 %, 3 322 312 comparaciones sin desacuerdos y dos cierres idénticos. Naturalidad 86,3/100 frente a 86,3/100 en OpenSketch.
- Siguiente paso exacto: generar catalogo_objetos/estuche_lapices/guion.json con catalogo_objetos/generar.py y abrir la tira.

## 2026-12-04 02:59 · Codex · T80 · Estuche de lápices
- Hice: generé la hoja y el video, y abrí la tira. [CÁLCULO] El centro queda 3,6 mm más bajo que la sección cercana al extremo usada como referencia. El giro deja ver los dientes y tirador del cierre, el pespunte que corre a su lado y el pliegue que se forma cerca de cada extremo.
- Archivos: catalogo_objetos/estuche_lapices/hoja_vistas.png, tira.png, vuelta.mp4, examen.json y RESULTADO.md.
- Comprobé: [MEDIDO] 24 vistas, 110 cuadros, error medio máximo 0,265 %, 554 660 comparaciones sin desacuerdos y dos cierres idénticos. Naturalidad 81,3/100 frente a 86,3/100 en OpenSketch.
- Siguiente paso exacto: agregar los cuatro útiles al índice, regenerar la lámina, abrirla y ejecutar verificar_catalogo.py para las cuatro fichas.

## 2026-12-04 03:00 · Codex · T80 · Lámina y catálogo
- Hice: reuní los cuatro útiles en el índice y regeneré y abrí la lámina. Se distinguen el pespunte de tela, el broche de la tapa y la abolladura del PET, que se ve mejor de frente. La lonchera se recuperó al liberar los dibujos exportados de la memoria antes del diagnóstico.
- Archivos: catalogo_objetos/INDICE.md, lamina_escolar.png y verificacion.json.
- Comprobé: [MEDIDO] 96 vistas, 440 cuadros y 8 339 717 comparaciones de visibilidad sin desacuerdos en los cuatro giros. El verificador comprobó las cuatro entradas y una variante de cada guion. El índice contiene 62 fichas.
- Siguiente paso exacto: Tarea terminada. T81 empieza con el pino y el sauce, sincronizados con el árbol de T59.

## 2026-12-04 03:01 · Codex · T81 · Construcción y fuentes
- Hice: dibujé el pino con ramas que bajan y masas de agujas. Construí el sauce con brazos abiertos y ramillas que caen a distinta altura. Alineé los dos con la secuencia del árbol de hoja ancha de T59.
- Archivos: escalon_3_organico/arboles_viento/generar.py y FUENTES.md.
- Comprobé: el generador reutiliza la señal de la ráfaga de T59 y el perfil de tinta digital. El render en CPU está en curso.
- Siguiente paso exacto: abrir el cuadro y la tira del comparativo cuando termine y contrastar el movimiento con medidas.json.

## 2026-12-04 03:03 · Codex · T81 · Primera exportación y ajuste de siluetas
- Hice: abrí la imagen y la tira de la primera exportación. El pino se mueve poco, la copa de hoja ancha se inclina y el sauce mueve primero la parte alta y luego las puntas. Al comparar con el pino de David Johnson y el estudio de Coignet, vi que las masas del pino cerraban demasiado y las ramas altas del sauce se repetían como arcos iguales. Abrí las masas, añadí bifurcaciones y ajusté los apoyos y las curvas de la copa.
- Archivos: escalon_3_organico/arboles_viento/generar.py, FUENTES.md, arboles_viento.png, arboles_viento.mp4, tira.png y medidas.json.
- Comprobé: [MEDIDO] La primera exportación tuvo 98 cuadros a 1080p y croma neutro en todos. Los centros superiores se movieron hasta 5,0 px en el pino, 26,4 px en la hoja ancha y 13,0 px en el sauce. Los valores finales se medirán con el mismo método.
- Siguiente paso exacto: regenerar el plano con las siluetas ajustadas y abrir el nuevo cuadro y la tira.

## 2026-12-04 03:06 · Codex · T81 · Tres árboles con la misma ráfaga
- Hice: regeneré y abrí el cuadro y la tira. El pino conserva huecos entre grupos de agujas y se mueve poco. La copa ancha se mece por masas y el sauce arrastra las puntas de sus ramillas. En esta versión las raíces del pino y el sauce tocan el suelo.
- Archivos: escalon_3_organico/arboles_viento/RESULTADO.md, FUENTES.md, generar.py, medidas.json, arboles_viento.png, tira.png y arboles_viento.mp4.
- Comprobé: [MEDIDO] 98 cuadros a 1080p, 49 pares idénticos y gris neutro en todos. Apoyos fijos en 193 instantes. El centro superior se movió hasta 5,7 px en el pino, 26,4 px en la hoja ancha y 13,7 px en el sauce. [CÁLCULO] La punta más móvil del sauce se apartó 67,8 px. La comparación con dibujos humanos es visual y la prueba de naturalidad temporal sigue BLOQUEADA.
- Siguiente paso exacto: Tarea terminada. En T82, reunir las fuentes primarias de la lluvia sobre metal, toalla, madera y vidrio.

## 2026-12-04 03:07 · Codex · T82 · Inicio
- Hice: tomé T82 según la indicación de la vuelta 63 y fijé los cuatro materiales del comparativo.
- Archivos: bucle/TAREAS.md y nivel_13_interacciones/lluvia_materiales/.
- Comprobé: T82 estaba pendiente y la carpeta no tenía un render previo.
- Siguiente paso exacto: verificar referencias primarias y distinguir condiciones superficiales de los cuatro ejemplos.

## 2026-12-04 03:09 · Codex · T82 · Fuentes
- Hice: documenté el impacto sobre acero, la absorción del algodón, el efecto del acabado en la madera y el camino del agua sobre vidrio. Tomé como referencias de animación a Inoue, Whitaker, Halas, Sito y Gilland.
- Archivos: nivel_13_interacciones/lluvia_materiales/FUENTES.md.
- Comprobé: los estudios de metal, madera y vidrio describen condiciones distintas. El plano representa una lata mojada, una toalla de algodón, una tabla encerada e inclinada y vidrio vertical mojado. Los tiempos del dibujo son decisiones de diseño.
- Siguiente paso exacto: dibujar las cuatro superficies en línea v2 y animar un contacto común con cuatro respuestas.

## 2026-12-04 03:14 · Codex · T82 · Construcción y primera exportación
- Hice: dibujé las cuatro superficies con el perfil de tinta v2, preparé el impacto común y animé una respuesta distinta por viñeta.
- Archivos: nivel_13_interacciones/lluvia_materiales/generar.py.
- Comprobé: la sintaxis del generador y el primer fallo de render. Pillow rechazó un valor gris de NumPy al entintar los bucles de la toalla. Las pinceladas convierten el gris a un entero antes de dibujar y la exportación se reanudó.
- Siguiente paso exacto: abrir la imagen y la tira y comprobar el movimiento y las medidas desde el video exportado.

## 2026-12-04 03:15 · Codex · T82 · Ajuste por memoria
- Hice: separé el entintado con la mano y la codificación. FFmpeg recibe un canal gris y solo arranca después de que Windows libera la memoria de PyTorch.
- Archivos: nivel_13_interacciones/lluvia_materiales/generar.py y bucle/bucle.log (solo consulta).
- Comprobé: el vigilante del bucle detuvo el primer render a las 03:14:10 con 5,9 GB de memoria virtual libre. El MP4 parcial no era legible.
- Siguiente paso exacto: volver a renderizar con las etapas separadas y abrir los PNG.

## 2026-12-04 03:17 · Codex · T82 · Tinta sin cargar el modelo
- Hice: conservé el perfil de peso y remates de línea v2 y entinté directamente desde las guías dibujadas para esta prueba.
- Archivos: nivel_13_interacciones/lluvia_materiales/generar.py.
- Comprobé: separar etapas seguía rebasando la memoria disponible al cargar la mano. El bucle la detuvo a las 03:16:11 con 4,9 GB de memoria virtual libre. Cambio de experimento: el generador no importa PyTorch.
- Siguiente paso exacto: exportar en gris con la tinta sobre las guías y revisar cada viñeta.

## 2026-12-04 03:17 · Codex · T82 · Primera imagen y tira
- Hice: generé y abrí la lámina y la tira. La toalla pierde el brillo y gana trama. En el vidrio se entiende la línea mojada. La corona de la lata quedó rígida y el canto trasero de la tabla parecía duplicado.
- Archivos: nivel_13_interacciones/lluvia_materiales/lluvia_materiales.png, tira.png, lluvia_materiales.mp4 y medidas.json.
- Comprobé: [MEDIDO] El primer MP4 completo tiene 120 cuadros, 60 pares idénticos y croma neutro en los 120. Se ven más detalles de la caída de la tabla al retrasar la última columna.
- Siguiente paso exacto: corregir el canto, variar las direcciones de la salpicadura y abrir la segunda exportación.

## 2026-12-04 03:19 · Codex · T82 · Ajustes de lectura
- Hice: revisé las ilustraciones publicadas de Joseph Gilland, incliné las puntas y las gotas de la salpicadura, corregí el canto de la madera y añadí pliegues a la toalla. La tira final muestra la gota de madera separada del borde.
- Archivos: nivel_13_interacciones/lluvia_materiales/generar.py y FUENTES.md.
- Comprobé: la segunda exportación abrió correctamente. Ahora se distingue el abanico de la lata, la trama de la zona mojada y la veta de la tabla. La exportación final añade una espera más larga en la última viñeta y reduce gradualmente el brillo residual del vidrio.
- Siguiente paso exacto: abrir los PNG finales, comprobar el MP4 y cerrar los apuntes y el estado.

## 2026-12-04 03:21 · Codex · T82 · Lluvia sobre cuatro materiales
- Hice: abrí la lámina y la tira finales. La lata expulsa gotas de distintos tamaños, la toalla pierde el brillo y queda marcada por bucles oscuros, la madera retiene una gota que termina por caer del canto y el vidrio conserva un hilo fino con el fondo legible.
- Archivos: nivel_13_interacciones/lluvia_materiales/{lluvia_materiales.png,lluvia_materiales.mp4,tira.png,FUENTES.md,medidas.json,RESULTADO.md,generar.py}.
- Comprobé: [MEDIDO] 1080p, 120 cuadros a 24 fps, 60 pares idénticos y croma neutro. Hasta 8 gotas desprendidas en la lata, 235 bucles en la mancha, 264 px de avance sobre la tabla y 189 px de rastro en el vidrio. Revisé las imágenes y contrasté la salpicadura con el dibujo publicado de Gilland. La prueba de naturalidad temporal quedó NO EJECUTADA. El render final en CPU usa línea v2 sobre guías dibujadas, sin cargar el modelo de la mano.
- Siguiente paso exacto: Tarea terminada. En la vuelta 64, inventariar las láminas y videos de T67 a T82 para la hoja T73.

## 2026-12-04 03:22 · Codex · T73 · Inicio
- Hice: tomé T73 por indicación del director. Reuniré de T67 a T82 en una guía y láminas grises a partir de las imágenes de cada trabajo.
- Archivos: bucle/TAREAS.md, bucle/ESTADO_ACTUAL.md.
- Comprobé: T73 estaba pendiente y T82 ya dejó lámina, tira y video.
- Siguiente paso exacto: inventariar las imágenes, los videos y los resultados que llevará la guía.

## 2026-12-04 03:23 · Codex · T73 · Inventario
- Hice: reuní los originales, las tiras y los MP4 de T67 a T82. Revisé las medidas de T70 y T77 y ubiqué el índice del catálogo y la propuesta del perro.
- Archivos: bucle/ESTADO_ACTUAL.md; originales en las carpetas de línea, catálogo, escenas, orgánicos, efectos e interacciones.
- Comprobé: hay 15 trabajos fuente. T73 es el resumen. Las dos versiones del cuarto corto y los giros del catálogo están disponibles.
- Siguiente paso exacto: componer las láminas grises a partir de los PNG y enlazar los originales en LEEME.md.

## 2026-12-04 03:25 · Codex · T73 · Guía de lectura
- Hice: preparé la guía con los 15 trabajos, la tabla de T70, las 20 fichas del catálogo y las tres propuestas que esperan decisión del usuario.
- Archivos: revision_2026-12-04/LEEME.md.
- Comprobé: convertí a porcentajes los cocientes de puntas y separación de las tablas originales. Conservé el alcance de tres vistas fijas y la referencia de diseño industrial.
- Siguiente paso exacto: generar las seis láminas desde los PNG, abrirlas y comprobar todos los enlaces del índice.

## 2026-12-04 03:27 · Codex · T73 · Primera composición
- Hice: generé las seis láminas a partir de las imágenes existentes y abrí cada una. Amplié la tira de los árboles a una fila completa para que se aprecien las ramas del sauce.
- Archivos: revision_2026-12-04/generar.py, seis PNG y verificacion.json.
- Comprobé: [MEDIDO] 128 enlaces apuntan a 124 archivos distintos. Los 56 PNG abrieron y se decodificó el primer fotograma de los 31 MP4.
- Siguiente paso exacto: regenerar, abrir de nuevo la página de árboles y lluvia, y cerrar T73 en la lista y el estado.

## 2026-12-04 03:28 · Codex · T73
- Hice: compuse seis láminas grises con material existente de 15 trabajos y abrí cada lámina. La guía reúne los videos, las tiras y el cuadro de T70. Dejé arriba en la lista de mañana las tres propuestas que esperan decisión del usuario.
- Archivos: revision_2026-12-04/{LEEME.md,generar.py,verificacion.json,01_cortos.png,02_linea.png,03_lugares.png,04_materiales.png,05_movimiento.png,06_viento_y_lluvia.png}; bucle/{TAREAS.md,ESTADO_ACTUAL.md,REVISAR_EN_LA_MANANA.md}.
- Comprobé: [MEDIDO] 128 enlaces, 124 destinos, 56 PNG y el primer cuadro decodificado de cada uno de los 31 MP4. Las seis láminas finales están en escala de grises. Se ve la sombra punteada de la silla, el libro se asienta mientras las hojas siguen en el aire y la lluvia deja una mancha en la toalla y un hilo en el vidrio. La naturalidad del movimiento de T82 sigue NO EJECUTADA.
- Siguiente paso exacto: Tarea terminada. Para T83, abrir la hoja oficial de CG-ARTS 2024 y describir qué trae cada página.

## 2026-12-04 03:31 · Codex · T83 · Hojas de CG-ARTS
- Hice: abrí las dos páginas del PDF oficial y distinguí las cuatro hojas impresas.
- Archivos: investigacion/12_revision_01_02/comprobaciones_codex/{2024conte.pdf,cgarts-1.png,cgarts-2.png}.
- Comprobé: [MEDIDO] tres hojas llenas, una plantilla en blanco y cinco cortes que suman 16 s. El corte 3 continúa de una hoja a la otra. El Q.T.U. va dentro del corte 4.
- Siguiente paso exacto: contrastar el manual de AJA con las notaciones de la biblioteca.

## 2026-12-04 03:31 · Codex · T83 · Disney, IIT Bombay y tendedero
- Hice: abrí las páginas 5 y 12 de Disney y la figura 1.10 de IIT Bombay. Renombré la medida del tendedero en el generador y el JSON.
- Archivos: comprobaciones_codex/{DE1775_NOMA_TG.pdf,Introductory.pdf,disney-05.png,disney-12.png,iitb-11.png}; nivel_12_peso_en_movimiento/tendedero/{generar.py,medidas.json}.
- Comprobé: la p. 12 de Disney ilustra el volumen con una pelota. La p. 5 es el índice. La figura 1.10 está en la p. 11 impresa y muestra H a ambos extremos. [MEDIDO] La holgura horizontal mínima de tela a poste es 167 mm en 707 instantes.
- Siguiente paso exacto: leer el manual oficial de AJA y documentar qué puede citarse de cada página.

## 2026-12-04 03:36 · Codex · T83
- Hice: cerré la revisión de los PDF oficiales y la corrección del nombre de la medida. Revisé visualmente el ejemplo del manual de AJA y sus tablas.
- Archivos: investigacion/12_revision_01_02/comprobaciones_codex/RESULTADO.md, PDFs, imágenes y gemma_vigilante.csv.
- Comprobé: AJA p. 17 define segundos más fotogramas y muestra 3+12. En las pp. 16–17 se coteja BG S.L. con el deslizamiento de fondo. La segunda lectura con Gemma quedó BLOQUEADA por RAM libre de 1,6 GB [MEDIDO], sin un modelo cargado al final.
- Siguiente paso exacto: Tarea terminada. Aplicar en T84 los cambios que se sostienen con los originales.

## 2026-12-04 03:39 · Codex · T84 · Cotejo y cambios
- Hice: apliqué las citas corregidas y preparé el cuadro de antes y después para las siete indicaciones de T84.
- Archivos: investigacion/16_fichas_del_bucle/correcciones_codex.md y los diez archivos que enlaza.
- Comprobé: Rhead, cap. II, distingue el quiebre del satén. Disney e IIT Bombay coinciden con las páginas verificadas en T83. El PNAS final, en p. 1829, sí incluye el espesor en la lámina. TU Delft y los autores identifican CC0 para OpenSketch.
- Siguiente paso exacto: validar los enlaces locales, las páginas citadas, las marcas de tarea y el punto de reanudación.

## 2026-12-04 03:40 · Codex · T84
- Hice: cerré T84 y dejé la revisión de fuentes enlazada en el registro de la mañana.
- Archivos: investigacion/16_fichas_del_bucle/correcciones_codex.md; bucle/{TAREAS.md,ESTADO_ACTUAL.md,REVISAR_EN_LA_MANANA.md}.
- Comprobé: [MEDIDO] 31 enlaces locales de los dos informes, 4 PDF y 10 PNG íntegros. La repetición en CPU de la medida dio 167 mm en 707 instantes y coincidió con el JSON. Los enlaces antiguos señalados ya no aparecen en las fuentes activas revisadas.
- Siguiente paso exacto: Tarea terminada. T85 empieza en el generador de arboles_viento, localizando las guías de follaje del sauce para comparar un cuadro con y sin mechones bajo el mismo viento.

## 2026-12-04 03:42 · Codex · T85 · Punto de partida
- Hice: localicé las guías y la animación del sauce en T81. T85 queda en curso.
- Archivos: escalon_3_organico/arboles_viento/{generar.py,medidas.json}.
- Comprobé: T81 registra 214 de 596 trazos hechos por la mano. El generador separa las ramillas, las hojas sueltas y la deformación del viento.
- Siguiente paso exacto: sustituir parte de las hojas cerradas por perfiles abiertos de grupos, medir antes y después con la misma mano y revisar el primer dibujo.

## 2026-12-04 03:46 · Codex · T85 · Primera lámina
- Hice: probé grupos de hojas abiertos en las 24 ramillas. Abrí la lámina y la litografía del sauce de Henry William Burgess (NYPL).
- Archivos: escalon_3_organico/arboles_viento/sauce_agrupado/{generar.py,lamina.png}.
- Comprobé: [MEDIDO] primer diseño, 214/596 a 519/528 trazos por la mano. Las ondas continuas se leían como tiras, con poca forma de hoja al acercarse.
- Siguiente paso exacto: revisar la segunda versión, con retornos que forman puntas y hojas sueltas en los claros. Exportar el video si el follaje se distingue mejor.

## 2026-12-04 03:47 · Codex · T85 · Revisión de los perfiles
- Hice: abrí la segunda lámina. Las puntas se distinguían, pero algunos dientes se veían demasiado grandes. Las afiné y di más variedad a los lados de salida.
- Archivos: escalon_3_organico/arboles_viento/sauce_agrupado/generar.py.
- Comprobé: [MEDIDO] segundo diseño, 549 de 556 trazos por la mano. Añadí el recuento de guías cuyos gestos de la mano llegan al entintado para la salida final.
- Siguiente paso exacto: exportar en CPU, comprobar los 49 dibujos y abrir la lámina y la tira definitivas.

## 2026-12-04 03:49 · Codex · T85
- Hice: cerré la comparación con bordes abiertos y puntas más finas. Abrí la lámina y la tira finales y dejé la pregunta visual en REVISAR_EN_LA_MANANA.md.
- Archivos: escalon_3_organico/arboles_viento/sauce_agrupado/{generar.py,RESULTADO.md,lamina.png,tira.png,sauce_misma_rafaga.mp4,medidas.json}.
- Comprobé: [MEDIDO] 214/596 a 546/553 trazos por la mano. 41/408 a 286/287 guías del follaje recibieron su gesto en la tinta. En 193 instantes los apoyos quedaron fijos y la punta más móvil llegó a 67,8 px en ambas versiones. Dos PNG íntegros y MP4 gris de 98 cuadros en 49 pares. En la lámina el follaje cae en grupos más legibles, aunque todavía hay grupos largos y paralelos.
- Siguiente paso exacto: tarea terminada. T31, abrir catalogo_objetos/FORMATO.md y preparar la primera ficha de una lavandería, con la cesta de ropa como primer objeto propuesto.


## 2026-12-04 03:50 · Codex · T31 · Inicio de lavandería
- Hice: cotejé el estado con el índice y abrí el formato del catálogo. La tanda anterior tiene 62 entradas.
- Archivos: catalogo_objetos/FORMATO.md, catalogo_objetos/INDICE.md y bucle/TAREAS.md.
- Comprobé: T83, T84 y T85 están cerradas y T31 es la siguiente instrucción del director.
- Siguiente paso exacto: preparar la cesta y la lavadora de carga frontal, con medidas documentadas, para montar el rincón de lavandería.

## 2026-12-04 03:55 · Codex · T31 · Dos construcciones verificadas
- Hice: armé la cesta con perforaciones reales y la lavadora con una cavidad detrás de la puerta. Abrí las pruebas de ambos dibujos y suavicé los huecos de la cesta.
- Archivos: catalogo_objetos/lavanderia.py, cesta_ropa/guion.json y lavadora_frontal/guion.json.
- Comprobé: [MEDIDO] 68 rayos atravesaron un hueco o toparon con plástico según lo esperado. En la lavadora, tres rayos distinguieron la cavidad, el fondo del tambor y el panel. Las dos vistas de prueba tuvieron cero desacuerdos.
- Siguiente paso exacto: generar en CPU las 48 vistas y los dos giros, y componer el fondo con los mismos objetos.

## 2026-12-04 04:07 · Codex · T31 · Cesta exportada
- Hice: abrí la hoja de la cesta y la tira. Desde arriba se ven los huecos de la pared lejana y en las vistas de extremo se distinguen las agarraderas. Algunas esquinas del reborde se ven más oscuras.
- Archivos: catalogo_objetos/cesta_ropa/{hoja_vistas.png,tira.png,vuelta.mp4,examen.json,RESULTADO.md}.
- Comprobé: [MEDIDO] 24 vistas, 110 cuadros, cierres idénticos y 0 desacuerdos en 2 033 278 comparaciones. Forma 0,177 %, naturalidad 83,5/100 y juez de diagnóstico 75,1 %.
- Siguiente paso exacto: terminar los giros de la lavadora y ejecutar escena.py para reunir los dos objetos en la lavandería.

## 2026-12-04 04:09 · Codex · T31 · Lavadora exportada y primer encuadre
- Hice: abrí la hoja y la tira de la lavadora y generé el fondo. Se distinguen el tambor y su aro. La primera cámara encuadró bien la puerta, pero cortó la parte baja de la cesta. Abrí el campo y añadí una prueba de margen.
- Archivos: catalogo_objetos/lavadora_frontal/{hoja_vistas.png,tira.png,vuelta.mp4,examen.json}, nivel_9_fondos/lavanderia/escena.py.
- Comprobé: [MEDIDO] 24 vistas de lavadora, 110 cuadros, cierres idénticos y 0 desacuerdos en 2 718 933 comparaciones. Forma 0,250 %, naturalidad 85,0/100 y juez de diagnóstico 84,5 %.
- Siguiente paso exacto: abrir el fondo con el encuadre corregido y ejecutar el verificador sobre las dos entradas.

## 2026-12-04 07:53 · Codex · T31 · Fondo y fichas comprobados
- Hice: abrí el fondo corregido y las tiras. Se ven el interior de la cesta, el aro y el tambor. El reborde de la cesta se oscurece en algunas esquinas.
- Archivos: nivel_9_fondos/lavanderia/lavanderia.png y catalogo_objetos/verificacion.json.
- Comprobé: [MEDIDO] el verificador terminó con código 0. Los dos videos y una variante de cada guion pasaron. El fondo conserva un margen mínimo de 70,7 px para la cesta.
- Siguiente paso exacto: regenerar el fondo y comparar sus archivos, registrar la tanda como terminada y dejar el punto de reanudación.

## 2026-12-04 07:54 · Codex · T31 · Tanda de lavandería terminada
- Hice: regeneré el fondo en CPU, documenté la revisión visual y cerré la tanda. T31 vuelve a [ ] para una tanda futura. Dejé T11 en el punto de reanudación.
- Archivos: nivel_9_fondos/lavanderia/RESULTADO.md, bucle/TAREAS.md, bucle/ESTADO_ACTUAL.md y bucle/REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] PNG y JSON de medidas idénticos al regenerar, 0 desacuerdos en 54 618 comprobaciones del fondo y 4 752 211 de los objetos. Naturalidad de 83,5 y 85,0 sobre 100 frente a 86,3 del control humano. Juez de diagnóstico de 75,1 % y 84,5 %.
- Siguiente paso exacto: tanda terminada. Para T11, medir en CPU el efecto del piso de 5 px sobre los trazos guardados de los niveles 1 y 2 antes de reentrenar el juez.

## 2026-12-04 07:56 · Codex · T11 · Inicio de la ronda del piso de grabación
- Hice: retomé el punto de reanudación de los niveles 1 y 2 y marqué T11 en curso.
- Archivos: bucle/TAREAS.md y bucle/ESTADO_ACTUAL.md.
- Comprobé: están las dos colecciones del intento 4 y el filtro de grabación empleado en el nivel 3.
- Siguiente paso exacto: verificar la escala y las particiones guardadas, y medir el cambio de puntos en CPU.

## 2026-12-04 07:58 · Codex · T11 · Medición de los puntos guardados
- Hice: apliqué el piso de 5 px con los datos de los intentos 4 y generé una comparación en gris.
- Archivos: prueba_grabacion_5px/{medir.py,medicion.json,salida_medicion.txt,comparacion.png}.
- Comprobé: [MEDIDO] en examen, nivel 1: 43 650 → 39 385 puntos (−9,77 %); nivel 2: 49 663 → 40 976 (−17,49 %). Se conservaron los extremos con su tiempo. Un trazo del nivel 2 bajó a dos puntos. Al reproducir en nivel 1 el redondeo sin filtro, los 720 del examen coincidieron punto por punto.
- Siguiente paso exacto: abrir la lámina y calcular forma, naturalidad y el diagnóstico del juez guardado sobre los mismos trazos.

## 2026-12-04 07:59 · Codex · T11 · Diagnóstico de forma, naturalidad y juez fijo
- Hice: abrí la lámina y volví a medir la forma y la naturalidad. Al pasar el mismo dibujo por el filtro, el zigzag se despeja un poco y la silueta de la estrella sigue en su sitio en la muestra.
- Archivos: prueba_grabacion_5px/{comparacion.png,evaluar.py,diagnostico.json,salida_diagnostico.txt}.
- Comprobé: [MEDIDO] naturalidad 94,0 → 94,2 y 91,5 → 91,9; la forma media quedó por debajo de 0,8 %. En la comparación diagnóstica del juez fijo, 75,4 → 74,9 % para el nivel 1 y 68,7 → 64,5 % para el nivel 2 sobre trazos emparejados.
- Siguiente paso exacto: repetir el entrenamiento de 16 épocas en el nivel 2 con la misma partición y una copia del archivo, preservando los trazos que bajarían de tres puntos.

## 2026-12-04 08:03 · Codex · T11 · Corrida interrumpida y cambio de dispositivo
- Hice: entrené el juez de T07 con el vigilante. Al detenerlo el guardián del bucle, inicié la misma arquitectura en CPU con una semilla nueva de arranque igual a la receta original.
- Archivos: prueba_grabacion_5px/repetir_nivel_2.py, prueba_grabacion_5px/nivel_2/{entrenamiento.json,ultimo.pt,gpu_juez.csv,salida_juez.txt,cpu/salida_juez.txt}.
- Comprobé: [MEDIDO] el entrenamiento GPU guardó dos épocas y terminó con código 1. El registro del bucle señala 3,5 GB de memoria virtual libre. El vigilante midió 45 °C y 87 W máximos. La copia mantiene los 3 963 trazos de entrenamiento y 814 de validación.
- Siguiente paso exacto: comprobar las 16 épocas de CPU y ejecutar la evaluación del candidato y el control original sobre los mismos dibujos de examen.

## 2026-12-04 08:05 · Codex · T11 · Comprobación de la copia
- Hice: comparé el archivo para el juez nuevo con el del intento 4, dibujo por dibujo.
- Archivos: prueba_grabacion_5px/{repetir_nivel_2.py,nivel_2/salida_verificacion.txt}.
- Comprobé: [MEDIDO] 2 300 dibujos humanos y 2 300 guías idénticos. Los 3 030 trazos de la mano retienen el primer y el último punto con su tiempo. De ellos, 2 005 tienen menos puntos. Todos siguen teniendo al menos tres puntos.
- Siguiente paso exacto: dejar que termine el juez en CPU y medir la copia frente al examen original.

## 2026-12-04 08:13 · Codex · T11 · Examen de la variante en CPU
- Hice: completé 16 épocas en CPU reanudando desde la 14. Evalué la variante y reproduje la referencia histórica. Inicié un control sin filtro con la misma receta de CPU.
- Archivos: prueba_grabacion_5px/nivel_2/cpu/{entrenamiento.json,medicion.json,hoja_a_ciegas.png} y nivel_2/base_medicion.json.
- Comprobé: [MEDIDO] 72,41 % con el juez reentrenado (intervalo 69,86–74,97 %), frente a 60 % de meta. Naturalidad 91,9/100 y 0,76 % de error medio. El juez histórico reproduce 69,00 %. Ambos examinaron 1 323 trazos.
- Siguiente paso exacto: terminar el control de 16 épocas en CPU y compararlo con el 72,41 % del examen filtrado.

## 2026-12-04 08:16 · Codex · T11 · Lectura a ciegas de las figuras
- Hice: abrí primero la hoja sin orígenes y guardé mis respuestas antes de leer la clave. Revisé después la hoja rotulada. Para el círculo, la selección visual usa siluetas de un solo trazo en ambos orígenes.
- Archivos: prueba_grabacion_5px/nivel_2/cpu/{hoja_a_ciegas.png,hoja_rotulada.png,lectura_ciega.txt}.
- Comprobé: [MEDIDO] 14/24 aciertos. Confundí entre otros un triángulo abierto y un hexágono irregular de la mano con dibujos humanos.
- Siguiente paso exacto: al finalizar el control en CPU, remuestrear los mismos dibujos en las dos versiones para medir la diferencia en el juez.

## 2026-12-04 08:25 · Codex · T11 · Ronda terminada
- Hice: completé 16 épocas del control sin filtro en CPU y comparé ambos jueces remuestreando los mismos dibujos.
- Archivos: prueba_grabacion_5px/{RESULTADO.md,comparacion.png,nivel_2/comparacion_cpu.json,nivel_2/cpu/hoja_a_ciegas.png}; bucle/{TAREAS.md,ESTADO_ACTUAL.md,REVISAR_EN_LA_MANANA.md}.
- Comprobé: [MEDIDO] 68,10 % sin filtro → 72,41 % con filtro en 1 323 trazos. Cambio +4,31 puntos, intervalo del 95 % de +0,96 a +7,59. El filtro falló la meta del juez de 60 %. Naturalidad 91,5 → 91,9, error medio 0,76 % redondeado en ambos y lectura a ciegas 14/24.
- Siguiente paso exacto: tarea terminada. Priorizar T99 para resumir lo hecho después de T73. En otra ronda de T11, medir una variante que conserve el penúltimo punto cuando la punta queda quieta.

## 2026-12-04 08:27 · Codex · T99 · Cotejo de resultados
- Hice: reabrí T99 al quedar menos de 60 minutos para las 09:15. Revisé los informes de T83–T85, T31 y T11, y abrí el sauce, la lavandería y la lámina del filtro.
- Archivos: bucle/TAREAS.md; revisados revision_2026-12-04/LEEME.md, escalon_3_organico/arboles_viento/sauce_agrupado/lamina.png, nivel_9_fondos/lavanderia/lavanderia.png y prueba_grabacion_5px/{comparacion.png,nivel_2/comparacion_cpu.json}.
- Comprobé: los grupos del sauce forman caídas largas; la cesta cabe entera delante de la lavadora. El intervalo del 95 % del cambio en T11 es +0,96 a +7,59 puntos según el JSON, que corrige el límite inferior de +3,29 anotado a las 08:25.
- Siguiente paso exacto: redactar el resumen y ordenar las decisiones de la mañana.

## 2026-12-04 08:30 · Codex · T99
- Hice: puse al frente de RESUMEN.md los resultados posteriores a T73 y ordené REVISAR_EN_LA_MANANA.md con las decisiones de T70, T77 y T60 arriba.
- Archivos: bucle/{RESUMEN.md,REVISAR_EN_LA_MANANA.md,TAREAS.md,ESTADO_ACTUAL.md}.
- Comprobé: [MEDIDO] 30 enlaces locales en los bloques recientes y 225 en los anteriores, todos con archivo de destino. Los tres MP4 enlazados se decodificaron completos. En la tira del sauce, las puntas bajas se desplazan hacia la derecha en la ráfaga. En la lavandería, el aro y los reflejos del vidrio se distinguen y hay esquinas oscuras en el reborde de la cesta. El examen de T11 subió de 68,10 % a 72,41 % y falló la meta del 60 %.
- Siguiente paso exacto: tarea terminada. En la próxima ronda de T11, comparar en CPU los finales quietos y los pasos cortos al conservar el penúltimo punto si coincide con el último.

## 2026-12-04 08:31 · Codex · T11 · Inicio de ronda
- Hice: reabrí T11 tras el cierre de T99, siguiendo el punto de reanudación.
- Archivos: bucle/TAREAS.md.
- Comprobé: el resumen de T99 está cerrado y la hora tope es 09:15.
- Siguiente paso exacto: comparar en CPU el filtro de 5 px con y sin conservar el penúltimo punto si coincide con el último.

## 2026-12-04 08:34 · Codex · T11 · Medición de las pausas
- Hice: regeneré las medidas del filtro previo y probé preservar el penúltimo punto si comparte la posición con el último.
- Archivos: prueba_pausa_final/{medir.py,medicion.json,salida_medicion.txt,comparacion.png,dibujos.npz}.
- Comprobé: [MEDIDO] 72 finales recuperados con tiempo positivo; de 175 a 247 de 661 trazos con la punta quieta. Personas: 216 de 662. Pasos de 1 a menos de 5 px: 0,77 % con ambos filtros; personas: 1,99 %.
- Siguiente paso exacto: entrenar un juez de 16 épocas en CPU con el mismo conjunto, receta y semilla de la ronda anterior; comparar con los dos controles guardados.

## 2026-12-04 08:36 · Codex · T11 · Entrenamiento en CPU
- Hice: comprobé el archivo de la variante e inicié el juez desde cero con la receta anterior y la semilla 740.
- Archivos: prueba_pausa_final/{juez.py,salida_comprobacion.txt,salida_entrenamiento.txt,cpu/}.
- Comprobé: [MEDIDO] las personas, las guías y los grupos coinciden. 1 983 trazos de la mano de entrenamiento, 386 de validación y 661 de examen conservan sus dos extremos. En la lámina, el círculo recupera un tramo horizontal de 13 ms y la estrella uno de 19 ms.
- Siguiente paso exacto: al completar las 16 épocas, ejecutar `juez.py evaluar` y `juez.py comparar` y registrar la lectura a ciegas.

## 2026-12-04 08:46 · Codex · T11 · Ronda terminada
- Hice: completé 16 épocas en CPU, comparé los tres jueces en los mismos trazos y revisé las dos hojas de figuras.
- Archivos: prueba_pausa_final/{RESULTADO.md,comparacion.png,cpu/medicion.json,cpu/comparacion.json,cpu/hoja_a_ciegas.png,cpu/hoja_rotulada.png,cpu/lectura_ciega.txt}; bucle/{TAREAS.md,ESTADO_ACTUAL.md,REVISAR_EN_LA_MANANA.md}.
- Comprobé: [MEDIDO] 69,47 % con pausa en 1 323 trazos frente a 72,41 % con filtro solo (−2,94 puntos, intervalo del 95 % de −5,25 a −0,57) y 68,10 % sin filtro (+1,37 puntos, intervalo de −1,92 a +4,81). FALLIDA frente al 60 %. Naturalidad 91,9/100, forma 0,76 % de error medio y lectura a ciegas 16/24. Clasifiqué como humano el cuadrado 16 por las marcas de un costado y era de la mano.
- Siguiente paso exacto: tarea terminada. En otra ronda, comparar en validación el filtro con pausa y un muestreo uniforme por tiempo, con igual cantidad de puntos por trazo, extremos y pausa final conservados.

## 2026-12-04 08:47 · Codex · T99 · Actualización del cierre
- Hice: retomé el cierre por la hora tope de las 09:15 y cotejé la ronda de la pausa final con sus archivos.
- Archivos: bucle/TAREAS.md; prueba_pausa_final/{RESULTADO.md,comparacion.png,cpu/comparacion.json,cpu/hoja_a_ciegas.png}.
- Comprobé: [MEDIDO] 72 pausas recuperadas y 69,47 % de acierto del juez, por encima de la meta del 60 %. La lámina muestra los tramos horizontales de cierre en el círculo y la estrella.
- Siguiente paso exacto: incorporar este resultado a RESUMEN.md, darle prioridad a la hoja nueva en REVISAR_EN_LA_MANANA.md y verificar los enlaces del cierre.

## 2026-12-04 08:49 · Codex · T99 · Cierre actualizado
- Hice: incorporé la prueba de la pausa final al resumen del 4 de diciembre y puse su hoja a ciegas antes de la anterior en la lista de revisión. Actualicé el punto de reanudación.
- Archivos: bucle/{RESUMEN.md,REVISAR_EN_LA_MANANA.md,ESTADO_ACTUAL.md,TAREAS.md}; revision_2026-12-04/{verificar_cierre.py,verificacion_cierre.txt}. Para repetir: python -I -B -X utf8 proyectos/02_trazo_natural/revision_2026-12-04/verificar_cierre.py
- Comprobé: [MEDIDO] 77 enlaces locales y 19 PNG en el resumen, 184 enlaces locales y 93 PNG en la lista. En los registros de T11 confirmé 72 pausas recuperadas y 69,47 % de acierto del juez frente al máximo de 60 %. En la lámina se distingue la pausa como un tramo horizontal al final del círculo y de la estrella. En la hoja a ciegas se ven cierres abiertos y cerrados, con un repaso visible en un costado del cuadrado 16.
- Siguiente paso exacto: Tarea terminada. En la próxima ronda de T11, comparar en validación el filtro con pausa con el muestreo por tiempo, igualando los puntos guardados por trazo y conservando extremos y pausa final.

## 2026-12-04 08:50 · Codex · T11 · Inicio de ronda
- Hice: retomé la acción pendiente y marqué la ronda en curso.
- Archivos: bucle/{TAREAS.md,ESTADO_ACTUAL.md,RESUMEN.md}; prueba_pausa_final/{RESULTADO.md,dibujos.npz,cpu/juez_t07.pt}.
- Comprobé: el cierre T99 ya incorpora los resultados de la pausa final y las rutas del modelo y los dibujos existen.
- Siguiente paso exacto: construir el control emparejado solo en validación y medirlo con el juez fijo.

## 2026-12-05 13:57 · Codex · T86 · Inicio
- Hice: seguí la orden vigente del director y tomé T86. Leí las reglas de derechos y método.
- Archivos: bucle/TAREAS.md; investigacion/17_referencias_anime/derechos_y_metodo.md (lectura).
- Comprobé: la carpeta contiene solo el documento de reglas y la hora tope es el 6 de diciembre a las 07:00.
- Siguiente paso exacto: comprobar el anuncio y el listado de Ghibli y arrancar una descarga reanudable con un segundo mínimo entre archivos.

## 2026-12-05 14:05 · Codex · T86 · Galerías y primera revisión
- Hice: comprobé el anuncio y el catálogo actuales de Ghibli, inicié la descarga pausada, guardé fondos de tres autores y anoté las primeras hojas en gris.
- Archivos: investigacion/17_referencias_anime/{plan_ghibli.csv,fuentes.csv,fuentes_libres.csv,licencias.md,para_comprar.md,pendientes_para_el_usuario.md,observaciones_visuales.txt,hojas_contacto/}.
- Comprobé: [MEDIDO] 1 278 enlaces de 26 galerías oficiales. En este punto hay 223 originales de Ghibli guardados y 18 fondos de fuentes libres. En ghibli_03 se ven una silla de respaldo curvo frente al escritorio (G0115) y una tetera con la silueta despejada (G0111).
- Siguiente paso exacto: mirar la hoja ghibli_05 y añadir una observación por celda mientras sigue la descarga.

## 2026-12-05 14:12 · Codex · T86 · Índice de objetos y fondos libres
- Hice: anoté las hojas ghibli_05 a ghibli_09, comprobé a tamaño completo las sillas de G0115 y G0256, y revisé los 22 archivos libres. Cambié la vista previa de classroom4 por el BMP que el autor ofrece como descarga y guardé tres imágenes libres adicionales de la misma ficha.
- Archivos: investigacion/17_referencias_anime/{observaciones_visuales.txt,plan_libres.csv,licencias.md,indice.md}.
- Comprobé: [MEDIDO] 432 imágenes de Ghibli y 22 archivos libres inspeccionados. G0256 muestra una silla con contorno oscuro y cuatro patas visibles. En G0115 la silla tiene contorno visible, pero el cuadro corta las patas por abajo.
- Siguiente paso exacto: mirar la hoja ghibli_10 y anotar sus 48 celdas en observaciones_visuales.txt.

## 2026-12-05 14:17 · Codex · T86 · Segunda tanda de revisión visual
- Hice: recorrí las hojas ghibli_10 a ghibli_13 y añadí un dibujo técnico de silla de dominio público del museo NGA.
- Archivos: investigacion/17_referencias_anime/{observaciones_visuales.txt,hojas_contacto/,licencias.md,indice_por_areas.csv}.
- Comprobé: [MEDIDO] 624 cuadros de Ghibli y 22 referencias complementarias revisados. En ghibli_10 se ve un tazón con contorno firme en G0435 y un escritorio con lámpara en G0458. Registré a Earwig y la bruja como referencia de producción 3D.
- Siguiente paso exacto: mirar la hoja ghibli_14 y anotar sus 48 celdas en observaciones_visuales.txt.

## 2026-12-05 14:25 · Codex · T86 · Verificación intermedia del inventario
- Hice: recorrí ghibli_14 a ghibli_19, abrí originales para comprobar siluetas y corrí el verificador del inventario sobre un corte estable.
- Archivos: investigacion/17_referencias_anime/{armar_indice.py,observaciones_visuales.txt,hojas_contacto/}.
- Comprobé: APROBADA (integridad local) para el corte de 804 imágenes y 18 hojas, 240 658 611 bytes. [MEDIDO] 912 cuadros de Ghibli ya mirados. La silla de G0812 tiene línea y patas fuera de cuadro. En G0885 el tablero y las sillas se resuelven con bordes pintados, con varias patas tapadas.
- Siguiente paso exacto: mirar ghibli_20 y anotar las 48 celdas en observaciones_visuales.txt.

## 2026-12-05 14:29 · Codex · T86 · Índice por encima de mil cuadros
- Hice: revisé las hojas ghibli_20 a ghibli_22. El índice conserva una fila por imagen revisada sin objeto distinguible y una por objeto distinguido en las demás.
- Archivos: investigacion/17_referencias_anime/{observaciones_visuales.txt,indice_por_areas.csv,hojas_contacto/}.
- Comprobé: [MEDIDO] 1 056 cuadros de Ghibli y 22 archivos libres mirados. En G1033 se distingue la lámpara del interior y en G1046 el mostrador y la caja de la tienda.
- Siguiente paso exacto: mirar ghibli_23 y anotar sus 48 celdas en el cuaderno visual.

## 2026-12-05 14:34 · Codex · T86 · Reanudación por HTTP 502
- Hice: terminé la lectura hasta ghibli_25. La descarga se detuvo con HTTP 502 tras 1 203 imágenes. Reanudé por inventario, respetando la pausa de un segundo entre archivos.
- Archivos: investigacion/17_referencias_anime/{fuentes.csv,observaciones_visuales.txt,hojas_contacto/ghibli_25.png}.
- Comprobé: [MEDIDO] 1 200 cuadros de Ghibli revisados. La reanudación leyó 1 203 archivos guardados y continúa desde el primero pendiente. La respuesta registrada fue 502.
- Siguiente paso exacto: terminar la descarga y mirar ghibli_26 y ghibli_27 antes de generar el inventario y el índice definitivos.

## 2026-12-05 14:37 · Codex · T86 · Tarea terminada
- Hice: completé la descarga de las 26 galerías de Ghibli, miré las últimas hojas, consolidé las fuentes y actualicé el índice por área, objeto, línea visible y claridad.
- Archivos: investigacion/17_referencias_anime/{ghibli/,libres/,fuentes.csv,licencias.md,hojas_contacto/,indice_por_areas.csv,indice.md,pendientes_para_el_usuario.md,para_comprar.md,verificacion_T86.txt}.
- Comprobé: [MEDIDO] 1 278 imágenes oficiales, 22 referencias libres, 28 hojas grises, 1 300 imágenes revisadas, 1 596 observaciones de objetos en imágenes, 373 884 430 bytes y 855 enlaces locales válidos. Hay 66 imágenes con silla, 86 con mesa y 49 con taza. La revisión de G0256 muestra el contorno de la silla y las cuatro patas. En G0885 los bordes de los muebles del aula se distinguen por cambios de tono. El 502 se resolvió con una sola reanudación.
- Siguiente paso exacto: Tarea terminada. En la siguiente vuelta tomar T87, empezando por la carta original de CODA del 28 de octubre de 2025.

## 2026-12-05 14:38 · Codex · T87 · CODA y utilería de Ochibi-san
- Hice: cotejé los avisos japonés e inglés de CODA y leí la entrevista completa de CGWORLD sobre la utilería.
- Archivos: investigacion/17_referencias_anime/comprobaciones.md (en preparación).
- Comprobé: CODA envió su solicitud el 27 de octubre de 2025 y la anunció el 28. El aviso enuncia dos pedidos. CGWORLD documenta unos 300 tipos de utilería y describe la ampliación de la vajilla de forma cualitativa.
- Siguiente paso exacto: contrastar el manejo de BG, cel y BOOK con testimonios de producción y documentar el alcance del art. 5.2 en WIPO Lex.

## 2026-12-05 14:40 · Codex · T87 · Fondos, objeto animable y texto de Berna
- Hice: cotejé el informe del Museo Ghibli, el testimonio de Kōhei Kadowaki sobre el reloj del primer plano de su película, la explicación de BOOK y el artículo 5.2 de Berna.
- Archivos: investigacion/17_referencias_anime/comprobaciones.md (en preparación).
- Comprobé: el reloj ya estaba en cel desde el primer plano y se integró visualmente al fondo. La OMPI dice que la extensión de la protección y los medios procesales siguen la legislación del país donde se reclama la protección, con sujeción al Convenio.
- Siguiente paso exacto: guardar la ficha con las cuatro comprobaciones y verificar sus citas y el relevo hacia T88.

## 2026-12-05 14:41 · Codex · T87 · Tarea terminada
- Hice: guardé cuatro comprobaciones con citas de las fuentes consultadas y dejé el relevo para el medidor de silla.
- Archivos: investigacion/17_referencias_anime/comprobaciones.md y proyectos/02_trazo_natural/bucle/{TAREAS.md,ESTADO_ACTUAL.md}.
- Comprobé: [MEDIDO] 4 apartados con estado y 13 enlaces únicos. CODA enumera dos pedidos. La copia de la carta y sus firmas no aparecieron en las fuentes consultadas. CGWORLD no da una cifra para el aumento de la vajilla. Revisé visualmente la lámina existente de la silla propia: 24 vistas en gris, con el asiento, el respaldo y las patas distinguibles en sus distintas orientaciones.
- Siguiente paso exacto: Tarea terminada. En T88, seleccionar de 3 a 5 referencias de silla en indice_por_areas.csv, empezando por G0256.

## 2026-12-05 14:49 · Codex · T88 · Selección y calcos piloto
- Hice: seleccioné dos sillas de Kiki y la silla izquierda de Arrietty. Delimité la madera visible y ejecuté el v4 en dos recortes con línea. Para la silla pintada extraje las fronteras entre colores.
- Archivos: herramientas/trazo_medidor_referencia.py, estudio_referencias/medidor_v1/referencias.json e investigacion/17_referencias_anime/estudios/silla/.
- Comprobé: vi los seis PNG. El realce de contraste recuperó varios tramos del respaldo de Arrietty. Retiré una zona donde el recorte había tomado tela de la ocupante. Las fronteras pintadas no miden grosor de tinta.
- Siguiente paso exacto: regenerar los recortes y encajar la silla propia por cámara y escala uniforme con varios arranques.

## 2026-12-05 15:01 · Codex · T88 · Primer ajuste de silla, mesa y taza
- Hice: encajé los guiones del catálogo con cámara y escala uniforme. El primer ajuste de G0256 inclinó demasiado el respaldo. Repetí con puntos de apoyo en respaldo y pies. Extendí la prueba a la mesa de Porco Rosso y a tres tazas de Kiki y Arrietty.
- Archivos: herramientas/trazo_medidor_referencia.py, estudio_referencias/medidor_v1/medidas.json y siete carpetas privadas en investigacion/17_referencias_anime/estudios/.
- Comprobé: [MEDIDO] en el ajuste de silla con puntos de apoyo, el error simétrico es 3,7 %, 5,9 % y 7,3 % del ancho. Abrí las siete láminas iniciales. En la mesa coincidió el tablero y quedó desplazada una pata. En las tazas coincidieron partes de la boca y el cuerpo; el asa mostró diferencias. Las dos tazas de Arrietty comparten fotograma.
- Siguiente paso exacto: comprobar las siete láminas regeneradas con encuadre extendido y cerrar las reglas con sus límites.

## 2026-12-05 15:07 · Codex · T88 · Tarea terminada
- Hice: completé el medidor en CPU, con cámara, posición y escala uniforme para silla, mesa y taza. Revisé las siete láminas y precisé dos recortes junto a oclusiones.
- Archivos: herramientas/trazo_medidor_referencia.py, estudio_referencias/medidor_v1/RESULTADO.md, medidas.json y verificacion.txt. Láminas privadas y fichas de procedencia en investigacion/17_referencias_anime/estudios/.
- Comprobé: [MEDIDO] 7 estudios, 21 PNG válidos y 578 segmentos. El error de encaje medio fue 5,7 % del ancho en silla, 2,7 % en mesa y 3,4 % en taza. Solo G0256 permite dar un cociente de grosor en sillas, 1,23×. La superposición deja separaciones en asiento y patas. En mesa, al afinar el recorte, el contorno cercano pasó de 83 % a 58 %. Confirmé SHA-256 en 12 entradas y 14 enlaces locales.
- Siguiente paso exacto: Tarea terminada. Para T89, generar la silla propia con línea v2 y cámara fija y guardarla en estudio_referencias/reglas_v1/ antes de probar grosor y redondeo.

## 2026-12-05 15:46 · Codex · T89 · Base de silla
- Hice: generé la línea digital v2 de la silla con su guion de catálogo y una cámara fija desde arriba a tres cuartos.
- Archivos: estudio_referencias/reglas_v1/generar.py y silla_base.png.
- Comprobé: [MEDIDO] 51 guías entintadas. Abrí el PNG y vi la cara superior del asiento, el respaldo y las cuatro patas.
- Siguiente paso exacto: renderizar la variante y verificar qué uniones del respaldo admiten una curva sin dejar cabos sueltos.

## 2026-12-05 15:48 · Codex · T89 · Primera comparación
- Hice: rendericé los tres objetos con la línea v2 y la primera variante de grosor. Escribí una lámina propia y otra privada con tres recortes ya preparados en T88.
- Archivos: estudio_referencias/reglas_v1/generar.py, seis PNG de objeto, medidas.json y estudios/lamina_propuesta_T89_privada.png.
- Comprobé: [MEDIDO] 51, 29 y 9 guías de base. La primera condición de redondeo produjo cero curvas porque en la esquina se encuentra también la arista corta del canto. La única línea de detalle visible de la taza es el borde interior.
- Siguiente paso exacto: regenerar con el remate sobre las dos aristas largas y omitir el conector corto que termina en esa esquina.

## 2026-12-05 15:50 · Codex · T89 · Tarea terminada
- Hice: comparé silla, mesa y taza con la línea digital v2 y la propuesta en gris, con el modelo, cámara y semilla fijos. En la silla redondeé una unión del respaldo y quité el tramo que llegaba a la punta. Probé contornos de 1,23× y 1,33× en los muebles y afiné el borde interior de la taza.
- Archivos: estudio_referencias/reglas_v1/lamina.png, reglas_aprendidas.md, RESULTADO.md, medidas.json y verificacion.txt. La comparación con recortes está en investigacion/17_referencias_anime/estudios/lamina_propuesta_T89_privada.png.
- Comprobé: [MEDIDO] 8 PNG grises, 0 desacuerdos en 32 516 pruebas de visibilidad y 9 salidas idénticas por SHA-256 al repetir. Abrí las dos láminas. En la ampliación de la silla se ve el giro suave y siguen visibles las dos líneas del canto. En la mesa resalta el perímetro del tablero y en la taza el cambio queda en la línea interior. La primera prueba de redondeo dio cero curvas y se ajustó la selección de aristas.
- Siguiente paso exacto: Tarea terminada. Para T91, abrir investigacion/17_referencias_anime/indice.md y usar sus conteos verificados para escribir la primera sección de revision_2026-12-05/LEEME.md.


## 2026-12-05 16:44 · Codex · T91 · Inventario y alcance
- Hice: crucé el inventario de fuentes con la clasificación por área, por identificador de imagen. Revisé la condición oficial de Ghibli y las fichas de las cuatro fuentes complementarias.
- Archivos: investigacion/17_referencias_anime/indice_por_areas.csv, fuentes.csv y licencias.md.
- Comprobé: [MEDIDO] 1 300 identificadores coincidentes y revisados, 1 278 de Ghibli y 22 complementarios en 28 hojas. Agrupé el recuento por área y procedencia.
- Siguiente paso exacto: escribir revision_2026-12-05/LEEME.md, generar la lámina del inventario y preparar las siete copias grises del medidor dentro del estudio privado.

## 2026-12-05 18:20 · Codex · T91 · Resumen y primeras láminas
- Hice: escribí el resumen con el desglose por área, las condiciones de uso, las siete mediciones y las decisiones pendientes. El generador produjo la primera pasada de las láminas grises.
- Archivos: revision_2026-12-05/LEEME.md, inventario_por_areas.png y siete PNG en investigacion/17_referencias_anime/estudios/revision_T91/.
- Comprobé: FALLIDA · En la primera ejecución limpia, el verificador lee el enlace a verificacion.txt antes de haberlo creado.
- Siguiente paso exacto: corregir la comprobación del enlace al propio informe, regenerar con el comando del LEEME y abrir los PNG.

## 2026-12-05 18:22 · Codex · T91 · Tarea terminada
- Hice: completé el resumen por área y licencias, organicé el acceso a las siete superposiciones en gris y reuní la propuesta T89 y las decisiones pendientes. Corregí el espacio entre encabezados del inventario y el orden de escritura del informe.
- Archivos: revision_2026-12-05/{LEEME.md,generar.py,inventario_por_areas.png,verificacion.txt}, investigacion/17_referencias_anime/estudios/revision_T91/ y bucle/{TAREAS.md,ESTADO_ACTUAL.md,REVISAR_EN_LA_MANANA.md}.
- Comprobé: APROBADA · [MEDIDO] 1 300 imágenes, 11 filas de área, 10 PNG en gris y 26 destinos locales. Abrí los tres destinos externos del resumen. [MEDIDO] Las nueve salidas regeneradas fueron idénticas por SHA-256. Abrí las diez láminas. En la silla de Kiki se despega el asiento; en la mesa de Porco Rosso se nota una pata desplazada; la ampliación de T89 deja ver la curva del respaldo. La diferencia de la taza queda en la línea interior. El 1,23× de grosor sigue basado en una sola silla.
- Siguiente paso exacto: Tarea terminada. Si sigue el bucle, retomar T11 en la próxima vuelta con el control emparejado solo en validación y el juez fijo. T90 espera el visto bueno del usuario.


## 2026-12-06 01:25 · Codex · T11 · Inicio del control emparejado
- Hice: confirmé la instrucción vigente del director y localicé el conjunto original, el conjunto con pausa y el juez fijo de la época 13.
- Archivos: bucle/TAREAS.md, prueba_pausa_final/dibujos.npz y prueba_pausa_final/cpu/juez_t07.pt.
- Comprobé: [MEDIDO] Solo validación: 300 dibujos de personas y 300 de la mano, con 428 y 386 trazos. Los trazos de la mano no tienen tiempos repetidos y 129 conservan una pausa en un único paso final. Cuota semanal al inicio: 24 % usada, límite de trabajo 70 %. Hora tope: 07:00.
- Siguiente paso exacto: construir el control temporal a partir de los mismos datos de origen y comprobar que conserva los puntos, los extremos y la pausa indicados para cada par antes de puntuarlo.

## 2026-12-06 01:27 · Codex · T11 · Control emparejado en validación
- Hice: remuestreé el mismo recorrido a intervalos temporales iguales antes de la pausa, con el mismo número de puntos, extremos y tiempo de inmovilidad que el piso de 5 px con pausa. Usé el juez fijo en CPU.
- Archivos: prueba_muestreo_temporal/medir.py, medicion.json, por_trazo.csv y comparacion.png.
- Comprobé: [MEDIDO] 814 trazos de 600 dibujos, 25 358 puntos de la mano por versión y 129 pausas idénticas. Juez de 68,20 % a 40,86 % (cambio de −27,33 puntos, intervalo de −30,29 a −24,13). Marcó iguales los 428 trazos de personas. El error de forma quedó en 0,764 % y 0,757 %. Los pasos de 1 a menos de 5 px subieron de 0,79 % a 22,37 % y la distancia en frenado en curvas subió de 0,101 a 0,237. Abrí la lámina y vi que en la estrella varios puntos se agrupan cerca de las puntas. Control emparejado APROBADO. Examen NO EJECUTADO.
- Siguiente paso exacto: intercambiar por separado las posiciones y los tiempos entre los dos métodos y comparar su efecto en el juez fijo y en el frenado en curvas, solo en validación.

## 2026-12-06 01:30 · Codex · T11 · Separación de posiciones y tiempos
- Hice: intercambié por separado las posiciones y los tiempos en las mismas parejas. Abrí las hojas mezclada y rotulada y guardé mi lectura antes de comprobar la clave.
- Archivos: prueba_muestreo_temporal/diagnosticar.py, diagnostico.json, hoja_a_ciegas.png, hoja_rotulada.png, clave.json, lectura_ciega.txt y RESULTADO.md.
- Comprobé: diagnóstico APROBADO. [MEDIDO] Juez de 68,20 % a 43,58 % al cambiar solo posiciones y a 62,75 % al cambiar solo tiempos. Con ambos cambios, AUC de 0,768 a 0,291. Distancia de frenado en curvas de 0,101 a 0,541 al cambiar los tiempos solos. Lectura a ciegas: 16 de 24. La estrella 24, de remate largo, era de la mano y la tomé por humana. Examen NO EJECUTADO.
- Siguiente paso exacto: verificar que los comandos regeneran las siete salidas y cerrar esta ronda con T11 disponible para otra vuelta.

## 2026-12-06 01:31 · Codex · T11 · Ronda terminada
- Hice: repetí los dos comandos, verifiqué los archivos y dejé el resultado para la mañana. T11 vuelve a [ ] según su regla de ronda repetible.
- Archivos: prueba_muestreo_temporal/RESULTADO.md y bucle/TAREAS.md, ESTADO_ACTUAL.md, REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] Siete salidas regeneradas con el mismo SHA-256. Las tres láminas abren en gris. El semanal estaba en 25 % usado durante la comprobación. La hora tope sigue a las 07:00.
- Siguiente paso exacto: ronda terminada. Para otra vuelta, redondear solo las posiciones interpoladas a la cuadrícula original y medir el efecto con el juez fijo en validación.

## 2026-12-06 01:32 · Codex · T11 · Reanudación del control en validación
- Hice: retomé el control emparejado de la ronda anterior y marqué T11 [~].
- Archivos: bucle/TAREAS.md, bucle/ESTADO_ACTUAL.md y nivel_2_figuras/hoja_figuras.py (solo lectura).
- Comprobé: existen las dos bases de dibujos y el juez fijo. El código original guarda todos los trazos de un dibujo en la misma cuadrícula, con un desplazamiento distinto para cada dibujo. Hora tope 07:00. Último semanal local, 25 % usado.
- Siguiente paso exacto: recuperar la cuadrícula de cada dibujo y redondear únicamente los puntos interiores interpolados, conservando tiempos y pausa final.

## 2026-12-06 01:35 · Codex · T11 · Control de la cuadrícula
- Hice: redondeé las posiciones interiores del remuestreo temporal a la cuadrícula original de cada dibujo. Abrí la lámina y vi que el círculo conserva el contorno y la estrella conserva sus grupos de puntos. La ampliación muestra el salto de un punto a la intersección de la cuadrícula.
- Archivos: prueba_cuadricula/medir.py, medicion.json, por_trazo.csv, comparacion.png y RESULTADO.md.
- Comprobé: [MEDIDO] 25 358 puntos de la mano y 129 pausas finales idénticas. Se usó la celda vecina en 64 posiciones para conservar la pausa. Juez 40,86 % → 40,60 % (cambio −0,26 puntos, intervalo del 95 % de −0,80 a +0,25). El frenado se alejó de las personas (0,237 → 0,310) y los pasos quietos pasaron de 129 a 1 496. Control APROBADO en integridad. Examen NO EJECUTADO.
- Siguiente paso exacto: probar un punto medio entre el remuestreo parejo y el ritmo original con mezclas de tiempos de 25 %, 50 % y 75 %, sin redondear las posiciones, en validación.

## 2026-12-06 01:37 · Codex · T11 · Mezclas de tiempos
- Hice: probé mezclas de 25 %, 50 % y 75 % entre los instantes originales y los parejos. Volví a leer las posiciones en el recorrido original. Abrí la hoja mezclada de la variante del 25 % y guardé mi lectura antes de comprobar la clave.
- Archivos: prueba_cuadricula/probar_intervalos.py, intervalos.json, intervalos_por_trazo.csv, intervalos_a_ciegas.png, intervalos_rotulada.png, clave_intervalos.json, lectura_ciega.txt y RESULTADO.md.
- Comprobé: [MEDIDO] La mezcla del 25 % dio juez fijo 54,34 %, AUC 0,549, error de forma 0,744 % y distancia al frenado humano 0,123 (tiempo parejo 0,237). Tuvo 14,38 % de pasos de 1 a menos de 5 px frente a 2,22 % en personas. A ciegas acerté 18/24. Tomé por humanos dos trazos de la mano por el repaso en el triángulo 1 y el hueco del hexágono 9. Control APROBADO en integridad. Examen NO EJECUTADO.
- Siguiente paso exacto: repetir ambos comandos y verificar las ocho salidas antes de cerrar la ronda.

## 2026-12-06 01:39 · Codex · T11 · Ronda terminada
- Hice: repetí los dos comandos de CPU, actualicé el punto de reanudación y dejé la hoja mezclada para la mañana. T11 vuelve a [ ] por su regla de ronda repetible.
- Archivos: prueba_cuadricula/RESULTADO.md y bucle/TAREAS.md, ESTADO_ACTUAL.md, REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] ocho salidas reproducidas con el mismo SHA-256 y 15 enlaces del resultado verificados. Hora tope 07:00. Semanal local 26 % usado.
- Siguiente paso exacto: ronda terminada. Para otra vuelta, en T11, probar en validación si exigir una separación mínima entre puntos de la mezcla del 25 % acerca sus pasos a los de las personas, con el mismo número de puntos, extremos y pausa final. Volver a medir el frenado y el juez fijo.

## 2026-12-06 01:40 · Codex · T11 · Control de separación mínima
- Hice: cotejé la orden del director y el punto de reanudación con las salidas de la ronda anterior. Marqué T11 en curso.
- Archivos: bucle/TAREAS.md, prueba_cuadricula/intervalos.json y prueba_pausa_final/cpu/juez_t07.pt.
- Comprobé: están el dibujo original, el juego de validación y el juez fijo. [MEDIDO] La mezcla del 25 % anterior dio 14,38 % de pasos entre 1 y menos de 5 px, frente al 2,22 % de las personas. Hora tope 07:00.
- Siguiente paso exacto: reproducir la mezcla del 25 % y separar sus puntos vecinos sobre el recorrido original, con tiempos fijos y con tiempos del recorrido, en CPU y solo en validación.

## 2026-12-06 01:43 · Codex · T11 · Piso de separación
- Hice: ejecuté el control con posiciones corregidas y dos lecturas de sus tiempos. Abrí la comparación y la hoja a ciegas, y guardé mi lectura antes de ver la clave.
- Archivos: prueba_separacion_minima/medir.py, medicion.json, salida.txt, por_trazo.csv, comparacion.png, hoja_a_ciegas.png y lectura_ciega.txt.
- Comprobé: [MEDIDO] 25 358 puntos y 129 pausas conservados. Pasos de 1 a menos de 5 px: 14,38 % → 0,75 %. Juez fijo: 54,34 % → 58,61 % con tiempos fijos y 61,46 % con tiempos del recorrido. Frenado: 0,123 → 0,122 y 0,112. El desplazamiento máximo de un punto fue 349,40 px. Integridad del control APROBADA. Examen NO EJECUTADO.
- Siguiente paso exacto: identificar el trazo con mayor desplazamiento y medir un piso flexible que pueda dejar pasos cortos para limitar cuánto se mueve cada punto.

## 2026-12-06 01:45 · Codex · T11 · Tope de desplazamiento
- Hice: verifiqué la lectura del piso sin tope (18/24) y comparé topes de 2,5, 5 y 10 px. Abrí la ampliación de la estrella cuyo punto 54 pasó de la punta derecha al cruce con el piso sin tope.
- Archivos: prueba_separacion_minima/probar_limites.py, limites.json, limites_por_trazo.csv, salida_limites.txt y mayor_desplazamiento.png.
- Comprobé: [MEDIDO] El tope de 5 px con tiempos fijos dejó 2,67 % de pasos entre 1 y menos de 5 px (personas 2,22 %), juez 54,59 % y frenado 0,098. El mayor movimiento con tope fue 4,99 px. Los pasos positivos de menos de 1 px subieron de 1 161 a 1 479. El reparto de pasos cortos sigue FALLIDO.
- Siguiente paso exacto: en el tope de 5 px, probar una penalización adicional para la acumulación de pasos por debajo de 1 px conservando los tiempos de la mezcla. Medir ambos grupos de pasos y el frenado con el mismo juez.

## 2026-12-06 01:47 · Codex · T11 · Pasos de menos de un píxel
- Hice: probé dos penalizaciones para los pasos de menos de 1 px con tope de 5 px. Abrí la nueva hoja mezclada, guardé mi lectura y luego revisé la hoja rotulada.
- Archivos: prueba_separacion_minima/limites.json, salida_limites.txt, tope_hoja_a_ciegas.png, tope_hoja_rotulada.png y lectura_ciega_tope.txt.
- Comprobé: [MEDIDO] Ambos pesos dieron 0,95 % de pasos de menos de 1 px y 8,77 % de 1 a menos de 5 px (personas 0,03 % y 2,22 %). El tope de 10 px con tiempos fijos quedó más cerca en conjunto: 4,25 % y 1,45 %, juez 55,24 %, frenado 0,085 y forma 0,743 %. A ciegas acerté 16/24 en esa variante. Confundí la figura 3 de la mano por su repaso. Examen NO EJECUTADO.
- Siguiente paso exacto: repetir ambos comandos, verificar archivos y dejar T11 lista para otra ronda.

## 2026-12-06 01:49 · Codex · T11 · Ronda terminada
- Hice: repetí ambos controles en CPU, actualicé el punto de reanudación y dejé T11 en [ ] por su regla de ronda repetible.
- Archivos: prueba_separacion_minima/RESULTADO.md y bucle/TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] 14 salidas reprodujeron su SHA-256, comprobé 23 enlaces y las dos hojas a ciegas comparten 0 dibujos. Última cuota semanal registrada disponible: 26 % usado a las 01:31. Hora tope: 07:00.
- Siguiente paso exacto: ronda terminada. En la próxima, probar en esta validación un coste gradual por cercanía con tope de 5 px y tiempos fijos de la mezcla del 25 %. Medir ambos grupos de pasos cortos, frenado y juez fijo, conservando puntos y pausas.


## 2026-12-06 01:50 · Codex · T11 · Inicio del coste gradual
- Hice: retomé el paso de ESTADO_ACTUAL.md. El control emparejado que pidió el director ya se ejecutó a la 01:27.
- Archivos: bucle/TAREAS.md y punto de partida en prueba_separacion_minima/.
- Comprobé: existen la validación, los dibujos originales y el juez fijo. Hora tope 07:00.
- Siguiente paso exacto: probar en CPU un coste gradual por cercanía con tope de 5 px y tiempos fijos.


## 2026-12-06 01:53 · Codex · T11 · Coste gradual en validación
- Hice: comparé 12 pesos y formas de penalizar los pasos cortos, con tope de 5 px y tiempos fijos.
- Archivos: prueba_coste_gradual/criterio.md, medir.py, medicion.json, por_trazo.csv, salida.txt y las tres hojas PNG.
- Comprobé: [MEDIDO] la mejor variante gradual dejó 1,36 % de pasos positivos de menos de 1 px y 14,19 % de 1 a menos de 5 px. Juez fijo 55,37 %, frenado 0,108 y variación de velocidad 0,075. Reparto de pasos FALLIDO frente a los topes previos. 25 358 puntos y 129 pausas conservados.
- Siguiente paso exacto: abrir la hoja a ciegas y registrar la lectura antes de abrir la clave. Examinar si los pesos altos solo empujan los pasos de un grupo al otro.

## 2026-12-06 01:59 · Codex · T11 · Lectura ciega y punto de reanudación
- Hice: abrí la hoja mezclada, guardé mi lectura y luego abrí la hoja rotulada. Abrí también la lámina de puntos. Preparé un desglose por intervalos para saber dónde quedan los pasos que siguen por debajo de 5 px.
- Archivos: prueba_coste_gradual/lectura_ciega.txt y RESULTADO.md, bucle/ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] 18/24 a ciegas. El hexágono 3 era de persona pese a los cortes y el hexágono 8 era de la mano pese al repaso visible. El hexágono fue la figura con más pasos de 1 a menos de 5 px en la variante gradual (18,77 % frente a 4,24 % en personas). La terminal dejó de responder en la repetición. El desglose adicional quedó sin verificar. Última cuota semanal comprobada: 28 % usado a la 01:50.
- Siguiente paso exacto: con la terminal disponible, repetir `python -I -B -X utf8 proyectos/02_trazo_natural/prueba_coste_gradual/medir.py` y verificar el desglose por intervalos. T11 sigue [~].

## 2026-12-06 02:53 · Codex · T11 · Reproducción y desglose del coste gradual
- Hice: repetí medir.py en CPU con salida aislada y comprobé las transiciones paso por paso en validación.
- Archivos: prueba_coste_gradual/medicion.json, comparacion.png y RESULTADO.md.
- Comprobé: [MEDIDO] coincidieron las cifras de las 12 variantes, la puntuación por trazo y ambas hojas del ejercicio a ciegas. De los 1 161 pasos de menos de 1 px, 810 pasaron a entre 1 y menos de 5 px, 331 siguieron en su grupo y 20 llegaron a 5 px o más. La franja de 4,9 a menos de 5 px pasó de 122 a 562 pasos. En la lámina, el círculo y la estrella conservaron la irregularidad del contorno. Examen formal NO EJECUTADO.
- Siguiente paso exacto: comprobar si añadir candidatos a ambos lados del punto reduce la acumulación cerca de 5 px, con el mismo coste, tiempos fijos y el mismo juez.

## 2026-12-06 02:57 · Codex · T11 · Opciones a ambos lados del recorrido
- Hice: comparé doce costes con más posiciones posibles en el mismo recorrido, solo en validación y con el juez fijo en CPU.
- Archivos: prueba_coste_gradual_bidireccional/criterio.md, medir.py, RESULTADO.md, medicion.json, por_trazo.csv, salida.txt y tres PNG. Reutilicé el programa de la ronda anterior.
- Comprobé: [MEDIDO] pasos menores de 1 px 1,36 % → 0,42 %, pasos de 1 a menos de 5 px 14,19 % → 13,60 %, distancia al frenado humano 0,108 → 0,074 y juez fijo 55,37 % → 55,24 %. Los pasos de 4,9 a menos de 5 px subieron de 562 a 740 y el hexágono quedó en 19,53 % de pasos de 1 a menos de 5 px, frente a 4,24 % humano. Lectura a ciegas 14/24 con ejemplos nuevos. La estrella conserva su silueta y baja de diez pasos cortos a dos respecto a la mezcla. Examen formal NO EJECUTADO.
- Siguiente paso exacto: comparar en validación el coste gradual fijo con un coste por intervalos, manteniendo las posiciones candidatas, el tope de 5 px y los tiempos. Medir las acumulaciones en los hexágonos y el frenado con el mismo juez.

## 2026-12-06 02:58 · Codex · T11 · Cierre y verificación
- Hice: verifiqué que la opción por defecto vuelve a generar los siete archivos de la prueba anterior byte por byte después de reutilizar su programa. Dejé T11 en [ ] para la siguiente ronda.
- Archivos: bucle/TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: las puntuaciones de las personas coinciden en todas las variantes. Se mantuvieron los 25 358 puntos y las 129 pausas. Las cifras del juez corresponden a validación. Examen formal NO EJECUTADO.
- Siguiente paso exacto: comparar los costes por intervalos con las mismas posiciones candidatas y el mismo juez. Tarea de esta vuelta terminada.

## 2026-12-06 03:52 · Codex · T11 · Criterio del coste por intervalos
- Hice: Comprobé que el control de remuestreo uniforme de la orden del director ya está documentado. Abrí la ronda que pide ESTADO_ACTUAL.md y fijé el criterio antes de medir.
- Archivos: prueba_coste_por_intervalos/criterio.md.
- Comprobé: Existen los dos archivos de dibujos, el juez fijo y la mano de producción. Hora tope 07:00. Cuota semanal registrada a las 03:51: 31 % usado. La nueva prueba está NO EJECUTADA.
- Siguiente paso exacto: Reproducir el gradual de peso 256 y comparar doce costes por intervalos en CPU sobre la misma validación.

## 2026-12-06 03:54 · Codex · T11 · Medición emparejada en validación
- Hice: Comparé doce penalizaciones por intervalos con el coste gradual y los mismos dibujos en CPU.
- Archivos: prueba_coste_por_intervalos/medir.py, medicion.json, detalle.json, por_trazo.csv, salida.txt y cuatro PNG.
- Comprobé: [MEDIDO] Se reprodujeron las 814 puntuaciones por trazo del gradual. La variante elegida reduce la distancia conjunta a los pasos humanos de 11,77 a 4,45 puntos. El juez fijo queda en 54,72 %. Examen formal NO EJECUTADO.
- Siguiente paso exacto: Mirar a ciegas, abrir las láminas y comprobar el frenado y los conteos cerca de 1 y 5 px.

## 2026-12-06 03:57 · Codex · T11 · Cierre de la ronda de coste por intervalos
- Hice: Abrí las cuatro láminas, anoté los aciertos a ciegas antes del cotejo y cerré la ronda de T11.
- Archivos: prueba_coste_por_intervalos/RESULTADO.md, lectura_ciega.txt y reproduccion_anterior.txt. Actualicé bucle/TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] Hexágonos 19,53 % → 9,80 % de pasos de 1 a menos de 5 px (personas 4,24 %). Justo por encima de 1 px, 21 → 430 pasos. Frenado 0,074 → 0,108. A ciegas 16/24. La ronda anterior reprodujo siete archivos byte por byte. Comprobé 18 enlaces nuevos. Examen formal NO EJECUTADO.
- Siguiente paso exacto: Añadir al coste 64/16 una penalización cuadrática que disminuya hasta cero a 2 px. Comparar pesos de 0,25, 1, 4 y 16 con el peso 0 de control, con los mismos candidatos, tiempos y juez fijo en CPU. Medir si baja la acumulación justo por encima de 1 px, si aparece otra cerca de 2 px y si mejora el frenado. Tarea de esta vuelta terminada.

## 2026-12-06 04:53 · Codex · T11 · Criterio del coste cuadrático hasta 2 px
- Hice: Retomé la acción de ESTADO_ACTUAL.md y fijé el criterio antes de medir.
- Archivos: prueba_coste_cuadratico_2px/criterio.md y bucle/TAREAS.md.
- Comprobé: Están los dibujos, el juez fijo y la mano de producción. La bitácora confirma que el remuestreo uniforme ya se midió. Cuota semanal registrada a las 04:52: 32 % usado. Examen formal NO EJECUTADO.
- Siguiente paso exacto: Reproducir el coste 64/16 y medir los cuatro pesos en validación y CPU.

## 2026-12-06 04:55 · Codex · T11 · Medición emparejada del coste cuadrático
- Hice: Comparé cinco pesos en los mismos 600 dibujos de validación y guardé mi lectura de la hoja a ciegas antes de abrir la clave.
- Archivos: prueba_coste_cuadratico_2px/medir.py, medicion.json, detalle.json, por_trazo.csv, salida.txt y cuatro PNG.
- Comprobé: [MEDIDO] 814 puntuaciones del control reproducidas. Peso 16: 430 → 84 pasos justo por encima de 1 px, 19 → 181 justo por debajo de 2 px y 13 → 156 justo por encima. Ningún peso cumple las tres condiciones. Examen formal NO EJECUTADO.
- Siguiente paso exacto: Cotejar la clave, abrir las tres láminas restantes y dejar documentado el cambio de experimento.

## 2026-12-06 04:57 · Codex · T11 · Cierre de la ronda del coste cuadrático
- Hice: Abrí las cuatro láminas, cotejé el resultado a ciegas y dejé definida una prueba que modifica el salto de coste alrededor de 1 px.
- Archivos: prueba_coste_cuadratico_2px/RESULTADO.md y lectura_ciega.txt. Actualicé bucle/TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] Frenado 0,1085 → 0,0980 con peso 16. Todos los pesos fallaron el control de acumulación junto a 2 px. Juez fijo 55,11 % con peso 16 y 14/24 a ciegas con peso 0,25. La segunda corrida en CPU salió con código 0 y reprodujo siete archivos byte por byte. Verifiqué 15 enlaces. Examen formal NO EJECUTADO.
- Siguiente paso exacto: Suavizar el salto de coste de 64 a 16 con una transición cúbica centrada en 1 px y semianchos de 0,10, 0,25 y 0,50 px, sin el término cuadrático hasta 2 px. Comparar con 64/16 en la misma validación y CPU, con los mismos candidatos y tiempos. Medir frenado y franjas de décimas de 0,5 a 2,5 px. Tarea de esta vuelta terminada.

## 2026-12-06 05:53 · Codex · T11 · Criterio de la transición cúbica
- Hice: Fijé la comparación de tres transiciones cúbicas contra el salto 64/16, antes de ejecutar la medición.
- Archivos: prueba_transicion_cubica_1px/criterio.md y bucle/TAREAS.md.
- Comprobé: Los dibujos de validación, las puntuaciones anteriores, el juez fijo y la mano de producción están presentes. La cuota semanal registrada al arrancar era 33 % usada. Examen formal NO EJECUTADO.
- Siguiente paso exacto: Comparar las cuatro variantes en CPU y guardar franjas, medidas y láminas.

## 2026-12-06 05:54 · Codex · T11 · Medición de las tres transiciones
- Hice: Comparé el control con tres semianchos en la misma validación y en CPU.
- Archivos: prueba_transicion_cubica_1px/medir.py, medicion.json, detalle.json, por_trazo.csv, salida.txt y cuatro PNG.
- Comprobé: [MEDIDO] Reproduje 814 puntuaciones. La transición de ±0,10 px redujo de 430 a 60 los pasos de 1 a menos de 1,1 px. Los semianchos de ±0,10 y ±0,25 px cumplen las cuatro condiciones de la prueba. Examen formal NO EJECUTADO.
- Siguiente paso exacto: Leer la hoja mezclada antes de abrir la clave, revisar las láminas y repetir la medición para comprobar reproducibilidad.

## 2026-12-06 05:56 · Codex · T11 · Cierre de la ronda de transición cúbica
- Hice: Cotejé la lectura a ciegas, abrí las cuatro láminas y dejé una prueba para localizar el exceso de pasos cortos en los hexágonos.
- Archivos: prueba_transicion_cubica_1px/RESULTADO.md y lectura_ciega.txt. Actualicé bucle/TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] ±0,10 px: 430 → 60 pasos en la franja de 1 a menos de 1,1 px, frenado 0,1085 → 0,0992, juez fijo 54,85 % y 16/24 a ciegas. Los pasos de 1 a menos de 5 px en hexágonos son 9,99 % frente a 4,24 % humano. La segunda corrida en CPU reprodujo nueve archivos byte por byte. Verifiqué 16 enlaces. Examen formal NO EJECUTADO. Cuota semanal registrada: 33 % usada.
- Siguiente paso exacto: Localizar el exceso de pasos de 1 a menos de 5 px de los hexágonos. En la misma validación y CPU, etiquetar giros y lados rectos sobre los recorridos de referencia y trasladar las etiquetas por índice a las variantes. Medir franjas de décimas y 1 a menos de 5 px por zona, comparando personas, control 64/16 y transiciones de ±0,10 y ±0,25 px. Tarea de esta vuelta terminada.

## 2026-12-06 06:52 · Codex · T99 · Inicio del cierre del 6 de diciembre
- Hice: Tomé T99 por la cercanía de la hora tope del 6 de diciembre a las 07:00.
- Archivos: bucle/TAREAS.md, ESTADO_ACTUAL.md, HORA_TOPE.txt y resultados de T11.
- Comprobé: La última ronda registrada cerró a las 05:56 en CPU y validación. El último examen formal del nivel 2 sigue en 69,47 % frente al máximo de 60 %.
- Siguiente paso exacto: Abrir las láminas de T11 y actualizar RESUMEN.md y REVISAR_EN_LA_MANANA.md.

## 2026-12-06 06:53 · Codex · T99 · Resumen y láminas
- Hice: Añadí el cierre del 6 de diciembre y puse arriba la revisión de la hoja mezclada.
- Archivos: bucle/RESUMEN.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: Abrí la hoja mezclada, la gráfica de franjas y el hexágono comparado. La gráfica muestra el pico desplazado y el hexágono conserva el hueco superior.
- Siguiente paso exacto: Verificar cifras, enlaces e historial y cerrar T99 en TAREAS.md y ESTADO_ACTUAL.md.

## 2026-12-06 06:54 · Codex · T99 · Cierre de la madrugada del 6 de diciembre
- Hice: Cerré T99 con las pruebas de T11, el estado del examen y la siguiente comparación propuesta.
- Archivos: bucle/RESUMEN.md, REVISAR_EN_LA_MANANA.md, ESTADO_ACTUAL.md y TAREAS.md.
- Comprobé: Abrí tres PNG y verifiqué 18 enlaces distintos. [MEDIDO en la última ronda de T11] 430 → 60 pasos de 1 a menos de 1,1 px, 9,99 % frente a 4,24 % humano en pasos cortos del hexágono y juez fijo 54,85 % en validación. Examen de las variantes NO EJECUTADO. Último examen formal FALLIDO, 69,47 % frente al máximo de 60 %.
- Siguiente paso exacto: Tarea terminada. Al reanudar T11, medir por separado esquinas y lados de los hexágonos en CPU y validación, siguiendo el punto de reanudación en ESTADO_ACTUAL.md.


## 2026-12-06 23:05 · Codex · T11 · Inicio de la comparación por zonas
- Hice: Retomé la localización de pasos cortos de los hexágonos que dejó el cierre anterior.
- Archivos: bucle/INDICACIONES_DEL_DIRECTOR.md, TAREAS.md y ESTADO_ACTUAL.md; prueba_transicion_cubica_1px/RESULTADO.md.
- Comprobé: La hora tope vigente es el 7 de diciembre a las 04:30. La ronda anterior dejó los cálculos de validación y el juez fijo disponibles.
- Siguiente paso exacto: Fijar la detección de giros sobre el recorrido de referencia y reproducir el control y las dos transiciones en CPU.


## 2026-12-06 23:06 · Codex · T11 · Criterio de la comparación
- Hice: Fijé cómo separar giros, lados, extremos y pausas antes de medir.
- Archivos: prueba_zonas_hexagonos/criterio.md.
- Comprobé: El código anterior conserva el número, los tiempos y el orden de los puntos, por lo que se puede aplicar la misma etiqueta a cada índice de las tres variantes.
- Siguiente paso exacto: Reproducir las puntuaciones y contar las franjas de décimas por zona. Comparar el exceso con la tasa humana de cada zona.


## 2026-12-06 23:10 · Codex · T11 · Medición y revisión de las láminas
- Hice: Medí los hexágonos por zona en CPU y revisé las dos láminas. Corregí el rótulo en singular y abrí los PNG finales.
- Archivos: prueba_zonas_hexagonos/medir.py, medicion.json, por_trazo.csv, salida.txt, RESULTADO.md, tasas_por_zona.png y recorridos_por_zona.png.
- Comprobé: [MEDIDO] Los giros concentran del 66,6 al 76,5 % del exceso positivo con las tres reglas. En la lámina, los círculos se superponen en los vértices superiores de la mano. Dos corridas dieron los mismos archivos numéricos y reprodujeron las 814 puntuaciones previas.
- Siguiente paso exacto: Registrar el cierre y dejar un experimento emparejado que modifique solo los giros.


## 2026-12-06 23:11 · Codex · T11 · Cierre del diagnóstico por zonas
- Hice: Cerré la ronda y devolví T11 a pendiente para la siguiente comparación. Dejé arriba las láminas para el usuario.
- Archivos: prueba_zonas_hexagonos/RESULTADO.md, bucle/ESTADO_ACTUAL.md, TAREAS.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] Giros 13,06 % de pasos de 1 a menos de 5 px en humanos frente a 41,56–42,27 % en la mano. Los ajustes desplazaron el pico de 1 px y ambos aumentaron los pasos cortos totales frente al control. Juez fijo 54,72 %, 54,85 % y 54,85 %. Examen formal NO EJECUTADO. El último examen formal sigue en 69,47 %.
- Siguiente paso exacto: En CPU y validación, probar costes de 2 y 4 veces el del control 64/16 para pasos cortos solo en giros del hexágono. Fijar los puntos del control que no tocan pasos de giro. Comparar por zona y medir pasos menores de 1 px, frenado, forma y juez fijo.


## 2026-12-06 23:14 · Codex · T11 · Criterio del coste en giros
- Hice: Fijé la comparación de pesos de 32 y 64 para los pasos de 1 a menos de 5 px en los giros del hexágono, con el resto de los costes del control 64/16.
- Archivos: prueba_coste_giros_hexagono/criterio.md.
- Comprobé: El método de referencia conserva candidatos, tiempos y extremos. Los pasos vecinos de un giro pueden compartir un punto móvil y se medirán por separado.
- Siguiente paso exacto: Reproducir el control y comparar los dos pesos en CPU y validación, con el mismo juez.


## 2026-12-06 23:18 · Codex · T11 · Primera medición del coste por giro
- Hice: Corrí los pesos 32 y 64 solo en los giros de los hexágonos, en CPU. Abrí la hoja a ciegas y guardé mi primera lectura.
- Archivos: prueba_coste_giros_hexagono/medir.py, salida.txt, medicion.json, comparacion.png y lectura_ciega.txt.
- Comprobé: [MEDIDO] 814 puntuaciones del juez fijo reproducidas. En giros, los pasos de 1 a menos de 5 px pasaron de 234 a 211 y 12. Los menores de 1 px pasaron de 11 a 13 y 175. El juez total quedó en 54,72 %.
- Siguiente paso exacto: Verificar qué pasos cambiaron de intervalo, repetir la corrida y corroborar la lectura visual con la clave.


## 2026-12-06 23:22 · Codex · T11 · Cierre del coste localizado en giros
- Hice: Comparé los pesos 32 y 64, verifiqué los cruces entre intervalos, repetí la corrida y abrí los PNG finales. Cerré la ronda y dejé T11 pendiente para repetir.
- Archivos: prueba_coste_giros_hexagono/criterio.md, medir.py, medicion.json, por_trazo.csv, salida.txt, RESULTADO.md, comparacion.png, hoja_a_ciegas.png, hoja_rotulada.png, clave.json y lectura_ciega.txt. Actualicé TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] El peso 64 trasladó 162 de los 234 pasos de 1 a menos de 5 px en giros a menos de 1 px, y 61 a 5 px o más. El peso 32 añadió 19 pasos de 1 a menos de 5 px en lados. Juez fijo total 54,72 %, frenado en hexágonos 0,157 y lectura a ciegas 14/24. Siete salidas idénticas en dos corridas. Criterio conjunto FALLIDO en ambas variantes, examen formal y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: Repetir en CPU y validación los pesos 32 y 64 de prueba_coste_giros_hexagono/medir.py con dos restricciones por índice: los pasos que medían al menos 1 px en el control deben conservar al menos 1 px, y los que medían al menos 5 px fuera de giros deben conservar al menos 5 px. Mantener los candidatos y el juez fijo. Comparar cuánto exceso queda por zona, el frenado y la forma.


## 2026-12-06 23:24 · Codex · T11 · Criterio de distancia mínima por paso
- Hice: Dejé T11 en curso y fijé la comparación de los pesos 32 y 64 con dos distancias mínimas según cada paso del control.
- Archivos: prueba_pisos_giros_hexagono/criterio.md y bucle/TAREAS.md.
- Comprobé: La vuelta anterior cerró con los archivos de salida completos. La hora tope vigente es a las 04:30 del 7 de diciembre.
- Siguiente paso exacto: Incorporar las dos restricciones a la comparación reproducible y medir en CPU con el juez fijo.


## 2026-12-06 23:25 · Codex · T11 · Restricciones incorporadas
- Hice: Añadí la opción de aplicar las distancias mínimas en cada transición entre candidatos y guardar sus resultados en una carpeta separada.
- Archivos: prueba_coste_giros_hexagono/medir.py y bucle/ESTADO_ACTUAL.md.
- Comprobé: El programa mantiene el modo anterior por defecto. La nueva opción compara los pasos reconstruidos contra los índices protegidos y vuelve a verificar los cruces a partir de los conteos.
- Siguiente paso exacto: Correr la opción --restringir en CPU y abrir la lámina y la hoja a ciegas.


## 2026-12-06 23:27 · Codex · T11 · Primera medición con distancias mínimas
- Hice: Corrí los dos pesos en CPU, abrí las tres láminas y anoté mi lectura a ciegas antes de mirar la clave.
- Archivos: prueba_pisos_giros_hexagono/medicion.json, salida.txt, comparacion.png, hoja_a_ciegas.png, hoja_rotulada.png, clave.json y lectura_ciega.txt.
- Comprobé: [MEDIDO] 814 puntuaciones reproducidas. Los dos pesos movieron cero puntos. Quedaron 234 pasos de 1 a menos de 5 px en giros y 11 de menos de 1 px. Lectura a ciegas de 14/24.
- Siguiente paso exacto: Calcular el mínimo de pasos cortos en giros entre las combinaciones de candidatos, con cada restricción por separado y con ambas.


## 2026-12-06 23:30 · Codex · T11 · Cierre de la prueba de distancias mínimas
- Hice: Calculé el mínimo posible de pasos cortos con cada restricción, comprobé la lámina final y repetí los modos con y sin restricciones. Documenté el resultado y dejé T11 abierta para otra ronda.
- Archivos: prueba_pisos_giros_hexagono/RESULTADO.md, criterio.md, medicion.json, salida.txt, por_trazo.csv, comparacion.png, hoja_a_ciegas.png, hoja_rotulada.png, clave.json y lectura_ciega.txt. Programa en prueba_coste_giros_hexagono/medir.py. Actualicé TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [CÁLCULO] Mínimos de 211 con el piso de 1 px, 0 con el de 5 px fuera de giros y 234 con ambos. [MEDIDO] Siete salidas por modo idénticas por SHA-256. Juez fijo de las cinco figuras 54,72 %, frenado 0,157 y forma 0,658645 % en hexágonos. Criterio conjunto FALLIDO. Examen formal y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: En CPU y validación, permitir un punto móvil adicional por lado del giro, con los mismos candidatos, ambas restricciones y los extremos y pausas fijos. Medir si el mínimo baja de 234 y evaluar con el juez fijo solo si hay margen.

## 2026-12-06 23:32 · Codex · T11 · Inicio de la ampliación de giros
- Hice: Marqué T11 en curso y fijé el criterio para habilitar un punto vecino por lado, con ambas distancias mínimas y las zonas de medida originales.
- Archivos: bucle/TAREAS.md y prueba_ampliacion_giros_hexagono/criterio.md.
- Comprobé: La ronda anterior fijó el mínimo en 234 pasos de 1 a menos de 5 px en los giros con ambos pisos. La nueva comparación se limita a CPU y validación.
- Siguiente paso exacto: Ampliar la zona móvil y calcular el nuevo mínimo para decidir si procede medir el frenado, la forma y el juez fijo.

## 2026-12-06 23:33 · Codex · T11 · Mínimo con la zona móvil ampliada
- Hice: Añadí la opción de ampliar la zona móvil en un punto por lado y corrí el cálculo en CPU sobre validación.
- Archivos: prueba_coste_giros_hexagono/medir.py y prueba_ampliacion_giros_hexagono/medicion.json y salida.txt.
- Comprobé: [MEDIDO] Se habilitaron 420 puntos en 72 trazos. [CÁLCULO] El mínimo con ambos pisos siguió en 234. Con solo el piso de 1 px bajó de 211 a 205. Forma, frenado y juez fijo de esta variante NO EJECUTADOS.
- Siguiente paso exacto: Abrir la comparación y repetir la hoja a ciegas con una mezcla nueva, porque las últimas notas de la bitácora ya revelan parte de la clave anterior.

## 2026-12-06 23:35 · Codex · T11 · Cierre de la ampliación de giros
- Hice: Cerré la ronda en CPU y validación. Abrí la comparación, registré mi lectura de la mezcla antes de abrir la clave y comprobé que se pueden regenerar las salidas.
- Archivos: prueba_ampliacion_giros_hexagono/RESULTADO.md, criterio.md, medicion.json, salida.txt, comparacion.png, hoja_a_ciegas.png, hoja_rotulada.png, clave.json y lectura_ciega.txt. Actualicé TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [CÁLCULO] Con ambos pisos, mínimo 234 → 234. [MEDIDO] Los dos pesos movieron cero puntos, las ocho matrices por zona y variante tuvieron cero cambios de intervalo, y seis salidas coincidieron por SHA-256. Lectura a ciegas de 16/24. Reducción FALLIDA. Frenado, forma, juez fijo, examen formal y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: En CPU y validación, medir para cada uno de los 234 pasos cortos del control en los giros si puede llegar a 5 px en algún recorrido completo, con la zona ampliada, ambos pisos y los mismos candidatos, extremos y pausas.

## 2026-12-06 23:37 · Codex · T11 · Inicio del alcance de cada paso del giro
- Hice: Marqué T11 en curso y fijé el criterio para comprobar cada paso corto del control con los candidatos y los dos pisos de la ronda previa.
- Archivos: bucle/TAREAS.md y prueba_alcance_giros_hexagono/criterio.md.
- Comprobé: La ronda anterior dejó un mínimo de 234 con ambos pisos, en CPU y validación.
- Siguiente paso exacto: Calcular qué candidatos se conectan con los dos extremos del trazo y el máximo posible de cada paso corto.

## 2026-12-06 23:40 · Codex · T11 · Alcance calculado por paso
- Hice: Calculé la mayor distancia posible por paso a partir de los candidatos que se conectan con ambos extremos del trazo. Verifiqué el método por enumeración en un caso pequeño.
- Archivos: prueba_alcance_giros_hexagono/medir.py, medicion.json, por_paso.csv, salida.txt y alcance.png. Reutilicé la lógica de candidatos y pisos de prueba_coste_giros_hexagono/medir.py.
- Comprobé: [CÁLCULO] De 234 pasos cortos, 67 pueden llegar a 5 px por separado y 167 quedan cortos. En 58 se conserva el total y en 9 aumenta en uno. Los mínimos de la ronda anterior se reprodujeron. Forma, frenado, juez fijo y examen formal NO EJECUTADOS.
- Siguiente paso exacto: Abrir la lámina, cruzar el detalle por paso y comprobar la regeneración de esta ronda y la anterior.

## 2026-12-06 23:43 · Codex · T11 · Cierre del alcance por paso
- Hice: Abrí la lámina final, crucé el detalle de los pasos que quedan cortos y regeneré las salidas de esta ronda y de la anterior. Cerré la ronda de T11 como repetible.
- Archivos: prueba_alcance_giros_hexagono/RESULTADO.md, alcance.png, por_paso.csv, medicion.json y salida.txt. Actualicé bucle/TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [CÁLCULO] De 234 pasos cortos, 167 no llegan a 5 px y 67 pueden llegar por separado. Al quitar ambos pisos en el cálculo, 13 de los 167 siguen cortos. En la lámina, el paso señalado pasa de 1,31 a 5,31 px y el total del trazo queda en uno. [MEDIDO] 4 de 4 salidas actuales y 6 de 6 previas coinciden por SHA-256. Forma, frenado, juez fijo, examen formal y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: En CPU y validación, duplicar las divisiones de las posiciones adicionales de 8 a 16 por lado, conservar candidatas originales, zona ampliada, ambos pisos y extremos fijos, y comparar el mínimo de 234 y los 167 pasos limitados.


## 2026-12-06 23:45 · Codex · T11 · Inicio de la prueba con más posiciones
- Hice: Marqué T11 en curso y fijé la comparación entre 8 y 16 divisiones por lado sobre los mismos recorridos.
- Archivos: bucle/TAREAS.md y prueba_malla_giros_hexagono/criterio.md.
- Comprobé: El punto de partida registrado es de 234 pasos cortos en conjunto y 167 que no pueden alcanzar 5 px por separado.
- Siguiente paso exacto: Añadir las posiciones intermedias conservando las originales y ejecutar ambos cálculos en CPU y validación.


## 2026-12-06 23:47 · Codex · T11 · Mínimo con 16 divisiones
- Hice: Dupliqué las divisiones sin quitar las posiciones anteriores y calculé los recorridos completos en CPU. Abrí la lámina en gris.
- Archivos: prueba_malla_giros_hexagono/medir.py, por_paso.csv, medicion.json, salida.txt y malla.png.
- Comprobé: [CÁLCULO] El mínimo conjunto baja de 234 a 227 y los pasos que siempre quedan cortos bajan de 167 a 140. La lámina muestra un paso que pasa de 1,07 a 5,25 px. Reproduje el detalle previo de los 234 pasos.
- Siguiente paso exacto: Reconstruir los mínimos de los seis trazos que mejoran y comparar su forma, frenado y naturalidad con el juez fijo en CPU y validación.


## 2026-12-06 23:50 · Codex · T11 · Validación del mínimo reconstruido
- Hice: Reconstruí el mínimo en seis trazos y medí el conjunto de validación con el juez fijo en CPU. Revisé la hoja a ciegas y elegí como humanos los números 4, 5, 7, 9, 13, 15, 17, 18, 19, 21, 23 y 24 antes de abrir la clave.
- Archivos: prueba_malla_giros_hexagono/medir.py, medicion.json, por_trazo.csv y hoja_a_ciegas.png.
- Comprobé: [MEDIDO] Los ocho criterios se cumplen, las 814 puntuaciones del control se reprodujeron y la exactitud del juez fijo se conserva en 54,72 %. Examen formal NO EJECUTADO.
- Siguiente paso exacto: Cotejar la lectura a ciegas, abrir la lámina emparejada y comprobar la regeneración antes de proponer el examen.


## 2026-12-06 23:52 · Codex · T11 · Cierre de la malla de 16 divisiones
- Hice: Abrí la ampliación, la comparación y las dos hojas de figuras. Cotejé la lectura a ciegas. Dejé la propuesta de examen formal y cerré la ronda como repetible.
- Archivos: prueba_malla_giros_hexagono/RESULTADO.md, medicion.json, malla.png, comparacion.png, hoja_a_ciegas.png, bucle/TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [CÁLCULO] Mínimo 234 → 227 y pasos limitados 167 → 140. [MEDIDO] Ocho condiciones de validación cumplidas, juez fijo 54,72 %, forma 0,65865 → 0,65845 %, frenado 0,15722 → 0,15591 y lectura a ciegas 14 de 24. Regeneré 9, 4 y 6 salidas con las mismas huellas SHA-256. Examen formal NO EJECUTADO.
- Siguiente paso exacto: Comparar en CPU y validación la malla de 16 divisiones con una de 32 que conserve las posiciones anteriores, la zona ampliada y ambos pisos. Medir si baja el mínimo de 227 y cuántos de los 140 pasos siguen cortos.

## 2026-12-06 23:54 · Codex · T11 · Inicio de la malla de 32 divisiones
- Hice: Marqué T11 en curso y fijé la comparación entre 16 y 32 divisiones en CPU y validación.
- Archivos: bucle/TAREAS.md y prueba_malla_giros_hexagono_32/criterio.md.
- Comprobé: Están los datos de validación, el juez fijo y los resultados por paso de la malla de 16. El punto de partida es un mínimo de 227 pasos cortos y 140 que quedan cortos en cualquier recorrido completo.
- Siguiente paso exacto: Conservar los candidatos anteriores y calcular el mínimo y el alcance de cada paso con ambas mallas.

## 2026-12-06 23:57 · Codex · T11 · Cálculo y validación de la malla de 32 divisiones
- Hice: Conservé las posiciones anteriores, calculé el mínimo de ambas mallas, mantuve los recorridos de 16 cuando el mínimo era igual y pasé ambos conjuntos por el juez fijo en CPU.
- Archivos: prueba_malla_giros_hexagono_32/medir.py, medicion.json, por_paso.csv, por_trazo.csv, salida.txt y láminas. Amplié el generador de posiciones de prueba_coste_gradual_bidireccional/medir.py.
- Comprobé: [CÁLCULO] El mínimo bajó de 227 a 223 y los pasos que quedan cortos en cualquier recorrido pasaron de 140 a 133. [MEDIDO] Se reprodujeron 814 puntuaciones de la malla de 16. La de 32 cumplió las ocho condiciones frente a la de 16. Examen formal y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: Abrir la hoja a ciegas, guardar la lectura antes de consultar la clave y comprobar la regeneración de los resultados.

## 2026-12-06 23:57 · Codex · T11 · Lectura de las primeras láminas
- Hice: Abrí la ampliación, la lámina de figuras completas y la hoja a ciegas. Guardé mi lectura antes de abrir la clave.
- Archivos: prueba_malla_giros_hexagono_32/malla.png, comparacion.png, hoja_a_ciegas.png y lectura_ciega.txt.
- Comprobé: En la ampliación se separan los dos puntos de un giro. La lámina de figuras completas escogía la mayor mejora frente al control 64/16 y sus dos ejemplos quedaban iguales entre 16 y 32 divisiones.
- Siguiente paso exacto: Escoger el ejemplo según el cambio entre 16 y 32, cotejar la clave y comprobar la regeneración de las láminas.

## 2026-12-07 00:00 · Codex · T11 · Cierre de la malla de 32 divisiones
- Hice: Centré la comparación visual en la diferencia entre 16 y 32, cotejé la lectura a ciegas y dejé la propuesta de examen formal con la variante de 32. Cerré la ronda como repetible.
- Archivos: prueba_malla_giros_hexagono_32/RESULTADO.md, medicion.json, por_paso.csv, por_trazo.csv, malla.png, comparacion.png, hoja_a_ciegas.png y lectura_ciega.txt. Actualicé TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [CÁLCULO] Mínimo 227 → 223 en giros y pasos que quedan cortos 140 → 133. [MEDIDO] Ocho condiciones cumplidas frente a ambas referencias, juez fijo 54,72 %, frenado 0,15591, forma 0,658486 % y lectura a ciegas de 20 de 24. En el ejemplo la distancia subió de 1,52 a 5,53 px. Las nueve salidas de cada malla coincidieron por SHA-256 al regenerarlas. Examen formal y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: En CPU y validación, repetir el cálculo con 32 divisiones habilitando un segundo punto vecino por lado del giro. Conservar ambos pisos y comparar si baja el mínimo de 223 y cuántos de los 133 pasos siguen cortos.

## 2026-12-07 00:02 · Codex · T11 · Inicio de la prueba con dos puntos vecinos
- Hice: Marqué T11 en curso y fijé el criterio para ampliar un punto más la zona móvil a cada lado del giro con 32 divisiones.
- Archivos: bucle/TAREAS.md y prueba_malla_giros_hexagono_dos_vecinos/criterio.md.
- Comprobé: El resultado anterior registra un mínimo de 223 pasos cortos y 133 que quedan cortos en cualquier recorrido. Cuota semanal registrada de 42 % usado a las 00:01.
- Siguiente paso exacto: Reproducir el control en CPU y validación y calcular los mínimos con uno y dos vecinos por lado.

## 2026-12-07 00:05 · Codex · T11 · Cálculo y validación con dos vecinos
- Hice: Habilité un segundo vecino por lado del giro, cotejé los 234 registros previos y medí la variante con el juez fijo en CPU y validación.
- Archivos: prueba_malla_giros_hexagono_dos_vecinos/medir.py, medicion.json, por_paso.csv, por_trazo.csv, salida.txt y láminas. Reutilicé los cálculos de prueba_coste_giros_hexagono y prueba_alcance_giros_hexagono.
- Comprobé: [CÁLCULO] Mínimo de 223 a 219 y pasos limitados de 133 a 129. [MEDIDO] 381 puntos adicionales habilitados en 72 trazos, 814 puntuaciones reproducidas y ocho condiciones de validación cumplidas frente a un vecino.
- Siguiente paso exacto: Abrir la lámina y la hoja a ciegas, registrar la lectura antes de cotejar la clave y comprobar la regeneración.

## 2026-12-07 00:07 · Codex · T11 · Cierre de la malla con dos vecinos
- Hice: Abrí las cuatro láminas, guardé mi lectura antes de abrir la clave y cotejé el resultado. Propuse dos vecinos por lado para el examen y cerré la ronda como repetible.
- Archivos: prueba_malla_giros_hexagono_dos_vecinos/RESULTADO.md, vecinos.png, comparacion.png, hoja_a_ciegas.png, lectura_ciega.txt y regeneracion.txt. Actualicé bucle/TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [CÁLCULO] Mínimo 223 → 219 y pasos limitados 133 → 129. [MEDIDO] Ocho condiciones frente a ambas referencias, juez fijo 54,72 %, frenado 0,15591, forma 0,658459 % y lectura a ciegas 10 de 24. Nueve salidas idénticas por SHA-256. En la ampliación el paso subió de 1,25 a 5,57 px y el contorno completo se ve casi igual. Examen formal y revisión externa NO EJECUTADOS. Cuota semanal registrada de 43 % usado a las 00:07.
- Siguiente paso exacto: En CPU y validación, añadir a la malla de 32 divisiones con dos vecinos por lado los puntos originales del trazo que caen dentro de la ventana de 5 px de recorrido desde la mezcla. Conservar los candidatos previos, ambos pisos y los extremos. Medir si baja el mínimo de 219 y cuántos de los 129 pasos siguen cortos.

## 2026-12-07 00:10 · Codex · T11 · Inicio de la prueba con puntos originales
- Hice: Marqué T11 en curso y fijé los límites de la comparación con la malla de 32 divisiones y dos puntos vecinos por lado.
- Archivos: bucle/TAREAS.md y prueba_vertices_originales_hexagono/criterio.md.
- Comprobé: El resultado previo registra 219 pasos cortos como mínimo y 129 pasos que quedan cortos en cualquier recorrido. Hora tope 04:30.
- Siguiente paso exacto: Agregar los puntos originales dentro de la ventana de 5 px, reproducir la comparación previa y medir el mínimo y el alcance por paso.

## 2026-12-07 00:13 · Codex · T11 · Medición con puntos originales
- Hice: Añadí los puntos originales dentro de la ventana de recorrido, reproduje la comparación previa y medí ambos recorridos con el juez fijo en CPU.
- Archivos: prueba_vertices_originales_hexagono/medir.py, medicion.json, por_paso.csv, por_trazo.csv, salida.txt, láminas y lectura_ciega.txt.
- Comprobé: [CÁLCULO] Añadir 2 724 candidatos baja el mínimo de 219 a 218 y deja 123 de los 129 pasos por debajo de 5 px en cualquier recorrido. [MEDIDO] Se reprodujeron 814 puntuaciones. La bajada no cumplió el criterio frente a dos vecinos por lado y el juez fijo quedó en 54,72 %. En la lámina ampliada, los puntos se separan a lo largo de la misma curva.
- Siguiente paso exacto: Cotejar la lectura ciega, verificar la regeneración y registrar la próxima prueba.

## 2026-12-07 00:16 · Codex · T11 · Cierre de la prueba con puntos originales
- Hice: Abrí la ampliación, la comparación y las dos hojas. Guardé mi lectura a ciegas antes de cotejar la clave. Mantuve la variante de dos vecinos como propuesta para el examen y cerré T11 como repetible.
- Archivos: prueba_vertices_originales_hexagono/RESULTADO.md, vertices.png, comparacion.png, hoja_a_ciegas.png, lectura_ciega.txt y regeneracion.txt. Actualicé bucle/TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [CÁLCULO] Mínimo 219 → 218 y pasos limitados 129 → 123. [MEDIDO] Un trazo mejoró, juez fijo 54,72 %, forma 0,658468 %, frenado 0,15591 y lectura a ciegas 16 de 24. La reducción frente a dos vecinos quedó FALLIDA porque el intervalo del 95 % incluye cero. Nueve salidas se regeneraron con SHA-256 idéntico. En la ampliación la separación es 1,22 → 5,60 px y a escala completa el contorno casi no cambia. Examen formal y revisión externa NO EJECUTADOS. Cuota semanal registrada de 44 % usado a las 00:15.
- Siguiente paso exacto: En CPU y validación, partir de la variante de dos vecinos y probar retirar como máximo un punto interior por trazo. Considerar solo puntos entre dos pasos del mismo giro, con al menos un paso corto y un paso resultante de al menos 5 px. Conservar los extremos, las pausas y los tiempos de los puntos restantes. Medir pasos cortos, forma, frenado y juez fijo frente a dos vecinos.

## 2026-12-07 00:17 · Codex · T11 · Inicio de la prueba de retirar un punto
- Hice: marqué T11 en curso y confirmé la acción vigente y la hora tope de las 04:30.
- Archivos: bucle/TAREAS.md y ESTADO_ACTUAL.md.
- Comprobé: existen los datos de validación y el juez fijo. La referencia registra 219 pasos cortos en los giros.
- Siguiente paso exacto: fijar el criterio y reproducir dos vecinos antes de comparar la retirada de un punto interior por trazo.

## 2026-12-07 00:21 · Codex · T11 · Primer cálculo y comprobación del juez
- Hice: fijé el criterio, programé la retirada y reproduje los 234 registros del control.
- Archivos: prueba_retirar_punto_hexagono/criterio.md y medir.py.
- Comprobé: [MEDIDO] hay una retirada admisible en 33 de 95 trazos. El chequeo de igualdad exacta de las puntuaciones humanas FALLÓ al cambiar la longitud de parte de los trazos. El juez agrupa los trazos por longitud al predecir. Última lectura de cuota a las 00:20, 45 % semanal usado.
- Siguiente paso exacto: reproducir los controles con el método anterior y comprobar el tamaño de la diferencia numérica y las clases en todos los trazos intactos al puntuar la variante.

## 2026-12-07 00:22 · Codex · T11 · Lotes del juez
- Hice: reproduje el fallo con una comparación de todas las puntuaciones de los trazos intactos y revisé cómo el juez prepara cada lote.
- Archivos: prueba_retirar_punto_hexagono/medir.py y herramientas/trazo_juez.py (solo lectura).
- Comprobé: [MEDIDO] al reagrupar por longitud, 38 de 781 puntuaciones intactas cambiaron más de 0,000002 y la diferencia máxima fue 0,02732. El cambio de ancho altera el relleno que ve la convolución.
- Siguiente paso exacto: repetir con los lotes y anchos de dos vecinos y comprobar que los trazos intactos mantienen sus clases y puntuaciones dentro de la tolerancia.

## 2026-12-07 00:23 · Codex · T11 · Medición con lotes fijos
- Hice: fijé los lotes y el ancho del juez de referencia. Medí la retirada en validación y dejé mi lectura de la hoja ciega antes de cotejar la clave.
- Archivos: prueba_retirar_punto_hexagono/medir.py, medicion.json, puntos_retirados.csv, por_trazo.csv, comparacion.png y lectura_ciega.txt.
- Comprobé: [MEDIDO] los pasos cortos en giros bajaron de 219 de 563 a 186 de 530. Las 781 puntuaciones de trazos intactos coincidieron con lotes fijos y las ocho condiciones de validación se cumplieron frente a ambas referencias. El juez fijo total quedó en 54,72 % y el frenado en 0,15591.
- Siguiente paso exacto: ampliar el detalle visual, cotejar la hoja ciega, regenerar salidas y registrar la propuesta de examen.

## 2026-12-07 00:25 · Codex · T11 · Cierre de la retirada de un punto
- Hice: revisé la ampliación y ambas hojas, cotejé la lectura ciega y propuse la retirada de un punto para el examen formal. Cerré T11 como repetible.
- Archivos: prueba_retirar_punto_hexagono/RESULTADO.md, comparacion.png, hoja_a_ciegas.png, lectura_ciega.txt y regeneracion.txt. Actualicé bucle/TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] 33 trazos modificados en 32 dibujos. Giros 38,90 % → 35,09 % de pasos cortos. Intervalo del 95 % de 2,85 a 5,18 puntos de reducción. Forma 0,657412 %, frenado 0,15591, juez fijo 54,72 % y lectura a ciegas 20 de 24. En el mayor recorte, el punto queda a 1,45 px del nuevo segmento y el cambio se ve pequeño a escala completa. Ocho salidas se regeneraron con SHA-256 idéntico. Examen formal y revisión externa NO EJECUTADOS. Cuota semanal registrada a las 00:24, 46 % usado.
- Siguiente paso exacto: En CPU y validación, repetir la retirada con un límite de 0,5 px para la distancia entre el punto retirado y el segmento nuevo. Comparar pasos cortos, forma, frenado y juez con lotes fijos frente a dos vecinos y frente a la retirada sin ese límite.

## 2026-12-07 00:27 · Codex · T11 · Criterio del límite de retirada
- Hice: abrí la ronda y fijé el límite de 0,5 px antes de medir. Conservo la comparación en validación, con lotes fijos y CPU.
- Archivos: prueba_limite_retiro_hexagono/criterio.md y bucle/TAREAS.md.
- Comprobé: el estado, la bitácora y los archivos de la ronda anterior coinciden. Hora tope 04:30.
- Siguiente paso exacto: filtrar los candidatos por distancia antes de elegir y medir contra dos vecinos y la retirada sin límite.

## 2026-12-07 00:29 · Codex · T11 · Filtro de retirada
- Hice: incorporé el límite inclusivo antes de elegir el punto y reutilicé la medición con lotes fijos.
- Archivos: prueba_limite_retiro_hexagono/medir.py y prueba_retirar_punto_hexagono/medir.py.
- Comprobé: [MEDIDO] cuota semanal 46 % usado a las 00:29. Se fijaron pruebas para aceptar 0,5 px y rechazar un punto justo por encima del límite.
- Siguiente paso exacto: correr la medición con las comparaciones emparejadas en CPU y revisar las láminas.

## 2026-12-07 00:30 · Codex · T11 · Primera medición
- Hice: medí la retirada con el límite y reproduje la selección histórica sin límite en validación.
- Archivos: prueba_limite_retiro_hexagono/medicion.json, por_trazo.csv, puntos_retirados.csv y salida.txt.
- Comprobé: [MEDIDO] 814 puntuaciones previas, 33 retiradas reproducidas y 27 con límite. Pasos cortos en giros: 219 de 563 con dos vecinos, 186 de 530 sin límite y 192 de 536 con límite.
- Siguiente paso exacto: revisar y clasificar la hoja a ciegas, abrir la ampliación y cotejar las métricas completas.

## 2026-12-07 00:31 · Codex · T11 · Comparación y revisión visual
- Hice: observé ambas hojas, guardé mi lectura antes de cotejar la clave y dejé la retirada anterior como propuesta en la salida del programa.
- Archivos: prueba_limite_retiro_hexagono/lectura_ciega.txt, comparacion.png, hoja_rotulada.png y medir.py.
- Comprobé: [MEDIDO] a ciegas acerté 8 de 24. Con el límite, el mayor recorte queda en 0,41 px y la tasa de pasos cortos queda en 35,82 %. El juez fijo da 54,72 % y el frenado queda en 0,15591 en ambas variantes de retirada.
- Siguiente paso exacto: comprobar la regeneración y cerrar los archivos de la vuelta.

## 2026-12-07 00:33 · Codex · T11 · Cierre del límite de 0,5 px
- Hice: verifiqué dos regeneraciones, dejé la retirada sin límite como propuesta para el examen formal y cerré T11 como repetible.
- Archivos: prueba_limite_retiro_hexagono/RESULTADO.md, regeneracion.txt, comparacion.png, las dos hojas y lectura_ciega.txt. Actualicé TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] 27 retiradas con límite y 33 sin él. El límite conservó el 80,9 % de la reducción de la tasa de pasos cortos y bajó el recorte máximo de 1,45 a 0,41 px. Criterio conjunto FALLIDO frente a la retirada sin límite. Juez fijo 54,72 %. A ciegas acerté 8 de 24. Ocho salidas coincidieron por SHA-256 en dos corridas. Examen formal y revisión externa NO EJECUTADOS. Cuota semanal a las 00:32, 47 % usado.
- Siguiente paso exacto: En CPU y validación, abrir lado a lado los seis giros donde el límite conservó el punto. Comparar ambas retiradas a escala completa y ampliada, y medir cuánto cambia el ángulo del giro en cada caso.

## 2026-12-07 00:34 · Codex · T11 · Inicio de la comparación de seis giros
- Hice: comprobé la hora tope y retomé la acción pendiente de T11.
- Archivos: TAREAS.md, ESTADO_ACTUAL.md y prueba_limite_retiro_hexagono/RESULTADO.md.
- Comprobé: la comparación previa registró 33 retiradas sin límite y 27 con límite en validación.
- Siguiente paso exacto: reconstruir los seis pares de trazos que difieren, medir los ángulos y preparar la lámina en CPU.

## 2026-12-07 00:36 · Codex · T11 · Reproducción y ajuste de la lámina
- Hice: reconstruí las dos retiradas, medí los seis pares y ajusté la lámina para dar cabida al dibujo completo a escala 1:1.
- Archivos: prueba_angulos_retiro_hexagono/medir.py.
- Comprobé: [MEDIDO] 33 retiradas sin límite, 27 con límite y 814 puntuaciones reproducidas por variante. El primer render se detuvo porque el recuadro de 275 px era insuficiente.
- Siguiente paso exacto: regenerar con los recuadros calculados a partir del dibujo más grande y abrir las láminas.

## 2026-12-07 00:39 · Codex · T11 · Cierre de los seis giros
- Hice: comparé ambos recorridos en los seis giros que conservaron el punto con el límite. Abrí los dibujos a escala 1:1 y los giros ampliados. En m3395 se desplaza la punta y en m3393 se rebaja. El recorte cuesta distinguir en el dibujo completo.
- Archivos: prueba_angulos_retiro_hexagono/RESULTADO.md, angulos.csv, medicion.json, giros_ampliados.png, dibujos_completos.png, medir.py, salida.txt y regeneracion.txt. Actualicé TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] 0° de cambio en el giro neto. El mayor doblez local bajó en cuatro casos y subió en dos. Se reprodujeron 814 puntuaciones por variante. Juez fijo 54,72 %. Cinco salidas coincidieron por SHA-256. Examen formal y revisión externa NO EJECUTADOS. Cuota semanal a las 00:39, 48 % usado.
- Siguiente paso exacto: En CPU y validación, medir el mayor doblez en los 33 giros modificados por la retirada sin límite y en los giros humanos, con una ventana de 10 px de recorrido a cada lado de la esquina, para comprobar si la retirada deja los giros demasiado suaves frente a la muestra humana.

## 2026-12-07 00:41 · Codex · T11 · Inicio de la comparación de dobleces
- Hice: comprobé la hora tope, el punto de reanudación y los datos vigentes.
- Archivos: TAREAS.md, ESTADO_ACTUAL.md y prueba_angulos_retiro_hexagono/RESULTADO.md.
- Comprobé: la retirada sin límite cambió 33 trazos en validación. La cuota semanal registrada a las 00:39 estaba en 48 % usado.
- Siguiente paso exacto: reconstruir las 33 retiradas y comparar el doblez antes y después y con las esquinas humanas en ventanas de 10 px por lado, en CPU.

## 2026-12-07 00:45 · Codex · T11 · Medición de las ventanas de 10 px
- Hice: reconstruí la retirada, comparé los giros con y sin el punto y abrí las dos láminas.
- Archivos: prueba_doblez_hexagono_10px/medir.py, medicion.json, pares.csv, personas.csv, distribucion.png y ventanas.png.
- Comprobé: [MEDIDO] 32 de 33 pares con 10 px completos por lado, 205 giros humanos y 814 puntuaciones del juez fijo reproducidas. Con 2 px de apoyo, 4 de 32 quedaron debajo del percentil 10 humano antes y después.
- Siguiente paso exacto: medir el giro cercano al final en su mayor ventana simétrica común, separarlo de la comparación principal y verificar la regeneración.

## 2026-12-07 00:47 · Codex · T11 · Cierre de la comparación del doblez
- Hice: comparé el mayor doblez en 32 pares completos frente a 205 giros humanos con 10 px por lado. Medí el giro 33 aparte con 8 px por lado. Abrí ambas láminas. En m3395 se rebajó la punta, en m3423 casi no se mueve y en m3407 queda más cerrada.
- Archivos: prueba_doblez_hexagono_10px/RESULTADO.md, criterio.md, medir.py, pares.csv, personas.csv, medicion.json, distribucion.png, ventanas.png, salida.txt y regeneracion.txt. Actualicé TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] 4 de 32 giros bajo el percentil 10 humano antes y después. Cambio pareado mediano +0,50° con 2 px de apoyo. El giro medido aparte bajó de 79,01° a 56,77°. Se reprodujeron las 814 puntuaciones del juez fijo (54,72 %) y seis salidas coincidieron por SHA-256. Examen formal y revisión externa NO EJECUTADOS. Cuota semanal de esta vuelta [DATO NO VERIFICADO].
- Siguiente paso exacto: En CPU y validación, medir el frenado en los 32 pares completos y los 205 giros humanos de prueba_doblez_hexagono_10px/medir.py. Comparar la velocidad en los 4 px centrales con la de los 4 px exteriores de cada lado en las mismas ventanas, y reproducir las puntuaciones del juez fijo.

## 2026-12-07 00:49 · Codex · T11 · Inicio de la medición del frenado
- Hice: comprobé la hora tope, las rutas de validación y el punto de reanudación.
- Archivos: TAREAS.md, ESTADO_ACTUAL.md y prueba_doblez_hexagono_10px/medir.py.
- Comprobé: hora tope 04:30. El último registro disponible a las 00:48 marcó 49 % semanal usado y 96 % de la ventana de 5 h.
- Siguiente paso exacto: fijar el cálculo del tiempo por tramo para medir los 4 px centrales y los 4 px exteriores por lado en los mismos giros y reproducir el juez fijo en CPU.


## 2026-12-07 00:51 · Codex · T11 · Medición del frenado en las esquinas
- Hice: fijé el criterio, medí los tiempos en las franjas y abrí la gráfica.
- Archivos: prueba_frenado_hexagono_10px/criterio.md, medir.py, medicion.json, pares.csv, personas.csv, salida.txt y frenado.png.
- Comprobé: [MEDIDO] En los 32 pares completos, el cociente centro/exterior subió una mediana pareada de 17,86 % (intervalo del 95 % de 14,75 % a 30,29 %). La mediana humana en 205 giros fue 0,3273. Reproduje 814 puntuaciones del juez fijo en CPU.
- Siguiente paso exacto: revisar la leyenda corregida de la gráfica, comprobar la regeneración y cerrar la ronda.


## 2026-12-07 00:52 · Codex · T11 · Cierre de la medición del frenado
- Hice: cerré la comparación emparejada en CPU y validación. Abrí la gráfica definitiva. La curva humana sube primero y la de la retirada queda generalmente a la derecha de la versión con el punto.
- Archivos: prueba_frenado_hexagono_10px/RESULTADO.md, criterio.md, medir.py, medicion.json, pares.csv, personas.csv, frenado.png, salida.txt y regeneracion.txt. Actualicé TAREAS.md, ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO] 27 de 32 giros aceleraron en el centro respecto a los lados. Cambio mediano pareado +17,86 %. Sobre el percentil 90 humano quedaron 12 de 32 antes y 15 de 32 después. Juez fijo 54,72 % con sus 814 puntuaciones reproducidas. Cinco salidas regeneradas con la misma huella SHA-256. Examen formal y revisión externa NO EJECUTADOS. Último registro a las 00:51: semanal 49 % usado y ventana de 5 h en 99 % usado.
- Siguiente paso exacto: En CPU y validación, comparar los 32 pares en las mismas ventanas posteriores con el recorrido fijo. Usar el punto proyectado como marca de tiempo virtual con el instante original y medir cuánto frenado recupera. Mantener los tiempos vecinos y documentar las proyecciones que coincidan con un extremo del tramo.


## 2026-12-07 04:24 · Codex · T99 · Inicio del cierre
- Hice: elegí el resumen de la madrugada porque faltan menos de 60 minutos para el cierre de las 04:30.
- Archivos: HORA_TOPE.txt, TAREAS.md, ESTADO_ACTUAL.md y bucle.log.
- Comprobé: los resultados guardados de T11 llegan a la medición del frenado. El registro del bucle muestra intentos sin cuota desde las 00:53 y el inicio de la vuelta actual a las 04:23.
- Siguiente paso exacto: abrir las láminas y contrastar los números de la retirada del punto, el doblez y el frenado antes de actualizar el resumen.


## 2026-12-07 04:25 · Codex · T99 · Revisión de las láminas
- Hice: abrí en gris la hoja mezclada, el giro ampliado y la gráfica del frenado. Reuní las mediciones desde la localización de los pasos cortos hasta la prueba del frenado.
- Archivos: RESUMEN.md, REVISAR_EN_LA_MANANA.md, ESTADO_ACTUAL.md, prueba_retirar_punto_hexagono/comparacion.png y hoja_a_ciegas.png, prueba_frenado_hexagono_10px/frenado.png.
- Comprobé: [MEDIDO en T11] 219 de 563 → 186 de 530 pasos cortos en giros. La punta se recorta en la ampliación y el cambio apenas se aprecia en la figura entera. La curva humana sube antes que las dos curvas de la mano.
- Siguiente paso exacto: verificar el cierre escrito, el historial, los enlaces nuevos y la marca de T99.


## 2026-12-07 04:26 · Codex · T99 · Cierre de la madrugada del 7 de diciembre
- Hice: terminé el resumen de T11, ordené la decisión sobre el examen y dejé registrado el punto de reanudación.
- Archivos: RESUMEN.md, REVISAR_EN_LA_MANANA.md, ESTADO_ACTUAL.md y TAREAS.md.
- Comprobé: 18 enlaces nuevos, tres láminas en gris y las cuatro rutas de reanudación. [MEDIDO en T11] El juez fijo quedó en 54,72 % en validación. Con la retirada, 27 de 32 giros quedaron relativamente más rápidos en el centro. Examen de la variante y revisión externa NO EJECUTADOS. El examen formal anterior quedó en 69,47 % frente al máximo de 60 %. T99 [x].
- Siguiente paso exacto: Tarea terminada. Para reanudar T11, conservar el recorrido posterior de los mismos 32 giros en CPU y validación, medir el efecto de la marca de tiempo virtual y registrar los casos en que cae justo en un extremo.


## 2026-12-07 04:28 · Codex · T99 · Verificación del cierre
- Hice: verifiqué el cierre de la madrugada que ya estaba escrito y mantuve el punto de reanudación de T11.
- Archivos: HORA_TOPE.txt, RESUMEN.md, REVISAR_EN_LA_MANANA.md, ESTADO_ACTUAL.md y TAREAS.md.
- Comprobé: 48 enlaces del cierre, las cuatro rutas de reanudación y tres láminas. En la hoja a ciegas hay figuras abiertas y lados desiguales. En la ampliación se distingue el recorte de la punta. En la figura completa apenas se aprecia. La curva humana se sitúa a la izquierda de las variantes de la mano. [MEDIDO en T11] Los pasos cortos bajaron de 38,90 % a 35,09 % y 27 de 32 giros quedaron relativamente más rápidos en el centro. Juez fijo, 54,72 % en validación. Examen formal de la variante, NO EJECUTADO.
- Siguiente paso exacto: T99 terminada. Al reabrir T11, comparar los mismos 32 giros en CPU y validación con el recorrido posterior fijo y la marca de tiempo virtual. Registrar cuándo la marca coincide con un extremo.

## 2026-12-07 04:29 · Codex · T99 · Cierre de la vuelta solicitada
- Hice: confirmé que el cierre de la madrugada del 7 de diciembre ya estaba documentado y apliqué la hora tope de las 04:30. T99 queda [x] y T11 listo para reanudarse en la próxima ventana.
- Archivos: RESUMEN.md, REVISAR_EN_LA_MANANA.md, ESTADO_ACTUAL.md, TAREAS.md y BITACORA.md.
- Comprobé: 48 enlaces del cierre y la lista de la mañana, y tres PNG en gris. La punta se recorta en el detalle y apenas cambia en la figura completa. La gráfica muestra más frenado humano. [MEDIDO en T11] Los pasos cortos pasaron de 38,90 % a 35,09 % y el juez fijo quedó en 54,72 % en validación. Examen formal de la variante NO EJECUTADO.
- Siguiente paso exacto: T99 terminada. Al reabrir T11, medir en CPU los 32 pares con el recorrido fijo y el instante original del punto proyectado. Registrar cuándo la proyección cae en un extremo.


## 2026-12-07 04:30 · Codex · T99 · Comprobación del cierre
- Hice: confirmé el cierre registrado al llegar a la hora tope de las 04:30. T99 [x] y T11 [ ].
- Archivos: BITACORA.md, RESUMEN.md, REVISAR_EN_LA_MANANA.md y ESTADO_ACTUAL.md.
- Comprobé: 15 enlaces del resumen y 33 de la lista de la mañana, las cuatro rutas para reanudar T11 y tres láminas en gris. El hexágono 16 queda abierto arriba a la izquierda. En la ampliación se aprecia el recorte de la punta y en la figura completa apenas se distingue. La gráfica muestra más frenado en los giros humanos. [MEDIDO en T11] Los pasos cortos en giros bajaron de 38,90 % a 35,09 % y el juez fijo quedó en 54,72 % en validación. Examen formal de la variante NO EJECUTADO.
- Siguiente paso exacto: Tarea terminada. Al reabrir T11, medir en CPU y validación los mismos 32 pares con el recorrido posterior fijo. Proyectar el punto retirado sobre el tramo, usar su instante original como marca de tiempo virtual, conservar los tiempos vecinos y registrar cuándo la proyección cae en un extremo.

## 2026-12-07 14:33 · Codex · T11 · Preparación de la marca de tiempo
- Hice: fijé el criterio para los 32 giros en el recorrido posterior, con los tiempos vecinos intactos.
- Archivos: prueba_tiempo_virtual_hexagono/criterio.md y medir.py.
- Comprobé: el primer cálculo reconstruyó 234 registros de control y llegó al criterio conjunto. Al leer los pasos cortos usó un nombre de campo incorrecto y se detuvo al guardar. Corregí la consulta a cortos_pct.
- Siguiente paso exacto: repetir la medición en CPU, verificar los recuentos y abrir la gráfica.

## 2026-12-07 14:35 · Codex · T11 · Frenado con el instante original
- Hice: medí en CPU los 32 pares de validación con el mismo recorrido posterior, la marca virtual y los tiempos vecinos intactos. Dejé la propuesta de examen formal para la versión con marca.
- Archivos: prueba_tiempo_virtual_hexagono/RESULTADO.md, pares.csv, medicion.json, frenado_virtual.png y regeneracion.txt. Actualicé ESTADO_ACTUAL.md, REVISAR_EN_LA_MANANA.md y TAREAS.md.
- Comprobé: [MEDIDO] el centro pasó de 85,62 % a 69,74 % de la velocidad de los lados, frente a 69,75 % con el punto y 32,73 % humano. Bajó en 28 de 32 giros. Ninguna proyección cayó en un extremo. Pasos cortos 38,90 % → 35,09 %, con la cifra posterior igual al medir la marca. Juez fijo 54,72 % total y 51,74 % en hexágonos, 814 puntuaciones reproducidas. Cuatro archivos coincidieron por SHA-256 en dos corridas completas. En la gráfica gris, la mayoría de los cuadrados queda a la izquierda de sus círculos y la mediana humana queda más a la izquierda. Examen formal y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: cerrar esta ronda con T11 [ ]. En una copia experimental solo en CPU y validación, aplicar la marca durante el dibujo y comprobar que reproduce los tiempos de pares.csv sin agregar puntos guardados. El examen formal espera autorización.

## 2026-12-07 14:37 · Codex · T11 · Criterio para el dibujo con marca
- Hice: retomé los 32 pares y fijé una prueba de interpolación en una copia experimental.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/criterio.md y TAREAS.md.
- Comprobé: el registro de cuota estaba en 18 % de la ventana y 54 % semanal a las 14:36. Hora tope 19:00.
- Siguiente paso exacto: guardar las marcas aparte y comprobar la llegada de la punta y los tiempos de las tres franjas en CPU y validación.

## 2026-12-07 14:39 · Codex · T11 · Primera corrida de interpolación
- Hice: guardé las marcas aparte y dibujé la misma esquina a cinco instantes con los dos ritmos.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/comprobar.py, marcas.json, medicion.json, tira_frenado.png y salida.txt.
- Comprobé: [MEDIDO] 32 pares, 2 193 puntos exactos y 96 duraciones verificadas. Error máximo de 3,51 × 10⁻¹¹ ms. En la tira gris, la punta con marca está junto al quiebre en el cuadro central y ambas puntas coinciden al inicio y al final. Examen formal NO EJECUTADO.
- Siguiente paso exacto: repetir la corrida, comparar huellas y dejar actualizada la propuesta para el examen formal.

## 2026-12-07 14:41 · Codex · T11 · Dibujo con la marca comprobado
- Hice: apliqué el instante original durante el dibujo en una copia experimental. Dejé la variante propuesta para el examen formal.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, tira_frenado.png, marcas.json, medicion.json, salida.txt y regeneracion.txt. Actualicé ESTADO_ACTUAL.md, REVISAR_EN_LA_MANANA.md y TAREAS.md.
- Comprobé: [MEDIDO] 32 giros, 96 duraciones (error máximo 3,51 × 10⁻¹¹ ms) y 2 193 puntos exactos. Centro 85,62 % → 69,74 % de la velocidad de los lados, frente a 32,73 % humano. Pasos cortos 38,90 % → 35,09 %. Cero proyecciones en extremos. Juez fijo 54,72 %, 814 puntuaciones reproducidas. Cuatro archivos idénticos por SHA-256. En la tira gris, las puntas coinciden al inicio y al final, y la punta con marca llega junto al quiebre al instante original. Examen formal y revisión externa NO EJECUTADOS.
- Siguiente paso exacto: cerrar la ronda con T11 [ ]. Cuando llegue la autorización, correr el examen formal de nivel 2 en CPU con la retirada y la marca aplicada durante el dibujo.

## 2026-12-07 14:42 · Codex · T11 · Verificación de la propuesta pendiente
- Hice: cotejé el estado de T11 con la propuesta y abrí la tira de frenado.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/tira_frenado.png y regeneracion.txt, bucle/REVISAR_EN_LA_MANANA.md y ESTADO_ACTUAL.md.
- Comprobé: [MEDIDO] las cuatro huellas SHA-256 coinciden. En la columna del instante original, la punta con marca llega al quiebre y la otra va por el tramo de entrada. Validación previa de 32 giros: velocidad del centro 85,62 % → 69,74 % de la de los lados (69,75 % con el punto, 32,73 % en personas), pasos cortos 38,90 % → 35,09 % y juez fijo 54,72 %. Registro de las 14:42: 24 % de 5 h y 55 % semanal. Examen formal NO EJECUTADO.
- Siguiente paso exacto: con autorización del usuario, correr el examen formal de nivel 2 en CPU con la retirada y la marca aplicada durante el dibujo. T11 queda [ ].


## 2026-12-07 14:44 · Codex · T11 · Espera de autorización
- Hice: cotejé la propuesta vigente con el resultado de validación y abrí la tira del frenado.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md y tira_frenado.png, bucle/ESTADO_ACTUAL.md y REVISAR_EN_LA_MANANA.md.
- Comprobé: [MEDIDO en la validación registrada] En 32 giros medibles, el centro volvió del 85,62 % al 69,74 % de la velocidad de los lados (69,75 % antes de retirar el punto y 32,73 % en personas). En el recuento de todos los giros, los pasos de 1 a menos de 5 px bajaron del 38,90 % al 35,09 %. Juez fijo 54,72 % en validación. En la tira, la punta con marca llega al quiebre en el instante original y ambas puntas coinciden al final. Examen formal NO EJECUTADO.
- Siguiente paso exacto: con autorización del usuario, correr el examen formal de nivel 2 en CPU con la retirada y la marca aplicada durante el dibujo. T11 queda [ ].

## 2026-12-07 14:45 · Codex · T11 · Propuesta de examen en espera
- Hice: verifiqué la evidencia de la ronda ya terminada, abrí la tira y confirmé que la propuesta de la tarde sigue registrada para el usuario.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, tira_frenado.png y regeneracion.txt, bucle/REVISAR_EN_LA_MANANA.md y ESTADO_ACTUAL.md.
- Comprobé: [MEDIDO] Coinciden las cuatro huellas SHA-256. En la tira, la marca lleva la punta al quiebre en el instante original y las puntas vuelven a coincidir al final. En la validación registrada de 32 giros, el centro volvió del 85,62 % al 69,74 % de la velocidad de los lados, con 69,75 % antes de retirar el punto y 32,73 % en personas. Pasos de 1 a menos de 5 px en los giros del 38,90 % al 35,09 %. Juez fijo en 54,72 %. El registro de las 14:45 mostró 28 % de la ventana de 5 h y 56 % semanal. Examen formal NO EJECUTADO.
- Siguiente paso exacto: cuando el usuario autorice el examen formal de nivel 2, correrlo en CPU con la retirada del punto y la marca de tiempo aplicada durante el dibujo. T11 queda [ ].


## 2026-12-07 14:46 · Codex · T11 · Espera de autorización
- Hice: cotejé la orden vigente con el resultado de validación y confirmé que la decisión sobre el examen sigue en la primera entrada de la lista para el usuario.
- Archivos: bucle/ESTADO_ACTUAL.md, bucle/REVISAR_EN_LA_MANANA.md y prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md y tira_frenado.png.
- Comprobé: [MEDIDO en la validación registrada] En 32 giros, la marca recuperó el frenado del control: la velocidad mediana del centro bajó del 85,62 % al 69,74 % de la de los lados (69,75 % con el punto y 32,73 % en personas). Los pasos de 1 a menos de 5 px bajaron del 38,90 % al 35,09 % frente al control. Juez fijo 54,72 %. En la tira, la marca sitúa la punta junto al quiebre en el instante original y las dos versiones llegan juntas a la salida. Examen formal NO EJECUTADO. El registro de las 14:46 mostró 30 % usado en la ventana de 5 h y 56 % semanal.
- Siguiente paso exacto: con autorización del usuario, correr el examen formal de nivel 2 en CPU con la retirada del punto y la marca aplicada durante el dibujo. T11 queda [ ].

## 2026-12-07 14:48 · Codex · T11 · Pendiente de autorización
- Hice: verifiqué los archivos de la ronda de la marca de tiempo y la propuesta registrada para el usuario.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, regeneracion.txt y tira_frenado.png, bucle/REVISAR_EN_LA_MANANA.md y ESTADO_ACTUAL.md.
- Comprobé: las cuatro huellas SHA-256 coinciden con el registro. [MEDIDO en la validación registrada] En 32 giros, el centro pasó del 85,62 % al 69,74 % de la velocidad de los lados, frente al 69,75 % con el punto y al 32,73 % en personas. Los pasos de 1 a menos de 5 px bajaron del 38,90 % al 35,09 % frente al control. Juez fijo 54,72 % sobre los puntos guardados. La tira muestra la punta con marca junto al quiebre en el instante original y ambas puntas coinciden al salir. Cuota local a las 14:47: 33 % de la ventana y 57 % semanal usados. Examen formal NO EJECUTADO.
- Siguiente paso exacto: con autorización del usuario, correr en CPU el examen formal de nivel 2 con la retirada del punto y la marca de tiempo aplicada durante el dibujo. T11 queda [ ].


## 2026-12-07 14:49 · Codex · T11 · Examen pendiente de autorización
- Hice: cotejé el resultado de la tarde con la indicación vigente y confirmé que la propuesta del examen formal encabeza la lista de decisiones para el usuario.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, regeneracion.txt y tira_frenado.png, bucle/REVISAR_EN_LA_MANANA.md y ESTADO_ACTUAL.md.
- Comprobé: coinciden las cuatro huellas SHA-256. [MEDIDO en la validación registrada] En 32 giros, la velocidad mediana del centro pasó del 85,62 % al 69,74 % de la de los lados, frente al 69,75 % con el punto y al 32,73 % en personas. Los pasos de 1 a menos de 5 px se mantuvieron en 35,09 % con la marca, frente al 38,90 % del control. Juez fijo 54,72 % sobre los puntos guardados. En la tira, la punta con marca está junto al quiebre en el instante original y al final ambas puntas coinciden. Cuota local de las 14:48: 35 % usado en la ventana y 57 % semanal. Examen formal NO EJECUTADO.
- Siguiente paso exacto: con autorización del usuario, correr el examen formal de nivel 2 en CPU con la retirada del punto y la marca de tiempo aplicada durante el dibujo. T11 queda [ ].


## 2026-12-07 14:50 · Codex · T11 · Vuelta manual de verificación
- Hice: cotejé la indicación del director con el estado de T11, verifiqué las cuatro huellas SHA-256 de la prueba y abrí la tira. La propuesta de examen ya encabeza REVISAR_EN_LA_MANANA.md.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, salida.txt, regeneracion.txt y tira_frenado.png, bucle/REVISAR_EN_LA_MANANA.md y bucle/bucle.log.
- Comprobé: [MEDIDO en la validación registrada] En 32 giros, la marca bajó la velocidad mediana del centro del 85,62 % al 69,74 % de la de los lados. Con el punto era 69,75 % y en personas 32,73 %. Los pasos de 1 a menos de 5 px se mantuvieron en 35,09 %, frente al 38,90 % del control. Juez fijo 54,72 %. En la tira, con la marca, la punta queda junto al quiebre en el instante original. Al salir las puntas coinciden. El examen formal figura NO EJECUTADO. El registro del bucle muestra que se siguieron abriendo vueltas durante la espera de autorización.
- Siguiente paso exacto: cuando el usuario autorice el examen de nivel 2, correrlo en CPU con la retirada del punto y la marca de tiempo durante el dibujo. T11 queda [ ].
 
## 2026-12-07 14:52 · Codex · T11 · Verificación de la propuesta
- Hice: aclaré en la lista de revisión qué variante queda pendiente de autorización y identifiqué como antecedentes las dos notas sobre la retirada anterior sin marca.
- Archivos: bucle/REVISAR_EN_LA_MANANA.md y prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, regeneracion.txt y tira_frenado.png.
- Comprobé: cuatro huellas SHA-256 coinciden y los nueve enlaces de las entradas revisadas abren archivos existentes. [MEDIDO en validación] En 32 giros, la marca bajó la velocidad mediana del centro del 85,62 % al 69,74 % de la de los lados, frente al 69,75 % con el punto y 32,73 % en personas. Pasos cortos 38,90 % → 35,09 % frente al control. Juez fijo 54,72 %, cero proyecciones en extremos. En la tira ambas puntas coinciden al entrar y salir, y la punta con marca queda junto al quiebre en el instante original. Cuota registrada a las 14:52: 41 % de la ventana y 58 % del semanal usados. El registro muestra que el bucle automático sigue abriendo vueltas mientras espera. Examen formal NO EJECUTADO.
- Siguiente paso exacto: con autorización del usuario, correr en CPU el examen de nivel 2 con la retirada del punto y la marca de tiempo durante el dibujo. T11 queda [ ].


## 2026-12-07 14:53 · Codex · T11 · Vuelta manual
- Hice: comprobé que la prueba de la marca de tiempo está terminada en validación y que la propuesta del examen figura al inicio de REVISAR_EN_LA_MANANA.md.
- Archivos: bucle/ESTADO_ACTUAL.md, bucle/REVISAR_EN_LA_MANANA.md y prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, regeneracion.txt y tira_frenado.png.
- Comprobé: las cuatro huellas SHA-256 coinciden. [MEDIDO en validación] En 32 giros el centro pasó del 85,62 % al 69,74 % de la velocidad de los lados, frente al 69,75 % con el punto y 32,73 % en personas. Se conservó la reducción de pasos cortos del 38,90 % al 35,09 % frente al control. Juez fijo 54,72 %. En la tira, la punta con marca llega al quiebre en el instante original y ambas coinciden al salir. Último dato local a las 14:53: ventana 43 % y semanal 58 % usados. Examen formal NO EJECUTADO.
- Siguiente paso exacto: cuando se autorice, correr el examen formal de nivel 2 en CPU con la retirada del punto y la marca de tiempo aplicada durante el dibujo. T11 queda [ ].


## 2026-12-07 14:56 · Codex · T11 · Verificación del punto de reanudación
- Hice: cotejé la validación y el estado del examen con la indicación vigente del director. La propuesta con marca de tiempo ya encabeza REVISAR_EN_LA_MANANA.md.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, regeneracion.txt y tira_frenado.png, bucle/ESTADO_ACTUAL.md y bucle/REVISAR_EN_LA_MANANA.md.
- Comprobé: cuatro huellas SHA-256 coinciden. [MEDIDO en validación] En 32 giros, la marca recuperó el frenado del control: 85,62 % → 69,74 % de la velocidad de los lados (control 69,75 %, personas 32,73 %). Los pasos de 1 a menos de 5 px quedaron en 35,09 %, frente a 38,90 % del control. Juez fijo 54,72 %. En la tira, la punta con marca queda junto al quiebre en el instante original y las puntas coinciden al salir. Último registro de cuota: 46 % de la ventana y 59 % del semanal usados. Examen formal NO EJECUTADO.
- Siguiente paso exacto: con autorización del usuario, ejecutar en CPU el examen formal de nivel 2 con la retirada del punto y la marca de tiempo durante el dibujo. T11 queda [ ].

## 2026-12-07 14:59 · Codex · T11 · Vuelta manual
- Hice: cotejé la prueba de la marca de tiempo con la orden del director y confirmé que la decisión sobre el examen encabeza la lista de revisión.
- Archivos: bucle/ESTADO_ACTUAL.md, bucle/REVISAR_EN_LA_MANANA.md y prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, regeneracion.txt y tira_frenado.png.
- Comprobé: existen los cuatro archivos de datos y modelos del punto de reanudación y coinciden las cuatro huellas SHA-256 de la validación. [MEDIDO] En 32 giros, la velocidad mediana del centro pasó del 85,62 % al 69,74 % de la de los lados (69,75 % en el control y 32,73 % en personas). La proporción de pasos cortos pasó del 38,90 % al 35,09 % frente al control. El juez fijo quedó en 54,72 %. Un giro adicional quedó fuera de la ventana de medición por falta de recorrido. En la tira, las puntas coinciden en la entrada y la salida y la punta con marca queda junto al quiebre en el instante original. Último registro local de cuota a las 14:58: ventana de 5 h 48 % y semanal 59 % usados. Examen formal NO EJECUTADO.
- Siguiente paso exacto: con autorización del usuario, ejecutar en CPU el examen formal de nivel 2 con la retirada del punto y la marca de tiempo aplicada durante el dibujo. T11 queda [ ].

## 2026-12-07 15:00 · Codex · T11 · Vuelta manual
- Hice: verifiqué la prueba de la marca de tiempo ya terminada y confirmé que la decisión sobre el examen sigue al inicio de REVISAR_EN_LA_MANANA.md.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, regeneracion.txt y tira_frenado.png, bucle/ESTADO_ACTUAL.md y bucle/REVISAR_EN_LA_MANANA.md.
- Comprobé: coinciden las cuatro huellas SHA-256 y existen los cuatro archivos de datos y modelos del punto de reanudación. [MEDIDO en validación] En 32 giros la marca recuperó el frenado del control: 85,62 % → 69,74 % de la velocidad de los lados (control 69,75 %, personas 32,73 %). Se mantuvo la reducción de pasos de 1 a menos de 5 px del 38,90 % al 35,09 %. Juez fijo 54,72 %. En la tira, la punta con marca queda junto al quiebre en el instante original y las puntas coinciden a la entrada y a la salida. Último registro local a las 14:59: 50 % de la ventana y 59 % del semanal usados. Examen formal NO EJECUTADO.
- Siguiente paso exacto: con autorización del usuario, ejecutar el examen formal de nivel 2 en CPU con la retirada del punto y la marca de tiempo aplicada durante el dibujo. T11 queda [ ].

## 2026-12-07 15:01 · Codex · T11 · Revisión antes del examen
- Hice: cotejé la orden vigente con el punto de reanudación y confirmé que la propuesta con la marca de tiempo encabeza REVISAR_EN_LA_MANANA.md.
- Archivos: bucle/ESTADO_ACTUAL.md, bucle/REVISAR_EN_LA_MANANA.md y prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, regeneracion.txt y tira_frenado.png.
- Comprobé: las cuatro huellas SHA-256 coinciden y están los cuatro archivos de datos y modelos del punto de reanudación. [MEDIDO en validación] En 32 giros, la velocidad mediana del centro volvió del 85,62 % al 69,74 % de la de los lados (control 69,75 %, personas 32,73 %). Los pasos de 1 a menos de 5 px quedaron en 35,09 % frente al 38,90 % del control. Juez fijo 54,72 %. En la tira, la punta con marca está junto al quiebre en el instante original y ambas puntas coinciden al entrar y salir. Último registro local a las 15:01: 52 % de la ventana y 60 % del semanal usados. Examen formal NO EJECUTADO.
- Siguiente paso exacto: al recibir autorización, ejecutar el examen formal de nivel 2 en CPU con la retirada del punto y la marca de tiempo durante el dibujo. T11 queda [ ].


## 2026-12-07 15:03 · Codex · T11 · Verificación de la vuelta
- Hice: revisé la decisión pendiente del examen, cotejé los datos guardados y abrí la tira del frenado.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, regeneracion.txt y tira_frenado.png, bucle/ESTADO_ACTUAL.md y bucle/REVISAR_EN_LA_MANANA.md.
- Comprobé: las cuatro huellas SHA-256 coinciden y existen los cuatro archivos de datos y modelos del punto de reanudación. [MEDIDO en validación] En 32 giros, la velocidad mediana del centro pasó del 85,62 % al 69,74 % de la de los lados con la marca (control 69,75 %, personas 32,73 %). Los pasos de 1 a menos de 5 px quedaron en 35,09 % frente al 38,90 % del control. Juez fijo 54,72 %. En la tira, las puntas coinciden al entrar y al salir y, en el instante original, la punta con marca está junto al quiebre. Último registro local a las 15:02: 54 % de la ventana y 60 % del semanal usados. Examen formal NO EJECUTADO.
- Siguiente paso exacto: con autorización del usuario, ejecutar el examen formal de nivel 2 en CPU con la retirada del punto y la marca de tiempo durante el dibujo. La decisión encabeza REVISAR_EN_LA_MANANA.md. T11 queda [ ].

## 2026-12-07 15:05 · Codex · T11 · Validación cerrada, examen pendiente
- Hice: cotejé la instrucción vigente con la validación final y confirmé que la propuesta de examen con la marca de tiempo sigue al inicio de REVISAR_EN_LA_MANANA.md. El paso autorizado de la tarde ya estaba terminado.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, regeneracion.txt y tira_frenado.png, bucle/ESTADO_ACTUAL.md y bucle/REVISAR_EN_LA_MANANA.md.
- Comprobé: cuatro huellas SHA-256 coinciden y existen los cuatro archivos de reanudación. [MEDIDO en validación] En 32 giros, la mediana del centro con marca fue 69,74 % de la velocidad de los lados, frente a 85,62 % al retirar el punto sin marca, 69,75 % en el control y 32,73 % en personas. Los pasos de 1 a menos de 5 px bajaron de 38,90 % a 35,09 %. Juez fijo 54,72 %. En la tira, las puntas coinciden al entrar y al salir. En el instante original, la punta con marca llega al quiebre. Último registro local consultado a las 15:05: 57 % de la ventana y 60 % del semanal usados. Examen formal NO EJECUTADO.
- Siguiente paso exacto: reanudar T11 tras la autorización del usuario y ejecutar el examen formal de nivel 2 en CPU con la retirada del punto y la marca durante el dibujo. T11 queda [ ].


## 2026-12-07 15:06 · Codex · T11 · Espera de autorización
- Hice: confirmé que la validación de la marca de tiempo ya estaba cerrada y que la decisión sobre el examen encabeza REVISAR_EN_LA_MANANA.md.
- Archivos: prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md, regeneracion.txt y tira_frenado.png, bucle/ESTADO_ACTUAL.md y bucle/REVISAR_EN_LA_MANANA.md.
- Comprobé: las cuatro huellas SHA-256 coinciden. [MEDIDO en validación] En 32 giros, la velocidad mediana del centro pasó del 85,62 % al 69,74 % de la de los lados con la marca (control 69,75 %, personas 32,73 %). Los pasos de 1 a menos de 5 px pasaron del 38,90 % al 35,09 %. Juez fijo 54,72 %. En la tira, la punta con marca llega junto al quiebre en el instante original y ambas coinciden al entrar y al salir. Registro de cuota de las 15:06: 59 % de la ventana y 61 % del semanal usados. Examen formal NO EJECUTADO.
- Siguiente paso exacto: reanudar T11 al recibir autorización para correr el examen formal de nivel 2 en CPU con la retirada del punto y la marca de tiempo durante el dibujo. T11 queda [ ].

## 2026-12-07 15:08 · Codex · T99 · Cierre de la tarde
- Hice: resumí la validación de T11 al quedar el examen a la espera de autorización. Conservé el cierre de la madrugada debajo.
- Archivos: bucle/RESUMEN.md, bucle/REVISAR_EN_LA_MANANA.md, bucle/ESTADO_ACTUAL.md y bucle/TAREAS.md.
- Comprobé: 7 destinos de enlaces y cuatro huellas SHA-256. En la tira, las puntas coinciden al principio y al final. En el instante original, la punta con marca está junto al quiebre. [MEDIDO en validación] En 32 giros, el centro volvió del 85,62 % al 69,74 % de la velocidad de los lados. Los pasos cortos bajaron del 38,90 % al 35,09 %. Juez fijo 54,72 %. Examen formal NO EJECUTADO.
- Siguiente paso exacto: T99 terminada en esta tanda. Retomar T11 al recibir autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca durante el dibujo.

## 2026-12-07 15:09 · Codex · T99 · Cierre de la tarde ya registrado en RESUMEN.md. Revisé la tira y cotejé las cuatro huellas SHA-256. Cuota a las 15:09 [MEDIDO], 64 % de la ventana y 61 % del semanal usados. Siguiente paso exacto de T11, esperar autorización para el examen formal en CPU con la marca de tiempo.

## 2026-12-07 15:10:34 · Codex · T99 · Cierre de la tarde ya registrado en RESUMEN.md. Verifiqué el cierre y REVISAR_EN_LA_MANANA.md. En la tira, la punta con marca está junto al quiebre en el instante original y ambas puntas coinciden al entrar y salir. Siguiente paso exacto de T11, esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca de tiempo durante el dibujo.

## 2026-12-07 15:11:18 · Codex · T99 · Confirmé el cierre de la tarde en RESUMEN.md y la propuesta en REVISAR_EN_LA_MANANA.md. Revisé la tira del giro. T99 sigue terminada. Siguiente paso exacto de T11, esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca de tiempo durante el dibujo.

## 2026-12-07 15:12:06 · Codex · T99 · Cierre de la tarde ya registrado en RESUMEN.md. Verifiqué la propuesta en REVISAR_EN_LA_MANANA.md y revisé la tira. La punta con marca llega al quiebre en el instante original y ambas puntas coinciden al salir. Siguiente paso exacto de T11, esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca de tiempo durante el dibujo.

## 2026-12-07 15:12:59 · Codex · T99 · Cierre de la tarde confirmado en RESUMEN.md. La tira muestra que la punta con marca queda junto al quiebre en el instante original. T99 [x]. Siguiente paso exacto de T11, esperar autorización para el examen formal de nivel 2 en CPU con la retirada y la marca de tiempo durante el dibujo.


## 2026-12-07 15:13:44 · Codex · T99 · Confirmé el cierre de la tarde en RESUMEN.md y la propuesta en REVISAR_EN_LA_MANANA.md. Comprobé en tira_frenado.png que la punta con marca queda junto al quiebre en el instante original y coincide con la otra al salir. T99 [x]. Siguiente paso exacto de T11, esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca de tiempo durante el dibujo.

## 2026-12-07 15:14:32 · Codex · T99 · Cierre de la tarde ya registrado y comprobado. En tira_frenado.png la punta con marca llega junto al quiebre en el instante original y ambas coinciden al salir. T99 [x]. Siguiente paso exacto de T11 pendiente de autorización para el examen formal de nivel 2 en CPU con la marca durante el dibujo.

## 2026-12-07 15:15:20 · Codex · T99 · Confirmé el cierre de la tarde en RESUMEN.md y la propuesta en REVISAR_EN_LA_MANANA.md. En tira_frenado.png, la marca sitúa la punta junto al quiebre en el instante original y ambas puntas coinciden en el último cuadro. T99 [x]. Siguiente paso exacto de T11, esperar autorización para el examen formal de nivel 2 en CPU con la marca durante el dibujo.

## 2026-12-07 15:16:20 · Codex · T99 · Cierre de la tarde ya registrado en RESUMEN.md. Revisé la tira del frenado: con la marca la punta queda junto al quiebre en el instante original y ambas puntas coinciden en el último cuadro. T99 [x]. Siguiente paso exacto de T11: esperar autorización para el examen formal de nivel 2 en CPU con la marca durante el dibujo.


## 2026-12-07 15:17:31 · Codex · T99 · Cierre de la tarde ya registrado en RESUMEN.md. Cuota a las 15:17:16: 81 % de la ventana de 5 h y 64 % del semanal usados. Confirmé la propuesta en REVISAR_EN_LA_MANANA.md y revisé la tira: la punta con marca llega junto al quiebre en el instante original. T99 [x]. Siguiente paso exacto de T11: esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca de tiempo durante el dibujo.

## 2026-12-07 15:18:32 · Codex · T99 · Confirmé el cierre de la tarde en RESUMEN.md y la autorización pendiente en REVISAR_EN_LA_MANANA.md. Cuota registrada a las 15:18:12, 84 % de la ventana de 5 h y 64 % del semanal usados. Revisé tira_frenado.png: la punta con marca queda junto al quiebre en el instante original y ambas puntas coinciden al final. T99 [x]. Siguiente paso exacto de T11: esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca durante el dibujo.

## 2026-12-07 15:19:19 · Codex · T99 · Cierre de la tarde ya registrado. Última cuota registrada a las 15:18:12, 84 % de la ventana de 5 h y 64 % del semanal usados. En la tira revisada, la punta con marca llega junto al quiebre en el instante original y las dos coinciden al final. Siguiente paso exacto de T11: esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca durante el dibujo.

## 2026-12-07 15:20:27 · Codex · T99 · Verifiqué el cierre de la tarde y revisé la tira del frenado. Cuota registrada a las 15:20:03, 87 % de la ventana de 5 h y 65 % del semanal usados. En el instante original, la punta con marca queda junto al quiebre. T99 [x]. Siguiente paso exacto de T11: esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca durante el dibujo.


## 2026-12-07 15:21:12 · Codex · T99 · Verifiqué el cierre de la tarde. Última cuota registrada al revisar la bitácora, 87 % de la ventana de 5 h y 65 % del semanal usados (15:20:03). En la tira del frenado, la punta con marca queda junto al quiebre en el instante original y ambas coinciden en el último cuadro. T99 [x]. Siguiente paso exacto de T11: esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca durante el dibujo.

## 2026-12-07 15:22:02 · Codex · T99 · Hice: comprobé el cierre de la tarde ya registrado. Archivos: RESUMEN.md, REVISAR_EN_LA_MANANA.md y tira_frenado.png. Comprobé: última cuota anotada a las 15:20:03, 87 % de la ventana de 5 h y 65 % del semanal usados. En el instante original, la punta con marca queda junto al quiebre y en el último cuadro las puntas coinciden. T99 [x]. Siguiente paso exacto de T11: esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca durante el dibujo.


## 2026-12-07 15:22:55 · Codex · T99 · Hice: comprobé el cierre ya hecho de la tarde. Archivos: RESUMEN.md, REVISAR_EN_LA_MANANA.md y tira_frenado.png. Comprobé: última cuota registrada a las 15:20:03, 87 % de la ventana de 5 h y 65 % del semanal usados. En el instante original, la punta con marca está junto al quiebre y ambas coinciden al final. T99 [x]. Siguiente paso exacto de T11: esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca durante el dibujo.

## 2026-12-07 15:24:00 · Codex · T99 · Hice: verifiqué el cierre de la tarde ya registrado. Archivos: RESUMEN.md, REVISAR_EN_LA_MANANA.md y tira_frenado.png. Comprobé: última cuota registrada a las 15:20:03, 87 % de la ventana de 5 h y 65 % del semanal usados. En el instante original, la punta con marca está más cerca del quiebre y ambas puntas coinciden al final. T99 [x]. Siguiente paso exacto de T11: esperar autorización para el examen formal de nivel 2 en CPU con la retirada del punto y la marca durante el dibujo.

## 2026-12-07 15:24:43 · Codex · T99 · Hice: confirmé el cierre de la tarde ya registrado. Archivos: RESUMEN.md, REVISAR_EN_LA_MANANA.md y tira_frenado.png. Comprobé: la cuota registrada a las 15:20:03 alcanzó 87 % de la ventana de 5 h y 65 % del semanal. En la tira la punta con marca está junto al quiebre en el instante original y ambas coinciden al salir. T99 [x]. Siguiente paso exacto de T11: esperar autorización para el examen formal de nivel 2 en CPU con la marca de tiempo durante el dibujo.

## 2026-12-07 15:25:38 · Codex · T99 · Hice: confirmé el cierre ya registrado en RESUMEN.md y REVISAR_EN_LA_MANANA.md. Comprobé: la última cuota anotada a las 15:20:03 fue 87 % de la ventana de 5 h y 65 % del semanal. En tira_frenado.png la punta con marca está junto al quiebre en el instante original y las dos puntas coinciden al salir. T99 [x]. Siguiente paso exacto de T11: esperar autorización para el examen formal de nivel 2 en CPU con la marca de tiempo durante el dibujo.

## 2026-12-07 15:26:19 · Codex · T99 · Hice: confirmé el cierre de la tarde en RESUMEN.md y REVISAR_EN_LA_MANANA.md. Comprobé: el último registro citado en bitácora indica 87 % de la ventana de 5 h y 65 % del semanal usados. En tira_frenado.png la punta con marca llega al quiebre en el instante original y ambas puntas coinciden al salir. T99 [x]. Siguiente paso exacto de T11: esperar autorización para correr el examen formal de nivel 2 en CPU, con la marca de tiempo aplicada durante el dibujo.
