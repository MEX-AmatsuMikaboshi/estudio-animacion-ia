# T31 · Cuchara sopera

La entrada se regeneró en CPU con el director v6 y la mano v15 c3. La hoja reúne 24 vistas. El giro recorre 170 dibujos de cámara, en dos vueltas completas a distinta altura. [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Video](vuelta.mp4) · [Tira](tira.png).

| Prueba técnica | Estado | Resultado |
|---|---|---|
| Forma | APROBADA | [MEDIDO] El mayor error medio por vista fue 0,228 % del tamaño de dibujo. El límite es 2 %. |
| Visibilidad | APROBADA | [MEDIDO] Cero desacuerdos en 267 921 comparaciones de 175 vistas distintas. Se contrastó el recorte de la silueta por rayo y por profundidad en pantalla. La malla cerrada contiene las dos caras y conserva la concavidad del cazo. |
| Cierre y video | APROBADA | [MEDIDO] Las dos órbitas terminan en el mismo dibujo del que parten. El MP4 tiene 212 cuadros de 480 × 480 a 12 cuadros/s. |
| Medición de naturalidad | APROBADA | [MEDIDO] 84,4/100 en el contorno y 86,3/100 en el control de OpenSketch. |
| Juez | Diagnóstico | [MEDIDO] 85,10 % de exactitud equilibrada con 4 870 trazos del contorno generado y 12 323 humanos. |
| Revisión externa | NO EJECUTADA | La entrada queda como propuesta para el usuario. |

La primera hoja dejaba cortes amplios en las vistas bajas. Calculé la silueta de la malla y unifiqué dos secciones casi repetidas a 57 y 133 mm. Desaparecieron las dos líneas transversales falsas del mango y del cazo. Aún quedan separaciones breves entre trazos, visibles cerca del cuello.

[Criterios](../FORMATO.md) · [Datos por vista](examen.json) · [Programa para repetir las mediciones](../generar.py).
