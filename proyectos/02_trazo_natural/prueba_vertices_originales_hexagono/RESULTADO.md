# T11 · Puntos originales en los giros del hexágono

[CÁLCULO] Añadir **2 724 candidatos** a la malla de 32 divisiones con dos vecinos por lado bajó de **219 a 218** el mínimo de pasos de 1 a menos de 5 px en los giros. De los 129 pasos que siempre quedaban cortos en la variante anterior, **123** siguen por debajo de 5 px en cualquier recorrido. Seis ya pueden llegar a 5 px individualmente. En el recorrido evaluado, uno de esos seis llegó a 5,60 px. [Criterio](criterio.md) · [Medición](medicion.json) · [Detalle por paso](por_paso.csv).

[DECISIÓN DE DISEÑO] Añadí los puntos del trazo original que caían dentro de 5 px de recorrido antes o después de cada punto móvil de la mezcla. Conservé las posiciones candidatas de la malla anterior, los extremos, los tiempos, las pausas y las dos distancias mínimas. Las nuevas opciones alcanzaron 1 316 puntos de muestreo en 71 de los 95 trazos. El mínimo bajó en un solo trazo y los otros conservaron el recorrido anterior. [Ronda de dos vecinos](../prueba_malla_giros_hexagono_dos_vecinos/RESULTADO.md).

## Validación en CPU

| [MEDIDO] | Control 64/16 | Dos vecinos | Con puntos originales |
|---|---:|---:|---:|
| Pasos cortos en los giros | 234 de 563 | 219 de 563 | 218 de 563 |
| Proporción de pasos cortos en los giros | 41,56 % | 38,90 % | 38,72 % |
| Proporción de pasos cortos en el hexágono completo | 9,80 % | 9,47 % | 9,45 % |
| Pasos positivos menores de 1 px | 18 | 18 | 18 |
| Pasos de 1 a menos de 1,1 px | 123 | 139 | 143 |
| Distancia al frenado humano (KS) | 0,15722 | 0,15591 | 0,15591 |
| Error medio de forma | 0,658645 % | 0,658459 % | 0,658468 % |
| Exactitud balanceada del juez fijo | 54,72 % | 54,72 % | 54,72 % |

[MEDIDO] Se reprodujeron los 234 registros por paso y las 814 puntuaciones previas del juez. La variante cumplió ocho condiciones frente al control 64/16 y siete frente a la de dos vecinos. El intervalo del 95 % de la reducción frente a dos vecinos va de 0 a 0,58 puntos porcentuales al reagrupar los dibujos. La condición que exige una reducción por encima de cero quedó **FALLIDA**. En los giros humanos, 29 de 222 pasos fueron cortos (13,06 %). [Medidas completas](medicion.json) · [Puntuaciones por trazo](por_trazo.csv).

## Qué vi en las láminas

En la ampliación, los dos puntos que casi se tocan pasan de 1,22 a 5,60 px de separación sobre el mismo tramo. Se aprecia un pequeño cambio cerca de la punta inferior. En la figura completa, el contorno y la abertura se ven casi iguales. [Ampliación](vertices.png) · [Figuras completas](comparacion.png).

[MEDIDO] Acerté 16 de 24 en la hoja a ciegas. Tomé el trazo enredado de la primera figura por humano y atribuí a la mano dos hexágonos humanos con lados bastante rectos. La selección usa una semilla distinta de la ronda anterior. [Hoja a ciegas](hoja_a_ciegas.png) · [Hoja rotulada](hoja_rotulada.png) · [Lectura registrada](lectura_ciega.txt).

## Propuesta

La variante de dos vecinos por lado sigue como propuesta para el examen formal. El examen formal y la revisión externa quedaron **NO EJECUTADOS**. La siguiente prueba puede explorar si sobra algún punto de muestreo dentro del giro, porque añadir posiciones logró reducir el mínimo en un solo trazo.

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_vertices_originales_hexagono/medir.py

[MEDIDO] La prueba de la ventana cotejó un punto que vuelve a la misma posición después de recorrer más de 5 px. También se verificaron los extremos fijos, los candidatos previos y el mínimo por enumeración en un ejemplo pequeño. [Salida del programa](salida.txt) · [Huellas de regeneración](regeneracion.txt).
