# Revisión de T09 · etapa borrador

- Revisor: gpt-6.2-astra (high)
- Fecha: 2026-11-28 13:52
- Imágenes: proyectos\02_trazo_natural\puente_anime\examen\hoja_a_ciegas.png, proyectos\02_trazo_natural\puente_anime\examen\hoja_rotulada.png, proyectos\02_trazo_natural\puente_anime\cara_tira.png, proyectos\02_trazo_natural\puente_anime\antes_y_despues.png, proyectos\02_trazo_natural\puente_anime\cara_final.png, proyectos\02_trazo_natural\puente_anime\temblor_u01_hoja.png
- Tardó: 1.8 min

---

## 1. Veredicto — `CORREGIR`

**B es la versión que más parece dibujada a mano.** Conserva el parecido con U01 y, en la coronilla, da la impresión de que alguien acelera al barrer una curva y afloja antes de retomarla. Lo que todavía la delata es el recorrido por la cara. A los 16,7 s ya hay marcas en la boca, cerca de la oreja y en ambos lados de la cabeza. Más adelante aparecen los dos ojos y el rayado de las mejillas mientras la mandíbula sigue abierta. Para un calco, empezar por cualquiera de esas zonas es creíble. Lo menos convincente es saltar entre tantas cuando todavía quedan trazos vecinos que la mano podría resolver en el mismo gesto de trabajo.

## 2. Prueba a ciegas

| Fila | Qué veo | Qué revela la clave |
|---|---|---|
| **A** | Es la que primero identificaría como mecánica. El contorno exterior del pelo y buena parte del flequillo quedan casi enteros en rojo. El ritmo parece cambiar poco durante los barridos largos. | **Parejo** |
| **B** | Es mi elección. En el arco superior y el lateral izquierdo del pelo hay cambios de velocidad a lo largo de una misma curva aparente. Los ojos y las mejillas concentran más azul. | **Mano** |
| **C** | Los rasgos pequeños van más lentos y el pelo largo más rápido. Eso resulta plausible. Lo que me hace preferir B es que en C casi puedo adivinar el color por el tamaño de la línea. | **SVG hoy** |

Según la clave, **las tres son ejecuciones del programa**. B es la simulación que encuentro más convincente. La hoja rotulada venía en el mismo mensaje, así que mi elección tiene valor como lectura visual, pero el ensayo carece de un cegamiento independiente.

## 3. Calificaciones de B

| Criterio | Nota | Fundamento |
|---|---:|---|
| Naturalidad del trazo | **6/10** | El pelo tiene barridos convincentes. En la comparación ampliada con U01, algunas curvas cambian de dirección en quiebres más largos y angulosos que los del calco. |
| Variedad | **6/10** | Hay diferencia visible entre recorrer el pelo y trabajar el ojo. Una sola ejecución permite juzgar esa variedad interna. La repetición entre intentos queda sin medir. |
| Control de la forma | **9/10** | En `cara_final`, la inclinación de la cabeza, la mirada, la mandíbula y el volumen del corte de pelo se conservan incluso al comparar las caras lado a lado. |
| Entradas y salidas | **5/10, provisional** | En el trazo 328 ampliado se aprecia un pequeño gancho de arranque en «mano, escala cara». La tira deja demasiado tiempo entre cuadros para juzgar cómo entra y levanta la punta en el resto. |
| Ritmo y velocidad | **6/10** | B convence más dentro del arco del pelo. Las pausas entre trazos y la duración de cada gesto apenas se pueden juzgar con siete o doce cuadros. |

## 4. Qué corregiría, de mayor a menor importancia

1. **Dar continuidad al trabajo por zonas.** En `cara_tira`, entre 16,7 y 66,7 s, se reparten marcas entre boca, flequillo, ojos, mejillas y contorno inferior. Probaría una variante que conserve el arranque por el pelo y, al llegar al primer ojo, encadene párpado, iris y pestañas antes de saltar a la mejilla o la oreja. Dejaría que la mano vuelva después a reforzar uno de esos rasgos. El criterio para revisar la variante es sencillo: al tapar el cuadro siguiente, debería poder señalar una zona razonable donde esperaría el próximo trazo. Un cambio de zona ocasional también resulta creíble.

2. **Aislar qué mejora realmente el ritmo.** En `antes_y_despues`, la cara de arriba termina en **32,8 s** y la de abajo en **200 s**. Comparar a igual porcentaje es justo para preguntar *cuándo aparece la mandíbula dentro del dibujo*. Para decidir *qué mano se mueve mejor*, se mezclan duración, orden, pausas y velocidad interna. Haría dos comparaciones cortas con el mismo pelo y el mismo ojo. En la primera, fijaría orden, pausas y duración total, y cambiaría solo la velocidad dentro de cada trazo. En la segunda, fijaría esa velocidad y cambiaría solo el orden y las pausas. Vería ambas a tiempo real, con la punta visible incluso cuando está levantada. Eso permite distinguir una pausa de observación de un traslado hasta la oreja.

3. **Quitar las pistas ajenas al movimiento en el examen.** B ya parece más gruesa y oscura en la primera columna, sobre todo en la coronilla y cerca de la oreja. Esa diferencia permite escoger fila aunque se ignore el ritmo. Usaría exactamente la misma geometría, grosor, resolución y acabado para las tres. Mostraría primero el movimiento en negro y después el diagnóstico en color, con la misma escala en píxeles por segundo. La leyenda actual solo indica «azul lento, rojo rápido». Añadiría una toma real de alguien calcando esa misma cara. Así se podría comprobar si B se confunde con una mano humana. **[DATO NO VERIFICADO]** El acceso local a `RESULTADO.md` y `examen.json` fue denegado. La clave sí se lee en la hoja rotulada, pero no pude comprobar la normalización del color ni los cálculos de esos archivos.

4. **Afinar dos gestos concretos antes de añadir más temblor.** En la referencia U01, el **trazo 15** tiene pequeñas irregularidades locales y conserva un arco continuo. En «mano, escala cara» y «mano, escala 240» se ve un codo más marcado a mitad del descenso. En el **328**, «mano, escala cara» arranca con una vuelta corta antes de entrar en la curva. Usaría «mano, escala 120» como punto de partida para esos dos trazos y comprobaría, superpuestos a U01, el ángulo del codo y la dirección de los primeros píxeles. En el **136**, casi vertical y tranquilo en el propio calco, dejaría esa tranquilidad.

## 5. Lo que ya se ve humano y conviene conservar

- **La diferencia entre un barrido y un detalle.** En B, recorrer la coronilla y detenerse en el párpado se leen como dos trabajos distintos. Es el rasgo más logrado de la prueba.
- **La silueta y la expresión.** La mano conserva la caída del flequillo, la abertura de los ojos y el giro de la barbilla. Se puede corregir el recorrido temporal manteniendo esos tres aciertos.
- **Los pequeños huecos y encuentros irregulares del original.** Las interrupciones bajo el ojo, el rayado desigual de la mejilla y el encuentro del pelo con la oreja dan carácter al acabado. Ya están en el calco y B los respeta. No hace falta exagerarlos para que el dibujo gane naturalidad.
