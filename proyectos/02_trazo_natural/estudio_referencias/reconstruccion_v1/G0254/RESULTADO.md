# Reconstrucción v1 · La silla blanca de Kiki (G0254)

7 de diciembre de 2026 · la hizo Claude, a pedido del usuario. Es la misma herramienta que la silla de Kiki de la cruz (G0256), en otra silla de la misma película. [Silla de Kiki G0256](../G0256/RESULTADO.md)

## Ábrelo en este orden

1. **La comparación.** La silla blanca reconstruida junto a nuestras dos sillas, desde las mismas tres cámaras y a la misma escala, con la tabla de medidas. [Comparación](comparacion.png)
2. **La vuelta.** La silla girando completa. Es dibujo nuestro: no lleva píxeles de Ghibli. [Video](vuelta.mp4) · [8 vistas](hoja_vistas.png)
3. **El encaje (privado).** El dibujo de Ghibli, el modelo encima, el modelo solo con la misma cámara y el lado que no se ve. [Lámina privada](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G0254/lamina.png)

## Cómo se hizo

- **Silla por piezas:** 4 patas, asiento con faldón, 2 postes, riel y larguero de atrás. Esta silla no tiene panel ni cruz: su respaldo es un adorno recortado (volutas y un óvalo), que se dibuja como figura plana y no se mide. [DECISIÓN DE DISEÑO]
- **Marcas a mano.** Claude marcó 10 esquinas y 18 aristas sobre ampliaciones ×4 con rejilla. La silla está pintada de blanco y casi no tiene línea de tinta, así que se compara contra la **frontera de color** (blanco contra fondo). [Marcas](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G0254/anotaciones.json)
- **Ajuste.** Primero contra las marcas, probando varias cámaras de salida. Después se intenta afinar contra la frontera de color. Desde esta versión **se queda la mejor ronda y no la última**. Aquí ganó la de "sin afinar": las 4 rondas de afinado empeoraban el encaje.
- **Escala.** Se SUPONE el asiento a 450 mm del piso [SUPUESTO]; lo demás son proporciones medidas.
- **La silla se ve casi de espaldas** y un poco desde arriba (6°). La cámara quedó a unos 5.8 m, con un lente largo.

## Qué tan bien encaja [MEDIDO]

- **Marcas:** error medio de **1.59 px**, con un ruido estimado de 1.51 px.
- **Frontera de color:** la mediana de distancia de las aristas visibles a la frontera es 2.0 px, y el 50 % queda a 2 px o menos. El modelo explica el **90 %** de la frontera de la silla.
- **Lo que menos encaja:** los topes de los dos postes (7.3 y 6.4 px). En el dibujo los postes no terminan en un corte recto: se funden con la cresta curva del respaldo, y nuestro modelo los corta planos.

## Lo que se aprende de cómo está dibujada

- **Desde atrás casi no hay perspectiva de fondo.** Con un lente largo y la silla de espaldas, el fondo del asiento no se puede medir: sale de una suposición (la proporción de la silla G0256). Pasa lo mismo con si las patas se abren hacia adelante o hacia atrás. [CÁLCULO]
- **El respaldo se inclina 10.8°** hacia atrás, mucho más que el de la silla G0256 (2.7°). Ese ángulo sí lo dicen los postes.
- **Postes que se funden con el respaldo.** El dibujante no cierra los postes con una línea: los continúa en la curva de arriba. Es una forma de dibujar el remate que nuestro modelo todavía no tiene.

## La silla blanca de Kiki en números

- Alto total **979 mm** (2.17 veces el alto del asiento). Ancho de **407 mm** entre patas traseras y **418 mm** entre delanteras: casi recta.
- Patas traseras de **39 mm** de ancho. Riel del respaldo a 583 mm del piso y larguero de atrás a 141 mm.
- **Contra nuestras sillas:** la del catálogo es mucho más ancha (648 mm) y de patas más gruesas (79 mm). La **silla de barrotes** (420 × 446 mm, patas de 36 mm) se le parece en ancho y en patas, pero tiene respaldo recto y más bajo (900 contra 979 mm). [Comparación](comparacion.png) · [Datos](comparacion.json)

## Todas las medidas, con lo que la imagen sí dice y lo que no

"Error típico" sale de cuánto se movería cada medida sin empeorar el encaje (cálculo linealizado sobre las marcas, con un ruido estimado de 1.51 px). Las que dicen **poco** las completa una suposición suave: no hay que tomarlas como regla.

| Parte | Medida | Valor | Error típico | ¿Lo dice el dibujo? |
|---|---|---:|---:|---|
| Asiento | grueso del asiento | 35.7 mm | ±29.7 mm | **poco** (lo completa una suposición suave) |
| Asiento | vuelo del asiento a los lados | 10.0 mm | ±37.5 mm | **poco** (lo completa una suposición suave) |
| Asiento | vuelo del asiento atrás (hacia el respaldo) | -0.1 mm | ±59.4 mm | **no**: [SUPUESTO] el vuelo del asiento hacia atrás no se ve; se supone al ras de las patas traseras |
| Asiento | vuelo del asiento al frente | 0.0 mm | ±40.0 mm | **poco** (lo completa una suposición suave) |
| Asiento | alto del faldón bajo el asiento | 39.6 mm | ±29.8 mm | **poco** (lo completa una suposición suave) |
| Asiento | remetido del faldón respecto a la cara de la pata | 4.3 mm | ±15.0 mm | **poco** (lo completa una suposición suave) |
| Cuerpo | ancho exterior entre patas traseras, bajo el asiento | 406.6 mm | ±16.0 mm | sí |
| Cuerpo | ancho exterior entre patas delanteras, bajo el asiento | 418.0 mm | ±14.7 mm | sí |
| Cuerpo | fondo exterior entre patas, bajo el asiento | 370.3 mm | ±177.7 mm | **no**: [SUPUESTO] la vista casi de espaldas no deja medir el fondo; se toma la proporción fondo/ancho de la silla de Kiki G0256 (343/380 = 0.90), de la misma película |
| Patas traseras | pata trasera: ancho (x) arriba | 39.2 mm | ±4.3 mm | sí |
| Patas traseras | pata trasera: fondo (z) arriba | 58.8 mm | ±34.0 mm | **poco** (lo completa una suposición suave) |
| Patas traseras | pata trasera: adelgazamiento abajo (abajo/arriba) | 0.905 | ±0.13 | **poco** (lo completa una suposición suave) |
| Patas traseras | pata trasera: abre hacia afuera en el piso | -2.2 mm | ±2.9 mm | sí |
| Patas traseras | pata trasera: abre hacia atrás en el piso | -0.6 mm | ±43.0 mm | **no**: [SUPUESTO] desde atrás no se ve si las patas traseras se abren hacia atrás; se suponen casi rectas |
| Patas delanteras | pata delantera: ancho (x) arriba | 32.2 mm | ±6.2 mm | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: fondo (z) arriba | 78.3 mm | ±33.9 mm | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: adelgazamiento abajo | 1.137 | ±0.246 | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: abre hacia afuera en el piso | 0.6 mm | ±4.8 mm | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: abre hacia el frente en el piso | 0.6 mm | ±45.9 mm | **no**: [SUPUESTO] desde atrás no se ve si las patas delanteras se abren hacia el frente; se suponen casi rectas |
| Respaldo | poste del respaldo: grosor arriba / abajo | 0.862 | ±0.181 | **poco** (lo completa una suposición suave) |
| Respaldo | poste del respaldo: inclinación hacia atrás (arriba) | 101.0 mm | ±88.0 mm | **poco** (lo completa una suposición suave) |
| Respaldo | alto total (borde de arriba del panel) | 978.5 mm | ±20.1 mm | sí |
| Respaldo | altura del centro del riel bajo la cruz | 583.2 mm | ±10.2 mm | sí |
| Respaldo | alto del riel bajo la cruz | 39.7 mm | ±5.0 mm | **poco** (lo completa una suposición suave) |
| Respaldo | grueso del riel bajo la cruz | 25.0 mm | ±31.0 mm | **poco** (lo completa una suposición suave) |
| Travesaños de abajo | larguero de atrás: altura del centro | 140.9 mm | ±5.7 mm | sí |
| Travesaños de abajo | larguero de atrás: alto | 23.4 mm | ±5.0 mm | **poco** (lo completa una suposición suave) |
| Travesaños de abajo | larguero de atrás: ancho | 18.6 mm | ±31.0 mm | **poco** (lo completa una suposición suave) |

## Lo que falta

- Un remate de poste que se funda con la cresta del respaldo, para que los topes encajen.
- Medir el adorno del respaldo como pieza (hoy es solo figura plana).
- Otra imagen de la misma silla, de lado, fijaría el fondo sin suponerlo.
