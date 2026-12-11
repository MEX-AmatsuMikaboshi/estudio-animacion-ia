# Línea base: ¿qué tan "de computadora" se mueven nuestros trazos? (T03)

Todo lo de esta página es **[MEDIDO]** con `herramientas/trazo_naturalidad.py`.
Comando para regenerarlo (tarda ~1 minuto, no usa la GPU):

```
python -I herramientas/trazo_naturalidad.py --linea-base
```

Salidas: `linea_base.json` (todos los números), `salida_linea_base.txt` (lo que imprimió), `lado_a_lado.png` y `lado_a_lado_velocidad.png`.

## Cómo se califica (en sencillo)

1. Se mide lo mismo en los trazos humanos de Quick, Draw! (300 dibujos de cada una de las 18 categorías: 13 495 trazos) y en los trazos que queremos calificar: cómo cambia la velocidad, si frena en las curvas, cuánto tiembla, cómo arranca y termina, las pausas entre trazos (12 rasgos, de R1 a R13 de `investigacion/14_trazo_natural/que_hace_natural_un_trazo.md`).
2. Para cada rasgo se comparan las dos "nubes" de valores con la distancia de Kolmogórov-Smirnov (KS): 0 = iguales, 1 = no se tocan. Nota del rasgo = 100 × (1 − KS).
3. La calificación total es el promedio de los rasgos. **[DECISIÓN DE DISEÑO]**: todos los rasgos pesan igual.

**Para leer las notas:** otra muestra humana saca **98.4** y los humanos que dibujan solo caras y ojos sacan **93.3**. Así que ~95 es "humano", y la meta de los exámenes (≥ 80) es exigente pero alcanzable.

## La tabla

Nota total y nota por rasgo (100 = como humano; "–" = no se pudo medir, ver abajo).

| Conjunto | **Total** | campana (R1) | cambio de vel. (R1) | frena en curvas (R2) | duración/largo (R3) | empujones (R4) | temblor (R5) | vel. al arrancar (R6) | vel. al terminar (R6) | ganchito inicio (R6) | ganchito final (R6) | pausas (R13) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Humanos, otra muestra (control) | **98.4** | 98 | 97 | 98 | 98 | 99 | 97 | 99 | 99 | 98 | 99 | 99 |
| Humanos de caras y ojos (control) | **93.3** | 89 | 86 | 92 | 96 | 88 | 95 | 91 | 94 | 97 | 98 | 98 |
| Bézier perfectas, velocidad pareja | **37.3** | 22 | 0 | 38 | 67 | 3 | 42 | 28 | 15 | 77 | 71 | – |
| Las mismas, redondeadas a píxeles | **39.7** | 23 | 0 | 32 | 67 | 3 | 42 | 29 | 16 | 80 | 75 | – |
| Bézier + campana por regla (minimum jerk) | **46.0** | 3 | 54 | 29 | 67 | 54 | 72 | 4 | 24 | 78 | 71 | – |
| Bézier + minimum jerk + temblor de seno | **52.2** | 3 | 54 | 84 | 67 | 54 | 72 | 4 | 25 | 84 | 77 | – |
| motor_trazos.py, como el SVG de hoy | **34.5*** | 26 | 2 | – | 62 | – | – | 30 | 19 | 66 | 59 | 0 |
| motor_trazos.py, vel. pareja humana | **36.5** | 23 | 0 | 38 | 59 | 3 | 41 | 27 | 17 | 60 | 57 | 50 |
| motor_trazos.py con temblor = 1 | **37.1** | 25 | 0 | 39 | 59 | 3 | 42 | 29 | 19 | 63 | 60 | 50 |
| Calco U01 v4.1, como el SVG de hoy | **38.2*** | 26 | 0 | – | 67 | – | – | 33 | 17 | 52 | 76 | 0 |
| Calco U01 v4.1, vel. pareja humana | **35.8** | 28 | 0 | 18 | 42 | 3 | – | 33 | 19 | 61 | 61 | 50 |

\* Con los tiempos del SVG de hoy cada trazo dura 0.18 s (unos 11 puntos a 60 por segundo): es demasiado corto para medir la ley de potencia, los empujones y el temblor, así que esos rasgos no entran en su promedio. **Su nota real sería todavía más baja.**

Qué se calificó en cada renglón:
- **motor_trazos.py**: 8 cabezas (giros de −45° a 75°, peinados bob, corto con raya y ninguno), solo las líneas finales (no las guías azules): 264 trazos.
- **Calco U01 v4.1**: los 341 trazos de `pruebas/calco_trazos/U01_v4_1/trazos_v4.json` (314 con 3 puntos o más). No tienen tiempo; se les dio el del SVG de hoy o velocidad pareja.
- **"Como el SVG de hoy"**: lo que hace `guardar_svg` en `motor_trazos.py`: cada trazo en 0.18 s a velocidad pareja, y cada uno empieza 0.12 s después del anterior (se enciman).
- **"Vel. pareja humana"**: velocidad pareja igual a la mediana humana (1.03 tamaños de dibujo por segundo) y la pausa humana mediana (475 ms) entre trazos. Es darles la mejor velocidad pareja posible.
- **Bézier**: 400 curvas al azar (300 Bézier cúbicas y 100 arcos de círculo).

## Lo que dice (lo importante)

1. **La marca a superar es ~35 de 100.** Todo lo que dibujamos antes (motor y calco) saca entre 34 y 38. Los humanos sacan 93–98.
2. **Lo que más nos delata es la velocidad pareja.** "Cambio de velocidad" saca 0: un humano cambia de velocidad un 64 % alrededor de su media (mediana del coeficiente de variación); nosotros, menos del 1 %. Los "empujones" (R4) sacan 3: un humano da ~1.9 empujones por unidad de largo; nosotros, ninguno. Esto coincide con Leiva et al. 2025 (en `investigacion/14_trazo_natural/fuentes.md`): la velocidad es lo que más delata.
3. **El temblor de `motor_trazos.py` no ayuda** (36.5 → 37.1): es un desvío de forma, no de movimiento.
4. **Las reglas de los libros ayudan, pero poco y a veces al revés.** La campana del *minimum jerk* (Flash y Hogan 1985) sube de 37 a 46, pero arranca y termina demasiado despacio (casi en 0): los humanos de Quick, Draw! arrancan al 55 % y terminan al 30 % de su velocidad media, no en cero. Con el *minimum jerk* la velocidad ya no depende de la curva y la "ley de potencia" sale con el signo al revés (+0.29 contra −0.21 humano). Al agregarle temblor de seno sube a 52, pero ese 84 en "frena en curvas" es casualidad (el seno mete curvatura), no naturalidad. **Por eso no hay que fiarse de una sola medida, ni de reglas escritas a mano.**
5. **Redondear a píxeles casi no cambia nada** (37.3 → 39.7): la diferencia con los humanos no es un truco de la cuadrícula de la pantalla.
6. **El calco corta el dibujo en muchos pedacitos** (341 trazos, la mayoría muy cortos; mira los puntos verdes en `lado_a_lado.png`). Una persona dibujaría esa cara con muchos menos trazos y más largos. Esto hay que resolverlo en el puente (T09): unir pedazos en trazos de mano antes de humanizarlos.

## Cuidado al usar esta calificación

- Los humanos de referencia son garabatos de ratón o dedo en 20 segundos (Quick, Draw!). La meta es moverse **como una mano**, no dibujar como en Quick, Draw!. El estilo de línea del anime viene después.
- Las pausas con un valor fijo (475 ms siempre) sacan 50: el humano varía sus pausas.
- La calificación mide el **movimiento** (tiempo, velocidad, temblor), no la forma. Una forma fea puede sacar buena nota si se mueve como humano; para la forma está la revisión con los ojos y la hoja a ciegas.
- Si un rasgo no se puede medir, sale de ese promedio; comparar totales con distinto número de rasgos es aproximado.

## Las hojas

- `lado_a_lado_velocidad.png`: arriba 4 dibujos humanos, abajo los nuestros. El color es la velocidad (azul lento, rojo rápido). Los humanos cambian de azul a rojo dentro de cada trazo; los nuestros son rojo parejo de punta a punta. **Así se ve la "cara de computadora".**
- `lado_a_lado.png`: lo mismo sin color.
