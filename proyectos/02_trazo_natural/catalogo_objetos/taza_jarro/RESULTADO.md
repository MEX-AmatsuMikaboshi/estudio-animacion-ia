# T31 · Jarro cerámico alto

El director v6 y la mano v15 c3 dibujaron la hoja de 24 vistas y los dos giros en CPU. [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Tira](tira.png).

| Prueba técnica | Estado | Resultado |
|---|---|---|
| Forma | APROBADA | [MEDIDO] Mayor error medio por vista de 0,281 % del tamaño del dibujo. Límite de 2 %. |
| Visibilidad | APROBADA | [MEDIDO] Cero desacuerdos en 846 221 comparaciones por rayo y profundidad proyectada. |
| Mallas | APROBADA | [MEDIDO] Cuerpo y asa cerrados. Error de volumen de 0,071 % frente al cálculo. |
| Interior y asa | APROBADA | [MEDIDO] El fondo se ve en 72/72 vistas altas y se oculta en las 72 vistas a la altura de la taza. El asa se ve en 57/72 a la altura de la taza. |
| Cierre y video | APROBADA | [MEDIDO] Las dos órbitas vuelven a una imagen idéntica. El MP4 contiene 226 cuadros a 12 cuadros/s, en 480 × 480 píxeles. |
| Medición de naturalidad | APROBADA | [MEDIDO] 85,3/100 en el contorno y 86,3/100 en el control de OpenSketch. La mano terminó 10 138 de 10 160 trazos. |
| Juez | Diagnóstico | [MEDIDO] Exactitud equilibrada de 88,20 % con 8 973 trazos de la mano y 12 323 humanos. |
| Revisión externa | NO EJECUTADA | La entrada queda como propuesta para el usuario. |

El jarro se lee más alto que las otras tazas. El asa se esconde durante el giro y el fondo queda a la vista en la órbita alta. En la vista casi cenital el asa queda de canto y se reduce a dos líneas cortas.

[Criterios del catálogo](../FORMATO.md) · [Datos por vista y cuadro](examen.json) · [Programa de regeneración](../taza/generar.py).
