# T11 · La mano frena menos al retirar el punto

[MEDIDO] En validación, el centro de las esquinas quedó relativamente más rápido en **27 de 32 giros** al retirar el punto. Al comparar cada giro consigo mismo, el cociente entre la velocidad del centro y la de los lados subió una mediana de **17,86 %**, con un intervalo del 95 % de **14,75 % a 30,29 %**. En 15 de los 32 giros el cociente superó el percentil 90 humano, frente a 12 antes de retirar el punto. [Gráfica](frenado.png) · [Medición](medicion.json) · [Criterio](criterio.md).

| Giros medidos | Mediana de velocidad del centro respecto a los lados | Giros con el centro más lento que los lados |
|---|---:|---:|
| Personas | 0,33× | 182 de 205 |
| Mano con el punto | 0,70× | 20 de 32 |
| Mano sin el punto | 0,86× | 17 de 32 |

[MEDIDO] En la gráfica gris, la curva humana sube antes. Las curvas de la mano quedan a su derecha casi en todo el recorrido y la curva oscura, correspondiente a la retirada, queda generalmente más a la derecha que la de la versión con el punto. La distancia máxima entre las curvas acumuladas de la mano y de las personas aumentó de 0,373 a 0,424. [Gráfica](frenado.png) · [Pares](pares.csv) · [Personas](personas.csv).

Los pares son los 32 giros con ventana completa de los 33 que cambió la retirada. Los humanos son 205 giros de los mismos hexágonos de validación. Las esquinas de personas se localizaron por la forma y los pares de la mano se eligieron por sus pasos cortos. La comparación contra personas describe estas muestras. El cambio pareado mide el efecto de retirar el punto y volver a interpolar el movimiento en el tramo unido. La retirada también recorta el recorrido y puede mover el centro de la ventana. [Selección original](../prueba_doblez_hexagono_10px/criterio.md) · [Método](criterio.md).

[MEDIDO] Se reprodujeron las **814 puntuaciones** del juez fijo en CPU, con **54,72 %** de exactitud balanceada total y **51,74 %** en hexágonos. Las comprobaciones del cálculo y del juez quedaron **APROBADAS** dentro de esta validación. El examen formal y la revisión externa quedaron **NO EJECUTADOS**. [Salida del programa](salida.txt).

[DECISIÓN DE DISEÑO] Mantengo la retirada sin límite como candidata por la reducción de pasos cortos, con el frenado local como reparo. En la siguiente ronda, comprobar si conservar el instante original del giro recupera frenado con el recorrido posterior fijo. Usar el punto proyectado como marca de tiempo virtual solo para la medición y comparar las velocidades en las mismas franjas y con los mismos centros.

## Cómo repetir la medición

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_frenado_hexagono_10px/medir.py
