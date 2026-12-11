# Reconstrucción v1 · La taza de Kiki (G0267)

7 de diciembre de 2026 · la hizo Claude, a pedido del usuario. Es la primera taza: la herramienta es nueva (`herramientas/reconstruir_taza.py`), con el mismo método que las sillas. [Silla de Kiki](../G0256/RESULTADO.md)

## Ábrelo en este orden

1. **La comparación.** La taza de Kiki reconstruida junto a nuestra taza y nuestro jarro del catálogo, desde las mismas tres cámaras y a la misma escala, con la tabla de medidas. [Comparación](comparacion.png)
2. **La vuelta.** La taza girando completa. Es dibujo nuestro: no lleva píxeles de Ghibli. [Video](vuelta.mp4) · [8 vistas](hoja_vistas.png)
3. **El encaje (privado).** El dibujo de Ghibli, el modelo encima, el modelo solo con la misma cámara y el lado que no se ve. [Lámina privada](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G0267/lamina.png)

## Cómo se hizo

- **Cuerpo redondo** con 4 medidas: radio en la boca, radio en la base, redondeo de la base y grueso de la pared. [DECISIÓN DE DISEÑO]
- **Asa como curva libre**, igual que la trazaría un dibujante. Sale del cuerpo en la unión de arriba, la forman dos puntos de control y vuelve a entrar en la unión de abajo, con un tubo redondo encima. Se probó primero un arco (elipse) como el de nuestras tazas y **no podía copiar esta asa**, que es una "D": arriba recta y abajo en diagonal. [DECISIÓN DE DISEÑO]
- **Marcas a mano.** Claude midió las líneas con perfiles de píxeles (el centro de cada línea de tinta) y las revisó en ampliaciones ×3 y ×4 con rejilla. Son 4 siluetas del cuerpo, el frente de la boca, las dos orillas del asa (afuera y hueco) y los dos puntos donde el asa toca el cuerpo. [Marcas](../../../../../investigacion/17_referencias_anime/estudios/reconstruccion/G0267/anotaciones.json)
- **Escala.** Se SUPONE una taza de 95 mm de alto [SUPUESTO]; lo demás son proporciones medidas.
- **Cámara a la altura de la boca.** El ojo quedó casi a la altura de la orilla, a 1.16 m: 11 mm abajo, con un error de ±28 mm, así que puede estar un poco arriba o un poco abajo. Por eso la boca es una sola línea casi recta y no se ve por dentro.

## Cuatro errores de las primeras versiones, y cómo se arreglaron

1. **Las orillas del asa se confundían.** La orilla de afuera del dibujo se pegaba a la de adentro del modelo, y la otra orilla del modelo quedaba en el aire sin costo. Salía un asa de 88 mm que no existe. Ahora cada marca dice si es la orilla de afuera o la del hueco.
2. **La boca se pegaba a la orilla de atrás.** Eso dejaba la cámara 33 cm arriba, viendo la taza "abierta", cuando el dibujo no muestra el interior. Ahora la marca de la boca es solo la mitad de enfrente, más la silueta de arriba.
3. **La cámara era de muebles.** Tenía rangos de ±15 m, así que cada paso del ajuste la movía 10 cm. Además, como la taza es redonda, la cámara y el asa podían girar juntas sin fin. Ahora la cámara de las tazas tiene rangos de objeto chico y va siempre al frente (el asa mide su ángulo contra ella).
4. **El asa flotaba.** Sin una regla, el modelo podía despegar el asa del cuerpo para girarla y alargarla sin cambiar la imagen. Ahora sus dos uniones deben quedar en la superficie del cuerpo (±2 mm). No es una suposición de estilo, es física: un asa va pegada.

## Qué tan bien encaja [MEDIDO]

- **Marcas:** error medio de **0.76 px**, con un ruido estimado de 0.9 px. La taza mide unos 175 px de alto.
- **Tinta:** la mediana de distancia de las orillas visibles del modelo a la línea dibujada es **1.0 px**, el 86 % queda a 2 px o menos y el modelo explica el 98 % de la tinta.
- **Las uniones del asa** quedan a 0.4 px de donde están dibujadas, y pegadas a la superficie del cuerpo.

## Lo que se aprende de cómo está dibujada

- **El asa es una "D", no un arco.** El brazo de arriba sale casi recto (11° ± 7°, medido), justo abajo de la orilla: a 84 mm de los 95. El de abajo sube en diagonal desde los 29 mm (20° ± 16°: la dirección es clara, el ángulo exacto no). La parte que más sale va arriba del centro (a 65 mm, cuando el centro entre las uniones está a 56 mm), así que el asa "carga" hacia arriba. Nuestras tazas usan un arco parejo.
- **El asa sale 30.0 mm del cuerpo** (rango que encaja casi igual: 28.3 a 31.5 mm), con un tubo de 12 mm de grueso. Eso sí se mide bien. Se ve casi de perfil: las uniones caen justo en la silueta del cuerpo. El ángulo exacto contra la cámara no se mide bien: encaja casi igual entre 70° y 106° (90° = perfil exacto).
- **Ojo a la altura de la boca:** la orilla de arriba se dibuja como una línea casi recta y la de abajo como un arco suave hacia abajo. Es la cámara "de mesa" del layout. [CÁLCULO]
- **Cuerpo recto:** mide lo mismo de diámetro arriba que abajo (77 mm). Es 1.23 veces más alto que ancho, y la base casi no tiene redondeo (unos 3 mm, poco determinado).

## La taza de Kiki en números

- **95 mm** de alto [SUPUESTO] y **77 mm** de diámetro (0.81 del alto).
- Asa: sale **30.0 mm**, mide 67 mm de alto y su tubo 12 mm de grueso. Las uniones van a 84 mm y a 29 mm del piso.
- **Contra nuestro catálogo:** nuestra taza es baja y ancha (alto/diámetro 0.82; la de Kiki, 1.23). Nuestro jarro tiene casi la proporción de la de Kiki (1.20) y su asa sale lo mismo en proporción (0.32 del alto). La diferencia está en la forma: los dos nuestros tienen asa de elipse y la de Kiki es una "D" cargada arriba. [Comparación](comparacion.png) · [Datos](comparacion.json)

## Todas las medidas, con lo que la imagen sí dice y lo que no

"Error típico" sale de cuánto se movería cada medida sin empeorar el encaje (cálculo linealizado sobre las marcas, con un ruido estimado de 0.9 px). Hay dos excepciones: el ángulo del asa y cuánto sale. Para esas se hizo un **perfil**: se fijó el ángulo cada 10°, se reajustó todo lo demás en cada uno y se guardó el rango que encaja casi igual: la chi cuadrada sube menos de 4, unas dos desviaciones, y las orillas se interpolan [CÁLCULO]. Se usa 4 y no 1 porque cada reajuste deja un poco de ruido: aquí el ángulo de 72° encajó mejor que los de 82° y 92°, que están en medio. Los puntos de control del asa se compensan entre sí: lo que se juzga es la forma (ángulos de los brazos y cuánto sale). El grueso de la pared no se ve, porque la boca no se ve por dentro.

| Parte | Medida | Valor | Error típico | ¿Lo dice el dibujo? |
|---|---|---:|---:|---|
| Cuerpo | radio exterior en la boca | 38.46 mm | ±0.77 mm | sí |
| Cuerpo | radio exterior en la base | 38.43 mm | ±0.63 mm | sí |
| Cuerpo | radio del redondeo de la base | 2.6 mm | ±11.73 mm | **poco** |
| Cuerpo | grueso de la pared en la boca | 4.0 mm | ±6.5 mm | **poco** |
| Asa | asa: distancia de las dos uniones al eje de la taza (quedan en la superficie del cuerpo) | 38.46 mm | ±19.78 mm | **poco** |
| Asa | asa: altura del punto medio entre las dos uniones | 56.45 mm | ±2.33 mm | sí |
| Asa | asa: mitad de la distancia vertical entre las dos uniones | 27.13 mm | ±2.03 mm | sí |
| Asa | asa (curva): cuánto sale el punto de control de arriba | 34.27 mm | ±21.97 mm | **poco** |
| Asa | asa (curva): cuánto sube (+) o baja (-) el punto de control de arriba | 6.9 mm | ±2.72 mm | **poco** |
| Asa | asa (curva): cuánto sale el punto de control de abajo | 29.47 mm | ±18.82 mm | **poco** |
| Asa | asa (curva): cuánto sube (+) o baja (-) el punto de control de abajo | 11.01 mm | ±2.83 mm | **poco** |
| Asa | asa: radio del tubo (medio grueso) | 6.01 mm | ±0.64 mm | sí |
| Asa | asa: hacia dónde apunta alrededor del eje (solo tiene sentido junto con la cámara; lo que se mide es asa_mira) | 191.76° | ±122.78° | no es medida: es la convención de giro (lo que se mide es el ángulo respecto a la cámara) |
| Asa | asa: ángulo entre hacia dónde apunta y la cámara (0 = apunta a la cámara, 90 = de perfil) | 101.8° | ±17.75° | **poco** · rango que encaja casi igual: 70.4–105.9 ° (perfil) |
| Asa | asa: cuánto sale del cuerpo en su parte más salida (con el grueso del tubo) | 30.0 mm | ±1.6 mm | sí · rango que encaja casi igual: 28.3–31.5 mm (perfil) |
| Asa | asa: ángulo del brazo de arriba al salir del cuerpo (+ sube, - baja) | 11.4° | ±7.3° | sí |
| Asa | asa: ángulo del brazo de abajo al salir del cuerpo (+ sube, - baja) | 20.5° | ±15.9° | **poco** |

## Lo que falta

- Una vista de la misma taza desde arriba diría el grueso de la pared.
- El reflejo pintado (la franja clara a la izquierda) y la sombra de la derecha son "acabado": van aparte, como lección de color.
