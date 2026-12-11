# Silla de comedor rústica de respaldo alto e inclinado

El director v6 y la mano v15 c3 dibujaron la hoja de 24 vistas y la vuelta en el procesador, con la línea digital v2. El modelo sale de una reconstrucción 3D de referencia. [Ficha](ficha.md) · [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Tira](tira.png) · [Datos del examen](examen.json).

| Prueba técnica | Estado | Resultado |
|---|---|---|
| Forma | APROBADA | [MEDIDO] Mayor error medio por vista de 0,218 % del tamaño del dibujo. Límite de 2 %. |
| Visibilidad | APROBADA | [MEDIDO] Cero desacuerdos en 754 649 comparaciones por rayo y profundidad proyectada. |
| Cierre y video | APROBADA | [MEDIDO] La vuelta regresa a una imagen idéntica. El MP4 tiene 29 cuadros a 12 por segundo, en 480 × 480 px. |
| Naturalidad | APROBADA | [MEDIDO] 82,9/100 en el contorno; el control humano de OpenSketch da 86,3/100. La mano hizo 2 776 de 2 795 trazos. |
| Juez | Diagnóstico | [MEDIDO] Exactitud equilibrada de 85,2 % con 2 164 trazos de la mano y 12 323 humanos. Mientras más baja, más le cuesta distinguir la mano de una persona. |
| Revisión externa | NO EJECUTADA | La entrada queda como propuesta para el usuario. |

## La medida del modelo contra la reconstrucción [MEDIDO]

El modelo mide 1081 mm de alto. El respaldo sube 631 mm sobre el asiento y se inclina 10°: la parte de arriba del poste queda 117 mm más atrás que su base. Las patas de atrás se abren 5,9° hacia atrás. Coinciden con la reconstrucción. [Reconstrucción G0319](../../estudio_referencias/reconstruccion_v1/G0319/RESULTADO.md)

## Lo que se ve en la hoja

- **De lado** (giros 76° y 256°) se ve lo que la hace distinta: el respaldo inclinado 10° y la pata de atrás, que se abre hacia atrás y sigue hacia arriba como poste, en una sola pieza.
- **De frente y de tres cuartos**, la tabla de arriba (con vetas), el riel y la tablilla dejan dos huecos altos en el respaldo.
- **Desde atrás** (166° y 211°) el respaldo tapa casi todo el asiento.
- **Lo que falta:** los postes terminan en corte plano, y la silla del dibujo lleva un cojín que aquí no está.

[Criterios del catálogo](../FORMATO.md) · [Constructor](../referencias_estudiadas.py) · [Programa de regeneración](../generar.py).
