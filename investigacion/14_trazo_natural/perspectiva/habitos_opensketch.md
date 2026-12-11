# Cómo dibujan los diseñadores en perspectiva: medidas en OpenSketch (T13)

Claude, 2026-11-28 16:10. Todo lo de esta hoja es **[MEDIDO]** con `medir_opensketch.py` (misma carpeta), salvo lo marcado. Los números completos están en `habitos_opensketch.json`.

**Datos.** Gryaditskaya, Sypesteyn, Hoftijzer, Pont, Durand y Bousseau, *OpenSketch: A Richly-Annotated Dataset of Product Design Sketches*, ACM Transactions on Graphics 38(6), SIGGRAPH Asia 2019. https://repo-sam.inria.fr/d3/OpenSketch/ . Se usó la primera vista: 214 bocetos (concepto y presentación) de 15 personas (6 profesionales y 9 estudiantes de diseño), con 44 145 trazos no borrados, cada uno con su etiqueta de tipo. Se saltaron 2 archivos (eran estadísticas, no bocetos). **Licencia [SIN VERIFICAR]**: solo medir y entrenar; no se copian sus dibujos.

**Comando.** Desde la raíz: `python -I investigacion/14_trazo_natural/perspectiva/medir_opensketch.py` (CPU, menos de 1 min).

**Grupos usados** [DECISIÓN DE DISEÑO, a partir de las 27 etiquetas del conjunto]:
- ejes y rejillas: 6;
- andamio y líneas al punto de fuga: 7, 8 y 10;
- cuadro para elipse: 9;
- proporciones: 16 a 19;
- secciones: 5, 11 y 12;
- otras construcciones: 13, 14, 15, 20 y 25;
- ocultas: 3 y 4;
- contorno final: 0, 1, 2 y 24;
- sombreado: 22;
- texto, marcas y fondo: 21, 23 y 26.

## 1. Orden: primero la construcción, luego el contorno, al final la sombra

Momento del boceto en que aparece cada grupo (0 = primer trazo, 1 = último). Mediana y, entre paréntesis, cuartos 25–75 %:

| Grupo | Mediana | (25–75 %) | Trazos |
|---|---:|---|---:|
| Proporciones | 0,15 | 0,08–0,33 | 439 |
| Andamio y líneas al punto de fuga | 0,23 | 0,09–0,48 | 5 778 |
| Ejes y rejillas | 0,30 | 0,12–0,53 | 2 590 |
| Cuadro para elipse | 0,48 | 0,21–0,68 | 217 |
| Otras construcciones | 0,52 | 0,33–0,73 | 3 155 |
| **Contorno final** | **0,55** | 0,30–0,78 | 20 500 |
| Secciones | 0,57 | 0,32–0,83 | 5 242 |
| Ocultas | 0,58 | 0,34–0,84 | 1 494 |
| Sombreado | 0,72 | 0,54–0,85 | 2 995 |

- No es una escalera estricta: los grupos se **traslapan**. Mientras se avanza el contorno, se agregan construcciones nuevas para la siguiente parte (el cuadro de la elipse cae a la mitad).
- **Primer trazo del boceto:** andamio o fuga en 88 de 214; contorno en 76; ejes en 38; otros en 12. Más de un tercio empieza directamente con una línea del objeto. [SIN VERIFICAR, idea]: probablemente es la arista más grande, que sirve a la vez de construcción.

## 2. La construcción es rápida, larga, recta y suave; el contorno, lento, corto y firme

Medianas por trazo. El largo está en fracción del lienzo (~691 px), la velocidad en px/s y la presión de 0 a 1.

| Grupo | Largo | Duración (s) | Velocidad | Presión media | Presión máx. | Recto (cuerda/largo) |
|---|---:|---:|---:|---:|---:|---:|
| Andamio y fuga | 0,26 | 0,27 | 819 | 0,24 | 0,34 | 0,95 |
| Proporciones | 0,39 | 0,38 | 831 | 0,18 | 0,25 | 0,98 |
| Ejes y rejillas | 0,21 | 0,28 | 640 | 0,22 | 0,31 | 0,97 |
| Cuadro para elipse | 0,19 | 0,28 | 733 | 0,20 | 0,29 | 0,91 |
| **Contorno final** | **0,09** | 0,26 | **290** | **0,37** | **0,52** | 0,91 |
| Ocultas | 0,11 | 0,28 | 339 | 0,30 | 0,41 | 0,92 |
| Secciones | 0,10 | 0,28 | 307 | 0,29 | 0,41 | 0,92 |
| Sombreado | 0,12 | 0,22 | 506 | 0,24 | 0,36 | 0,88 |

- Casi **todos los trazos duran lo mismo (~0,27 s)**, sean largos o cortos. Lo que cambia es la velocidad: la construcción cruza el lienzo de un tirón (2,8 veces más rápida y 2,9 veces más larga que el contorno).
- La construcción lleva **~35 % menos presión** que el contorno (0,24 contra 0,37 de media). Eso es "construcción suave, contorno firme" medido, no supuesto.
- El contorno no se hace de un tirón: son **muchos tramos cortos** (mediana 9 % del lienzo).
- Variación de la velocidad dentro del trazo: mediana de 1,0 en construcción y 1,1 en contorno. **Ojo:** se calculó con los puntos crudos, cada 16 ms. No se compara directo con el `cv_vel` de Quick, Draw! de `trazo_naturalidad.py`, que se mide de otra forma.

## 3. Se pasan de la esquina (sobre todo en la construcción)

En cada línea casi recta (cuerda/largo > 0,98 y más de 20 px) se buscaron los cruces con otras rectas del boceto que caen cerca de sus puntas (en el primer o el último 25 %, con más de 20° entre las dos). Se midió cuánto **sigue** la línea después del cruce, en fracción de su largo; si no llega, sale negativo.

| | Cruces medidos | Se pasa (fracción) | Mediana | 25–75 % |
|---|---:|---:|---:|---|
| Líneas de construcción | 39 494 | **67 %** | **+5,5 %** del largo | −3,5 % a +14,9 % |
| Líneas de contorno | 19 774 | 55 % | +1,1 % | −8,0 % a +9,5 % |

- Las líneas de construcción **cruzan la esquina y siguen** un poco (unos 5 % de su largo; en una línea de 200 px, unos 11 px). Las de contorno paran casi en la esquina, a veces un poco antes y a veces un poco después.
- **Límite de la medida:** se cuentan todos los cruces cerca de la punta, no solo "la esquina que se quería". Una línea que pasa de largo junto a otra también cuenta. Es una aproximación.

## 4. Las elipses se dan en más de una vuelta

Trazos curvos (cuerda/largo < 0,5), casi cerrados (la punta queda a menos del 35 % del tamaño de la figura) y de más de 15 px: 822 trazos. El número de vueltas es el giro total del lápiz entre 360°.

- Mediana: **1,5 vueltas** (25–75 %: 1,0 a 2,7). El **62 %** da más de 1,2 vueltas.
- En las construcciones (andamio) la mediana es 1,85 vueltas; en el contorno, 1,5.
- Es decir: la elipse se "encuentra" dando vueltas encima de sí misma, no se traza una sola vez.

## 5. Repasan mucho

El **38 %** de los trazos pasa casi encima de algo ya dibujado (a 3 px o menos en el 70 % de sus puntos). Incluye el contorno que se pasa sobre la construcción (lo esperado) y los repasos de una misma línea. Este número no los separa.

## Qué se lleva el planeador del nivel 4 (propuesta, [DECISIÓN DE DISEÑO] apoyada en estas medidas)

1. Orden: proporciones y andamio (líneas al punto de fuga, cajas) → ejes → cuadros de elipse y elipses → contorno por tramos cortos → ocultas y secciones → sombra. Se puede traslapar: construir la siguiente parte mientras se cierra la anterior.
2. Construcción: trazos largos, rápidos (~2,8× el contorno) y suaves (presión ~0,24); que crucen la esquina y sigan ~5 % de su largo (a veces se quedan cortos: 1 de cada 3).
3. Contorno: tramos cortos (~9 % del lienzo), lentos y firmes (presión ~0,37), que paran cerca de la esquina (±8 %), y encima de la construcción.
4. Elipses: 1 a 3 vueltas (mediana 1,5), más vueltas en la construcción.
5. Duración de cada trazo: ~0,27 s, sin importar el largo [MEDIDO; no hay fuente que lo explique aquí].

**Pendiente de T13:** `curriculo_3d.md`, con el orden de ejercicios y las fuentes (Drawabox, Robertson y Bertling, Loomis) verificadas, y lo que dicen las fichas de la biblioteca.
