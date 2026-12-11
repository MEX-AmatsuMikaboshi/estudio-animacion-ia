# Revisión de T09 · etapa correccion_1

- Revisor: claude-opus-5-5 (high)
- Fecha: 2026-11-28 14:01
- Imágenes: proyectos\02_trazo_natural\puente_anime\v2\examen\hoja_a_ciegas.png, proyectos\02_trazo_natural\puente_anime\v2\examen\hoja_rotulada.png, proyectos\02_trazo_natural\puente_anime\v2\cara_tira.png, proyectos\02_trazo_natural\puente_anime\v2\antes_y_despues.png, proyectos\02_trazo_natural\puente_anime\v2\cara_final.png, proyectos\02_trazo_natural\puente_anime\v2\partes.png, proyectos\02_trazo_natural\puente_anime\cara_tira.png, proyectos\02_trazo_natural\puente_anime\examen\hoja_a_ciegas.png
- Tardó: 2.4 min

---

# Revisión T09 · El puente, corrección 1

## 1. Veredicto: **CORREGIR**

Mejoró mucho. El orden por partes ya se parece al de un dibujante, el rival ahora es justo y desapareció la pista del grosor. Todavía no pasa por cuatro razones:

- **No cumple su propia regla.** Con la medida "cara" saca 73,4, y la meta pide 80 o más.
- **El rayado de las mejillas no parece hecho a latigazos.** Parece letras escritas a mano.
- **Quedan pedazos flotando** y una raya horizontal sospechosa.
- **La hoja a ciegas no tiene a ninguna persona de verdad.** Compara máquinas contra máquinas.

## 2. Prueba a ciegas

Miré `v2/examen/hoja_a_ciegas.png` antes de leer lo demás.

- **D: la que más parece de una persona.** En el cuadro de velocidad el color cambia **dentro** de un mismo trazo: un mechón va de morado a rojo y otra vez a morado. Es lo que pasa cuando la mano arranca, acelera y frena.
- **A: máquina.** Casi todo sale rojo y parejo, sin importar si el trazo es largo o corto. Todos los trazos van igual de rápido y muy cortos de tiempo.
- **B: máquina.** Casi todo sale azul y morado parejo, y cada trazo tiene un solo color. Va a velocidad constante, pero más lento que A. Por eso pensé que tenía duraciones más largas.
- **C: máquina.** Cada trazo tiene un solo color: los largos en rojo y los cortos en azul. Eso pasa cuando todos los trazos duran lo mismo y la velocidad depende solo del largo.

**Qué delata a D:**
- El rayado de las mejillas se ve como garabatos con ganchos, no como rayas sueltas.
- Los mechones largos son un solo barrido rojo de punta a punta, como un solo empujón.
- Hay un puntito suelto abajo al centro en el cuadro del 60 %.

**Clave:** A = parejo (velocidad de la gente), B = parejo con los tiempos de la mano, C = SVG de hoy, D = la mano. Acerté las cuatro. A y B las saqué por lo rápido y lo lento del color, no por el orden ni por el grosor. **Esas dos pistas ya no delatan nada.**

**Ojo:** ninguna de las cuatro filas es de una persona. La prueba solo dice cuál máquina se nota menos, no si la mano ya se ve humana (ver 4.5).

## 3. Calificaciones

| aspecto | nota | antes | por qué |
|---|---|---|---|
| Naturalidad del trazo | **6** | 5 | La velocidad dentro del trazo y el orden ya se ven bien. Fallan el rayado con forma de letra, las líneas con "nudos" y los mechones largos de un solo empujón. |
| Variedad | **6** | 6 | Cada trazo es distinto. Pero todas las rayas del rayado se mueven igual que un trazo normal en chiquito, y todos los trazos largos tienen un solo pico de velocidad. |
| Control | **8** | 8 | La forma se conserva (`cara_final.png`, casi idénticas). Restan la raya horizontal junto a la oreja y las espinitas de la quijada. |
| Entradas y salidas | **5** | 5 | A este tamaño las puntas finas no se notan: se ven romas. En las rayas cortas el gancho de entrada y salida pesa tanto como la raya y la enrolla. |
| Ritmo y velocidad | **7** | 5 | La cara ya se arma por partes, sin volver atrás, y el rayado va seguido. Faltan los empujones en los trazos largos, y las pausas entre partes no tienen fuente. |

## 4. Qué delata a la máquina (del más grave al más leve)

### 4.1 El rayado de las mejillas parece letras, no latigazos *(lo más grave)*

Se ve en `v2/cara_tira.png` a los 180,8 y 197,3 s, y en `cara_final.png` debajo de los ojos. Las rayitas forman figuras como "Ci('" y "Bing": rizos, ganchos y curvas cerradas. Un dibujante de anime rayaría rayas casi rectas, en diagonal, todas en el mismo sentido, que entran con peso y salen en punta. En el cuadro de velocidad de D el rayado sigue en azul y morado, igual que en B (el rival parejo), así que tampoco se nota el "latigazo".

La causa probable: la mano pone a una raya de 8 a 15 px los mismos ganchos de entrada y salida que a un trazo de 200 px. En una raya tan corta el gancho se come la raya.

**Cómo arreglarlo:**
1. **Ganchos según el largo.** En trazos de menos de unos 25 px, el gancho mide como mucho el 10 % del largo. En la raya del rayado: sin gancho al final y con un gancho mínimo, o ninguno, al inicio.
2. **Raya casi recta.** Si la guía del calco viene enroscada, se reemplaza por la recta que mejor le queda, con una curvita de 2 a 5 % del largo. Se toma la dirección que tiene en promedio el grupo, y cada raya varía de ±5 a 10°, no igual a todas.
3. **Velocidad de latigazo.** Que la raya acelere hasta el final y se levante sin frenar, con la punta más fina. Hoy frena al final como un trazo de Quick, Draw!. En el cuadro de velocidad, cada raya debe terminar en rojo o naranja.
4. **Prueba:** en `cara_final.png` ninguna raya del rayado debe cerrar un rizo ni doblar más de unos 30°.

### 4.2 Siguen pedazos flotando y basura del calco

En `v2/cara_tira.png`:
- **98,6 s:** puntas de pelo abajo a la izquierda (a la altura de la barbilla) y un puntito abajo al centro, sin la línea que las sostiene.
- **115,1 s:** puntito abajo al centro. Es el mismo que se ve en la fila D al 60 %.
- **131,5 y 147,9 s:** dos rayitas sueltas en la frente, a la derecha del fleco.
- **Raya horizontal recta** entre el rayado de la mejilla derecha y la oreja: en `cara_final.png` está cerca de (775, 325) a la derecha y en `cara_tira` a los 197,3 s. Ninguna mano deja una recta así. Hay que revisar contra el U01 original si es una línea real o basura del calco.
- **Espinitas en la quijada:** a los 16,4 s se ven rayitas cortas que salen del contorno hacia abajo. Parecen cortes del calco con su gancho.

El castigo por flotar no alcanzó: solo cambia el orden, no impide que un trazo quede flotando.

**Cómo arreglarlo:**
1. **Regla dura, no castigo:** un trazo de pelo o de cuello no se dibuja hasta que algo ya dibujado esté a 6 px o menos de él. Si nunca se cumple, se dibuja al final de su parte, pegado a lo último.
2. **Ampliar la limpieza:** hoy quita pedazos de menos de 6 px a más de 15 px de todo. Hay que quitar también los de menos de 10 px que estén a más de 10 px del contorno de su propia parte.
3. **Espinitas:** si un pedazo de menos de 8 px toca un trazo largo y forma con él más de 60°, se borra o se pega al trazo largo.
4. **La raya horizontal:** confirmarla a mano en U01. Si no está en el dibujo original, quitarla.

### 4.3 Los trazos largos salen de un solo empujón

En el cuadro de velocidad de D, los mechones largos del lado derecho son un solo tramo rojo de arriba abajo. Los números lo confirman: con la medida "cara", `picos_por_unidad` da 32,6. Eso es lo que más baja la nota en esa medida, y **no es temblor**.

Una persona que pasa en limpio una línea de unos 10 cm hace dos o más empujones y baja la velocidad en las curvas. Muchas veces la hace en dos o tres trazos que se enciman un poquito. Hoy la mano la hace como un garabato de Quick, Draw! agrandado. (Lo de varios empujones por línea larga es mi criterio de animador: **[SIN VERIFICAR]**; se puede medir con las mismas grabaciones de 4.5.)

**Cómo arreglarlo:**
1. Los trazos de más de unos 120 px (con la cara de 518 px) se parten en 2 a 4 tramos, cortando en las curvas más fuertes. Cada tramo lo dibuja la mano a su escala, con 30 a 80 ms de baja velocidad entre tramos. Una de cada tres veces, en vez de bajar la velocidad, se levanta la pluma y el tramo siguiente se encima 2 a 5 px.
2. **No sacar `picos_por_unidad` del promedio**, como sí se puede hacer con el temblor. Esta medida señala un defecto real en la escala "cara".

### 4.4 La línea tiene "nudos" y puntas romas

En `v2/cara_tira.png`, el contorno derecho del pelo tiene engrosamientos repetidos, como cuentas de un collar. En `cara_final.png` las puntas se ven redondas: a este tamaño no se nota el 50 % más fino que dice `RESULTADO.md`.

**Cómo arreglarlo:**
- Suavizar el ancho a lo largo del trazo con una ventana de unos 15 a 20 px, para que no tenga bultos sueltos.
- Que la punta baje al 30 % del ancho, no al 50 %, en el último 10 a 15 % del trazo.
- Lo de "más fino donde va más rápido" sigue pendiente. No es urgente.

### 4.5 La hoja a ciegas no tiene a ninguna persona

Ahora las cuatro filas son máquinas. Acertar o fallar solo dice cuál se nota menos. Además, el que lee la hoja es el mismo que la armó.

**Cómo arreglarlo (lo más útil para todo lo demás):**
1. **Grabar a una persona** (el usuario sirve) pasando en limpio la cara de U01 encima del calco, con tableta o ratón. Una página sencilla puede guardar posición, tiempo y, si hay, presión.
2. Con esa grabación se mide de verdad:
   - el orden de las partes;
   - las pausas entre partes (hoy 1 a 2 s, sin fuente);
   - la velocidad del rayado;
   - cuántos empujones tiene una línea larga.
3. Esa grabación entra como **quinta fila** de la hoja a ciegas. Que la lea alguien que no conozca la clave.

Esto no quita el encargo a Codex de medir timelapses; lo completa, porque un video no da la velocidad de la pluma.

### 4.6 Las medidas: ya casi justas

- **El rival justo funciona.** Con los mismos tiempos de la mano y velocidad pareja, el rival saca 40,6 y 43,1; la mano, 73,4 y 82,2. La mejora viene de cómo cambia la velocidad dentro del trazo. Bien hecho.
- **La regla se fijó antes de ver los números y se respetó** ("FALLIDA"). El 82,2 / 86,4 sin temblor está bien reportado aparte.
- **Lo que sigue sin ser justo:** la nota usa los mismos rasgos con los que se entrenó la mano. `gancho_inicio` y `gancho_final` dan 85 a 90 hasta en el rival parejo, así que esos rasgos vienen de la guía y no distinguen nada. Hay que sacarlos del promedio o dejarlos aparte.
- **Grosor:** la diferencia es 3,41 % y la meta era 3 % o menos. Al ojo ya no se distingue: es lo más leve de la lista.

### 4.7 El cuello va en medio del rayado

En la tira, el cuello y el cuello de la ropa aparecen a los 180,8 s, junto con el primer grupo de rayado. El orden es correcto en el papel, pero conviene meter la pausa larga de cambio de parte también **antes del rayado**, para que no parezca que todo es una sola parte. Leve.

## 5. Lo que ya se ve humano y no hay que tocar

- **El orden por partes.** Contorno, luego ojos, cejas, nariz y boca, luego todo el pelo, la oreja, el cuello y al final el rayado, sin volver a una parte terminada. Comparado con la tira de antes, donde todo aparecía a saltos, es otro dibujo. Además termina un ojo antes de empezar el otro.
- **La velocidad dentro de cada trazo.** Sigue siendo lo que distingue a D de las otras tres. No suavizarla más.
- **El rayado seguido y en el mismo sentido.** El orden de las rayas ya está bien; solo falta la forma de cada raya (4.1).
- **El mismo pintor para todas las versiones.** Quitó la pista del grosor.
- **La forma.** La regla de no salirse más de 4 px de la guía. No aflojarla.
- **La honestidad de los números.** La regla se fijó antes, el juez quedó fuera y lo que no tiene fuente está marcado [SIN VERIFICAR].

**Orden sugerido de trabajo:** 4.1 (rayas rectas tipo latigazo) → 4.2 (flotantes y basura) → 4.3 (trazos largos en tramos) → 4.5 (grabar a una persona como quinta fila) → 4.4, 4.6 y 4.7.
