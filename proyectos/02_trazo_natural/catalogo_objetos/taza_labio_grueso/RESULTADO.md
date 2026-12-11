# Taza de labio grueso

El director v6 y la mano v15 c3 dibujaron la hoja de 24 vistas y la vuelta en el procesador, con la línea digital v2. El modelo sale de una reconstrucción 3D de referencia. [Ficha](ficha.md) · [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Tira](tira.png) · [Datos del examen](examen.json).

| Prueba técnica | Estado | Resultado |
|---|---|---|
| Forma | APROBADA | [MEDIDO] Mayor error medio por vista de 0,244 % del tamaño del dibujo. Límite de 2 %. |
| Visibilidad | APROBADA | [MEDIDO] Cero desacuerdos en 238 072 comparaciones por rayo y profundidad proyectada. |
| Cierre y video | APROBADA | [MEDIDO] La vuelta regresa a una imagen idéntica. El MP4 tiene 29 cuadros a 12 por segundo, en 480 × 480 px. |
| Naturalidad | APROBADA | [MEDIDO] 85,1/100 en el contorno; el control humano de OpenSketch da 86,3/100. La mano hizo 1 889 de 1 889 trazos. |
| Juez | Diagnóstico | [MEDIDO] Exactitud equilibrada de 86,5 % con 1 445 trazos de la mano y 12 323 humanos. Mientras más baja, más le cuesta distinguir la mano de una persona. |
| Revisión externa | NO EJECUTADA | La entrada queda como propuesta para el usuario. |

## La medida del modelo contra la reconstrucción [MEDIDO]

El modelo mide 95 mm de alto y 87,4 mm de diámetro, con labio de 10,8 mm. Su asa sale 25,9 mm del cuerpo (las dos tazas de la reconstrucción dieron 25,8 y 26,0) y su parte más salida queda a 60,9 mm del piso. [Taza G0339A](../../estudio_referencias/reconstruccion_v1/G0339A/RESULTADO.md) · [Taza G0339B](../../estudio_referencias/reconstruccion_v1/G0339B/RESULTADO.md)

## Lo que se ve en la hoja

- **A 20°**, la altura de la cámara del dibujo de Arrietty, la boca lleva la banda gruesa y casi pareja que dibuja Ghibli.
- **A 45°** la banda sale de la perspectiva, más gruesa a los lados; ahí también se lee el labio grueso.
- **La base muy redondeada** (15 mm) se ve en todas las vistas y hace que la taza se vea pesada.
- **Las puntas del asa** ya cierran contra el cuerpo: se dibuja la orilla donde el tubo sale de la pared. Cuando el asa mira a la cámara (75° y 120°) cada punta remata con una curva corta, y de perfil (30° y 165°) asoma un tramo corto de esa orilla sobre la pared.
- **Lo que falta:** el cuerpo facetado y el adorno en relieve del dibujo no están modelados.

[Criterios del catálogo](../FORMATO.md) · [Constructor](../referencias_estudiadas.py) · [Programa de regeneración](../generar.py).
