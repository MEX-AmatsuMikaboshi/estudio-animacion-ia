# Mesita de terraza con faldón alto

El director v6 y la mano v15 c3 dibujaron la hoja de 24 vistas y la vuelta en el procesador, con la línea digital v2. El modelo sale de una reconstrucción 3D de referencia. [Ficha](ficha.md) · [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Tira](tira.png) · [Datos del examen](examen.json).

| Prueba técnica | Estado | Resultado |
|---|---|---|
| Forma | APROBADA | [MEDIDO] Mayor error medio por vista de 0,214 % del tamaño del dibujo. Límite de 2 %. |
| Visibilidad | APROBADA | [MEDIDO] Cero desacuerdos en 669 389 comparaciones por rayo y profundidad proyectada. |
| Cierre y video | APROBADA | [MEDIDO] La vuelta regresa a una imagen idéntica. El MP4 tiene 29 cuadros a 12 por segundo, en 480 × 480 px. |
| Naturalidad | APROBADA | [MEDIDO] 85,7/100 en el contorno; el control humano de OpenSketch da 86,3/100. La mano hizo 2 652 de 2 683 trazos. |
| Juez | Diagnóstico | [MEDIDO] Exactitud equilibrada de 84,7 % con 2 072 trazos de la mano y 12 323 humanos. Mientras más baja, más le cuesta distinguir la mano de una persona. |
| Revisión externa | NO EJECUTADA | La entrada queda como propuesta para el usuario. |

## La medida del modelo contra la reconstrucción [MEDIDO]

El modelo mide 720 mm de alto, con tablero de 644 × 644 × 44 mm, faldón de 116 mm (0,16 del alto) y 514 mm por fuera entre patas. Son las medidas de la reconstrucción, con el fondo igual al ancho. [Reconstrucción G1129](../../estudio_referencias/reconstruccion_v1/G1129/RESULTADO.md)

## Lo que se ve en la hoja

- **A 8°** el ojo queda a la altura del tablero, como en el dibujo de Porco: el tablero es una franja y el faldón alto llena el espacio bajo él.
- **A 20° y 40°** se leen el tablero grueso, sus vetas y las del faldón de enfrente.
- Las cuatro patas son iguales: el modelo no copia la trampa del dibujo, que puso las de atrás más abajo y más juntas.

[Criterios del catálogo](../FORMATO.md) · [Constructor](../referencias_estudiadas.py) · [Programa de regeneración](../generar.py).
