# Currículo propuesto de la escuela de trazo natural (T01)

**Propuesta para el usuario, no aprobada.** Los códigos (A1, B2…) remiten a `fuentes.md`. Los rasgos (R1…) a `que_hace_natural_un_trazo.md`.

## De dónde sale el orden

- **Rectas antes que curvas**: el cuaderno japonés de 運筆 de Kumon enseña de líneas rectas a curvas [FUENTE A7].
- **Cinco elementos de la forma** (punto, círculo, recta, curva, ángulo) como alfabeto de todo dibujo [FUENTE A1].
- **La mano madura poco a poco**: la relación velocidad-curvatura ya existe a los 5 años, pero se ajusta con la edad [FUENTE B3]. Por eso primero se aprende el **movimiento** y luego la forma.
- **Ver antes que dibujar detalles** (bordes, espacios, proporción, luz, el todo) [FUENTE A2]: entra en el nivel 3 y en el puente, no en la mano.
- **Orden de los trazos con reglas** [FUENTE A6], [FUENTE A5]: entra en el nivel 2 (el planeador).

## Niveles

| Nivel | Ejercicios | Qué se aprende | Categorías de Quick, Draw! que sirven | Rasgos que se examinan | De dónde sale |
|---|---|---|---|---|---|
| **1. La mano** | 1a. Línea recta corta y larga, en varias direcciones. 1b. Curva en C (arco). 1c. Curva en S (con cambio de giro). 1d. Zigzag (esquinas sin levantar el lápiz). 1e. Espiral y garabato continuo. | Control de la velocidad: campana, frenar en curvas, varios impulsos, entradas y salidas, variación. | `line`, `squiggle`, `zigzag`, y los trazos sueltos de `circle` | R1, R2, R3, R4, R5, R6, R12 | A7 (rectas → curvas), A1 (recta, curva, ángulo), B1, B2, B6 |
| **2. Figuras** | 2a. Círculo (un trazo, cierre imperfecto). 2b. Cuadrado. 2c. Triángulo. 2d. Estrella. 2e. Hexágono y octágono. | Cuántos trazos, en qué orden, dirección y punto de inicio; esquinas y cierres. | `circle`, `square`, `triangle`, `star`, `hexagon`, `octagon` | R7, R8, R9, R10, R13 y los del nivel 1 | A1 (círculo, ángulo), A6 y A5 (orden), B7 (apuntar) |
| **3. Rasgos sueltos** | Ojo, nariz, oreja, boca, cara sencilla, carita feliz, hoja, taza, luna. | Combinar trazos en una forma con sentido; orden del todo a la parte. | `eye`, `nose`, `ear`, `mouth`, `face`, `smiley_face`, `leaf`, `cup`, `moon` | Todos, más R11 (corregir) | A1 (combinaciones de los cinco elementos), A2 (bordes y el todo) |
| **4. El puente** | Los calcos de U01 y una cabeza de `motor_trazos.py`, humanizados sin cambiar la forma; grosor que entra y sale fino; orden humano de dibujo de una cara. | Dar tiempo humano a un trazo que solo tiene forma, con **poca** imperfección (anime limpio). | Ninguna directa; se mide el temblor contra el line art de U01 | R1, R2, R6, R13 | C7 (cinemática desde trazos estáticos), B6 |

## Notas y dudas

- [DECISIÓN DE DISEÑO] En el nivel 1 dejo fuera el **punto** de Brookes (A1): no tiene movimiento que aprender.
- [DECISIÓN DE DISEÑO] El sombreado (luces y sombras de A2) queda fuera de esta escuela: es otra cosa (relleno), no trazo de línea.
- [SIN VERIFICAR] El orden concreto en que se dibuja una cara (contorno primero, luego ojos…) no lo encontré con fuente. Se puede **medir** en `face` de Quick, Draw! (qué trazo va primero), y eso queda marcado [MEDIDO].
- Para el modelo de la "mano", los candidatos con fuente son: red recurrente con mezcla de gaussianas (C4, C5), difusión (C6) y, como mano por reglas para comparar, sigma-lognormal (B6) o minimum jerk (B1).
