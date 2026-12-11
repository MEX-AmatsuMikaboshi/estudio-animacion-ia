# Reconstrucción v1 · La silla de Kiki (G0256)

7 de diciembre de 2026 · la hizo Claude, a pedido del usuario.

**Qué cambia respecto al medidor v1.** El medidor v1 encimaba NUESTRA silla y solo movía la cámara, así que medía "qué tanto se parece nuestra silla". Aquí se mueven también **las medidas de la silla**: alto del asiento, grosor y apertura de las patas, inclinación del respaldo, cruz, riel y travesaños. Lo que sale es el modelo 3D de **la silla que dibujó Ghibli**, y con él ya se compara contra las nuestras. [Medidor v1](../../medidor_v1/RESULTADO.md)

## Ábrelo en este orden

1. **La comparación.** La silla de Kiki reconstruida junto a nuestras dos sillas, desde las mismas tres cámaras y a la misma escala, con la tabla de medidas. [Comparación](comparacion.png)
2. **La vuelta.** La silla de Kiki girando completa. Es dibujo nuestro: no lleva píxeles de Ghibli. [Video](vuelta.mp4) · [8 vistas](hoja_vistas.png)
3. **El encaje (privado).** El dibujo de Ghibli, el modelo encima, el modelo solo con la misma cámara y el lado que no se ve. [Lámina privada](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G0256/lamina.png)

## Cómo se hizo

- **Silla por piezas.** 4 patas (pueden adelgazar y abrirse), asiento con faldón, 2 postes que siguen a las patas traseras y se inclinan, panel, riel, cruz de dos barras, 2 largueros y un travesaño central en H. Son 39 medidas, más 7 de la cámara (posición, giro y focal). [DECISIÓN DE DISEÑO]
- **Marcas a mano.** Claude marcó 22 esquinas y 28 aristas sobre ampliaciones ×4 y ×5 con rejilla. [Marcas](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G0256/anotaciones.json)
- **Ajuste.** Primero contra las marcas, probando 3 posiciones de salida de la cámara. Después se afina contra las líneas de tinta del dibujo: las aristas ocultas se quitan por profundidad y la tela del asiento queda fuera.
- **Escala.** Con una sola imagen no se sabe el tamaño real. Se SUPONE el asiento a 450 mm del piso [SUPUESTO]; todo lo demás son proporciones medidas.
- **La silla se ve por detrás**, desde la derecha y un poco desde arriba. La cámara quedó a unos 4.0 m. El lado de enfrente de la silla no se ve: sale por simetría y por suposiciones suaves.

## Qué tan bien encaja [MEDIDO]

- **Marcas:** error medio de 2.53 px en una silla de unos 520 px de alto El medidor v1 tenía 11,2 px de encaje simétrico en esta misma silla. Esa medida es otra; la más parecida de aquí, la distancia media de las aristas a la tinta (con tope de 10 px), quedó en 3,5 px.
- **Tinta:** la mediana de distancia de las aristas visibles del modelo a la línea dibujada más cercana es 1.9 px. El 51 % de esas aristas queda a 2 px o menos, y el modelo explica el 96 % de la tinta de la silla (a 5 px o menos).
- **Lo que menos encaja:** la pata delantera izquierda (6,6 px), el travesaño central (5,0 px) y la cara de arriba del riel (4,9 px). En esos lugares el dibujo no es una perspectiva exacta: es dibujo a mano, y eso es justo lo que se quiere aprender.

## La silla de Kiki en números

- Alto total **967 mm** (2,15 veces el alto del asiento). Asiento de **416 × 349 mm**, de 47 mm de grueso, con faldón de 59 mm.
- Patas de unos **35 mm**. Las traseras se abren 5.7° hacia los lados y 5.5° hacia atrás. El respaldo se inclina 2.7° (poco determinado).
- Panel de 156 mm de alto y 401 mm de ancho. Las barras de la cruz miden 27 mm de ancho y los largueros van a 120 mm del piso.
- **Contra nuestra silla del catálogo:** la nuestra es mucho más ancha y pesada. Su asiento mide 1,48 veces el alto del asiento (la de Kiki, 0,92) y sus patas, 79 mm (más del doble). **Nuestra silla de barrotes** se parece más en proporciones (ancho 0,93, patas de 36 mm), pero es más honda (0,99 contra 0,78) y no tiene respaldo inclinado, travesaños ni patas que se abren. [Comparación](comparacion.png) · [Datos](comparacion.json)

## Todas las medidas, con lo que la imagen sí dice y lo que no

"Error típico" sale de cuánto se movería cada medida sin empeorar el encaje (cálculo linealizado sobre las marcas, con un ruido estimado de 2.86 px). Las que dicen **poco** las completa una suposición suave: no hay que tomarlas como regla.

| Parte | Medida | Valor | Error típico | ¿Lo dice el dibujo? |
|---|---|---:|---:|---|
| Asiento | grueso del asiento | 46.7 mm | ±5.3 mm | sí |
| Asiento | vuelo del asiento a los lados | -11.7 mm | ±9.7 mm | **poco** (lo completa una suposición suave) |
| Asiento | vuelo del asiento atrás (hacia el respaldo) | 7.1 mm | ±5.5 mm | **poco** (lo completa una suposición suave) |
| Asiento | vuelo del asiento al frente | -1.5 mm | ±40.0 mm | **poco** (lo completa una suposición suave) |
| Asiento | alto del faldón bajo el asiento | 59.2 mm | ±6.2 mm | sí |
| Asiento | remetido del faldón respecto a la cara de la pata | 2.5 mm | ±15.0 mm | **poco** (lo completa una suposición suave) |
| Cuerpo | ancho exterior entre patas traseras, bajo el asiento | 379.9 mm | ±16.0 mm | sí |
| Cuerpo | ancho exterior entre patas delanteras, bajo el asiento | 439.4 mm | ±20.3 mm | sí |
| Cuerpo | fondo exterior entre patas, bajo el asiento | 343.5 mm | ±25.1 mm | sí |
| Patas traseras | pata trasera: ancho (x) arriba | 34.9 mm | ±4.2 mm | sí |
| Patas traseras | pata trasera: fondo (z) arriba | 33.1 mm | ±5.4 mm | **poco** (lo completa una suposición suave) |
| Patas traseras | pata trasera: adelgazamiento abajo (abajo/arriba) | 0.871 | ±0.115 | **poco** (lo completa una suposición suave) |
| Patas traseras | pata trasera: abre hacia afuera en el piso | 40.4 mm | ±3.1 mm | sí |
| Patas traseras | pata trasera: abre hacia atrás en el piso | 38.5 mm | ±16.4 mm | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: ancho (x) arriba | 36.3 mm | ±10.8 mm | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: fondo (z) arriba | 31.5 mm | ±13.5 mm | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: adelgazamiento abajo | 0.756 | ±0.169 | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: abre hacia afuera en el piso | 14.9 mm | ±6.7 mm | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: abre hacia el frente en el piso | -18.3 mm | ±17.4 mm | **poco** (lo completa una suposición suave) |
| Respaldo | poste del respaldo: grosor arriba / abajo | 0.993 | ±0.157 | **poco** (lo completa una suposición suave) |
| Respaldo | poste del respaldo: inclinación hacia atrás (arriba) | 17.1 mm | ±14.8 mm | **poco** (lo completa una suposición suave) |
| Respaldo | alto total (borde de arriba del panel) | 967.2 mm | ±10.3 mm | sí |
| Respaldo | alto del panel del respaldo | 156.2 mm | ±5.2 mm | sí |
| Respaldo | ancho del panel del respaldo | 401.1 mm | ±19.1 mm | sí |
| Respaldo | grueso del panel del respaldo | 44.8 mm | ±10.2 mm | **poco** (lo completa una suposición suave) |
| Respaldo | panel adelante(-)/atrás(+) respecto al poste | 6.3 mm | ±6.9 mm | **poco** (lo completa una suposición suave) |
| Respaldo | altura del centro del riel bajo la cruz | 536.8 mm | ±5.4 mm | sí |
| Respaldo | alto del riel bajo la cruz | 28.8 mm | ±4.8 mm | **poco** (lo completa una suposición suave) |
| Respaldo | grueso del riel bajo la cruz | 41.6 mm | ±31.0 mm | **poco** (lo completa una suposición suave) |
| Respaldo | ancho de las barras de la cruz | 26.7 mm | ±3.3 mm | sí |
| Respaldo | grueso de las barras de la cruz | 18.0 mm | ±27.5 mm | **poco** (lo completa una suposición suave) |
| Respaldo | la cruz va remetida respecto a la cara de atrás de los postes | 0.3 mm | ±4.4 mm | **poco** (lo completa una suposición suave) |
| Travesaños de abajo | altura de los largueros laterales (centro) | 119.7 mm | ±4.6 mm | sí |
| Travesaños de abajo | alto de los largueros laterales | 30.1 mm | ±10.8 mm | **poco** (lo completa una suposición suave) |
| Travesaños de abajo | ancho de los largueros laterales | 25.5 mm | ±30.0 mm | **poco** (lo completa una suposición suave) |
| Travesaños de abajo | travesaño central: fracción del fondo desde atrás | 0.348 | ±0.429 | **poco** (lo completa una suposición suave) |
| Travesaños de abajo | travesaño central: altura respecto a los largueros | 0.1 mm | ±30.7 mm | **poco** (lo completa una suposición suave) |
| Travesaños de abajo | travesaño central: alto | 17.8 mm | ±8.7 mm | **poco** (lo completa una suposición suave) |
| Travesaños de abajo | travesaño central: ancho | 17.0 mm | ±30.3 mm | **poco** (lo completa una suposición suave) |

## Lo que falta

- **El fondo de la silla es lo menos seguro** (±25 mm). Se confunde con la distancia y la focal de la cámara: es el límite de una sola vista. Si encontramos otro fotograma de esta silla desde otro ángulo, se puede ajustar con las dos imágenes a la vez.
- No se modelan las esquinas redondeadas del panel ni la tela. En la cruz, la barra que baja hacia la izquierda pasa por encima de la otra, como en el dibujo.
- Falta dibujar el modelo con nuestra mano (el trazo humano del catálogo). Por ahora la vuelta usa líneas rectas de computadora.

## Regenerar

```powershell
python -I -B herramientas/reconstruir_silla.py G0256
python -I -B herramientas/salidas_reconstruccion.py G0256
```
