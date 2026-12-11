# T38 · Criterio de la planta en línea limpia

[DECISIÓN DE DISEÑO] Una planta en maceta inspirada en *Ficus elastica*. Sus hojas grandes permiten poner a prueba el detalle. Cada hoja tendrá una silueta propia, una nervadura central y laterales más finas, sobre una superficie 3D curva. El tallo y una rama lateral darán alturas y direcciones distintas al follaje. Se reducen las nervaduras visibles para que se puedan separar en pantalla. [National Parks Board, «Foliage»](https://www.nparks.gov.sg/florafaunaweb/flora/2/9/2906) · [Royal Botanic Gardens Victoria, «Treatment»](https://hortflora.rbg.vic.gov.au/taxon/ad8d6830-5340-11e7-b82b-005056b0018f) · [Ellis et al., *Manual of Leaf Architecture*](https://repository.si.edu/handle/10088/93918)

| Prueba | Condición fijada antes de dibujar |
|---|---|
| Construcción | Cada rama lateral nace dentro de su tallo. Cada pecíolo nace dentro de su rama y llega a la base de su hoja. Cada nervadura lateral nace en la central. Comparar coordenadas de ambos elementos. En el retorno, cada anclaje debe regresar a ≤ 0,1 px de su posición inicial. |
| Tinta y solapes | Medir los huecos en los contornos de hoja y las uniones de tallo, pecíolo y hoja donde sean visibles. Se admite la suavidad del antialias de hasta 2 px. Separar del conteo los tramos ocultos, y comprobar que al menos una nervadura se esconde y recupera su identidad en el giro. |
| Detalle en 1080p | En una toma cercana y en el giro completo en 1920 × 1080, probar grosores de 0,45 a 1,40 px. Una lateral se registra como separable si al menos el 70 % de sus muestras centrales permanece visible, la línea mide al menos 12 px en pantalla y el 70 % de sus muestras visibles supera por 12 niveles de gris a ambos lados a 3 px. Medir el grosor aparente de las que pasen y contar en cuántos dibujos se lee cada una, incluidos los cuadros del MP4 decodificado. El mínimo informado describe esta toma, este color y esta compresión. |
| Presentación | Hoja de ocho vistas, imagen cercana en 1080p y video de giro completo. Abrir la hoja, el detalle y una tira extraída del MP4. Revisar un perfil, una vista elevada y los solapes. La naturalidad visual de follaje requiere una referencia humana del mismo motivo para un examen de nivel posterior. |

Esta tarea entrega un prototipo y sus mediciones para revisión del usuario.
