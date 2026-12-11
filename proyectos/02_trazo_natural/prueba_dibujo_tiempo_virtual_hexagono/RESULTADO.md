# T11 · La marca de tiempo funciona durante el dibujo

[MEDIDO] En CPU y validación, la punta llegó a la posición proyectada en el instante original en **32 de 32 giros**. El dibujo reprodujo las **96 duraciones** de las tres franjas de cada giro, con un error máximo de **3,51 × 10⁻¹¹ ms**. Se verificaron **2 193 puntos** guardados, con sus coordenadas y tiempos intactos. Los ejemplos de prueba reprodujeron también la pausa si la marca cae al inicio o al final de un tramo. Las 32 proyecciones de validación quedaron dentro del tramo. [Medición](medicion.json) · [Marcas](marcas.json).

| Medida | Con el punto | Sin el punto | Sin el punto y con marca | Personas |
|---|---:|---:|---:|---:|
| Velocidad mediana del centro respecto a los lados | 69,75 % | 85,62 % | 69,74 % | 32,73 % |
| Pasos de 1 a menos de 5 px en los giros | 219 de 563 (38,90 %) | 186 de 530 (35,09 %) | 186 de 530 (35,09 %) | 29 de 222 (13,06 %) |

[MEDIDO] El juez fijo reprodujo **814 puntuaciones**, con **54,72 %** de exactitud balanceada en todas las figuras y **51,74 %** en hexágonos. El juez recibe los puntos guardados. Las duraciones se midieron siguiendo el avance de la punta en el dibujo. El recuento de pasos cubre todos los giros de validación. Los tiempos corresponden a 32 de las 33 retiradas. Al giro restante (`m3393`, trazo 0) le faltaba recorrido para la misma ventana de 10 px a cada lado. [Control previo](../prueba_tiempo_virtual_hexagono/RESULTADO.md) · [Salida del programa](salida.txt).

En la tira, ambas puntas coinciden en las columnas de entrada y salida. En el cuadro del instante original, la punta con marca está junto al quiebre y la otra queda más arriba. Las separan **3,26 px** en las coordenadas de la medición. [DECISIÓN DE DISEÑO] La tira muestra el giro con mayor separación de las puntas en ese instante para que se vea la diferencia. [Tira](tira_frenado.png).

La interpolación experimental pasó la prueba de validación. [DECISIÓN DE DISEÑO] Se propone usar la marca durante el dibujo en el próximo examen formal de nivel 2. El examen formal y la revisión externa figuran como **NO EJECUTADOS**. [Decisión pendiente](../bucle/REVISAR_EN_LA_MANANA.md).

## Cómo repetir la prueba

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_dibujo_tiempo_virtual_hexagono/comprobar.py

[MEDIDO] El JSON de marcas, el JSON de medición, la tira y el registro coincidieron por SHA-256 en las dos corridas. [Huellas](regeneracion.txt).
