# T11 · Separación entre puntos del trazo

La mezcla del 25 % producía muchos más pasos cortos que los dibujos humanos. Un piso de 5 píxeles los redujo, pero desplazó demasiado algunos puntos y facilitó el trabajo del juez. Limitar cuánto puede moverse cada punto recuperó parte del parecido en el frenado. Todavía quedan diferencias en la frecuencia de los pasos más pequeños.

## Qué se probó

[DECISIÓN DE DISEÑO] Volví a generar la mezcla del 25 % en CPU. Para cada punto probé 17 posiciones entre la de la mezcla y la del piso anterior, todas sobre el recorrido original y en su orden. Elegí en conjunto las posiciones más próximas a la mezcla que respetaban una separación de 5 px. Cuando el piso anterior ya tenía un paso más corto, usé su propia distancia como mínimo. Para distinguir el efecto de la posición del efecto del ritmo, conservé los tiempos de la mezcla en una copia y usé los tiempos del recorrido en la otra. [Prueba de la mezcla](../prueba_cuadricula/RESULTADO.md) · [Programa](medir.py).

[MEDIDO] Comparé 386 trazos de la mano y 428 de personas en 600 dibujos de validación. En la mano se conservaron los 25 358 puntos, los extremos y las 129 pausas finales. De los 197 pasos que admitían una separación menor de 5 px, 195 llegaban al extremo del trazo. El piso sin tope respetó el mínimo de cada paso. Se reprodujeron las puntuaciones de referencia y el juez asignó exactamente las mismas puntuaciones a las personas en todas las variantes. [Medidas](medicion.json) · [Puntuaciones por trazo](por_trazo.csv) · [Salida](salida.txt).

En la comparación, el círculo pasa de 10 a 0 pasos cortos y la estrella, de 42 a 0, con el mismo número de puntos. Al buscar el peor caso encontré otra estrella, `m4377`. El punto 54 pasó de la punta derecha a un cruce del recorrido, a 349,40 px, frente a 639 px de extensión de la estrella. Con el tope de 5 px ese mismo punto se quedó en su sitio. [Comparación del círculo y la estrella](comparacion.png) · [Ampliación del mayor desplazamiento](mayor_desplazamiento.png).

## Qué pasó al limitar el desplazamiento

[DECISIÓN DE DISEÑO] Probé topes de 2,5, 5 y 10 px. Dentro de cada tope reduje la cantidad de pasos que quedaban bajo su mínimo y, después, el desplazamiento de los puntos. La primera comparación con tope de 5 px acumuló más pasos de menos de 1 px. A ese tope le probé dos pesos adicionales, 2 y 8, para evitar esos pasos diminutos. Ambos dieron las mismas medidas globales. Para elegir la segunda hoja a ciegas sumé cuánto se alejaban de las personas los porcentajes en los dos grupos de pasos y usé el menor total entre las variantes con tiempos fijos. [Programa](probar_limites.py) · [Medidas](limites.json) · [Puntuaciones por trazo](limites_por_trazo.csv) · [Salida](salida_limites.txt).

| Variante | Pasos positivos de menos de 1 px | Pasos de 1 a menos de 5 px | Distancia al frenado humano | Juez fijo | AUC del juez | Error de forma |
|---|---:|---:|---:|---:|---:|---:|
| Personas | 0,03 % | 2,22 % | — | — | — | — |
| Mezcla del 25 % | 4,65 % | 14,38 % | 0,123 | 54,34 % | 0,549 | 0,744 % |
| Piso sin tope, tiempos fijos | 0,00 % | 0,75 % | 0,122 | 58,61 % | 0,637 | 0,744 % |
| Piso sin tope, tiempos del recorrido | 0,00 % | 0,75 % | 0,112 | 61,46 % | 0,682 | 0,744 % |
| Tope de 2,5 px, tiempos fijos | 5,14 % | 7,28 % | 0,100 | 54,08 % | 0,549 | 0,743 % |
| Tope de 5 px, tiempos fijos | 5,92 % | 2,67 % | 0,098 | 54,59 % | 0,557 | 0,743 % |
| Tope de 10 px, tiempos fijos | 4,25 % | 1,45 % | 0,085 | 55,24 % | 0,578 | 0,743 % |
| Tope de 5 px, con peso adicional | 0,95 % | 8,77 % | 0,111 | 55,11 % | 0,560 | 0,742 % |

[MEDIDO] Con el tope de 10 px y tiempos fijos, el máximo desplazamiento fue 9,996 px y el juez subió 0,91 puntos frente a la mezcla. El intervalo del 95 % del cambio fue de 0,00 a 1,83 puntos, agrupando los trazos por dibujo. El frenado se acercó al humano de 0,123 a 0,085. La variación de velocidad se alejó de 0,042 a 0,085. La distancia va de 0 a 1 y un valor menor indica distribuciones más parecidas. [Medidas e intervalos](limites.json) · [Cálculo de frenado](../../../herramientas/trazo_medidas.py#L159).

[MEDIDO] En la hoja del piso sin tope acerté 18 de 24. El hueco del hexágono 13 me hizo atribuirlo a una persona y era de la mano. En otra muestra, la del tope de 10 px, acerté 16 de 24. La figura 3 tenía un repaso visible y el hexágono 6, un hueco ancho. Ambos eran de la mano. Las dos hojas contienen dibujos distintos. [Piso sin tope a ciegas](hoja_a_ciegas.png) · [Con rótulos](hoja_rotulada.png) · [Lectura](lectura_ciega.txt) · [Tope de 10 px a ciegas](tope_hoja_a_ciegas.png) · [Con rótulos](tope_hoja_rotulada.png) · [Lectura](lectura_ciega_tope.txt).

**Integridad de los controles APROBADA. Examen formal y revisión externa NO EJECUTADOS.** El juez se usó tal como estaba y ya había usado esta validación para escoger su mejor época. Las cifras sirven para comparar estas variantes. El examen de nivel 2 sigue en 69,47 % frente a una meta de 60 %. [Último examen](../prueba_pausa_final/RESULTADO.md).

[MEDIDO] Al repetir ambos comandos, las 14 salidas generadas tuvieron la misma huella SHA-256.

[DECISIÓN DE DISEÑO] En la próxima ronda, mantendría el tope de 5 px y los tiempos de la mezcla. Probaría un coste que crezca de forma gradual cuando se reduce la distancia entre dos puntos. Así se puede comprobar si bajan a la vez los pasos de menos de 1 px y los de 1 a menos de 5 px, con el mismo juez, el mismo número de puntos y las mismas pausas.

## Cómo repetirlo

Desde la raíz del estudio, en CPU.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_separacion_minima/medir.py
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_separacion_minima/probar_limites.py
```
