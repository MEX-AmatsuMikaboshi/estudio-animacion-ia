# T11 · Qué cambia al duplicar las divisiones en los giros

[CÁLCULO] Con 32 divisiones, el mínimo pasó de **227 a 223 pasos de 1 a menos de 5 px** entre dos puntos del giro. De los 140 pasos que con 16 divisiones quedaban por debajo de 5 px en cualquier recorrido completo, **133 siguen cortos**. Siete más pueden llegar a 5 px por separado. Tres de esos siete alcanzan los 5 px en la variante evaluada. El mínimo bajó en cuatro de los 95 trazos de la mano. [Criterio](criterio.md) · [Detalle por paso](por_paso.csv) · [Medición](medicion.json).

[DECISIÓN DE DISEÑO] Conservo el recorrido de 16 divisiones donde el mínimo es igual. En los cuatro trazos donde baja, elijo el recorrido que menos mueve los puntos frente al control 64/16, según la suma de desplazamientos al cuadrado. Mantengo las posiciones candidatas anteriores, los dos pisos de distancia, el tope de 5 px desde la mezcla, los tiempos de grabación, los extremos y las pausas.

## Validación en CPU

| [MEDIDO] | Control 64/16 | 16 divisiones | 32 divisiones |
|---|---:|---:|---:|
| Pasos cortos en los giros | 234 de 563 | 227 de 563 | 223 de 563 |
| Proporción de pasos cortos en los giros | 41,56 % | 40,32 % | 39,61 % |
| Proporción de pasos cortos en el hexágono completo | 9,80 % | 9,64 % | 9,56 % |
| Pasos positivos menores de 1 px | 18 | 18 | 18 |
| Distancia al frenado humano (KS) | 0,15722 | 0,15591 | 0,15591 |
| Error medio de forma | 0,658645 % | 0,658447 % | 0,658486 % |
| Exactitud balanceada del juez fijo, todas las figuras | 54,72 % | 54,72 % | 54,72 % |

[MEDIDO] Los giros de las personas tienen 13,06 % de pasos cortos. De 16 a 32 divisiones, la proporción en los giros de la mano cayó 0,71 puntos porcentuales, con un intervalo del 95 % de 0,17 a 1,37 puntos de reducción al reagrupar por dibujo. El cambio en forma quedó dentro de la tolerancia fijada. La malla de 32 cumplió las ocho condiciones frente al control y frente a la malla de 16. Se reprodujeron las 814 puntuaciones de la malla de 16 con el juez fijo. [Puntuaciones](por_trazo.csv) · [Medición](medicion.json).

## Qué vi en las láminas

En la ampliación, un par de puntos casi juntos se separa siguiendo el mismo borde. Su distancia sube de 1,52 a 5,53 px y los pasos cortos de ese trazo bajan de 11 a 10 [MEDIDO]. El contorno del hexágono completo se ve prácticamente igual. [Ampliación](malla.png) · [Comparación de figuras completas](comparacion.png).

[MEDIDO] Distinguí 20 de 24 figuras en la hoja a ciegas. Confundí con dibujos humanos dos figuras de la mano con aberturas marcadas y clasifiqué como máquina dos hexágonos humanos con contornos bastante regulares. La mezcla se escogió con una semilla nueva, así que esta lectura corresponde a esta hoja. [Hoja a ciegas](hoja_a_ciegas.png) · [Hoja rotulada](hoja_rotulada.png) · [Lectura](lectura_ciega.txt).

## Propuesta

Propongo la variante de 32 divisiones para el examen formal del nivel 2. La mejora se concentra en cuatro trazos de la muestra y aún se distinguen muchas figuras en la hoja a ciegas. **Examen formal NO EJECUTADO. Revisión externa NO EJECUTADA.**

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_malla_giros_hexagono_32/medir.py

[MEDIDO] La comprobación por enumeración, la conservación de las posiciones anteriores y la reproducción de los 234 registros de partida quedaron APROBADAS. Al repetir las dos rondas, coincidieron por SHA-256 las nueve salidas de la malla de 16 y las nueve de la de 32. [Salida del programa](salida.txt).
