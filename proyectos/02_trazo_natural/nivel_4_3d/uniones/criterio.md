# T11 · Limpieza de uniones

Se compara el pintado vigente de T23 y T25 en el libro, la silla y el carrito, con ocho giros y tres alturas por objeto. Se reutilizan las cámaras y semillas previas, la mano v15 c3 en CPU y el límite de repasos de T23.

[DECISIÓN DE DISEÑO] El ajuste se prueba en el pincel. El ensayo conserva las coordenadas, el tiempo, los cortes por profundidad y los repasos. La presión medida en OpenSketch orienta cuánto afinar el trazo secundario. En los bocetos de referencia, las uniones se estiman por la cercanía y el ángulo de dos extremos.

La carga se mide como la suma de oscuridad (255 menos el canal rojo, dividida por 255) en vecindades fijas generadas a partir de las guías. También se cuentan píxeles oscuros (rojo menor que 140), cortes con dos bandas de tinta y cortes sin tinta a menos de 3 px del centro. Se informa por separado cuando el doble coincide con otra arista de la construcción. La medida de naturalidad de T23 evalúa movimiento y tiempos. La inspección visual evalúa el cambio de presión.

[DECISIÓN DE DISEÑO] Se regenera el video de un objeto si baja al menos 5 % la carga conjunta en las uniones, la proporción de dobles aislados y la de cortes sin tinta suben como máximo 0,5 puntos porcentuales cada una y la inspección conserva la lectura de la forma. Cada cámara debe mantener el control de visibilidad y error de forma de su tarea previa. En la animación se comprueban también la entrada, los regresos de cámara y la codificación. El juez y la revisión externa corresponden a los exámenes de nivel.
