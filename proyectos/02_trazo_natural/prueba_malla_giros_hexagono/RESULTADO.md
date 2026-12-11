# T11 · Más posiciones entre puntos del giro

[CÁLCULO] Duplicar de 8 a 16 las divisiones por lado redujo de **234 a 227** el mínimo de pasos de 1 a menos de 5 px en las esquinas. De los 234 pasos cortos originales, 140 siguen por debajo de 5 px en cualquier recorrido completo, frente a 167 con la malla anterior. De los 27 que ahora pueden alargarse por separado, 12 permiten bajar el total de pasos cortos de su trazo y 15 lo conservan. [Criterio](criterio.md) · [Medición](medicion.json) · [Detalle por paso](por_paso.csv).

## Validación en CPU

[DECISIÓN DE DISEÑO] Reconstruí el mínimo solo en los seis trazos que lo redujeron. Entre recorridos con el mismo mínimo, elegí el que menos movía los puntos respecto del control según la suma de desplazamientos al cuadrado. Conservé las posiciones candidatas anteriores, el tope de 5 px desde la mezcla, los dos pisos de distancia, los tiempos, los extremos y las pausas.

| [MEDIDO] | Control 64/16 | 16 divisiones |
|---|---:|---:|
| Pasos cortos en giros | 234 de 563 (41,56 %) | 227 de 563 (40,32 %) |
| Pasos cortos en el hexágono completo | 9,80 % | 9,64 % |
| Pasos positivos menores de 1 px | 18 | 18 |
| Distancia al frenado humano (KS) | 0,15722 | 0,15591 |
| Error medio de forma | 0,65865 % | 0,65845 % |
| Exactitud balanceada del juez fijo, todas las figuras | 54,72 % | 54,72 % |

[MEDIDO] Los giros humanos tienen 13,06 % de pasos cortos. El cambio en los giros de la mano fue de −1,24 puntos porcentuales, con un intervalo del 95 % entre −2,15 y −0,41 puntos al reagrupar por dibujo. Se reprodujeron las 814 puntuaciones del control en el juez fijo. Las ocho condiciones de validación local se cumplieron. [Medición](medicion.json) · [Puntuaciones del juez](por_trazo.csv).

## Qué vi en las hojas

En la ampliación, los dos puntos negros casi se tocan en el control. Con 16 divisiones, se separan a lo largo del mismo borde: 1,07 → 5,25 px [CÁLCULO]. En la figura completa el contorno se ve casi igual y la marca gruesa de la punta inferior se acorta. [Ampliación](malla.png) · [Comparación](comparacion.png).

[MEDIDO] En la hoja a ciegas distinguí 14 de 24 figuras. Marqué como humanas las figuras 4, 5, 7, 9, 13, 15, 17, 18, 19, 21, 23 y 24. Confundí con trazos humanos dos figuras de la mano con líneas cruzadas y tres con aberturas visibles. Cuatro de los doce dibujos de la mano en la hoja recibieron el ajuste. [Hoja a ciegas](hoja_a_ciegas.png) · [Hoja rotulada](hoja_rotulada.png) · [Clave](clave.json).

## Propuesta

Proponer al director el examen formal del nivel 2 con la variante de 16 divisiones. La mejora es local y quedan 227 pasos cortos en los giros de esta muestra. **Examen formal NO EJECUTADO. Revisión externa NO EJECUTADA.**

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_malla_giros_hexagono/medir.py

[MEDIDO] La comprobación del cálculo por enumeración y la reproducción de los 234 registros anteriores quedaron APROBADAS. Al regenerar, coincidieron por SHA-256 las nueve salidas de esta prueba, las cuatro del diagnóstico anterior y las seis de la ampliación de zona. [Salida del programa](salida.txt).
