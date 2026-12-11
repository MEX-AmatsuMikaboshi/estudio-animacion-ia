# Reconstrucción v1 · objetos cotidianos de Ghibli en 3D

7 de diciembre de 2026 · las hizo Claude, a pedido del usuario: "sacar el modelo completo" de cada objeto que dibujó Ghibli y luego compararlo con los nuestros. Solo objetos cotidianos, nunca personajes, y solo imágenes de la galería oficial de libre uso (ghibli.jp/gallery). Las láminas con píxeles de Ghibli son privadas y se quedan en `investigacion/17_referencias_anime/estudios/reconstruccion/`. Aquí solo hay dibujos y medidas nuestras.

## Los 7 objetos

| Objeto | Película | Error en las marcas | Tinta explicada | Lo más importante | Ficha |
|---|---|---:|---:|---|---|
| Silla de Kiki (con cruz) | Kiki | 2.53 px | 96 % | 967 mm de alto, asiento 416 × 349 mm, patas de 35 mm | [G0256](G0256/RESULTADO.md) |
| Silla blanca de Kiki | Kiki | 1.59 px | 90 % (frontera de color) | 979 mm de alto, respaldo inclinado 10.8°; el fondo es supuesto | [G0254](G0254/RESULTADO.md) |
| Silla de Arrietty | Arrietty | 2.82 px | 91 % (solo medida) | 1081 mm de alto, respaldo 10°; el ancho es supuesto (se ve de lado) | [G0319](G0319/RESULTADO.md) |
| Mesa de Porco Rosso | Porco Rosso | 2.09 px | 64 % | tablero 644 mm, faldón alto de 116 mm; patas de atrás dibujadas con trampa | [G1129](G1129/RESULTADO.md) |
| Taza de Kiki | Kiki | 0.76 px | 98 % | asa en "D" que sale 30 mm; ojo a la altura de la boca | [G0267](G0267/RESULTADO.md) |
| Taza de Arrietty (atrás) | Arrietty | 0.74 px | 88 % | labio grueso de 10.6 mm; asa que sale 26 mm | [G0339A](G0339A/RESULTADO.md) |
| Taza de Arrietty (adelante) | Arrietty | 0.69 px | 89 % | la misma taza, ajustada aparte: labio de 11.1 mm, asa que sale 26 mm | [G0339B](G0339B/RESULTADO.md) |

"Error en las marcas" es la distancia media entre el modelo y las marcas que Claude puso a mano. "Tinta explicada" es qué parte de la línea dibujada queda a 5 px o menos de una orilla del modelo.

## Lo que se aprende de cómo dibuja Ghibli

1. **Hacen trampa con la perspectiva cuando conviene.** En la mesa de Porco, las patas de atrás están dibujadas 56 px más abajo y más juntas de lo que daría una cámara real. Así la mesa se ve asentada y "de frente". [CÁLCULO] [Mesa](G1129/RESULTADO.md)
2. **El labio de una taza se dibuja como una banda pareja.** En las tazas de Arrietty la banda clara de la boca mide casi lo mismo alrededor (5 a 9 px). La perspectiva real la haría gruesa en los lados y delgada adelante y atrás. Así el labio se lee grueso desde cualquier lado. [CÁLCULO] [Taza](G0339B/RESULTADO.md)
3. **Las asas no son arcos.** La de Kiki es una "D": arriba sale recta, justo abajo de la orilla, y abajo entra en diagonal; lo que más sale va arriba del centro. Nuestras tazas usan elipses. [Taza de Kiki](G0267/RESULTADO.md)
4. **Ojo a la altura de la boca.** En la taza de Kiki la cámara quedó casi a la altura de la orilla: la boca es una sola línea recta y la base un arco suave. [CÁLCULO]
5. **Lentes largos en los muebles.** Las cámaras de las sillas y la mesa quedaron a entre 3.7 y 9 m, con poca fuga. Por eso una sola imagen casi nunca da el fondo de una silla vista de frente o de espaldas, ni el ancho de una vista de lado.
6. **Los postes se funden con la cresta.** En la silla blanca de Kiki los postes no se cierran con una línea: siguen en la curva del respaldo. [Silla blanca](G0254/RESULTADO.md)

**Prueba de que el método mide:** las dos tazas de Arrietty son la misma taza en la misma imagen. Se ajustaron por separado y salen casi iguales: diámetro de 88 y 87 mm, labio de 10.6 y 11.1 mm, asa que sale 25.8 y 26.0 mm. [MEDIDO]

## Lo que una sola imagen no da (y cómo se completó)

- **Fondo de una silla vista de espaldas** (G0254) y **ancho de una vista de lado** (G0319): se completaron con la proporción fondo/ancho de la silla de Kiki G0256 (0.90), marcada como [SUPUESTO].
- **Fondo de la mesa** (G1129): se supuso casi cuadrada. [SUPUESTO]
- **Forma del asa vista de canto** (tazas de Arrietty): no se puede medir. Hacia dónde apunta sí se mide (±3 a 4°, gracias a sus uniones con el cuerpo); cuánto sale, solo a grandes rasgos (23 a 32 mm).
- **El ángulo exacto del asa de Kiki:** se ve casi de perfil y encaja igual entre 70° y 106°. Cuánto sale sí se mide (28 a 32 mm).
- **Grueso de la pared** si la boca no se ve por dentro (taza de Kiki).
- **La escala** nunca sale de una imagen: se supone el asiento a 450 mm, el tablero a 720 mm y las tazas de 95 mm de alto. [SUPUESTO]

## Cómo se hicieron

- `herramientas/reconstruir_silla.py`: sillas y mesas por piezas (patas, asiento o tablero, faldón, postes, panel, riel, cruz, travesaños). Primero se ajustan las marcas a mano; luego, si conviene, se afina contra la tinta, quedándose con la mejor ronda.
- `herramientas/reconstruir_taza.py`: tazas de revolución con asa de curva libre. La cámara va siempre al frente, y el ángulo del asa y cuánto sale se miden con un perfil (se reajusta en cada ángulo).
- `herramientas/salidas_reconstruccion.py`: láminas, comparación con nuestro catálogo, 8 vistas y la vuelta en video.
- Cada medida dice si la imagen la mide ("sí"), poco ("poco determinado") o nada ("supuesto", con su razón).

## Ya en el catálogo

El 7 de diciembre en la noche, los cuatro objetos que no teníamos pasaron al catálogo, dibujados con nuestra mano y la línea v2. Las tazas usan la regla de la banda del labio (lección 2).
- [Silla de respaldo alto e inclinado](../../catalogo_objetos/silla_respaldo_alto/ficha.md)
- [Mesita de terraza con faldón](../../catalogo_objetos/mesa_terraza/ficha.md)
- [Taza alta con asa en "D"](../../catalogo_objetos/taza_asa_d/ficha.md)
- [Taza de labio grueso](../../catalogo_objetos/taza_labio_grueso/ficha.md)

## Lo que sigue (propuesto)

- Buscar segundas vistas legales de los mismos objetos (otro cuadro de la galería) para dejar de suponer el fondo y la forma del asa.
- Estudiar aparte las "líneas de acabado": vetas, sombras pintadas, reflejos.
