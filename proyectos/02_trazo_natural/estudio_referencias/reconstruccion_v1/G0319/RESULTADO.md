# Reconstrucción v1 · La silla de Arrietty (G0319)

7 de diciembre de 2026 · la hizo Claude, a pedido del usuario. Es la misma herramienta que la silla de Kiki. [Silla de Kiki G0256](../G0256/RESULTADO.md)

## Ábrelo en este orden

1. **La comparación.** La silla de Arrietty reconstruida junto a nuestras dos sillas, desde las mismas tres cámaras y a la misma escala, con la tabla de medidas. [Comparación](comparacion.png)
2. **La vuelta.** La silla girando completa. Es dibujo nuestro: no lleva píxeles de Ghibli. [Video](vuelta.mp4) · [8 vistas](hoja_vistas.png)
3. **El encaje (privado).** El dibujo de Ghibli, el modelo encima, el modelo solo con la misma cámara y el lado que no se ve. [Lámina privada](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G0319/lamina.png)

## Cómo se hizo

- **Silla por piezas:** 4 patas, asiento, 2 postes que suben hasta arriba, una tabla arriba entre los postes, un riel abajo y una tablilla al centro. [DECISIÓN DE DISEÑO]
- **Marcas a mano.** Claude marcó 9 esquinas y 20 aristas sobre ampliaciones ×4. [Marcas](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G0319/anotaciones.json)
- **Primero hubo un error y se corrigió.** La primera versión se marcó en espejo (el lado izquierdo por el derecho) y daba 7.5 px de error. Al voltear las marcas bajó a menos de 3 px.
- **Ajuste solo contra las marcas.** No se afina contra la tinta, porque dentro del contorno de la silla hay líneas de la niña, del cojín y de la mesa que jalan el modelo hacia ellas (con afinado, la mediana llegó a 14 px).
- **Escala.** Se SUPONE el asiento a 450 mm del piso [SUPUESTO]; lo demás son proporciones medidas.
- **La silla se ve casi de lado** (por su lado derecho), un poco de frente y desde arriba (11°). La cámara quedó lejos, a unos 9 m, con un lente muy largo.

## Qué tan bien encaja [MEDIDO]

- **Marcas:** error medio de **2.82 px**, con un ruido estimado de 4.27 px.
- **Tinta:** solo se mide, no se ajusta. La mediana sale alta (15 px), porque muchas aristas del modelo quedan detrás de la niña y de la mesa, donde la tinta es de ellas. Aun así el modelo explica el 91 % de la tinta de la región.
- **Lo que menos encaja:** la arista lejana del poste de cerca (13.4 px) y la tablilla (5.3 px). Esa arista no sigue la perspectiva del resto del poste: puede ser una libertad del dibujante o una marca mal puesta, y hay que revisarla.

## Lo que se aprende de cómo está dibujada

- **De lado no se puede medir el ancho.** Sin ayuda salía un asiento de 243 mm de ancho por 492 de fondo, que no es una silla. Se completó el ancho con una suposición: la proporción fondo/ancho de la silla de Kiki (0.90), con margen amplio porque es otra película. Con eso el asiento queda de **438 × 440 mm**. [SUPUESTO]
- **Respaldo alto y muy inclinado:** 1081 mm de alto total (2.4 veces el alto del asiento) y 10° hacia atrás. Es una silla de comedor rústica, más alta que las de Kiki.
- **Las patas traseras se abren hacia atrás** (43 mm en el piso, unos 6°). Desde el lado esto sí se ve.

## La silla de Arrietty en números

- Alto total **1081 mm**. Asiento de **438 × 440 mm** (el ancho es supuesto).
- Patas de unos **31 a 64 mm**: el grueso de las patas está poco determinado desde este ángulo.
- **Ojo en la vista "De frente" de la comparación:** las patas delanteras aparecen abiertas hacia los lados (53 mm en el piso). Esa medida está poco determinada (±54 mm) y no es dato: desde el lado no se ve cuánto se abren.
- Tabla de arriba de **119 mm** de alto. Riel abajo de ella, con su centro a 696 mm del piso.
- **Contra nuestras sillas:** la del catálogo es más ancha (648 mm) y más baja (868 mm). La **silla de barrotes** se parece en asiento (420 × 446 mm), pero su respaldo es recto y llega a 900 mm. [Comparación](comparacion.png) · [Datos](comparacion.json)

## Todas las medidas, con lo que la imagen sí dice y lo que no

"Error típico" sale de cuánto se movería cada medida sin empeorar el encaje (cálculo linealizado sobre las marcas, con un ruido estimado de 4.27 px). Las que dicen **poco** las completa una suposición suave: no hay que tomarlas como regla. El ancho (W y Wf) lo completa la suposición fondo/ancho = 0.90 ± 0.15.

| Parte | Medida | Valor | Error típico | ¿Lo dice el dibujo? |
|---|---|---:|---:|---|
| Asiento | grueso del asiento | 40.9 mm | ±29.6 mm | **poco** (lo completa una suposición suave) |
| Asiento | vuelo del asiento a los lados | -14.5 mm | ±35.3 mm | **poco** (lo completa una suposición suave) |
| Asiento | vuelo del asiento atrás (hacia el respaldo) | 27.7 mm | ±24.1 mm | **poco** (lo completa una suposición suave) |
| Asiento | vuelo del asiento al frente | 0.0 mm | ±40.0 mm | **poco** (lo completa una suposición suave) |
| Asiento | alto del faldón bajo el asiento | 30.4 mm | ±29.7 mm | **poco** (lo completa una suposición suave) |
| Asiento | remetido del faldón respecto a la cara de la pata | 6.5 mm | ±15.0 mm | **poco** (lo completa una suposición suave) |
| Cuerpo | ancho exterior entre patas traseras, bajo el asiento | 467.2 mm | ±113.2 mm | **poco** (lo completa una suposición suave) |
| Cuerpo | ancho exterior entre patas delanteras, bajo el asiento | 381.5 mm | ±143.0 mm | **poco** (lo completa una suposición suave) |
| Cuerpo | fondo exterior entre patas, bajo el asiento | 411.8 mm | ±40.0 mm | sí |
| Patas traseras | pata trasera: ancho (x) arriba | 43.7 mm | ±18.4 mm | **poco** (lo completa una suposición suave) |
| Patas traseras | pata trasera: fondo (z) arriba | 54.0 mm | ±10.5 mm | **poco** (lo completa una suposición suave) |
| Patas traseras | pata trasera: adelgazamiento abajo (abajo/arriba) | 0.833 | ±0.173 | **poco** (lo completa una suposición suave) |
| Patas traseras | pata trasera: abre hacia afuera en el piso | -26.7 mm | ±15.0 mm | **poco** (lo completa una suposición suave) |
| Patas traseras | pata trasera: abre hacia atrás en el piso | 43.0 mm | ±24.0 mm | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: ancho (x) arriba | 64.5 mm | ±32.1 mm | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: fondo (z) arriba | 31.4 mm | ±19.8 mm | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: adelgazamiento abajo | 1.074 | ±0.333 | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: abre hacia afuera en el piso | 53.0 mm | ±53.6 mm | **poco** (lo completa una suposición suave) |
| Patas delanteras | pata delantera: abre hacia el frente en el piso | 4.3 mm | ±31.3 mm | **poco** (lo completa una suposición suave) |
| Respaldo | poste del respaldo: grosor arriba / abajo | 0.595 | ±0.211 | **poco** (lo completa una suposición suave) |
| Respaldo | poste del respaldo: inclinación hacia atrás (arriba) | 111.0 mm | ±30.8 mm | **poco** (lo completa una suposición suave) |
| Respaldo | alto total (borde de arriba del panel) | 1081.0 mm | ±32.4 mm | sí |
| Respaldo | alto del panel del respaldo | 118.9 mm | ±13.5 mm | sí |
| Respaldo | ancho del panel del respaldo | 390.0 mm | ±215.0 mm | **poco** (lo completa una suposición suave) |
| Respaldo | grueso del panel del respaldo | 8.4 mm | ±63.3 mm | **poco** (lo completa una suposición suave) |
| Respaldo | panel adelante(-)/atrás(+) respecto al poste | 31.4 mm | ±58.1 mm | **poco** (lo completa una suposición suave) |
| Respaldo | altura del centro del riel bajo la cruz | 696.0 mm | ±21.6 mm | sí |
| Respaldo | alto del riel bajo la cruz | 90.0 mm | ±12.8 mm | **poco** (lo completa una suposición suave) |
| Respaldo | grueso del riel bajo la cruz | 46.2 mm | ±30.9 mm | **poco** (lo completa una suposición suave) |
| Respaldo | tablillas del respaldo: ancho | 47.8 mm | ±36.3 mm | **poco** (lo completa una suposición suave) |
| Respaldo | tablillas del respaldo: grueso | 32.4 mm | ±14.3 mm | **poco** (lo completa una suposición suave) |

## Lo que falta

- Otra imagen de la misma silla, de frente o de espaldas, fijaría el ancho sin suponerlo.
- Una máscara de lo que tapa (la niña, la mesa, el cojín) dejaría afinar contra la tinta sin que lo jale.
