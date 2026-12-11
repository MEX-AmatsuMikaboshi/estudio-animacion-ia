# Propuesta de color para la escuela

**[DECISIÓN DE DISEÑO]** Cada plano guarda una tabla de color por material y ambiente. Cada superficie mantiene su nombre y material en el modelo. El pintor recibe esos datos, la cámara, la dirección de la luz y los trazos ya dibujados por la mano. Conserva una capa de pintura y otra de tinta, de modo que se puede ajustar cada una por separado.

## Rellenar un contorno abierto

| Método | Dónde conviene |
| --- | --- |
| Rellenar desde una semilla dentro del dibujo 2D, con cierre de huecos pequeños | Cuando solo haya un dibujo. Un puente demasiado grande puede tapar el hueco real del asa o juntar dos zonas que deben ir separadas. Si hay más de una región posible, guardar el cuadro para inspección. |
| Proyectar superficies cerradas y elegir la más cercana a la cámara | Primera opción para el catálogo 3D. El cuerpo, el labio, el interior y el asa conservan su identidad aunque se tapen entre sí. El relleno tiene un borde completo y el trazo conserva su apertura. |

Para la vuelta de la taza, reutilizar la malla hueca, la cámara y la mano del catálogo. **[CÁLCULO]** Se proyectan las caras, se muestrean varios puntos por píxel y se guarda en cada muestra la superficie visible más cercana. El hueco del asa conserva fondo cuando el rayo no encuentra la taza. Desde arriba, el fondo del hueco de la taza puede verse porque sí es cerámica. El trazo se pinta encima con su forma y grosor originales. Donde tinta y máscara se separen, conviene inspeccionar el borde antes de decidir si hay que ajustar la máscara cerca de los trazos confiables.

## De dónde sale cada tono

- **[CÁLCULO]** La normal es una flecha perpendicular a la superficie. Si la normal unitaria es `n` y `L` apunta hacia la luz, `n · L` indica cuánto mira esa parte hacia la fuente. En una pared curva se usan normales suaves para evitar marcas de las caras triangulares.
- **[DECISIÓN DE DISEÑO]** Un corte en `n · L` separa base y sombra. Un segundo corte, si se necesita, añade una sombra más profunda. Para la cavidad de la taza se comprueba además si el rayo hacia la luz sale por la boca o tropieza con la pared.
- **[CÁLCULO]** Para sugerir cerámica esmaltada, el brillo toma en cuenta también hacia dónde mira la cámara. Si la normal queda cerca de la dirección intermedia entre cámara y luz, la superficie puede recibir el brillo. **[DECISIÓN DE DISEÑO]** El brillo es una región de color llano, con un corte propio. Se muestra en zonas iluminadas.
- **[DECISIÓN DE DISEÑO]** Las separaciones de color de esta prueba se leen por el encuentro de dos tonos. En un plano que pida una línea de color visible, el diseño debe especificar su color y el planeador debe pasar esa curva a la mano.

## Continuidad en el giro

Mantener fijos la paleta, los materiales y el vector de luz en la escena. Al girar la cámara, una pared puede esconderse y reaparecer con la misma pintura. El reflejo puede desplazarse porque depende del observador. Comparar el primer cuadro con su regreso tras 360° y el inicio y regreso de la vuelta alta. Guardar los conteos de regiones pintadas, la luz, la paleta y el resultado de decodificar el video. Comprobar también que quitar toda la tinta deje los mismos colores y que el hueco del asa siga mostrando fondo en una vista lateral.

**[DECISIÓN DE DISEÑO]** Esta primera prueba busca color de cel sobre el dibujo del catálogo. La luz de la escena es fija y la cámara es la que gira. Guardar por separado cualquier defecto que se vea al revisar la tira y cualquier prueba que quede pendiente. El criterio de aceptación visual sigue en manos del usuario.

Contexto y bibliografía en [fuentes.md](fuentes.md), especialmente los apartados A, B, D, H, J, K y M.
