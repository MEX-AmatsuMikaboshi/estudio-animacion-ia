# T31 · Foco de globo y casquillo

La entrada se regeneró en CPU con el director v6 y la mano v15 c3. La hoja reúne 24 vistas. El giro recorre 170 dibujos de cámara, en dos vueltas completas a distinta altura. [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Video](vuelta.mp4) · [Tira](tira.png).

| Prueba técnica | Estado | Resultado |
|---|---|---|
| Forma | APROBADA | [MEDIDO] El mayor error medio por vista fue 0,175 % del tamaño de dibujo. El límite es 2 %. |
| Visibilidad | APROBADA | [MEDIDO] Cero desacuerdos en 78 158 comparaciones de 26 vistas distintas. Se comparó el recorte de los aros y el globo con una evaluación independiente del rayo sobre las bandas del perfil. |
| Cierre y video | APROBADA | [MEDIDO] Las dos órbitas terminan en el mismo dibujo del que parten. El MP4 tiene 212 cuadros de 480 × 480 a 12 cuadros/s. |
| Medición de naturalidad | APROBADA | [MEDIDO] 82,5/100 en el contorno y 86,3/100 en el control de OpenSketch. |
| Juez | Diagnóstico | [MEDIDO] 82,16 % de exactitud equilibrada con 1 096 trazos del contorno generado y 12 323 humanos. |
| Revisión externa | NO EJECUTADA | La entrada queda como propuesta para el usuario. |

La corona y el cuello se distinguen en las vistas bajas. Al subir la cámara quedan arcos tenues encima del casquillo. Los anillos delanteros del casquillo conservan el trazo firme.

[Criterios](../FORMATO.md) · [Datos por vista](examen.json) · [Programa para repetir las mediciones](../generar.py).
