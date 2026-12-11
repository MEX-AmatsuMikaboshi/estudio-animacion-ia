# T15 · Nivel 4a (la elipse y la caja) · Resultado del examen, intento 1

Claude, 2026-11-28 ~16:45–17:10 (reloj de la PC). **Nada está aprobado: es propuesta para el usuario.** El criterio se fijó antes de ver resultados (`criterio.md`) y no se bajó.

## Qué se examinó

- 48 dibujos nuevos: 24 elipses, 12 cajas de 1 punto de fuga y 12 de 2 puntos. Semilla del examen 1515 (el desarrollo usó la 15); semillas de la mano desde 5000.
- Mano: **v13 c2 de diseñador** (`mano_v13_c2.pt`, fija), con las pausas y las duraciones de los diseñadores de la referencia. Todo en el procesador.
- Comando: `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/examen.py` (72 s). Salida: `examen.json`, `salida_examen.txt`, `examen_hoja.png` (guía gris + mano), `examen_hoja_mano.png`, `hoja_a_ciegas.png`, `hoja_rotulada.png`, `clave.json`.

## Las cinco pruebas [MEDIDO]

| Prueba | Meta (criterio.md) | Resultado | Estado |
|---|---|---|---|
| 1. Forma | media ≤ 2 % y ningún dibujo > 5 % | media **0,31 %**; peor 0,49 % (dibujo 45) | APROBADA |
| 2a. Aristas hacia su punto de fuga | ángulo medio ≤ 2° | **0,32°** en 476 aristas (peor caja 2,3°) | APROBADA |
| 2b. Puntos de fuga sacados de lo dibujado | ≥ 90 % de familias ≤ 5° | **100 %** de 72 (peor 3,4°; mediana 0,05°) | APROBADA |
| 2c. Abertura de las elipses | ≥ 90 % con ± 5° | **100 %** de 24 (peor 0,16°) | APROBADA |
| 3. Naturalidad contra diseñadores | ≥ 80 | **87,5** (elipses 88,9; cajas 85,6). Un diseñador del control saca 85,9 | APROBADA |
| 4. Juez reentrenado (mano contra diseñadores) | ≤ 60 % | **81,4 %** (en el procesador, 5 min) | FALLIDA |
| 5. Hoja a ciegas y revisión externa | Claude no los distingue; revisión `"astra"` | Claude **24/24**: los distingue todos | FALLIDA (por mi ojo) |

### Prueba 4: el juez en el procesador

La gráfica sigue sin usarse por los picos de 215 W (pregunta abierta en `REVISAR_EN_LA_MANANA.md`). Hice `juez_cpu.py`: la misma red de `herramientas/trazo_juez.py`, entrenada 5 min en el procesador.
- Humanos: trazos de los diseñadores de la referencia para entrenar y los del control para probar.
- Mano: 120 dibujos nuevos para entrenar (semilla 2525) y los 48 del examen para probar.
- Cada trazo se normaliza por separado (lado mayor = 1) para que el juez no gane por el tamaño [DECISIÓN DE DISEÑO].

Resultado [MEDIDO, `juez_cpu.json`, `salida_juez_cpu.txt`; 437 s en total]: entrenó 3 épocas (5 min) con 13 756 trazos de diseñadores y 4 354 de la mano. Se probó con 25 112 trazos de diseñadores del control y los 1 752 de los 48 dibujos del examen.
- Acierta el **76,5 %** de los humanos y el **86,3 %** de la mano: exactitud equilibrada **81,4 %** (meta ≤ 60 %). **FALLIDA.**
- Probabilidad media de "humano": diseñadores 0,72 y mano 0,23.
- Ojo: con solo 5 min seguía mejorando (vigilancia 75,7 → 82,1 → 86,3 %). Con más tiempo, lo más probable es que distinga todavía mejor. No se sabe aún **en qué** se fija: falta un diagnóstico como el de `nivel_2_figuras/examen/donde_mira.json`.
- La tabla de la prueba 4 de arriba queda: **81,4 %, FALLIDA**.

#### Diagnóstico del juez [MEDIDO con `diagnostico_juez.py` → `diagnostico_juez.json` y `diagnostico_muestreo.py` → `diagnostico_muestreo.json`]

| Trazos de la mano (examen) | Cuántos | El juez los reconoce como mano |
|---|---|---|
| Elipse, construcción (vueltas largas) | 24 | **0 %** (los cree humanos: prob. 0,93) |
| Elipse, contorno (tramos) | 482 | 87 % |
| Caja, contorno (aristas) | 838 | 89 % |
| Caja, construcción (andamio y cruces) | 408 | 85 % |

Lo delatan los trazos **cortos**, no las elipses largas. La sospecha más fuerte es **cómo está grabado** el trazo, no cómo se mueve:

| | Puntos por trazo (mediana) | ms entre puntos (mediana) | Puntos repetidos con el mismo tiempo |
|---|---|---|---|
| Diseñadores (tableta, control) | 42 | 4,6 | **44 %** |
| Mano v13 | 16 | 10,1 | 0 % |

La tableta de OpenSketch guarda muchos puntos y repite el tiempo (llegan en paquetes); la mano nunca repite. Es la misma trampa que en T08 (el piso de 5 px de Quick, Draw!): el juez puede ganar por el formato de grabación sin que el trazo se vea distinto. **No está comprobado**: hay que probarlo en el intento 2.

### Prueba 5: la hoja a ciegas (lo que vi)

Abrí `hoja_a_ciegas.png` antes de leer la clave y aparté los 12 de la mano sin fallar uno (1, 5, 6, 7, 8, 11, 12, 14, 16, 19, 20, 21). Parte de eso es **injusto por el contenido**: la mano dibuja una figura entera y centrada, y los diseñadores salen como recortes de un objeto más grande (una licuadora, una casa). Pero también hay diferencias **reales del trazo**, que son lo que hay que arreglar:
1. **La elipse de construcción queda escondida debajo del contorno.** El diseñador da vueltas sueltas, con radios distintos y un poco corridas (fichas 2, 22 y 23); la mano las pone casi encima de la elipse final, y se ve una sola elipse limpia.
2. **Las cajas parecen cuadriculadas**: las cruces de construcción pasan justo por el centro de cada cara, perfectamente paralelas a las aristas. El diseñador lanza líneas largas con más ángulos y más sueltas, que se salen mucho del objeto.
3. **El contorno de la mano es parejo y no repasa.** El diseñador repasa y duplica tramos (fichas 15 y 23) y su contorno cambia de oscuridad.
4. Las cajas de 1 punto salen casi como rectángulos planos: la escena casi no deja ver la profundidad. Es un asunto del sorteo de escenas, no de la mano.

### Medida: qué tan sueltas son las vueltas de la elipse [MEDIDO con `medir_elipses_sueltas.py` → `elipses_sueltas.json`]

Cada trazo de elipse de varias vueltas se corta en vueltas (cada 360° de giro del lápiz, con signo) y se compara el tamaño y el centro de una vuelta con los de las otras, en proporción al tamaño:

| | Cambio de tamaño entre vueltas (mediana; 25–75 %) | Centro corrido (mediana; 25–75 %) |
|---|---|---|
| Diseñadores, construcción (71 trazos, referencia) | **9,1 %** (5,3–13,7 %) | **4,1 %** (2,1–6,5 %) |
| Mano v13, construcción (8 trazos) | 1,7 % (1,0–2,4 %) | 0,5 % (0,4–0,8 %) |

La mano da sus vueltas **5 a 8 veces más apretadas** que un diseñador: por eso la construcción queda escondida bajo el contorno. Ojo: la primera versión del script sumaba el giro sin signo y el temblor partía vueltas falsas; daba lo contrario (la mano "más suelta"). La corregí y la cifra de arriba es la buena.

## Conclusión del intento 1

**FALLIDO.** Forma, perspectiva y las 12 medidas de naturalidad: **APROBADAS** con margen; en esas medidas la mano de diseñador se parece a un diseñador (87,5 contra 85,9 de una persona). Pero el juez la reconoce (81,4 %) y yo también a simple vista (24/24). A simple vista la delata sobre todo el **planeador**, que pone la construcción demasiado ordenada y demasiado pegada a la forma final. Lo que mira el juez trazo por trazo todavía no está diagnosticado: puede ser el planeador (vueltas pegadas, tramos) o la mano misma.

## Intento 2 (lo que voy a cambiar; sin gráfica)

- Planeador (`trazo_espacio3d.py` → copia `_v2`, o un parche en `comun.py`): elipses de construcción **sueltas** (la mediana de vueltas en construcción es 1,85 según `habitos_opensketch.md`; cada vuelta con su propio tamaño y centro, sorteados para dar la soltura medida arriba: ~9 % de tamaño y ~4 % de centro); líneas de construcción de las cajas más largas y no siempre por el centro de la cara; repasar a veces el contorno (en OpenSketch, el 38 % de los trazos pasa casi encima de algo ya dibujado, pero esa cifra mezcla repasos y contorno sobre construcción).
- Hoja a ciegas justa: recortar también los dibujos de la mano con la misma ventana, o armar "bocetos" de la mano con 2–3 figuras, para que el contenido no delate.
- Juez: probar la hipótesis de la grabación. (a) "Grabar" la mano como la tableta: remuestrear en el tiempo al ritmo de los diseñadores, con sus paquetes de puntos de tiempo repetido, como `grabar` de `nivel_3_rasgos/examen_intento4/preparar.py`. (b) Como control, un juez que quite los puntos repetidos en ambos lados por igual. Se reportan los dos números; la meta (≤ 60 %) no se baja.
- Repetir las pruebas 1–3 (no deben bajar) y el juez en CPU.
