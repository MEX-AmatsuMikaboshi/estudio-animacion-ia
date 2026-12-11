# La primera mano que aprende de trazos humanos

La mano sigue bien muchas líneas y curvas. El problema más visible aparece al girar: en algunos zigzags se salta una esquina y en algunas espirales cruza de una vuelta a otra. En `hoja_50_guias_nuevas.png` se aprecia en las columnas 2 y 5 de las dos últimas filas. En `hoja_5_repeticiones.png`, comparar la misma espiral en las repeticiones 2, 3 y 4: la tercera pierde el recorrido y las otras dos lo conservan.

### Resultados de esta vuelta

[MEDIDO con `herramientas/trazo_mano.py dibujar`; detalle en `resultados.json`.] Los primeros cinco grupos usan las mismas 400 guías, cien por categoría. El último reúne diez guías inventadas por forma. En todos se usa la misma referencia humana de movimiento.

| Grupo | Naturalidad sobre 100 | Error medio de forma | El juez v1 llamó humanos |
|---|---:|---:|---:|
| Trazos humanos originales | 94,9 | 0,36 % | 99,0 % |
| Mano aprendida | 83,6 | 1,93 % | 92,25 % |
| Mano aprendida redondeada a píxeles | 83,4 | 1,94 % | 94,5 % |
| Regla de movimiento suave (*minimum jerk*) | 54,2 | 0,70 % | 0,5 % |
| Misma regla con temblor sinusoidal | 59,3 | 0,79 % | 0,25 % |
| Mano aprendida en las 50 guías nuevas | 77,2 | 1,72 % | 96,0 % |

[MEDIDO] En las guías nuevas, el error medio de forma fue 0,61 % en líneas, 0,96 % en C, 1,18 % en S, 3,01 % en zigzags y 2,84 % en espirales. Las cinco repeticiones de cada guía tuvieron duraciones distintas. Por ejemplo, la misma recta tardó 90, 240, 316, 584 y 249 ms. En la hoja a ciegas, Codex identificó correctamente 16 de los 24 orígenes antes de ver la clave. Es una lectura de una sola hoja. Las elecciones y el recuento están en `verificar_entrega.py` y `salida_verificar.txt`.

**Pruebas técnicas.** Preparación, carga del modelo y del optimizador, dibujo de las hojas y exportación de 400 trazos con tiempos crecientes: APROBADAS en este alcance. Cierre normal del proceso de entrenamiento: FALLIDA. El vigilante registró el código de Windows `0xC0000409` después del guardado final en el paso 34 540. El entrenamiento alcanzó 78 °C y 198 W de máximo, con cero pausas para enfriar, según `salida_entrenar.txt` y `gpu_entreno.csv`. El proceso que volvió a cargar ese modelo y produjo las hojas terminó con código 0.

**Examen T06.** NO EJECUTADO. En las 50 guías nuevas ya se observa una nota de movimiento inferior a la meta de 80/100. La hoja a ciegas previa usa guías derivadas de dibujos humanos, donde la mano obtuvo mejor resultado. Quedan pendientes el juez reentrenado y el examen del nivel.

## Cómo repetir la prueba

Desde la raíz del estudio, en PowerShell, ejecutar los comandos uno por uno. El primero prepara los datos en CPU. El segundo entrena en la gráfica y escribe el modelo en `mano.pt`. El tercero vuelve a dibujar y medir usando ese modelo.

```powershell
python -I herramientas/trazo_mano.py preparar
python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/gpu_entreno.csv -- python -I herramientas/trazo_mano.py entrenar --minutos 15
python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/gpu_dibujar.csv -- python -I herramientas/trazo_mano.py dibujar
python -I proyectos/02_trazo_natural/nivel_1_mano/verificar_entrega.py
```

Para continuar desde el punto de control después de una interrupción, añadir `--continuar` al final del comando de entrenamiento. El presupuesto se fija en minutos, por lo que repetir el entrenamiento completo puede producir un número distinto de pasos. Para reproducir las hojas con las semillas originales basta el tercer comando y el mismo `mano.pt`.

## De dónde sale el movimiento

La guía indica a dónde ir. A cada paso, la red recibe una parte de la guía por delante de la punta y el movimiento anterior. Aprende varias opciones para el próximo desplazamiento y una probabilidad de levantar la punta. Al dibujar, elige al azar entre esas opciones. Los intervalos de tiempo entre puntos se toman de los ejemplos de entrenamiento. La red aprende cuánto avanzar en ese intervalo. [DECISIÓN DE DISEÑO, implementación en `herramientas/trazo_mano.py`.]

[MEDIDO] Se prepararon 48 000 trazos para entrenar y 2 402 para seguir el aprendizaje, de las categorías línea, garabato, zigzag y círculo. Cada dibujo completo se asignó a un solo grupo antes de extraer sus trazos. Se desconoce si una persona participó en ambos grupos. Recuento en `salida_preparar.txt`.

Datos de Google Creative Lab. Se usaron las coordenadas y los tiempos de los dibujos reconocidos de *The Quick, Draw! Dataset*, en formato raw, con licencia CC BY 4.0. [Fuente y licencia](https://github.com/googlecreativelab/quickdraw-dataset).

## Cómo leer las hojas y las medidas

El gris muestra la guía y el punto verde marca dónde empezó el trazo. El azul señala los movimientos lentos y el rojo los rápidos dentro de cada trazo. Para mirar sin conocer el origen, abrir primero `hoja_a_ciegas_previa.png` y después consultar `hoja_a_ciegas_previa_clave.json`.

- **Naturalidad del movimiento.** El programa compara las distribuciones de rasgos del conjunto con una referencia humana de las cuatro categorías. Un 100 indica coincidencia en los rasgos medidos. La nota describe al grupo de trazos. Fuente del cálculo: `herramientas/trazo_naturalidad.py`.
- **Error de forma.** Se miden distancias en ambos sentidos entre el trazo y la guía y se dividen por el lado mayor de la guía, con un mínimo de 0,05 unidades para ese divisor. El promedio incluye los tramos de la guía que la punta dejó sin recorrer. Fuente del cálculo: `error_guia` en `herramientas/trazo_mano.py`.
- **Juez v1.** La cifra indica la fracción de trazos clasificables que el juez previo llamó humanos. Este juez se entrenó con los ejemplos artificiales de T04. El examen T06 requiere entrenar un juez contra esta mano.
