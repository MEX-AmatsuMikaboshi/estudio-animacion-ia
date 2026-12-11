# T11 · Guardar los mismos trazos a intervalos de tiempo iguales

**6 de diciembre de 2026.** El juez fijo identificó menos trazos de la mano cuando guardamos sus posiciones a intervalos de tiempo iguales. La mayor parte de la caída apareció al cambiar las posiciones de los puntos. El contorno se mantuvo cerca de su guía, pero algunas medidas del movimiento empeoraron. Este fue un diagnóstico en CPU sobre validación. El examen del nivel quedó **NO EJECUTADO**.

## Qué se comparó

[DECISIÓN DE DISEÑO] Se tomaron dos grabaciones de cada trazo de la mano. La primera es el piso de 5 píxeles con pausa. La segunda se reconstruyó por interpolación lineal a partir del recorrido original, espaciando los puntos a intervalos iguales hasta que la punta dejó de moverse. Se conservaron los extremos con sus tiempos, el número de puntos y el tramo final quieto. El diagnóstico posterior intercambia una sola columna de información a la vez, posiciones `x, y` o tiempos. Los dos casos intermedios sirven para aislar qué cambia la respuesta del juez. [Datos originales de T07](../nivel_2_figuras/examen_intento4/dibujos.npz) · [Ronda anterior](../prueba_pausa_final/RESULTADO.md).

[MEDIDO] Hubo **814 trazos de 600 dibujos**, 428 de personas y 386 de la mano. Las dos grabaciones de la mano conservaron sus **25 358 puntos totales** y **129 pausas finales**. El juez de la época 13 reprodujo su cifra previa de validación y emitió las mismas puntuaciones para los 428 trazos de personas en las cuatro comparaciones. Ese juez había visto este conjunto al escoger la época que mejor le fue en validación. [Medición](medicion.json) · [Puntajes por trazo](por_trazo.csv).

## Qué distinguió el juez

[MEDIDO] El acierto balanceado es el promedio de los aciertos en trazos de personas y en trazos de la mano. El 58,41 % de acierto en personas fue el mismo en todas las filas.

| Trazos de la mano | Acierto balanceado | Trazos de la mano identificados | Cambio frente al piso con pausa |
|---|---:|---:|---:|
| Piso de 5 px con pausa | 68,20 % | 77,98 % | — |
| Solo posiciones del muestreo por tiempo | 43,58 % | 28,76 % | −24,61 puntos |
| Solo tiempos parejos | 62,75 % | 67,10 % | −5,44 puntos |
| Posiciones y tiempos del muestreo por tiempo | 40,86 % | 23,32 % | −27,33 puntos |

[MEDIDO] El cambio de **−27,33 puntos** tiene un intervalo del 95 % de **−30,29 a −24,13 puntos**, remuestreando juntos los trazos de cada dibujo de la mano. El intervalo describe esta muestra con el juez fijo. Con el cambio completo, la puntuación de «persona» tendió a ser mayor en trazos de la mano que en los de personas. El AUC bajó de 0,768 a 0,291. [Diagnóstico](diagnostico.json).

## Forma y movimiento

[MEDIDO] El error medio con respecto a la guía pasó de 0,764 % a 0,757 %. Los pasos de 1 a menos de 5 píxeles subieron de 0,79 % a 22,37 %. En las personas de esta misma validación fueron el 2,22 %. Cambiar los tiempos por sí solos dejó ese conteo intacto.

[MEDIDO] Con el cambio completo, la medida de frenado en curvas se alejó de las personas en esta muestra. La distancia KS pasó de 0,101 a 0,237. Al espaciar únicamente los tiempos llegó a 0,541. La distancia para el temblor bajó de 0,157 a 0,126. Estas distancias de `trazo_naturalidad.py` van de 0 a 1. Los valores bajos indican más parecido en ese rasgo. Se comparó con las personas de validación. [Medidas por rasgo](diagnostico.json).

En el círculo de la lámina, la silueta se conserva y cambia la separación de los puntos. En la estrella, varios puntos se juntan cerca de las puntas y hay tramos casi vacíos entre ellas. En la hoja mezclada acerté **16 de 24**. Reconocí el pequeño repaso de la estrella 18 como humano y clasifiqué también como humana la 24, cuyo remate largo salió de la mano. [Lámina de los mismos trazos](comparacion.png) · [Hoja a ciegas](hoja_a_ciegas.png) · [Hoja rotulada](hoja_rotulada.png) · [Lectura](lectura_ciega.txt).

**Control emparejado y diagnóstico APROBADOS** en sus comprobaciones de integridad y reproducción. **Examen formal y revisión externa NO EJECUTADOS.** [DECISIÓN DE DISEÑO] El siguiente control puede redondear solo las posiciones interpoladas de vuelta a la cuadrícula de píxeles de origen, con los mismos tiempos, extremos y pausa. Así se puede medir cuánto de la caída del juez se explica porque las posiciones interpoladas quedan entre píxeles.

## Cómo repetir los dos pasos

Desde la raíz del estudio. Cada paso corre en CPU y escribe sus resultados en esta carpeta.

```powershell
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_muestreo_temporal/medir.py
python -I -B -X utf8 proyectos/02_trazo_natural/prueba_muestreo_temporal/diagnosticar.py
```
