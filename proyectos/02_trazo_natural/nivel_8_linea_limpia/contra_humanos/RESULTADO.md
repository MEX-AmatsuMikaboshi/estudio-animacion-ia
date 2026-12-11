# T70 · Línea v2 contra dibujos humanos

[Antes y después](antes_y_despues.png) · [Medidas por dibujo y escena](medidas.json) · [Referencias, rutas y licencia](referencias.json).

## Referencias

OpenSketch conserva los trazos hechos en tableta por diseñadores. El artículo declara CC0 para el conjunto e identifica los dibujos de concepto y presentación como parejas alineadas. Se usaron 30 dibujos de presentación ya disponibles en el estudio. Cada uno de los seis profesionales dibujó una casa, un ratón, una botella, unos tubos y una waflera. El registro de referencias identifica cada dibujo, su PNG y el autor por su nombre en OpenSketch. [Artículo, resumen y sección 5](https://repo-sam.inria.fr/d3/OpenSketch/Gryaditskaya_OpenSketch_AuthorsVersion.pdf) · [Dibujos por objeto](https://repo-sam.inria.fr/d3/OpenSketch/Data/sketches/all_sketches_grouped_object.html) · [Licencia declarada en TU Delft](https://repository.tudelft.nl/record/uuid%3A5121447e-588c-4d59-855f-ce9095659e9e).

Se midieron por separado los dibujos de Professional1 a Professional3 y los de Professional4 a Professional6. Las referencias son dibujos industriales en perspectiva. La muestra permite comparar hábitos de línea y ofrece una referencia preliminar para la sala.

## Cómo se midió

- **Grosor y puntas.** Se sumó la oscuridad transversal en los PNG en una ventana de ocho píxeles. El programa excluye cruces y líneas demasiado próximas. Para cada trazo usa el grosor de su centro como referencia. Las puntas se miden cerca del inicio y del final, con el mismo procedimiento en humanos y estudio.
- **Esquinas.** Dos extremos de contornos forman una esquina candidata si sus direcciones se encuentran con suficiente ángulo y cerca de ambas puntas. Se registran los extremos que quedan cortos y los que sobrepasan ese cruce. Una esquina puede contener ambos casos. Se reutilizó el [medidor de uniones](../../nivel_4_3d/uniones/medir_opensketch_uniones.py).
- **Densidad.** El programa suma la longitud de las líneas descriptivas por zona en una cuadrícula de 3 × 3. La longitud se divide entre el lado mayor del dibujo. Se excluyen construcción, ejes, líneas ocultas y sombreado rayado.
- **Detalle lejano.** En los tubos y la waflera se anotó un eje aparente del frente hacia el fondo. Se midió cuánta línea de detalle del boceto conserva una línea próxima en el dibujo de presentación. En la sala se midió la misma clase de conservación entre las dos pasadas usando la distancia 3D a la cámara. El medidor puede reunir dos trazos distintos cuando están muy juntos.

## Comparación

[MEDIDO] Los valores de grosor y distancia son medianas. Entre paréntesis se muestra el intervalo central de la muestra humana.

| Medida | OpenSketch | Línea v2 original | Línea v2 ajustada |
| --- | ---: | ---: | ---: |
| Variación del grosor en el centro del trazo | 0,276 (0,130–0,443) | 0,165 | 0,294 |
| Grosor de la punta de entrada respecto al centro | 0,890 (0,743–1,025) | 0,944 | 0,918 |
| Grosor de la punta de salida respecto al centro | 0,882 (0,380–1,010) | 0,936 | 0,877 |
| Esquinas con algún extremo corto | 119 de 172 (69 %) | 10 de 17 (59 %) | 12 de 18 (67 %) |
| Esquinas con algún extremo pasado | 107 de 172 (62 %) | 6 de 17 (35 %) | 6 de 18 (33 %) |
| Distancia entre los extremos, en proporción al dibujo | 0,00649 (0,00326–0,00963) | 0,00150 | 0,00185 |
| Longitud total de línea dividida entre el lado mayor del dibujo | 15,02 (9,64–20,49) | 8,24 | 8,22 |

[MEDIDO] En el ajuste, la taza quedó en 5,45 de longitud relativa, la silla en 8,22 y la sala en 15,69. El rango observado por dibujo humano fue de 5,14 a 61,60. El programa guarda las nueve zonas de cada dibujo para que puedan revisarse por separado.

[MEDIDO] Entre los pares humanos con detalle disponible, se omitió entre el 81,1 % y el 100 % de la longitud de detalle cercano en siete dibujos y entre el 15,8 % y el 100 % de la longitud lejana en ocho. La zona se estimó visualmente en esos objetos. La sala del estudio parte de un dibujo acabado. En la pasada ajustada perdió nueve guías secundarias del fondo, equivalentes a un 2,0 % de la longitud de detalle lejano. Las arrugas del sofá y el detalle cercano siguieron visibles.

[DECISIÓN DE DISEÑO] La propuesta varía el grosor a lo largo del trazo y afina las puntas abiertas. En la silla y la sala modifica 15 trazos en encuentros angulares y conserva el recorte en las ocultaciones. La proporción de esquinas con huecos se acerca al conjunto humano. La separación entre extremos y la frecuencia de solapes siguen por debajo de sus valores centrales. A esta escala se eligió conservar los contactos visuales de las patas, el asa y los muebles.

[MEDIDO] Cero desacuerdos en 284 915 comparaciones de visibilidad entre las seis imágenes. Cada captura anterior coincidió píxel por píxel con la línea v2 vigente. En la lámina, la taza cambia de grosor a lo largo de la boca y el asa, la silla conserva el asiento y el respaldo unidos y la sala simplifica la ventana y algunas juntas lejanas del piso.

OpenSketch reúne dibujos de diseñadores industriales. El rango de esta muestra no representa específicamente a los fondistas de anime. La línea ajustada es una propuesta verificada en tres vistas estáticas. El comando usa la mano local en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/nivel_8_linea_limpia/contra_humanos/generar.py
```
