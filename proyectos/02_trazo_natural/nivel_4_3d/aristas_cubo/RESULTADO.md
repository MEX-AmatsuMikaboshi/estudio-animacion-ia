# T11 · Cortes en las aristas del cubo

[MEDIDO] En los cinco cuadros elegidos de la cámara que sube, el corte más largo de cada cuadro estaba en la punta de una arista visible. Las guías del planeador se detenían entre 13,0 y 16,0 px antes de esas esquinas. Al acotar ese margen en una variante de prueba, la longitud total sin tinta oscura cerca de las puntas bajó de 221,9 a 32,9 px, una reducción del 85,2 % [CÁLCULO]. [Hoja de antes y después](aristas_cubo.png).

## Dónde se corta cada cuadro

[MEDIDO] Las coordenadas `(x, y)` son del cuadro original de 480 × 480 px, desde la esquina superior izquierda. Cada fila muestra el corte más largo del director v4 y el resultado en la misma punta. Los números de vértice identifican la arista; todos los cortes y sus coordenadas están en las mediciones.

| Cuadro | Arista y punta | Intervalo sin tinta en v4 | Guía corta en v4 | Corte en esa punta, antes → después |
|---:|---|---|---:|---:|
| 20 | 6–7, vértice 6 | (64,6; 244,9) a (75,6; 249,5) | 16,0 px | 12,0 → 0,0 px |
| 17 | 3–7, vértice 3 | (373,9; 90,3) a (373,4; 101,0) | 13,8 px | 10,8 → 0,0 px |
| 46 | 3–7, vértice 7 | (119,5; 89,7) a (120,5; 77,6) | 13,0 px | 12,1 → 1,1 px |
| 28 | 2–3, vértice 3 | (403,8; 249,8) a (408,9; 261,4) | 13,6 px | 12,6 → 0,5 px |
| 6 | 2–6, vértice 6 | (280,8; 193,8) a (293,1; 196,5) | 13,8 px | 12,6 → 1,1 px |

[MEDIDO] Los 21 casos de ocultación correcta abarcan aristas enteras. Son 3, 5, 5, 5 y 3, en el orden de la tabla. Entre las 39 aristas visibles, el mayor tramo interior que queda sin tinta en una franja de 2 px mide 4,4 px, en la arista 3–7 del cuadro 28. La curva de tinta sí recorre ese tramo longitudinalmente y el hueco desaparece en una franja de 3 px. En el cuadro 46 queda otro desvío de ese tipo en la punta izquierda de la arista horizontal 2–3. Mide 7,0 px en la franja de 2 px y también desaparece con 3 px. [Mediciones de todas las aristas](mediciones.json).

## Qué se probó

[DECISIÓN DE DISEÑO] La variante limita a 2 px cuánto puede quedarse corta una guía visible de una caja sola a esta escala. Desplaza gradualmente la guía y los puntos que ya dibujó la mano cerca de la punta. La primera prueba, que modificaba la guía antes de llamar a la mano, alteró un trazo de construcción del cuadro 20 y se descartó. El ajuste final conserva los tiempos, las pausas y los puntos de construcción medidos. El director v4 sigue como versión base. [Pincel de prueba](../../../../herramientas/trazo_aristas_cubo.py).

[MEDIDO] La visibilidad coincidió con una comprobación independiente por profundidad en las 108 531 muestras de aristas de cada variante. La máscara de la carita coincide en los cinco cuadros. Los 245 trazos por variante salen de la mano. El peor error medio de forma fue 1,010 % en ambas y la naturalidad de los 161 trazos firmes, medida contra OpenSketch, pasó de 81,7 a 81,6 sobre 100.

En la hoja vi que las esquinas superiores del 17 y la unión inferior del 6 se leen mejor. En el 46 todavía se distingue el pequeño desvío a la izquierda de la arista horizontal. Los trazos conservan su ondulación.

La variante queda para revisión sobre estas cinco parejas de cuadros. Juez, revisión externa y prueba de continuidad de la vuelta completa NO EJECUTADOS.

## Cómo repetir la medición

Desde la raíz del estudio, en CPU.

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/aristas_cubo/medir_aristas.py
```

[CÁLCULO] Se proyecta cada arista y se muestrea cada 0,1 px como máximo. Para comprobar si un punto está oculto se compara su profundidad con la primera cara del cubo que cruza ese rayo. Para medir el hueco se dibuja cada arista por separado y se busca a 2 px tinta con gris medio de canales menor de 150 sobre 255 [DECISIÓN DE DISEÑO]. La segunda franja de 3 px ayuda a detectar trazos que se apartan un poco de la arista proyectada. Las longitudes del texto se redondean a una décima de píxel. [Programa](medir_aristas.py).
