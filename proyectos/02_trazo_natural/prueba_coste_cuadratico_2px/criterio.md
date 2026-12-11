# T11 · Coste cuadrático hasta 2 px

[DECISIÓN DE DISEÑO] Añadir al coste 64/16 una penalización por cada paso de longitud d igual a `peso × max(0, 1 − d/2)²`. Probar los pesos 0, 0,25, 1, 4 y 16. El peso 0 reproduce el control anterior. Usar los mismos 600 dibujos de validación, candidatos, tiempos y juez fijo en CPU. Las referencias de anime quedan fuera.

- Reproducir todas las puntuaciones del control trazo por trazo. Comprobar que se mantienen los tiempos, los extremos y las pausas, con el tope previo de 5 px desde la mezcla.
- Medir los porcentajes en las franjas [0,9; 1), [1; 1,1), [1,9; 2) y [2; 2,1) px frente al control y las personas. Revisar también el intervalo de 1 a menos de 5 px en hexágonos y el error de forma. Se aplica la misma tolerancia de los experimentos anteriores.
- Buscar una variante que acerque a las personas el porcentaje de la franja [1; 1,1), sin aumentar la distancia a las personas en ninguna de las dos franjas contiguas a 2 px, y que reduzca la distancia al frenado humano. Registrar cada condición por peso. El juez fijo y la lectura a ciegas son diagnósticos de validación.
- La hoja a ciegas muestra el peso positivo con menor distancia conjunta en los dos grupos de pasos cortos. La hoja de franjas muestra todos los pesos. La aprobación de este control se limita a la validación.

Examen formal y revisión externa **NO EJECUTADOS**. Criterio fijado antes de medir.
