# Examen del nivel 1 · intento 3 (mano v3)

**FALLIDO en validación; examen final NO EJECUTADO.** La mano v3 no superó a la v2 en las pruebas previas, así que no se gastaron dibujos nuevos de examen (las reglas piden comparar primero en validación).

## Qué se probó

Hipótesis del intento 2: al preparar los datos de la mano, cada punto humano se movió al azar ±0,5 píxel (para borrar los escalones de la pantalla) y la red aprendió ese ruido como temblor. Por eso la mano cambia de dirección entre pasos más que una persona.

Experimento [DECISIÓN DE DISEÑO]: `herramientas/trazo_mano_v3.py` reentrena **la misma red** con los mismos 50 402 trazos, pero sin el ruido al azar: el camino humano se suaviza un poquito (filtro gaussiano de 0,8 puntos) y la salida se vuelve a pasar a píxeles, como la pantalla. Se dibuja con el ritmo de la v2. Entrenamiento: 15 min con el vigilante, 94 épocas, paso 34 967, máx. 77 °C y 195 W ([registro](../salida_entrenar_v3.txt), [CSV](../gpu_entreno_v3.csv)). El proceso volvió a cerrarse con 0xC0000409 **después** de guardar; el modelo carga bien.

## Resultado en las 480 guías de validación del intento 2

[MEDIDO con `comparar_v2.py`, salida en [`comparar_v2.json`](comparar_v2.json)]. Juez = el del intento 2 (entrenado contra la v2).

| Medida | Persona | Mano v2 | Mano v3 |
|---|---:|---:|---:|
| Giro mediano entre pasos (rad) | 0,095 | 0,142 | **0,111** (mejor) |
| Autocorrelación del largo de paso (mediana) | 0,60 | 0,55 | **0,81** (peor: pasos demasiado parejos) |
| Pasitos cortos (mediana por trazo) | 5,8 % | 12,3 % | 12,6 % (igual) |
| Naturalidad (/100) | 95,5 | 92,7 | **87,5** (peor) |
| Error de forma | 0,28 % | 0,99 % | **1,64 %** (peor) |
| Llamados humanos por el juez del intento 2 | 396/480 | 30/480 | 32/480 |

**Conclusión:** la hipótesis se confirma solo en parte. Quitar el ruido redujo el temblor de dirección, pero suavizar por puntos volvió los pasos demasiado parejos y no tocó los pasitos cortos. La pista principal está en otro lado (abajo).

## Lo que sí se aprendió (pista para el intento 4)

[MEDIDO con `paso_y_tiempo.py`, salida en [`paso_y_tiempo.json`](paso_y_tiempo.json)]. Dentro de cada trazo humano, el largo de un paso **no** crece con su intervalo de tiempo: la correlación mediana es **−0,08**. En la mano v2 es **+0,09** (y +0,01 en la v3).

En sencillo: la pantalla de Quick, Draw! no anota puntos a reloj fijo. Anota un punto **cuando la pluma se mueve**, así que el tiempo entre puntos depende del movimiento: si la mano va lenta, pasan más milisegundos y el paso sigue siendo corto. Nuestra mano recibe los tiempos de afuera (copiados de una persona) y avanza en proporción al tiempo, como si fuera un reloj. Eso explica por qué en el intento 2, aun dándole a la mano los tiempos exactos de la persona, el juez casi no se engañaba (87 de 480). [La explicación del aparato es una inferencia de los datos: SIN VERIFICAR en la documentación de Quick, Draw!]

**Intento 4 [DECISIÓN DE DISEÑO]:** que la mano **decida ella misma el tiempo** de cada punto: primero el intervalo (de los datos humanos de la v1, con su primer y último intervalo) y después el paso, sabiendo ese intervalo. Así el tiempo y el movimiento salen acoplados como en la persona.

## Cómo reproducir

```
python -I herramientas/trazo_mano_v3.py preparar
python -I herramientas/trazo_vigilante.py --csv proyectos/02_trazo_natural/nivel_1_mano/gpu_entreno_v3.csv -- python -I herramientas/trazo_mano_v3.py entrenar --minutos 15
python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento3/comparar_v2.py
python -I proyectos/02_trazo_natural/nivel_1_mano/examen_intento3/paso_y_tiempo.py --v3
```

`preparar.py` y `examen.py` de esta carpeta están listos (excluyen los dibujos de los intentos 1 y 2), pero **no se corrieron**.

Datos: Google Creative Lab, *The Quick, Draw! Dataset*, raw, CC BY 4.0, https://github.com/googlecreativelab/quickdraw-dataset
