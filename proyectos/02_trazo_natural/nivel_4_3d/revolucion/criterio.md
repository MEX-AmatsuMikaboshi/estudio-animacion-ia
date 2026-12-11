# T26 · Examen de objetos de revolución

[DECISIÓN DE DISEÑO] Las pruebas se fijan antes de dibujar. Los guiones describen un florero hueco, un vaso con pared y fondo y un foco cerrado. El director hace una hoja de 8 giros a cada una de 3 alturas (−20°, 0° y 55°) y una animación de cada objeto, con entrada trazo por trazo, vuelta a la altura de los ojos, ascenso, vuelta desde arriba y cierre casi cenital. Las cámaras y el tamaño del lienzo se conservan durante cada vuelta. Se usa la mano v15 c3 en CPU y los ajustes de T23 y T11.

| Prueba interna | Condición |
|---|---|
| Forma | En cada vista y cuadro de cámara, distancia media de los puntos firmes dibujados por la mano a su guía calculada ≤ 2 % del tamaño proyectado del objeto. Se informa también el percentil 95 y la distancia máxima. |
| Visibilidad | Cero desacuerdos, cuadro por cuadro, al comparar cada muestra de silueta, boca y base con una comprobación independiente. La prueba que decide el dibujo usa las entradas y salidas por los lados calculados a partir del perfil. La comprobación independiente busca si algún tramo anterior del rayo queda dentro del material, en coordenadas de radio y altura. El mismo margen de profundidad se aplica a ambas. Se comprueba que el fondo interior de los recipientes desaparece y vuelve a verse al subir la cámara. |
| Continuidad | Las ramas de la silueta calculada deben formar recorridos cerrados en 3D antes del recorte. Se construye además una referencia del perímetro exterior proyectando los tramos del perfil por separado. No debe quedar ningún punto del perímetro a más de 5 px de tinta firme en un lienzo de 480 px. Ningún punto firme de los trazos base debe alejarse de su propia guía más del 2 % del tamaño proyectado. |
| Vueltas y archivos | Cada giro completo vuelve a la misma proyección e imagen. El último cuadro de la entrada coincide con el dibujo completo. Se abren hojas y tiras y se decodifican los MP4 y GIF. |

La tinta tenue representa construcción oculta. Se informa por separado de la tinta firme. El juez de naturalidad no forma parte de este examen de geometría.
