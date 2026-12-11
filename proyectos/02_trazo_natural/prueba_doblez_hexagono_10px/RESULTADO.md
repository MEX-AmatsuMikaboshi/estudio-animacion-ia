# T11 · El doblez tras retirar un punto del hexágono

[MEDIDO] En validación, retirar el punto dejó **4 de 32 giros por debajo del percentil 10 humano**, la misma cantidad que antes. Al comparar cada giro consigo mismo, el mayor doblez aumentó en 18, disminuyó en 8 y quedó igual en 6. El cambio mediano fue de **+0,50°**, con un intervalo del 95 % de **0,00° a +2,35°**. La prueba no dio una señal de suavizado general. [Medición](medicion.json) · [Distribución](distribucion.png).

| Apoyo a cada lado del punto medido | Mediana humana | Mediana con el punto | Mediana sin el punto | Mediana del cambio por giro | Giros bajo el percentil 10 humano, con → sin |
|---:|---:|---:|---:|---:|---:|
| 1 px | 40,70° | 37,18° | 36,74° | +0,23° | 4 → 4 |
| 2 px | 45,92° | 46,57° | 43,94° | +0,50° | 4 → 4 |
| 4 px | 49,93° | 51,63° | 48,85° | +0,09° | 3 → 2 |

[MEDIDO] La mediana de cada versión ordena sus ángulos por separado. La mediana del cambio primero resta los dos ángulos del mismo giro y después ordena esas diferencias. Por eso la mediana de una versión puede bajar aunque el cambio mediano por giro sea positivo. Con 2 px de apoyo, la distancia máxima entre las curvas de personas y de la mano pasó de 0,113 a 0,103. Con 4 px pasó de 0,099 a 0,101. [Criterio](criterio.md) · [Datos por par](pares.csv) · [Datos de personas](personas.csv).

[MEDIDO] Se reconstruyeron los 33 giros modificados. De ellos, 32 pertenecen a 31 dibujos y tienen 10 px de recorrido por lado antes y después. Los 205 giros de referencia salieron de 51 de los 60 hexágonos dibujados por personas en validación. Las esquinas humanas se localizaron por su forma y los puntos de la mano se habían seleccionado por sus pasos cortos. Al agrupar por el ángulo más amplio, las medianas subieron en los dos grupos intermedios y bajaron en el grupo de 75° o más, que solo tiene cuatro pares. Dos giros de la mano quedaron por debajo de los 35° usados para localizar las esquinas humanas. [Medición por magnitud del giro](medicion.json).

[MEDIDO] A `m3393` le quedaron 8,93 px por el lado más corto. En una ventana de 8 px por lado, medida aparte, su doblez bajó de **79,01° a 56,77°**. En la lámina ampliada, `m3395` pierde filo en la punta, `m3423` apenas cambia y `m3407` concentra el doblez en un tramo más corto. Las referencias de la derecha se eligieron por cercanía del ángulo medido con 8 px de apoyo. [Ventanas ampliadas](ventanas.png) · [Datos por par](pares.csv).

## Estado de la propuesta

[MEDIDO] El juez fijo mantuvo **54,72 %** de exactitud balanceada para todas las figuras y **51,74 %** para hexágonos. Se reprodujeron sus 814 puntuaciones. Con la retirada quedan **186 de 530** pasos de 1 a menos de 5 px en giros, frente a **219 de 563** con los dos vecinos. Las pruebas de la medida, la reproducción del juez fijo y la regeneración de seis salidas quedaron **APROBADAS** dentro de esta validación. Examen formal y revisión externa **NO EJECUTADOS**. [Medición](medicion.json) · [Salida](salida.txt) · [Huellas de regeneración](regeneracion.txt).

[DECISIÓN DE DISEÑO] Mantengo la retirada sin límite como propuesta para el examen formal. La siguiente vuelta puede medir el frenado en estas mismas ventanas comparando la velocidad en los 4 px centrales con la velocidad en los 4 px exteriores de cada lado. Así se comprueba el efecto local de unir dos pasos en uno.

## Cómo repetir la medición

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_doblez_hexagono_10px/medir.py
