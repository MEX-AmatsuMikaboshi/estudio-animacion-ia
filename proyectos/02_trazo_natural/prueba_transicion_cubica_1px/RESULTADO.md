# T11 · Suavizar el cambio de coste alrededor de 1 px

[MEDIDO] El cambio suave redujo la acumulación justo por encima de 1 px. Los semianchos de 0,10 y 0,25 px cumplieron las cuatro condiciones fijadas para esta prueba. En el conjunto, la distribución completa apenas se acercó a las personas y en los hexágonos siguieron sobrando pasos cortos. [Criterio previo](criterio.md) · [Lámina de las franjas](franjas.png).

## Qué cambió

| Variante | Pasos de 1 a <1,1 px | Mayor distancia en otra franja | Suma de distancias en las 20 franjas | Distancia al frenado humano | Juez fijo |
|---|---:|---:|---:|---:|---:|
| Personas | 32 (0,11 %) | — | — | — | — |
| Control 64/16 | 430 (1,73 %) | 1,099 pp | 6,111 pp | 0,1085 | 54,72 % |
| ±0,10 px | 60 (0,24 %) | 1,594 pp | 6,083 pp | 0,0992 | 54,85 % |
| ±0,25 px | 23 (0,09 %) | 1,083 pp | 6,104 pp | 0,1057 | 54,85 % |
| ±0,50 px | 13 (0,05 %) | 1,474 pp | 6,304 pp | 0,1085 | 54,98 % |

[MEDIDO] La distancia en cada franja es la diferencia absoluta entre los porcentajes de la variante y los de las personas, en puntos porcentuales. El mayor exceso del control fue de 1,622 puntos en la franja de 1 a menos de 1,1 px. Con ±0,10 px, la franja siguiente subió de 273 a 396 pasos. Con ±0,25 px, el mayor exceso se repartió alrededor de 1,3 a 1,4 px y quedó en 1,083 puntos. El frenado se acercó más al humano con ±0,10 px. [Franjas por grupo](detalle.json).

[MEDIDO] En los hexágonos, los pasos de 1 a menos de 5 px aumentaron de 9,80 % con el control a 9,99 %, 10,06 % y 10,25 %, frente a 4,24 % en los dibujos humanos. El error medio de forma quedó entre 0,741 % y 0,742 %. La distancia en variación de velocidad subió de 0,060 a 0,062. [Mediciones](medicion.json) · [Salida](salida.txt).

## Qué se ve

En la lámina de ±0,10 px, el círculo conserva la inclinación y la estrella conserva sus puntas. Al comparar contra la mezcla del 25 %, la estrella pasa de once segmentos entre 1 y 5 px a uno. En la hoja mezclada acerté 16 de 24. El cuadrado 4 tenía una abertura visible en la esquina y lo dibujó una persona. La estrella 14 me pareció humana por el cruce de sus líneas y la dibujó la mano. [Comparación](comparacion.png) · [Hoja mezclada](hoja_a_ciegas.png) · [Hoja rotulada](hoja_rotulada.png) · [Lectura guardada antes de ver la clave](lectura_ciega.txt).

## Alcance de la prueba

[MEDIDO] En CPU y sobre 600 dibujos de validación, el control reprodujo las 814 puntuaciones anteriores. Los 386 trazos de la mano conservaron sus 25 358 puntos, tiempos, extremos y 129 pausas. El desplazamiento desde la mezcla quedó dentro de 5 px. La segunda corrida reprodujo nueve archivos byte por byte. [Programa](medir.py) · [Puntuaciones por trazo](por_trazo.csv).

**Control de integridad APROBADO en validación. Criterio de esta comparación APROBADO para ±0,10 y ±0,25 px y FALLIDO para ±0,50 px. Examen formal y revisión externa NO EJECUTADOS.** El último examen formal del nivel 2 sigue en 69,47 %, con meta de 60 % o menos. [Último examen](../prueba_pausa_final/RESULTADO.md).

## Siguiente paso

[DECISIÓN DE DISEÑO] Localizar primero el exceso de pasos de 1 a menos de 5 px de los hexágonos. En los mismos dibujos de validación y en CPU, separar los pasos cercanos a un giro de los que caen en lados rectos. Detectar los giros sobre los recorridos de referencia antes de modificar las posiciones y trasladar las etiquetas a los mismos índices de las variantes. Medir por zona las franjas de décimas y el porcentaje de 1 a menos de 5 px en personas, el control 64/16 y las transiciones de ±0,10 y ±0,25 px.

## Cómo repetir la medición

Desde la raíz del estudio.

    python -I -B -X utf8 proyectos/02_trazo_natural/prueba_transicion_cubica_1px/medir.py
