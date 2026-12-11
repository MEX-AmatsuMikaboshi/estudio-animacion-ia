# T38 · Árbol piloto en línea limpia

[Hoja de ocho vistas](hoja_vistas.png) · [Muestra a 1080p](muestra.png) · [Giro](giro_1080p.mp4) · [Tira del video decodificado](tira_video.png) · [Medidas](medidas.json)

La copa tiene siete masas de tamaños distintos. Vi cómo una masa oscura pasa al frente al ver el árbol por detrás y cómo en otros ángulos asoman las dos horquetas. El tronco se inclina y se abre en raíces. La corteza y el follaje se leen mejor al abrir la imagen a tamaño completo. Algunas raíces se ven puntiagudas de costado.

[DECISIÓN DE DISEÑO] Se conservaron las cuatro ramas principales del piloto y se añadieron dos horquetas y tres raíces. Las siluetas cerradas siguen la profundidad del modelo. La mano v15 c3 dibuja el detalle interior y T36 afina las puntas. El follaje se construyó en masas irregulares superpuestas siguiendo el ejercicio de árbol a media distancia. [Boceto piloto](../arbol_piloto/tira.png) · [Método de John Muir Laws](https://johnmuirlaws.com/draw-a-tree-oak/)

| Prueba | Resultado |
|---|---|
| Construcción y solape | **APROBADA.** [MEDIDO] Las siete masas contienen la punta de su soporte. Cada masa apareció parcialmente tapada por otra en al menos cuatro de las once vistas donde se midieron los solapes. |
| Uniones | **APROBADA.** [MEDIDO] Se observaron las nueve uniones. Cero píxeles de hueco en 57 633 muestras de la cobertura de las uniones proyectadas. |
| Visibilidad | **APROBADA.** [MEDIDO] Cero desacuerdos en 4 320 puntos de detalle comparados entre el cálculo de pantalla y los rayos 3D. |
| Línea fina | **APROBADA.** [MEDIDO] El grosor más fino ensayado fue de 0,72 px nominales. Se distinguieron 312 de 319 tramos de ese grosor en las imágenes brutas y 498 de 512 en el MP4. Al menos un tramo se distinguió en cada uno de los 98 cuadros decodificados. |
| Mano y retorno | **APROBADA.** [MEDIDO] La mano produjo 6 337 de los 6 461 trazos interiores del planeador en 60 vistas. La vuelta tiene 49 dibujos expuestos dos veces, a 1920 × 1080. Al regresar, los anclajes tuvieron 0 px de diferencia y la imagen bruta fue idéntica. |
| Naturalidad de nivel | **NO EJECUTADA.** Falta una referencia de trazos humanos de follaje comparable a este dibujo. |

Regenera los archivos en CPU desde la raíz del estudio. [Criterio](criterio.md)

```powershell
python -I -B proyectos/02_trazo_natural/escalon_3_organico/generar_linea_limpia.py arbol
```

## Referencia humana · vuelta 37

**BLOQUEADA** para la copa y las ramas. El OpenSketch local contiene productos industriales y el subconjunto de Quick, Draw! solo ofrece la categoría de hoja. Para comparar las masas superpuestas y el gesto en perspectiva falta una referencia humana de follaje en línea limpia con posición y tiempo por punto. [Método, medidas y fuentes](../referencia_humana/RESULTADO.md).
