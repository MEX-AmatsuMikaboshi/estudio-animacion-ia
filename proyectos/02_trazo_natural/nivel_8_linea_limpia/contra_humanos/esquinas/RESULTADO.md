# T77 · Cómo rematan las esquinas

[Lámina de la taza, la silla y la sala](antes_y_despues.png) · [Medidas por caso](medidas.json).

[DECISIÓN DE DISEÑO] Partí de la propuesta T70 y cambié 13 extremos de líneas que se encuentran en ángulo. Un extremo puede pasar un poco del cruce y el otro puede quedarse cerca. Los extremos asociados con una ocultación o un apoyo conservan el tratamiento de T70. Esta variante se ejecuta en el generador de la lámina.

## Qué dio la comparación

[MEDIDO] Usé el mismo medidor de T70 y los registros de los mismos 30 dibujos de presentación. Una esquina cuenta como pasada si al menos una punta sobrepasa el cruce calculado. Puede contar también como corta si la otra punta queda antes del cruce. Las distancias se expresan como porcentaje del lado mayor del dibujo. [Referencias individuales](../referencias.json) · [Método de T70](../RESULTADO.md) · [OpenSketch](https://repo-sam.inria.fr/d3/OpenSketch/).

| Qué se midió | Diseñadores de OpenSketch | Antes · T70 | Después · T77 |
| --- | ---: | ---: | ---: |
| Esquinas donde una punta se pasa del cruce | 107 de 172 (62 %) | 6 de 18 (33 %) | 10 de 18 (56 %) |
| Esquinas donde una punta queda corta | 119 de 172 (69 %) | 12 de 18 (67 %) | 12 de 18 (67 %) |
| Distancia típica entre las dos puntas | 0,649 % | 0,185 % | 0,364 % |

La distancia entra en la mitad central de la muestra humana, que va de 0,326 % a 0,963 %. Queda por debajo de su punto medio de 0,649 %. Los dibujos de comparación son de diseño industrial y las cifras del estudio salen de tres vistas fijas.

En la ampliación se ve un pequeño remate en la pata trasera de la silla y en el borde de la alfombra. La taza sirve de control para las curvas. Sus dos dibujos coincidieron píxel por píxel. La primera versión llevaba 14 de 17 esquinas al grupo de puntas cortas. Acercar algunos remates al cruce devolvió esa cuenta a 12 de 18 y conservó la mejora en las otras medidas.

**APROBADA** la comprobación de la línea de partida contra T70 y del recorte por profundidad en la lámina. [MEDIDO] Cero desacuerdos en 284 273 comprobaciones de visibilidad. El detalle lejano omitido por T70 coincidió en ambas pasadas. La elección estética queda para revisión del usuario.

## Regenerar

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_8_linea_limpia/contra_humanos/esquinas/generar.py
```
