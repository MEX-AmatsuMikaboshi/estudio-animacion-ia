# T25 · Criterio antes de dibujar

[DECISIÓN DE DISEÑO] Mantengo la mano v15 c3 en CPU y el planeador de T23, con un tope de 8 % de repasos por vista. Cada objeto se arma una vez en el director. Se conserva la ubicación de todas las piezas al mover la cámara.

- Por objeto, ocho giros separados por 45° en cada una de tres alturas. La animación empieza con el dibujo que se va trazando, da una vuelta, sube mientras gira, da otra vuelta desde arriba y termina casi en cenital.
- Como en T22, el peor error medio de forma por vista debe quedar en 2 % o menos del tamaño dibujado. Mido cada trazo contra su propia guía visible. En ambas vueltas se vuelve a proyectar la construcción en la posición inicial y se exige un error de regreso de 1 % o menos. Con la misma semilla, la imagen de regreso debe ser idéntica.
- Para cada guía y píxel con tinta que pueda cruzarse con otra pieza, comparo el recorte por rayos con las caras proyectadas y su profundidad. Se requieren cero desacuerdos con la tolerancia de T24. La carcasa del carrito debe tapar parte de las ruedas. Cada pata y cada rueda debe tener un intervalo o cuadro sin guía visible y volver a mostrar tinta durante la primera vuelta, contando la vuelta como un ciclo.
- Guardo las medidas por vista y por cuadro, y verifico tamaño, duración y cuadros de MP4 y GIF. Abro la hoja y la tira de cada objeto para ver reconocibilidad, recortes y uniones. El juez de naturalidad y la revisión externa no forman parte de esta tarea.

Fuente del límite de repasos y de la comprobación por profundidad: [T23](../contorno_limpio/criterio.md) y [T24](../escena_permanencia/criterio.md).
