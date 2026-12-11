# Taza alta con asa en D

El director v6 y la mano v15 c3 dibujaron la hoja de 24 vistas y la vuelta en el procesador, con la línea digital v2. El modelo sale de una reconstrucción 3D de referencia. [Ficha](ficha.md) · [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Tira](tira.png) · [Datos del examen](examen.json).

| Prueba técnica | Estado | Resultado |
|---|---|---|
| Forma | APROBADA | [MEDIDO] Mayor error medio por vista de 0,262 % del tamaño del dibujo. Límite de 2 %. |
| Visibilidad | APROBADA | [MEDIDO] Cero desacuerdos en 230 409 comparaciones por rayo y profundidad proyectada. |
| Cierre y video | APROBADA | [MEDIDO] La vuelta regresa a una imagen idéntica. El MP4 tiene 29 cuadros a 12 por segundo, en 480 × 480 px. |
| Naturalidad | APROBADA | [MEDIDO] 84,5/100 en el contorno; el control humano de OpenSketch da 86,3/100. La mano hizo 1 740 de 1 740 trazos. |
| Juez | Diagnóstico | [MEDIDO] Exactitud equilibrada de 86,0 % con 1 312 trazos de la mano y 12 323 humanos. Mientras más baja, más le cuesta distinguir la mano de una persona. |
| Revisión externa | NO EJECUTADA | La entrada queda como propuesta para el usuario. |

## La medida del modelo contra la reconstrucción [MEDIDO]

El modelo mide 95 mm de alto y 77 mm de diámetro. Su asa sale 29,95 mm del cuerpo (la reconstrucción dio 30,0) y su parte más salida queda a 64,7 mm del piso (64,6). Las uniones van a 83,6 y 29,3 mm. [Reconstrucción G0267](../../estudio_referencias/reconstruccion_v1/G0267/RESULTADO.md)

## Lo que se ve en la hoja

- **De perfil** (giros 345° y 30°) se lee la "D": el brazo de arriba sale casi recto, justo abajo de la orilla, y el de abajo entra en diagonal.
- **A 0°** la boca es casi una línea, como en el dibujo de Kiki.
- **A 20°** la banda del labio se lee pareja, gracias a la elipse de adentro aplastada. A 45° ya no se aplasta y la banda sale de la perspectiva.
- **Las puntas del asa** ya cierran contra el cuerpo: se dibuja la orilla donde el tubo sale de la pared. Cuando el asa mira a la cámara (75° y 120°) cada punta remata con una curva corta, y de perfil (30° y 165°) asoma un tramo corto de esa orilla sobre la pared.

[Criterios del catálogo](../FORMATO.md) · [Constructor](../referencias_estudiadas.py) · [Programa de regeneración](../generar.py).
