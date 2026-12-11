# T16 · La pelota con su cruz

**Cierre [!], intento 3 de Codex.** En CPU, la comparación principal encontró tramos humanos más largos que los de la mano. El filtro estricto y el de bordes más circulares quedaron por debajo del mínimo de bocetos. Desarrollo y nuevo examen NO EJECUTADOS. El último examen completo quedó FALLIDO en el intento 2. Sigue T17. [Diagnóstico, gráfica y comandos del intento 3](examen_intento3/RESULTADO.md).

**Actualización, intento 2 de Codex.** El meridiano pasó de 26/30 a 29/30 dentro de 5°, el ecuador llegó a 29/30 y el eje a 30/30. Naturalidad 84,9. Intento FALLIDO por el juez (84,5 % de acierto) y la lectura a ciegas (20/24). [Resultado, imágenes y comandos del intento 2](examen_intento2/RESULTADO.md).

Claude, 2026-11-28 18:56–19:15 (reloj de la PC). Criterio fijo antes de ver resultados: `criterio.md`. **Nada está aprobado: es propuesta para el usuario.**

## Qué se hizo en el intento 1

La IA ya no calca una pelota: la **construye**. Le damos una pelota en 3D con su giro (hacia dónde mira), el programa calcula dónde cae en el papel la silueta, el ecuador, el meridiano y el eje (la cruz del atari), el planeador las ordena como un diseñador (primero lo suave, luego el contorno firme) y la mano v15 c3 las dibuja. Para otra vista, solo se gira la construcción.

- 30 pelotas en el examen: 6 mirando a la izquierda, 6 a la derecha, 6 arriba, 6 abajo y 6 en diagonal, de varios tamaños (semilla 1616).
- **El GIF** `pelota_volteando.gif`: la pelota gira de −60° a 60° y regresa; **cada cuadro es un dibujo nuevo** de la mano, hecho desde la construcción girada (no se reusa nada). La tira `tira_pelota.png` muestra los 9 cuadros de ida, abajo con la guía gris.

## Las cinco pruebas

| Prueba | Resultado | Meta | Estado |
|---|---|---|---|
| 1 · Forma (distancia a la línea exacta) | media 0,50 %, peor 0,76 % | ≤ 2 % y ≤ 5 % | APROBADA |
| 2a · Ecuador → pitch | 93 % de pelotas a ≤ 5° (media 2,1°, peor 7,7°) | ≥ 90 % | APROBADA |
| 2b · Meridiano → yaw | **87 %** a ≤ 5° (media 2,4°, peor 8,3°) | ≥ 90 % | **FALLIDA** (4 de 30 fuera) |
| 2c · Eje | 100 % a ≤ 5° (media 0,15°) | ≥ 90 % | APROBADA |
| 3 · Naturalidad contra diseñadores | **84,5** (persona del control: 85,9) | ≥ 80 | APROBADA |
| 4 · Juez reentrenado (CPU, 4 épocas) | **84,1 %** (humanos 77,1 %, mano 91,1 %; en T15 fue 87,0 %) | ≤ 60 % | **FALLIDA** |
| 5 · Hoja a ciegas | Claude 24/24 (por el contenido) | azar | **FALLIDA** |

**Intento 1: FALLIDO** (2b, 4 y 5).

Todo [MEDIDO] con `examen.py` (salida en `examen/examen.json` y `salida_examen.txt`) y `juez_pelota.py` (`juez_cpu_pelota.json`).

## Lo que se ve (mi ojo, `examen/examen_hoja_mano.png` y `tira_pelota.png`)

- **Lo bueno:** la cruz gira de verdad. El eje cae casi exacto (0,15°), la forma está a medio por ciento, y en el GIF se ve la pelota voltear sin haber dibujado ninguna vista antes.
- **Lo flojo:**
  1. **Las elipses de construcción hacen "esquinas"** (pelotas 4, 16, 22 y el cuadro yaw +45°): la mano une tramos con quiebres en vez de curvas.
  2. **La silueta firme sale como un serrucho oscuro**: muchos tramos cortos y repasos encimados. Se ve "peluda", no como una línea segura.
  3. **El ecuador a veces sale mucho más chico** que la guía (cuadro yaw 0° de la tira): las vueltas "sueltas" del planeador v2 se cierran de más.
  4. **No se sabe hacia dónde mira la pelota**: la cruz se dibuja entera, por delante y por detrás, con el mismo trazo. Una persona marca más la mitad de enfrente. Con solo la cruz completa, mirar a la izquierda y a la derecha dan el mismo dibujo en espejo.
- **Hoja a ciegas (24/24):** la gané por el contenido, no por el trazo. Con la regla de recorte de T15, de la pelota solo cabe un arco de la silueta (la construcción no queda ≥ 70 % dentro de la zona), y los diseñadores traen objetos con aristas. Esta prueba, así como está, no mide la naturalidad para la pelota: hay que cambiar el recorte (por ejemplo, el dibujo entero contra elipses o esferas de diseñadores). Mi apuesta está en `examen/apuesta_claude.json`.

## Por qué falla 2b (hipótesis para el intento 2)

Los 4 meridianos fuera de la meta tienen aberturas de 31° a 51°, y en esas el error sale de ±6° a 8°. Todos se dibujaron en **un solo trazo** de 1 a 3 vueltas sueltas. El planeador v2 cambia el tamaño de cada media vuelta en x y en y por separado (correlación 0,6), así que también cambia **la proporción** de la elipse; a 45° de abertura, un 10 % de cambio en la proporción mueve la abertura unos 6° [CÁLCULO]. Las cifras de soltura se calibraron midiendo el tamaño y el centro de las vueltas de los diseñadores (`elipse_caja/elipses_sueltas.json`), **pero no su proporción**.

Experimento que la puede descartar: medir en OpenSketch cuánto cambia la proporción (eje menor / mayor) entre vueltas de una misma elipse de construcción. Si los diseñadores la mantienen más fija que nuestro planeador, se hace que x e y crezcan juntos (más correlación) y se repite el examen con las mismas semillas. Si no, la causa es otra (la mano).

## Archivos

- `criterio.md` · `pelota_comun.py` (escenas, dibujar, medir la cruz) · `examen.py` · `juez_pelota.py` · `gif.py`
- `examen/`: `examen.json`, `examen_hoja.png` (con guía), `examen_hoja_mano.png`, `hoja_a_ciegas.png`, `hoja_rotulada.png`, `clave.json`, `apuesta_claude.json`
- `pelota_volteando.gif`, `tira_pelota.png`, `gif.json` (forma de cada cuadro: 0,35–0,74 %)
- `juez_cpu_pelota.json/.pt`, `trazos_mano_juez_pelota.npz`

Comandos (desde `proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/`):
`python -I ../../nivel_2_figuras/cpu.py ../pelota/examen.py` · `... ../pelota/juez_pelota.py` · `... ../pelota/gif.py`
