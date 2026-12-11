# T32 · Cómo comprobar el contacto del cepillo

[DECISIÓN DE DISEÑO] El cepillo baja, talla de ida y vuelta a la misma altura, se levanta y recupera las cerdas rectas. Habrá una cámara fija y cada dibujo ocupará dos cuadros a 24 cuadros por segundo. La superficie es el plano y = 0. Las dimensiones y tiempos corresponden al ejercicio. La prueba usa un cepillo sencillo con cerdas individuales.

## Pruebas fijadas antes de dibujar

| Prueba | Condición |
|---|---|
| Contacto y no penetración | La parte más baja de cada cerda, incluido el radio de su punta, queda a 0,0001 cm o más cerca del plano en los instantes con contacto previsto. Ninguna parte queda debajo más de 0,0001 cm. Se comprueban 1 001 instantes, todos los dibujos y todos los segmentos de cada cerda. |
| Curvatura y largo | El ángulo de la tangente sigue la forma cuadrática de una varita empotrada con carga en la punta. Se contrasta con diferencias entre puntos, con tolerancia de 2° por segmento y error relativo de largo de 0,2 % o menos. Todas las puntas desplazan al menos 20 % de su largo al tallar en cada sentido y quedan detrás del movimiento en muestras a mitad de cada recorrido. |
| Recuperación | Tras soltar, las puntas recuperan su posición bajo la raíz y el ángulo máximo queda en 0,5° o menos al terminar la recuperación. Se comprueba que existe al menos un dibujo suspendido con flexión residual, antes de llegar a recto. |
| Visibilidad y dibujo | Registrar el contraste de guías por rayos y por profundidad que usa el director v6. Tolerancia de forma del estudio de 2 % de error medio por dibujo, frente a la guía. Inspeccionar el MP4 decodificado y una tira con la bajada, ambos arrastres, el cambio de dirección, el despegue y el final. |
| Naturalidad | Medir con el tiempo de la mano y reportar el control humano de OpenSketch. Medir por separado las cerdas largas visibles que admiten la medida. Registrar cuántos trazos dibuja la mano y cuántos el respaldo del motor. La medida es diagnóstica. |

[CÁLCULO] La punta en contacto es una esfera de radio r con centro en y = r. La cerda parte empotrada en el cepillo y se curva hacia atrás durante el arrastre. La superficie y las cerdas conservan sus posiciones 3D incluso si una cámara no las ve. Los detalles del modelo quedan en la investigación y en el script.
