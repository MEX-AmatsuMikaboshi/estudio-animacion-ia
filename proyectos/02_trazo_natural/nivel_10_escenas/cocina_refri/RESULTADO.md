# T39 · La taza en el refrigerador

[DECISIÓN DE DISEÑO] La puerta inferior se abre y deja ver una taza turquesa apoyada en el tercer entrepaño. La escena combina el refrigerador y la taza de té del catálogo con el fondo de cocina de T37. La luz del interior sube durante la apertura y la sombra de contacto sigue en la base de la taza. Todo se dibuja en línea limpia y a color con el director v6 y la mano del estudio en CPU. [Refrigerador](../../catalogo_objetos/refrigerador/RESULTADO.md) · [Taza de té](../../catalogo_objetos/taza_te/RESULTADO.md) · [Fondo de cocina](../../nivel_9_fondos/cocina/RESULTADO.md).

| Plano | Tiempo [CÁLCULO] | Acción |
|---|---|---|
| General | 0–1,00 s | Se ve la cocina. Un movimiento pequeño del tirador anticipa la apertura. |
| Medio | 1,00–2,25 s | La puerta abre, acelera y frena. Se ilumina el entrepaño y aparece la taza. |
| Detalle | 2,25–3,50 s | La taza queda en cuadro con el borde, el asa y su sombra sobre la repisa. |

El guion gráfico incluye el último dibujo y el primero de cada corte. Al abrir las viñetas decodificadas, se ve la puerta girar hacia el primer término y la taza aparecer junto al canto. En el detalle se distinguen el borde doble, el asa y la sombra. La anticipación del plano general es tenue. El detalle queda quieto porque el último asentamiento de la puerta sucede fuera de cuadro. [Video MP4](cocina_refri.mp4) · [Guion gráfico](guion_grafico.png) · [Detalle a tamaño completo](detalle.png).

## Comprobaciones

| Prueba | Resultado [MEDIDO] |
|---|---|
| Montaje y exposición | **APROBADA.** 42 dibujos, 84 cuadros decodificados a 24 por segundo, 42 pares idénticos, 1920 × 1080. |
| Anticipación y frenado | **APROBADA.** Movimiento previo de hasta 1,60°. En la apertura principal, los avances por dibujo fueron de 0,25° al inicio, 9,92° en el centro y 0,25° al frenar. Tras llegar a 76°, la puerta retrocede 1,8° y vuelve a asentarse. |
| Continuidad en los cortes | **APROBADA.** Las tres cámaras quedan delante de la bisagra. El mismo canto se desplazó 1,93 mm y 1,37 mm durante los intervalos de los dos cortes. |
| Apoyo y espacio de la taza | **APROBADA.** La base coincide con la altura del entrepaño en 0 mm de error. Quedan 65,71 mm o más al borde y 258,89 mm hasta arriba. |
| Barrido de puerta y tirador | **APROBADA.** 305 ángulos, con 3,00 mm de separación mínima en las muestras. [CÁLCULO] Al descontar el mayor movimiento de un vértice entre muestras, queda al menos 1,35 mm de separación en todo el recorrido. |
| Oclusión | **APROBADA.** Cero desacuerdos en 17 626 624 comparaciones de visibilidad a lo largo de los 42 dibujos, incluidas las poses repetidas. La taza aparece en 0 de 12 dibujos del general, 8 de 15 del medio y 15 de 15 del detalle. Primer dibujo visible a 38,45° de apertura. |

El resultado queda como propuesta visual para revisión del usuario. [Criterios](criterio.md) · [Cámaras y cortes](planos.json) · [Medidas por cuadro](medidas.json).

## Reproducción

Desde la raíz del estudio.

```powershell
python -I proyectos/02_trazo_natural/nivel_10_escenas/cocina_refri/generar.py
```
