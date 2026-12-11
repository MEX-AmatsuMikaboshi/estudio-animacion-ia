# Revisión de T09 · etapa correccion_1

- Revisor: gpt-6.2-astra (high)
- Fecha: 2026-11-28 14:02
- Imágenes: proyectos\02_trazo_natural\puente_anime\v2\examen\hoja_a_ciegas.png, proyectos\02_trazo_natural\puente_anime\v2\examen\hoja_rotulada.png, proyectos\02_trazo_natural\puente_anime\v2\cara_tira.png, proyectos\02_trazo_natural\puente_anime\v2\antes_y_despues.png, proyectos\02_trazo_natural\puente_anime\v2\cara_final.png, proyectos\02_trazo_natural\puente_anime\v2\partes.png, proyectos\02_trazo_natural\puente_anime\cara_tira.png, proyectos\02_trazo_natural\puente_anime\examen\hoja_a_ciegas.png
- Tardó: 1.3 min

---

## 1. Veredicto — `CORREGIR`

**D es la que más parece dibujada por una persona.** El nuevo orden resuelve el defecto principal del borrador. A los 32,9 s ya se entiende hacia dónde mira la chica, aunque todavía falte todo el pelo. Lo que más delata al programa ahora está bajo los ojos. El sombreado aparece en el momento adecuado, pero muchas rayitas se ejecutan como toques de idéntica duración. La mano tampoco alcanza el umbral acordado en las dos escalas.

## 2. Prueba a ciegas

Mi elección en la primera hoja fue **D**, con **B** como rival más difícil. La pista decisiva está en la columna de velocidad. En D, el borde exterior del pelo a la derecha y el arco de la coronilla tienen cambios de color dentro de un recorrido largo. En B, ese borde derecho también tiene un tramo rápido, pero buena parte de la coronilla conserva un azul bastante uniforme. A y C me parecieron más mecánicas por la separación tan marcada entre pelo rápido y detalles faciales lentos. En los cuadros negros al 100 %, el grosor ya no me habría servido para elegir D.

La clave confirma **A = parejo, B = parejo_mano, C = SVG de hoy y D = mano**. Identifiqué la candidata de aspecto más humano. No habría distinguido con confianza qué regla produjo A y cuál produjo C. **Las cuatro filas son del programa**. Las dos hojas anteriores también muestran versiones del programa. La comparación permite juzgar cuál convence más, pero falta una ejecución humana de esta cara con tiempos registrados. [Hoja rotulada](<C:/Users/USUARIO/Documents/Estudio_Animacion_IA/proyectos/02_trazo_natural/puente_anime/v2/examen/hoja_rotulada.png>)

## 3. Calificaciones de D

| Aspecto | Nota | Motivo |
|---|---:|---|
| Naturalidad del trazo | **7/10** | El recorrido largo del pelo resulta creíble. Las marcas cortas de la mejilla y la mandíbula todavía se leen por momentos como fragmentos de calco. |
| Variedad | **6/10** | Los mechones tienen ritmos distintos. En el sombreado se repite demasiado un mismo toque. Esta hoja permite juzgar la variedad dentro de una cara. |
| Control | **9/10** | Se conservan la dirección de la mirada, la inclinación de la boca y la silueta de la barbilla. Son tres zonas donde una desviación pequeña habría cambiado la expresión. |
| Entradas y salidas | **7/10** | Varias puntas del fleco afinan bien. Bajo el ojo y junto a la mandíbula cuesta distinguir el remate de una raya de una pequeña mancha. |
| Ritmo y velocidad | **7/10** | La cara se construye por zonas y los trazos largos cambian de velocidad. El ritmo pierde credibilidad en las ráfagas de sombreado. |

## 4. Qué corregir, de más a menos importante

1. **Dar salida de pluma al rayado de las mejillas.** A los 164,4 s la mejilla aún está limpia. A los 180,8 s ya se ve un grupo bajo el ojo del lado derecho de la imagen. La agrupación funciona. El gesto de latigazo solo convence a medias. De los **44 trazos** clasificados a la vez como `pecas` y miembros de un grupo, **26 duran exactamente 90 ms** y usan la rutina de toque. La mediana de 90 ms esconde esa repetición. Aplicaría la duración según el recorrido también a las rayas cortas que hoy pasan por esa rutina. Reservaría el toque para una peca puntual. Para comprobarlo, miraría una sola mejilla ampliada y a velocidad real. Debe poder seguirse el barrido y levantamiento de cada raya. La tira, con unos 16 s entre cuadros, solo deja juzgar el orden de los grupos. [Registro por trazo](<C:/Users/USUARIO/Documents/Estudio_Animacion_IA/proyectos/02_trazo_natural/puente_anime/v2/cara.json>)

2. **Revisar cuándo aparecen los fragmentos del lado derecho de la cara.** A los 16,4 s ya hay una marca oscura y varios trozos separados en el tramo que sube desde la barbilla hacia la futura oreja. En la cara terminada adquieren sentido. En ese primer cuadro parecen tinta flotante. Dibujaría cada fragmento junto al tramo de mandíbula o al borde de la oreja que permite leerlo. Revisaría también el pequeño punto bajo el cuello y las rayitas aisladas junto a las puntas inferiores del pelo. Quitaría solo lo que, al cotejarlo con U01, carezca de función. Los huecos que sugieren luz en la mandíbula sí favorecen el dibujo. [Tira v2](<C:/Users/USUARIO/Documents/Estudio_Animacion_IA/proyectos/02_trazo_natural/puente_anime/v2/cara_tira.png>) · [Cara final](<C:/Users/USUARIO/Documents/Estudio_Animacion_IA/proyectos/02_trazo_natural/puente_anime/v2/cara_final.png>)

3. **Cerrar la comparación de velocidad usando exactamente el mismo camino.** `parejo_mano` ya es un rival justo en duración. Copia el inicio y la duración de **cada trazo** de D, de modo que también coinciden las pausas y los **197,3 s** totales. Queda una diferencia importante para interpretar el resultado. B recorre las coordenadas del calco y D recorre las coordenadas producidas por la mano. Para medir cuánto aporta *solo* la aceleración, usaría los mismos puntos y anchos de D y repartiría el tiempo de B en proporción a la distancia recorrida. El pintor común ya ha reducido la pista de grosor. La diferencia máxima de cobertura negra entre las cuatro filas todavía es **3,41 %**, ligeramente por encima de la meta del 3 %. [Construcción del rival](<C:/Users/USUARIO/Documents/Estudio_Animacion_IA/proyectos/02_trazo_natural/puente_anime/examen_v2.py>) · [Medidas del examen](<C:/Users/USUARIO/Documents/Estudio_Animacion_IA/proyectos/02_trazo_natural/puente_anime/v2/examen/examen.json>)

**La regla de aprobación sí está bien aplicada esta vez.** D obtiene **73,4** en unidad cara y **82,2** en unidad mano. B obtiene **40,6** y **43,1**, respectivamente. La ventaja de D se mantiene con ambas unidades, pero la regla exige **80 en las dos**. El resultado alternativo sin el temblor de Quick, Draw! sirve para investigar qué penaliza la métrica. Añadir temblor a una línea limpia solo para levantar el 73,4 empeoraría el criterio de dibujo. [Resultados completos](<C:/Users/USUARIO/Documents/Estudio_Animacion_IA/proyectos/02_trazo_natural/puente_anime/v2/examen/examen.json>)

## 5. Lo que ya se ve humano y conviene conservar

**El orden por partes.** En la tira anterior ya había marcas de boca, mejillas y pelo mientras la mandíbula seguía abierta. En v2, primero leo el giro de la cara, luego la mirada, después la expresión de la boca. Cuando entra la masa del pelo, a los 82,2 s, ya sé qué rostro está enmarcando. **Sí parece una secuencia plausible de alguien que pasa a limpio esta cara.** Conservaría ese orden general y ajustaría únicamente los fragmentos locales señalados arriba. [Tira anterior](<C:/Users/USUARIO/Documents/Estudio_Animacion_IA/proyectos/02_trazo_natural/puente_anime/cara_tira.png>) · [Tira v2](<C:/Users/USUARIO/Documents/Estudio_Animacion_IA/proyectos/02_trazo_natural/puente_anime/v2/cara_tira.png>)

**La mirada y los recorridos largos.** El párpado superior mantiene su peso, los dos ojos conservan la diferencia de forma que pide el giro de la cabeza y el pelo tiene cambios de velocidad perceptibles sin perder la silueta. Dejaría esas tres cosas intactas. La siguiente corrección puede concentrarse en un gesto pequeño y comprobable: **cómo toca, barre y se levanta la pluma bajo un ojo**.
