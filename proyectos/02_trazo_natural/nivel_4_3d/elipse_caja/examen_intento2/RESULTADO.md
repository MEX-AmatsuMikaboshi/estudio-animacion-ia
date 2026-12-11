# T15 · Intento 2 del examen (la elipse y la caja): FALLIDO

Claude, 2026-11-28 16:58–18:20 (reloj de la PC). Criterio fijo en `../criterio.md` (no se bajó). Nada está aprobado: es propuesta para el usuario. Todo en el procesador; **no se usó la gráfica**.

## Qué cambió contra el intento 1

1. **Planeador v2** (`../comun.py`, `usar_planeador_v2()`; no toca `herramientas/trazo_espacio3d.py`):
   - Cada media vuelta de la elipse de construcción tiene su propio tamaño (en x y en y) y su propio centro. Las cifras están en `comun.V2` y se calibraron para que la mano caiga donde caen los diseñadores [MEDIDO, `../medir_elipses_sueltas.py --v2` → `../elipses_sueltas_v2.json`]: el tamaño entre vueltas cambia **9,5 %** (diseñadores 9,1 %; intento 1: 1,7 %) y el centro se corre **5,0 %** (diseñadores 4,1 %; intento 1: 0,5 %). Solo son 9 elipses medidas.
   - La cruz de cada cara de la caja se pone "a ojo": corrida ±4 % y girada ±2° [DECISIÓN DE DISEÑO].
   - El 15 % de los tramos del contorno se repasan [DECISIÓN DE DISEÑO; OpenSketch da 38 % de trazos encimados, `habitos_opensketch.md` §5, pero ese número no separa los repasos de lo demás].
2. **Hoja a ciegas justa**: la mano y los diseñadores se recortan con la misma regla (zona cuadrada del 35–60 % del dibujo, trazos con ≥ 70 % de sus puntos dentro, ≥ 6 trazos) [DECISIÓN DE DISEÑO].
3. Se probó si el juez ganaba por **cómo graba la tableta** (ver abajo).

Comando: `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/examen_intento2.py` (72 s). Misma semilla 1515, misma mano v13 c2 y mismas semillas de mano que el intento 1.

## Resultados (`examen.json`, `salida_examen.txt`)

| Prueba | Intento 1 | Intento 2 | Meta | Estado |
|---|---|---|---|---|
| 1 · Forma (media / peor dibujo) | 0,31 % / 0,49 % | **0,83 % / 2,55 %** | ≤ 2 % / ≤ 5 % | APROBADA |
| 2a · Aristas | 0,32° | **0,29°** | ≤ 2° | APROBADA |
| 2b · Puntos de fuga | 100 % ≤ 5° | **100 %** (peor 1,2°) | ≥ 90 % | APROBADA |
| 2c · Abertura de elipses | 100 % ± 5° | **100 %** (peor 0,38°) | ≥ 90 % | APROBADA |
| 3 · Naturalidad contra diseñadores | 87,5 | **86,8** (elipses 86,3; cajas 85,8; un diseñador del control: 85,9) | ≥ 80 | APROBADA |
| 4 · Juez en CPU, 4 épocas | 81,4 % (3 épocas) | **85,3 %** sin grabar (humanos 82,4 %, mano 88,3 %; `../juez_cpu_intento2_sin_grabar.json`) y **90,6 %** con la mano "grabada como tableta" (`../juez_cpu_intento2_grabar.json`) | ≤ 60 % | FALLIDA |
| 5 · Hoja a ciegas | Claude 24/24 | **Claude 23/23** (`apuesta_claude.json` antes de abrir `clave.json`) | azar | FALLIDA |

La forma empeoró (era de esperarse: las vueltas sueltas se alejan de la elipse exacta), pero sigue lejos del tope.

## El juez y la grabación de la tableta

- [MEDIDO, `../medir_tableta.py`] La tableta de OpenSketch repite la hora en el 26 % de los puntos de la referencia (en el control, 44 %) y casi siempre moviéndose: entrega varias muestras juntas con la misma hora. Los pasos más comunes son de 4, 5, 8 y 10 ms.
- `comun.Tableta` "graba" cada trazo de la mano con los instantes de un trazo de diseñador de duración parecida. La forma no cambia: desvío ≤ 0,1 % (`../diagnostico_tableta.json`).
- Jueces en CPU (`../juez_cpu.py`), con el mismo planeador del intento 1:
  - Con la mano grabada y 5 min: **55,0 %**. Ese juez solo alcanzó 2 épocas y quedó a medio entrenar.
  - Sin grabar y quitando los puntos de hora repetida en los dos lados, a 4 épocas: **79,6 %**. Los repetidos solos no son la pista.
- Juez del intento 2, con planeador v2 y mano grabada, a **4 épocas: 90,6 %** (humanos 84,8 %, mano 96,6 %). **El 55 % era un juez a medio entrenar, no un acierto.** Por eso ahora se comparan los jueces con el mismo número de épocas (`--epocas 4`).
- **Por qué empeora al grabar** [MEDIDO, `../diagnostico_tableta.json`, "giro_entre_pasos"]: la mano da un punto cada ~10 ms y la tableta cada ~4. Al rellenar, los puntos nuevos caen en línea recta entre dos puntos de la mano. Resultado: el 69 % de los pasos de la mano grabada no gira nada (< 0,5°), contra el 25 % de los diseñadores y el 16 % de la mano sin grabar. **Rellenar inventa una pista nueva.** Los detalles finos de 4 ms (el temblor de la mano entre muestra y muestra) los tiene que **producir la mano**, no se pueden agregar después grabando.

- El planeador v2 tampoco engaña al juez: sin grabar y a 4 épocas da 85,3 %, contra 79,6 % de la mano del intento 1 (ese juez también quitaba los repetidos, así que la comparación no es exacta). El juez mira cada trazo por separado y le importa poco qué tan sueltas son las vueltas. Lo que lo delata está **dentro del trazo**.

## Qué se ve en la hoja a ciegas (`hoja_a_ciegas.png`, mirada antes de la clave)

- Los recortes de diseñador traen **muchas pasadas encimadas** de la misma línea (líneas "peludas": 4, 14, 16, 23) y construcción cruzando por todos lados.
- Los recortes de la mano traen **una sola pasada limpia** de contorno, casi siempre del mismo grueso. La construcción casi no entra en el recorte porque es larga y se sale de la zona.
- Parte de la diferencia sigue siendo de contenido: los diseñadores dibujan objetos complejos (batidora, casco…) y la mano solo una caja o una elipse.
- En la hoja completa de la mano (`examen_hoja_mano.png`) la construcción **ya parece de boceto**: vueltas que se abren y se corren, y cruces chuecas. El contorno todavía sale demasiado limpio.

## Qué sigue (intento 3)

1. **Una mano que dé puntos al ritmo de la tableta**: continuar la v13 con los trazos de diseñador **sin remuestrear** (cada ~4 ms, con sus repetidos), para que el temblor fino salga de la mano. Hace falta entrenar. La GPU está en pausa por los picos de 215 W (pregunta en `REVISAR_EN_LA_MANANA.md`); en CPU se puede intentar una corrida corta.
2. **Repasos medidos y no supuestos**: medir en OpenSketch cuántas veces se pasa un diseñador sobre la misma línea de contorno (no solo "trazos encimados") y copiar esa cantidad. El 15 % de hoy se queda corto a simple vista.
3. Mantener el juez a 4 épocas fijas y la hoja a ciegas con el mismo recorte.
