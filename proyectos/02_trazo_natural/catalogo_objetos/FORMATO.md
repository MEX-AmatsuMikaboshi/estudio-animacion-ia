# Formato del catálogo de objetos cotidianos

[DECISIÓN DE DISEÑO] Cada objeto tiene una carpeta con nombre corto y estable. Su línea en el índice enlaza directamente a la ficha, el guion, la hoja y el video.

| Archivo | Contenido |
|---|---|
| `guion.json` | Identifica el objeto y su constructor 3D. Incluye parámetros con unidades, semilla y datos de cámara. El comando de la ficha debe leer este archivo y usar los parámetros para regenerar los dibujos con el director v6. |
| `ficha.md` | Partes del objeto, medidas, fuentes, orden de construcción, alcance de las pruebas y comando de regeneración. |
| `hoja_vistas.png` | Tres filas de altura por ocho columnas de giro, con pasos de 45°. Las columnas conservan el mismo ángulo en las tres filas. |
| `vuelta.mp4` | Giro completo con perspectiva. La ficha explica la ruta y los cambios de altura. |
| `examen.json` | Criterios, estado de cada prueba, resultados por vista y diagnóstico del juez con su grupo de comparación. |
| `RESULTADO.md` | Resumen del examen y observaciones de la hoja o la tira. |

La ficha distingue las medidas publicadas para un producto concreto de las dimensiones elegidas para el dibujo. Las elecciones llevan [DECISIÓN DE DISEÑO], las deducciones geométricas [CÁLCULO] y las pruebas ejecutadas [MEDIDO]. Si falta respaldo para una medida real, se marca [SIN VERIFICAR] [DATO NO VERIFICADO].

## Pruebas por objeto

[DECISIÓN DE DISEÑO] Se conserva la tolerancia de T22 para la forma. El error medio de los trazos de cada vista frente a sus guías debe quedar en 2 % o menos del tamaño de referencia que devuelve el director. Se comprueba el tapado de las guías con rayos 3D y profundidad proyectada y se registran los desacuerdos. Si una vuelta regresa a la misma cámara, se comprueba el cierre con la tolerancia de T22 de 1 % del tamaño proyectado. Cada ficha detalla las pruebas propias del objeto. [Criterio de la taza en T22](../nivel_4_3d/objetos_reales/taza/criterio.md).

La medida de naturalidad usa los trazos con su tiempo. Cada examen identifica los grupos de referencia y control de OpenSketch. El juez se reporta como diagnóstico con su versión, clases y cantidad de trazos. Los estados técnicos posibles son **APROBADA**, **FALLIDA**, **NO EJECUTADA** y **BLOQUEADA**. La entrada queda como propuesta para revisión del usuario. [Datos de OpenSketch](../datos/opensketch/LEEME.md) · [Artículo](https://doi.org/10.1145/3355089.3356533).

[DECISIÓN DE DISEÑO] En el regenerador común, la vuelta empieza trazo a trazo, gira 360° a la altura intermedia de la hoja, sube y vuelve a girar 360° a la altura alta. El florero, el vaso y el plato añaden una subida hasta 89° para mirar el fondo. En esas tres piezas de perfil circular, el giro alrededor del eje conserva su dibujo a una misma altura. El examen cuenta una sola vez las comparaciones de visibilidad de esa vista repetida. Las tazas abiertas con asa usan el regenerador de la taza y terminan casi encima. La altura de su segunda órbita se elige para que se vea el centro del fondo. [Regenerador común](generar.py) · [Regenerador de la taza](taza/generar.py).

[DECISIÓN DE DISEÑO] La tanda de cocina empieza con la línea limpia terminada. Los dos giros del fregadero usan pasos de 10°. La estufa usa una vuelta alta en pasos de 22,5° para ver los cuatro quemadores. Cada objeto conserva las tres alturas y los 24 dibujos de la hoja. El diagnóstico de naturalidad y el juez se aplican a los trazos de la mano que alimentan el entintado. [Criterio de la tanda](../nivel_9_fondos/cocina/criterio.md).

[DECISIÓN DE DISEÑO] La tanda de referencias estudiadas pasa al catálogo objetos reconstruidos en 3D desde dibujos de la galería de libre uso de Ghibli. Solo se toman sus medidas, nunca sus píxeles. Usa `referencias_estudiadas.py` con la línea v2 y el regenerador común. La vuelta da un solo giro a la altura alta. Cada ficha separa lo medido en la reconstrucción, lo supuesto y lo decidido. Las tazas aplican la regla de la banda del labio: desde arriba, la elipse de adentro de la boca se aplasta hacia su centro para que la banda se lea pareja, como en el dibujo de referencia. El asa lleva la orilla donde sale de la pared, para que sus puntas cierren contra el cuerpo. [Constructor](referencias_estudiadas.py) · [Reconstrucciones](../estudio_referencias/reconstruccion_v1/README.md).

[DECISIÓN DE DISEÑO] La tanda de recámara empieza con la línea v2 terminada y hace dos giros en pasos de 10°. La hoja contiene 24 dibujos a tres alturas. Los guiones usan `muebles_recamara` y se ejecutan con el mismo regenerador. El examen registra el error de forma y el diagnóstico de naturalidad de la mano que alimenta la línea. [Constructor](muebles_recamara.py) · [Regenerador común](generar.py).

Desde la raíz del estudio, este comando verifica los enlaces, las hojas, la reproducción de los MP4 y una variante de cada guion registrado. El resultado queda en `verificacion.json`.

Para la tercera tanda, también comprueba el barrido de la puerta, el cambio de cara visible de la rueda y el celular y el ocultamiento de las barras de la alcantarilla. Para la cuarta, mide el sello aplanado del tubo y su tapa. En el lavabo comprueba que un rayo pase por el centro del desagüe, que la taza bloquee otro rayo al lado y que la boca del grifo quede sobre la abertura. [Verificador del catálogo](verificar_catalogo.py).

```powershell
python -B -I proyectos/02_trazo_natural/catalogo_objetos/verificar_catalogo.py
```

Para volver a comprobar las dos entradas de cocina y conservar las verificaciones anteriores:

```powershell
python -I -B proyectos/02_trazo_natural/catalogo_objetos/verificar_catalogo.py --solo fregadero estufa
```
