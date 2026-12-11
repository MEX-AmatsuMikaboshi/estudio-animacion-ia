# T31 · Taza hueca

La entrada reúne el [guion editable](guion.json), la [ficha](ficha.md), la [hoja de 24 vistas](hoja_vistas.png), la [tira del giro](tira.png) y la [vuelta MP4](vuelta.mp4). El dibujo se regeneró en CPU con el director v6 y la mano v15 c3.

| Prueba técnica | Estado | Resultado |
|---|---|---|
| Forma | APROBADA | [MEDIDO] El mayor error medio de una vista fue 0,292 % del tamaño del dibujo. El límite es 2 %. |
| Mallas | APROBADA | [MEDIDO] Cuerpo y asa cerrados y orientados. El volumen de la malla del cuerpo difiere 0,071 % del volumen analítico. [CÁLCULO] El hueco admite unos 297,6 ml hasta el borde. |
| Visibilidad | APROBADA | [MEDIDO] Cero desacuerdos entre los dos cálculos en 895 629 muestras de guía. El centro del fondo se ve en 72 de 72 vistas altas y queda oculto en las 72 a la altura de la taza. El asa se ve en 56 de las 72 vistas a esa altura. |
| Cierre y video | APROBADA | [MEDIDO] Las dos vueltas regresan a la misma imagen. El MP4 decodificó 226 cuadros de 480 × 480 a 12 cuadros/s, incluidos el dibujo inicial y la pausa final. |
| Medición de naturalidad | APROBADA | [MEDIDO] 86,3/100 en la taza y 86,3/100 en el control de OpenSketch. De 9 474 trazos, 9 458 los terminó la mano. |
| Juez | Diagnóstico | [MEDIDO] 87,42 % de exactitud equilibrada entre 8 412 contornos de la taza y 12 323 trazos humanos. |
| Revisión externa | NO EJECUTADA | La entrada queda como propuesta para el usuario. |

En la tira, el asa desaparece detrás del cuerpo y el fondo se distingue al subir la cámara. A 109° y 0°, el asa de frente muestra dos arcos con extremos abiertos en el dibujo. Quedan pequeñas separaciones también en algunas uniones del borde.

La prueba del guion cambió el alto de 72 a 78 mm y el ancho con asa de 120,96 a 124,96 mm. [MEDIDO] En la vista alta cambiaron 22 287 píxeles y ambos dibujos conservaron cero desacuerdos de visibilidad. [Datos de la variante](verificacion_variante.json) · [Programa](verificar.py).

En una lectura visual a ciegas de 12 pares de curvas de la mano y de Quick, Draw!, clasifiqué bien 10 de 24. Elegí como humanas las celdas 2, 4, 5, 8, 9, 14, 15, 16, 20, 21, 22 y 24 al fijarme en los cambios de dirección. La hoja compara curvas sueltas dibujadas con un grosor uniforme. [Hoja a ciegas](hoja_a_ciegas.png) · [Clave](clave.json) · [Google Creative Lab, Quick, Draw!](https://github.com/googlecreativelab/quickdraw-dataset).

[Datos por vista y cuadro](examen.json) · [Programa de regeneración](generar.py) · [Criterios del catálogo](../FORMATO.md).
