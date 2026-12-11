# T35 · Primer árbol construido en 3D

[DECISIÓN DE DISEÑO] Árbol inventado a media distancia, con un tronco ligeramente inclinado, cuatro ramas ahusadas y cinco masas de copa. La cámara gira con una elevación fija de 10°. El director v6 proyecta los perfiles del árbol y la mano v15 c3 dibuja cada vista en CPU. Las formas y los solapes siguen el método general del boceto de Laws. [Demostración del roble](https://johnmuirlaws.com/draw-a-tree-oak/)

- [Ver el giro en MP4](vuelta.mp4) · [GIF](vuelta.gif)
- [Ocho vistas en una hoja](tira.png) · [Construcción y contorno lado a lado](construccion.png)

| Prueba del boceto | Resultado |
|---|---|
| Construcción | **APROBADA.** [MEDIDO] Nueve uniones dentro de su pieza de soporte. El tronco parte del piso y se afina hacia arriba. |
| Giro y retorno | **APROBADA.** [MEDIDO] 73 cuadros a 12 dibujos por segundo. En el retorno, el error máximo de los anclajes fue de 0 px y la imagen de origen es idéntica píxel por píxel. |
| Visibilidad de las guías | **APROBADA.** [MEDIDO] Cero desacuerdos en 3 744 050 comparaciones entre el recorte del director y el verificador independiente de T26. Las cuatro ramas desaparecieron por completo y reaparecieron al menos una vez. La izquierda reaparece a 105° y la derecha a 285°. |
| Forma de la tinta | [MEDIDO] En la peor vista, el desvío medio de los puntos firmes fue de 0,271 % del tamaño de la escena usado por el planeador. El peor percentil 95 por vista fue de 0,818 %. El modelo de la mano hizo los 4 286 trazos, contando construcción y contorno. |
| Naturalidad de follaje y examen de nivel | **NO EJECUTADA.** Falta una referencia humana de árboles, una segunda copa, la flor y el juez reentrenado. |

Al abrir las hojas vi que la copa tapa las ramas y cambia de perfil durante el giro. Se lee como un árbol sencillo. El follaje aún parece una sucesión de volúmenes redondos y hay uniones de tinta que se abren a la altura de la copa. En una siguiente prueba, conviene variar la forma de cada masa y dibujar grupos de trazos que sugieran hojas. El boceto queda para revisión del usuario.

Para regenerar los archivos desde la raíz del estudio:

```powershell
python -I -B proyectos/02_trazo_natural/escalon_3_organico/arbol_piloto/generar.py
```

La semilla y cada vista están en [mediciones.json](mediciones.json). Las piezas y sus perfiles están en [modelo.json](modelo.json). El regreso idéntico se mide antes de comprimir el MP4.
