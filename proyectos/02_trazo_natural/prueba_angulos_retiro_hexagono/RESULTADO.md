# T11 · Qué cambia al retirar un punto del giro

[MEDIDO] En los seis giros donde el límite de 0,5 px conservó el punto, retirarlo dejó intacto el cambio de dirección entre la entrada y la salida. Sí cambió cómo se reparte el doblez entre los puntos vecinos. En cuatro casos bajó el mayor doblez local y en dos aumentó. [Medición](medicion.json) · [Datos por giro](angulos.csv).

| Dibujo y trazo | Recorte en píxeles | Magnitud del giro neto en ambas versiones | Mayor doblez, con → sin el punto | Giro acumulado, con → sin el punto |
|---|---:|---:|---:|---:|
| m3395 · 2 | 1,452 | 115,6° | 88,9° → 92,8° | 115,6° → 115,6° |
| m3393 · 1 | 1,007 | 103,9° | 77,7° → 70,0° | 103,9° → 103,9° |
| m3379 · 1 | 0,973 | 63,2° | 51,2° → 40,4° | 63,2° → 63,2° |
| m3381 · 1 | 0,878 | 79,7° | 60,5° → 48,2° | 85,0° → 79,7° |
| m3417 · 1 | 0,567 | 51,9° | 35,9° → 29,7° | 51,9° → 51,9° |
| m3451 · 1 | 0,503 | 39,0° | 33,3° → 34,2° | 40,4° → 39,0° |

[CÁLCULO] El giro neto mide la diferencia entre las direcciones de entrada y de salida. El giro acumulado suma cada doblez sin importar hacia qué lado va. Para medirlos, tomé los dos pasos que tocaban el punto y un movimiento exterior por cada lado. Las pausas se saltan al calcular direcciones. En m3381 y m3451 desapareció un pequeño cambio de sentido, por eso bajó el giro acumulado. [Script](medir.py).

## Lo que se ve en las láminas

A tamaño completo, me costó distinguir el recorte en los seis pares. Las aberturas de m3393, m3381 y m3451 se ven en las dos versiones. En la ampliación, m3395 conserva una punta que se desplaza a un punto vecino. En m3393, la punta alta se rebaja y el tramo siguiente queda más recto. M3381 muestra la mayor caída del doblez local, de 60,5° a 48,2°. El tamaño y la forma general varían mucho de un dibujo a otro. [Dibujos completos a escala 1:1](dibujos_completos.png) · [Giros ampliados 30,7 veces](giros_ampliados.png).

## Validación y propuesta

[MEDIDO] Se reprodujeron 814 puntuaciones del juez fijo para cada variante, con 54,72 % de exactitud balanceada para todas las figuras y 51,74 % para hexágonos. Con el límite quedaron 192 de 536 pasos cortos en giros (35,82 %). Sin el límite quedaron 186 de 530 (35,09 %). Los seis pares explican la diferencia. La muestra está formada por los casos que descartó el límite de 0,5 px. [Medición](medicion.json) · [Comparación anterior](../prueba_limite_retiro_hexagono/RESULTADO.md).

[DECISIÓN DE DISEÑO] Mantengo la retirada sin límite como propuesta para el examen formal. En esta comparación el límite conservó seis dobleces locales con efectos distintos y dejó más pasos cortos. La siguiente medición puede comparar los 33 giros modificados con los giros humanos de validación en ventanas de 10 px a cada lado de la esquina. Examen formal y revisión externa **NO EJECUTADOS**.

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_angulos_retiro_hexagono/medir.py

[MEDIDO] Prueba geométrica y reproducción del juez fijo **APROBADAS**. Cinco salidas coincidieron por SHA-256 entre dos corridas. [Salida](salida.txt) · [Huellas de las salidas](regeneracion.txt).
