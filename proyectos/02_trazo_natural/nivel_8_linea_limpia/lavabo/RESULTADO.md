# T36 · El lavabo en línea limpia

El pulido posterior cierra los cortes del caño en las seis vistas y el giro. También incluye el diagnóstico del juez de sólidos. [Resultados del pulido](pulido/RESULTADO.md)

El canto de la cubierta y el borde ovalado se leen de un solo vistazo. En las tomas altas se distinguen las tres barras de la rejilla. Desde el plano bajo la taza cubre su interior y queda a la vista la panza de la pieza. En el recorte ampliado de la boquilla se ven cortes pequeños en el interior de la curva del caño.

[Boceto y línea limpia, seis vistas](boceto_y_linea.png) · [Detalles ampliados](detalle.png) · [Giro a 1080p](giro_limpio.mp4) · [Tira de ocho cuadros](tira.png).

## Lo que medí

| Prueba | Resultado |
|---|---|
| Continuidad de la tinta, seis vistas | **[MEDIDO]** 417 → 6 cortes de 2 px o más sobre las guías visibles. Su longitud total bajó de 9 188,4 a 14,8 px. Cada corte del modo limpio quedó dentro de 2,5 px. |
| Suavidad en el borde de la taza | **[MEDIDO]** 12,69° → 5,35° de cambio de dirección. Es la mediana entre vistas del percentil 95, a pasos de 4 px del dibujo. |
| Cierres visibles | **[MEDIDO]** 338 curvas completas con 0 px de separación entre sus extremos en la hoja y el giro. |
| Visibilidad y regreso | **[MEDIDO]** 4 806 114 comparaciones de guías y tinta, con 0 desacuerdos entre el rayo en el espacio y la profundidad en el papel. Los dos giros regresan a su primer dibujo con la misma imagen píxel por píxel antes de codificar. |
| Giro decodificado | **[MEDIDO]** 110 cuadros de 1920 × 1080 a 12 cuadros/s. Quedaron 77 cortes medidos en el video fuente, repartidos a lo largo del giro y de 2,5 px como máximo. |

**[MEDIDO]** El detalle más pequeño distinguible entre los que ensayé fue una barra de rejilla de **2,4 mm**. En la hoja aparece con una separación proyectada de 2,0 a 2,3 px según la vista. En el MP4, al menos una de las barras se distingue en **51 de 110 cuadros**, desde 2,02 px. La separación de 3,29 mm en la boquilla se lee en 100 de 110. Canto y junta de la base se distinguen en los 110. La legibilidad se comprobó en los cuadros decodificados con separación, contraste y visibilidad geométrica. Estos valores dependen del encuadre.

**[DECISIÓN DE DISEÑO]** La pasada recupera una parte del movimiento lateral y de la presión de la mano, con una guía 3D firme en las esquinas y los cierres. La comparación usa las mismas cámaras, semilla y piezas en ambos lados. El catálogo y su modo habitual siguen disponibles a través del director v6. El caño tiene una boquilla hueca, el desagüe lleva un aro y tres barras, y el canto y la junta tienen líneas ancladas a las superficies. Sus medidas pequeñas forman parte del diseño del dibujo.

Las pruebas de cierre de curvas completas, suavidad comparada, visibilidad y decodificación están **APROBADAS** en este encuadre. La prueba de eliminar todos los cortes visibles quedó **FALLIDA**. Queda pendiente pulir las pequeñas interrupciones en siluetas parciales del caño y la unión de la base en algunos ángulos. La revisión visual fue local. La revisión externa y el juez de naturalidad quedaron **NO EJECUTADOS** en esta prueba de acabado.

## Reproducir

Desde la raíz del estudio, en CPU:

```powershell
python -B -I proyectos/02_trazo_natural/nivel_8_linea_limpia/lavabo/generar.py
```

[Medidas por cuadro y resumen](medidas.json) · [Criterio](criterio.md) · [Fuentes](../../../../investigacion/14_trazo_natural/linea_limpia/fuentes.md).
