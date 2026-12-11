# T32 · El cepillo talla una superficie

[Video con cámara fija](cepillo_fijo.mp4) · [Tira de ocho cuadros decodificados](tira.png) · [Examen por dibujo](examen.json) · [Criterio previo](criterio.md) · [Fuentes y cálculo](../../../../investigacion/14_trazo_natural/interacciones/fuentes.md).

[DECISIÓN DE DISEÑO] El mango es rígido y las doce cerdas se dibujan por separado. Sus largos y su separación se escogieron para que el cambio se vea desde la misma cámara. Cada fila se abre hacia su lado al invertir el recorrido. La punta sigue la curva de una varita empotrada y termina de enderezarse después de separarse del plano.

## Examen físico y exposición

| Prueba | Resultado técnico |
|---|---|
| Contacto | **APROBADA.** [MEDIDO] 1 054 instantes, 607 104 comprobaciones de segmentos y cero penetraciones. Las 7 110 comprobaciones con contacto previsto quedaron dentro de 0,0001 cm. |
| Curvatura y largo | **APROBADA.** [MEDIDO] El error angular máximo fue 0,0024° y el error de largo, 0,0031 %. A mitad de cada pasada, todas las puntas quedaron detrás de sus raíces por al menos el 61,3 % del largo de la cerda. |
| Recuperación | **APROBADA.** [MEDIDO] Hubo seis dibujos en el aire con flexión residual. A los 3,25 s quedaban hasta 36°. A los 3,54 s todas estaban rectas, con 0° de flexión y 0 cm de desvío horizontal de las puntas. |
| Exposición | **APROBADA.** [MEDIDO] MP4 de 4,25 s, 960 × 540 px, a 24 cuadros por segundo. Se decodificaron 102 cuadros y los dos de cada uno de los 51 pares eran idénticos. |
| Dibujo | **APROBADA.** [MEDIDO] Las doce cerdas se ven en los 51 dibujos. Hay un trazo por cerda en cada dibujo. El mayor error medio de forma fue 0,190 % del largo proyectado del cepillo. |
| Visibilidad | **APROBADA.** [MEDIDO] Cero desacuerdos en 112 074 comparaciones de guías y 514 181 de tinta. Se registraron aparte 399 715 empates de profundidad de las guías. |
| Naturalidad | **APROBADA** como medición. [MEDIDO] El cepillo obtuvo 82,1/100 y las cerdas 77,8/100 frente a 86,6/100 del control de OpenSketch con los mismos 11 rasgos. Se excluyeron las pausas entre trazos. La mano dibujó los 612 trazos de cerda, 706 de 784 del cuerpo y 663 de 1 071 del piso. |

La prueba física mide cada cerda contra la superficie. Para la visibilidad se contrastaron los rayos 3D con la profundidad proyectada del cuerpo y del apoyo. El giro entre pasadas y la relajación tienen tiempos elegidos para la toma. Las fuerzas, la fricción y las colisiones entre cerdas quedan fuera del modelo.

En la tira se ve que las puntas se inclinan en sentidos opuestos y mantienen parte de su arco al despegar. La ampliación del primer apoyo muestra las puntas alineadas con su sombra. En la vuelta todavía hay cerdas que se juntan visualmente y pequeños cortes de tinta en el cuello del cepillo.

## Regenerar

Desde la raíz del estudio, en el procesador:

```powershell
python -B -I proyectos/02_trazo_natural/nivel_5_movimiento/interacciones/generar.py
```

El comando genera el MP4, extrae la tira a partir de ese video y guarda el examen. [Guion de la toma](guion.json) · [Modelo de la cerda](cepillo.py) · [Versión del cepillo en reposo](../../catalogo_objetos/cepillo/ficha.md).
