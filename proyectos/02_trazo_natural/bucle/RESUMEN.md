# Escuela de trazo natural · Cierre de la tarde del 7 de diciembre de 2026

La mano volvió a frenar al pasar por las esquinas del hexágono. Quitamos un punto guardado y usamos su instante original para indicar cuándo debía pasar la punta por el lugar más cercano del nuevo tramo. Así conservamos la reducción de pasos muy cortos. Un paso es el tramo entre dos puntos guardados.

## Cómo cambió el giro

- **Frenado recuperado.** En 32 giros de validación, el centro iba al 69,75 % de la velocidad de los lados antes del ajuste y al 85,62 % al quitar el punto. Con la marca volvió al 69,74 %. En los giros de personas medidos, fue del 32,73 %. La mano sigue pasando más rápido por el centro que una persona. [MEDIDO] [Resultados del dibujo](../prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md).
- **Menos pasos cortos.** Los pasos de 1 a menos de 5 píxeles en los giros bajaron del 38,90 % al 35,09 %. La marca se usa para calcular el avance de la punta y conserva las posiciones y los tiempos de los 2 193 puntos guardados. Se comprobaron las 96 duraciones de los 32 giros y las 32 marcas quedaron dentro de su tramo. [MEDIDO] [Medición](../prueba_dibujo_tiempo_virtual_hexagono/medicion.json).
- **Dónde se ve el cambio.** En la tira, las puntas coinciden en el primer y el último cuadro. En la columna «Instante original», la punta con marca está junto al quiebre y la otra queda más arriba. La tira muestra el giro que más separa las puntas en ese instante. [Tira del frenado](../prueba_dibujo_tiempo_virtual_hexagono/tira_frenado.png).

## Examen de nivel 2

El juez fijo acertó el 54,72 % en validación. Usa los puntos guardados y la recuperación del frenado se midió siguiendo el movimiento de la punta. El último examen formal dio 69,47 % con el juez reentrenado, frente a una meta de 60 % o menos. El examen formal de la versión con marca está **NO EJECUTADO**. [MEDIDO] [Validación](../prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md) · [Último examen formal](../prueba_pausa_final/RESULTADO.md).

La propuesta es correr el examen formal en CPU con la retirada del punto y la marca durante el dibujo, tras la autorización del usuario. [Decisión pendiente](REVISAR_EN_LA_MANANA.md) · [Punto de reanudación](ESTADO_ACTUAL.md).

---

# Escuela de trazo natural · Cierre de la madrugada del 7 de diciembre de 2026

La mano guarda demasiados puntos casi pegados al pasar por las esquinas del hexágono. Quitar un punto en algunos giros reduce ese exceso. Al medir el movimiento de cerca también vimos que, tras el cambio, la mano frena menos en la esquina que una persona.

## Ábrelo en este orden

1. **Los 24 hexágonos a ciegas.** El 7 tiene lados desiguales y el 16 queda abierto arriba a la izquierda. En la lectura anterior, Codex tomó ambos por humanos y acertó 20 de 24 en total [MEDIDO]. Mira la hoja mezclada y comprueba tus impresiones con la rotulada. [Hoja mezclada](../prueba_retirar_punto_hexagono/hoja_a_ciegas.png) · [Hoja rotulada](../prueba_retirar_punto_hexagono/hoja_rotulada.png).
2. **El mismo giro antes y después.** En la ampliación, la punta formada por dos segmentos queda cortada por un tramo recto. En los dibujos completos de abajo, el cambio apenas se ve y el hueco del contorno conserva su posición. [Comparación](../prueba_retirar_punto_hexagono/comparacion.png).
3. **Cómo frena la mano.** La curva gris clara de las personas sube primero. La línea oscura, que corresponde a quitar el punto, queda generalmente a la derecha de la versión que lo conserva. En esta gráfica, más a la derecha significa que la punta pasa relativamente más rápido por el centro de la esquina. [Gráfica del frenado](../prueba_frenado_hexagono_10px/frenado.png).

## Qué aprendimos en T11

- **La mayor parte del exceso aparece en las esquinas.** En 60 hexágonos de la mano y 60 de personas, los giros concentraron entre 66,6 % y 76,5 % del exceso de pasos de 1 a menos de 5 píxeles, según cómo se delimite un giro. Aquí un paso es el tramo entre dos puntos guardados. El primer ajuste localizado que bajó mucho ese conteo desplazó muchos pasos al grupo de menos de 1 píxel y falló la comparación conjunta. [MEDIDO] [Medición por zona](../prueba_zonas_hexagonos/RESULTADO.md) · [Primer ajuste localizado](../prueba_coste_giros_hexagono/RESULTADO.md).
- **Quitar un punto redujo los pasos cortos y cumplió las ocho condiciones de validación.** Al ampliar las opciones para recolocar puntos, el conteo bajó de 234 a 219 sobre los mismos 563 pasos en giros. Después, quitar como máximo un punto por trazo en 33 trazos dejó 186 de 530 pasos cortos. La proporción bajó del 38,90 % al 35,09 %. En los dibujos humanos fue del 13,06 %. El punto retirado quedó como máximo a 1,45 píxeles del tramo recto que lo sustituyó. Con un límite de 0,5 píxeles, el mayor recorte bajó a 0,41 y la tasa de pasos cortos quedó en 35,82 %. [MEDIDO] [Ajuste de dos vecinos](../prueba_malla_giros_hexagono_dos_vecinos/RESULTADO.md) · [Retirada de un punto](../prueba_retirar_punto_hexagono/RESULTADO.md) · [Prueba con límite](../prueba_limite_retiro_hexagono/RESULTADO.md).
- **La punta pasó más rápido por la esquina.** En la medida principal del doblez quedaron 4 de 32 giros por debajo del ángulo que marca el 10 % de giros humanos menos pronunciados, tanto antes como después. En 27 de 32, el centro quedó relativamente más rápido tras retirar el punto. La mediana de su velocidad pasó del 70 % al 86 % de la de los lados. En los 205 giros humanos, la mediana fue del 33 %. [MEDIDO] [Doblez](../prueba_doblez_hexagono_10px/RESULTADO.md) · [Frenado](../prueba_frenado_hexagono_10px/RESULTADO.md).

## Estado del examen y siguiente paso

El juez fijo de validación en CPU quedó en **54,72 %**. Se reprodujeron sus 814 puntuaciones de referencia. Ese conjunto se había usado para elegir la mejor versión del juez durante su entrenamiento. En el último examen formal de nivel 2, el juez reentrenado acertó **69,47 %**, por encima del máximo de **60 %**. El examen formal y la revisión externa de la variante nueva quedaron **NO EJECUTADOS**. [MEDIDO] [Validación del frenado](../prueba_frenado_hexagono_10px/RESULTADO.md) · [Último examen formal](../prueba_pausa_final/RESULTADO.md).

[DECISIÓN DE DISEÑO] La retirada sin límite queda como candidata. La próxima medición de T11 comparará los mismos 32 giros con el recorrido posterior fijo. Se pondrá una marca en el nuevo segmento en el lugar más cercano al punto retirado, con el tiempo original de ese punto y los tiempos vecinos intactos. Se documentarán las marcas que caigan justo en un extremo y se medirá cuánto frenado se recupera. La decisión sobre el examen queda para el usuario o el director. [Punto de reanudación](ESTADO_ACTUAL.md) · [Revisión para la mañana](REVISAR_EN_LA_MANANA.md).

---

# Escuela de trazo natural · Cierre del 6 de diciembre de 2026

En la madrugada probamos cómo repartir los puntos con los que se guarda un trazo. El ajuste más reciente redujo una acumulación de puntos casi pegados. Los hexágonos todavía tienen demasiados pasos cortos. Un paso es la distancia entre dos puntos seguidos.

## Ábrelo en este orden

1. **Figuras a ciegas.** Hay 24 dibujos mezclados. El cuadrado 4 tiene una esquina abierta y la figura 14 cruza sus líneas. Mira primero la hoja mezclada y luego la que identifica quién dibujó cada figura. [Hoja mezclada](../prueba_transicion_cubica_1px/hoja_a_ciegas.png) · [Hoja rotulada](../prueba_transicion_cubica_1px/hoja_rotulada.png).
2. **El mismo hexágono antes y después.** El hueco de arriba y el costado casi vertical se mantienen. Los segmentos gruesos señalan los pasos de menos de 5 píxeles. En este dibujo bajaron de 14 a 6 [MEDIDO]. [Comparación del hexágono](../prueba_coste_por_intervalos/hexagono.png).
3. **Dónde se amontonan los pasos.** En la franja gris, de 1 a menos de 1,1 píxeles, el pico baja con el ajuste suave. Parte de la acumulación pasa a las franjas vecinas, sobre todo en los hexágonos. [Gráfica de las franjas](../prueba_transicion_cubica_1px/franjas.png).

## Qué aprendimos en T11

- **Importa dónde se guardan los puntos.** En la misma muestra de validación, el acierto del juez fijo pasó de 68,20 % a 40,86 % al guardar los puntos a tiempos iguales. Cambiar solo las posiciones lo llevó a 43,58 %. Cambiar solo los tiempos lo llevó a 62,75 %. Redondear los puntos a la cuadrícula dejó el acierto en 40,60 % y agravó la diferencia con el frenado humano en las curvas. Mezclar un 25 % del ajuste dio 54,34 %. [MEDIDO] [Muestreo por tiempo](../prueba_muestreo_temporal/RESULTADO.md) · [Cuadrícula y mezclas](../prueba_cuadricula/RESULTADO.md).
- **Los hexágonos se beneficiaron de ajustar la separación.** Con el ajuste gradual en ambos sentidos, los pasos de 1 a menos de 5 píxeles eran el 19,53 %. Al penalizar esos pasos por franjas bajaron al 9,80 %. En los dibujos de personas fueron el 4,24 %. Ese ajuste acumuló 430 pasos justo por encima de 1 píxel en el conjunto de figuras. La prueba siguiente desplazó parte de la acumulación hacia 2 píxeles y falló su criterio conjunto. [MEDIDO] [Separación](../prueba_separacion_minima/RESULTADO.md) · [Ajuste gradual](../prueba_coste_gradual/RESULTADO.md) · [Ambos sentidos](../prueba_coste_gradual_bidireccional/RESULTADO.md) · [Por franjas](../prueba_coste_por_intervalos/RESULTADO.md) · [Prueba hasta 2 píxeles](../prueba_coste_cuadratico_2px/RESULTADO.md).
- **El ajuste suave alivió el pico de 1 píxel.** Con una transición de ±0,10 píxeles alrededor de 1 píxel, los pasos de 1 a menos de 1,1 píxeles bajaron de 430 a 60 (de 1,73 % a 0,24 %). En los trazos de personas hubo 32 (0,11 %). El frenado en curvas se acercó al humano y el error medio de forma fue de 0,74 %. Las transiciones de ±0,10 y ±0,25 píxeles cumplieron el criterio de esta comparación. En los hexágonos, los pasos de 1 a menos de 5 píxeles quedaron en 9,99 % frente al 4,24 % humano. El juez fijo acertó 54,85 % y Codex distinguió 16 de 24 figuras a ciegas. [MEDIDO] [Última comparación](../prueba_transicion_cubica_1px/RESULTADO.md).

## Estado del examen y siguiente paso

Estas pruebas se hicieron en CPU con el mismo conjunto de validación. El juez fijo ya había visto ese conjunto para elegir su mejor época. El examen de las variantes nuevas y la revisión externa quedaron **NO EJECUTADOS**. En el último examen formal del nivel 2, el juez reentrenado en CPU acertó **69,47 %** frente a un máximo de **60 %**. El resultado fue **FALLIDO**. [MEDIDO] [Último examen formal](../prueba_pausa_final/RESULTADO.md).

[DECISIÓN DE DISEÑO] En la siguiente ronda de T11, medir por separado los pasos cortos cerca de las esquinas y en los lados rectos del hexágono. La comparación usará los mismos dibujos y marcará ambas zonas antes de mover los puntos. [Punto de reanudación](ESTADO_ACTUAL.md) · [Revisión para la mañana](REVISAR_EN_LA_MANANA.md).

---

# Escuela de trazo natural · Cierre de la mañana del 4 de diciembre de 2026

Esta guía reúne lo que se hizo después de las seis láminas de la noche. [Revisión de la noche, T73](../revision_2026-12-04/LEEME.md).

## Ábrelo en este orden

1. **El sauce bajo la misma ráfaga (T85).** A la izquierda se distinguen las hojas sueltas. A la derecha, las ramillas caen en grupos y dejan huecos entre ellas. Algunos grupos todavía se ven largos y paralelos. La mano dibujó 214 de 596 trazos en la primera versión (35,9 %) y 546 de 553 en la nueva (98,7 %) [MEDIDO]. La comparación a ciegas con dibujos humanos quedó sin ejecutar. [Lámina](../escalon_3_organico/arboles_viento/sauce_agrupado/lamina.png) · [Video comparativo](../escalon_3_organico/arboles_viento/sauce_agrupado/sauce_misma_rafaga.mp4) · [Resultado](../escalon_3_organico/arboles_viento/sauce_agrupado/RESULTADO.md).
2. **La lavandería en línea v2 (T31).** Se ve el interior de la cesta y su reborde la sitúa delante de la lavadora. En la puerta, los aros y los reflejos diagonales sugieren el vidrio. El fondo mide 1920 × 1080. Los dos objetos tocan el piso y las dos comprobaciones de qué queda tapado coincidieron en 54 618 puntos del fondo [MEDIDO]. La cesta y la lavadora suman 48 vistas y el catálogo llega a 64 entradas [MEDIDO]. [Fondo](../nivel_9_fondos/lavanderia/lavanderia.png) · [Giro de la cesta](../catalogo_objetos/cesta_ropa/vuelta.mp4) · [Giro de la lavadora](../catalogo_objetos/lavadora_frontal/vuelta.mp4) · [Resultado del fondo](../nivel_9_fondos/lavanderia/RESULTADO.md) · [Catálogo](../catalogo_objetos/INDICE.md).
3. **Figuras a ciegas (T11).** Mira primero la hoja mezclada de la prueba con pausa. En la lámina del último instante, los tramos horizontales muestran cuándo la punta se queda quieta antes de levantarse. Se ven al final del círculo y de la estrella. [Hoja a ciegas](../prueba_pausa_final/cpu/hoja_a_ciegas.png) · [El último instante del trazo](../prueba_pausa_final/comparacion.png).

## Líneas y figuras · El filtro y la pausa final

El filtro redujo los puntos guardados en 9,77 % para los trazos del nivel 1 y 17,49 % para las figuras del nivel 2. En las figuras, el error medio de forma quedó en 0,76 % redondeado y la naturalidad medida pasó de 91,5 a 91,9 sobre 100. La lectura a ciegas anterior de Codex acertó 14 de 24 figuras. [MEDIDO] [Resultado de T11](../prueba_grabacion_5px/RESULTADO.md).

El **examen del filtro en el nivel 2 falló**. Con dos jueces entrenados en CPU durante 16 épocas cada uno, el acierto al distinguir a la mano de una persona subió de **68,10 % sin filtro a 72,41 % con filtro**. La meta era un máximo de 60 %. El aumento fue de 4,31 puntos porcentuales, con un intervalo del 95 % de +0,96 a +7,59 en la comparación de los mismos dibujos con una semilla de entrenamiento. En el nivel 1 se hizo un diagnóstico con el juez anterior. [MEDIDO] [Comparación de los dos jueces](../prueba_grabacion_5px/nivel_2/comparacion_cpu.json) · [Resultado de T11](../prueba_grabacion_5px/RESULTADO.md).

Conservar el punto que repetía la posición final recuperó **72 pausas**. Los pasos de 1 a menos de 5 píxeles siguieron en **0,77 %**. En los 1 323 trazos del examen, el juez acertó **69,47 %**, 2,94 puntos menos que con el filtro solo. El resultado quedó por encima del máximo de 60 %. Frente a la mano original, la diferencia sigue siendo incierta. La naturalidad medida fue 91,9/100 y el error medio de forma, 0,76 %. Codex acertó 16 de 24 en la nueva hoja a ciegas, que contiene otras figuras. [MEDIDO] [Resultado y cómo repetir la prueba](../prueba_pausa_final/RESULTADO.md) · [Comparación de los tres jueces](../prueba_pausa_final/cpu/comparacion.json).

## Fuentes y medidas corregidas

- **Storyboard y tendedero (T83).** La revisión visual encontró cinco cortes dibujados que suman 16 s y una hoja en blanco en el examen oficial de CG-ARTS. El manual de la AJA confirma, en su ejemplo, que `3+12` significa 3 segundos y 12 fotogramas y que `BG S.L.` indica un deslizamiento del fondo. *Follow*, W.I./W.O. y el tamaño de la hoja de dibujo original quedan [SIN VERIFICAR] [DATO NO VERIFICADO] con ese manual. La segunda lectura con Gemma quedó bloqueada por memoria. También se verificaron la p. 12 de Disney y la figura del cable de IIT Bombay. Los 167 mm del tendedero miden la holgura horizontal mínima entre la tela y un poste [MEDIDO]. Los postes están a 3 320 mm de centro a centro [CÁLCULO]. [Comprobaciones y páginas](../../../investigacion/12_revision_01_02/comprobaciones_codex/RESULTADO.md).
- **Citas corregidas (T84).** Quedaron documentados los cambios en diez archivos, entre ellos la fuente sobre los pliegues del satén, la página de Disney, las referencias de cámara y de cables y la licencia CC0 del conjunto OpenSketch. [Lista de archivos y fuentes consultadas](../../../investigacion/16_fichas_del_bucle/correcciones_codex.md).

## Siguiente prueba propuesta

En otra ronda de T11, comparar el filtro con pausa con una versión que elija puntos a intervalos de tiempo. Las dos guardarían la misma cantidad de puntos por trazo, con los mismos extremos y la misma pausa final. Así se puede medir qué cambia cuando los puntos se eligen por tiempo o por distancia. [DECISIÓN DE DISEÑO] [Resultado de la prueba con pausa](../prueba_pausa_final/RESULTADO.md).

El ajuste de línea de T70, las esquinas de T77 y el maniquí del perro de T60 siguen pendientes de tu revisión. [Decisiones para la mañana](REVISAR_EN_LA_MANANA.md).

---

# Escuela de trazo natural · Madrugada del 1 de diciembre de 2026

Trabajo desde la 01:23. Estas son las pruebas y los dibujos que quedan para tu revisión.

## En pocas palabras

- **De figuras a objetos.** La casita y la torre se dibujaron en 48 vistas nuevas. En la peor vista de la casita, la distancia media del trazo a la guía fue 0,70 % del tamaño del dibujo. Para la torre fue 0,49 %. [MEDIDO, T18] [Resultados y vistas](../nivel_4_3d/vistas_nuevas/RESULTADO.md).
- **Lo que se esconde sigue en su sitio.** El director guarda la carita pegada a una cara del cubo y calcula en cada cuadro qué parte puede verse. La sonrisa se corta cuando pasa otro cubo por delante y vuelve completa al despejarse. Las dos comprobaciones coincidieron en 199 cuadros y 72 765 muestras de la carita. La investigación reunió 12 fuentes sobre cómo se entiende y se dibuja lo que queda oculto. [MEDIDO, T20–T21] [Investigación](../../../investigacion/14_trazo_natural/permanencia/como_lo_hacen.md) · [Prueba del cubo](../nivel_4_3d/lo_que_no_se_ve/RESULTADO.md).
- **Nueve objetos, con 24 vistas y un video por objeto.** La taza, el balón y el libro tuvieron 4 908 487 comparaciones de visibilidad sin desacuerdos. La silla, la botella y el carrito tuvieron 8 192 886. Las cuatro patas de la silla y las cuatro ruedas del carrito se esconden y reaparecen durante el giro. El florero, el vaso y el foco se construyeron girando un perfil, como en un torno. En ese grupo hubo 2 449 561 comparaciones de visibilidad sin desacuerdos y el peor error medio de forma fue 0,259 %. [MEDIDO, T22, T25 y T26] [Taza, balón y libro](../nivel_4_3d/objetos_reales/RESULTADO.md) · [Silla, botella y carrito](../nivel_4_3d/objetos_reales/t25/RESULTADO.md) · [Florero, vaso y foco](../nivel_4_3d/revolucion/RESULTADO.md).
- **La pelota vuelve a salir de detrás de la caja.** Con cámara fija vuelve en el cuadro 54. Con la cámara girando reaparece en el 43 y en el 90. La vuelta de la mesa con el libro y la taza cerró con la misma imagen. En las tres escenas hubo 7 115 334 comparaciones de visibilidad sin desacuerdos. [MEDIDO, T24] [Las tres escenas y sus pruebas](../nivel_4_3d/escena_permanencia/RESULTADO.md).
- **Menos tinta acumulada.** En 72 vistas de la taza, el balón y el libro, los repasos bajaron de 312 a 208 y la medida de naturalidad del movimiento subió de 81,1 a 83,5 sobre 100. Al afinar las uniones bajó la carga de tinta un 14,09 % en el libro, un 14,02 % en la silla y un 10,33 % en el carrito, con la misma medida de naturalidad en cada objeto. [MEDIDO, T23 y T11] [Contornos](../nivel_4_3d/contorno_limpio/RESULTADO.md) · [Uniones](../nivel_4_3d/uniones/RESULTADO.md).
- **Dos borradores para la biblioteca.** Uno recoge cómo se mueve la mano al dibujar. El otro explica cómo construir en 3D, distinguir el frente del fondo y recuperar los detalles que quedaron tapados. Los dos esperan tu revisión. [La mano y el trazo natural](../ficha_borrador/mano_trazo_natural.md) · [La construcción y lo que no se ve](../ficha_borrador/construccion_3d_y_lo_que_no_se_ve.md).

En los cinco giros prioritarios, el director v4 bajó el uso del motor de 770 trazos (1,626 %) a 15 (0,033 %). Se mantuvieron los cuadros de ocultamiento y regreso. En las 15 pruebas hubo 20 722 876 comparaciones de visibilidad sin desacuerdos. Los 232 cuadros del video del balón se leen igual píxel por píxel. [MEDIDO] [Comparaciones del director v4](../nivel_4_3d/version_noche_1dic/RESULTADO.md).

## Ábrelo en este orden

1. **Cubo con la carita feliz (T21 y T11).** El director v5 acorta los huecos en las esquinas. En la vuelta completa, la carita se esconde en el cuadro 15 y reaparece en el 48. Con la cámara ascendente vuelve en el 49. En la prueba con dos cubos, el pequeño llega a tapar solo el centro de la sonrisa. [Vuelta completa v5](../nivel_4_3d/aristas_cubo/director_v5/cubo/vuelta.mp4) · [Tira de la vuelta v5](../nivel_4_3d/aristas_cubo/director_v5/cubo/tira.png) · [Cámara que sube v5](../nivel_4_3d/aristas_cubo/director_v5/cubo_subiendo/vuelta.mp4) · [Dos cubos v4](../nivel_4_3d/version_noche_1dic/dos_cubos/vuelta.mp4) · [Mediciones de las aristas](../nivel_4_3d/aristas_cubo/CONTINUIDAD.md).
2. **Taza, balón y libro (T22).** En la taza v4 el asa reaparece en el cuadro 58 y desde arriba se distinguen el borde y el fondo. En el balón, las costuras conservan su lugar al girar. En el libro cambian las tapas, el lomo y las páginas que quedan a la vista. [Taza en video v4](../nivel_4_3d/version_noche_1dic/taza/vuelta.mp4) y [24 vistas](../nivel_4_3d/objetos_reales/taza/hoja_vistas.png) · [Balón en video](../nivel_4_3d/contorno_limpio/balon/vuelta.mp4) y [24 vistas](../nivel_4_3d/objetos_reales/balon/hoja_vistas.png) · [Libro en video v4](../nivel_4_3d/version_noche_1dic/libro/vuelta.mp4) y [24 vistas](../nivel_4_3d/objetos_reales/libro/hoja_vistas.png).
3. **Pelota detrás de la caja y mesa con libro y taza (T24).** La pelota vuelve en los cuadros 43 y 90 con la cámara giratoria y en el 54 con la cámara fija. En v4, la mano hizo todos los trazos de ambas escenas. En la mesa, las patas se tapan entre sí y el libro y la taza cambian de posición en el papel al pasar la cámara. [Pelota con cámara giratoria v4](../nivel_4_3d/version_noche_1dic/orbital/vuelta.mp4) · [Tira de la órbita v4](../nivel_4_3d/version_noche_1dic/orbital/tira.png) · [Pelota con cámara fija v4](../nivel_4_3d/version_noche_1dic/fija/vuelta.mp4) · [Mesa en video v4](../nivel_4_3d/version_noche_1dic/mesa/vuelta.mp4) · [Tira de la mesa v4](../nivel_4_3d/version_noche_1dic/mesa/tira.png).
4. **Silla, botella y carrito (T25).** Las cuatro patas de la silla y las cuatro ruedas del carrito reaparecen en los mismos cuadros. La mano hizo todos los trazos de ambos giros v4. Fíjate también en la etiqueta de la botella al acercarse al borde. [Silla en video v4](../nivel_4_3d/version_noche_1dic/silla/vuelta.mp4) y [24 vistas](../nivel_4_3d/objetos_reales/silla/hoja_vistas.png) · [Botella en video v4](../nivel_4_3d/version_noche_1dic/botella/vuelta.mp4) y [24 vistas](../nivel_4_3d/objetos_reales/botella/hoja_vistas.png) · [Carrito en video v4](../nivel_4_3d/version_noche_1dic/carrito/vuelta.mp4) y [24 vistas](../nivel_4_3d/objetos_reales/carrito/hoja_vistas.png).
5. **Florero, vaso y foco (T26).** En v4, las líneas tenues del florero y del vaso siguen mejor la curva de las paredes. Desde arriba se abren las bocas. Los aros del casquillo del foco quedan tenues bajo la cúpula. [Florero en video v4](../nivel_4_3d/version_noche_1dic/florero/vuelta.mp4) · [Vaso en video v4](../nivel_4_3d/version_noche_1dic/vaso/vuelta.mp4) · [Foco en video v4](../nivel_4_3d/version_noche_1dic/foco/vuelta.mp4) · [Los tres a distintas alturas](../nivel_4_3d/revolucion/hoja_vistas.png).
6. **Casita, torre y sólidos básicos (T16–T18).** En la casita se entiende el vuelo del techo al subir la cámara, aunque en varios ángulos queda un doble borde entre el techo y las paredes. [Casita](../nivel_4_3d/vistas_nuevas/casita_girando.mp4) · [Torre](../nivel_4_3d/vistas_nuevas/torre_girando.mp4) · [48 vistas](../nivel_4_3d/vistas_nuevas/hoja_vistas.png) · [Cilindro, cono y pirámide](../nivel_4_3d/solidos/RESULTADO.md) · [Pelota del examen](../nivel_4_3d/pelota/examen_intento2/pelota_volteando.gif).
7. **Antes y después del afinado.** A 105° aún se ve el aro secundario del carrito, más claro. [Contornos](../nivel_4_3d/contorno_limpio/antes_y_despues.png) · [Uniones](../nivel_4_3d/uniones/antes_y_despues.png) · [Ruedas de costado](../nivel_4_3d/uniones/ruedas_de_costado.png).

## El experimento de la cuota

Según el registro, una ventana de 5 horas equivale a unos **15–16 puntos porcentuales de la cuota semanal**. La primera rindió unas **6 vueltas y 7 tareas cerradas**, incluidas T16 y T17 con examen fallido. [MEDIDO, estimación basada en el consumo registrado] [Experimento de la cuota](EXPERIMENTO_CUOTA.md).

> **Ventana 1 (01:23–03:20), cerrada por reinicio:** 5 h de 0 a 93 %; semanal de 65 a 79 % (14 puntos). **15,1 puntos por ventana completa** con Sol en xhigh, igual que el historial (15,2–16,5). Rindió 6 vueltas en 115 minutos de trabajo y 7 tareas cerradas (T16 [!], T17 [!], T18, T20, T21, T22 y T23).

## Lo que no salió

- **Prueba posterior de T11.** Con la misma mano, ampliar los fragmentos cortos y dividir las curvas largas redujo el respaldo del **15,28 % al 0,012 %** en el florero, el vaso y el foco. El peor error medio de forma quedó en 0,259 %. Las líneas tenues del florero y el vaso de frente siguen mejor la curva. [MEDIDO] [Comparación de T11](../nivel_4_3d/respaldo_motor/RESULTADO.md).
- **El juez de T16 y T17 quedó por encima del 60 % permitido.** En la pelota acertó 84,5 % en el último examen completo. El tercer intento se quedó en el diagnóstico porque había muy pocos contornos humanos comparables para probar el ajuste. En cilindro, cono y pirámide acertó 84,2 %. En T17 pasaron la forma (0,39 % de error medio), la perspectiva (60/60 fugas y 36/36 elipses dentro de 5°) y la medida de naturalidad (86,2/100). Hubo también un desacuerdo de visibilidad en la base del cono. [MEDIDO] [Pelota](../nivel_4_3d/pelota/examen_intento3/RESULTADO.md) · [Sólidos](../nivel_4_3d/solidos/RESULTADO.md).
- **Parte de la tinta la puso el motor.** En T26 el motor siguió la guía en **5 073 de 33 211 trazos, cerca del 15 %**, por ejemplo en fragmentos cortos. Las cifras de visibilidad de T26 se midieron en puntos de las guías. [MEDIDO] [Florero, vaso y foco](../nivel_4_3d/revolucion/RESULTADO.md).
- **Quedan bordes dobles.** Se ven entre el techo y los muros de la casita, entre las tapas y las páginas del libro y en algunas ruedas vistas de costado. Tras afinar el aro del carrito se vieron menos franjas dobles y hubo más cortes donde la tinta quedó por debajo del umbral oscuro. [Comparación de uniones](../nivel_4_3d/uniones/RESULTADO.md).
- **Juez y revisión externa, NO EJECUTADOS en T18–T26 ni en la consolidación v4.** Las pruebas de forma, visibilidad y regreso corresponden a cada entrega. T20 fue investigación y T19 sigue en pausa por el cambio de rumbo.

## Propuestas

1. Revisar las dos fichas y decidir qué reglas entran en la biblioteca. [Decisiones para la mañana](REVISAR_EN_LA_MANANA.md).
2. Decidir cuánto pesa el juez. Propongo comparar trazos humanos y de la mano con la misma forma y el mismo modo de registrar sus puntos, y mirar la hoja a ciegas junto a la forma, el movimiento y el resultado del juez. Mantener el criterio vigente hasta decidirlo. [Hoja a ciegas de T17](../nivel_4_3d/solidos/hoja_a_ciegas.png).
3. En la próxima ronda de mejora visual, medir qué fragmentos activa el respaldo del motor y probar primero las uniones del libro y los aros del carrito. Comparar las mismas vistas para ver si baja la tinta doble y se conserva el contorno.
4. Aplicar el restablecimiento de cuota cuando se agote la semanal. [Registro de consumo](EXPERIMENTO_CUOTA.md).

---

El resumen del 28 de noviembre queda abajo como historial.

# Resumen para el usuario: escuela de trazo natural (2026-11-28, de las 02:00 a las 20:15)

Escrito por Claude a las 19:15 (tarea T99). Estado de la pelota actualizado por Codex el 2026-12-01. Todo queda como **propuesta** para tu revisión. Las rutas son relativas a `proyectos/02_trazo_natural/`.

## En pocas palabras

- **La mano ya dibuja con movimiento humano.** En los niveles 1 a 3 (líneas, figuras y rasgos), las medidas de naturalidad salen entre 91 y 95 de 100, como las de una persona (93–98), y yo, mirando a ciegas, adiviné casi como al azar. Antes del bucle, nuestros trazos sacaban **~35/100**.
- **La mano ya no se descarrila.** Las estrellas y los hexágonos que viste "irse para todos lados" bajaron de 33–45 por cada 500 figuras a **0**.
- **La IA ya construye en 3D, sin calcar** (lo que pediste a las 14:00): describe la figura en el espacio, la gira con una cámara y de ahí calcula cada línea. La pelota que voltea es un dibujo nuevo en cada cuadro.
- **Ningún examen de nivel aprobó completo.** Siempre falla la misma prueba: un "juez" (un modelo entrenado para cazar a la máquina) todavía la reconoce en el 68–87 % de los trazos (la meta es 60 % o menos). Abajo explico por qué, y casi siempre es por detalles del aparato que grabó los trazos, no por cómo se ven.

## Ábrelo en este orden (lo mejor primero)

1. `nivel_4_3d/pelota/examen_intento2/pelota_volteando.gif` y `tira_pelota.png` en la misma carpeta. La pelota gira de −60° a 60° y la mano dibuja de nuevo cada cuadro. Ahora el meridiano cumple la tolerancia en 29 de 30 dibujos. El borde negro aún se ve áspero y cuesta distinguir qué mitad de la cruz pasa por delante. En `comparacion_visual/hoja_a_ciegas.png` puedes comparar la línea con la de diseñadores. Mira `con_contexto.png` después.
2. `nivel_4_3d/hoja_figuras_3d_mano.png` y `nivel_4_3d/tira_caja.png`: caja, pelota, cilindro, cono y pirámide en 3 vistas calculadas; primero el andamio suave y luego el contorno firme.
3. `nivel_4_3d/elipse_caja/examen_intento4/examen_hoja_mano.png`: elipses y cajas en perspectiva con la mano "de diseñador" (aprendió de bocetos de diseñadores industriales).
4. `nivel_2_figuras/descarrilados/v12_figuras_examen.png` junto a `v8_figuras_examen.png`: antes y después de los descarrilados.
5. `nivel_3_rasgos/examen_intento4/hoja_a_ciegas.png` (y después `hoja_rotulada.png`): ojos, narices, bocas, hojas, tazas y lunas, mezclando persona y máquina. ¿Las distingues?
6. `nivel_1_mano/examen_intento4/hoja_a_ciegas.png` y `nivel_2_figuras/examen_intento4/hoja_a_ciegas.png`: lo mismo con líneas y figuras.
7. `puente_anime/v2/cara_mano.gif`: la cara de U01 dibujándose. Quedó **pausada** por tu cambio de rumbo (no es lo que buscas, porque solo humaniza un calco).

## Lo logrado, nivel por nivel

"Juez" = qué tanto acierta el modelo que caza a la máquina (meta ≤ 60 %). "A ciegas" = cuántas acerté yo en la hoja mezclada de 24 (12 es el azar). Las cifras son [MEDIDO]; cada una sale del `RESULTADO.md` de su carpeta.

| Nivel | Tarea | Estado | Naturalidad (persona) | Juez | Forma | A ciegas |
|---|---|---|---|---|---|---|
| 0. Datos y punto de partida | T02–T04 | hecho | nuestros trazos de antes: ~35 (persona 93–98) | juez v1: 99,2 % | — | — |
| 1. Líneas y curvas | T06 | 4 intentos, no pasó | **94,0** | 74,7 % | 0,75 % | 12/24 (azar) |
| 2. Figuras | T07 | 4 intentos, no pasó | **91,5** | 69,0 % (círculo 57,9 %: pasa) | 0,76 % | 6/24 |
| 3. Rasgos sueltos | T08 | 4 intentos, no pasó | **94,5** | **68,1 %** (el mejor) | 1,53 % | 14/24 |
| Puente (cara de U01) | T09 | pausado por el cambio de rumbo | 73,6–82,5 (antes 35–39) | — | sin cambiar la forma | revisión externa: "corregir" |
| Contra los descarrilados | T12 | 4 intentos, no pasó por 0,33 puntos | figuras 91,17 (antes 91,50); rasgos 94,20 (antes 94,07) | — | descarrilados: 0/500 figuras y 1–2/500 rasgos (antes 33–45 y 113–127) | 16/24 |
| 3D: investigación | T13 | hecho | — | — | — | — |
| 3D: el cerebro de la forma | T14 | hecho | — | — | puntos de fuga exactos (error 5,6 × 10⁻¹² px en 436 casos) | — |
| 4a. Elipse y caja | T15 | 4 intentos, no pasó | **86,4** (un diseñador saca 85,9) | 87,0 % | 0,58 %; aristas a 0,8° de su punto de fuga | 24/24 (injusta, ver abajo) |
| 4b. La pelota que voltea | T16 | cerrada [!]; último examen en intento 2 | **84,9** (85,9) | 84,5 % | error medio 1,11 %, ecuador y meridiano 29/30, eje 30/30 | 20/24, con pistas de contenido |

En el nivel 4, la naturalidad se mide contra **diseñadores** (OpenSketch), no contra los garabatos de Quick, Draw!, así que su escala es otra: ahí 86 es lo que saca un diseñador real.

Lo que se aprendió por el camino (y ya se usa):
- **Cómo se mueve la mano humana** [MEDIDO en Quick, Draw!]: frena en las esquinas a ~13 % de su velocidad, el 84 % de los círculos va contra el reloj y empieza arriba, y cierra dejando un hueco de ~9 % (`nivel_0_datos/NOTAS.md`).
- **Cómo construyen los diseñadores en 3D** [MEDIDO en 214 bocetos de OpenSketch]: la construcción va primero, es 2,8 veces más rápida y lleva ~35 % menos presión que el contorno; se pasan de la esquina en el 67 % de los cruces y dan ~1,5 vueltas a cada elipse (`investigacion/14_trazo_natural/perspectiva/habitos_opensketch.md`). El orden de ejercicios en 3D, con fuentes (Drawabox, Robertson y Bertling, Loomis), está en `curriculo_3d.md`.
- **Manos vigentes:** v12 para líneas, figuras y rasgos (`herramientas/trazo_mano_v12.py`, con un parche de 4 px de respaldo), y v15 c3 para el 3D (`nivel_4_3d/elipse_caja/mano_v15_c3.pt`).

## Lo que no salió (tal cual)

- **El juez siempre gana**, y casi siempre por "la letra chica" de cómo se grabó el trazo, no por cómo se ve:
  - Quick, Draw! solo guarda un punto cuando el dedo avanza ~5 píxeles; la mano los guardaba todos. Al grabarla igual, el juez bajó de 74 % a 68 %.
  - La persona se queda quieta en el último punto más a menudo (arreglado en la mano v7).
  - En el 3D, la mano pone ~17 puntos por trazo y el diseñador 42. No cambió ni aprendiendo desde cero (mano v15).
- **La hoja a ciegas del nivel 4 no es justa:** la mano dibuja una elipse o una caja sola, y los diseñadores, objetos complicados (cafeteras, ratones). Las distingo por el dibujo, no por el trazo. No cambié la prueba porque el criterio se fija antes y no se baja; te lo pregunto en `REVISAR_EN_LA_MANANA.md`.
- **La pelota.** En el intento 1, los 30 meridianos se dibujaron con un respaldo de 16 puntos. Al darle a la mano la misma guía por arcos cortos, los meridianos fuera de tolerancia bajaron de cuatro a uno. Todavía se ven pequeños quiebres en las curvas y repasos oscuros en la silueta. [Medidas y hojas del intento 2](../nivel_4_3d/pelota/examen_intento2/RESULTADO.md).
- **El contorno de la pelota.** El intento 3 halló tramos más largos en la comparación principal con diseñadores, pero quedaron muy pocos bocetos entre los bordes más parecidos a la esfera. La propuesta de cambiar la silueta quedó sin probar. [Diagnóstico del intento 3](../nivel_4_3d/pelota/examen_intento3/RESULTADO.md).
- **La gráfica:** con el tope de 120 W (desde las 17:35), las lecturas cada 30 s quedan en ≤ 128 W y 68–72 °C, pero el registro del vigilante marca picos instantáneos de 147–184 W (antes del tope llegaban a 216 W). No hubo otro apagón después del de las 11:07.
- **No se empezaron:** T17 (cilindro, cono y pirámide), T18 (vistas inventadas, lo que más pediste), T19 (la pelota se vuelve cabeza), T10 (borrador de ficha) y T11 (otra ronda en lo más flojo). La revisión externa solo llegó para el puente (T09), porque los demás no pasaron el examen automático.
- Claude hizo las primeras vueltas. Codex realizó los intentos 2 y 3 de la pelota.

## Lo que propongo después

1. **Decidir qué tanto manda el juez.** En los niveles 1–3, las medidas y el ojo ya no distinguen, pero el juez sí, por detalles de grabación. Propongo **[DECISIÓN DE DISEÑO, pendiente de ti]**: grabar siempre la mano igual que el aparato de los datos antes de examinarla, y que el juez sea una pista, mientras que la meta final la ponga tu ojo en la hoja a ciegas.
2. **Seguir con el 3D.** La pelota quedó en [!] y sigue cilindro, cono y pirámide (T17). Después vienen las vistas nuevas (T18), la investigación y la prueba de las partes ocultas (T20–T21) y los giros de objetos reales (T22). La construcción de la cabeza (T19) quedó cancelada por ahora.
3. **La mano de diseñador:** atacar los puntos por trazo (17 contra 42) con *scheduled sampling* (entrenar a la mano con sus propios errores para que no se vaya "a pasos largos").
4. **Cambiar la hoja a ciegas del nivel 4** para comparar trazos sueltos (una elipse contra una elipse de diseñador), si te parece justo.
5. **La PC:** el tope ya no se puede bajar más (el mínimo que acepta la tarjeta es 117,5 W). Si los picos te preocupan, lo que queda es entrenar con lotes más chicos o dejar el entrenamiento en el procesador, que es más lento. Recuerda que **el tope se borra al reiniciar** y hay que ponerlo otra vez con `nvidia-smi -pl 120`, como administrador.

Las preguntas concretas, ordenadas por importancia, están en `bucle/REVISAR_EN_LA_MANANA.md`.
