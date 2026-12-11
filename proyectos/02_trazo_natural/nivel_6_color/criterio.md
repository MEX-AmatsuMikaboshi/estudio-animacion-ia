# T33. Criterio de la primera prueba de color

**[DECISIÓN DE DISEÑO]** Usar la vuelta y la semilla de la taza del catálogo. La taza queda quieta, con una luz direccional fija en el espacio. La cámara gira a la altura de la taza, sube y vuelve a girar. Usar en toda la vuelta una misma paleta por objeto, con base, una sombra y un brillo. La imagen conserva la línea de la mano v15 con el director v6.

| Prueba | Condición |
| --- | --- |
| Relleno por profundidad | La máscara de pintura concuerda con rayos 3D independientes en una cuadrícula regular de cada cuadro. El asa conserva su hueco en una vista lateral y el fondo interior aparece en la vuelta alta. |
| Luz y tono | La base, la sombra y el brillo aparecen durante el giro. En dos puntos fijos de paredes opuestas se comprueba, cuando se ven claramente, qué lado tiene base y qué lado tiene sombra. El brillo puede cambiar de lugar según la cámara. |
| Continuidad | Tras 360° se comparan por píxel las capas de color y tinta con su inicio, tanto a nivel como en alto. |
| Conservación del trazo | Comparar el trazo regenerado de cada cuadro, en forma y número de trazos, con su examen original de catálogo. Mirar la tira para comprobar cómo se encuentra con el relleno. |
| Exportación | Decodificar el MP4 completo y comprobar sus dimensiones, frecuencia y cantidad de cuadros. |

Las comprobaciones describen el alcance técnico de esta vuelta. La preferencia visual queda para el usuario.

## Comprobación adicional con el cubo de T21

**[DECISIÓN DE DISEÑO]** Usar la vuelta de T21 que eleva la cámara y su marca original. Comprobar la máscara con rayos, el registro de las esquinas con el director, los tres tonos y la lectura del MP4. La marca debe ocultarse durante un tramo continuo, mantenerse dentro de la cara y recuperar su posición al cerrar el giro.
