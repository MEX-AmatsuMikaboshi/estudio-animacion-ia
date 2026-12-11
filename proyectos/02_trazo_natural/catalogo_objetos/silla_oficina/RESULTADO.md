# T31 · Silla de oficina con cuatro ruedas

El director v6 y la mano v15 c3 dibujaron la hoja de 24 vistas y los dos giros en CPU. [Guion](guion.json) · [Hoja](hoja_vistas.png) · [Vuelta MP4](vuelta.mp4) · [Tira](tira.png).

| Prueba técnica | Estado | Resultado |
|---|---|---|
| Forma | APROBADA | [MEDIDO] Mayor error medio por vista de 0,191 % del tamaño del dibujo. Límite de 2 %. |
| Visibilidad | APROBADA | [MEDIDO] Cero desacuerdos en 2 958 065 comparaciones por rayo y profundidad proyectada. |
| Cierre y video | APROBADA | [MEDIDO] Las dos órbitas vuelven a una imagen idéntica. El MP4 contiene 212 cuadros a 12 cuadros/s, en 480 × 480 píxeles. |
| Medición de naturalidad | APROBADA | [MEDIDO] 85,8/100 en el contorno y 86,3/100 en el control de OpenSketch. La mano terminó 17 437 de 17 459 trazos. |
| Juez | Diagnóstico | [MEDIDO] Exactitud equilibrada de 83,44 % con 15 711 trazos de la mano y 12 323 humanos. |
| Revisión externa | NO EJECUTADA | La entrada queda como propuesta para el usuario. |

En las vistas bajas se reconocen la columna, la cruz y las ruedas. En las altas, el asiento tapa parte de la base. El respaldo se lee como un panel recto y sus uniones con el soporte dejan algún corte corto de tinta.

[Criterios del catálogo](../FORMATO.md) · [Datos por vista y cuadro](examen.json) · [Programa de regeneración](../generar.py).
