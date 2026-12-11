# Reconstrucción v1 · La taza de atrás de Arrietty (G0339A)

7 de diciembre de 2026 · la hizo Claude, a pedido del usuario. En la misma imagen de Arrietty hay **dos tazas iguales**: la de atrás (G0339A) y la de adelante (G0339B). Se reconstruyeron por separado, sin decirle al programa que son la misma, y luego se compararon. [La otra taza](../G0339B/RESULTADO.md) · [Taza de Kiki](../G0267/RESULTADO.md)

## Ábrelo en este orden

1. **La comparación.** La taza reconstruida junto a nuestra taza y nuestro jarro del catálogo, a la misma escala, con la tabla de medidas. [Comparación](comparacion.png)
2. **La vuelta.** La taza girando completa. Es dibujo nuestro: no lleva píxeles de Ghibli. [Video](vuelta.mp4) · [8 vistas](hoja_vistas.png)
3. **El encaje (privado).** El dibujo, el modelo encima, el modelo solo y el lado que no se ve. [Lámina privada](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G0339A/lamina.png)

## Cómo se hizo

- **Mismo modelo que la taza de Kiki:** cuerpo redondo y asa de curva libre. [Taza de Kiki](../G0267/RESULTADO.md)
- **Marcas a mano**, medidas con perfiles de píxeles y revisadas en ampliaciones ×4 y ×8. Son las siluetas del cuerpo, la orilla de atrás de la boca, las puntas de la elipse de adentro de la boca, las dos orillas del asa y sus dos uniones con el cuerpo. [Marcas](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G0339A/anotaciones.json)
- **Escala.** Se SUPONE una taza de 95 mm de alto [SUPUESTO].
- **Vista desde arriba:** unos 18.2° sobre la boca. La taza es chica en la imagen (unos 90 px de alto), así que cada píxel vale más de un milímetro.
- **El asa apunta en parte hacia la cámara** y se ve casi de canto, como un corchete. Lo que dice cuánto gira son sus uniones: quedan dentro de la silueta del cuerpo, no en la orilla.

## Qué tan bien encaja [MEDIDO]

- **Marcas:** error medio de **0.74 px**, con un ruido estimado de 0.89 px.
- **Tinta:** mediana de **1.1 px** de las orillas del modelo a la línea dibujada. El modelo explica el 88 % de la tinta, sin contar el adorno en relieve (no está modelado).

## Lo que se aprende de cómo está dibujada

- **Labio grueso y dibujado más ancho de lo que es.** La boca lleva una banda clara entre la orilla de afuera y una elipse completa de adentro. El ancho de esa elipse da un labio de **10.6 mm**. Pero Ghibli dibuja la elipse de adentro más aplastada de lo que permite la perspectiva: mide 11.75 px de alto donde la geometría daría 16.1 px. La banda queda casi pareja alrededor (5 a 9 px), cuando a esa altura una banda real sería gruesa en los lados y delgada adelante y atrás. Así el labio se lee grueso desde cualquier lado. [CÁLCULO]
- **No se usa esa elipse para medir la pared:** si se le obliga al modelo, sale una pared de 13 mm. Solo se usan sus dos puntas: su posición de lado a lado da el ancho. En una prueba, las puntas se compararon con cualquier punto de la elipse del modelo: se pegaron a su arco de enfrente y el labio bajó a 1 mm. Por eso ahora se comparan con las puntas de verdad. Su altura también cuenta: dice dónde está el centro de la boca, porque aunque el dibujante aplaste la elipse, las puntas no se mueven. Sin ella, la taza de atrás, que no tiene marcada la orilla de enfrente, quedaba vista desde 6° en vez de 18°.
- **Las dos tazas salen iguales.** Se ajustaron por separado y coinciden en diámetro (88 y 87 mm), labio (10.6 y 11.1 mm), grueso del asa (14 y 11 mm) y en cuánto sale el asa (25.8 y 26.0 mm). Eso confirma que el método mide la taza y no inventa. [MEDIDO]
- **Lo que el modelo no tiene:** el cuerpo dibujado es facetado (tiene una arista vertical) y lleva un adorno en relieve que abulta la silueta. Quedaron fuera de las marcas.

## La taza de atrás de Arrietty en números

- **95 mm** de alto [SUPUESTO], boca de **87.6 mm** y base de 87.3 mm: más ancha y baja que la de Kiki (alto/diámetro 1.08 contra 1.23). La base es muy redondeada (15 mm, poco determinado).
- Labio de **10.6 mm**. Asa con tubo de 14 mm. Apunta a **39.9°** de la cámara (rango que encaja casi igual: 36.1 a 44.5°; 0° = hacia la cámara, 90° = de perfil). Eso sí se mide bien. Cuánto sale se mide peor, porque se ve de canto: **25.8 mm** (rango 22.8 a 32.2 mm).
- **La forma del asa** (ángulos de los brazos) **no se puede medir bien**: se ve de canto. El modelo le pone una forma, pero esa forma no es dato.
- **Contra nuestro catálogo:** la proporción queda entre nuestra taza (0.82) y nuestro jarro (1.20). Lo que no tiene ninguna de las nuestras es el **labio grueso**: las nuestras tienen 6 mm de pared y esta 10.6 mm. [Comparación](comparacion.png) · [Datos](comparacion.json)

## Todas las medidas, con lo que la imagen sí dice y lo que no

"Error típico" sale de cuánto se movería cada medida sin empeorar el encaje (cálculo linealizado sobre las marcas, con un ruido estimado de 0.89 px). Para el ángulo del asa y cuánto sale se hizo un **perfil**: se fija el ángulo cada 10°, se reajusta todo lo demás y se guarda el rango que encaja casi igual: la chi cuadrada sube menos de 4, unas dos desviaciones, y las orillas se interpolan [CÁLCULO]. Se usa 4 y no 1 porque cada reajuste deja un poco de ruido. Los puntos de control del asa se compensan entre sí.

| Parte | Medida | Valor | Error típico | ¿Lo dice el dibujo? |
|---|---|---:|---:|---|
| Cuerpo | radio exterior en la boca | 43.78 mm | ±1.44 mm | sí |
| Cuerpo | radio exterior en la base | 43.65 mm | ±2.51 mm | sí |
| Cuerpo | radio del redondeo de la base | 14.92 mm | ±8.45 mm | **poco** |
| Cuerpo | grueso de la pared en la boca | 10.58 mm | ±0.91 mm | sí |
| Asa | asa: distancia de las dos uniones al eje de la taza (quedan en la superficie del cuerpo) | 43.72 mm | ±47.44 mm | **poco** |
| Asa | asa: altura del punto medio entre las dos uniones | 50.1 mm | ±22.09 mm | **poco** |
| Asa | asa: mitad de la distancia vertical entre las dos uniones | 32.58 mm | ±1.65 mm | sí |
| Asa | asa (curva): cuánto sale el punto de control de arriba | 29.12 mm | ±36.97 mm | **poco** |
| Asa | asa (curva): cuánto sube (+) o baja (-) el punto de control de arriba | 27.68 mm | ±35.13 mm | **poco** |
| Asa | asa (curva): cuánto sale el punto de control de abajo | 21.16 mm | ±27.94 mm | **poco** |
| Asa | asa (curva): cuánto sube (+) o baja (-) el punto de control de abajo | -17.79 mm | ±22.09 mm | **poco** |
| Asa | asa: radio del tubo (medio grueso) | 6.82 mm | ±0.44 mm | sí |
| Asa | asa: hacia dónde apunta alrededor del eje (solo tiene sentido junto con la cámara; lo que se mide es asa_mira) | 129.88° | ±50.74° | no es medida: es la convención de giro (lo que se mide es el ángulo respecto a la cámara) |
| Asa | asa: ángulo entre hacia dónde apunta y la cámara (0 = apunta a la cámara, 90 = de perfil) | 39.9° | ±4.2° | sí · rango que encaja casi igual: 36.1–44.5 ° (perfil) |
| Asa | asa: cuánto sale del cuerpo en su parte más salida (con el grueso del tubo) | 25.8 mm | ±4.7 mm | **poco** · rango que encaja casi igual: 22.8–32.2 mm (perfil) |
| Asa | asa: ángulo del brazo de arriba al salir del cuerpo (+ sube, - baja) | 43.5° | ±26.8° | **poco** |
| Asa | asa: ángulo del brazo de abajo al salir del cuerpo (+ sube, - baja) | -40.1° | ±56.4° | **poco** |

## Lo que falta

- El cuerpo facetado y el adorno en relieve (un cuerpo de revolución no los tiene).
- Una vista de perfil de la misma taza daría la forma del asa.
