# Revisión de T09 · etapa borrador

- Revisor: claude-opus-5-5 (high)
- Fecha: 2026-11-28 13:50
- Imágenes: proyectos\02_trazo_natural\puente_anime\examen\hoja_a_ciegas.png, proyectos\02_trazo_natural\puente_anime\examen\hoja_rotulada.png, proyectos\02_trazo_natural\puente_anime\cara_tira.png, proyectos\02_trazo_natural\puente_anime\antes_y_despues.png, proyectos\02_trazo_natural\puente_anime\cara_final.png, proyectos\02_trazo_natural\puente_anime\temblor_u01_hoja.png
- Tardó: 2.1 min

---

Ya revisé las seis imágenes y los dos archivos; ahora escribo el informe.

# Revisión T09 · El puente (borrador)

## 1. Veredicto: **CORREGIR**

Lo que más vale ya está: dentro de cada trazo la velocidad cambia como en una mano de verdad. Lo que falla es el **orden**, el **tipo de trazo según la zona** (el sombreado de las mejillas sale lento) y la **basura del calco** (puntitos y pedazos sueltos). Además, el "82,5 pasa la meta" sale de elegir la medida que favorece a la mano.

## 2. Prueba a ciegas

Miré `hoja_a_ciegas.png` antes de leer lo demás:

- **A: máquina.** En el cuadro de velocidad casi todo sale rojo y parejo, igual en trazos largos y cortos. Nadie dibuja un mechón de 270 px y una pestaña a la misma velocidad.
- **C: máquina.** Cada trazo tiene un solo color: los largos en rojo y los cortos en azul. Eso pasa cuando todos los trazos duran lo mismo, porque la velocidad depende solo del largo.
- **B: la más humana.** El color cambia *dentro* del trazo (morado, azul y rojo en el mismo mechón), como cuando uno arranca, acelera y frena.
- **Lo que delata a B:** la línea se ve más gruesa y oscura (en el 15 % hay una mancha negra en la mejilla derecha). La adiviné también por eso, así que la prueba no es del todo limpia.
- **Lo que delata a las tres por igual:** el mismo orden "de computadora" y puntitos sueltos en las orillas de la hoja (esquina de arriba a la derecha en el 80 % y abajo al centro en el 100 %).

**Clave:** A = parejo, B = mano, C = SVG de hoy. Acerté las tres.

## 3. Calificaciones

| aspecto | nota | por qué |
|---|---|---|
| Naturalidad del trazo | **5** | La curva de velocidad es buena, pero los trazos largos se ven quebrados en tramos rectos (ver punto 4.4) y los finales son bolitas. |
| Variedad | **6** | Cada trazo es distinto en el tiempo. Pero todos los trazos cortos (sombreado, pestañas, pecas) se dibujan igual de lentos. |
| Control | **8** | La forma se conserva (`cara_final.png`, casi idénticas) y no hay trazos fuera de 4 px. |
| Entradas y salidas | **5** | En velocidad están bien (87 a 93). A la vista no: punta redonda y del mismo grueso, y en `cara_tira.png` muchas bolitas negras al final. |
| Ritmo y velocidad | **5** | Bien dentro del trazo. Mal en lo demás: la cara se arma "a saltos" por toda la hoja y el sombreado va lento. |

## 4. Qué delata a la máquina (del más grave al más leve)

### 4.1 El orden salta por toda la hoja *(lo más grave)*

En `cara_tira.png`:
- **16,7 s:** contorno de la cabeza y luego rayitas sueltas en la frente, la boca y un puntito en la barbilla.
- **33 a 66 s:** el sombreado de las mejillas empieza antes de terminar el ojo.
- **83 s:** puntas de pelo flotando abajo a la izquierda, sin ninguna línea que las sostenga.
- **133 a 200 s:** la oreja se dibuja al final, mezclada con mechones.

Un dibujante que pasa en limpio trabaja **por partes** y no deja una parte a medias para saltar a otra. El orden de Quick, Draw! (grande a chico y de arriba abajo) sirve para garabatos, no para una cara de anime. El propio `RESULTADO.md` lo reconoce.

**Cómo arreglarlo:**
1. **Orden en dos niveles.** Primero por partes; dentro de cada parte se queda el costo de QD que ya tienen (grande a chico, el siguiente trazo cerca del anterior). Un orden de partes posible: contorno de la cara y quijada → ojos → cejas → nariz y boca → fleco → contorno del pelo → oreja → cuello y ropa → sombreado y pecas al final. Este orden es mi criterio: **[SIN VERIFICAR]**.
2. **Medirlo con fuente.** Encargo a Codex: 5 a 10 timelapses de line art de anime en YouTube. De cada uno, anotar en qué segundo empieza cada parte, con URL y marca de tiempo. Así el orden sale medido y no inventado.
3. **Regla dura:** ningún trazo puede quedar flotando. Si una punta de pelo no toca nada que ya esté dibujado, se pasa a después de la línea que la sostiene.
4. **Pausas al cambiar de parte:** al pasar de una parte a otra, una pausa más larga (como de 1 a 2 s, "mirar"). Dentro de la parte se quedan los 320 a 620 ms medidos. Lo de la pausa larga también es **[SIN VERIFICAR]**: medirlo en los mismos timelapses.

### 4.2 El sombreado, las pestañas y las pecas salen **lentos** (azul)

En la columna "velocidad" de la fila B, las rayitas de las mejillas y los ojos son puntos azules. Una persona hace esas rayitas como **latigazos rápidos**, todas seguidas y en la misma dirección, terminando en punta. Aquí salen despacio, una por una y repartidas en el tiempo: es lo que más grita "máquina" en el cuadro de velocidad.

**Cómo arreglarlo:**
- Marcar como "rayado" los trazos de menos de unos 25 px que están juntos y casi paralelos.
- Hacerlos todos **seguidos**, uno tras otro, en el mismo sentido y con pausas cortas (como de 80 a 150 ms).
- Darles velocidad alta con frenada solo al final, no al inicio.
- Que el ritmo cambie un poco entre rayitas (unas más juntas, otras más separadas), no como metrónomo.

### 4.3 Basura del calco que la mano "dibuja" con cuidado

Se ven puntitos sueltos en las orillas (esquinas de la hoja), bolitas negras al final de muchos trazos (`cara_tira.png`, desde 16,7 s) y mechones partidos en dos o tres líneas paralelas cortas. Que una mano se tome 100 ms para "dibujar" un punto aislado en la esquina es imposible de creer.

**Cómo arreglarlo:**
- Antes de pasar por la mano, quitar los pedazos de menos de unos 6 px que estén a más de unos 15 px de cualquier otro trazo.
- En `rearmar.py`, pegar también los pedazos que siguen la misma dirección con un hueco de hasta unos 6 px (hoy solo pega los cortes en cruces).
- Las bolitas de los extremos (manchas de tinta del calco) se quitan antes de sacar la guía.

### 4.4 Trazos largos quebrados en tramos rectos

En `temblor_u01_hoja.png`, el trazo 15 en "mano, escala cara" y "escala 240" muestra rectas con esquinas: parece una línea quebrada, no una curva. Puede venir de que los datos de QD están simplificados en tramos rectos, o de que hay pocos puntos al agrandar. La columna "240 + curva suave" lo mejora, pero el trazo 15 todavía tiene un codo.

**Cómo arreglarlo:**
- Remuestrear la salida de la mano a 1 punto cada 1 a 2 px **antes** de suavizar.
- Comprobar que la mano se entrenó con los trazos crudos de QD (los que traen tiempo) y no con los simplificados.
- Medida de control: ángulo máximo entre tramos seguidos en trazos de más de 150 px. Debe parecerse al de U01, no tener picos.

### 4.5 La línea de la mano es más gruesa

Es la pista que la delata en la hoja a ciegas. **Cómo arreglarlo:**
- Pintar las tres versiones con la misma función y el mismo grueso.
- Comprobar contando pixeles negros del cuadro al 100 %: que no difieran más de 3 % entre A, B y C.
- Si la mano repite un trazo que se salió, que el intento fallido **no** quede pintado.

### 4.6 Grueso fijo, sin punta al entrar y al salir

En una línea de anime en limpio el trazo entra fino, engorda y sale fino. Aquí todo es del mismo grueso, con punta redonda. Esto no es parte del tiempo, pero es lo primero que ve un animador en `cara_final.png`.

**Cómo arreglarlo (después de lo anterior):**
- Ancho entre 40 y 60 % en el primer y último 10 % del largo del trazo.
- Más fino donde la mano va más rápido.
- **[SIN VERIFICAR]:** pedir a Codex la fuente (manual de clean-up o de Clip Studio sobre presión).

### 4.7 Las medidas no son del todo justas

- **"Pasa la meta ≥ 80" solo con la medida "mano"** (82,5), que es justo el tamaño al que dibuja la mano. Con la medida "cara" saca 73,6. La unidad debe fijarse **antes** de ver resultados, o pedir que pasen las dos. Hoy no pasa.
- **El rival "parejo" está cojo.** Con el mínimo de 50 ms su mediana queda en 50 ms, y así le gana a cualquiera. Un rival justo: velocidad pareja pero con la duración que dicta el largo del trazo según la ley medida en QD (que los trazos largos duren más, sin llegar a ser proporcional). Si la mano no le gana claro a *ese*, la mejora era sobre todo de duración, no de forma de velocidad.
- **El juez no sirve aquí.** Cree humanos al 54 % de la mano y solo al 45 % de las personas: está descalibrado. Está bien que lo marquen NO EJECUTADA; no debe aparecer en la tabla como logro.
- **No perseguir el temblor de QD.** Los 53,9 y 27,8 comparan contra garabatos rápidos, y una línea en limpio tiembla menos. La meta correcta es la que ya midieron contra U01 (92 a 114 %). Recomiendo sacar `temblor_rms` y `picos_por_unidad` del promedio de "naturalidad" en esta tarea, o compararlos contra U01.
- **La calificación usa casi las mismas medidas con las que se entrenó la mano.** Era de esperarse que saliera bien. La prueba de verdad es la hoja a ciegas, y esa necesita las tres versiones con el mismo grueso (punto 4.5).

## 5. Lo que ya se ve humano y no hay que tocar

- **Cómo cambia la velocidad dentro de cada trazo** (arranque lento, pico en el medio o un poco después, frenada). En el cuadro de velocidad es lo único que separa a B de A y C, y se ve bien. No suavizarlo más.
- **Las pausas que crecen con el salto** (320 ms cerca, 620 ms lejos), medidas en 6 000 caras. Se quedan; solo hay que agregar la pausa al cambiar de parte.
- **La forma.** El control a 4 px y el resultado final casi idéntico al calco están bien; no aflojar esa regla.
- **Que cada trazo sea distinto** (cv_vel 94, ganchos variados). No meter una curva "promedio" para todos.
- **La escala 0,46 y la curva suave** contra el temblor de U01. Bien elegida; el único pendiente es el codo del punto 4.4.

**Orden sugerido de trabajo:** 4.1 (orden por partes) → 4.2 (sombreado rápido) → 4.3 (limpiar basura) → 4.5 (mismo grueso) → repetir la hoja a ciegas con alguien que no conozca la clave → 4.4, 4.7 y 4.6.
