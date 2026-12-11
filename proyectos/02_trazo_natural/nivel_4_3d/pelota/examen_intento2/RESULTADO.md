# T16 · La pelota que voltea, intento 2

**Intento FALLIDO. T16 sigue abierta.** La geometría de la cruz y la naturalidad cumplen los criterios numéricos. El juez y la lectura local a ciegas aún distinguen los trazos. Revisión externa NO EJECUTADA porque el examen automático no pasó.

## Qué cambió

En el primer intento se veían esquinas en las líneas que rodean la pelota. Al repetir exactamente los 30 dibujos descubrimos que **ninguno de los 30 meridianos había llegado al papel desde la red**. Cuando la mano se salía de su guía o no llegaba al final, el programa dibujaba toda la curva con 16 puntos de respaldo. De los cuatro meridianos fuera de tolerancia, solo uno estaba mal desde la guía. [MEDIDO] `diagnostico.py`, `diagnostico.json`.

La medición previa de OpenSketch tampoco justificaba apretar las vueltas. La variación relativa de la proporción entre vueltas tuvo una mediana de 7,89 % en 71 trazos humanos de construcción y de 5,11 % en 200 elipses del planeador. Las aberturas de los dos grupos eran distintas y la comparación no aísla ese efecto. [MEDIDO] `../medir_proporcion.py`, `../proporcion.json`. [OpenSketch, Gryaditskaya y colaboradores](https://repo-sam.inria.fr/d3/OpenSketch/)

[DECISIÓN DE DISEÑO] Conservamos el planeador y los pesos de la mano v15 c3. Cuando falla una curva de la cruz, la misma mano vuelve a dibujarla por arcos cortos. El programa une las puntas y conserva los tiempos en un solo trazo. En desarrollo la red dibujó 96 de 98 arcos. En el examen reintentó 59 curvas y dibujó 506 de 523 arcos. Los otros 17 requirieron respaldo. [MEDIDO] `desarrollo.json`, `uso_de_la_red.json`.

## Geometría y naturalidad

Se repitieron las 30 escenas del intento 1 con las mismas semillas y la misma tolerancia. El ángulo se evalúa contra la proyección exacta de cada círculo en el papel. [MEDIDO] Los dos archivos `examen.json`, aquí y en `../examen/`.

| Prueba | Intento 1 | Intento 2 | Meta | Estado del intento 2 |
|---|---:|---:|---|---|
| Error medio de forma | 0,50 % | 1,11 % | ≤ 2 % | APROBADA |
| Peor dibujo por su error medio | 0,76 % | 1,86 % | ≤ 5 % | APROBADA |
| Ecuador dentro de 5° | 28/30 | 29/30 | ≥ 27/30 | APROBADA |
| Meridiano dentro de 5° | 26/30 | 29/30 | ≥ 27/30 | APROBADA |
| Eje dentro de 5° | 30/30 | 30/30 | ≥ 27/30 | APROBADA |
| Naturalidad | 84,5 | 84,9 | ≥ 80/100 | APROBADA |
| Acierto equilibrado del juez | 84,1 % | 84,5 % | ≤ 60 % | FALLIDA |
| Lectura local a ciegas | 24/24 con recortes de objetos | 20/24 con trazos enteros | compatible con azar | FALLIDA |

El ecuador de la pelota 18 y el meridiano de la 24 todavía se desvían 8,3° y 6,6°. Ambos ya estaban fuera de tolerancia en el plan inicial. El control de diseñadores obtuvo 85,9 puntos de naturalidad. El error medio de forma aumentó aunque sigue dentro de la meta. Esta medida pondera los puntos que entrega cada trazo. Ahora las dos curvas largas aportan muchos más puntos.

El juez se entrenó de nuevo en CPU durante cuatro épocas. En la prueba reconoció el 78,3 % de los 25 112 trazos humanos y el 90,6 % de los 1 518 trazos de la mano. El promedio de ambos porcentajes da el 84,5 %. [MEDIDO] `juez_cpu_arcos.json`.

El borde firme representa 1 398 de los 1 518 trazos de la máquina. El juez reconoció 1 263 de esos 1 398. Cada uno tiene una mediana de 14 puntos. También reconoció 27/30 ecuadores y 29/30 meridianos. [MEDIDO] `leer_juez.py`, `juez_por_linea.json`. Para el intento 3 queda una pregunta concreta: ¿qué fracción de un contorno redondeado recorre un diseñador antes de levantar el lápiz? Se medirá en las personas de referencia de OpenSketch y se comparará con la mano por dibujo antes de cambiar la longitud de los tramos o la frecuencia de los repasos.

## Lectura visual

En `examen_hoja_mano.png` la cruz suele rodear la esfera con una curva continua. En las pelotas 18 y 24 se ven vueltas que sobresalen. El contorno negro aún tiene repasos gruesos, en particular arriba y a los lados. La mitad delantera y la trasera de la cruz tienen el mismo tono. El examen de ángulos mide la abertura y por sí solo no demuestra que una persona reconozca el sentido del giro.

En `pelota_volteando.gif` la mano dibuja cada uno de los 16 cuadros. El error de forma por cuadro va de 0,55 % a 1,80 %. En la tira `tira_pelota.png`, el meridiano se estrecha al pasar por el frente y vuelve a abrirse al girar. A +45° se ven varios repasos por fuera de la esfera. [MEDIDO] `gif.json`, `verificacion.json`.

La comparación a ciegas registrada en `criterio.md` dio **20 aciertos de 24**, con la apuesta guardada en `apuesta_codex.json` antes de abrir la clave. **FALLIDA** para la lectura local. Las casillas 1, 4, 7, 10, 23 y 24 revelan un defecto de selección. Un trazo que rodea un punto también puede ser un gancho o parte de un objeto. El resultado mezcla reconocimiento del contenido y de la mano.

[DECISIÓN DE DISEÑO] Para la comparación adicional del usuario se reservan otras pelotas y otros trazos humanos. En ambas fuentes se requieren vueltas que avancen en un mismo sentido (avance neto de al menos 90 % del giro recorrido) y cuyo contorno se parezca a un óvalo (desvío radial mediano ≤ 10 % y percentil 90 ≤ 23 % en coordenadas normalizadas). Se emparejan por abertura y vueltas. Es una muestra de óvalos semejantes. Esta segunda selección se decidió después de leer la primera hoja y queda fuera de la puntuación del examen.

**Para probarlo tú:** abre primero `comparacion_visual/hoja_a_ciegas.png`, elige las doce elipses que atribuyes a la máquina y abre después `comparacion_visual/con_contexto.png`. Allí verás cada elipse de la máquina en su pelota. En esta segunda hoja acerté **22/24** antes de mirar la clave. En varias elipses de la mano se ven pequeños quiebres seguidos en tramos largos. La pieza 24 humana aún se reconoce fácilmente por su forma. Es una lectura de Codex y queda pendiente tu impresión. [MEDIDO] `verificar.py`, apuestas y claves.

## Reproducción

Desde `proyectos/02_trazo_natural/nivel_4_3d/pelota/`, en CPU, ejecutar en este orden. Cada archivo JSON conserva las medidas de su programa.

```powershell
python -I ../../nivel_2_figuras/cpu.py examen_intento2/diagnostico.py
python -I ../../nivel_2_figuras/cpu.py examen_intento2/correr.py desarrollo
python -I ../../nivel_2_figuras/cpu.py examen_intento2/correr.py examen
python -I ../../nivel_2_figuras/cpu.py examen_intento2/correr.py juez
python -I ../../nivel_2_figuras/cpu.py examen_intento2/correr.py gif
python -I ../../nivel_2_figuras/cpu.py examen_intento2/leer_juez.py
python -I ../../nivel_2_figuras/cpu.py examen_intento2/elipses_comparables.py
python -I examen_intento2/verificar.py
```
