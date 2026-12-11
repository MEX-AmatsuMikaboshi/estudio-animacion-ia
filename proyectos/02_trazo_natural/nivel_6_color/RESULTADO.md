# T33. Primera prueba de color con luz fija

La taza del catálogo y el cubo con carita de T21 tienen una vuelta coloreada. La cámara gira alrededor de objetos quietos. La construcción 3D cierra el relleno y decide qué superficie se ve. Encima va el trazo del director v6 con la mano v15.

- **Taza turquesa.** [Video](taza/vuelta.mp4) · [Tira de 12 dibujos](taza/tira.png) · [Trazo, relleno y cuadro compuesto](taza/capas.png)
- **Cubo ocre.** [Video](cubo/vuelta.mp4) · [Tira de la carita al esconderse y volver](cubo/tira.png)
- **Investigación.** [Cómo se colorea en el anime](../../../investigacion/14_trazo_natural/color/como_se_colorea.md) · [Fuentes](../../../investigacion/14_trazo_natural/color/fuentes.md) · [Propuesta](../../../investigacion/14_trazo_natural/color/propuesta_color.md)

## Resultados

| Prueba | Taza | Cubo |
| --- | --- | --- |
| **Máscara contra rayos 3D** | [MEDIDO] 0 desacuerdos en 171 000 muestras. | [MEDIDO] 0 desacuerdos en 54 900 muestras. |
| **Huecos y superficies ocultas** | [MEDIDO] Se ve fondo a través del asa en 38 de 72 dibujos a nivel. El fondo interior de la taza aparece en los 72 dibujos de la vuelta alta y queda oculto en los 72 a nivel. | [MEDIDO] Carita oculta en los dibujos 13 a 47. Reaparece en el 48. El estado de la marca coincide en los 61 dibujos con el examen T21. |
| **Color y continuidad** | [MEDIDO] 51 mediciones correctas en puntos fijos de la pared iluminada o en sombra. En los dos regresos de 360° cambiaron 0 píxeles de relleno, tinta y cuadro compuesto. | [MEDIDO] Base, sombra y brillo presentes en la vuelta. El relleno, la carita y el cuadro compuesto cambiaron 0 píxeles al regresar. |
| **Conservación del dibujo** | [MEDIDO] Coinciden los controles de trazo del catálogo en los 190 dibujos. La mano hizo 8 540 de 8 554 trazos. El mayor error medio de forma por dibujo fue 0,292 %. | [MEDIDO] El desajuste máximo de las esquinas entre la pintura y la proyección del director fue inferior a 0,000001 px. La marca mantuvo su trazo y no produjo tinta fuera de la cara más allá de la franja de borde de T21. |
| **Video** | [MEDIDO] 190 dibujos a 12 fps, 480 × 480 px. | [MEDIDO] 61 dibujos a 12 fps, 480 × 480 px. |

Ambos MP4 se decodificaron completos con FFmpeg. La igualdad píxel por píxel se midió en las imágenes de trabajo antes de codificar. Los conteos, paletas, vector de luz y resultados por cuadro están en [examen de la taza](taza/examen.json) y [examen del cubo](cubo/examen.json).

## Lo que se ve

En la taza se distingue el hueco del asa incluso donde se abre una unión de tinta. Desde arriba se separan el labio, la pared interior y el fondo. En el cubo se ve el brillo recorrer la cara superior mientras la carita se afina cerca del canto, se esconde y vuelve.

**[DECISIÓN DE DISEÑO]** Elegí turquesa para la taza y ocre para el cubo, con una sombra y un brillo de bordes definidos. La transición de luz en la pared de la taza se ve recta y mecanizada en las vistas a nivel. En algunos tramos del borde, la pintura queda apenas separada de la tinta ondulada. El cálculo de sombra de la taza cubre su cavidad. Quedó fuera el efecto de sombra proyectada entre el asa y la pared exterior. La revisión de estilo por el usuario figura como **NO EJECUTADA**.

## Cómo repetirlo

Desde la raíz del estudio, cada comando genera su MP4, sus hojas y sus mediciones en CPU.

```powershell
python -I -B proyectos/02_trazo_natural/nivel_6_color/generar_taza.py
python -I -B proyectos/02_trazo_natural/nivel_6_color/generar_cubo.py
```

[Criterio de la prueba](criterio.md)
