# T11 · Las uniones durante el giro del cubo

[MEDIDO] En los 23 cuadros de la cámara ascendente, los huecos de tinta en puntas sumaron 1 082,58 px con v4 y 121,89 px con el ajuste. Bajaron un 88,7 % [CÁLCULO]. El mayor cambio de hueco entre dos cuadros seguidos fue de 12,60 px con v4 y 5,10 px con el ajuste. El cambio máximo de carga de tinta en una esquina pasó de 42,31 a 33,33 puntos porcentuales. [Criterio previo](criterio_continuidad.md) · [Hoja comparativa](continuidad.png) · [Mediciones por cuadro](continuidad.json).

| Cuadros | Suma de huecos a 2 px | Mayor salto del hueco a 3 px | Mayor salto de tinta en la unión | Naturalidad sobre 100 |
|---|---:|---:|---:|---:|
| 4–8 | 301,79 → 29,70 px | 12,49 → 2,80 px | 37,96 → 28,94 pp | 82,9 → 82,4 |
| 15–22 | 317,50 → 47,10 px | 12,00 → 4,10 px | 39,74 → 30,15 pp | 81,2 → 80,9 |
| 26–30 | 201,60 → 17,40 px | 12,60 → 1,60 px | 23,75 → 23,52 pp | 82,2 → 82,0 |
| 44–48 | 261,69 → 27,69 px | 8,20 → 5,10 px | 42,31 → 33,33 pp | 81,6 → 81,4 |

[MEDIDO] Se compararon 294 puntas y 117 uniones entre pares de cuadros consecutivos. En los cuatro tramos, el pico de carga de tinta dentro del disco de una esquina fue igual entre variantes. La naturalidad del conjunto pasó de 83,4 a 83,0 sobre 100 y el peor error medio de forma quedó en 1,010 % en ambas. Las 499 071 muestras de aristas y 8 622 de la carita por variante coincidieron con la comprobación independiente. La máscara de tinta de la carita fue idéntica y las comprobaciones de líneas de construcción, pausas y tiempos coincidieron.

En la hoja se cierran mejor las uniones inferiores alrededor del cuadro 6 y las esquinas superiores alrededor del 17. En el 21 y el 22 aún se ve un borde doble corto a la derecha. En el 46 sigue el desvío a la izquierda de la arista horizontal. Los pequeños cambios de grosor y la ondulación de las aristas siguen visibles.

La continuidad, la forma, la visibilidad y la naturalidad de esta comparación cumplen el criterio operativo en los cuatro tramos. Juez y revisión externa NO EJECUTADOS en esta ronda.

## Dos vueltas completas con el director v5

[DECISIÓN DE DISEÑO] El director v5 aplica el ajuste de puntas por defecto a las aristas visibles de una caja sola. Ambas vueltas conservan su guion, cámaras, tiempos de trazo y semilla. Cada giro tiene 61 dibujos a 480 × 480 px, verificados al exportar a MP4 y GIF. [Director v5](../../../../herramientas/trazo_director_v5.py).

| Giro | Huecos en puntas (v4 → v5) | Naturalidad (v4 → v5) | Peor forma media en ambas | Carita oculta y regreso |
|---|---:|---:|---:|---|
| 360° | 2 948,15 → 262,18 px | 83,5 → 83,2 | 0,932 % | Oculta 15–47, reaparece en 48 |
| Cámara ascendente | 3 196,37 → 402,07 px | 84,0 → 83,5 | 1,010 % | Oculta 14–48, reaparece en 49 |

[MEDIDO] En los giros completos, el mayor salto de hueco bajó de 14,8 a 7,6 px y de 18,2 a 6,9 px, respectivamente. El salto máximo de carga de tinta bajó de 55,35 a 51,40 puntos porcentuales y de 68,69 a 44,86. Hubo 2 626 806 muestras de aristas y 45 837 muestras de carita por versión sin desacuerdos. La carita cerró ambos giros con 0 px de error de retorno. Se conservó el reparto entre mano y motor en la escena, con 7 050 trazos de la mano y 1 del motor entre los dos giros. [Datos de la vuelta de 360°](director_v5/cubo/mediciones.json) · [Datos de la cámara ascendente](director_v5/cubo_subiendo/mediciones.json).

En la vuelta de 360°, al reaparecer la carita se ve primero una franja estrecha en el lado derecho y después la sonrisa completa. En la vuelta ascendente la cara superior se abre al subir la cámara. En ambas tiras subsisten algunos bordes dobles cortos, sobre todo al ver una cara de canto. [Vuelta de 360° en MP4](director_v5/cubo/vuelta.mp4) · [GIF](director_v5/cubo/vuelta.gif) · [Tira](director_v5/cubo/tira.png) · [Cámara ascendente en MP4](director_v5/cubo_subiendo/vuelta.mp4) · [GIF](director_v5/cubo_subiendo/vuelta.gif) · [Tira](director_v5/cubo_subiendo/tira.png).

## Cómo repetir la comparación

Desde la raíz del estudio, en CPU.

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/aristas_cubo/continuidad.py
```

Para repetir la verificación y exportar las dos vueltas completas.

```powershell
python -B -I proyectos/02_trazo_natural/nivel_4_3d/aristas_cubo/giros_v5.py
```
