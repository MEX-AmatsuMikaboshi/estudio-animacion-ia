# T09 · El puente: la cara de U01 dibujada por la mano (resultado, 2026-11-28 13:58, Claude)

**Estado: PROPUESTA, esperando revisión externa** (`examen/pedir_revision.json`, revisor "auto"). Nada aprobado.

## Qué se hizo (en sencillo)
Tomamos el line art de U01 (el calco v4.1) y lo dibujamos **otra vez, trazo por trazo, con la mano v8 c3**, que
aprendió el movimiento de la gente en Quick, Draw!. La forma casi no cambia: lo que gana es el **tiempo** (cada trazo
arranca lento, acelera y frena, y cada uno distinto), el **orden** y las **pausas**. Todo corre en el procesador
(sin gráfica), en segundos.

Pasos (cada uno con su script y su comando en `NOTAS.md`):
1. `ojo.py`: la mano dibujando un ojo de los nuestros (paso 1).
2. `temblor_u01.py`: cuánto tiembla el line art de U01 y a qué tamaño tiembla igual la mano → **escala = 0,46 × lado
   de la cara, lambda 1, línea por una curva suave** (iguala a U01 en las 4 medidas, 92–114 %).
3. `rearmar.py`: el calco viene en pedazos cortados en cada cruce; se vuelven a pegar los que siguen derecho
   (341 pedazos → 283 trazos; el contorno de la cara y los mechones largos quedan de una pieza; las pecas no se pegan).
4. `orden_cara_qd.py` + `cara.py`: el orden y las pausas se **midieron** en 6 000 caras de Quick, Draw! (el 82 %
   empieza por el trazo más grande; luego de grande a chico y de arriba abajo, poquito: Spearman −0,20 y +0,20; la
   pausa crece con el salto: 320 ms si el siguiente trazo está cerca, 620 ms si está lejos). Nuestro orden da −0,17 y
   +0,21. La mano se revisa: si un trazo se sale más de 4 px de su guía se repite (17 de 158 al primer intento, 0 al
   final).
5. `examen.py`: tres versiones de la misma cara, **en el mismo orden**: como el SVG de hoy, velocidad pareja con
   pausas humanas, y la mano.

## Números [MEDIDO con `examen.py`, `examen/examen.json`]

Naturalidad (0–100; una muestra humana nueva saca 98,7). Dos maneras de medir el tamaño, porque un dibujo de anime no
es un garabato de Quick, Draw!: "cara" = la cara entera vale 1; "mano" = el tamaño al que dibujó la mano vale 1.

| versión | naturalidad (cara) | naturalidad (mano) | juez: cree humano (cara / mano) |
|---|---|---|---|
| SVG de hoy (180 ms por trazo) | 39,1 | 38,7 | 4,6 % / 10,4 % |
| velocidad pareja con pausas humanas | 37,5 | 35,0 | 27,2 % / 22,5 % |
| **la mano v8 c3** | **73,6** | **82,5** | **42,3 % / 54,2 %** |
| (gente de Quick, Draw!, referencia) | 98,7 | | 45,2 % |

- **La mano duplica la naturalidad** de lo que hacemos hoy (39 → 74–83). Con la medida "mano" pasa la meta de los
  niveles (≥ 80); con la medida "cara", no.
- Lo que más le falta (por rasgo, medida "mano"): **temblor** 53,9 y **empujones de velocidad** 53,3; con la medida
  "cara", 27,8 y 33,8. Lo mejor: cambio de velocidad 94,4, punto más rápido 94,5, final 93,4.
- **El juez** (el del nivel 3, entrenado justo para cazar a esta mano en Quick, Draw!) cree humanos al 54 % de los
  trazos de la mano: más que a la gente misma (45 %). **Ojo: no prueba mucho.** Ese juez es flojo (68 % de acierto en
  su examen) y nunca vio trazos de anime; no se reentrenó contra esta cara porque no hay trazos de anime humanos con
  tiempo para comparar. La meta de juez ≤ 60 % de los niveles **no aplica aquí**: NO EJECUTADA.
- La "velocidad pareja con pausas humanas" sale mal porque en una cara tan detallada casi todos los trazos son
  cortitos y se quedan en el mínimo de 50 ms (mediana 50 ms): no es una comparación justa para esa versión.
- Duración: la mano dibuja la cara en **200 s** (trazo mediano 118 ms, pausa mediana 383 ms); el SVG de hoy, en 33 s.
  Para animación se puede acelerar todo junto sin perder el ritmo (el GIF va ×6).

## Hoja a ciegas
`examen/hoja_a_ciegas.png` (clave en `examen/clave.json`, mi lectura en `examen/lectura_ciega.txt`).
- Primera hoja (orden distinto): acerté 3 de 3, pero **porque la mano tenía otro orden**. Se arregló: ahora las tres
  van en el mismo orden.
- Queda una pista que no debería estar: **la línea de la mano se ve un poco más gruesa** en la hoja chica. Pendiente.
- Lo que sí debe notarse (y se nota): en el cuadro de velocidad, la mano cambia de color **dentro** de cada trazo.

## Imágenes para abrir (las mejores primero)
1. `antes_y_despues.png`: arriba como el SVG de hoy; abajo la mano, en 8 momentos.
2. `cara_mano.gif`: la mano dibujando la cara (×6 de rápido).
3. `cara_tira.png`: 12 cuadros de la mano con su tiempo real.
4. `cara_final.png`: los dos dibujos terminados (casi iguales: la forma se conserva).
5. `temblor_u01_hoja.png`: trazos sueltos; ahí se ve por qué no se usa la escala "cara entera" (picos).
6. `rearmado_u01.png`: los pedazos del calco antes y después de rearmarlos.

## Lo que no salió o falta
- **El temblor de la mano es bajo** frente a la gente (53,9 / 27,8): la mano sigue la guía muy pegada.
- **Orden**: es un orden "con costo" ajustado a dos números de Quick, Draw!; un dibujante de anime trabaja por partes
  (pelo, cara, ojos…) y eso no está medido con fuente. Los primeros segundos mezclan rasgos sueltos de la cara con el
  contorno.
- **Grosor**: es el del calco; no cambia con la velocidad (una pluma real hace la línea más fina cuando va rápido:
  [SIN VERIFICAR], no se buscó fuente).
- **La cabeza de `motor_trazos.py`** no se ha pasado por la mano (la tarea la pide): falta.
- La línea de la mano se ve más gruesa en la hoja chica (ver arriba).

---

## Corrección 1 (Claude, 2026-11-28, después de la revisión externa: veredicto CORREGIR)

Las dos revisiones (`examen/REVISION_borrador_opus_1350.md` y `..._astra_1352.md`) coincidieron: lo bueno es la
velocidad **dentro** de cada trazo; lo malo, el **orden** (la cara se armaba a saltos), el **rayado lento**, la
**basura del calco**, la **línea más gruesa** de la mano y unas medidas que no eran del todo justas. Se hizo
`cara_v2.py` y `examen_v2.py` (todo en la carpeta `v2/`, sin GPU, 6 s y 27 s). Lo de antes se queda para comparar.

**Qué se cambió**
1. **Orden por partes**: se usan las partes que **el usuario etiquetó a mano** en U01
   (`pruebas/calco_trazos/U01_v4_1/etiquetas_partes.json`, solo lectura). Orden: contorno → ojos → cejas → nariz →
   boca → pelo → oreja → cuello → pecas y rayado [SIN VERIFICAR: es el orden que propuso el revisor; falta medirlo en
   timelapses]. Los 70 pedacitos sin etiqueta toman la parte del trazo etiquetado más cercano (≤ 25 px) [DECISIÓN DE
   DISEÑO]. Dentro de cada parte, el costo de antes más un castigo si el trazo "flota" (nada dibujado a ≤ 6 px).
   Resultado [MEDIDO, `v2/cara.json`]: 9 tramos de parte, sin volver a una parte ya terminada; Spearman orden-tamaño
   −0,16 y orden-altura +0,21 (la gente: −0,20 y +0,20).
2. **Pausas**: dentro de la parte, las de la gente (mediana 312 ms) [MEDIDO]; al cambiar de parte, 1 a 2 s [SIN VERIFICAR].
3. **Rayado**: 12 grupos (78 trazos cortos, casi paralelos y juntos) se hacen seguidos, en el mismo sentido, con
   pausas de 80–150 ms y rápidos (mediana 90 ms por raya) [DECISIÓN DE DISEÑO con los números del revisor].
4. **Limpieza**: 4 puntitos aislados del calco quitados (< 6 px y a más de 15 px de todo).
5. **Grosor**: el mismo pintor para todas las versiones (remuestrea a 1 px; la mano traía muchos puntitos y por eso
   se veía más gruesa) y puntas finas al entrar y salir (50 % en el primer y último 10 %) [SIN VERIFICAR].

**Números [MEDIDO con `examen_v2.py`, `v2/examen/examen.json`]** (regla fijada ANTES de ver los números: para pasar,
las DOS unidades ≥ 80)

| versión (todas en el mismo orden por partes) | naturalidad cara | naturalidad mano | sin temblor QD (cara / mano) | pixeles negros |
|---|---|---|---|---|
| SVG de hoy | 39,5 | 39,0 | 39,5 / 39,0 | 30 901 |
| parejo con velocidad de la gente (rival de antes) | 37,2 | 34,5 | 40,7 / 37,7 | 30 981 |
| **parejo con los MISMOS tiempos de la mano (rival justo)** | 40,6 | 43,1 | 48,1 / 50,1 | 31 581 |
| **la mano (v2)** | **73,4** | **82,2** | **82,2 / 86,4** | 31 956 |
| gente de Quick, Draw! | 98,7 | | | |

- **El rival justo lo confirma**: con las mismas duraciones y pausas pero velocidad pareja dentro del trazo saca
  40,6 / 43,1; la mano, 73,4 / 82,2. La mejora viene de **cómo cambia la velocidad dentro del trazo**, no solo de la
  duración.
- **Meta ≥ 80 en las dos unidades: FALLIDA** (cara 73,4). Sin contar el temblor de Quick, Draw! (que no aplica a
  una línea en limpio; el temblor ya se igualó con U01 en `temblor_u01.py`) pasaría las dos (82,2 / 86,4), pero
  eso se reporta aparte y **no** reemplaza la regla.
- **Grosor**: diferencia máxima 3,41 % (meta del revisor ≤ 3 %): casi; la mano se mueve ±0,6 px alrededor de la guía
  y cubre un poco más de papel. Al ojo, en la hoja, ya no se distingue.
- **Hoja a ciegas** (`v2/examen/hoja_a_ciegas.png`, 4 filas): solo reconocí a la mano (1 de 4 exactas); las tres
  parejas se confunden entre sí. Ya no hay pistas de grosor ni de orden. Sigue sin haber trazos de anime humanos
  con tiempo para comparar.
- **Juez**: NO EJECUTADA (descalibrado para anime, lo confirmó el revisor).

**Lo que se ve** (abrí `v2/cara_tira.png`, `v2/cara_final.png`, `v2/partes.png`): la cara se arma como un
dibujante: contorno, ojos, cejas, nariz y boca, luego todo el pelo, la oreja, el cuello y al final el rayado de las
mejillas. Los dibujos terminados son iguales de grueso. Quedan algunos pedacitos de pelo sueltos (vienen del calco).

**Falta**: segunda revisión externa (pedida: `v2/examen/pedir_revision.json`, "auto"); medir el orden de partes en
timelapses reales (necesita descargar videos: propuesta para el usuario); el codo de los trazos largos (revisión 4.4);
la cabeza de `motor_trazos.py`.

## Revisión 2 (llegó a las 14:01–14:02) · T09 PAUSADA POR EL CAMBIO DE RUMBO

- **Veredicto de los dos revisores: CORREGIR** (`v2/examen/REVISION_correccion_1_opus_1401.md` y
  `REVISION_correccion_1_astra_1402.md`). Los dos eligieron a ciegas la mano (D) como la más humana de las cuatro filas,
  y los dos dicen que el orden por partes ya parece el de alguien que pasa en limpio una cara: hay que conservarlo.
- Lo que piden (no se hizo, por el cambio de rumbo del usuario):
  1. El rayado de las mejillas parece letras: rayas casi rectas, sin gancho, que aceleren hasta el final
     (26 de 44 rayitas duran exactamente 90 ms).
  2. Pedazos flotantes y basura del calco (puntitos, espinitas de la quijada, una raya horizontal junto a la oreja).
  3. Trazos largos de un solo empujón: partirlos en 2–4 tramos [SIN VERIFICAR, criterio del revisor].
  4. Nudos en el grosor y puntas romas.
  5. Falta una persona de verdad en la hoja a ciegas: grabar al usuario pasando en limpio la cara.
- Estado: **[!] pausada por cambio de rumbo** (el usuario, 14:05: humanizar un calco no sirve para girar la cara).
  Lo que se reusa: escala 0,46 × lado, curva suave, revisión de 4 px, orden por partes, rival justo.
