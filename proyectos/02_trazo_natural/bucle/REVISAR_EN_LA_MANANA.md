# Para revisar en la mañana

## Tarde del 7 de diciembre

- **T11 · Decisión sobre el examen de nivel 2.** Probamos en 32 esquinas la retirada de un punto y el uso de su instante original como marca durante el dibujo. La velocidad mediana del centro volvió del 86 % al 70 % de la de los lados. En personas es 33 %. Se mantuvo la reducción de pasos cortos del 38,90 % al 35,09 % [MEDIDO]. ¿Autorizas el examen formal en CPU con esta variante? [Tira del dibujo](../prueba_dibujo_tiempo_virtual_hexagono/tira_frenado.png) · [Resultados](../prueba_dibujo_tiempo_virtual_hexagono/RESULTADO.md).
- **T99 · Cierre de la tarde.** El resumen reúne la prueba del frenado, lo que se comprobó durante el dibujo y el estado del examen. [Resumen de la tarde](RESUMEN.md).

## Noche del 6 de diciembre

- **T99 · Cierre de la madrugada.** Quitar un punto redujo los pasos cortos en las esquinas del 38,90 % al 35,09 %. El centro pasó del 70 % al 86 % de la velocidad de los lados, frente al 33 % humano [MEDIDO]. El resultado al conservar el instante del giro está en la entrada de la tarde. [Resumen de la madrugada](RESUMEN.md) · [Giro ampliado](../prueba_retirar_punto_hexagono/comparacion.png) · [Gráfica del frenado](../prueba_frenado_hexagono_10px/frenado.png).

- **T11 · Frenado en la esquina tras retirar el punto.** En 27 de 32 giros, el centro quedó relativamente más rápido. Su velocidad mediana quedó en el 86 % de la de los lados, frente al 70 % con el punto y al 33 % en 205 giros humanos [MEDIDO]. [Gráfica](../prueba_frenado_hexagono_10px/frenado.png) · [Resultados](../prueba_frenado_hexagono_10px/RESULTADO.md).

- **T11 · Cuánto se dobla la esquina.** Retirar el punto dejó 4 de 32 giros por debajo del percentil 10 humano, igual que antes. Un giro cerca del extremo, medido en una ventana menor, sí bajó de 79,01° a 56,77° [MEDIDO]. Esta medición se hizo antes de incorporar la marca de tiempo. [Giros ampliados](../prueba_doblez_hexagono_10px/ventanas.png) · [Distribución](../prueba_doblez_hexagono_10px/distribucion.png) · [Resultados](../prueba_doblez_hexagono_10px/RESULTADO.md).

- **T11 · Retirada de un punto, prueba de la madrugada.** Retirar un punto en 33 trazos bajó los pasos cortos en giros del 38,90 % al 35,09 % y cumplió las ocho condiciones de validación. Con el límite de 0,5 px quedaron en 35,82 %. En los seis giros que conservó el límite, retirar el punto movió la punta sin cambiar la dirección final del giro. El juez fijo dio 54,72 % en ambas variantes [MEDIDO]. [Dibujos completos](../prueba_angulos_retiro_hexagono/dibujos_completos.png) · [Seis giros ampliados](../prueba_angulos_retiro_hexagono/giros_ampliados.png) · [Resultados](../prueba_angulos_retiro_hexagono/RESULTADO.md) · [Hoja a ciegas de la propuesta](../prueba_retirar_punto_hexagono/hoja_a_ciegas.png).

- **T11 · Variante previa de dos vecinos por lado.** Con 32 divisiones, el mínimo de pasos cortos en los giros bajó de 223 a 219 [CÁLCULO]. Cumplió las ocho condiciones de validación y el juez fijo quedó en 54,72 %. En la hoja a ciegas Codex distinguió 10 de 24 [MEDIDO]. [Giro ampliado](../prueba_malla_giros_hexagono_dos_vecinos/vecinos.png) · [Hoja a ciegas](../prueba_malla_giros_hexagono_dos_vecinos/hoja_a_ciegas.png) · [Resultado](../prueba_malla_giros_hexagono_dos_vecinos/RESULTADO.md).

- **T11 · Puntos originales en los giros.** Los 2 724 candidatos adicionales redujeron el mínimo en un solo paso, de 219 a 218 [CÁLCULO]. La reducción quedó dentro del margen de variación del conjunto [MEDIDO]. [Ampliación](../prueba_vertices_originales_hexagono/vertices.png) · [Resultado](../prueba_vertices_originales_hexagono/RESULTADO.md).

- **T11 · Variante previa de 32 divisiones con un vecino por lado.** Bajó de 227 a 223 los pasos cortos en giros [CÁLCULO]. Cumplió las ocho condiciones de validación y el juez fijo quedó en 54,72 %. En la hoja a ciegas Codex distinguió 20 de 24 [MEDIDO]. [Ampliación](../prueba_malla_giros_hexagono_32/malla.png) · [Hoja a ciegas](../prueba_malla_giros_hexagono_32/hoja_a_ciegas.png) · [Resultado](../prueba_malla_giros_hexagono_32/RESULTADO.md).

- **T11 · Variante previa de 16 divisiones.** La malla de 16 divisiones baja de 234 a 227 los pasos cortos de los giros [CÁLCULO]. Pasó las ocho condiciones de validación y el juez fijo sigue en 54,72 % [MEDIDO]. [Ampliación](../prueba_malla_giros_hexagono/malla.png) · [Hoja a ciegas](../prueba_malla_giros_hexagono/hoja_a_ciegas.png) · [Resultado](../prueba_malla_giros_hexagono/RESULTADO.md).

- **T11 · Hasta dónde llegan los pasos del giro.** De 234 pasos cortos, 67 pueden alargarse a 5 px por separado y 167 quedan cortos [CÁLCULO]. La lámina muestra el mismo giro con dos recorridos que conservan el total de pasos cortos. ¿Cuál se ve más natural? [Lámina](../prueba_alcance_giros_hexagono/alcance.png) · [Resultado](../prueba_alcance_giros_hexagono/RESULTADO.md).

- **T11 · Un punto más a cada lado del giro.** Habilitar 420 puntos dejó el mínimo en 234 pasos cortos con ambas distancias [CÁLCULO]. En la hoja a ciegas Codex acertó 16 de 24 [MEDIDO]. ¿Qué esquinas te parecen más naturales? [Comparación](../prueba_ampliacion_giros_hexagono/comparacion.png) · [Hoja a ciegas](../prueba_ampliacion_giros_hexagono/hoja_a_ciegas.png).

- **T11 · Lo que permiten las distancias mínimas.** Las tres columnas se ven iguales porque los dos pesos conservaron todos los puntos [MEDIDO]. Con los candidatos actuales, respetar ambos límites deja como mínimo 234 pasos cortos en los giros [CÁLCULO]. ¿En la hoja mezclada qué esquinas te parecen más naturales? [Lámina](../prueba_pisos_giros_hexagono/comparacion.png) · [Hoja a ciegas](../prueba_pisos_giros_hexagono/hoja_a_ciegas.png).

- **T11 · Ajuste de los giros.** Con el peso alto, 162 pasos que antes medían de 1 a menos de 5 px quedaron por debajo de 1 px [MEDIDO]. ¿Notas algún cambio en el contorno de las esquinas entre el control y el peso 64? [Lámina emparejada](../prueba_coste_giros_hexagono/comparacion.png) · [Hoja a ciegas](../prueba_coste_giros_hexagono/hoja_a_ciegas.png).

- **T11 · Giros del hexágono.** Los giros concentran del 66,6 al 76,5 % del exceso de pasos cortos [MEDIDO]. ¿En qué esquinas se ve más rígido el trazo de la mano al compararlo con el ejemplo humano? [Lámina](../prueba_zonas_hexagonos/recorridos_por_zona.png) · [Gráfica por zona](../prueba_zonas_hexagonos/tasas_por_zona.png).

## Revisión del 6 de diciembre

- **T11 · Figuras a ciegas.** ¿Qué figuras de la hoja mezclada te parecen hechas por una persona? En la última prueba Codex distinguió 16 de 24 [MEDIDO]. Puedes comparar tus respuestas con la hoja rotulada. [Hoja mezclada](../prueba_transicion_cubica_1px/hoja_a_ciegas.png) · [Hoja rotulada](../prueba_transicion_cubica_1px/hoja_rotulada.png).
- **T11 · Dónde se juntan los puntos.** El último ajuste bajó de 430 a 60 los pasos de 1 a menos de 1,1 píxeles. En los hexágonos, los pasos de 1 a menos de 5 píxeles quedaron en 9,99 %, frente al 4,24 % humano [MEDIDO]. La siguiente ronda medirá si el exceso cae en las esquinas o en los lados. [Gráfica de las franjas](../prueba_transicion_cubica_1px/franjas.png) · [Cierre del 6 de diciembre](RESUMEN.md).

## Decisión del 5 de diciembre

- **T91 · Referencias de anime y medidor.** Abre el [resumen y las láminas](../revision_2026-12-05/LEEME.md). ¿Arrancamos T90 con las sillas, ajustando el asiento, las patas y el respaldo a cada dibujo?
- **T89 · Silla, mesa y taza.** ¿Qué cambios de grosor y qué remate de la silla prefieres al comparar las dos columnas? [Lámina con ampliación del respaldo](../estudio_referencias/reglas_v1/lamina.png).

## Decisiones del 4 de diciembre

- **T70 · Grosor de línea.** ¿Apruebas el ajuste de grosor que se ve en la taza, la silla y la sala? [Comparación](../nivel_8_linea_limpia/contra_humanos/antes_y_despues.png).
- **T77 · Esquinas.** ¿Apruebas los remates de la pata trasera de la silla y de la esquina de la alfombra? [Comparación ampliada](../nivel_8_linea_limpia/contra_humanos/esquinas/antes_y_despues.png).
- **T60 · Maniquí del perro.** ¿Apruebas construirlo sobre este esquema para probar el giro y la caminata? [Hoja de construcción](../../../investigacion/14_trazo_natural/perro/construccion_perro.png) · [Propuesta](../../../investigacion/14_trazo_natural/perro/PROPUESTA.md).

## Pruebas para mirar

- **T11 · Pasos cortos en el hexágono.** Después de abrir la [comparación](../prueba_coste_por_intervalos/hexagono.png), ¿qué figuras de la [hoja mezclada](../prueba_coste_por_intervalos/hoja_a_ciegas.png) te parecen de una persona? [Hoja rotulada](../prueba_coste_por_intervalos/hoja_rotulada.png) · [Resultado](../prueba_coste_por_intervalos/RESULTADO.md).
- **T11 · Puntos a los dos lados del recorrido.** ¿Qué figuras te parecen de una persona en la [hoja mezclada nueva](../prueba_coste_gradual_bidireccional/hoja_a_ciegas.png)? [Hoja con rótulos](../prueba_coste_gradual_bidireccional/hoja_rotulada.png) · [Lámina](../prueba_coste_gradual_bidireccional/comparacion.png).
- **T11 · Coste gradual entre puntos.** ¿Qué figuras te parecen de una persona en la [hoja mezclada](../prueba_coste_gradual/hoja_a_ciegas.png)? [Hoja con rótulos](../prueba_coste_gradual/hoja_rotulada.png) · [Resultado](../prueba_coste_gradual/RESULTADO.md).
- **T11 · Separación de los puntos.** ¿Qué figuras te parecen dibujadas por una persona en la [hoja mezclada con tope de 10 px](../prueba_separacion_minima/tope_hoja_a_ciegas.png)? [Con rótulos](../prueba_separacion_minima/tope_hoja_rotulada.png) · [Qué pasó al separar los puntos](../prueba_separacion_minima/RESULTADO.md).
- **T11 · Ritmo del trazo.** Mira la [hoja mezclada](../prueba_cuadricula/intervalos_a_ciegas.png). ¿Qué figuras te parecen de una persona? [Hoja rotulada](../prueba_cuadricula/intervalos_rotulada.png) · [Resultado](../prueba_cuadricula/RESULTADO.md).
- **T11 · Cómo se guardan los puntos del trazo.** Abre la [lámina](../prueba_muestreo_temporal/comparacion.png) y la [hoja mezclada](../prueba_muestreo_temporal/hoja_a_ciegas.png). ¿Qué figuras te parecen de una persona? [Clave visual](../prueba_muestreo_temporal/hoja_rotulada.png) · [Resultado](../prueba_muestreo_temporal/RESULTADO.md).
- **T85 · Sauce con hojas agrupadas.** ¿Qué versión se siente más dibujada a mano y conserva mejor la forma del sauce al moverse? [Lámina comparativa](../escalon_3_organico/arboles_viento/sauce_agrupado/lamina.png) · [Video con la misma ráfaga](../escalon_3_organico/arboles_viento/sauce_agrupado/sauce_misma_rafaga.mp4).
- **T31 · Lavandería.** ¿Se distinguen el plástico de la cesta y el vidrio de la puerta solo con línea? [Fondo](../nivel_9_fondos/lavanderia/lavanderia.png).
- **T11 · Pausa al levantar la punta.** ¿Qué figuras te parecen hechas por una persona? Mira primero la hoja mezclada de la prueba más reciente. La lámina muestra la pausa en el cierre del círculo y la estrella. [Hoja a ciegas](../prueba_pausa_final/cpu/hoja_a_ciegas.png) · [Hoja rotulada](../prueba_pausa_final/cpu/hoja_rotulada.png) · [El último instante del trazo](../prueba_pausa_final/comparacion.png).
- **T11 · Filtro de 5 píxeles.** ¿Qué figuras te parecen hechas por una persona en la prueba anterior? Esta hoja tiene otros dibujos. [Hoja a ciegas](../prueba_grabacion_5px/nivel_2/cpu/hoja_a_ciegas.png) · [Hoja rotulada](../prueba_grabacion_5px/nivel_2/cpu/hoja_rotulada.png).
- **T83 y T84 · Fuentes de dibujo y storyboard.** ¿Usamos el ejemplo verificado de la AJA para actualizar las fichas de storyboard de la biblioteca? [Comprobaciones](../../../investigacion/12_revision_01_02/comprobaciones_codex/RESULTADO.md) · [Citas corregidas](../../../investigacion/16_fichas_del_bucle/correcciones_codex.md).

## Revisiones anteriores

- Abre el [cierre del 4 de diciembre](RESUMEN.md#escuela-de-trazo-natural--cierre-de-la-mañana-del-4-de-diciembre-de-2026) y las [seis láminas de la noche, T73](../revision_2026-12-04/LEEME.md).

- **T50 · Revisión del 3 de diciembre.** Abre [la cama y las telas](../revision_2026-12-03/03_telas_en_los_lugares.png) y [el índice de las cinco láminas](../revision_2026-12-03/LEEME.md). ¿La cobija ya cae y se pega a los bordes como esperabas?
- **T51 · Parque y telas.** Abre el [video del parque](../nivel_10_escenas/parque_viento/parque_viento.mp4) y la [lámina con el antes y después](../nivel_11_materiales/telas_2/algodon_saten/cinco_telas_corregidas.png). ¿Se siente el peso distinto del balón y las hojas? ¿Distingues el algodón del satén por el dibujo?
- **T54 · Columpio.** Abre el [video del parque](../nivel_10_escenas/parque_columpio/parque_columpio.mp4). ¿Se siente la diferencia entre las hojas que se desprenden y el asiento que sigue meciéndose al acercar la cámara?
- **T55 · Lluvia.** Abre el [video de la calle](../nivel_14_efectos/lluvia_calle/lluvia_calle.mp4) y el [cuadro a 1080p](../nivel_14_efectos/lluvia_calle/lluvia.png). ¿Se distinguen el concreto mojado, las salpicaduras en el metal de la tapa y el agua del charco? ¿Se alcanza a leer el brillo del balón?

## Decisiones prioritarias

1. **Revisar las dos fichas de la biblioteca.** ¿Cuáles apruebas y qué reglas corregirías, en especial el contraste entre las líneas de construcción y el contorno firme? [La mano y el trazo natural](../ficha_borrador/mano_trazo_natural.md) · [La construcción y lo que no se ve](../ficha_borrador/construccion_3d_y_lo_que_no_se_ve.md).
2. **Decidir cuánto pesa el juez.** En la pelota acertó 84,5 % y en los tres sólidos, 84,2 %, frente al máximo de 60 %. ¿Quieres que siga siendo un requisito para pasar o que sirva de diagnóstico junto con una hoja a ciegas de trazos comparables, la forma y el movimiento? [Último examen de la pelota](../nivel_4_3d/pelota/examen_intento2/RESULTADO.md) · [Hoja a ciegas de los sólidos](../nivel_4_3d/solidos/hoja_a_ciegas.png).
3. **Aplicar el restablecimiento cuando se agote la cuota semanal.** En la primera ventana registrada se gastaron 14 puntos porcentuales del semanal con el 93 % de la cuota de 5 horas, equivalente a unos 15 puntos por ventana completa. [Experimento de la cuota](EXPERIMENTO_CUOTA.md).
4. **T35, escalera de dibujo.** ¿Apruebas el orden y los exámenes propuestos, empezando por árbol y flor? [Propuesta de currículo](../../../investigacion/14_trazo_natural/escalera/propuesta_curriculo.md) · [Giro del árbol](../escalon_3_organico/arbol_piloto/vuelta.mp4) · [Hoja de construcción](../escalon_3_organico/arbol_piloto/construccion.png).

- (2026-12-02) **T38, árbol y flor.** Abre el giro del árbol y las dos caras de la flor. ¿Te sirve este nivel de detalle para una escena del escalón 3, o quieres definir más los grupos de hojas y las líneas de los pétalos? [Giro del árbol](../escalon_3_organico/arbol_linea_limpia/giro_1080p.mp4) · [Hoja de la flor](../escalon_3_organico/flor_radial/hoja_vistas.png) · [Giro de la flor](../escalon_3_organico/flor_radial/giro_1080p.mp4).

- (2026-12-02) **T41 · Volumen en línea.** Abre la [hoja de antes y después](../nivel_8_linea_limpia/volumen/antes_y_despues.png) y el [video](../nivel_8_linea_limpia/volumen/refrigerador_en_linea.mp4). ¿Te funcionan el borde de la taza, la proporción del grifo y la lectura del interior?

## Cámara y montaje

- (2026-12-03) **T44 · La calle y el balón.** ¿Se entiende el descenso de la guarnición y te convence lo sutil del segundo rebote a pantalla completa? [Video](../nivel_10_escenas/calle_balon/calle_balon.mp4) · [Imagen](../nivel_10_escenas/calle_balon/calle.png) · [24 vistas del bote](../catalogo_objetos/bote_basura/hoja_vistas.png).

- (2026-12-02) **T43 · Cocina, baño y recámara en línea v2.** ¿El grifo se ve proporcionado en el plano nuevo y el peso de línea basta para que los muebles de la recámara se lean apoyados? [Comparación de cocina](../nivel_9_fondos/cocina/linea_v2/antes_y_despues.png) · [Comparación de baño](../nivel_9_fondos/bano/linea_v2/antes_y_despues.png) · [Video de recámara](../nivel_9_fondos/recamara/recamara.mp4).

- (2026-12-02) **T37, cocina.** Abre el plano de cocina. ¿El plano general deja leer el lugar y los dos servicios, o hace falta una toma corta más cerca de los cubiertos y la tarja? [Imagen](../nivel_9_fondos/cocina/cocina.png) · [Video](../nivel_9_fondos/cocina/cocina.mp4).

- (2026-12-01) **T34, la taza en tres planos.** ¿El corte al detalle ayuda a sentir el golpe o prefieres ver un poco más de la caída antes del cambio? [Video en color](../nivel_7_cine/taza_tres_planos/taza_tres_planos.mp4) · [Guion gráfico](../nivel_7_cine/taza_tres_planos/guion_grafico.png) · [Tira](../nivel_7_cine/taza_tres_planos/tira.png).

## Contacto entre objetos

- (2026-12-02) **T40, la taza que se desliza hasta el plato.** ¿Se lee cómo sube por el bisel y frena, o te ayudaría una toma baja de perfil? [Video](../nivel_10_escenas/taza_plato/taza_plato.mp4) · [Tira](../nivel_10_escenas/taza_plato/tira.png).

- (2026-12-01) **T32, el cepillo tallando.** ¿Se alcanza a leer que las cerdas tardan en cambiar de inclinación y se enderezan al levantar el cepillo? [Video](../nivel_5_movimiento/interacciones/cepillo_fijo.mp4) · [Tira ampliada](../nivel_5_movimiento/interacciones/tira.png) · [24 vistas del catálogo](../catalogo_objetos/cepillo/hoja_vistas.png).

## Dibujos para revisar del catálogo

- (2026-12-04) **T80 · Útiles escolares.** Abre la [lámina](../catalogo_objetos/lamina_escolar.png) y el [giro de la botella](../catalogo_objetos/botella_agua_pet/vuelta.mp4). ¿Se distingue el PET delgado de la lonchera rígida?

- (2026-12-02) **T31, refrigerador.** Mira la vista con las puertas abiertas. ¿Se distinguen el congelador, el gabinete y sus entrepaños en una toma de cocina? [Vista abierta](../catalogo_objetos/refrigerador/apertura.png) · [Giro](../catalogo_objetos/refrigerador/vuelta.mp4).
- (2026-12-01) **T31, cuarta tanda.** Abre los dos giros. ¿Se reconoce bien el sello aplastado del tubo y el fondo del lavabo, o conviene corregir antes los cortes de tinta del tubo y las ondulaciones de la cubierta? [Tubo de pasta de dientes](../catalogo_objetos/pasta_dientes/vuelta.mp4) · [Lavabo](../catalogo_objetos/lavabo/vuelta.mp4) · [Cuarta tanda del catálogo](../catalogo_objetos/INDICE.md#cuarta-tanda).
- (2026-12-01) **T31, tercera tanda.** Abre el índice y mira los giros de la puerta, la rueda, la alcantarilla y el celular. ¿En cuáles te sirve este trazo para una escena y en cuáles convendría enderezar más los cantos largos? [Tercera tanda](../catalogo_objetos/INDICE.md#tercera-tanda) · [Tira de la puerta](../catalogo_objetos/puerta/tira.png) · [Tira del celular](../catalogo_objetos/celular/tira.png).
- (2026-12-01) **T31, segunda tanda.** ¿Qué variantes te sirven para una escena y en cuáles se te hace demasiado ondulada la línea? [Catálogo](../catalogo_objetos/INDICE.md) · [Vistas de la silla de barrotes](../catalogo_objetos/silla_barrotes/hoja_vistas.png) · [Giro de la taza de té](../catalogo_objetos/taza_te/vuelta.mp4) · [Tira del térmico](../catalogo_objetos/taza_termica/tira.png).
- (2026-12-01) **T31, catálogo de objetos cotidianos.** Abre la primera tanda y mira la taza y los cubiertos. ¿Qué formas de taza y silla usarías para las primeras variantes? [Índice](../catalogo_objetos/INDICE.md) · [Vuelta de la taza](../catalogo_objetos/taza/vuelta.mp4) · [Tira del tenedor](../catalogo_objetos/tenedor/tira.png).

## Dibujos para revisar de la madrugada

- (2026-12-04) **T81 · Tres árboles con la misma ráfaga.** Abre el [video](../escalon_3_organico/arboles_viento/arboles_viento.mp4) y la [tira](../escalon_3_organico/arboles_viento/tira.png). ¿Se distingue el temblor del pino, el vaivén de la copa ancha y el retraso de las puntas del sauce?

- (2026-12-01) **T30, la taza que cae.** ¿El golpe, el rebote y la rodada transmiten el peso que buscas para la taza? [Cámara fija](../nivel_5_movimiento/taza_cae/fija.mp4) · [Cámara con giro](../nivel_5_movimiento/taza_cae/orbita.mp4) · [Tira fija](../nivel_5_movimiento/taza_cae/tira_fija.png).

- (2026-12-01) **T29, tres pelotas.** ¿El ritmo del video te da la sensación de tres pesos distintos? Gemma 4 ordenó correctamente una de cinco hojas. [Video](../nivel_5_movimiento/pesos/tres_pelotas.mp4) · [Hoja de espaciado](../nivel_5_movimiento/pesos/hoja_espaciado.png).

- (2026-12-01) **T29, gráfica.** El vigilante vio un pico puntual de 153,28 W con el tope configurado en 120 W. ¿Quieres que las próximas pruebas de Gemma se hagan solo en CPU? [Registro](../nivel_5_movimiento/pesos/a_ciegas/gpu.csv).

- (2026-12-01) **T11, director v6.** ¿Te parecen naturales el empalme arriba de la pelota y las esquinas más cortas del cubo? [Pelota, antes y después](../nivel_5_movimiento/ajustes_t11/pelota/comparacion.png) · [Cubo, antes y después](../nivel_5_movimiento/ajustes_t11/cubo/comparacion.png) · [Los seis videos](../nivel_5_movimiento/ajustes_t11/RESULTADO.md).

- (2026-12-01) **T28, cubo que rueda.** ¿Se siente el peso cuando se apoya en cada arista y se entiende que la carita vuelve en el mismo lado? [Cámara fija](../nivel_5_movimiento/cubo_rueda/fija.mp4) · [Cámara en órbita](../nivel_5_movimiento/cubo_rueda/orbita.mp4) · [Tira de la toma fija](../nivel_5_movimiento/cubo_rueda/tira_fija.png).

- (2026-12-01) **T11, cubo con el director v5.** ¿Las uniones se sienten continuas cuando sube la cámara y conservan el trazo a mano que buscas? [Video con cámara ascendente](../nivel_4_3d/aristas_cubo/director_v5/cubo_subiendo/vuelta.mp4) · [Comparación de 23 cuadros](../nivel_4_3d/aristas_cubo/continuidad.png).

- (2026-12-01) **T11, aristas del cubo.** La fila de abajo reduce los huecos en las puntas. ¿Se leen mejor las esquinas del 17 y del 6 y conserva el trazo el aspecto a mano que buscas? [Comparación de cinco cuadros](../nivel_4_3d/aristas_cubo/aristas_cubo.png).

- (2026-12-01) **T11, director v4.** ¿Prefieres las esquinas del cubo con menos repasos o conservar más tinta en las uniones? La medida de naturalidad del movimiento pasó de 84,5 a 83,5 sobre 100. [Cubo, antes y después](../nivel_4_3d/version_noche_1dic/cubo/comparacion.png) · [Giros y mediciones](../nivel_4_3d/version_noche_1dic/RESULTADO.md).

- (2026-12-01) **T11, variante de prueba.** En la primera y segunda fila, ¿prefieres cómo quedan las líneas suaves del interior del florero y del vaso con el rescate? [Hoja de antes y después](../nivel_4_3d/respaldo_motor/antes_y_despues.png).

- (2026-12-01) **T21 terminada.** ¿Se distingue dónde se corta la sonrisa cuando el cubo pequeño pasa por delante? [Tira del cubo](../nivel_4_3d/lo_que_no_se_ve/tira.png) · [Recorte de cerca](../nivel_4_3d/lo_que_no_se_ve/tapado_parcial.png).

- (2026-12-01) **T22 terminada.** ¿Con cuál de las dos versiones del contorno de la taza te quedarías? [Las tres vueltas](../nivel_4_3d/objetos_reales/RESULTADO.md) · [Contorno de la taza antes y después](../nivel_4_3d/objetos_reales/taza/antes_despues_repasos.png).

- (2026-12-01) **T24, primera prueba.** ¿La marca de la pelota ayuda a ver que rueda cuando reaparece por el otro lado? [Video con cámara fija](../nivel_4_3d/escena_permanencia/fija/vuelta.mp4).

- (2026-12-01) **T24 terminada.** ¿Se entiende qué objeto queda delante cuando la cámara gira? [Pelota y caja](../nivel_4_3d/escena_permanencia/orbital/vuelta.mp4) · [Mesa, libro y taza](../nivel_4_3d/escena_permanencia/mesa/vuelta.mp4).

- (2026-12-01) **T25 terminada.** ¿Se distingue cuándo se esconden y reaparecen las patas de la silla y las ruedas del carrito? [Videos de la silla, la botella y el carrito](../nivel_4_3d/objetos_reales/t25/RESULTADO.md).

- (2026-12-01) **T26 terminada.** ¿Las líneas tenues ayudan a entender cuándo se ve el fondo del florero y del vaso? [Videos y tiras del florero, el vaso y el foco](../nivel_4_3d/revolucion/RESULTADO.md).

- (2026-12-01) **T23 terminada.** ¿Te parecen suficientemente claras las uniones entre tapas y páginas del libro? [Contornos antes y después](../nivel_4_3d/contorno_limpio/antes_y_despues.png) · [Videos](../nivel_4_3d/contorno_limpio/RESULTADO.md).

- (2026-12-01) **T11 · Uniones.** ¿Con el trazo más fino se leen mejor las uniones del libro y la silla, y se distingue aún el aro lejano del carrito? [Uniones antes y después](../nivel_4_3d/uniones/antes_y_despues.png) · [Ruedas de costado](../nivel_4_3d/uniones/ruedas_de_costado.png).

- (2026-12-01) **T18 terminada.** ¿Los trazos tenues te ayudan a leer el volumen durante el giro o te distraen donde se junta el techo con los muros? [Video de la casita](../nivel_4_3d/vistas_nuevas/casita_girando.mp4).

- (2026-12-01) **T17 cerrada [!].** ¿Se distingue qué queda delante y qué queda detrás durante el giro, sobre todo en la pirámide? [Hoja y giros de los tres sólidos](../nivel_4_3d/solidos/RESULTADO.md).

- (2026-12-01) **T16 cerrada [!].** Si retomamos la pelota, ¿qué quieres resolver primero, reducir los repasos del borde o distinguir mejor la mitad delantera de la cruz? [Medición del borde](../nivel_4_3d/pelota/examen_intento3/longitud_del_borde.png) · [Tira de la pelota](../nivel_4_3d/pelota/examen_intento2/tira_pelota.png).

- **T26 · Respaldo del motor.** En el florero, el vaso y el foco, el motor hizo cerca del 15 % de los trazos. ¿Priorizamos que la mano aprenda a resolver esos fragmentos cortos en la siguiente ronda? [Resultados de T26](../nivel_4_3d/revolucion/RESULTADO.md).

---

# Historial de vueltas anteriores

Algunas preguntas de esta parte se escribieron antes de los giros y las pruebas de la madrugada.

## 1. Decisiones de vueltas anteriores

- (19:41) **T16, intento 2.** Abre `proyectos/02_trazo_natural/nivel_4_3d/pelota/examen_intento2/pelota_volteando.gif`. ¿Se entiende cuándo la pelota mira a la izquierda y cuándo a la derecha? Para juzgar solo la línea, abre `comparacion_visual/hoja_a_ciegas.png` en esa misma carpeta y después `comparacion_visual/con_contexto.png`.

- (19:15) **¿Qué tanto debe mandar el juez?** En los niveles 1, 2 y 3, las medidas (91–95 de 100) y mi ojo a ciegas (6 a 14 de 24, cerca del azar) ya no distinguen a la mano de la persona, pero el juez sí (68–75 %), sobre todo por cómo grabó los trazos el aparato. ¿Das esos niveles por buenos con tu ojo, o seguimos atacando al juez (T11)? Abre `proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento4/hoja_a_ciegas.png` y adivina antes de ver `hoja_rotulada.png`.
- (19:15) **El 3D es lo que pediste: ¿seguimos por ahí?** Abre `proyectos/02_trazo_natural/nivel_4_3d/pelota/pelota_volteando.gif`. La propuesta es corregir la pelota (intento 2), seguir con cilindro, cono y pirámide (T17) y luego **vistas que nunca practicó** (T18), antes de volver a la cabeza (T19).
- (19:15) **T16, la pelota que voltea (intento 1):** abre `proyectos/02_trazo_natural/nivel_4_3d/pelota/pelota_volteando.gif` y `tira_pelota.png`. La IA ya construye la pelota y la gira: cada cuadro es un dibujo nuevo hecho desde la cruz girada, sin calcar. Hay dos fallas a la vista: las elipses hacen esquinas y la silueta sale "peluda". Además, la cruz se dibuja entera, por delante y por detrás, y por eso no se nota hacia dónde mira la pelota. ¿Marcamos más la mitad de enfrente de la cruz, como en Loomis, y dejamos la de atrás muy suave o sin dibujar?
- (18:56) **T15 terminó en [!] después de 4 intentos:** abre `proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/examen_intento4/examen_hoja_mano.png` y su `RESULTADO.md`. La forma, la perspectiva y la naturalidad salen como las de un diseñador, pero un juez entrenado la reconoce en el 87 % de los trazos. La mano pone ~17 puntos por trazo y el diseñador 42, y eso no cambió ni aprendiendo desde cero. ¿Seguimos con la pelota (T16) con esta mano, como hace el bucle, o prefieres atacar antes ese muestreo (idea: *scheduled sampling*)?
- (18:20) **T15 intento 3, la hoja a ciegas no es justa por el contenido:** abre `proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/examen_intento3/hoja_rotulada.png`. La mano dibuja una sola elipse o caja, y los diseñadores, objetos complicados (cafeteras, ratones). Así se distinguen sin mirar el trazo. ¿Cambiamos la prueba 5 para comparar solo trazos sueltos, o la dejamos para cuando la mano dibuje objetos (T18)? Mientras, el criterio no se toca.
- (15:58) **T12 cerrada en [!], pero la mano ya no se descarrila.** Abre `proyectos/02_trazo_natural/nivel_2_figuras/descarrilados/v12_figuras_examen.png` y compárala con `v8_figuras_examen.png`. La mano v12 pasó de 33–45 figuras descarriladas de 500 a 0, y en rasgos de más de 100 a 1–2. A cambio, la naturalidad de las figuras baja 0,3 puntos (91,2 contra 91,5); por puro azar, la misma mano ya se mueve 1 punto. ¿Das por buena la v12 como mano oficial? Mientras decides, se usa la v12 con el parche de 4 px de respaldo.
- Dentro del bucle, el comando `codex` pide aprobación y Claude no lo pudo usar (la búsqueda de T01 la hizo Claude). ¿Quieres permitirlo para las próximas noches?

## 2. La gráfica y la PC (seguridad)

- (17:40) **Contestado por el usuario:** puso el tope de la tarjeta con `nvidia-smi -pl 120` (comprobado: 120 W). El bucle ya puede volver a entrenar en la GPU. Si la PC se reinicia el tope se borra; el vigilante lo revisa y no entrena sin él (código 7).
- (18:20) **La gráfica pasa el tope:** con `nvidia-smi -pl 120` puesto, el vigilante registró picos de 152–174 W en las 4 corridas de la mano v14 (`proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/cpu_entreno_v14_c*.csv`); las muestras cada 30 s dieron ≤ 128 W, y la temperatura, 68–71 °C. Además, el script que debía dejar el entrenamiento solo en el procesador (`nivel_2_figuras/cpu.py`) no lo logra cuando va por el vigilante. ¿Te parece bien así o prefieres bajar el tope a 100 W?
  - (19:15, nota de Claude) No se puede bajar a 100 W: el mínimo que acepta la tarjeta es 117,5 W (bitácora, 17:35). Lo que queda son lotes más chicos o entrenar en el procesador.
- (16:38) **IMPORTANTE, la gráfica:** las dos corridas de 5 min de la mano v13 (T15) se quedaron en 70–72 °C y casi siempre debajo de 120 W, pero el registro marca **picos de 215–216 W** (`proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/gpu_entreno_v13.csv` y `_c2.csv`); la prueba de las 11:30 había dado 139 W. El freno reparte pausas, pero no corta los picos. La forma segura sería ponerle un tope de watts a la tarjeta con `nvidia-smi -pl 120` desde una terminal de administrador (no lo hice: cambia la configuración de la PC). ¿Lo pones tú, o prefieres que no se entrene más en la gráfica? Mientras, el bucle no hará más corridas en esta vuelta. *(Ya resuelto: el usuario puso el tope a las 17:35.)*
- (13:06) GPU: con el freno, las corridas de la mano todavía tienen picos instantáneos de 194–203 W (promedio controlado, máx. 72 °C). ¿Bajamos el lote o el tope si la fuente sigue siendo sospechosa? Ver `proyectos/02_trazo_natural/nivel_3_rasgos/gpu_entreno_v8_c*.csv`.
- **Gráfica:** entrenando la mano en modo suave, la tarjeta tuvo picos instantáneos de 183 y 196 W (las lecturas de cada 30 s andan en 65–148 W; máx. 71 °C). La prueba del modo suave dio 139 W porque era un trabajo más ligero. ¿Quieres un tope más bajo para la mano (por ejemplo, lotes más chicos), o así está bien? Dibujar y evaluar ya van en el procesador (`nivel_2_figuras/cpu.py`).
- **La tarjeta se calienta rápido:** con un modelo diminuto subió de 44 °C a 76 °C en 1 minuto (200 W). El vigilante ahora pausa el entrenamiento a 80 °C y lo reanuda a 75 °C. ¿Prefieres un límite más bajo? (Opcional y con permiso de administrador: bajar el consumo máximo con `nvidia-smi -pl 150`. No lo hice.) *(Después se pasó al modo suave y al tope de 120 W.)*
- Quedó un proceso "cascarón" (PID 4728) de una prueba cortada: ya no corre, pero el controlador de la tarjeta no le suelta ~300 MiB. Se quita al reiniciar; no estorba.

## 3. Nivel 4: dibujar en 3D (lo nuevo, desde las 14:20)

- (14:20) **Cambio de rumbo pedido por el usuario:** de 14:20 en adelante el bucle va con T12 (que la mano no se descarrile) y luego el nivel 4 (dibujar en 3D sobre el papel: elipse, caja, pelota con cruz, cilindro, cono, pirámide y vistas inventadas). La licencia de OpenSketch (`proyectos/02_trazo_natural/datos/opensketch/LEEME.md`) no está escrita en su página: se usa solo para medir y entrenar.
- (16:15) **T14, la IA ya construye en 3D:** abre `proyectos/02_trazo_natural/nivel_4_3d/hoja_figuras_3d_mano.png`, con caja, pelota, cilindro, cono y pirámide en 3 vistas calculadas, sin calcos, y `tira_caja.png` (primero el andamio suave, luego el contorno firme). ¿Te gusta el estilo de construcción en azul claro bajo el contorno negro, o prefieres que la construcción se vea en el mismo lápiz y solo más tenue?
- (16:27) **T13, cómo dibujan los diseñadores en 3D:** abre `investigacion/14_trazo_natural/perspectiva/curriculo_3d.md` (el orden de los ejercicios) y `habitos_opensketch.md` (lo medido). Al final de `curriculo_3d.md` hay una pregunta: Drawabox pide trazar cada línea una sola vez, pero los diseñadores repasan mucho. ¿Quieres repasos solo en el contorno?
- (16:38) **T15, la mano de diseñador:** abre `proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/desarrollo_hoja_mano_v13.png` (8 elipses y 8 cajas de 1 y 2 puntos de fuga). La mano v13 aprendió de bocetos de diseñadores (OpenSketch) que el trazo arranca lento y **termina rápido, levantando el lápiz en movimiento**, al revés de los garabatos de Quick, Draw!. Naturalidad contra diseñadores: 65 → 87 (un diseñador saca 86). Todavía es desarrollo: el examen va en la próxima vuelta. ¿Se ve como boceto de una persona?
- (17:10) **T15, examen de la elipse y la caja (intento 1):** abre `proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/hoja_a_ciegas.png` (12 de la mano y 12 recortes de diseñadores; la clave está en `clave.json`) y `examen_hoja_mano.png`. La forma y la perspectiva salen casi exactas (0,31 % de error, aristas a 0,3° de su punto de fuga) y la naturalidad da 87,5 (un diseñador saca 85,9). Pero un juez entrenado 5 min en el procesador (sin la gráfica) la reconoce en el 81,4 % (meta ≤ 60 %), y yo distinguí los 24: la construcción de la mano va demasiado ordenada, con las vueltas de la elipse pegadas, de 5 a 8 veces más apretadas que las de un diseñador. ¿Quieres la construcción así de suelta y visible, como en los bocetos de diseñador, o más discreta?
- T15 intento 2: abre `proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/examen_intento2/examen_hoja_mano.png`. La construcción ya se ve suelta, como un boceto. ¿Te gusta así, o la quieres más suelta todavía? El juez y la hoja a ciegas siguen fallando: la mano da una sola pasada limpia, y los diseñadores repasan varias veces.

## 4. Los descarrilados (T12)

- T12, intento 1. Abre `proyectos/02_trazo_natural/nivel_2_figuras/descarrilados/hoja_sin_descarrilar.png`. ¿Qué huecos de la fila de hexágonos te parecen un cierre natural a mano y cuáles quisieras que corrigiera el planeador?
- (14:17) T12, intento 2. Abre `proyectos/02_trazo_natural/nivel_2_figuras/descarrilados/v10_figuras_examen.png`. En la octava figura de la fila de hexágonos, la guía gris deja casi todo un lado abierto. ¿Quieres que el planeador descarte guías con huecos de ese tamaño?
- T12, intento 3. Abre `proyectos/02_trazo_natural/nivel_2_figuras/descarrilados/ritmo_triangulo_intento3.png`. Al mirar el lápiz acercarse a las esquinas, ¿cuál de los dos ritmos de la mano se parece más al gesto que buscas?

## 5. Niveles 1 a 3 (la mano, las figuras y los rasgos)

- **T06 quedó en [!] tras 4 intentos.** Abre `proyectos/02_trazo_natural/nivel_1_mano/examen_intento4/hoja_a_ciegas.png` (luego `hoja_rotulada.png` y `RESULTADO.md`). Con la mano v4, Claude acertó 12/24 (azar) y la naturalidad dio 94/100, pero el juez reentrenado aún acierta 74,7 % (meta ≤ 60 %), sobre todo porque la mano casi nunca se queda quieta en el último punto. ¿Das el nivel 1 por bueno o quieres otra ronda (T11)?
- **T07 quedó en [!] tras 4 intentos.** Abre `proyectos/02_trazo_natural/nivel_2_figuras/examen_intento4/hoja_a_ciegas.png` (luego `clave.json` y `RESULTADO.md`). Encontramos y arreglamos un error nuestro: el ruido al preparar los datos le impedía a la mano "quedarse quieta" al final del trazo (mano v7: 36 % contra 31 % de la persona). Mejoró en todo, pero el juez reentrenado sigue en 69 % (meta ≤ 60 %; en el círculo ya pasa, 58 %). Claude acertó 6/24 a ciegas porque la persona tiembla MÁS que la mano. ¿Das el nivel 2 por bueno o quieres otra ronda (T11) sobre el temblor y las puntas de la estrella?
- (13:28) **El nivel 3 (T08) quedó en [!] tras 4 intentos**, pero con un descubrimiento: Quick, Draw! no guarda un punto nuevo hasta que la punta avanzó unos 5 píxeles, y nuestra mano los guardaba todos. Si la mano se graba igual, el juez baja de 74 % a 68 % (meta 60 %). Abre `proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento4/hoja_a_ciegas.png` (respuestas en `hoja_rotulada.png` y `RESULTADO.md`). ¿Das el nivel 3 por bueno? ¿Repetimos los niveles 1 y 2 con esta grabación (T11)?
- `proyectos/02_trazo_natural/nivel_1_mano/examen_intento3/RESULTADO.md`: descubrimos que en Quick, Draw! la pantalla anota un punto cuando el dedo se mueve, no a reloj fijo. Para engañar al juez, la mano tendría que imitar ese aparato además de la mano humana. ¿Te importa ese detalle de la pantalla, o prefieres que la meta mida solo la forma y la velocidad del trazo?
- `proyectos/02_trazo_natural/nivel_1_mano/examen_intento2/hoja_a_ciegas.png` (y luego `hoja_rotulada.png`): con la mano v2 la naturalidad subió a 93/100 y Claude solo acertó 14 de 24 a ciegas, pero el juez la sigue reconociendo (87,5 %). ¿Tú las distingues? Si tu ojo ya no puede, ¿quieres que la meta del juez (≤ 60 %) pese menos que tu ojo?
- Abre `proyectos/02_trazo_natural/nivel_1_mano/examen/hoja_a_ciegas.png` antes de la rotulada. ¿En qué casillas te parece que la mano arranca o se detiene de forma poco natural? El examen y el diagnóstico están en `RESULTADO.md`.
- Abre primero `proyectos/02_trazo_natural/nivel_1_mano/hoja_a_ciegas_previa.png` y mira la clave después. En `hoja_5_repeticiones.png`, ¿qué variaciones en la misma curva te parecen de una mano real y cuáles ya deforman demasiado el dibujo?
- **Nivel 2 (figuras), T07:** abre `proyectos/02_trazo_natural/nivel_2_figuras/examen/hoja_a_ciegas.png` (luego `hoja_rotulada.png` y `RESULTADO.md`). Planeador + mano v5: naturalidad 90,8/100, forma casi exacta, Claude 12/24 a ciegas (azar), pero el juez aún acierta 69,6 % (meta ≤ 60 %). ¿Tú distingues cuáles son de la máquina? (Las 3 y 16 son la máquina "descarrilada" y parecen niño descuidado.)
- **Nivel 3 (rasgos), T08 intento 1:** abre `proyectos/02_trazo_natural/nivel_3_rasgos/hoja_mano.png` junto a `hoja_humanos.png` (y `RESULTADO.md`). La guía sale de un dibujo humano vuelto "perfecto", con el orden y las pausas de esa persona. ¿Te parece bien esa forma de dar la guía? El juez acierta 74,5 %: la mano va demasiado rápido en los rasgos (nunca los había visto).
- (13:06) Nivel 3, intento 2: abre `proyectos/02_trazo_natural/nivel_3_rasgos/examen_intento2/hoja_a_ciegas.png` (clave en `hoja_rotulada.png`). La mano ya va a la velocidad humana y tiembla más natural, pero el juez la sigue reconociendo (74 %). ¿A tu ojo se distinguen?

## 6. El puente (T09, pausado por el cambio de rumbo)

- T09 puente: abre `proyectos/02_trazo_natural/puente_anime/v2/cara_tira.png` (ahora la cara se dibuja POR PARTES con tus etiquetas). ¿Te parece bien el orden contorno → ojos → cejas → nariz → boca → pelo → oreja → cuello → mejillas, o lo medimos en timelapses de YouTube (encargo a Codex; necesita descargar videos, por eso no se hizo de noche)?
- T09 (el puente): abre `proyectos/02_trazo_natural/puente_anime/antes_y_despues.png` y `cara_mano.gif`. La mano duplica la naturalidad de la cara de U01 (39 → 74–83) sin cambiarle la forma. ¿Te gusta cómo se ve el proceso de dibujo? ¿Prefieres que el orden sea por partes (pelo, cara, ojos…) aunque no tengamos fuente para eso?
- (13:57) **El puente (T09), primer paso:** abre `proyectos/02_trazo_natural/puente_anime/ojo_guia_contra_mano.png` y `ojo_hoja.png` (notas en `NOTAS.md`). La mano dibuja nuestro ojo sin cambiarle la forma (0,3 px de diferencia), pero el ojo calcado viene en 27 pedazos. ¿Te parece bien que el siguiente paso una esos pedazos en trazos largos, como los haría una persona, antes de humanizarlos?

## 7. La base (investigación, datos y forma de calificar)

- `proyectos/02_trazo_natural/nivel_0_datos/lado_a_lado_velocidad.png` y `linea_base.md`: nuestros trazos de antes sacan ~35/100 de naturalidad y los humanos 93–98; lo que más delata es la velocidad pareja. ¿Te convence esta forma de calificar (promedio de 12 rasgos) como meta de los exámenes (≥ 80)?
- `proyectos/02_trazo_natural/juez/hoja_ejemplos_juez.png` y `juez/NOTAS.md`: el juez distingue humano de máquina en el 99 % de los casos, incluso en categorías que nunca vio (10 min en la GPU, máximo 74 °C). ¿Te parece bien que este juez, reentrenado contra la mano, sea el examen de naturalidad (aprobar = que acierte 60 % o menos)?
- `proyectos/02_trazo_natural/nivel_0_datos/hoja_40_trazos_humanos_velocidad.png` y `NOTAS.md`: así se mueve la mano humana (frena en las esquinas a ~13 % de su velocidad, el 84 % de los círculos va contra el reloj y empieza arriba, cierra con un hueco de ~9 %). ¿Se parece a como dibujas tú?
- `investigacion/14_trazo_natural/curriculo_propuesto.md`: ¿te parece bien el orden de los 4 niveles (rectas y curvas → figuras → rasgos → anime)? Dejé fuera el "punto" y el sombreado.

- (2026-12-01) **T27, pelota que rebota.** ¿El aplastamiento de B hace más claro el golpe con la cámara fija? [Video A](../nivel_5_movimiento/pelota_rebota/fija_A.mp4) · [Video B](../nivel_5_movimiento/pelota_rebota/fija_B.mp4) · [Hoja de espaciado](../nivel_5_movimiento/pelota_rebota/hoja_espaciado.png).

- (2026-12-01) **T33, primera prueba de color.** Abre la taza y el cubo. ¿Te funciona el contraste de base, sombra y brillo? ¿Prefieres un borde de sombra menos recto y que el relleno quede más pegado a la tinta? [Vuelta de la taza](../nivel_6_color/taza/vuelta.mp4) · [Comparación de capas](../nivel_6_color/taza/capas.png) · [Vuelta del cubo](../nivel_6_color/cubo/vuelta.mp4).

- (2026-12-02) **T36 · Línea limpia.** Abre la [comparación del lavabo](../nivel_8_linea_limpia/lavabo/boceto_y_linea.png) y el [detalle de la boquilla y la rejilla](../nivel_8_linea_limpia/lavabo/detalle.png). ¿Te funciona esa diferencia de grosor entre el contorno y los detalles pequeños?
- (2026-12-02) **T37 · Primer baño.** Abre la [imagen](../nivel_9_fondos/bano/bano.png) y el [plano con movimiento](../nivel_9_fondos/bano/bano.mp4). ¿Te sirve el nivel de detalle del mueble y del fondo para acompañar el lavabo?

- (2026-12-02) **T38 · Planta en línea limpia.** Abre el [detalle a 1080p](../escalon_3_organico/planta_linea_limpia/detalle_1080p.png) al tamaño original y el [giro](../escalon_3_organico/planta_linea_limpia/giro_1080p.mp4). ¿Te sirve este nivel de detalle en la hoja y el plano general para llevar la planta a una habitación?

- (2026-12-02) **Pulido de T36 y T37.** Ve el [detalle del caño](../nivel_8_linea_limpia/lavabo/pulido/detalle.png) y el [baño panorámico](../nivel_9_fondos/bano/panoramico/bano.mp4). ¿Qué nivel de detalle quieres conservar en los planos generales de la cocina?

- **T38, referencia humana.** En la hoja mezclada se reconocen los diez bordes del ficus por su cierre, inclinación y forma repetida. ¿Te sirve una sesión humana con las mismas vistas de árbol, flor y ficus para comparar el movimiento y el detalle fino? [Hoja mezclada](../escalon_3_organico/referencia_humana/hoja_a_ciegas.png) · [Resultado](../escalon_3_organico/referencia_humana/RESULTADO.md).

- **T39, primera escena de cocina.** ¿Te funciona el paso de la puerta abriéndose al detalle de la taza, o prefieres que la próxima escena muestre el contacto entre dos objetos en el mismo plano? [Video de 3,5 s](../nivel_10_escenas/cocina_refri/cocina_refri.mp4) · [Guion gráfico](../nivel_10_escenas/cocina_refri/guion_grafico.png).

- (2026-12-03) **T45 · Materiales y peso.** Abre la [cama comparada](../nivel_11_materiales/cama_antes_y_despues.png), el [muestrario](../nivel_11_materiales/materiales.png) y el [video de la recámara](../nivel_11_materiales/recamara.mp4). ¿Ya se entiende cómo cae la cobija y cuáles de las cuatro cajas se distinguen sólo por sus líneas?

- (2026-12-03) **T46 · Telas en los lugares.** Abre el [baño](../nivel_11_materiales/lugares/bano/antes_y_despues.png), la [cocina](../nivel_11_materiales/lugares/cocina/antes_y_despues.png), la [recámara](../nivel_11_materiales/lugares/recamara/antes_y_despues.png) y el [metal comparado](../nivel_11_materiales/lugares/metal_antes_y_despues.png). ¿Se siente el peso de las telas y qué material te cuesta más reconocer por la línea?

- (2026-12-03) **T47, peso en movimiento.** Abre los tres videos. ¿La almohada ya se ve blanda al tocar el colchón y se siente distinto el peso del libro y de la hoja? [Videos, tiras y medidas](../nivel_12_peso_en_movimiento/RESULTADO.md).
- (2026-12-03) **T47, caja de metal.** Gemma 4 leyó «vidrio» en el intento con la pestaña doblada. ¿Te parece metal en la comparación? [Abrir comparación](../nivel_12_peso_en_movimiento/metal/antes_y_despues.png).
- (2026-12-03) **T48, muestrario 2.** ¿Qué materiales reconoces por sus líneas y cuáles todavía requieren rótulo, en particular el concreto y la cerámica? [Abrir lámina](../nivel_11_materiales/muestrario_2/muestrario_2.png).

- **T49 · Distintos tipos de tela.** ¿Cuáles reconoces por el dobladillo y los pliegues? ¿Se distingue el satén del algodón? [Lámina de las cinco telas](../nivel_11_materiales/telas_2/cinco_telas.png) · [Felpa en el baño](../nivel_11_materiales/telas_2/felpa_bano.png).

- **T52 · Interacciones.** Abre la [cama](../nivel_13_interacciones/cama/tira.png), el [cajón](../nivel_13_interacciones/cajon/cajon.mp4) y el [mantel](../nivel_13_interacciones/mantel/mantel.mp4). ¿La cobija y el colchón ceden de manera distinta con el libro y el celular, y se entiende el empuje del respaldo?

- **T53 · Agua y vapor.** Abre los videos del [grifo que llena el vaso](../nivel_14_efectos/agua/agua.mp4) y de la [taza caliente](../nivel_14_efectos/vapor/vapor.mp4). ¿Se distingue la subida del agua, y te parecen naturales las volutas dibujadas con pocas líneas?
- **T56 · Vela.** Abre el [video](../nivel_14_efectos/vela/vela.mp4) y la [tira](../nivel_14_efectos/vela/tira.png). ¿La inclinación de la llama y el hilo de humo se leen bien solo con línea?
- **T57 · Tarde de lluvia.** Abre el [corto](../nivel_15_corto/tarde_de_lluvia/tarde_de_lluvia.mp4) y el [guion gráfico](../nivel_15_corto/tarde_de_lluvia/guion_grafico.png). ¿Los cortes de la calle a la recámara y a la cocina se sienten parte de la misma tarde?

- **T58 · Corte pulido.** ¿Se entienden mejor los hilos y queda más natural la entrada a la recámara con el corte breve? [Comparación de ritmo](../nivel_15_corto/tarde_de_lluvia/pulido/comparacion_de_ritmo.mp4).
- **T59 · Plantas.** ¿Se siente el peso en las ramas del árbol y en el pétalo? [Árbol con viento](../escalon_3_organico/peso/arbol.mp4) · [Margarita con lluvia](../escalon_3_organico/peso/margarita.mp4).
- **T60 · Estudio del perro.** ¿Qué cuerpo prefieres para el primer ejercicio, mediano, bajo y alargado o alto y ligero? [Hoja de construcción](../../../investigacion/14_trazo_natural/perro/construccion_perro.png) · [Propuesta](../../../investigacion/14_trazo_natural/perro/PROPUESTA.md).

- **T61 · La sala.** Abre [el video](../nivel_13_interacciones/sala/sala_interacciones.mp4) y [la vista completa](../nivel_9_fondos/sala/sala.png). ¿Se siente blando el cojín con el libro encima y se entiende qué pata arruga la alfombra?

- **T62 · Plástico, vidrio y metal.** Abre [el video](../nivel_12_peso_en_movimiento/tres_vasos/tres_vasos.mp4) y [la tira](../nivel_12_peso_en_movimiento/tres_vasos/tira.png). ¿Se distinguen los tres materiales por cómo rebotan, ruedan o se rompen?

- **T63 · Periódico.** ¿Se siente más rígido que la hoja suelta de T47 y más ligero que el balón? [Video](../nivel_12_peso_en_movimiento/periodico/periodico.mp4) · [Tira](../nivel_12_peso_en_movimiento/periodico/tira.png).

- **T64 · Mañana de viento en el parque.** Abre el [corto](../nivel_15_corto/manana_de_viento/manana_de_viento.mp4) y la [tira de la margarita](../nivel_15_corto/manana_de_viento/tira_05_margarita.png). ¿Se sigue la hoja de un plano a otro y se entiende dónde queda cuando pasa el viento?
- **T65 · Reflejos.** Abre la [comparación](../nivel_11_materiales/reflejos/antes_y_despues.png) y el [charco en movimiento](../nivel_11_materiales/reflejos/charco.mp4). ¿Se lee el reflejo de cada superficie, incluido el de la ventana que quedó más tenue?
- **T66 · Revisión de la tarde.** Abre el [índice de láminas](../revision_2026-12-03_tarde/LEEME.md). ¿Qué prueba quieres pulir primero? La propuesta del perro sigue disponible para decidir el tipo de cuerpo.

- **T67 · Guías de sombra sin color.** Abre la [comparación de la taza, silla y sala](../nivel_8_linea_limpia/sombras/antes_y_despues.png). ¿Se distingue bien la guía gris de la línea principal, sobre todo en la alfombra?

- **T68 · Reacción en cadena en la cocina.** Abre el [corto](../nivel_15_corto/reaccion_en_cadena/reaccion_en_cadena.mp4) y la [tira del vuelco](../nivel_15_corto/reaccion_en_cadena/tira_vuelco.png). ¿Se entiende que la silla empuja el vaso y se siente la diferencia de peso?

- **T69 · Cartón, mimbre y cuero.** Abre la [lámina](../nivel_11_materiales/muestrario_3/antes_y_despues.png). ¿Se distinguen los materiales por cómo cede la caja, se entrelaza la canasta y se dobla la bolsa?

- **T70 · Línea contra dibujos humanos.** Abre la [lámina de la taza, la silla y la sala](../nivel_8_linea_limpia/contra_humanos/antes_y_despues.png). ¿La diferencia de grosor se siente más natural en el asa, las patas de la silla y el sofá?

- **T71 · El salón de clases.** Abre el [fondo](../nivel_9_fondos/salon/salon.png) y el [video del borrador](../nivel_14_efectos/gis/borrador_gis.mp4). ¿Se lee el polvo como gis en el golpe?

- **T72 · Tren de paso.** Abre el [video](../nivel_10_escenas/estacion/estacion.mp4) y la [tira](../nivel_10_escenas/estacion/tira.png). ¿Se siente la velocidad del vagón y se entiende que su ráfaga levanta el periódico?

- **T74 · La tiendita.** Abre la [lámina de vidrio](../nivel_10_escenas/tiendita/vidrio.png) y el [video de la lata](../nivel_10_escenas/tiendita/lata.mp4). ¿El doble canto y los reflejos hacen que se lea la puerta de vidrio? ¿Se distingue el frenado contra el mostrador?

- **T75 · El tendedero.** Abre el [video](../nivel_12_peso_en_movimiento/tendedero/tendedero.mp4) y la [tira](../nivel_12_peso_en_movimiento/tendedero/tira.png). ¿Se distingue el peso por cómo ondea la sábana, cuánto tarda la toalla en volver y cómo se abre el bajo de la camisa?

- **T76 · La regadera.** Abre el [video](../escalon_3_organico/regadera/regadera.mp4) y la [tira](../escalon_3_organico/regadera/tira.png). ¿Se siente el peso de las gotas en el pétalo y la hoja, y se reconoce la tierra mojada y el agua en el plato?


- **T77 · Esquinas.** Abre la [lámina de comparación](../nivel_8_linea_limpia/contra_humanos/esquinas/antes_y_despues.png). ¿Le dan naturalidad los remates de la pata de la silla y el borde de la alfombra?


- **T78 · El pupitre.** Abre el [video](../nivel_12_peso_en_movimiento/pupitre/pupitre.mp4) y la [tira](../nivel_12_peso_en_movimiento/pupitre/tira.png). ¿Se percibe la diferencia de peso entre el libro que golpea, el cuaderno que se abre y las hojas que planean?

- **T79 · Regreso de la escuela.** Abre el [corto ligero](../nivel_15_corto/regreso_de_la_escuela/regreso_de_la_escuela_ligero.mp4) y el [guion gráfico](../nivel_15_corto/regreso_de_la_escuela/guion_grafico.png). ¿Se entiende el recorrido entre el salón y la casa, y funciona la pausa del tendedero como cierre?

- **T82 · La lluvia y los materiales.** Abre el [video](../nivel_13_interacciones/lluvia_materiales/lluvia_materiales.mp4) y la [tira](../nivel_13_interacciones/lluvia_materiales/tira.png). ¿Se distingue cómo la toalla se queda con el agua, la madera la suelta por el canto y el vidrio conserva el rastro?


- **T86 · Hojas de diseño para estudiar objetos.** Si el medidor necesita vistas más despejadas, ¿qué libro prefieres considerar primero? [Títulos, precios e ISBN](../../../investigacion/17_referencias_anime/para_comprar.md) · [Fuentes de permiso pendiente](../../../investigacion/17_referencias_anime/pendientes_para_el_usuario.md).

- **T88 · Encaje v1.** Abre la silla de Kiki y la de Arrietty en el informe. ¿Qué parte de nuestra silla convendría ajustar primero cuando llegue la v2? [Láminas y resultados](../estudio_referencias/medidor_v1/RESULTADO.md).
- **T11 · Separación de los puntos.** La acumulación de puntos se desplazó de cerca de 1 px hacia 2 px. ¿Se aprecia alguna diferencia en los contornos del círculo y la estrella? [Comparación](../prueba_coste_cuadratico_2px/comparacion.png) · [Reparto de los pasos](../prueba_coste_cuadratico_2px/franjas.png).
