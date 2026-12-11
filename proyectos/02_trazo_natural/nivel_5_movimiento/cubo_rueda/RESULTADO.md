# T28 · El cubo con la carita que rueda

El cubo avanza hacia la derecha con cuatro vuelcos de 90°. En el primero, la cara dibujada cae hacia el suelo. Después vuelve a verse en la misma cara del cubo, que ya se ha desplazado. Los dos videos usan 24 cuadros por segundo y un dibujo por cada dos cuadros. [Criterio fijado antes de dibujar](criterio.md)

| Toma | Video | Tira de diez dibujos |
|---|---|---|
| Cámara fija | [fija.mp4](fija.mp4) | [Tira fija](tira_fija.png) |
| Cámara que gira alrededor | [orbita.mp4](orbita.mp4) | [Tira en órbita](tira_orbita.png) |

## Examen de la animación

Los números de la tabla son **[MEDIDO]**. Los cuadros se cuentan desde cero.

| Prueba | Cámara fija | En órbita | Estado de la prueba |
|---|---|---|---|
| Apoyo | El mayor error en los extremos de la arista fue 2,48 × 10⁻¹⁶ lados. El vértice más bajo quedó a −1,11 × 10⁻¹⁶ lados del plano por redondeo. | Mismo movimiento del cubo y mismos errores. | APROBADA |
| Espaciado | Los asientos se dieron en 0, 18, 36, 54 y 72, a un lado de distancia entre sí. Cada giro avanzó 3,09° en su primer paso, 14,94° en el paso central y 3,09° en el último. | Mismos asientos y pasos de giro. | APROBADA |
| Visibilidad | 11 686 muestras y cero desacuerdos. La carita se ve en 0–11 y 48–73. | 11 811 muestras y cero desacuerdos. La carita se ve en 0–13 y 32–73. | APROBADA |
| Regreso | Los 311 puntos homólogos vuelven con 0 lados y 0 px de error tras descontar el avance de cuatro lados y proyectar desde la cámara inicial. | Mismo regreso medido con la cámara inicial. | APROBADA |
| Exposición en dos | 74 cuadros consecutivos a 24 fps. Los 37 pares del MP4 decodificado tienen imágenes idénticas dentro de cada par. | 74 cuadros a 24 fps y 37 pares idénticos. | APROBADA |

[MEDIDO] Al asentarse con la carita hacia abajo en el cuadro 18, la máscara de la carita quedó vacía en ambas tomas. Hubo cero píxeles firmes fuera de la cara visible más allá de un píxel de su borde. Se comprobó la visibilidad contra la profundidad de los triángulos de la caja y el plano del piso. El peor error medio del contorno respecto de las aristas calculadas fue de 0,75 % en cámara fija y 0,79 % en órbita, en proporción al tamaño proyectado del cubo. La mano hizo los 2 616 trazos firmes de la caja. [Mediciones por dibujo con cámara fija](mediciones_fija.json) · [Mediciones en órbita](mediciones_orbita.json) · [Programa del examen](medir_rueda.py)

En la tira fija se ve la carita achatada por la perspectiva cerca del suelo en el cuadro 10. En el 48 aparece primero en una franja estrecha y en el 54 se lee en la cara superior. En órbita se alcanza a leer antes, por el costado del 32. Los trazos oscuros conservan pequeñas ondulaciones y algunas puntas se pasan de la esquina, especialmente en vistas de canto. El piso claro permite seguir el punto de apoyo al inclinarse.

## Naturalidad del trazo

| Toma | Trazos de la mano en la prueba | Exactitud equilibrada del juez | Naturalidad |
|---|---:|---:|---:|
| Cámara fija | 1 255 | 88,9 % | 84,7/100 |
| En órbita | 1 361 | 89,0 % | 83,8/100 |

[MEDIDO] El juez se entrenó cuatro épocas en CPU con 7 974 contornos de OpenSketch y 2 713 trazos del cubo dibujados con otras semillas y cámaras. En la prueba acertó en 85,9 % de los 12 323 contornos humanos reservados y en 92,0 % y 92,1 % de los trazos de cámara fija y en órbita, respectivamente. La naturalidad del grupo humano reservado fue 86,3/100. El rasgo con mayor diferencia en las dos tomas fue la cantidad de picos de velocidad por unidad de recorrido. El juez compara contra contornos de varios objetos y se usa como diagnóstico del ejercicio. **Revisión externa NO EJECUTADA.** [Examen numérico](examen.json) · [Entrenamiento](juez_entrenamiento.json) · [Referencia de OpenSketch](../../datos/opensketch/LEEME.md)

[MEDIDO] En mi revisión de la hoja a ciegas acerté en 16 de 24 trazos. Antes de abrir la clave elegí como trazos de la mano las celdas 3, 4, 5, 7, 9, 10, 12, 14, 17, 19, 21 y 24. Algunas curvas suaves y ganchos de entrada dieron pistas, con equivocaciones en ambos grupos. La hoja mezcla doce aristas de esta animación con doce trazos casi rectos de cuadrados humanos y los dibuja con el mismo grosor. Es una muestra visual pequeña. [Hoja a ciegas](hoja_a_ciegas.png) · [Misma hoja rotulada](hoja_rotulada.png) · [Clave](clave.json) · [Quick, Draw! Dataset, Google Creative Lab, CC BY 4.0](https://github.com/googlecreativelab/quickdraw-dataset)

## Diagnóstico de la pelota de T27 para T11

[MEDIDO] Se reprodujeron los 36 dibujos de la toma fija A y su nota de 74,8/100 con la misma semilla. La guía era un contorno cerrado. El planeador lo ejecutó con 20 trazos por dibujo y ninguno de los 720 trazos terminó a una distancia del inicio menor o igual al 5 % de su recorrido. [Diagnóstico por rasgo y programa](diagnostico_T27.json) · [Cómo se midió](diagnostico_rebote.py)

| Cambio ensayado en los mismos cuadros | Naturalidad |
|---|---:|
| Guía cerrada tal como está en T27 | 74,8/100 |
| Atenuar la ondulación normal arriba y conservar los tiempos | 76,1/100 |
| Reducir a 75 % el tamaño proyectado de la guía | 76,4/100 |
| Ampliar a 125 % el tamaño proyectado de la guía | 76,1/100 |
| Dar al planeador la misma silueta como dos arcos abiertos | 81,3/100 |

[MEDIDO] El ensayo de dos arcos produjo 648 trazos en vez de 720. La nota de velocidad al final pasó de 63,0 a 87,9 y la de la velocidad de los extremos comparada con la parte central subió de 63,0 a 88,6. En el ensayo de ondulación, el desvío normal cuadrático medio arriba bajó de 0,41 a 0,33 px. La manera de entregar la guía al planeador produjo el mayor cambio en esta toma. Queda por comprobar con otras semillas y cámaras si los arcos conservan el cierre, la forma y el ritmo de la pelota. Los videos de T27 siguen disponibles en su carpeta. [Resultado de T27](../pelota_rebota/RESULTADO.md)

## Cómo repetirlo

[DECISIÓN DE DISEÑO] La carita de T21 se puso en la cara derecha de la caja y se dibujó una sola vez en su plano con la mano. Su posición, grosor y recorte se proyectan sobre la cara en cada pose. El ritmo de cada vuelco usa el mismo tipo de entrada y salida lentas que el código de cámara del director. Se usaron el director v5, la mano v15 c3 en CPU y trazos claros para el suelo. [Criterio y cálculos](criterio.md) · [Marca de T21](../../nivel_4_3d/lo_que_no_se_ve/cubo.json)

Los comandos se corren desde esta carpeta. Cada uno regenera sus salidas.

```powershell
python -I rodar.py fija
python -I rodar.py orbita
python -I diagnostico_rueda.py --entrenar
python -I diagnostico_rebote.py
```

Para volver a medir con el juez guardado se usa `python -I diagnostico_rueda.py`.
