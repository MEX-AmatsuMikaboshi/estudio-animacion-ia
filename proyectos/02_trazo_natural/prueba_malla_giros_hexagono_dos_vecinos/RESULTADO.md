# T11 · Un segundo vecino en los giros del hexágono

[CÁLCULO] Al habilitar un segundo punto a cada lado de los giros, el mínimo bajó de **223 a 219 pasos de 1 a menos de 5 px**. De los 133 pasos que en la ronda anterior quedaban por debajo de 5 px en cualquier recorrido, **129 siguen cortos**. Los cuatro restantes pueden alcanzar 5 px por separado. Dos lo hacen en la variante evaluada. Se habilitaron 381 puntos adicionales en 72 trazos y el mínimo bajó en cuatro de los 95 trazos. [Criterio](criterio.md) · [Detalle por paso](por_paso.csv) · [Medición](medicion.json).

[DECISIÓN DE DISEÑO] Conservé la malla de 32 divisiones, las distancias mínimas, el tope de desplazamiento de 5 px desde la mezcla y la zona que se considera giro. En los cuatro trazos que mejoraron, elegí el recorrido que alcanza el mínimo moviendo lo menos posible los puntos frente al control 64/16, según la suma de los desplazamientos al cuadrado. Los otros recorridos conservaron las posiciones de la variante de un vecino. Los tiempos, extremos y pausas se conservaron en todos los trazos.

## Validación en CPU

| [MEDIDO] | Control 64/16 | Un vecino por lado | Dos vecinos por lado |
|---|---:|---:|---:|
| Pasos cortos en los giros | 234 de 563 | 223 de 563 | 219 de 563 |
| Proporción de pasos cortos en los giros | 41,56 % | 39,61 % | 38,90 % |
| Proporción de pasos cortos en el hexágono completo | 9,80 % | 9,56 % | 9,47 % |
| Pasos positivos de menos de 1 px | 18 | 18 | 18 |
| Pasos de 1 a menos de 1,1 px en el hexágono completo | 123 | 134 | 139 |
| Distancia al frenado humano (KS) | 0,15722 | 0,15591 | 0,15591 |
| Error medio de forma | 0,658645 % | 0,658486 % | 0,658459 % |
| Exactitud balanceada del juez fijo, todas las figuras | 54,72 % | 54,72 % | 54,72 % |

[MEDIDO] En los giros de los dibujos humanos, el 13,06 % de los pasos cae entre 1 y menos de 5 px. Con dos vecinos, la proporción de la mano bajó 0,71 puntos porcentuales frente a un vecino. El intervalo del 95 % al reagrupar por dibujo va de 0,16 a 1,44 puntos de reducción. Se cumplieron las ocho condiciones de validación frente a ambas referencias y se reprodujeron las 814 puntuaciones de la variante de un vecino. [Puntuaciones](por_trazo.csv) · [Medición completa](medicion.json).

## Qué vi en las láminas

En el giro ampliado, los dos puntos que casi se tocaban se separan siguiendo la misma curva. El paso pasa de 1,25 a 5,57 px en ese recorrido y queda un paso corto menos en el trazo. En las figuras completas, el contorno y la abertura del hexágono se ven prácticamente iguales. [Giro ampliado](vecinos.png) · [Figuras completas](comparacion.png).

[MEDIDO] Distinguí 10 de 24 figuras en la hoja a ciegas. Tomé como humanas varias figuras de la mano con lados asimétricos o una abertura amplia. Clasifiqué como máquina varias figuras humanas con lados bastante parejos. La selección usa una semilla distinta a la ronda anterior. [Hoja a ciegas](hoja_a_ciegas.png) · [Hoja rotulada](hoja_rotulada.png) · [Lectura](lectura_ciega.txt).

## Propuesta para el examen formal

Propongo 32 divisiones y dos vecinos por lado. La reducción se concentra en cuatro trazos. La proporción de pasos cortos en los giros todavía supera la referencia humana y el conjunto tiene cinco pasos más en la franja de 1 a menos de 1,1 px que la variante de un vecino. **Examen formal y revisión externa NO EJECUTADOS.**

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_malla_giros_hexagono_dos_vecinos/medir.py

[MEDIDO] Se reprodujeron los 234 registros previos. La comprobación de extremos fijos, inclusión de posiciones y enumeración de recorridos en un ejemplo pequeño quedó APROBADA. Nueve salidas coincidieron por SHA-256 al regenerar la prueba. [Salida del programa](salida.txt) · [Huellas de regeneración](regeneracion.txt).
