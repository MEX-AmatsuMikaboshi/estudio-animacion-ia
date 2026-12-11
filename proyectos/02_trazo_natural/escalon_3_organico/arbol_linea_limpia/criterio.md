# T38 · Criterio del árbol en línea limpia

John Muir Laws agrupa el follaje de un árbol a media distancia en masas irregulares, de tamaños distintos, y usa sus solapes para mostrar profundidad. El árbol conserva la inclinación y las cuatro ramas principales del piloto. [Demostración ilustrada de Laws](https://johnmuirlaws.com/draw-a-tree-oak/)

[DECISIÓN DE DISEÑO] La copa se compone de mallas onduladas en 3D. Las ramas comparten una silueta de madera. La mano aprendida y el acabado de T36 se aplican a las líneas interiores de follaje y corteza. La silueta continua la define la pieza visible en cada píxel.

- **Construcción.** Cada rama debe empezar dentro de la madre. Cada masa de hojas debe contener la punta de su soporte. Las masas deben tener proporciones distintas y cada una debe quedar parcialmente tapada por otra desde alguna vista.
- **Uniones.** Al comprobar el inicio de cada rama a intervalos de como máximo 0,4 px, no debe aparecer un tramo de fondo mayor de 2 px en la unión. Una rama tapada por follaje cuenta como oclusión. Cada unión debe verse por lo menos una vez en la hoja o la vuelta.
- **Visibilidad.** El recorte analítico en pantalla debe coincidir con la prueba independiente por rayos 3D sobre una muestra de los detalles en cada vista.
- **Detalle.** Medir el trazo más fino que, estando a la vista y con al menos 8 px de largo, oscurezca en al menos 12 grados de gris el 70 % de las muestras de su tramo central en el PNG a escala de salida. Registrar por separado las medidas del MP4 decodificado.
- **Giro.** Entregar hoja de vistas, imagen de muestra y vuelta completa a 1920 × 1080. Al cerrar la vuelta, comprobar que anclajes e imagen bruta coinciden con el inicio. El examen de naturalidad de la copa requiere trazos humanos comparables y queda pendiente de esa referencia.
