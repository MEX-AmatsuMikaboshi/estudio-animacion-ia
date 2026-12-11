# T09 · El puente: notas (en curso)

## Paso 1 (2026-11-28 13:29–13:55, Claude): la mano v8 c3 dibujando un ojo de los nuestros

**Qué se hizo.** `ojo.py` toma el ojo izquierdo de nuestros rasgos redibujados del frente de U01
(`pruebas/frente_U01/redibujo/rasgos_frente_sin_pecas.json`; trazos con ≥ 80 % de sus puntos en la zona `ojo_izq` de
`pruebas/frente_U01/cambio_rasgos/registro.json`). El ojo se lleva a tamaño 1, como un dibujo de Quick, Draw!, y cada
trazo es la guía tal cual (sin "perfeccionarla"). La mano v8 c3 lo dibuja cinco veces (en el procesador, 2 s).
"Cuánto humanizar" = lambda: `punto = guía + lambda × (mano − guía)` [DECISIÓN DE DISEÑO]. El grosor es el nuestro.

Comando (desde la raíz):
`python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/ojo.py`

Archivos: `ojo_hoja.png`, `ojo_guia_contra_mano.png`, `ojo_medidas.json`, `ojo_dibujos.npz`, `salida_ojo.txt`.
(`ver_formato.py/.txt` y `ver_formato2.txt`, este de un comando de una línea, solo miran el formato de los calcos.)

**Resultados [MEDIDO con `ojo.py`, `ojo_medidas.json`].**
- El ojo tiene 27 trazos; 23 pasan por la mano (4 son puntitos de menos del 3 % del ojo y se dejan igual). Caja del ojo: 83,5 px.
- Lo que se aparta la mano de nuestra forma (distancia media a la guía): lambda 1 → 0,35 % del ojo = **0,29 px**
  (el trazo que más se aparta: 0,77 %); lambda 0,5 → 0,15 px; lambda 0,25 → 0,07 px; lambda 0 → 0. La mano recorre
  el 99,9 % de cada guía. Duración media de un trazo: 363 ms.
- **Lo que se ve** (abrí las dos hojas): a este tamaño, las cinco columnas de `ojo_hoja.png` son casi iguales; con
  lambda 1 el párpado de abajo sale un poco más ondulado. En `ojo_guia_contra_mano.png` la mano empieza lenta (azul) y
  acelera (rojo), y cada repetición cambia un poco. **La forma se conserva; lo que gana el trazo es el tiempo.**

**Problemas encontrados.**
1. **El ojo calcado viene en pedazos.** El calco (esqueleto) corta las líneas en cada cruce: la línea de las pestañas
   de arriba son varios trozos, y el iris y la pupila son trozos sueltos. Una persona dibujaría la línea de arriba en
   1 o 2 trazos. Humanizar pedazos les da tiempo humano a los pedazos, no al ojo. Hace falta un paso que **rearme los
   trazos** (unir los trozos que siguen la misma dirección en un cruce) antes de pasarlos por la mano.
2. **¿A qué tamaño se le da el ojo a la mano?** La mano aprendió con dibujos enteros de Quick, Draw! (tamaño 1 = todo
   el dibujo). Si se le da el ojo como tamaño 1, el temblor queda en 0,3 px (invisible). Si se le diera la cara entera
   como tamaño 1, el ojo se dibujaría con trazos más chicos para la mano y temblaría ~5 veces más en píxeles. Hay que
   decidirlo **midiendo el temblor del line art de U01** (lo pide la tarea), no a ojo.

## Paso 2 (2026-11-28 13:32–13:40, Claude): ¿cuánto tiembla el line art de U01 y a qué escala tiembla igual la mano?

**Qué se hizo.** `temblor_u01.py` mide el temblor de los 92 trazos de 20 px o más del calco U01 v4.1
(`pruebas/calco_trazos/U01_v4_1/trazos_v4.json`; la cara mide 523 px). Después le da a la mano v8 c3 esos mismos
trazos **sin su temblor** (suavizados con una campana de 8 px; así le llegarán los trazos de `motor_trazos.py`, que no
tiemblan nada) a cuatro escalas (cuántos px valen "1" para la mano: la cara entera = 523, 240, 120 y 83,5 = el ojo
del paso 1) y mide cuánto temblor les devuelve. Todo en el procesador, 4 s.

Comando (desde la raíz):
`python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/temblor_u01.py`

Archivos: `temblor_u01.json` (todas las cifras), `temblor_u01_hoja.png` (6 trazos largos: U01, guía, la mano a varias
escalas), `temblor_u01_tabla.png` (apartamiento contra lambda), `salida_temblor_u01.txt`, `salida_temblor_resumen.txt`.

**Cómo se mide** [DECISIÓN DE DISEÑO]:
- *Temblor neto* (con campanas de 1,5, 3 y 6 px): cuánto se aparta el trazo de él mismo suavizado, menos lo mismo en
  la guía (que no tiembla pero tiene la misma curvatura: suavizar una curva también la mueve y eso no es temblor).
- *Apartamiento*: distancia media de la línea a la guía sin temblor (la misma cuenta que en el ojo del paso 1).
- Ojo: `calcar.py` ya suavizó el calco (sigma 1,2 px), así que el temblor fino de U01 es un **piso**; y algunos bultos
  del calco son uniones en los cruces, no temblor de la autora.

**Resultados [MEDIDO con `temblor_u01.py`; medianas por trazo, en px, con lambda 1]:**

| | neto 1,5 | neto 3 | neto 6 | apartamiento | paso de la mano |
|---|---|---|---|---|---|
| **U01 (meta)** | 0,025 | 0,045 | 0,044 | 0,68 | — |
| mano, escala cara (523) | 0,012 | 0,037 | 0,077 | 1,09 | 7,7 px (p90 18,9) |
| mano, escala 240 | 0,015 | 0,037 | 0,032 | 0,57 | 4,4 px (p90 11,8) |
| **mano 240 + curva suave** | **0,023** | **0,051** | **0,049** | **0,62** | igual, sin picos |
| mano, escala 120 | 0,014 | 0,027 | 0,025 | 0,37 | 2,9 px |
| mano, escala 83,5 | 0,016 | 0,020 | 0,024 | 0,29 | 2,2 px |

**Lo que se aprende:**
1. **La mano tiembla menos que el line art de U01 a cualquier escala** (con lambda 1 llega al 43–85 % del
   apartamiento de U01). Así que no hay que *bajarle* el temblor con lambda < 1: lambda = 1.
2. **A escala "cara entera" la mano da pasos largos** (7,7 px de mediana, hasta 19 px) y, unidos con rectas, el
   trazo sale **en picos** (se ve en `temblor_u01_hoja.png`, columna 3). Quick, Draw! también guarda pocos puntos.
3. **Escala 240 px por unidad + curva suave** (Catmull-Rom centrípeta: la línea pasa por cada punto de la mano pero
   sin picos entre uno y otro, como una pluma que no salta) **iguala a U01 en las cuatro medidas (92–114 %)**. En la
   hoja se ve una línea limpia con irregularidades suaves, sin esquinas, y que a veces se pasa un poco al final.
   Para una cara de 523 px, 240 px es casi media cara. [DECISIÓN DE DISEÑO: escala = 0,46 × el lado de la cara]
4. Detalle de la gráfica `temblor_u01_tabla.png`: el punto lambda = 0 se dibujó en 0, pero en realidad con lambda 0
   también queda el error de unir con rectas; la parte de 0,25 a 1 sí es la medida.

**Decisión para lo que sigue** [DECISIÓN DE DISEÑO, propuesta para el usuario]: la mano dibuja cada trazo con la
escala **0,46 × lado de la cara**, lambda 1, y la línea se traza con la curva suave por sus puntos. El tiempo de cada
punto es el de la mano.

## Pasos 3 a 5 (2026-11-28 13:38–13:58, Claude): rearmar, la cara entera y el examen

Resumen con números en **`RESULTADO.md`**. Comandos (desde la raíz; ninguno usa la gráfica):

| paso | comando | salida |
|---|---|---|
| 3 rearmar pedazos | `python -I proyectos/02_trazo_natural/puente_anime/rearmar.py` (opciones `--hueco 8 --giro 40`) | `rearmado_u01.json/.png` (la prueba sin la regla de las pecas: `rearmado_u01_h8.*`) |
| 4a orden y pausas de la gente | `python -I proyectos/02_trazo_natural/puente_anime/orden_cara_qd.py` | `orden_cara_qd.json` |
| 4b la cara con la mano | `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/cara.py` | `antes_y_despues.png`, `cara_tira.png`, `cara_mano.gif`, `cara_final.png`, `cara.json`, `cara_linea_tiempo.npz` |
| 5 examen | `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/examen.py` | `examen/` (examen.json, hoja_a_ciegas.png, hoja_rotulada.png, clave.json, lectura_ciega.txt, pedir_revision.json) |

Decisiones [DECISIÓN DE DISEÑO] (todas explicadas arriba de cada script): unir pedazos con hueco ≤ 8 px y giro ≤ 40°
(huecos > 4 px solo entre pedazos de ≥ 15 px); quitar rayas pegadas al borde de la imagen (10 trazos); trazos de menos
de 7 px de un toque de 90 ms; repetir un trazo de la mano si se sale > 4 px de su guía; orden con costo ajustado a lo
medido en Quick, Draw!; pausas sorteadas de las de la gente según el salto.

## Siguiente paso
Ver `bucle/ESTADO_ACTUAL.md`.

## Corrección 1 (2026-11-28, Claude): después de la revisión externa
Comandos (desde la raíz, sin GPU):
- `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/cara_v2.py` (6 s; salida en `v2/`)
- `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py proyectos/02_trazo_natural/puente_anime/examen_v2.py` (27 s; salida en `v2/examen/`)
- `ver_partes.py` → `ver_partes.txt`: solo mira el formato de las etiquetas de partes.
Resumen y números en `RESULTADO.md`, sección "Corrección 1".
