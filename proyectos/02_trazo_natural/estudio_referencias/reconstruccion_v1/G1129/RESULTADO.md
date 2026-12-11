# Reconstrucción v1 · La mesa de Porco Rosso (G1129)

7 de diciembre de 2026 · la hizo Claude, a pedido del usuario. Es la misma herramienta de la silla de Kiki, con la mesa como silla sin respaldo. [Silla de Kiki](../G0256/RESULTADO.md)

## Ábrelo en este orden

1. **La comparación.** La mesa reconstruida junto a nuestra mesa del catálogo, desde las mismas tres cámaras y a la misma escala, con la tabla de medidas. [Comparación](comparacion.png)
2. **La vuelta.** La mesa girando completa. Es dibujo nuestro: no lleva píxeles de Ghibli. [Video](vuelta.mp4) · [8 vistas](hoja_vistas.png)
3. **El encaje (privado).** El dibujo de Ghibli, el modelo encima, el modelo solo con la misma cámara y el lado que no se ve. [Lámina privada](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G1129/lamina.png)

## Cómo se hizo

- **Mesa por piezas:** tablero, faldón al frente y a los lados, y 4 patas que pueden adelgazar y abrirse. Son 19 medidas, más 7 de la cámara. [DECISIÓN DE DISEÑO]
- **Marcas a mano.** Claude marcó 9 esquinas y 17 aristas. Las sacó de ampliaciones ×4 y ×5 con rejilla y de perfiles de píxeles (el centro de cada línea de tinta). [Marcas](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G1129/anotaciones.json)
- **Ajuste.** Primero contra las marcas, probando 20 cámaras de salida. Después se afina contra la tinta. La cubeta y la bota de Porco, que tapan partes de la mesa, quedan fuera.
- **Escala.** Se SUPONE el tablero a 720 mm del piso [SUPUESTO]; lo demás son proporciones medidas.
- **La mesa se ve casi de frente**, con el ojo a la altura del tablero: no se ve ni la cara de arriba ni la de abajo. La cámara quedó a unos 3.7 m, un poco a la derecha.

## Qué tan bien encaja [MEDIDO]

- **Marcas:** error medio de 2.09 px en una mesa de unos 330 px de alto.
- **Tinta:** la mediana de distancia de las aristas visibles del modelo a la línea dibujada es 1.7 px, y el 52 % queda a 2 px o menos. El modelo explica el 64 % de la tinta. Es menos que en la silla porque la mesa tiene muchas líneas que no son aristas: vetas de la madera, la orilla de la sombra pintada y dos rayitas en el faldón.
- **Lo que menos encaja:** las bases de las patas de atrás (3.6 a 3.7 px, con peso bajo) y la orilla de atrás del tablero (4.3 px).

## Lo que se aprende de cómo está dibujada

- **El dibujante hizo trampa con las patas de atrás, y se puede medir.** Con el ojo a la altura del tablero, una cámara real pondría la base de la pata de atrás izquierda cerca de y = 805. Está dibujada en y = 861, unos 56 px más abajo. Además va más junta: el ancho entre las patas de atrás sale 455 mm contra 513 mm de las de cerca, y se inclinan hacia adentro. Así la mesa se ve más asentada y "de frente". Por eso el fondo no se puede medir bien y se completó con una suposición (mesa casi cuadrada). [CÁLCULO]
- **La franja oscura bajo el tablero no es una pieza: es sombra pintada.** Cubre por igual la parte de arriba de las patas y del faldón, que quedan al ras.
- **Faldón alto, tablero grueso.** El faldón mide 116 mm de alto (0.16 del alto de la mesa) y el tablero 44 mm. El tablero sobresale 65 mm a cada lado de las patas.

## La mesa de Porco Rosso en números

- Tablero de **644 × 529 mm** (el fondo es supuesto) y **44 mm** de grueso, a 720 mm del piso [SUPUESTO].
- Patas de **57 mm** las de cerca y 48 mm las de atrás, un poco más delgadas abajo.
- **Contra nuestra mesa del catálogo:** la nuestra es de comedor, de 1250 × 750 mm, sin faldón y con patas de 55 mm. La de Porco es una mesita casi cuadrada (0.89 del alto contra 1.67), con faldón alto y tablero grueso. Sirve de modelo para "mesa auxiliar de playa o terraza", que el catálogo no tiene. [Comparación](comparacion.png) · [Datos](comparacion.json)

## Todas las medidas, con lo que la imagen sí dice y lo que no

"Error típico" sale de cuánto se movería cada medida sin empeorar el encaje (cálculo linealizado sobre las marcas, con un ruido estimado de 2.07 px). Las que dicen **poco** las completa una suposición suave: no hay que tomarlas como regla.

| Parte | Medida | Valor | Error típico | ¿Lo dice el dibujo? |
|---|---|---:|---:|---|
| Tablero | grueso del tablero | 44.1 mm | ±2.8 mm | sí |
| Tablero | vuelo del tablero a los lados | 65.2 mm | ±4.2 mm | sí |
| Tablero | vuelo del tablero hacia la cámara (frente) | 52.6 mm | ±17.2 mm | **poco** (lo completa una suposición suave) |
| Tablero | vuelo del tablero hacia atrás | -19.5 mm | ±109.9 mm | **poco** (lo completa una suposición suave) |
| Tablero | alto del faldón bajo el tablero | 115.6 mm | ±3.6 mm | sí |
| Tablero | remetido del faldón respecto a la cara de la pata | 12.3 mm | ±15.0 mm | **poco** (lo completa una suposición suave) |
| Cuerpo | ancho exterior entre las patas de cerca | 513.2 mm | ±14.9 mm | sí |
| Cuerpo | ancho exterior entre las patas de atrás | 454.9 mm | ±17.9 mm | sí |
| Cuerpo | fondo exterior entre patas | 496.0 mm | ±192.1 mm | **no**: [SUPUESTO] mesa auxiliar que se supone casi cuadrada (fondo = ancho); el dibujo no deja medir bien el fondo porque las patas de atrás no siguen una perspectiva exacta |
| Patas de cerca | pata de cerca: ancho (x) arriba | 57.2 mm | ±3.8 mm | sí |
| Patas de cerca | pata de cerca: fondo (z) arriba | 60.7 mm | ±24.8 mm | **poco** (lo completa una suposición suave) |
| Patas de cerca | pata de cerca: adelgazamiento abajo (abajo/arriba) | 0.769 | ±0.091 | **poco** (lo completa una suposición suave) |
| Patas de cerca | pata de cerca: abre hacia afuera en el piso | 11.4 mm | ±6.7 mm | **poco** (lo completa una suposición suave) |
| Patas de cerca | pata de cerca: abre hacia la cámara en el piso | -19.3 mm | ±23.3 mm | **poco** (lo completa una suposición suave) |
| Patas de atrás | pata de atrás: ancho (x) arriba | 47.7 mm | ±6.6 mm | **poco** (lo completa una suposición suave) |
| Patas de atrás | pata de atrás: fondo (z) arriba | 62.8 mm | ±27.7 mm | **poco** (lo completa una suposición suave) |
| Patas de atrás | pata de atrás: adelgazamiento abajo | 0.901 | ±0.164 | **poco** (lo completa una suposición suave) |
| Patas de atrás | pata de atrás: abre hacia afuera en el piso | -31.9 mm | ±12.8 mm | **poco** (lo completa una suposición suave) |
| Patas de atrás | pata de atrás: abre hacia atrás en el piso | -23.0 mm | ±41.8 mm | **poco** (lo completa una suposición suave) |

## Lo que falta

- Una segunda imagen de la misma mesa (otro cuadro de la película) fijaría el fondo sin suponerlo.
- Vetas, sombra pintada y las dos rayitas del faldón son "líneas de acabado": conviene estudiarlas aparte, como lección de dibujo.
