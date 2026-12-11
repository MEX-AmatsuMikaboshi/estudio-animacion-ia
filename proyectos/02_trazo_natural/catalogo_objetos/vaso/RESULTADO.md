# T31 · Vaso de boca ancha

La entrada se regeneró en CPU con el director v6 y la mano v15 c3. La hoja reúne 24 vistas. El giro recorre 190 dibujos de cámara, en dos vueltas completas a distinta altura. [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Video](vuelta.mp4) · [Tira](tira.png).

| Prueba técnica | Estado | Resultado |
|---|---|---|
| Forma | APROBADA | [MEDIDO] El mayor error medio por vista fue 0,202 % del tamaño de dibujo. El límite es 2 %. |
| Visibilidad | APROBADA | [MEDIDO] Cero desacuerdos en 195 965 comparaciones de 46 vistas distintas. El control alterno del perfil coincide en los aros y la silueta. El centro del fondo se oculta en la primera órbita y aparece a los 89°. |
| Cierre y video | APROBADA | [MEDIDO] Las dos órbitas terminan en el mismo dibujo del que parten. El MP4 tiene 232 cuadros de 480 × 480 a 12 cuadros/s. |
| Medición de naturalidad | APROBADA | [MEDIDO] 83,2/100 en el contorno y 86,3/100 en el control de OpenSketch. |
| Juez | Diagnóstico | [MEDIDO] 85,61 % de exactitud equilibrada con 2 402 trazos del contorno generado y 12 323 humanos. |
| Revisión externa | NO EJECUTADA | La entrada queda como propuesta para el usuario. |

La boca tiene un doble borde visible en las vistas altas. Al final aparece en negro el contorno del fondo interior. A media altura se ven también aros de construcción claros.

[Criterios](../FORMATO.md) · [Datos por vista](examen.json) · [Programa para repetir las mediciones](../generar.py).
