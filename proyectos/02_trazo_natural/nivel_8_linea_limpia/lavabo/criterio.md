# Criterio de prueba del lavabo

**[DECISIÓN DE DISEÑO]** Comparar el boceto v6 y la línea limpia con las mismas piezas, cámaras y semilla. La línea limpia conservará una parte del gesto aprendido y fijará cruces, esquinas y cierres a la construcción.

- **Continuidad.** Muestrear la guía visible en el PNG de cada modo. Contar corridas sin tinta suficientemente oscura que midan al menos 2 px a 1080p. Medir también los cierres extremos de las curvas que la cámara ve completas. Quedan fuera las partes tapadas y las puntas recortadas junto a la oclusión.
- **Suavidad.** Remuestrear una curva larga a paso uniforme. Comparar el cambio de dirección entre pasos del borde de la taza, en grados, con el mismo paso espacial para ambos modos.
- **Detalle.** Medir el canto, la boquilla, las juntas y la rejilla en el dibujo final de 1920 × 1080. Conservar por vista la distancia proyectada y el contraste obtenido. Para distinguir dos líneas debe haber al menos 2 px entre sus centros, las dos deben oscurecer el fondo y el centro del hueco debe ser más claro. Revisar visualmente el recorte y las vistas de canto. Todas las medidas corresponden al encuadre ensayado.
- **Visibilidad.** Comparar los rayos en 3D con la profundidad sobre el papel para guías y tinta de ambos modos. El desagüe debe quedar oculto desde abajo. El giro tiene que regresar a la misma imagen.
