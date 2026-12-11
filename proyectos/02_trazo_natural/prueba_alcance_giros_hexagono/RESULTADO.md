# T11 · Alcance de cada paso corto del giro

[CÁLCULO] Con los dos pisos de distancia y las posiciones candidatas actuales, **167 de los 234 pasos cortos quedan por debajo de 5 px en cualquier recorrido completo**. Los otros 67 pueden alcanzar 5 px por separado. En 58 casos se conserva el total de pasos cortos del trazo y en 9 aumenta en uno. El mínimo conjunto sigue en 234. La cuenta corresponde a 95 trazos de 60 hexágonos de la mano en validación. [Criterio](criterio.md) · [Medición](medicion.json) · [Detalle por paso](por_paso.csv).

El cálculo sigue las posiciones desde el inicio y desde el final de cada trazo. Solo cuenta una distancia cuando sus dos puntos se pueden conectar a ambos extremos en el orden del movimiento. Conserva la zona ampliada, el tope de desplazamiento, los extremos y las pausas. La prueba por enumeración comprobó el método en un recorrido pequeño. [Programa](medir.py) · [Selección de posiciones](../prueba_coste_giros_hexagono/medir.py).

## Qué limita a los 167 pasos

| Piso que se conserva en el cálculo | Pasos que ahora pueden alcanzar 5 px |
|---|---:|
| 1 px en los pasos protegidos | 44 |
| 5 px en los pasos protegidos fuera del giro | 139 |
| Se retiran ambos pisos | 154 |

[CÁLCULO] Treinta pasos aparecen en ambas primeras filas. Uno alcanza 5 px solo cuando se quitan los dos pisos y 13 siguen cortos incluso así. Se conservó el resto de las condiciones en todas las comparaciones. [Detalle por paso](por_paso.csv).

## Qué vi en la lámina

Los dos puntos negros pasan de estar juntos al entrar en el giro a abarcar un tramo más largo del borde. El paso marcado pasa de **1,31 a 5,31 px** [CÁLCULO]. También se desplazan los puntos vecinos y el trazo conserva un paso corto. Las dos ampliaciones usan la misma escala. [Lámina](alcance.png).

[MEDIDO] La comprobación por enumeración y la reproducción de los mínimos anteriores quedaron APROBADAS. Las cuatro salidas de esta ronda y las seis de la ronda anterior coincidieron por SHA-256 al regenerarlas. Forma, frenado, juez fijo, examen formal y revisión externa quedaron NO EJECUTADOS. [Salida del programa](salida.txt).

[DECISIÓN DE DISEÑO] En la próxima vuelta, añadir posiciones intermedias a las candidatas de la zona ampliada y conservar las originales y ambos pisos. Recalcular el mínimo conjunto y cuántos pasos siguen limitados para comprobar si la separación entre candidatas contribuye al exceso.

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_alcance_giros_hexagono/medir.py
