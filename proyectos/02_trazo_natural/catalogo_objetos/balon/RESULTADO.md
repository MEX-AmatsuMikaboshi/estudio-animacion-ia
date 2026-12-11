# T31 · Balón de fútbol

La entrada se regeneró en CPU con el director v6 y la mano v15 c3. La hoja reúne 24 vistas. El giro recorre 170 dibujos de cámara, en dos vueltas completas a distinta altura. [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Video](vuelta.mp4) · [Tira](tira.png).

| Prueba técnica | Estado | Resultado |
|---|---|---|
| Forma | APROBADA | [MEDIDO] El mayor error medio por vista fue 0,154 % del tamaño de dibujo. El límite es 2 %. |
| Visibilidad | APROBADA | [MEDIDO] Cero desacuerdos en 2 377 900 comparaciones de 175 vistas distintas. Incluye las costuras nominales y las dibujadas, comprobadas por orientación y por cruce rayo-esfera. |
| Cierre y video | APROBADA | [MEDIDO] Las dos órbitas terminan en el mismo dibujo del que parten. El MP4 tiene 212 cuadros de 480 × 480 a 12 cuadros/s. |
| Medición de naturalidad | APROBADA | [MEDIDO] 82,1/100 en el contorno y 86,3/100 en el control de OpenSketch. |
| Juez | Diagnóstico | [MEDIDO] 87,13 % de exactitud equilibrada con 6 300 trazos del contorno generado y 12 323 humanos. |
| Revisión externa | NO EJECUTADA | La entrada queda como propuesta para el usuario. |

Se distinguen las costuras de varios paneles al girar. Cerca del borde se ven tramos finos muy próximos a la silueta y un pequeño solape donde se encuentran los arcos del contorno.

[Criterios](../FORMATO.md) · [Datos por vista](examen.json) · [Programa para repetir las mediciones](../generar.py).
